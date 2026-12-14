/*
 * Heartbeat module (see heartbeat.h).
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>

#include "driver/gpio.h"

#include "heartbeat.h"
#include "poc_config.h"
#include "status.h"

#define LED_ON_LEVEL   ((uint32_t)HEARTBEAT_ACTIVE_LEVEL)
#define LED_OFF_LEVEL  ((uint32_t)(HEARTBEAT_ACTIVE_LEVEL ? 0 : 1))

static uint32_t s_next_ms;
static bool     s_led_on;

static void led_write(bool on)
{
    gpio_set_level(PIN_HEARTBEAT_LED, on ? LED_ON_LEVEL : LED_OFF_LEVEL);
    s_led_on = on;
    status_set_hb_led(on);
}

void heartbeat_init(uint32_t now_ms)
{
    /* Drive the LED off before the pin becomes an output. */
    gpio_set_level(PIN_HEARTBEAT_LED, LED_OFF_LEVEL);

    const gpio_config_t cfg = {
        .pin_bit_mask = 1ULL << PIN_HEARTBEAT_LED,
        .mode         = GPIO_MODE_OUTPUT,
        .pull_up_en   = GPIO_PULLUP_DISABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type    = GPIO_INTR_DISABLE,
    };
    gpio_config(&cfg);

    s_led_on  = false;
    status_set_hb_led(false);
    s_next_ms = now_ms + HEARTBEAT_HALF_PERIOD_MS;
}

void heartbeat_poll(uint32_t now_ms)
{
    /* Wrap-safe comparison, as in the legacy super-loop. */
    if ((int32_t)(now_ms - s_next_ms) >= 0) {
        s_next_ms = now_ms + HEARTBEAT_HALF_PERIOD_MS;
        led_write(!s_led_on);
    }
}
