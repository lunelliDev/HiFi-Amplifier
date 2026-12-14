# ESP32 Proof of Concept — Functional specification

Board: ESP32 DevKit, chip ESP32-D0WD-V3 rev 3.1, 4 MB flash, USB-serial on `/dev/ttyUSB0`.
Framework: ESP-IDF v5.5.0 (`source /opt/esp-idf/export.sh`), target `esp32`.

Workflow: each functionality is specified here first, then implemented. Base for ported
behaviour: the legacy Nucleo-L476RG PoC (`firmware/poc/src/main.c`, local only).

## F1 — Project skeleton + heartbeat (approved 2026-12-14)

Scope: the ESP-IDF project and a heartbeat only. The pot selector and the relays of the
legacy PoC are **not** part of F1.

### Files

```
firmware/poc-esp32/
  CMakeLists.txt          top-level ESP-IDF project, project name amp_poc
  sdkconfig.defaults      CONFIG_IDF_TARGET="esp32", CONFIG_FREERTOS_HZ=1000,
                          Bluetooth disabled (CONFIG_BT_ENABLED not set)
  README.md               build / flash / monitor commands, pin table
  main/
    CMakeLists.txt        idf_component_register(SRCS "main.c" "heartbeat.c" INCLUDE_DIRS ".")
    poc_config.h          every pin and timing constant as a #define
    main.c                app_main
    heartbeat.c / .h      heartbeat module
```

`sdkconfig`, `build/` and `managed_components/` are generated and must be git-ignored
(`firmware/poc-esp32/.gitignore`).

### Behaviour

1. Boot log (ESP_LOGI, tag `poc`): one line with the project name, the chip model and
   revision, number of cores and the ESP-IDF version.
2. Heartbeat: the on-board LED on GPIO 2 (`PIN_HEARTBEAT_LED`) toggles every
   500 ms (`HEARTBEAT_HALF_PERIOD_MS`), i.e. blinks at 1 Hz. LED active level
   `HEARTBEAT_ACTIVE_LEVEL` = 1. The LED is driven off before the GPIO becomes an output.
3. Structure mirrors the legacy super-loop: `app_main` creates one FreeRTOS task
   `poc_loop` (stack 4096, priority 5) that runs a 1 ms cooperative loop
   (`vTaskDelay(pdMS_TO_TICKS(1))`), using a millisecond time base from
   `esp_timer_get_time() / 1000` and wrap-safe scheduling
   (`(int32_t)(t - next) >= 0`) as in the legacy `main()`. The heartbeat is a
   `heartbeat_init()` / `heartbeat_poll(now_ms)` pair called from that loop, so later
   functions can be added to the same loop.
4. Driver: `driver/gpio.h` (`gpio_config`, `gpio_set_level`). No Arduino, no extra
   components.

### Reserved pins (do not use in F1)

| Use (later) | GPIO |
| --- | --- |
| Potentiometer (ADC1_CH6) | 34 |
| Relays K1…K4 | 16, 17, 18, 19 |
| I²S to DAC (BCK, WS, DOUT) | 26, 25, 22 |

### Done when

- `idf.py set-target esp32 && idf.py build` in `firmware/poc-esp32/` succeeds with no
  compiler warnings from the project's own files.
- Not flashed or checked on the board by the implementer; bench check is a separate step.

## F2 — I²C OLED status display (approved 2026-12-14)

Scope: a status screen on a small I²C OLED, built so later functions can add lines
without changing the display code.

### Panel (identified on the bench, 2026-12-14)

- Controller SSD1306, 128 × 64, I²C address 0x3C, 3.3 V.
- Wiring: SDA = GPIO 21, SCL = GPIO 22, I²C at 400 kHz (internal pull-ups enabled as well).
- Orientation: the identification test drew correctly with segment remap 0xA1 and COM scan
  0xC8. ESP-IDF's driver sends 0xA0/0xC0 at init, so call
  `esp_lcd_panel_mirror(panel, true, true)` after init to get the same orientation.
- Display offset 0 (no 0xD3 shift).
- Only 63 rows are visible: **the top pixel row (y = 0) is hidden by the glass.** Never put
  information on y = 0.

### Driver

