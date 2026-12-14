/*
 * Bluetooth A2DP sink on the internal DAC (see bt_audio.h, SPEC.md F3 step 4a).
 *
 * Base: ESP-IDF example bluedroid/classic_bt/a2dp_sink (Bluedroid init, A2DP callbacks,
 * dac_continuous writer behind a ring buffer). Trimmed: no AVRCP, no I2S; mono mix on
 * DAC channel 0 (GPIO 25).
 *
 * Contexts:
 *  - Bluedroid task: a2d_data_cb() converts PCM to 8-bit mono and puts it in the ring
 *    buffer without blocking; a2d_event_cb() copies the event into the app queue.
 *  - bt_app task: connection / audio state, DAC (re)configuration on the stream rate.
 *  - bt_dac task: ring buffer -> dac_continuous_write().
 *  - Loop task: bt_audio_set_mute() only (a volatile flag).
 * Notifications (F3 step 4b): connect / disconnect messages to status_notify(), with
 * the phone name from a one-entry cache (GAP callback or A2DP connect).
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "driver/dac_continuous.h"
#include "esp_a2dp_api.h"
#include "esp_bt.h"
#include "esp_bt_main.h"
#include "esp_err.h"
#include "esp_gap_bt_api.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/ringbuf.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include "nvs.h"
#include "nvs_flash.h"

#include "bt_audio.h"
#include "poc_config.h"
#include "status.h"

#define TRY(what, expr)                                                        \
    do {                                                                       \
        const esp_err_t _err = (expr);                                         \
        if (_err != ESP_OK) {                                                  \
            ESP_LOGE(TAG, "%s failed: %s", (what), esp_err_to_name(_err));     \
            return _err;                                                       \
        }                                                                      \
    } while (0)

static const char *TAG = "bt";

/* Written by the loop task (bt_audio_set_mute), read by the Bluedroid and DAC tasks. */
static volatile bool    s_muted = true;
/* PCM channels of the A2DP stream (1 or 2): set by the app task, read by the data callback. */
static volatile uint8_t s_in_channels = 2;

static RingbufHandle_t         s_ring;              /* 8-bit mono samples */
static QueueHandle_t           s_app_queue;         /* A2DP events, Bluedroid -> app task */
static SemaphoreHandle_t       s_dac_mutex;         /* guards s_dac against reconfiguration */
static dac_continuous_handle_t s_dac;               /* NULL while no SBC stream is configured */
static uint8_t                 s_conv[BT_CONV_CHUNK_BYTES];   /* Bluedroid task only */
static uint8_t                 s_silence[BT_WRITE_CHUNK_BYTES]; /* mid-scale, written while muted */
static uint32_t                s_drops;             /* Bluedroid task only */

typedef struct {
    esp_a2d_cb_event_t event;
    esp_a2d_cb_param_t param;
} a2d_msg_t;

static const char *s_conn_str[] = {"disconnected", "connecting", "connected", "disconnecting"};

static const char *bda_str(const uint8_t *bda, char *buf, size_t size)
{
    snprintf(buf, size, "%02x:%02x:%02x:%02x:%02x:%02x",
             bda[0], bda[1], bda[2], bda[3], bda[4], bda[5]);
    return buf;
}

/* ---------------- Peer name (F3 step 4b) ---------------- */

/* One cached entry {address, name}. Written by the Bluedroid task (GAP callback) and read
 * by the app task (A2DP connect / disconnect), so every access is in this critical
 * section; the name is cut to the 16 characters a notification line holds. The connect
 * notification of the connected peer is tracked too, so a name that arrives later updates
 * its line 1 (s_conn_seq 0 = none). */
static portMUX_TYPE s_peer_mux = portMUX_INITIALIZER_UNLOCKED;
static bool         s_peer_valid = false;
static uint8_t      s_peer_bda[6];
static char         s_peer_name[STATUS_NOTIFY_CHARS + 1];
static uint32_t     s_conn_seq = 0;
static uint8_t      s_conn_bda[6];

/* Line for a peer: its cached name if known, else the address without colons (12
 * characters, so the whole address fits a line). `out` holds STATUS_NOTIFY_CHARS + 1. */
