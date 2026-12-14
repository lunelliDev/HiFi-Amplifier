/*
 * PoC #1 - ESP32 DevKit (ESP-IDF v5.5.0).
 *
 *  F1: skeleton + heartbeat.
 *  - Boot log line (tag "poc").
 *  - Heartbeat on GPIO 2 (on-board LED), 1 Hz, driven from the super-loop.
 *  F2: I2C OLED status display (SSD1306 on GPIO 21/22). Optional: if the panel
 *  does not answer, the firmware runs without it.
 *  F3 step 1: input indicator on the OLED (column 15 of line 1: J = jack, BT glyph).
 *  F3 step 2: BOOT button (GPIO 0) switches the input Jack <-> Bluetooth on each press.
 *  F3 step 3: relay 1 (GPIO 16) follows the input: jack = off, Bluetooth = on.
 *
 * Structure mirrors the legacy STM32 PoC (firmware/poc/src/main.c): one
 * cooperative 1 ms loop, wrap-safe scheduling, no blocking waits.
 * Not verified on hardware.
 */

#include <stdint.h>

#include "esp_chip_info.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "button.h"
#include "display.h"
#include "heartbeat.h"
#include "poc_config.h"
#include "relay.h"
#include "status.h"

static const char *TAG = "poc";

/* ---------------- Time base ---------------- */
static uint32_t now_ms(void)
{
    return (uint32_t)(esp_timer_get_time() / 1000);
}

/* ---------------- Boot ---------------- */
static void log_boot_info(void)
{
    esp_chip_info_t info;
    esp_chip_info(&info);

    const char *model = (info.model == CHIP_ESP32) ? "ESP32" : "unknown";

    ESP_LOGI(TAG, "%s: chip %s rev %u.%u, %u core(s), ESP-IDF %s",
             POC_PROJECT_NAME, model,
             (unsigned)(info.revision / 100u), (unsigned)(info.revision % 100u),
             (unsigned)info.cores, esp_get_idf_version());
}

/* ---------------- Input ---------------- */
/* The single place where the input changes. Later steps add the mute -> switch ->
 * settle -> unmute sequence here. */
static void apply_input(status_input_t input)
{
    status_set_input(input);
    relay_set(input == INPUT_BT);
    if (input == INPUT_BT) {
        ESP_LOGI(TAG, "input -> BT");
    } else {
        ESP_LOGI(TAG, "input -> JACK");
    }
}

/* ---------------- Super-loop ---------------- */
static void poc_loop(void *arg)
{
    (void)arg;

    heartbeat_init(now_ms());
    button_init();
    relay_init();
    relay_set(POC_DEFAULT_INPUT == INPUT_BT);
    status_set_state(STATUS_RUN);

    for (;;) {
        const uint32_t t = now_ms();

        heartbeat_poll(t);

        if (button_poll(t)) {
            status_snapshot_t snap;
            status_get(&snap);
            apply_input((snap.input == INPUT_JACK) ? INPUT_BT : INPUT_JACK);
        }

        vTaskDelay(pdMS_TO_TICKS(POC_LOOP_PERIOD_MS));
    }
}

void app_main(void)
{
    log_boot_info();

    status_set_state(STATUS_BOOT);
    status_set_input(POC_DEFAULT_INPUT);

    esp_err_t err = display_init();
    if (err == ESP_OK) {
        err = display_start();
    }
    if (err != ESP_OK) {
        ESP_LOGW(TAG, "display not found, continuing without it");
        ESP_LOGW(TAG, "display error: %s", esp_err_to_name(err));
    }

    BaseType_t ok = xTaskCreate(poc_loop, POC_LOOP_TASK_NAME,
                                POC_LOOP_STACK_BYTES / sizeof(StackType_t),
                                NULL, POC_LOOP_PRIORITY, NULL);
    if (ok != pdPASS) {
        ESP_LOGE(TAG, "failed to create %s task", POC_LOOP_TASK_NAME);
    }
}