- `driver/i2c_master.h` (new master driver) + ESP-IDF's built-in `esp_lcd` SSD1306 panel
  (`esp_lcd_new_panel_io_i2c` with the master-bus handle, `esp_lcd_new_panel_ssd1306` with
  `esp_lcd_panel_ssd1306_config_t.height = 64`). No component-registry dependencies, no LVGL.
- 1 KB monochrome frame buffer in RAM, pushed with `esp_lcd_panel_draw_bitmap`. Check the
  bit layout the SSD1306 driver expects (page-major, 8 vertical pixels per byte, LSB = top).

### Text

- Built-in 5 × 7 font, printable ASCII 0x20–0x7E, in `font5x7.c/.h`.
- Character cell 6 × 8 pixels: 21 characters × 8 text lines. The glyph occupies rows 1–7 of
  its cell; **row 0 of every cell is blank**, so text line 0 loses nothing to the hidden row.
- Functions at least: clear frame buffer, draw string at (text line, column) with clipping at
  21 characters, draw a 1-pixel horizontal line at a given y.

### Screen layout

| Text line | Content | Example |
| --- | --- | --- |
| 0 | Project name + firmware version (`esp_app_get_description()->version`), truncated to 21 chars | `amp_poc bd4bad9` |
| 1 | 1-pixel horizontal separator across the width, in the middle of the cell (y = 12) | |
| 2 | Device state | `State: BOOT` / `State: RUN` |
| 3 | Uptime, hh:mm:ss (hours may exceed 99 → widen, never wrap) | `Up: 00:12:34` |
| 4 | Heartbeat indicator, follows the LED | `HB: *` (LED on) / `HB:` (LED off) |
| 5–7 | Empty, reserved for later functions | |

### Modules

- `status.c/.h`: holds the shared device status — state (`STATUS_BOOT`, `STATUS_RUN`; enum
  extendable later), heartbeat LED state, and a change counter. Setters are called by the
  modules that own the value; the display takes a consistent snapshot through a getter.
  Protect it with a FreeRTOS critical section (`portMUX_TYPE`), since writer (loop task) and
  reader (display task) may run on different cores. Uptime is not stored: the display
  computes it from `esp_timer_get_time()`.
- `display.c/.h`: `display_init()` (I²C bus, panel, first frame) returns `ESP_OK` or an
  error; `display_start()` creates the display task.
- `heartbeat.c`: additionally reports the LED state to `status` on each toggle.
- `main.c`: `app_main` sets `STATUS_BOOT`, calls `display_init()` (if it fails: log a
  warning `display not found, continuing without it` and do not start the display task),
  then `display_start()` if init succeeded, then creates `poc_loop`. `poc_loop` sets
  `STATUS_RUN` after `heartbeat_init()`.

### Display task

- Task `display`, stack 4096 bytes, priority **lower** than `poc_loop` (e.g. 3), so the 1 ms
  loop and heartbeat timing are never delayed by an I²C transfer (a full frame ≈ 25 ms).
- Wakes every 200 ms (`DISPLAY_PERIOD_MS`, max 5 Hz); redraws and sends the frame only if
  the status snapshot or the displayed uptime second changed since the last frame.
- An I²C error during a refresh is logged (rate-limited, at most once per 5 s) and the task
  keeps running; it never stops the firmware.

### Configuration (`poc_config.h`)

`PIN_I2C_SDA` 21, `PIN_I2C_SCL` 22, `I2C_FREQ_HZ` 400000, `OLED_I2C_ADDR` 0x3C,
`OLED_WIDTH` 128, `OLED_HEIGHT` 64, `OLED_HIDDEN_TOP_ROWS` 1, `DISPLAY_PERIOD_MS` 200,
display task name, stack and priority.

### Reserved pins (update)

The future I²S data line (DOUT) moves from GPIO 22 to **GPIO 27** (GPIO 22 is now SCL).
Update the README pin tables: F2 pins in use (21, 22) and the reserved table.

### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Not flashed or checked on the board by the implementer; bench check is a separate step.

## F2 rev. 1 — larger text: Terminus 8 × 16 bold, 4 lines (approved 2026-12-14)