static void peer_label(const uint8_t *bda, char *out)
{
    bool known = false;

    portENTER_CRITICAL(&s_peer_mux);
    if (s_peer_valid && memcmp(s_peer_bda, bda, sizeof(s_peer_bda)) == 0) {
        memcpy(out, s_peer_name, sizeof(s_peer_name));
        known = true;
    }
    portEXIT_CRITICAL(&s_peer_mux);

    if (!known) {
        snprintf(out, STATUS_NOTIFY_CHARS + 1, "%02x%02x%02x%02x%02x%02x",
                 bda[0], bda[1], bda[2], bda[3], bda[4], bda[5]);
    }
}

/* A name arrived for `bda` (pairing or remote name request). Empty names are ignored. If
 * the connect notification of that peer is still active, its line 1 is updated. */
static void peer_name_arrived(const uint8_t *bda, const char *raw)
{
    char name[STATUS_NOTIFY_CHARS + 1];
    strncpy(name, raw, STATUS_NOTIFY_CHARS);
    name[STATUS_NOTIFY_CHARS] = '\0';
    if (name[0] == '\0') {
        return;
    }

    uint32_t seq = 0;
    portENTER_CRITICAL(&s_peer_mux);
    memcpy(s_peer_bda, bda, sizeof(s_peer_bda));
    memcpy(s_peer_name, name, sizeof(s_peer_name));
    s_peer_valid = true;
    if (s_conn_seq != 0 && memcmp(s_conn_bda, bda, sizeof(s_conn_bda)) == 0) {
        seq = s_conn_seq;
    }
    portEXIT_CRITICAL(&s_peer_mux);

    if (seq != 0) {
        status_notify_update_line1(seq, name);
    }
}

static void peer_connected(const uint8_t *bda)
{
    char first[STATUS_NOTIFY_CHARS + 1];
    char now[STATUS_NOTIFY_CHARS + 1];

    portENTER_CRITICAL(&s_peer_mux);
    s_conn_seq = 0;
    memcpy(s_conn_bda, bda, sizeof(s_conn_bda));
    portEXIT_CRITICAL(&s_peer_mux);

    peer_label(bda, first);
    const uint32_t seq = status_notify("BT connected", first);

    portENTER_CRITICAL(&s_peer_mux);
    s_conn_seq = seq;
    portEXIT_CRITICAL(&s_peer_mux);

    /* A name that arrived between the label and the seq above would have been missed. */
    peer_label(bda, now);
    if (strcmp(now, first) != 0) {
        status_notify_update_line1(seq, now);
    }

    /* Name of a phone that is already paired: request it, the result comes in the GAP
     * callback (ESP_BT_GAP_READ_REMOTE_NAME_EVT). */
    esp_bd_addr_t peer;
    memcpy(peer, bda, sizeof(peer));
    const esp_err_t err = esp_bt_gap_read_remote_name(peer);
    if (err != ESP_OK) {
        ESP_LOGW(TAG, "remote name request failed: %s", esp_err_to_name(err));
    }
}

static void peer_disconnected(const uint8_t *bda)
{
    char label[STATUS_NOTIFY_CHARS + 1];

    portENTER_CRITICAL(&s_peer_mux);
    s_conn_seq = 0;   /* the connect notification is over */
    portEXIT_CRITICAL(&s_peer_mux);

    peer_label(bda, label);
    status_notify("BT disconnected", label);
}

/* ---------------- Audio path: Bluedroid task ---------------- */

/* Converts n frames of 16-bit PCM to 8-bit unsigned mono: m = (L + R) / 2 (stereo) or the
 * sample (mono), out = (m >> 8) + 128. While silence is set, writes mid-scale instead. */
static void convert_frames(const uint8_t *src, uint32_t n, uint8_t *dst, bool silence)
{
    if (silence) {
        memset(dst, BT_SILENCE_LEVEL, n);
        return;
    }

    const bool     stereo = (s_in_channels == 2);
    const uint32_t step   = stereo ? 4u : 2u;

    for (uint32_t i = 0; i < n; i++) {
        const uint8_t *f = &src[i * step];
        int32_t m = (int16_t)(f[0] | (f[1] << 8));
        if (stereo) {
            const int32_t r = (int16_t)(f[2] | (f[3] << 8));
            m = (m + r) / 2;
        }
        dst[i] = (uint8_t)((m >> 8) + BT_SILENCE_LEVEL);
    }
}

