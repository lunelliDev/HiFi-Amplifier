# Hi-Fi Stereo Amplifier — ESP32 Proof of Concept Application Note Rev. 0.1

**A mono two-input control prototype on an ESP32: input switching with a mute sequence, Bluetooth audio, a status display and a watched volume control**

| Item | Value |
| --- | --- |
| Document | Hi-Fi Stereo Amplifier — ESP32 Proof of Concept Application Note |
| Revision | 0.1 |
| Date | December 14, 2026 |
| Author | Cristian Camilo Osorio Mesa |
| Firmware | `firmware/poc-esp32/` (project `amp_poc`), branch `poc/esp32`, commit `e0eff41` (functions F1–F4) |
| Status | Prototype built and checked on the bench, by eye and ear. Nothing was measured with instruments. |

**Sources.** The PoC functional specification (`firmware/poc-esp32/SPEC.md`), the PoC README and work log (`README.md`, `WORKLOG.md`), the PoC source code at commit `e0eff41`, and, for the comparison in §9, Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 and Firmware Specifications Rev. 0.2. Where this note and the PoC specification differ, the specification is right.

**How to read the status words.** *Checked on the bench* means that the user watched the behaviour on the board (screen, LEDs, sound from a phone) and saw it work as specified. It is not a measurement and not a verification of any product requirement. *Open* means the check has not been done yet.

---

## 1. Summary

The proof of concept (PoC) tests the control ideas of the amplifier's firmware on cheap bench hardware before the product's control board exists. It is a **mono** prototype with two inputs:

- **Jack:** an analog 3.5 mm input, passed through a relay contact.
- **Bluetooth:** the ESP32 itself is an A2DP sink. It mixes the stream to mono and plays it on its internal 8-bit DAC.

A push button switches between the two inputs. Every change runs the same sequence as the product: **mute → wait → switch the relay → settle → unmute**. A 128 × 32 OLED shows the state, the uptime and the selected input. Short notification screens report Bluetooth connections, input changes and the volume position. The volume potentiometer is **read only**: like the product MCU, the ESP32 reads a control and never sets the audio level.

The PoC runs on an ESP32 DevKit instead of the earlier STM32 Nucleo-L476RG PoC, because it needs few GPIOs and the ESP32 has Bluetooth built in. This choice concerns the PoC only. The product MCU stays the STM32G0C1ME (Hardware Specifications §10).

Functions F1–F4 were built and checked on the bench on 2026-12-14. One check is open: the relay click test needs a 12 V supply.

---

## 2. Hardware

### 2.1 Block diagram

```
                       +----------------------------- ESP32 DevKit ------------------------------+
  Phone ~~ Bluetooth ~~>| A2DP sink -> mono (L+R)/2 -> 8-bit -> DAC ch0 (GPIO 25) ---------------+-->| C 1-10 uF |--+
                       |                                                                          |                 |
  BOOT button --------->| GPIO 0   input toggle                                                    |                 v
  Volume pot wiper ---->| GPIO 34  ADC1 ch6 (read only)                                           |        NO  +-----------+
  OLED SSD1306 <=======>| GPIO 21/22  I2C 400 kHz                                                 |  Jack ->NC  | Relay 1   |-- COM --> amplifier /
  Heartbeat LED <-------| GPIO 2                                                                  |             | SRD-12VDC |           headphone input
                       | GPIO 16 ------------------------------------------------ In1 (active low)|------------>| (module)  |
                       +--------------------------------------------------------------------------+             +-----------+
                                                                                                                  ^ JD-VCC +12 V (coils)
```

Relay off (NC) connects the jack; relay on (NO) connects the ESP32 DAC. Relay off is the state at boot, at reset and with the ESP32 unpowered, so the analog input is the fail-safe default.

### 2.2 Parts

| Item | Part | Notes |
| --- | --- | --- |
| Controller | ESP32 DevKit: ESP32-D0WD-V3 rev 3.1, dual core, Classic BT + BLE, 4 MB flash, CH340 USB-serial | User LED on GPIO 2 |
| Display | 0.91″ SSD1306 OLED, 128 × 32, I²C address 0x3C, 3.3 V | |
| Input button | DevKit BOOT button (GPIO 0) | Strapping pin at reset only |
| Relay module | 2-channel, Songle SRD-12VDC-SL-C (12 V coils), PC817 optocoupler inputs, active low | Only relay 1 used. Power relays: their contacts may be noisy on low-level audio, accepted for a PoC (the product uses signal relays) |
| Audio output | ESP32 internal DAC, channel 0, 8-bit | ≈ 1.65 V DC bias, ≈ 1 V RMS swing |
| Volume pot | 20 kΩ linear | 100 nF from the wiper to GND |