Bench result of F2: orientation correct (mirror x and y), but the 5 × 7 font is unreadable
on this panel (low quality, large pixels; some glyphs of the hand-written table also badly
drawn). This revision **replaces** the "Text" and "Screen layout" sections of F2 and adds
a panel-state reset; everything else in F2 stays.

### Font

- Source: Terminus Font, bold 8 × 16, file `/usr/share/kbd/consolefonts/ter-116b.psf.gz`
  (Arch package `terminus-font`). Format PSF1: 4-byte header (`0x36 0x04`, mode, height =
  16), then 16 bytes per glyph, one byte per row, MSB = leftmost pixel; for 0x20–0x7E the
  glyph index equals the ASCII code. In this font the top row (row 0) is blank for every
  printable character except the backtick, so the hidden top pixel row costs nothing.
- Generator `tools/gen_font8x16.py` (tracked): reads that file, takes 0x20–0x7E only, and
  writes `main/font8x16.c` (95 × 16 bytes, row-major, MSB = left, one comment per glyph with
  its character). `main/font8x16.h` exposes `font8x16_glyph(char)` returning 16 bytes, `?`
  for characters outside the range. The generator is run once; the generated `.c` is
  committed so the build does not need the font installed.
- Licence: SIL Open Font License 1.1. Copy `/usr/share/licenses/terminus-font/LICENSE` to
  `firmware/poc-esp32/licenses/Terminus-Font-OFL.txt`; the header comment of
  `font8x16.c` names the source font, its copyright line and the licence.
- Remove the 5 × 7 font (`font5x7.c/.h`) and its use.

### Text

- Cell 8 × 16 pixels: 16 characters × 4 text lines. Text line n occupies frame-buffer pages
  2n and 2n + 1; convert each glyph row (MSB = left) into the page-major buffer
  (LSB = top) — glyph rows 0–7 into page 2n, rows 8–15 into page 2n + 1.
- Drawing functions: clear frame buffer, draw string at (text line, column) clipped at
  16 characters. The horizontal-line helper and the separator are no longer used.

### Screen layout

| Text line | Content | Example |
| --- | --- | --- |
| 0 | Project name + firmware version, truncated to 16 chars | `amp_poc bd4bad9` |
| 1 | State (padded to 5 chars), uptime hh:mm:ss, heartbeat in column 15 | `RUN  00:12:34  *` / `BOOT 00:00:00   ` |
| 2–3 | Empty, reserved for later functions | |

Uptime hours widen past 99 (`RUN  100:00:00 *`); the uptime is clipped so it never
overwrites column 15. Heartbeat: `*` when the LED is on, space when off.

### Panel-state reset

ESP-IDF's SSD1306 init does not set the display offset or the start line, and the panel
keeps its registers across ESP32 resets (it stays powered). After `esp_lcd_panel_init()`,
send display offset 0 (`0xD3, 0x00`) and start line 0 (`0x40`) through the panel IO
(`esp_lcd_panel_io_tx_param`), then the mirror (x and y) as in F2.

### Configuration (`poc_config.h`)

Replace the text-layout constants: `FONT_CELL_W` 8, `FONT_CELL_H` 16,
`DISPLAY_TEXT_COLS` 16, `DISPLAY_TEXT_LINES` 4.

### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- The generator's output is checked by printing a few glyphs as text art (e.g. `A g 9 *`).
- Not flashed or checked on the board by the implementer.

## F2 rev. 2 — the panel is 128 × 32 (approved 2026-12-14)

Bench result of rev. 1: uppercase letters and digits had rows missing. A photo showed the
module is a **0.91″ SSD1306, 128 × 32** strip; driving it as 128 × 64 (multiplex 63, COM
pins 0x12) shows only every other row. A test driving it as 128 × 32 showed a full fill, a
complete border and clean text. **Superseded:** the "128 × 64" and "top pixel row hidden by
the glass" findings of F2 — both were artefacts of the wrong height.

This revision changes only the panel geometry; everything else in F2 / rev. 1 stays
(mirror x and y, offset/start-line reset, Terminus 8 × 16 bold, status module, display task).

### Changes

