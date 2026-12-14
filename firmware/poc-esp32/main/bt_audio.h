/*
 * Bluetooth A2DP sink on the internal DAC (channel 0, GPIO 25), mono mix
 * (SPEC.md, F3 step 4a). Not verified on hardware.
 */
#ifndef BT_AUDIO_H
#define BT_AUDIO_H

#include <stdbool.h>

#include "esp_err.h"

/* NVS, Bluedroid (Classic BT, A2DP sink, Secure Simple Pairing with no IO, legacy PIN
 * fallback) and the audio tasks. The output starts muted. Returns ESP_OK, or the first
 * error; the caller then runs without Bluetooth. */
esp_err_t bt_audio_init(void);

/* true: the output is replaced by mid-scale silence while the stream keeps flowing;
 * false: the mono mix is played. Safe to call from any task; works before or after
 * bt_audio_init(). */
void bt_audio_set_mute(bool mute);

#endif /* BT_AUDIO_H */
