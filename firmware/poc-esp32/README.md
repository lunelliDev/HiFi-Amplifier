# ESP32 PoC (amp_poc)

Proof of concept on an ESP32 DevKit (ESP32-D0WD-V3, 4 MB flash, USB-serial
`/dev/ttyUSB0`), ESP-IDF v5.5.0. F1–F4 were checked on the bench on 2026-12-14, except the
relay click test, which needs a 12 V supply. Session record, decisions and open items:
[WORKLOG.md](WORKLOG.md).

Functional specification: [SPEC.md](SPEC.md). Current functionality: F4 (volume pot watched on GPIO 34, "Volume" notification with a bar and the percentage), on top of F3 step 4b (notification screens: Bluetooth connect / disconnect with the phone name or address, and the input change, shown for 2 s), on top of F3 step 4a (Bluetooth A2DP sink, mono mix on the internal DAC, GPIO 25; every input change mutes, switches the relay and unmutes), on top of F3 step 3 (relay 1 follows the input: jack = off, Bluetooth = on; mono), F3 step 2 (BOOT button switches the input, shown on the OLED), F3 step 1 (input indicator), F1 (skeleton and heartbeat) and F2 rev. 2 (I²C OLED status display, 2 lines, Terminus 8 × 16 bold font).

## Build, flash, monitor