- `OLED_HEIGHT` 32, and `esp_lcd_panel_ssd1306_config_t.height = OLED_HEIGHT` (the driver
  then sets multiplex 31 and COM pins 0x02 itself).
- Remove `OLED_HIDDEN_TOP_ROWS` and any use of it, and the comments about a hidden row.
- Text area 16 characters × 2 lines (`DISPLAY_TEXT_LINES` = `OLED_HEIGHT / FONT_CELL_H` = 2);
  frame buffer 512 bytes (4 pages); every full-frame transfer uses the 32-row height.
- Panel section of the README: 0.91″ SSD1306 128 × 32.

### Screen layout

| Text line | Content | Example |
| --- | --- | --- |
| 0 | Project name + firmware version, truncated to 16 chars | `amp_poc b557e8f` |
| 1 | State (padded to 5), uptime hh:mm:ss, heartbeat in column 15 | `RUN  00:12:34  *` |

### Open

No free line remains for later functions. How to show more (alternating pages, a smaller
font for part of the screen, …) is decided when a later function needs it.

### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Not flashed or checked on the board by the implementer.

## F3 — Input modes: Jack and Bluetooth (in steps)

The PoC has two inputs: the 3.5 mm jack (analog) and Bluetooth through the ESP32 itself.
F3 is built in steps; each step is specified and approved before it is implemented.

### F3 step 1 — input indicator (approved 2026-12-14)

Scope: show the selected input on the screen. No input switching, no audio, no Bluetooth
stack yet.

#### Behaviour

- Column 15 of text line 1 shows the selected input instead of the heartbeat `*`:
  `J` = Jack, Bluetooth symbol (custom glyph, below) = Bluetooth.
- `status` gets an input field: enum `status_input_t` { `INPUT_JACK`, `INPUT_BT` }, setter
  `status_set_input()` (bumps the change counter only on a real change, under the same
  critical section) and the value in the snapshot. The display redraws on a change.
- Boot default: `INPUT_JACK` (`POC_DEFAULT_INPUT` in `poc_config.h`). Nothing switches the
  input in this step.
- The heartbeat leaves the screen (the LED keeps blinking at 1 Hz; the counting uptime shows
  the firmware is alive). `status_set_hb_led` and the snapshot field stay, unused by the
  display; the display must no longer redraw because of a heartbeat change only.

#### Custom glyph

- File `main/glyphs_custom.c/.h`, separate from the generated Terminus table (do not edit
  `font8x16.c` or the generator). Same format as the Terminus glyphs: 16 bytes, one per row,
  MSB = leftmost pixel.
- `GLYPH_BT` = character code `'\x01'` (`#define GLYPH_BT_CHAR '\x01'` and a string macro
  `GLYPH_BT_STR "\x01"`). The text renderer looks up custom glyphs first, then Terminus.
- Bluetooth symbol, 7 wide, rows 2–12 (same height as Terminus capitals/digits):

```
row  0  ........  0x00
row  1  ........  0x00
row  2  ...#....  0x10
row  3  ...##...  0x18
row  4  ...#.#..  0x14
row  5  #..#..#.  0x92
row  6  .#.#.#..  0x54
row  7  ..###...  0x38
row  8  .#.#.#..  0x54
row  9  #..#..#.  0x92
row 10  ...#.#..  0x14
row 11  ...##...  0x18
row 12  ...#....  0x10
row 13  ........  0x00
row 14  ........  0x00
row 15  ........  0x00
```

#### Screen layout (line 1)

| Columns | Content |
| --- | --- |
| 0–4 | State padded to 5 |
| 5–14 | Uptime hh:mm:ss (clipped before column 15) |
| 15 | Input: `J` or Bluetooth glyph |

Example: `RUN  00:12:34  J`.

#### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Not flashed or checked on the board by the implementer. Bench check: both indicators
  (a throwaway build with `POC_DEFAULT_INPUT` = `INPUT_BT` shows the glyph).

### F3 step 2 — input switching with the BOOT button (approved 2026-12-14)

Scope: a push button switches the selected input; the indicator follows. No audio
routing and no Bluetooth stack yet.

#### Button

