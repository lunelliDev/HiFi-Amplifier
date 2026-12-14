idf_component_register(SRCS "main.c" "heartbeat.c" "status.c" "display.c" "font8x16.c" "glyphs_custom.c" "button.c" "relay.c" "bt_audio.c" "input_ctrl.c" "volume.c"
                       INCLUDE_DIRS "."
                       REQUIRES esp_lcd esp_driver_i2c esp_driver_gpio esp_timer esp_app_format bt nvs_flash esp_ringbuf esp_driver_dac esp_adc)
