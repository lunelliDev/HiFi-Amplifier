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