### 2.3 Pin map

| GPIO | Signal | Direction | Notes |
| --- | --- | --- | --- |
| 0 | BOOT button | In | Active low, internal pull-up, no software debounce |
| 2 | Heartbeat LED | Out | 1 Hz, active high |
| 16 | Relay 1 In1 | Out | Active low; the off level is written before the pin becomes an output |
| 21 / 22 | I²C SDA / SCL | I/O | Internal pull-ups enabled, 400 kHz |
| 25 | DAC channel 0 | Out (analog) | Mono Bluetooth audio |
| 34 | Volume wiper, ADC1 channel 6 | In (analog) | Input-only pin, no pulls |

### 2.4 Wiring notes

**Relay module: remove the JD-VCC jumper.** The module has two headers. Wire them as follows:

| Module pin | Connect to |
| --- | --- |
| JD-VCC (3-pin header) | +12 V (relay coils) |
| GND (3-pin header) | 12 V supply ground |
| VCC (4-pin header) | ESP32 3V3 |
| GND (4-pin header) | ESP32 GND |
| In1 | GPIO 16 |

With the jumper fitted and 12 V on the coils, an undriven GPIO (during reset or flashing) is pulled to about 10 V and current flows through the ESP32 pin's protection diode. With VCC at 5 V, a 3.3 V high may not turn the input off. With the jumper removed, the PC817 LED runs from 3V3 and the coils from 12 V, isolated from each other.

**DAC output.** GPIO 25 → 1–10 µF coupling capacitor → relay 1 NO. The DAC output is hotter than line level. Add a resistive divider between the capacitor and the amplifier input if the input clips.

**Volume pot.** One end goes to 3V3, the other to GND and the wiper to GPIO 34. The pot's source impedance reaches 5 kΩ at mid-travel, which is high for the ESP32 ADC's sampling capacitor. The 100 nF capacitor from the wiper to GND supplies the sampling charge and also reduces noise.

---

## 3. Firmware architecture

### 3.1 Platform

ESP-IDF v5.5.0 (FreeRTOS, 1 kHz tick), target `esp32`, in C. It uses only the ESP-IDF drivers: GPIO, the new I²C master driver, `esp_lcd` SSD1306, one-shot ADC, continuous DAC and Bluedroid. There are no external components and no graphics library. Every pin, timing and task constant is a `#define` in `main/poc_config.h`.

### 3.2 Tasks

The structure keeps the legacy Nucleo PoC's super-loop. One task runs a cooperative 1 ms loop and polls every module. Each module schedules itself against a millisecond time base, with wrap-safe comparisons (`(int32_t)(t − next) ≥ 0`), and never blocks. Work that can block (I²C transfers, Bluetooth, DMA) runs in its own task.

| Task | Priority | Period / trigger | Work |
| --- | --- | --- | --- |
| `poc_loop` | 5 | 1 ms | Heartbeat, button, input-change state machine, volume sampling |
| `display` | 3 | 200 ms (≤ 5 Hz) | Redraws and sends a frame only when the status changed or the uptime second changed |
| `bt_app` | 10 | A2DP / GAP events | Connection and audio state, sample-rate changes, phone name, notifications |
| `bt_dac` | 12 | Ring buffer data | Writes 8-bit samples to the DAC DMA; blocks on the DMA, so it never spins |

The display task runs below the loop, so a full-frame I²C transfer cannot delay the 1 ms loop. The DAC writer runs above it, so audio is not starved.

### 3.3 Modules

| Module | Role |
| --- | --- |
| `main.c` | Boot log, start-up order, task creation, the 1 ms loop |
| `status.c/.h` | Shared state: device state, input, volume, last notification. Writers use setters, and the display reads a consistent snapshot. A FreeRTOS critical section protects it because the tasks run on two cores |
| `display.c/.h` | Panel init, 512-byte frame buffer, 8 × 16 text renderer, status and notification screens |
| `font8x16.c/.h` | Terminus bold 8 × 16 (SIL OFL 1.1), generated by `tools/gen_font8x16.py` |
| `glyphs_custom.c/.h` | Custom glyphs: `\x01` Bluetooth symbol, `\x02` / `\x03` bar cell full / empty |
| `heartbeat.c/.h` | 1 Hz LED |
| `button.c/.h` | Press-edge detection on the BOOT button |
| `relay.c/.h` | Relay 1 output, safe level first |
| `input_ctrl.c/.h` | Input-change state machine (§5) |
| `bt_audio.c/.h` | A2DP sink, mono conversion, mute, phone-name cache, Bluetooth notifications |
| `volume.c/.h` | ADC sampling, filter, percent, hysteresis, volume notification |

