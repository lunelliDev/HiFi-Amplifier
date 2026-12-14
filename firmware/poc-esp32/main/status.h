/*
 * Shared device status: written by the modules that own each value (loop task,
 * heartbeat), read by the display task through a consistent snapshot.
 * Not verified on hardware.
 */
#ifndef STATUS_H
#define STATUS_H

#include <stdbool.h>
#include <stdint.h>

typedef enum {
    STATUS_BOOT = 0,
    STATUS_RUN,
} status_state_t;

typedef enum {
    INPUT_JACK = 0,
    INPUT_BT,
} status_input_t;

typedef struct {
    status_state_t state;
    status_input_t input;
    bool           hb_led_on;  /* not shown on the display since F3 step 1 */
    uint32_t       version;    /* changes whenever state or input changes (not for the heartbeat) */
} status_snapshot_t;

void status_set_state(status_state_t state);
void status_set_input(status_input_t input);
void status_set_hb_led(bool on);

/* Consistent copy of the current status (critical section inside). */
void status_get(status_snapshot_t *out);

#endif /* STATUS_H */
