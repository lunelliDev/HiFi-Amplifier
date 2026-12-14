/*
 * Shared device status: written by the modules that own each value (loop task,
 * heartbeat), read by the display task through a consistent snapshot.
 * Not verified on hardware.
 */
#ifndef STATUS_H
#define STATUS_H

#include <stdbool.h>
#include <stdint.h>

/* Notification text: up to 16 characters per line, plus the terminator. */
#define STATUS_NOTIFY_CHARS 16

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
    uint8_t        volume_pct; /* volume pot position, 0..100 (F4); not shown on the status screen */
    uint32_t       version;    /* changes whenever state, input or a notification changes (not for the heartbeat) */
    char           notify_line0[STATUS_NOTIFY_CHARS + 1];  /* last notification, NUL if none */
    char           notify_line1[STATUS_NOTIFY_CHARS + 1];
    uint32_t       notify_post_ms;  /* esp_timer time of the last notification, ms */
    uint32_t       notify_seq;      /* 0 = no notification yet; +1 per status_notify() */
} status_snapshot_t;

void status_set_state(status_state_t state);
void status_set_input(status_input_t input);
void status_set_hb_led(bool on);

/* Volume pot position in percent (F4). Bumps the change counter only on a real change. */
void status_set_volume(uint8_t pct);

/* Posts a notification (F3 step 4b). Callable from any task. Lines are copied and
 * truncated to 16 characters; the post time is now and the notification sequence is
 * bumped. Returns the new notification sequence number (the display shows the
 * notification for NOTIFY_MS after its post time). */
uint32_t status_notify(const char *line0, const char *line1);

/* Replaces line 1 of the notification with sequence `seq`, only while that notification
 * is still active (within NOTIFY_MS). The post time and the sequence are unchanged, so
 * the notification is not restarted. Returns false if it has already expired or was
 * replaced. */
bool status_notify_update_line1(uint32_t seq, const char *line1);

/* Consistent copy of the current status (critical section inside). */
void status_get(status_snapshot_t *out);

#endif /* STATUS_H */
