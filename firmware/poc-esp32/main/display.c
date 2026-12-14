/*
 * I2C OLED status display (see display.h, SPEC.md F2 and F2 rev. 2).
 *
 * Frame buffer layout (matches esp_lcd_panel_ssd1306 draw_bitmap): page-major,
 * s_fb[page * OLED_WIDTH + x], bit 0 = top pixel row of the page. A text line is two
 * pages (cell height 16), so text line n lives in pages 2n and 2n + 1.
 * While a notification is active (F3 step 4b) it replaces the status screen.
 * Not verified on hardware.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "driver/i2c_master.h"
#include "esp_app_desc.h"
#include "esp_err.h"
#include "esp_lcd_io_i2c.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_lcd_panel_ssd1306.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "display.h"
#include "font8x16.h"
#include "glyphs_custom.h"
#include "poc_config.h"
#include "status.h"

static const char *TAG = "display";

#define FB_PAGES        (OLED_HEIGHT / 8)
#define PAGES_PER_LINE  (FONT_CELL_H / 8)
#define INPUT_COL       (DISPLAY_TEXT_COLS - 1)   /* input indicator: last column */

/* Text lines (see SPEC.md, F2 rev. 2 screen layout). */
#define LINE_TITLE      0
#define LINE_STATUS     1

static uint8_t s_fb[OLED_WIDTH * FB_PAGES];

static i2c_master_bus_handle_t  s_bus;
static esp_lcd_panel_io_handle_t s_io;
static esp_lcd_panel_handle_t    s_panel;

/* ---------------- Frame buffer drawing ---------------- */
static void fb_clear(void)
{
    memset(s_fb, 0, sizeof(s_fb));
}

/* Draws s at text line `line`, column `col`, clipped at DISPLAY_TEXT_COLS. Each glyph
 * fills its whole 8 x 16 cell (8 glyph columns, no spacing), so old text never survives.
 * Glyph rows 0..7 go to page 2n, rows 8..15 to page 2n + 1. Custom glyphs are looked up
 * first, then the Terminus table. */
static void fb_draw_string(int line, int col, const char *s)
{
    if (line < 0 || line >= DISPLAY_TEXT_LINES || col < 0) {
        return;
    }

    uint8_t *top = &s_fb[(line * PAGES_PER_LINE) * OLED_WIDTH];
    uint8_t *bot = top + OLED_WIDTH;

    for (; *s != '\0' && col < DISPLAY_TEXT_COLS; s++, col++) {
        const uint8_t *glyph = glyphs_custom_get(*s);
        if (glyph == NULL) {
            glyph = font8x16_glyph(*s);
        }
        const int x0 = col * FONT_CELL_W;

        for (int x = 0; x < FONT8X16_GLYPH_W; x++) {
            uint8_t lo = 0;
            uint8_t hi = 0;
            for (int row = 0; row < 8; row++) {
                if ((glyph[row] >> (7 - x)) & 1u) {
                    lo |= (uint8_t)(1u << row);
                }
                if ((glyph[row + 8] >> (7 - x)) & 1u) {
                    hi |= (uint8_t)(1u << row);
                }
            }
            top[x0 + x] = lo;
            bot[x0 + x] = hi;
        }
    }
}

/* ---------------- Screen content ---------------- */
/* A notification is active for NOTIFY_MS after its post time (same esp_timer base). */
static bool notify_active(const status_snapshot_t *snap, uint32_t now_ms)
{
    return (snap->notify_seq != 0) && ((now_ms - snap->notify_post_ms) < (uint32_t)NOTIFY_MS);
}

/* The two notification lines (each already at most 16 characters). */
static void render_notify(const status_snapshot_t *snap)
{
    fb_clear();
    fb_draw_string(LINE_TITLE, 0, snap->notify_line0);
    fb_draw_string(LINE_STATUS, 0, snap->notify_line1);
}