/* Never blocks: a full ring buffer drops the samples (logged at 1 in 256). */
static void ring_put(const uint8_t *buf, uint32_t n)
{
    if (xRingbufferSend(s_ring, buf, n, 0) != pdTRUE) {
        if ((s_drops % 256u) == 0u) {
            ESP_LOGW(TAG, "audio ring buffer full, samples dropped (%lu so far)",
                     (unsigned long)(s_drops + 1u));
        }
        s_drops++;
    }
}

static void a2d_data_cb(const uint8_t *data, uint32_t len)
{
    const uint32_t step   = (s_in_channels == 2) ? 4u : 2u;
    const uint32_t frames = len / step;
    const bool     silence = s_muted;

    for (uint32_t done = 0; done < frames;) {
        uint32_t n = frames - done;
        if (n > BT_CONV_CHUNK_BYTES) {
            n = BT_CONV_CHUNK_BYTES;
        }
        convert_frames(&data[done * step], n, s_conv, silence);
        ring_put(s_conv, n);
        done += n;
    }
}

/* ---------------- DAC writer task ---------------- */

static void dac_writer_task(void *arg)
{
    (void)arg;

    for (;;) {
        size_t n = 0;
        uint8_t *item = xRingbufferReceiveUpTo(s_ring, &n, pdMS_TO_TICKS(100), BT_WRITE_CHUNK_BYTES);
        if (item == NULL) {
            continue;   /* no data yet */
        }

        /* Samples queued before the mute are replaced by silence at the output. */
        const uint8_t *src = s_muted ? s_silence : item;

        xSemaphoreTake(s_dac_mutex, portMAX_DELAY);
        if (s_dac != NULL) {
            size_t loaded = 0;
            const esp_err_t err = dac_continuous_write(s_dac, (uint8_t *)src, n, &loaded, -1);
            if (err != ESP_OK) {
                ESP_LOGW(TAG, "DAC write failed: %s", esp_err_to_name(err));
            }
        }
        xSemaphoreGive(s_dac_mutex);

        vRingbufferReturnItem(s_ring, item);
    }
}

/* ---------------- DAC configuration: bt_app task ---------------- */

static void dac_close(void)
{
    xSemaphoreTake(s_dac_mutex, portMAX_DELAY);
    if (s_dac != NULL) {
        dac_continuous_disable(s_dac);
        dac_continuous_del_channels(s_dac);
        s_dac = NULL;
    }
    xSemaphoreGive(s_dac_mutex);
}

static void dac_open(uint32_t rate_hz)
{
    dac_close();

    /* offset 0: the driver adds `offset` to every byte, and the samples already carry the
     * +128 mid-scale from the conversion. */
    const dac_continuous_config_t cfg = {
        .chan_mask = DAC_CHANNEL_MASK_CH0,
        .desc_num  = DAC_DESC_NUM,
        .buf_size  = DAC_BUF_BYTES,
        .freq_hz   = rate_hz,
        .offset    = 0,
        .clk_src   = DAC_DIGI_CLK_SRC_DEFAULT,
        .chan_mode = DAC_CHANNEL_MODE_SIMUL,
    };

    dac_continuous_handle_t h = NULL;
    esp_err_t err = dac_continuous_new_channels(&cfg, &h);
    if (err == ESP_OK) {
        err = dac_continuous_enable(h);
    }
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "DAC at %lu Hz failed: %s", (unsigned long)rate_hz, esp_err_to_name(err));
        if (h != NULL) {
            dac_continuous_del_channels(h);
        }
        return;
    }

    xSemaphoreTake(s_dac_mutex, portMAX_DELAY);
    s_dac = h;
    xSemaphoreGive(s_dac_mutex);
}

/* ---------------- A2DP events ---------------- */