- The DevKit's BOOT button on **GPIO 0** (`PIN_BUTTON`), pressed = low
  (`BUTTON_ACTIVE_LEVEL` 0), board pull-up plus the internal pull-up enabled. GPIO 0 is a
  strapping pin only at reset: holding BOOT while pressing EN enters download mode (known,
  harmless).
- **First try without software debounce** (user decision): the button is expected to be
  debounced in hardware. A press is a change from released to pressed between two
  consecutive 1 ms samples; a release is the opposite change. If the bench shows double
  switches, a debounce is specified in a later revision; keep the module structured so a
  debounce can be added inside `button_poll` without changing its interface.

#### Behaviour

- One short press switches the input Jack ⇄ Bluetooth, on the press edge. Holding the
  button does not repeat; the release does nothing.
- Each switch logs one line, tag `poc`: `input -> JACK` / `input -> BT`.
- Boot default Jack (`POC_DEFAULT_INPUT`); the selection is not stored (reset → Jack).

#### Implementation

- New module `button.c/.h`: `button_init()` and `bool button_poll(uint32_t now_ms)`
  (returns true once per press edge), polled from the existing 1 ms loop in `poc_loop`, no
  interrupt. The first sample after init sets the reference level and is never reported as
  a press.
- `main.c` (`poc_loop`) owns the switch: on a press it reads the current input from a
  `status` snapshot, sets the other one with `status_set_input()` and logs it — the single
  place where later steps add the input-change sequence (mute → switch → settle → unmute).
- `poc_config.h`: `PIN_BUTTON` 0, `BUTTON_ACTIVE_LEVEL` 0.
- README: GPIO 0 in the pin table, current functionality "F3 step 2".

#### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Not flashed by the implementer. Bench check: each short press flips the indicator
  exactly once, holding changes nothing, quick repeated presses each count.

### F3 step 3 — relay switching, mono (approved 2026-12-14)

Scope: one relay follows the selected input. The PoC is **mono** (user decision). No ESP32
audio yet (step 4: Bluetooth A2DP sink → internal DAC on GPIO 25, mono mix).

#### Relay module (from a photo, 2026-12-14)

2-channel module, Songle **SRD-12VDC-SL-C** relays (12 V coils), PC817 optocoupler inputs,
**active low** (IN pulled low = relay on), JD-VCC jumper. Only relay 1 (In1) is used.

Wiring — **the JD-VCC jumper must be removed**: with the jumper fitted and VCC = 12 V, an
undriven GPIO (reset, flashing) is pulled to ≈ 10 V and current flows through the ESP32
pin's protection diode; with VCC = 5 V a 3.3 V high may not switch the input off.

| Module pin | Connect to |
| --- | --- |
| JD-VCC (3-pin header) | +12 V supply (relay coils) |
| GND (3-pin header) | 12 V supply ground |
| VCC (4-pin header) | ESP32 3V3 |
| GND (4-pin header) | ESP32 GND |
| In1 | ESP32 GPIO 16 |
| In2 | not connected |

Contacts (mono): COM → amplifier / headphone input; NC (relay off) → jack; NO (relay on) →
ESP32 DAC output (GPIO 25 through a coupling capacitor, step 4). Relay off = jack is the
fail-safe default (boot, reset, ESP32 unpowered). These are power relays; their contacts
may be noisy on low-level audio — acceptable for the PoC (the product uses signal relays).

#### Behaviour

- Input Jack → relay off; input Bluetooth → relay on. Follows every switch of the input.
- Each relay change logs one line, tag `poc`: `relay -> JACK (off)` / `relay -> BT (on)`.
- Boot: relay off. The off level (high, `!RELAY_ACTIVE_LEVEL`) is written before GPIO 16
  becomes an output (as in the legacy PoC `gpio_init()`); the relay is set to match the
  boot input (Jack → off) before `STATUS_RUN`.

#### Implementation

- New module `relay.c/.h`: `relay_init()` (off level first, then output, push-pull, no
  pulls) and `relay_set(bool on)` (writes the level for `RELAY_ACTIVE_LEVEL`; logs only on a
  real change).
