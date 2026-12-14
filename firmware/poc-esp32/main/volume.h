/*
 * Volume pot watching on ADC1 channel 6 (GPIO 34): filtered, and each reported change is
 * shown as a notification (SPEC.md, F4). The volume is only watched, never applied to the
 * audio. Not verified on hardware.
 */
#ifndef VOLUME_H
#define VOLUME_H

#include <stdint.h>

/* Configures the ADC unit and channel (12-bit, 12 dB attenuation). On an error it logs a
 * warning and the volume stays disabled; the firmware keeps running. now_ms: millisecond
 * time base, used for the boot wait. */
void volume_init(uint32_t now_ms);

/* Call every loop pass. Samples every VOL_SAMPLE_MS, filters, and reports a change when
 * it passes VOL_HYST_PCT (or reaches 0 or 100 %). */
void volume_poll(uint32_t now_ms);

#endif /* VOLUME_H */
