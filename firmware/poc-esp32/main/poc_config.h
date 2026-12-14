/*
 * PoC configuration: every pin and timing constant used by the firmware.
 * Not verified on hardware.
 */
#ifndef POC_CONFIG_H
#define POC_CONFIG_H

/* ---------------- Project ---------------- */
#define POC_PROJECT_NAME            "amp_poc"

/* ---------------- Super-loop task ---------------- */
#define POC_LOOP_TASK_NAME          "poc_loop"
#define POC_LOOP_STACK_BYTES        4096
#define POC_LOOP_PRIORITY           5
#define POC_LOOP_PERIOD_MS          1    /* cooperative loop period */

/* ---------------- Heartbeat ---------------- */
#define PIN_HEARTBEAT_LED           2    /* on-board LED, DevKit */
#define HEARTBEAT_HALF_PERIOD_MS    500  /* toggle period -> 1 Hz blink */
#define HEARTBEAT_ACTIVE_LEVEL      1    /* 1 = GPIO high lights the LED */

#endif /* POC_CONFIG_H */
