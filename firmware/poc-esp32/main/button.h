/*
 * BOOT button on GPIO 0: press-edge detection, polled from the super-loop (SPEC.md,
 * F3 step 2). No interrupt, no software debounce yet.
 * Not verified on hardware.
 */
#ifndef BUTTON_H
#define BUTTON_H

#include <stdbool.h>
#include <stdint.h>

/* Configures the button GPIO as input with the internal pull-up enabled. */
void button_init(void);

/* Call every loop pass. Returns true once per press edge (released -> pressed). The first
 * sample after init only sets the reference level and is never reported as a press.
 * now_ms is the millisecond time base; it is not used until a debounce is added. */
bool button_poll(uint32_t now_ms);

#endif /* BUTTON_H */
