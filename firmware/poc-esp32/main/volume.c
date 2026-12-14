/*
 * Volume pot watching (see volume.h, SPEC.md F4). Base: the legacy PoC sample_pot() and
 * INIT_WAIT_MS (firmware/poc/src/main.c). Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

#include "esp_adc/adc_oneshot.h"
#include "esp_err.h"
#include "esp_log.h"

#include "glyphs_custom.h"
#include "poc_config.h"
#include "status.h"
#include "volume.h"

static const char *TAG = "poc";

#define VOL_ATTEN     ADC_ATTEN_DB_12
#define VOL_BITWIDTH  ADC_BITWIDTH_12
#define BAR_CELLS     10          /* 10 cells, one per 10 % */

_Static_assert(VOL_RAW_MAX > VOL_RAW_MIN, "VOL_RAW_MAX must be above VOL_RAW_MIN");

static adc_oneshot_unit_handle_t s_adc;
static bool     s_enabled;
static uint32_t s_start_ms;      /* volume_init() time, for the boot wait */
static uint32_t s_next_ms;       /* next sample time */
static uint32_t s_acc;           /* filtered value x 8 (IIR alpha = 1/8, as the legacy code) */
static bool     s_acc_valid;
static uint32_t s_filt;          /* filtered raw count */
static bool     s_reported;      /* false until the boot value is taken */
static uint8_t  s_last_pct;      /* last reported percent */
static bool     s_read_warned;

static uint8_t raw_to_pct(uint32_t raw)
{
    const int32_t span = (int32_t)VOL_RAW_MAX - (int32_t)VOL_RAW_MIN;
    const int32_t num  = (int32_t)raw - (int32_t)VOL_RAW_MIN;

    if (num <= 0) {
        return 0;
    }
    int32_t pct = (num * 100 + span / 2) / span;   /* rounded */
    if (pct > 100) {
        pct = 100;
    }
    return (uint8_t)pct;
}

/* Line 1 of the notification: 10 bar cells, a space, then the percentage in 4 characters.
 * out must hold STATUS_NOTIFY_CHARS + 1 bytes (15 characters + terminator are written). */
static void build_bar_line(uint8_t pct, char *out)
{
    const unsigned filled = (pct + 5u) / 10u;   /* (pct + 5) / 10, rounded */

    for (unsigned i = 0; i < BAR_CELLS; i++) {
        out[i] = (i < filled) ? GLYPH_BAR_FULL_CHAR : GLYPH_BAR_EMPTY_CHAR;
    }
    out[BAR_CELLS] = ' ';
    /* uint8_t argument: at most "255%" (4 characters) + terminator = 5 bytes. */
    snprintf(&out[BAR_CELLS + 1], 5, "%3u%%", (unsigned)pct);
}

static void report(uint8_t pct, bool notify)
{
    s_last_pct = pct;
    s_reported = true;
    status_set_volume(pct);
    ESP_LOGI(TAG, "volume %u%% (raw %u)", (unsigned)pct, (unsigned)s_filt);

    if (notify) {
        char line1[STATUS_NOTIFY_CHARS + 1];
        build_bar_line(pct, line1);
        status_notify("Volume", line1);
    }
}

/* A new value is reported if it differs from the last one by VOL_HYST_PCT or more, or if
 * it is 0 or 100 % and differs from the last one. */
static bool change_reportable(uint8_t pct)
{
    if (pct == s_last_pct) {
        return false;
    }
    const int diff = (int)pct - (int)s_last_pct;
    const int absdiff = (diff < 0) ? -diff : diff;
    if (absdiff >= VOL_HYST_PCT) {
        return true;
    }
    return (pct == 0 || pct == 100);
}

static void sample(uint32_t now_ms)
{
    int raw = 0;
    const esp_err_t err = adc_oneshot_read(s_adc, VOL_ADC_CHANNEL, &raw);
    if (err != ESP_OK) {
        if (!s_read_warned) {
            ESP_LOGW(TAG, "volume read failed: %s", esp_err_to_name(err));
            s_read_warned = true;
        }
        return;
    }

    const uint32_t x = (uint32_t)raw;
    if (!s_acc_valid) {
        s_acc = x * 8u;            /* first sample initialises the filter */
        s_acc_valid = true;
    } else {
        s_acc = s_acc - (s_acc / 8u) + x;
    }
    s_filt = s_acc / 8u;

    const uint8_t pct = raw_to_pct(s_filt);

    if (!s_reported) {
        /* Boot: after the settle time, the first value is taken silently. */
        if ((int32_t)(now_ms - s_start_ms) >= (int32_t)VOL_INIT_WAIT_MS) {
            report(pct, false);
        }
        return;
    }

    if (change_reportable(pct)) {
        report(pct, true);
    }
}

void volume_init(uint32_t now_ms)
{
    s_start_ms   = now_ms;
    s_next_ms    = now_ms;
    s_acc        = 0;
    s_acc_valid  = false;
    s_filt       = 0;
    s_reported   = false;
    s_last_pct   = 0;
    s_read_warned = false;

    const adc_oneshot_unit_init_cfg_t unit_cfg = {
        .unit_id = ADC_UNIT_1,
        .clk_src = ADC_DIGI_CLK_SRC_DEFAULT,
        .ulp_mode = ADC_ULP_MODE_DISABLE,
    };
    esp_err_t err = adc_oneshot_new_unit(&unit_cfg, &s_adc);
    if (err == ESP_OK) {
        const adc_oneshot_chan_cfg_t chan_cfg = {
            .atten    = VOL_ATTEN,
            .bitwidth = VOL_BITWIDTH,
        };
        err = adc_oneshot_config_channel(s_adc, VOL_ADC_CHANNEL, &chan_cfg);
    }
    if (err != ESP_OK) {
        if (s_adc != NULL) {
            adc_oneshot_del_unit(s_adc);
            s_adc = NULL;
        }
        s_enabled = false;
        ESP_LOGW(TAG, "volume pot unavailable, continuing without it");
        ESP_LOGW(TAG, "volume error: %s", esp_err_to_name(err));
        return;
    }
    s_enabled = true;
}

void volume_poll(uint32_t now_ms)
{
    if (!s_enabled) {
        return;
    }
    /* Wrap-safe scheduling, as in the legacy super-loop. */
    if ((int32_t)(now_ms - s_next_ms) >= 0) {
        s_next_ms = now_ms + VOL_SAMPLE_MS;
        sample(now_ms);
    }
}