### 3.4 Start-up order

1. `app_main` logs the project, chip revision, core count and ESP-IDF version.
2. The status is set to BOOT and the input to the default (Jack).
3. Display init. If the panel does not answer, the firmware logs a warning and runs without it.
4. Bluetooth init (NVS first, so pairings persist). If any step fails, the firmware logs a warning and runs without Bluetooth; the jack path, display, button, relay and volume still work.
5. The `poc_loop` task starts: heartbeat, button, volume (an ADC failure only disables the volume), relay (off level before the pin becomes an output). Then the input state machine starts for the default input, muted. The status becomes RUN.

Each peripheral failure removes only that function and never blocks the analog path. This is the same rule as the product (FW-ERR-002, FW-DISPLAY-006).

---

## 4. Display

### 4.1 Panel and text

The SSD1306 is driven at its real size, 128 × 32, mirrored in x and y. The panel stays powered across ESP32 resets and keeps its registers, so after init the firmware also writes display offset 0 and start line 0. Text uses an 8 × 16 cell, which gives **2 lines × 16 characters**.

### 4.2 Status screen

| Line | Content | Example |
| --- | --- | --- |
| 0 | Project and firmware version (git describe) | `amp_poc e0eff41` |
| 1 | State (5 columns), uptime hh:mm:ss, input in column 15 | `RUN  00:12:34  J` |

The input indicator is `J` for the jack or the Bluetooth glyph. The heartbeat LED keeps blinking but is not shown on the screen: the counting uptime already shows that the firmware is alive.

### 4.3 Notification screens

A notification replaces the status screen for 2 s (`NOTIFY_MS`). A new notification replaces the current one and restarts the 2 s. Modules only post text to `status`. All drawing happens in the display task.

| Event | Line 0 | Line 1 |
| --- | --- | --- |
| Phone connects | `BT connected` | Phone name, or its address if the name is not known yet |
| Phone disconnects | `BT disconnected` | Phone name or address |
| Button changes the input | `Source:` | `Jack`, or the Bluetooth glyph + ` Bluetooth` |
| Volume pot moves | `Volume` | 10-cell bar and percentage, e.g. 7 full cells, 3 empty cells and `  65%` |

The phone name comes from pairing, or from a remote-name request on each A2DP connection, so a phone that is already paired is named too. If the name arrives while that phone's "connected" notification is still shown, the firmware updates line 1 in place and does not restart the 2 s. A full address with colons does not fit in 16 characters, so it is shown as 12 hex digits (`3c5a1b2d4e5f`). The display checks expiry once per 200 ms period, so the status screen returns up to 200 ms after the 2 s.

---

## 5. Input switching and the mute sequence

### 5.1 Button

The BOOT button is sampled every 1 ms. A press is a released → pressed change between two consecutive samples. Holding the button does not repeat, and releasing it does nothing. No software debounce was fitted, and the bench showed no double switches. The interface (`button_poll()` returns true once per press) allows a debounce to be added later without changing the callers.

### 5.2 State machine

`input_ctrl` is a non-blocking state machine run from the 1 ms loop. It is based on the legacy PoC's run / break / settle machine.

```
           press: target = other input
           status input = target (indicator changes at once)
           mute, log "input -> ..."
  IDLE ─────────────────────────────────────► MUTING
   ▲                                            │ T_MUTE_MS = 20 ms
   │                                            ▼
   │   unmute if target = Bluetooth     relay = (target == Bluetooth)
   └──────────────────────────────────── SETTLING
                 T_SETTLE_MS = 30 ms

  A press during MUTING or SETTLING restarts the sequence with the new target.
```

Timing of one change from Jack to Bluetooth (mute high = muted; on Jack the Bluetooth path is already muted):

```
  button    ‾‾‾‾\_____________________________________
  mute      ‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾\______
  relay     _____________________/‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾‾
                |<--- 20 ms ---->|<---- 30 ms --->|
              press           relay on            unmute
```

At boot the machine starts muted for the default input. It sets the relay, waits the settle time, and unmutes only if the input is Bluetooth.

### 5.3 What "mute" means in the PoC

