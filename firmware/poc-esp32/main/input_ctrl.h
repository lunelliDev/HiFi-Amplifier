/*
 * Input change sequence: mute -> relay -> settle -> unmute (SPEC.md, F3 step 4a).
 * Non-blocking state machine, polled from the 1 ms loop. Not verified on hardware.
 */
#ifndef INPUT_CTRL_H
#define INPUT_CTRL_H

#include <stdint.h>

#include "status.h"

/* Sets the relay for `initial` and waits T_SETTLE_MS with the output muted; unmutes at
 * the end only if `initial` is Bluetooth. Call once, after relay_init(). */
void input_ctrl_init(status_input_t initial, uint32_t now_ms);

/* Call on each BOOT button press. Switches the selected input at once (indicator, log),
 * mutes and starts the sequence. A press during the sequence restarts it. */
void input_ctrl_toggle(uint32_t now_ms);

/* Call every loop pass: advances the sequence (T_MUTE_MS, then the relay, then
 * T_SETTLE_MS, then unmute if Bluetooth). */
void input_ctrl_poll(uint32_t now_ms);

#endif /* INPUT_CTRL_H */
