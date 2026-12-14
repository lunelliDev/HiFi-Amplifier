/*
 * Relay module: relay 1 of the 2-channel SRD module follows the selected input
 * (SPEC.md, F3 step 3). Active low. Not verified on hardware.
 */
#ifndef RELAY_H
#define RELAY_H

#include <stdbool.h>

/* Drives the relay GPIO to the off level, then configures it as push-pull output, no
 * pulls. Relay off = jack (fail-safe default). */
void relay_init(void);

/* on = true energises the relay (BT); false releases it (jack). Logs one line, tag "poc",
 * only on a real change. */
void relay_set(bool on);

#endif /* RELAY_H */