static void render_status(const status_snapshot_t *snap, uint32_t up_s)
{
    /* 16 characters + terminator; longer strings are truncated by snprintf. */
    char buf[DISPLAY_TEXT_COLS + 1];

    fb_clear();

    /* "<project> <version>", truncated to DISPLAY_TEXT_COLS characters. */
    {
        const char *ver  = esp_app_get_description()->version;
        const size_t name_len = strlen(POC_PROJECT_NAME);
        const size_t ver_len  = strnlen(ver, sizeof(buf) - name_len - 2);

        memcpy(buf, POC_PROJECT_NAME, name_len);
        buf[name_len] = ' ';
        memcpy(&buf[name_len + 1], ver, ver_len);
        buf[name_len + 1 + ver_len] = '\0';
    }
    fb_draw_string(LINE_TITLE, 0, buf);

    /* State padded to 5 characters, then uptime. Hours widen (never wrap) past 99. The
     * string is cut at 15 characters, so column 15 (input indicator) is never overwritten. */
    char status[48];
    snprintf(status, sizeof(status), "%-5s%02lu:%02u:%02u",
             (snap->state == STATUS_RUN) ? "RUN" : "BOOT",
             (unsigned long)(up_s / 3600u),
             (unsigned)((up_s / 60u) % 60u),
             (unsigned)(up_s % 60u));
    status[DISPLAY_TEXT_COLS - 1] = '\0';
    fb_draw_string(LINE_STATUS, 0, status);

    /* Input indicator: "J" for the jack, the Bluetooth glyph for Bluetooth. */
    fb_draw_string(LINE_STATUS, INPUT_COL,
                   (snap->input == INPUT_BT) ? GLYPH_BT_STR : "J");
}

/* Takes a status snapshot, renders the notification or the status screen into the frame
 * buffer and returns the snapshot, the uptime (s) and whether a notification is shown. */
static void render_current(status_snapshot_t *snap, uint32_t *up_s, bool *notify_shown)
{
    const int64_t now_us = esp_timer_get_time();
    status_get(snap);
    *up_s = (uint32_t)(now_us / 1000000);
    *notify_shown = notify_active(snap, (uint32_t)(now_us / 1000));
    if (*notify_shown) {
        render_notify(snap);
    } else {
        render_status(snap, *up_s);
    }
}

/* ---------------- Panel bring-up ---------------- */
static void release_handles(void)
{
    if (s_panel != NULL) {
        esp_lcd_panel_del(s_panel);
        s_panel = NULL;
    }
    if (s_io != NULL) {
        esp_lcd_panel_io_del(s_io);
        s_io = NULL;
    }
    if (s_bus != NULL) {
        i2c_del_master_bus(s_bus);
        s_bus = NULL;
    }
}