- `main.c`: the input switch in `poc_loop` (the single place where the input changes) calls
  `relay_set(new_input == INPUT_BT)` right after `status_set_input()`. A helper such as
  `apply_input(status_input_t)` may group status, relay and log, so step 4 can add the
  mute → switch → settle → unmute sequence there. `relay_init()` is called in `poc_loop`
  before `STATUS_RUN`, and the relay is set for `POC_DEFAULT_INPUT`.
- `poc_config.h`: `PIN_RELAY` 16, `RELAY_ACTIVE_LEVEL` 0 (active low).
- README: wiring table above with the jumper warning; pins in use add GPIO 16; reserved
  pins become: GPIO 25 = DAC output (step 4). The former I²S reservation (26/25/27) and
  K2…K4 (17, 18, 19) are released.

#### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Bench check now (no 12 V available): jumper removed, JD-VCC open, VCC = 3V3; the module's
  input LED is on with the Bluetooth indicator, off with `J`, off after reset.
- **Open:** click / contact test once a 12 V supply is available.

### F3 step 4a — Bluetooth audio + mute sequence (approved 2026-12-14)

Scope: the ESP32 is a Bluetooth A2DP sink and plays a mono mix through its internal DAC;
every input change runs the mute sequence. Notification screens are step 4b.

#### Bluetooth

- Bluedroid, Classic BT only (BR/EDR controller mode), A2DP sink. Base: ESP-IDF example
  `/opt/esp-idf/examples/bluetooth/bluedroid/classic_bt/a2dp_sink` (its internal-DAC
  output option). AVRCP is not required (no remote volume / track control).
- Device name **`amp_poc`** (`BT_DEVICE_NAME`); connectable and discoverable **always**,
  whatever the selected input (user decision). Pairing: Secure Simple Pairing, IO capability
  none (no PIN); legacy fallback PIN `1234`.
- NVS is initialised before the stack (`nvs_flash_init`, erase and retry on
  `ESP_ERR_NVS_NO_FREE_PAGES` / `ESP_ERR_NVS_NEW_VERSION_FOUND`) so pairings persist.
- Each connection-state and audio-state change logs one line (tag `bt`), with the peer
  address on connect/disconnect.
- If any Bluetooth init call fails: log a warning `bluetooth unavailable, continuing
  without it` and keep running (jack path, display, button, relay unaffected).

#### Audio path

- A2DP data callback: 16-bit stereo PCM → mono `m = (L + R) / 2` → 8-bit unsigned
  `(m >> 8) + 128` → ring buffer → a writer task → `dac_continuous` on **channel 0 only
  (GPIO 25)**, `DAC_CHANNEL_MASK_CH0`, at the stream's sample rate (from the A2DP audio
  config event; 44.1 or 48 kHz — reconfigure the DAC when it changes, as the example does).
  `CONFIG_DAC_DMA_AUTO_16BIT_ALIGN=n`.
- Mute (`bt_audio_set_mute(bool)`, safe to call from the loop task): while muted the samples
  are replaced by 128 (mid-scale = silence) and the stream keeps flowing. Muted at boot.

#### Mute sequence (input change)

New module `input_ctrl.c/.h`, a non-blocking state machine run from the 1 ms loop (base:
the legacy PoC state machine ST_RUN / ST_BREAK / ST_SETTLE in `firmware/poc/src/main.c`).
It replaces `apply_input()` in `main.c`.

- `input_ctrl_init(status_input_t initial, uint32_t now_ms)`: muted, relay set for
  `initial`, then the settle wait; at the end unmute if `initial` is Bluetooth.
- `input_ctrl_toggle(uint32_t now_ms)`: called on a button press. Target = the other input
  of the current target (`status` input). Immediately: `status_set_input(target)` (the
  indicator follows at once), `bt_audio_set_mute(true)`, log `input -> BT/JACK`, enter
  MUTING. A press during MUTING or SETTLING restarts the sequence with the new target.
- `input_ctrl_poll(uint32_t now_ms)`: MUTING for `T_MUTE_MS` (20) → `relay_set(target ==
  INPUT_BT)` → SETTLING for `T_SETTLE_MS` (30) → unmute only if target is Bluetooth → IDLE.
  Wrap-safe timing as elsewhere.

#### Configuration and build

