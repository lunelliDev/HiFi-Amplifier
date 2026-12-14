/*
 * Heartbeat: on-board LED blinking at 1 Hz, driven from the super-loop.
 * Not verified on hardware.
 */
#ifndef HEARTBEAT_H
#define HEARTBEAT_H

#include <stdint.h>

/* Configures the LED GPIO as output, LED off. now_ms: millisecond time base. */
void heartbeat_init(uint32_t now_ms);

/* Call every loop pass; toggles the LED when its half period has elapsed. */
void heartbeat_poll(uint32_t now_ms);

#endif /* HEARTBEAT_H */
