/*
 * Input change sequence (see input_ctrl.h, SPEC.md F3 step 4a).
 * Base: the legacy PoC state machine ST_RUN / ST_BREAK / ST_SETTLE in
 * firmware/poc/src/main.c. Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>

#include "esp_log.h"

#include "bt_audio.h"
#include "glyphs_custom.h"
#include "input_ctrl.h"
#include "poc_config.h"
#include "relay.h"
#include "status.h"

static const char *TAG = "poc";

typedef enum {
    IC_IDLE,      /* nothing pending */
    IC_MUTING,    /* output muted, waiting T_MUTE_MS before the relay moves */
    IC_SETTLING   /* relay moved, waiting T_SETTLE_MS before unmuting */
} ic_state_t;

static ic_state_t     s_state = IC_IDLE;
static status_input_t s_target = INPUT_JACK;
static uint32_t       s_enter_ms;

static void enter(ic_state_t state, uint32_t now_ms)
{
    s_state    = state;
    s_enter_ms = now_ms;
}

static void log_input(status_input_t input)
{
    if (input == INPUT_BT) {
        ESP_LOGI(TAG, "input -> BT");
    } else {
        ESP_LOGI(TAG, "input -> JACK");
    }
}

void input_ctrl_init(status_input_t initial, uint32_t now_ms)
{
    s_target = initial;
    bt_audio_set_mute(true);
    relay_set(initial == INPUT_BT);
    enter(IC_SETTLING, now_ms);
}

void input_ctrl_toggle(uint32_t now_ms)
{
    status_snapshot_t snap;
    status_get(&snap);

    /* The other input of the current one; during a sequence the current one is the
     * target of the sequence already running. */
    const status_input_t target = (snap.input == INPUT_JACK) ? INPUT_BT : INPUT_JACK;

    s_target = target;
    status_set_input(target);   /* the indicator follows at once */
    if (target == INPUT_BT) {
        status_notify("Source:", GLYPH_BT_STR " Bluetooth");
    } else {
        status_notify("Source:", "Jack");
    }
    bt_audio_set_mute(true);
    log_input(target);
    enter(IC_MUTING, now_ms);
}

void input_ctrl_poll(uint32_t now_ms)
{
    /* Unsigned difference: wrap-safe, as in the legacy PoC. */
    switch (s_state) {
    case IC_IDLE:
        break;

    case IC_MUTING:
        if ((now_ms - s_enter_ms) >= (uint32_t)T_MUTE_MS) {
            relay_set(s_target == INPUT_BT);
            enter(IC_SETTLING, now_ms);
        }
        break;

    case IC_SETTLING:
        if ((now_ms - s_enter_ms) >= (uint32_t)T_SETTLE_MS) {
            if (s_target == INPUT_BT) {
                bt_audio_set_mute(false);
            }
            enter(IC_IDLE, now_ms);
        }
        break;
    }
}