- `poc_config.h`: `BT_DEVICE_NAME "amp_poc"`, `PIN_DAC_OUT` 25 (documentation; channel 0),
  `T_MUTE_MS` 20, `T_SETTLE_MS` 30, audio ring-buffer size and writer-task
  name/stack/priority.
- `sdkconfig.defaults` adds: the example's Bluetooth options (`CONFIG_BT_ENABLED=y`,
  `CONFIG_BTDM_CTRL_MODE_BR_EDR_ONLY=y`, `CONFIG_BT_BLUEDROID_ENABLED=y`,
  `CONFIG_BT_CLASSIC_ENABLED=y`, `CONFIG_BT_A2DP_ENABLE=y`, BLE off),
  `CONFIG_DAC_DMA_AUTO_16BIT_ALIGN=n`, `CONFIG_ESPTOOLPY_FLASHSIZE_4MB=y`,
  `CONFIG_PARTITION_TABLE_SINGLE_APP_LARGE=y`. Remove the "Bluetooth disabled" line. The
  generated `sdkconfig` must be deleted and regenerated so the defaults apply.
- README: Bluetooth name and pairing, the DAC output on GPIO 25 → 1–10 µF coupling capacitor
  → relay NO; the DAC sits at ≈ 1.65 V DC and swings ≈ 1 V RMS (hotter than line level: add
  a divider if the amplifier input clips); current functionality "F3 step 4a".

#### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Not flashed by the implementer. Bench: the phone finds `amp_poc`, pairs without a PIN,
  plays through GPIO 25 with Bluetooth selected, is silent with Jack selected, and stays
  connected across input changes.

### F3 step 4b — notification screens (approved 2026-12-14)

Implemented after 4a is checked on the bench.

- A notification replaces the status screen for **2 s** (`NOTIFY_MS` 2000), then the status
  screen returns. A new notification replaces the current one and restarts the 2 s.

| Event | Line 0 | Line 1 |
| --- | --- | --- |
| Phone connects | `BT connected` | Phone's name; its address if no name |
| Phone disconnects | `BT disconnected` | Phone's name / address |
| Button changes the source | `Source:` | `Jack` / Bluetooth glyph + ` Bluetooth` |

- Bluetooth events only post the notification to `status` (critical section, copied text);
  all drawing stays in the display task. Names are truncated to 16 characters.
- Done when: builds without warnings; bench shows the three notifications for 2 s each.

#### Implementation notes (4b)

- The phone name comes from `ESP_BT_GAP_AUTH_CMPL_EVT` at pairing and from
  `ESP_BT_GAP_READ_REMOTE_NAME_EVT` (requested with `esp_bt_gap_read_remote_name()` on each
  A2DP connection). One cached entry {address, name} in `bt_audio.c`, guarded by a critical
  section, cut to 16 characters.
- The address is shown as 12 lowercase hex digits without colons (`3c5a1b2d4e5f`): the
  colon form is 17 characters and would lose the last octet.
- `status_notify()` returns the notification sequence number. A name that arrives while the
  connect notification of that peer is active updates its line 1 through
  `status_notify_update_line1(seq, ...)`, which keeps the post time, so the 2 s are not restarted.
- `BT disconnected` uses the cached name of that address, or its address if no name is cached.
- The display checks expiry once per 200 ms period, so the status screen returns up to 200 ms
  after the 2 s.

## F4 — Volume watching + volume notification (approved 2026-12-14)

Scope: the ESP32 **watches** a volume potentiometer and shows its position; it never
touches the audio (as in the product: the MCU reads controls, never sets audio). A ganged
pot can later carry the audio on its other section without firmware changes.

### Wiring

| Pot pin | Connect to |
| --- | --- |
| One end | 3V3 |
| Other end | GND |
| Wiper | GPIO 34 (ADC1 channel 6, input only) |

Pot: **20 kΩ** linear (bench part). Its source impedance reaches 5 kΩ at mid-travel, high
for the ESP32 ADC's sampling capacitor: fit **100 nF from the wiper to GND** (recommended,
also reduces noise).

### Reading (base: legacy PoC `sample_pot()` and `INIT_WAIT_MS`)

