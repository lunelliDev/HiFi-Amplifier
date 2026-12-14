# ESP32 PoC (amp_poc)

Proof of concept on an ESP32 DevKit (ESP32-D0WD-V3, 4 MB flash, USB-serial
`/dev/ttyUSB0`), ESP-IDF v5.5.0. Not verified on hardware.

Functional specification: [SPEC.md](SPEC.md). Current functionality: F1 (skeleton and heartbeat).

## Build, flash, monitor

```
source /opt/esp-idf/export.sh
cd firmware/poc-esp32
idf.py set-target esp32
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

`sdkconfig.defaults` sets the target, FreeRTOS tick 1000 Hz and disables Bluetooth.

## Pins (F1)

| GPIO | Use | Notes |
| --- | --- | --- |
| 2 | Heartbeat LED (`PIN_HEARTBEAT_LED`) | On-board LED, 1 Hz blink, active high |

Reserved for later functionality (not used in F1):

| Use | GPIO |
| --- | --- |
| Potentiometer (ADC1_CH6) | 34 |
| Relays K1…K4 | 16, 17, 18, 19 |
| I²S to DAC (BCK, WS, DOUT) | 26, 25, 22 |