static void handle_a2d_event(const a2d_msg_t *msg)
{
    char addr[18];

    switch (msg->event) {
    case ESP_A2D_CONNECTION_STATE_EVT: {
        const esp_a2d_connection_state_t st = msg->param.conn_stat.state;
        const uint8_t *bda = msg->param.conn_stat.remote_bda;
        ESP_LOGI(TAG, "A2DP %s, peer %s",
                 ((unsigned)st < 4u) ? s_conn_str[st] : "unknown",
                 bda_str(bda, addr, sizeof(addr)));
        if (st == ESP_A2D_CONNECTION_STATE_DISCONNECTED) {
            dac_close();
            peer_disconnected(bda);
        } else if (st == ESP_A2D_CONNECTION_STATE_CONNECTED) {
            peer_connected(bda);
        }
        break;
    }

    case ESP_A2D_AUDIO_STATE_EVT:
        ESP_LOGI(TAG, "audio %s",
                 (msg->param.audio_stat.state == ESP_A2D_AUDIO_STATE_STARTED) ? "started" : "suspended");
        break;

    case ESP_A2D_AUDIO_CFG_EVT: {
        const esp_a2d_mcc_t *mcc = &msg->param.audio_cfg.mcc;

        if (mcc->type != ESP_A2D_MCT_SBC) {
            ESP_LOGW(TAG, "codec type %d not supported, no audio", (int)mcc->type);
            dac_close();
            break;
        }

        const uint8_t sf = mcc->cie.sbc_info.samp_freq;
        const uint8_t ch = mcc->cie.sbc_info.ch_mode;
        uint32_t rate = 16000;
        if (sf & ESP_A2D_SBC_CIE_SF_32K) {
            rate = 32000;
        } else if (sf & ESP_A2D_SBC_CIE_SF_44K) {
            rate = 44100;
        } else if (sf & ESP_A2D_SBC_CIE_SF_48K) {
            rate = 48000;
        }
        s_in_channels = (ch & ESP_A2D_SBC_CIE_CH_MODE_MONO) ? 1u : 2u;

        ESP_LOGI(TAG, "stream configured: SBC %lu Hz, %s",
                 (unsigned long)rate, (s_in_channels == 1) ? "mono" : "stereo");
        dac_open(rate);
        break;
    }

    default:
        break;
    }
}

static void app_task(void *arg)
{
    (void)arg;

    a2d_msg_t msg;
    for (;;) {
        if (xQueueReceive(s_app_queue, &msg, portMAX_DELAY) == pdTRUE) {
            handle_a2d_event(&msg);
        }
    }
}

/* Bluedroid task: copies the event and returns at once. */
static void a2d_event_cb(esp_a2d_cb_event_t event, esp_a2d_cb_param_t *param)
{
    switch (event) {
    case ESP_A2D_CONNECTION_STATE_EVT:
    case ESP_A2D_AUDIO_STATE_EVT:
    case ESP_A2D_AUDIO_CFG_EVT: {
        a2d_msg_t msg;
        msg.event = event;
        msg.param = *param;
        if (xQueueSend(s_app_queue, &msg, 0) != pdTRUE) {
            ESP_LOGW(TAG, "event queue full, A2DP event %d dropped", (int)event);
        }
        break;
    }
    default:
        break;
    }
}

/* ---------------- GAP (pairing) ---------------- */

static void gap_cb(esp_bt_gap_cb_event_t event, esp_bt_gap_cb_param_t *param)
{
    switch (event) {
    case ESP_BT_GAP_AUTH_CMPL_EVT:
        if (param->auth_cmpl.stat == ESP_BT_STATUS_SUCCESS) {
            ESP_LOGI(TAG, "paired with %s", param->auth_cmpl.device_name);
            peer_name_arrived(param->auth_cmpl.bda, (const char *)param->auth_cmpl.device_name);
        } else {
            ESP_LOGW(TAG, "pairing failed, status %d", (int)param->auth_cmpl.stat);
        }
        break;

    case ESP_BT_GAP_CFM_REQ_EVT:
        /* IO capability NoInputNoOutput: numeric comparison is confirmed without a user. */
        esp_bt_gap_ssp_confirm_reply(param->cfm_req.bda, true);
        break;

    case ESP_BT_GAP_READ_REMOTE_NAME_EVT:
        if (param->read_rmt_name.stat == ESP_BT_STATUS_SUCCESS) {
            peer_name_arrived(param->read_rmt_name.bda, (const char *)param->read_rmt_name.rmt_name);
        } else {
            ESP_LOGW(TAG, "remote name not read, status %d", (int)param->read_rmt_name.stat);
        }
        break;

    default:
        break;
    }
}

/* ---------------- Init ---------------- */