esp_err_t display_init(void)
{
    if (s_panel != NULL) {
        return ESP_ERR_INVALID_STATE;
    }

    const i2c_master_bus_config_t bus_cfg = {
        .clk_source        = I2C_CLK_SRC_DEFAULT,
        .i2c_port          = I2C_PORT_NUM,
        .sda_io_num        = PIN_I2C_SDA,
        .scl_io_num        = PIN_I2C_SCL,
        .glitch_ignore_cnt = I2C_GLITCH_IGNORE_CNT,
        .flags.enable_internal_pullup = true,
    };
    esp_err_t err = i2c_new_master_bus(&bus_cfg, &s_bus);
    if (err != ESP_OK) {
        s_bus = NULL;
        return err;
    }

    const esp_lcd_panel_io_i2c_config_t io_cfg = {
        .dev_addr            = OLED_I2C_ADDR,
        .scl_speed_hz        = I2C_FREQ_HZ,
        .control_phase_bytes = 1,   /* SSD1306: one control byte */
        .dc_bit_offset       = 6,   /* SSD1306: D/C bit in the control byte */
        .lcd_cmd_bits        = 8,
        .lcd_param_bits      = 8,
    };
    err = esp_lcd_new_panel_io_i2c(s_bus, &io_cfg, &s_io);
    if (err != ESP_OK) {
        release_handles();
        return err;
    }

    esp_lcd_panel_ssd1306_config_t ssd_cfg = {
        .height = OLED_HEIGHT,
    };
    const esp_lcd_panel_dev_config_t panel_cfg = {
        .bits_per_pixel = 1,
        .reset_gpio_num = -1,       /* no reset line on the module */
        .vendor_config  = &ssd_cfg,
    };
    err = esp_lcd_new_panel_ssd1306(s_io, &panel_cfg, &s_panel);
    if (err != ESP_OK) {
        release_handles();
        return err;
    }

    err = esp_lcd_panel_reset(s_panel);
    if (err == ESP_OK) {
        err = esp_lcd_panel_init(s_panel);
    }
    /* The driver's init does not set the display offset or the start line, and the panel
     * keeps its registers across ESP32 resets: set both to 0 explicitly. */
    if (err == ESP_OK) {
        err = esp_lcd_panel_io_tx_param(s_io, 0xD3, (uint8_t[]){0x00}, 1);   /* display offset 0 */
    }
    if (err == ESP_OK) {
        err = esp_lcd_panel_io_tx_param(s_io, 0x40, NULL, 0);                /* start line 0 */
    }
    /* The driver's init sends 0xA0/0xC0; mirroring both gives the orientation found on the
     * bench (segment remap 0xA1, COM scan 0xC8). */
    if (err == ESP_OK) {
        err = esp_lcd_panel_mirror(s_panel, true, true);
    }
    if (err == ESP_OK) {
        err = esp_lcd_panel_disp_on_off(s_panel, true);
    }
    if (err != ESP_OK) {
        release_handles();
        return err;
    }

    /* First frame. */
    status_snapshot_t snap;
    uint32_t up_s;
    bool     notify_shown;
    render_current(&snap, &up_s, &notify_shown);
    err = esp_lcd_panel_draw_bitmap(s_panel, 0, 0, OLED_WIDTH, OLED_HEIGHT, s_fb);
    if (err != ESP_OK) {
        release_handles();
        return err;
    }

    ESP_LOGI(TAG, "OLED %dx%d ready at I2C 0x%02X", OLED_WIDTH, OLED_HEIGHT, OLED_I2C_ADDR);
    return ESP_OK;
}

/* ---------------- Display task ---------------- */
static void display_task(void *arg)
{
    (void)arg;

    bool     have_frame   = false;
    bool     last_notify  = false;
    uint32_t last_version = 0;
    uint32_t last_up_s    = 0;
    int64_t  next_log_us  = 0;

    for (;;) {
        status_snapshot_t snap;
        uint32_t up_s;
        bool     notify_shown;

        render_current(&snap, &up_s, &notify_shown);

        /* Send when the status or a notification changed, when the uptime second changed
         * on the status screen, or once when a notification starts or expires (the status
         * screen returns). A failed transfer keeps the old "last" values, so it is retried
         * on the next period. */
        const bool uptime_changed = !notify_shown && (up_s != last_up_s);
        if (!have_frame || snap.version != last_version || uptime_changed
            || notify_shown != last_notify) {
            const esp_err_t err = esp_lcd_panel_draw_bitmap(s_panel, 0, 0, OLED_WIDTH, OLED_HEIGHT, s_fb);
            if (err == ESP_OK) {
                have_frame   = true;
                last_version = snap.version;
                last_up_s    = up_s;
                last_notify  = notify_shown;
            } else {
                const int64_t now_us = esp_timer_get_time();
                if (now_us >= next_log_us) {
                    ESP_LOGW(TAG, "frame transfer failed: %s", esp_err_to_name(err));
                    next_log_us = now_us + DISPLAY_LOG_PERIOD_US;
                }
            }
        }

        vTaskDelay(pdMS_TO_TICKS(DISPLAY_PERIOD_MS));
    }
}

esp_err_t display_start(void)
{
    if (s_panel == NULL) {
        return ESP_ERR_INVALID_STATE;
    }

    BaseType_t ok = xTaskCreate(display_task, DISPLAY_TASK_NAME,
                                DISPLAY_TASK_STACK_BYTES / sizeof(StackType_t),
                                NULL, DISPLAY_TASK_PRIORITY, NULL);
    return (ok == pdPASS) ? ESP_OK : ESP_ERR_NO_MEM;
}