- ESP-IDF one-shot ADC driver (`esp_adc/adc_oneshot.h`), ADC1 channel 6, 12-bit,
  attenuation 12 dB (`ADC_ATTEN_DB_12`), raw counts (no calibration).
- Sample every `VOL_SAMPLE_MS` (5) from the 1 ms loop; IIR filter α = 1/8 exactly as the
  legacy code (accumulator = filtered × 8, first sample initialises it).
- Percent: `pct = (filtered − VOL_RAW_MIN) × 100 / (VOL_RAW_MAX − VOL_RAW_MIN)`, rounded,
  clamped to 0…100. Defaults `VOL_RAW_MIN` 0, `VOL_RAW_MAX` 4095 (to be set on the bench).
- A new value is reported only if it differs from the last reported value by ≥
  `VOL_HYST_PCT` (2), or if it is 0 or 100 and differs from the last reported value.
- Boot: after `VOL_INIT_WAIT_MS` (100) of sampling, the first value is taken as the
  reported value silently (no notification), and logged once: `volume NN% (raw RRRR)`.
- Each reported change logs `volume NN% (raw RRRR)` (tag `poc`) — the raw value is used to
  set `VOL_RAW_MIN` / `VOL_RAW_MAX` on the bench.

### Notification

- Each reported change calls `status_notify("Volume", line1)`, so the notification stays
  while the pot moves and disappears 2 s (`NOTIFY_MS`) after the last change.
- Line 1: a 10-cell bar, one cell per 10 % (`filled = (pct + 5) / 10`), a space, then the
  percentage right-aligned in 4 characters: e.g. `\x02\x02\x02\x02\x02\x02\x02\x03\x03\x03  65%`
  (10 + 1 + 4 = 15 characters).
- Two new custom glyphs in `glyphs_custom.c` (same format as the Bluetooth glyph):

```
       filled '\x02'      empty '\x03'
row  0 ........  0x00     ........  0x00
row  1 ........  0x00     ........  0x00
row  2 ........  0x00     ........  0x00
row  3 #######.  0xFE     #######.  0xFE
row  4 #######.  0xFE     #.....#.  0x82
row  5 #######.  0xFE     #.....#.  0x82
row  6 #######.  0xFE     #.....#.  0x82
row  7 #######.  0xFE     #.....#.  0x82
row  8 #######.  0xFE     #.....#.  0x82
row  9 #######.  0xFE     #.....#.  0x82
row 10 #######.  0xFE     #.....#.  0x82
row 11 #######.  0xFE     #.....#.  0x82
row 12 #######.  0xFE     #######.  0xFE
row 13 ........  0x00     ........  0x00
row 14 ........  0x00     ........  0x00
row 15 ........  0x00     ........  0x00
```

  `GLYPH_BAR_FULL_CHAR '\x02'` / `GLYPH_BAR_EMPTY_CHAR '\x03'` (and `_STR` macros).

### Implementation

- New module `volume.c/.h`: `volume_init(uint32_t now_ms)` (ADC unit + channel; on an ADC
  init error log a warning and keep the firmware running with the volume disabled) and
  `volume_poll(uint32_t now_ms)` (wrap-safe 5 ms scheduling, filter, percent, report),
  called from `poc_loop` like the heartbeat and button.
- `status`: new field `volume_pct` (0…100) with `status_set_volume()` (bumps the change
  counter only on a real change) and in the snapshot; not shown on the status screen.
- `poc_config.h`: `PIN_VOLUME` 34, `VOL_ADC_CHANNEL` ADC_CHANNEL_6, `VOL_SAMPLE_MS` 5,
  `VOL_INIT_WAIT_MS` 100, `VOL_RAW_MIN` 0, `VOL_RAW_MAX` 4095, `VOL_HYST_PCT` 2.
- README: wiring table with the 100 nF note; GPIO 34 moves from reserved to in use;
  current functionality "F4".

### Done when

- `idf.py build` succeeds with no compiler warnings from the project's own files.
- Not flashed by the implementer. Bench: turning the pot shows the notification with a
  moving bar and percentage; it disappears 2 s after the pot stops; no flicker with the
  pot at rest; both ends reach 0 % and 100 % (after `VOL_RAW_MIN` / `VOL_RAW_MAX` are set
  from the logged raw values).