```
source /opt/esp-idf/export.sh
cd firmware/poc-esp32
idf.py set-target esp32
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

`sdkconfig.defaults` sets the target, FreeRTOS tick 1000 Hz, the Classic Bluetooth A2DP
sink (Bluedroid, no BLE), the internal DAC without 16-bit alignment and the 4 MB single
large-app partition table. Delete `sdkconfig` after changing the defaults.

## Pins (F1–F4)

| GPIO | Use | Notes |
| --- | --- | --- |
| 0 | BOOT button (`PIN_BUTTON`) | DevKit BOOT button, active low, internal pull-up, no software debounce yet; strapping pin at reset only |
| 2 | Heartbeat LED (`PIN_HEARTBEAT_LED`) | On-board LED, 1 Hz blink, active high |
| 16 | Relay 1 In1 (`PIN_RELAY`) | SRD-12VDC-SL-C module, active low; off = jack, on = Bluetooth |
| 25 | DAC output, channel 0 (`PIN_DAC_OUT`) | Internal DAC, mono mix of the Bluetooth stream; reaches the amplifier only through relay 1 NO (see below) |
| 21 | I²C SDA (`PIN_I2C_SDA`) | OLED, internal pull-up enabled, 400 kHz |
| 22 | I²C SCL (`PIN_I2C_SCL`) | OLED, internal pull-up enabled |
| 34 | Volume pot wiper, ADC1 channel 6 (`PIN_VOLUME`) | Input only, no pulls; see the volume section (F4) |

OLED: 0.91″ SSD1306 128 × 32, I²C address 0x3C, 3.3 V. The screen shows two text lines
of 16 characters: project and version, then state, uptime and the selected input in the
last column (`J` = jack, Bluetooth symbol = Bluetooth). The input starts as the jack at
boot; each short press of the BOOT button switches it (not stored, reset returns to jack). The heartbeat LED still blinks at 1 Hz but is not shown.
If the panel does not answer at boot, the firmware logs a warning and runs
without it.

The font is Terminus Font bold 8 × 16 (SIL Open Font License 1.1). `main/font8x16.c` is
generated from `/usr/share/kbd/consolefonts/ter-116b.psf.gz` by `tools/gen_font8x16.py`
and committed; the licence text is in `licenses/Terminus-Font-OFL.txt`.

Reserved for later functionality: none listed yet.

GPIO 17, 18 and 19 (relays K2…K4) and the former I²S reservation (26, 25, 27) are released;
GPIO 25 is now the DAC output (F3 step 4a).

### Bluetooth (F3 step 4a)

- Device name `amp_poc`. Connectable and discoverable at all times, whatever the input.
- Pairing: Secure Simple Pairing with no IO (no PIN); legacy pairing uses the fixed PIN `1234`.
- Pairings are kept in NVS. If NVS needs erasing at boot, the firmware logs it and the
  pairings are lost.
- Audio: 16-bit stereo from the phone → mono `(L + R) / 2` → 8-bit → internal DAC channel 0
  (GPIO 25) at the stream rate (44.1 or 48 kHz). The DAC is only reconfigured when the
  stream rate changes.
- Muted at boot. Each input change mutes the output for 20 ms, switches the relay, waits
  30 ms, then unmutes only for Bluetooth.

#### DAC output wiring

GPIO 25 → 1–10 µF coupling capacitor → relay 1 NO (the relay contact that is closed when
Bluetooth is selected). The DAC sits at about 1.65 V DC and swings about 1 V RMS, hotter
than line level: add a divider between the capacitor and the amplifier input if it clips.

### Volume pot (F4)

The ESP32 watches a 20 kΩ linear potentiometer on GPIO 34 and shows its position. It never
touches the audio: the pot is for later use, with a ganged section on the audio path.

| Pot pin | Connect to |
| --- | --- |
| One end | 3V3 |
| Other end | GND |
| Wiper | GPIO 34 (ADC1 channel 6) |

Fit **100 nF from the wiper to GND**: the pot's source impedance reaches 5 kΩ at mid-travel,
too high for the ADC's sampling capacitor, and the capacitor also reduces noise.

The wiper is sampled every 5 ms (12-bit, 12 dB attenuation, IIR filter α = 1/8). The first
value after boot is taken silently. Each change of 2 % or more (and reaching 0 % or 100 %)
is logged as `volume NN% (raw RRRR)` and shown as a `Volume` notification: a 10-cell bar
and the percentage. The raw range (`VOL_RAW_MIN` 0, `VOL_RAW_MAX` 4095) is a default to set
on the bench from the logged raw values.

### Notifications (F3 step 4b)

A notification replaces the status screen on the OLED for 2 s, then the status screen
returns. A new notification replaces the current one and restarts the 2 s.

| Event | Line 0 | Line 1 |
| --- | --- | --- |
| Phone connects | `BT connected` | Phone's name, or its address if the name is not known yet |
| Phone disconnects | `BT disconnected` | Phone's name, or its address |
| BOOT button changes the input | `Source:` | `Jack`, or the Bluetooth glyph + ` Bluetooth` |

The phone name comes from the pairing, or from a remote name request on each A2DP
connection (so a phone that is already paired shows its name too). Names are cut to 16
characters. The address is shown without colons (12 hex digits, e.g. `3c5a1b2d4e5f`) because
the full `xx:xx:xx:xx:xx:xx` form does not fit a line.

### Relay module (F3 step 3)

2-channel module, Songle SRD-12VDC-SL-C relays (12 V coils), PC817 inputs, active low.
Only relay 1 (In1) is used.

**Remove the JD-VCC jumper.** With the jumper fitted and the coil supply at 12 V, an
undriven GPIO is pulled to about 10 V and current flows through the ESP32 pin's protection
diode.

| Module pin | Connect to |
| --- | --- |
| JD-VCC (3-pin header) | +12 V supply (relay coils) |
| GND (3-pin header) | 12 V supply ground |
| VCC (4-pin header) | ESP32 3V3 |
| GND (4-pin header) | ESP32 GND |
| In1 | GPIO 16 |
| In2 | not connected |

Contacts (mono): COM → amplifier / headphone input; NC (relay off) → jack; NO (relay on) →
ESP32 DAC output (GPIO 25, through a coupling capacitor, see the Bluetooth section). Relay off is the default at
boot, reset and when the ESP32 is unpowered. These are power relays; their contacts may be
noisy on low-level audio.
