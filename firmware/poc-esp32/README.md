# ESP32 PoC (amp_poc)

Proof of concept on an ESP32 DevKit (ESP32-D0WD-V3, 4 MB flash, USB-serial
`/dev/ttyUSB0`), ESP-IDF v5.5.0. Not verified on hardware.

Functional specification: [SPEC.md](SPEC.md). Current functionality: F3 step 2 (BOOT button switches the input, shown on the OLED), on top of F3 step 1 (input indicator), F1 (skeleton and heartbeat) and F2 rev. 2 (I²C OLED status display, 2 lines, Terminus 8 × 16 bold font). F1 (skeleton and heartbeat) and F2 rev. 2 (I²C OLED status display, 2 lines, Terminus 8 × 16 bold font).

## Build, flash, monitor

```
source /opt/esp-idf/export.sh
cd firmware/poc-esp32
idf.py set-target esp32
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

`sdkconfig.defaults` sets the target, FreeRTOS tick 1000 Hz and disables Bluetooth.

## Pins (F1, F2, F3)

| GPIO | Use | Notes |
| --- | --- | --- |
| 0 | BOOT button (`PIN_BUTTON`) | DevKit BOOT button, active low, internal pull-up, no software debounce yet; strapping pin at reset only |
| 2 | Heartbeat LED (`PIN_HEARTBEAT_LED`) | On-board LED, 1 Hz blink, active high |
| 21 | I²C SDA (`PIN_I2C_SDA`) | OLED, internal pull-up enabled, 400 kHz |
| 22 | I²C SCL (`PIN_I2C_SCL`) | OLED, internal pull-up enabled |

OLED: 0.91″ SSD1306 128 × 32, I²C address 0x3C, 3.3 V. The screen shows two text lines
of 16 characters: project and version, then state, uptime and the selected input in the
last column (`J` = jack, Bluetooth symbol = Bluetooth). The input starts as the jack at
boot; each short press of the BOOT button switches it (not stored, reset returns to jack). The heartbeat LED still blinks at 1 Hz but is not shown.
If the panel does not answer at boot, the firmware logs a warning and runs
without it.

The font is Terminus Font bold 8 × 16 (SIL Open Font License 1.1). `main/font8x16.c` is
generated from `/usr/share/kbd/consolefonts/ter-116b.psf.gz` by `tools/gen_font8x16.py`
and committed; the licence text is in `licenses/Terminus-Font-OFL.txt`.

Reserved for later functionality (not used in F1 or F2):

| Use | GPIO |
| --- | --- |
| Potentiometer (ADC1_CH6) | 34 |
| Relays K1…K4 | 16, 17, 18, 19 |
| I²S to DAC (BCK, WS, DOUT) | 26, 25, **27** (DOUT moved from 22, now SCL) |