The PoC has no hardware mute relay. Mute replaces the Bluetooth samples with mid-scale (128, silence) while the stream keeps flowing, so the phone stays connected and the DAC output does not jump. The jack path is never muted: it passes through the relay contact only. The sequence therefore protects the Bluetooth path while the relay moves, and puts the order of events in place for a hardware mute later.

---

## 6. Bluetooth audio

| Item | Value |
| --- | --- |
| Stack | Bluedroid, Classic BT (BR/EDR) only, A2DP sink; no AVRCP, no BLE |
| Device name | `amp_poc` |
| Visibility | Connectable and discoverable at all times, whatever the input |
| Pairing | Secure Simple Pairing, IO capability none (no PIN); legacy fallback PIN `1234`; pairings kept in NVS |
| Audio path | 16-bit stereo PCM → mono `m = (L + R) / 2` → 8-bit unsigned `(m >> 8) + 128` → 8 KB ring buffer (≈ 170 ms at 48 kHz) → writer task → DAC channel 0 by DMA |
| Sample rate | Rate of the stream (44.1 or 48 kHz). The DAC is reconfigured only when the rate changes |
| Mute | Samples replaced by 128 while muted; muted at boot |

The single-app partition is too small for Bluedroid, so the project uses the 1.5 MB single large-app partition. The image is ≈ 818 KB.

The 8-bit DAC gives about 50 dB of dynamic range in theory (6.02 × 8 + 1.76 dB). That is enough to show the routing and the mute sequence, but far from Hi-Fi. The product uses a PCM5102A on I²S.

---

## 7. Volume watching

The firmware reads the volume pot and shows its position. It never changes the audio. A ganged pot can later carry the audio on its other section without firmware changes. This is the product's model for every control: the MCU reads positions and never sets an audio parameter.

| Step | Value |
| --- | --- |
| ADC | One-shot driver, ADC1 channel 6, 12-bit, 12 dB attenuation, raw counts (no calibration) |
| Sampling | Every 5 ms from the loop |
| Filter | IIR, α = 1/8 (accumulator = filtered × 8, the first sample initialises it), as in the legacy PoC |
| Percent | `(filtered − VOL_RAW_MIN) × 100 / (VOL_RAW_MAX − VOL_RAW_MIN)`, rounded, clamped 0–100; defaults 0 / 4095 |
| Reporting | A new value is reported if it differs by ≥ 2 % from the last one, or if it reaches 0 % or 100 % |
| Boot | After 100 ms of sampling, the first value is taken silently (logged, no notification) |
| Output | Log `volume NN% (raw RRRR)` and a `Volume` notification on each reported change |

Each change restarts the notification, so it stays on screen while the pot moves and disappears 2 s after the last change. The raw value in the log is for setting `VOL_RAW_MIN` / `VOL_RAW_MAX` on the bench.

**Known behaviour:** near the top of the travel the reading flickers between 90 % and 92 %. It comes from DAC noise reaching the ADC. The user accepted it for the PoC, and no fix was made.

---

## 8. Build, flash and bench check

### 8.1 Build and flash