static esp_err_t nvs_init_or_erase(void)
{
    esp_err_t err = nvs_flash_init();
    if (err == ESP_ERR_NVS_NO_FREE_PAGES || err == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_LOGW(TAG, "NVS erased (%s), pairings are lost", esp_err_to_name(err));
        err = nvs_flash_erase();
        if (err == ESP_OK) {
            err = nvs_flash_init();
        }
    }
    return err;
}

/* Objects used by the callbacks: created before the stack starts so they are never NULL. */
static esp_err_t create_audio_objects(void)
{
    memset(s_silence, BT_SILENCE_LEVEL, sizeof(s_silence));

    s_dac_mutex = xSemaphoreCreateMutex();
    s_app_queue = xQueueCreate(BT_APP_QUEUE_LEN, sizeof(a2d_msg_t));
    s_ring      = xRingbufferCreate(BT_RING_BYTES, RINGBUF_TYPE_BYTEBUF);
    if (s_dac_mutex == NULL || s_app_queue == NULL || s_ring == NULL) {
        return ESP_ERR_NO_MEM;
    }

    if (xTaskCreate(app_task, BT_APP_TASK_NAME, BT_APP_TASK_STACK_BYTES / sizeof(StackType_t),
                    NULL, BT_APP_TASK_PRIORITY, NULL) != pdPASS) {
        return ESP_ERR_NO_MEM;
    }
    if (xTaskCreate(dac_writer_task, BT_WRITER_TASK_NAME,
                    BT_WRITER_TASK_STACK_BYTES / sizeof(StackType_t),
                    NULL, BT_WRITER_TASK_PRIORITY, NULL) != pdPASS) {
        return ESP_ERR_NO_MEM;
    }
    return ESP_OK;
}

esp_err_t bt_audio_init(void)
{
    TRY("NVS init", nvs_init_or_erase());
    TRY("audio objects", create_audio_objects());

    /* Only Classic BT is used: release the BLE controller memory. */
    TRY("BLE memory release", esp_bt_controller_mem_release(ESP_BT_MODE_BLE));

    esp_bt_controller_config_t bt_cfg = BT_CONTROLLER_INIT_CONFIG_DEFAULT();
    TRY("controller init", esp_bt_controller_init(&bt_cfg));
    TRY("controller enable", esp_bt_controller_enable(ESP_BT_MODE_CLASSIC_BT));

    esp_bluedroid_config_t bluedroid_cfg = BT_BLUEDROID_INIT_CONFIG_DEFAULT();
    TRY("bluedroid init", esp_bluedroid_init_with_cfg(&bluedroid_cfg));
    TRY("bluedroid enable", esp_bluedroid_enable());

    /* Secure Simple Pairing, IO capability none (no PIN); legacy fallback PIN. */
    esp_bt_io_cap_t iocap = ESP_BT_IO_CAP_NONE;
    TRY("IO capability", esp_bt_gap_set_security_param(ESP_BT_SP_IOCAP_MODE, &iocap, sizeof(uint8_t)));

    esp_bt_pin_code_t pin = {0};
    memcpy(pin, BT_PIN_CODE, sizeof(BT_PIN_CODE) - 1);
    TRY("legacy PIN", esp_bt_gap_set_pin(ESP_BT_PIN_TYPE_FIXED, sizeof(BT_PIN_CODE) - 1, pin));

    TRY("device name", esp_bt_gap_set_device_name(BT_DEVICE_NAME));
    TRY("GAP callback", esp_bt_gap_register_callback(gap_cb));

    TRY("A2DP callback", esp_a2d_register_callback(a2d_event_cb));
    TRY("A2DP sink init", esp_a2d_sink_init());
    TRY("A2DP data callback", esp_a2d_sink_register_data_callback(a2d_data_cb));

    /* Connectable and discoverable at all times, whatever the selected input. */
    TRY("scan mode", esp_bt_gap_set_scan_mode(ESP_BT_CONNECTABLE, ESP_BT_GENERAL_DISCOVERABLE));

    ESP_LOGI(TAG, "A2DP sink ready, name %s, PIN %s", BT_DEVICE_NAME, BT_PIN_CODE);
    return ESP_OK;
}

void bt_audio_set_mute(bool mute)
{
    s_muted = mute;
}
