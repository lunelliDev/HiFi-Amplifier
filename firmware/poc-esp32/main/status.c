/*
 * Shared device status (see status.h).
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>

#include "freertos/FreeRTOS.h"

#include "status.h"

/* Writer (loop task) and reader (display task) may run on different cores. */
static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED;

static status_state_t s_state    = STATUS_BOOT;
static status_input_t s_input    = INPUT_JACK;
static bool           s_hb_led_on = false;
static uint32_t       s_version  = 0;

void status_set_state(status_state_t state)
{
    portENTER_CRITICAL(&s_mux);
    if (s_state != state) {
        s_state = state;
        s_version++;
    }
    portEXIT_CRITICAL(&s_mux);
}

void status_set_input(status_input_t input)
{
    portENTER_CRITICAL(&s_mux);
    if (s_input != input) {
        s_input = input;
        s_version++;
    }
    portEXIT_CRITICAL(&s_mux);
}

/* The heartbeat is not displayed (F3 step 1), so it does not bump the version: a
 * heartbeat toggle must not cause a display redraw. */
void status_set_hb_led(bool on)
{
    portENTER_CRITICAL(&s_mux);
    s_hb_led_on = on;
    portEXIT_CRITICAL(&s_mux);
}

void status_get(status_snapshot_t *out)
{
    portENTER_CRITICAL(&s_mux);
    out->state     = s_state;
    out->input     = s_input;
    out->hb_led_on = s_hb_led_on;
    out->version   = s_version;
    portEXIT_CRITICAL(&s_mux);
}