```
source /opt/esp-idf/export.sh
cd firmware/poc-esp32
idf.py set-target esp32
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

`sdkconfig.defaults` sets the target, the 1 kHz FreeRTOS tick, Bluetooth (Bluedroid, BR/EDR, A2DP), the DAC without 16-bit alignment, 4 MB flash and the large-app partition table. Delete the generated `sdkconfig` after changing the defaults. Every function was accepted only after it built with no compiler warnings from the project's own files.

### 8.2 Bench checks (2026-12-14)

| Function | Check | Result |
| --- | --- | --- |
| F1 Skeleton + heartbeat | LED blinks at 1 Hz; boot log line | Checked on the bench |
| F2 OLED status display | Orientation, legible text, state and uptime | Checked on the bench after two revisions (§10) |
| F3.1 Input indicator | `J` and the Bluetooth glyph both drawn correctly | Checked on the bench |
| F3.2 BOOT button | Each press flips the input exactly once; holding changes nothing; quick presses each count | Checked on the bench, no bounce seen |
| F3.3 Relay | Module input LED on with Bluetooth, off with Jack, off after reset | Checked on the bench (input side only) |
| F3.3 Relay contacts | Relay clicks and switches the audio | **Open**: needs 12 V |
| F3.4a Bluetooth audio | Phone finds `amp_poc`, pairs without a PIN, plays with Bluetooth selected, silent with Jack, stays connected across input changes | Checked on the bench |
| F3.4b Notifications | The three notifications, 2 s each | Checked on the bench |
| F4 Volume | Bar and percentage follow the pot; notification disappears 2 s after the pot stops | Checked on the bench; 90 ↔ 92 % flicker accepted |

---

## 9. Relation to the product firmware

The PoC tests the product's control ideas, not its implementation. The table compares it with the Firmware Requirements Rev. 0.2.

| Topic | Product firmware | PoC | Same idea? |
| --- | --- | --- | --- |
| Scheduling | Single-threaded super-loop, 1 ms tick, no RTOS (FW Spec §1) | 1 ms cooperative loop in one FreeRTOS task; display and Bluetooth in their own tasks | Loop: yes. The RTOS is needed by the Bluetooth stack |
| Source change | Mute → t_mute 20 ms → switch → t_settle 50 ms → unmute (FW-INPUT-003, `T_SETTLE_MS` 50 ms) | Mute → 20 ms → relay → 30 ms → unmute | Yes. Settle time is shorter in the PoC |
| Bluetooth unmute | Only when the BT IC reports an A2DP stream (FW-INPUT-005) | On selection; with no stream the output is silence anyway | Simplified |
| Bluetooth visibility | Discoverable 120 s after selection, then connectable only (FW-INPUT-004) | Always discoverable | Simplified |
| Selector input | 4-way selector, 10 ms sampling, 5-sample debounce, one-hot check (FW-INPUT-001/002) | One button toggles two inputs, no debounce | Simplified |
| Audio samples | The MCU never reads, processes or makes audio samples (FW-SCOPE-002) | The ESP32 decodes A2DP and drives the DAC | **No:** the PoC deliberately departs from the product here, because it has no separate Bluetooth IC |
| Controls | The MCU reads control positions, never sets audio parameters | The volume pot is read only | Yes |
| Peripheral failure | Degrade, never block the analog path (FW-ERR-002, FW-DISPLAY-006) | Display, Bluetooth and ADC failures are logged and skipped | Yes |
| Safe outputs at boot | Outputs forced safe first (FW-BOOT-001) | Relay off level written before the pin is an output; muted at boot | Yes |
| Display | 320 × 240 ST7789V-class TFT, status line + calculated EQ curve (HW-DISP-001) | 128 × 32 OLED, status + notifications | Status-line idea only |

The PoC results do not verify any product requirement. They show that the sequences and the module structure work on real hardware and are simple enough to port.

---

## 10. Lessons learned

1. **Identify a display module from a photo early.** The first test could not tell 128 × 64 from 128 × 32. Driving the strip as 128 × 64 showed only every other row, which looked like a font fault and like a hidden top row. A photo settled it (F2 rev. 2).
2. **A 5 × 7 font is unreadable on a 0.91″ panel.** Terminus 8 × 16 bold is clear, at the cost of only two lines.
3. **Reset the panel's own state.** The OLED stays powered across ESP32 resets and keeps offset and start line from earlier runs.
4. **Read the relay module before wiring it.** With the JD-VCC jumper fitted and 12 V coils, the module can back-feed an ESP32 pin.
5. **Specify, then implement, then check, one small step at a time.** Each function was specified in `SPEC.md`, approved, implemented, built without warnings and then checked on the bench before the next one started. Bench findings went back into the specification as revisions.

---

## 11. Limitations and next steps

**Limitations.**

- Mono only; one relay; 8-bit DAC.
- Power relays on an audio signal; no hardware mute.
- No free line left on the 128 × 32 screen for more status. Pages or a smaller font will be decided when a function needs it.
- `VOL_RAW_MIN` / `VOL_RAW_MAX` are still the defaults (0 / 4095).
- No instrument measurements (timing of the mute sequence, DAC noise, switching clicks).

**Next steps.**

1. Relay click and contact test with a 12 V supply.
2. Set the volume end points from the logged raw values.
3. F5, to be defined.

---

## 12. References

PoC: `firmware/poc-esp32/SPEC.md` (functional specification F1–F4), `README.md` (build and wiring), `WORKLOG.md` (session record), legacy Nucleo PoC `firmware/poc/src/main.c` (local only). Project documents (by title): Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 · Firmware Specifications Rev. 0.2 · Hardware Specifications Rev. 0.822. ESP-IDF v5.5.0 example `bluetooth/bluedroid/classic_bt/a2dp_sink`. Terminus Font, SIL Open Font License 1.1.

## Change history

| Revision | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-12-14 | First issue: ESP32 PoC at commit `e0eff41`, functions F1–F4 |
