/*
 * Relay module (see relay.h, SPEC.md F3 step 3).
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>

#include "driver/gpio.h"
#include "esp_log.h"

#include "poc_config.h"
#include "relay.h"

static const char *TAG = "poc";

#define RELAY_ON_LEVEL   ((uint32_t)RELAY_ACTIVE_LEVEL)
#define RELAY_OFF_LEVEL  ((uint32_t)(RELAY_ACTIVE_LEVEL ? 0 : 1))

static bool s_on;

static void relay_write(bool on)
{
    gpio_set_level(PIN_RELAY, on ? RELAY_ON_LEVEL : RELAY_OFF_LEVEL);
}

void relay_init(void)
{
    /* Drive the relay off before the pin becomes an output. */
    gpio_set_level(PIN_RELAY, RELAY_OFF_LEVEL);

    const gpio_config_t cfg = {
        .pin_bit_mask = 1ULL << PIN_RELAY,
        .mode         = GPIO_MODE_OUTPUT,
        .pull_up_en   = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type    = GPIO_INTR_DISABLE,
    };
    gpio_config(&cfg);

    s_on = false;
}

void relay_set(bool on)
{
    if (on == s_on) {
        return;
    }

    s_on = on;
    relay_write(on);

    if (on) {
        ESP_LOGI(TAG, "relay -> BT (on)");
    } else {
        ESP_LOGI(TAG, "relay -> JACK (off)");
    }
}
