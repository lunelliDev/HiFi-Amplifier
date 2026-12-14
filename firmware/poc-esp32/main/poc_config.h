/*
 * PoC configuration: every pin and timing constant used by the firmware.
 * Not verified on hardware.
 */
#ifndef POC_CONFIG_H
#define POC_CONFIG_H

/* ---------------- Project ---------------- */
#define POC_PROJECT_NAME            "amp_poc"

/* ---------------- Super-loop task ---------------- */
#define POC_LOOP_TASK_NAME          "poc_loop"
#define POC_LOOP_STACK_BYTES        4096
#define POC_LOOP_PRIORITY           5
#define POC_LOOP_PERIOD_MS          1    /* cooperative loop period */

/* ---------------- Heartbeat ---------------- */
#define PIN_HEARTBEAT_LED           2    /* on-board LED, DevKit */
#define HEARTBEAT_HALF_PERIOD_MS    500  /* toggle period -> 1 Hz blink */
#define HEARTBEAT_ACTIVE_LEVEL      1    /* 1 = GPIO high lights the LED */

/* ---------------- I2C bus (OLED) ---------------- */
#define PIN_I2C_SDA                 21
#define PIN_I2C_SCL                 22
#define I2C_PORT_NUM                0
#define I2C_FREQ_HZ                 400000
#define I2C_GLITCH_IGNORE_CNT       7

/* ---------------- OLED panel (SSD1306, 128 x 32) ---------------- */
#define OLED_I2C_ADDR               0x3C
#define OLED_WIDTH                  128
#define OLED_HEIGHT                 32

/* ---------------- Input indicator (F3 step 1) ---------------- */
#define POC_DEFAULT_INPUT           INPUT_JACK  /* status_input_t; status.h must be included */

/* ---------------- BOOT button (F3 step 2) ---------------- */
#define PIN_BUTTON                  0    /* BOOT button, DevKit; strapping pin at reset only */
#define BUTTON_ACTIVE_LEVEL         0    /* 0 = pressed (pulled up) */

/* ---------------- Relay (F3 step 3) ---------------- */
#define PIN_RELAY                   16   /* relay 1 (In1) of the SRD module */
#define RELAY_ACTIVE_LEVEL          0    /* 0 = GPIO low energises the relay (active low) */

/* ---------------- Bluetooth audio (F3 step 4a) ---------------- */
#define BT_DEVICE_NAME              "amp_poc"
#define BT_PIN_CODE                 "1234"   /* legacy pairing fallback; SSP has no IO */
#define PIN_DAC_OUT                 25       /* DAC channel 0 (documentation: fixed by the chip) */
#define DAC_DESC_NUM                8        /* DMA descriptors, as the IDF example */
#define DAC_BUF_BYTES               2048     /* DMA buffer size, as the IDF example */
#define BT_RING_BYTES               8192     /* ring buffer, 8-bit mono (~170 ms at 48 kHz) */
#define BT_CONV_CHUNK_BYTES         512      /* conversion chunk in the A2DP data callback */
#define BT_WRITE_CHUNK_BYTES        512      /* max bytes per dac_continuous_write() */
#define BT_SILENCE_LEVEL            128      /* 8-bit mid-scale = silence */
#define BT_APP_QUEUE_LEN            10       /* A2DP events waiting for the app task */

#define BT_APP_TASK_NAME            "bt_app"
#define BT_APP_TASK_STACK_BYTES     3072
#define BT_APP_TASK_PRIORITY        10
#define BT_WRITER_TASK_NAME         "bt_dac"
#define BT_WRITER_TASK_STACK_BYTES  2048
#define BT_WRITER_TASK_PRIORITY     12       /* above poc_loop: blocks on the DMA, so it never spins */

/* ---------------- Input change sequence (F3 step 4a) ---------------- */
#define T_MUTE_MS                   20       /* output muted before the relay moves */
#define T_SETTLE_MS                 30       /* relay settling before the output is unmuted */

/* ---------------- Volume watching (F4) ---------------- */
#define PIN_VOLUME                  34       /* volume pot wiper, ADC1 channel 6, input only */
#define VOL_ADC_CHANNEL             ADC_CHANNEL_6
#define VOL_SAMPLE_MS               5        /* sampling period */
#define VOL_INIT_WAIT_MS            100      /* settle time at boot; the value is taken silently */
#define VOL_RAW_MIN                 0        /* raw count at the counter-clockwise end (bench) */
#define VOL_RAW_MAX                 4095     /* raw count at the clockwise end (bench) */
#define VOL_HYST_PCT                2        /* percent change needed to report a new value */

/* ---------------- Text layout (8 x 16 cell, Terminus bold 8 x 16) ---------------- */
#define FONT_CELL_W                 8
#define FONT_CELL_H                 16
#define DISPLAY_TEXT_COLS           (OLED_WIDTH / FONT_CELL_W)   /* 16 */
#define DISPLAY_TEXT_LINES          (OLED_HEIGHT / FONT_CELL_H)  /* 2 */

/* ---------------- Notification screens (F3 step 4b) ---------------- */
#define NOTIFY_MS                   2000 /* a notification replaces the status screen this long */

/* ---------------- Display task ---------------- */
#define DISPLAY_TASK_NAME           "display"
#define DISPLAY_TASK_STACK_BYTES    4096
#define DISPLAY_TASK_PRIORITY       3    /* below poc_loop (5): I2C never delays the loop */
#define DISPLAY_PERIOD_MS           200  /* max 5 Hz refresh */
#define DISPLAY_LOG_PERIOD_US       5000000  /* rate limit for refresh error logs */

#endif /* POC_CONFIG_H */
