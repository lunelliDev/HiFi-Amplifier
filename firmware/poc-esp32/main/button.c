/*
 * BOOT button module (see button.h, SPEC.md F3 step 2).
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>

#include "driver/gpio.h"

#include "button.h"
#include "poc_config.h"

static bool s_have_ref;   /* false until the first sample after init */
static bool s_pressed;    /* last sampled state */

void button_init(void)
{
    const gpio_config_t cfg = {
        .pin_bit_mask = 1ULL << PIN_BUTTON,
        .mode         = GPIO_MODE_INPUT,
        .pull_up_en   = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type    = GPIO_INTR_DISABLE,
    };
    gpio_config(&cfg);

    s_have_ref = false;
    s_pressed  = false;
}

bool button_poll(uint32_t now_ms)
{
    (void)now_ms;   /* reserved for the debounce (SPEC.md F3 step 2) */

    const bool pressed = (gpio_get_level(PIN_BUTTON) == BUTTON_ACTIVE_LEVEL);

    if (!s_have_ref) {
        s_have_ref = true;
        s_pressed  = pressed;
        return false;
    }
    if (pressed == s_pressed) {
        return false;
    }

    s_pressed = pressed;
    return pressed;   /* only the released -> pressed edge is reported */
}
