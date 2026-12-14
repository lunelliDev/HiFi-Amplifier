/*
 * Shared device status (see status.h).
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>

#include <string.h>

#include "esp_timer.h"
#include "freertos/FreeRTOS.h"

#include "poc_config.h"
#include "status.h"

/* Writer (loop task) and reader (display task) may run on different cores. */
static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED;

static status_state_t s_state    = STATUS_BOOT;
static status_input_t s_input    = INPUT_JACK;
static bool           s_hb_led_on = false;
static uint8_t        s_volume_pct = 0;
static uint32_t       s_version  = 0;

static char           s_notify_line0[STATUS_NOTIFY_CHARS + 1];
static char           s_notify_line1[STATUS_NOTIFY_CHARS + 1];
static uint32_t       s_notify_post_ms = 0;
static uint32_t       s_notify_seq     = 0;

static uint32_t now_ms(void)
{
    return (uint32_t)(esp_timer_get_time() / 1000);
}

/* Copies at most STATUS_NOTIFY_CHARS characters and always terminates. NULL gives "". */
static void copy_line(char *dst, const char *src)
{
    if (src == NULL) {
        src = "";
    }
    strncpy(dst, src, STATUS_NOTIFY_CHARS);
    dst[STATUS_NOTIFY_CHARS] = '\0';
}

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

void status_set_volume(uint8_t pct)
{
    portENTER_CRITICAL(&s_mux);
    if (s_volume_pct != pct) {
        s_volume_pct = pct;
        s_version++;
    }
    portEXIT_CRITICAL(&s_mux);
}

uint32_t status_notify(const char *line0, const char *line1)
{
    /* Copied before the critical section: the strings may come from any task. */
    char     c0[STATUS_NOTIFY_CHARS + 1];
    char     c1[STATUS_NOTIFY_CHARS + 1];
    copy_line(c0, line0);
    copy_line(c1, line1);
    const uint32_t post = now_ms();

    portENTER_CRITICAL(&s_mux);
    memcpy(s_notify_line0, c0, sizeof(c0));
    memcpy(s_notify_line1, c1, sizeof(c1));
    s_notify_post_ms = post;
    s_notify_seq++;
    if (s_notify_seq == 0) {        /* wrap: 0 means "no notification" */
        s_notify_seq = 1;
    }
    s_version++;
    const uint32_t seq = s_notify_seq;
    portEXIT_CRITICAL(&s_mux);

    return seq;
}

bool status_notify_update_line1(uint32_t seq, const char *line1)
{
    char c1[STATUS_NOTIFY_CHARS + 1];
    copy_line(c1, line1);
    const uint32_t now = now_ms();

    bool updated = false;
    portENTER_CRITICAL(&s_mux);
    if (seq != 0 && seq == s_notify_seq && (now - s_notify_post_ms) < (uint32_t)NOTIFY_MS) {
        memcpy(s_notify_line1, c1, sizeof(c1));
        s_version++;
        updated = true;
    }
    portEXIT_CRITICAL(&s_mux);

    return updated;
}

void status_get(status_snapshot_t *out)
{
    portENTER_CRITICAL(&s_mux);
    out->state          = s_state;
    out->input          = s_input;
    out->hb_led_on      = s_hb_led_on;
    out->volume_pct     = s_volume_pct;
    out->version        = s_version;
    memcpy(out->notify_line0, s_notify_line0, sizeof(s_notify_line0));
    memcpy(out->notify_line1, s_notify_line1, sizeof(s_notify_line1));
    out->notify_post_ms = s_notify_post_ms;
    out->notify_seq     = s_notify_seq;
    portEXIT_CRITICAL(&s_mux);
}
