/*
 * I2C OLED status display (SSD1306, 128 x 32). See SPEC.md, F2 and F2 rev. 2.
 * Not verified on hardware.
 */
#ifndef DISPLAY_H
#define DISPLAY_H

#include "esp_err.h"

/* Creates the I2C bus and the panel, draws the first frame. Returns ESP_OK, or the
 * first error (the caller then runs without the display). */
esp_err_t display_init(void);

/* Creates the display task (display_init() must have succeeded). */
esp_err_t display_start(void);

#endif /* DISPLAY_H */
