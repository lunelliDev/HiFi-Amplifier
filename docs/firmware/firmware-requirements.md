# Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.1

Oct 29, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. Older labels in this set are legacy: "Rev. 2.0" is the original amplifier specification (Amplifier.md, superseded), and the earlier issues of these documents were numbered 3.0/3.1 (hardware requirements), 1.0 (hardware specifications), 1.0/1.1 (firmware requirements) and 1.0 (firmware specifications); all are replaced by Rev. 0.1.

## 1. Scope and responsibilities

The firmware runs on one STM32G071RBT6 (proposed, HW-MCU-001) and is a control program: it selects the source and EQ path through relays, sequences mutes, configures the Bluetooth and S/PDIF ICs, draws the calculated EQ response, watches rails and protection status, and logs faults. It never touches audio samples, never sets EQ parameters, and never controls the speaker-protection relay. Automatic digital EQ is outside the implemented scope; selector position 4 only produces an explicit "not implemented" indication.

This document states **what** the firmware shall do and how each requirement is verified. **How** it is built — architecture, startup flowchart, state machine, routing tables, interface specification and programming manual — is in Hi-Fi Stereo Amplifier — Firmware Specifications Rev. 0.1. Hardware IDs (HW-xxx), decisions (DEC-xx) and risks (RISK-xx) refer to Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.1 and Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.1. Nothing here has been implemented or tested. Statuses: **CONF** confirmed by the hardware documents, **NEW** newly proposed, **OPT** optional, **OPEN** unresolved.

**Changes in Rev. 0.1** (as legacy Rev. 1.1, plus the CR-18 power figures in §2.1): requirements and specifications split; four-position source selector (RCA, Jack, Bluetooth, Optical) with a fifth relay, K-ANA; IS2083BM confirmed as the Bluetooth chip.

### 1.1 Division of responsibility

| Function | Done by | Firmware role |
| --- | --- | --- |
| Amplification, EQ filtering, volume | Analog circuitry (Zone A, Stage 4) | None |
| EQ parameter values (gain, f0, Q) | Physical pots | Read sense gangs for display only |
| EQ path selection | Relays K-EQ1, K-EQ2 | Drive from mode selector |
| Source selection | Relays K-ANA and K-SRC, I²S mux | Drive from source selector |
| Muting during transitions | K-MUTE, DAC XSMT | Sequence |
| Bluetooth link, A2DP decode | IS2083BM (its own firmware) | Configure, monitor, reset via UART |
| S/PDIF decode | CS8416 | Configure, monitor via I²C |
| D/A conversion | PCM5102A (hardware mode) | Soft mute only |
| Speaker DC / power-on delay protection | µPC1237 (hardware) | Read status only |
| Over-temperature cut | 80 °C switch (hardware) | Read status only |
| Rail over-current, over-voltage | SMPS controllers, fuses (hardware) | Read power-good if fitted (DEC-20) |
| Power sequencing | SMPS hardware | Gate unmute on rail checks |
| Display, LEDs, diagnostics, config storage | MCU | Full |

### 1.2 Out of scope

- **FW-SCOPE-001:** The firmware shall not implement any automatic equalization algorithm, coefficient calculation, measurement loop or room correction.
- **FW-SCOPE-002:** The firmware shall not read, process or generate audio samples (HW-ADC-003, HW-MCU-001).
- **FW-SCOPE-003:** No remote control, app, network, wireless configuration or field update interface (none justified by product requirements).
- **FW-SCOPE-004:** The firmware shall not be the only protection against any hazard; all damage-preventing protections are in hardware (§4.7).

## 2. Required answers

### 2.1 Product and users

| Question | Answer |
| --- | --- |
| What does the product do? | A 2.0 stereo integrated amplifier (≥ 10 W/ch into 8 Ω, ≥ 20 W/ch into 4 Ω) that takes an analog, Bluetooth or optical source, optionally applies analog graphic or parametric EQ, and drives passive loudspeakers. |
| Primary function | High-fidelity stereo power amplification. |
| Who would use it? | Domestic and critical multimedia listeners, including TV owners using optical audio; advanced users of the parametric EQ. No target market is defined (DEC-01). |
| What problem does it solve? | One unit replaces separate preamp, EQ, Bluetooth receiver, optical DAC and power amp while keeping a discrete analog signal path. The firmware's part is to make three sources and four EQ positions switch cleanly and to show the EQ curve. |

### 2.2 Hardware platform and interfaces

Status here: **CONF** = in the existing Rev. 2.0 design; **NEW** = newly proposed in Rev. 3.0; **OPT** = optional; **OPEN** = unresolved.

| Question | Answer | Status |
| --- | --- | --- |
| Microcontroller, and why | STM32G071RBT6: ≈ 59 I/O for 48 needed, SPI/I²C/2 × UART/12-bit ADC/IWDG, SWD debug, mainstream toolchain; STM32G0B1RET6 pin-compatible if memory is short. Figures to be verified against the datasheet. | NEW |
| Sensors / monitored signals | Source selector (4 lines: RCA, Jack, Bluetooth, Optical), mode selector (4 lines), 19 EQ sense gangs, ±15 V and 3.3 V rails, thermal-switch status, speaker-relay status, BT IC events, CS8416 status | NEW |
|  | Heatsink NTCs, ±V\_PA rail sense, PSU power-good | OPT (DEC-20) |
| Actuators / controlled devices | K-ANA, K-SRC, K-EQ1, K-EQ2, K-MUTE relays; I²S mux select; DAC XSMT; BT and CS8416 resets; backlight PWM; 4 LEDs | NEW |
|  | Main SMPS enable | OPT (DEC-20) |
|  | Speaker relay | CONF — hardware (µPC1237), **not** firmware-controlled |
| Communication interfaces | UART + RTS/CTS to BT IC; I²C to CS8416; SPI to display; ADC + analog muxes; GPIO; SWD; debug UART | NEW (I²C mode OPEN, DEC-12) |
| Power supplies / rails | MCU on 3.3 V (from +6.5 V LDO); monitors ±15 V and 3.3 V; ±V\_PA optional | NEW (PSU is a proposal) |
| I/O elements | Two rotary selectors, 10 sliders + 9 knobs (sense gangs), TFT display, 4 LEDs, no buttons (service button OPT, DEC-23), relays, protection status inputs | NEW |

### 2.3 Firmware behaviour

| Question | Answer | Req. IDs |
| --- | --- | --- |
| On power-on | Drive all outputs to the safe state (muted, relays de-energized, ICs in reset); start clocks and watchdog; check rails; initialise display, CS8416 and BT IC, tolerating failures; load config; read selectors; route; wait for settle; unmute only if all unmute conditions hold. | FW-BOOT-001 … 011 |
| What it monitors | Both selectors, 19 sense gangs, rails, thermal and speaker-relay status, BT link state, CS8416 lock/non-PCM/errors, communication timeouts, watchdog/reset cause. | FW-MON-001 … 007 |
| What it controls | Relays, mux, DAC mute, IC resets, display, backlight, LEDs. | §4 |
| Data saved / transmitted / received / processed | Saved: config record (backlight level, display options, last-good diagnostics) and a fault log. Received: BT events, CS8416 status, ADC readings. Processed: control positions → calculated curve. Transmitted: diagnostic log on the debug UART only. EQ settings are purely analog and are **not** stored. | FW-CFG-001 … 004 |
| Events and errors detected | Invalid selector codes, rail out of range, thermal trip, speaker relay open, peripheral init failure, UART/I²C timeout, S/PDIF unlock or non-PCM, config CRC failure, watchdog reset. | FW-MON, FW-ERR |
| Response to faults | Mute, show the fault, keep unaffected functions running, retry where recovery is safe; hardware protections act on their own. | FW-ERR-001 … 007 |
| User changes source or EQ mode | Debounce → mute → switch relays/mux → settle → (digital source: wait for valid audio) → unmute → update display. | FW-INPUT-003, FW-EQ-003 |
| Position 4 selected | Keep bypass relays, unmute normally, show "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE", flat curve, distinct LED pattern; no correction applied. Design decision DEC-06 to confirm. | FW-EQ-004 |

Unresolved behaviour recorded as decisions: AVRCP volume (DEC-09), CS8416 mode (DEC-12), K-MUTE default (DEC-22), PSU control (DEC-20), service button (DEC-23).

## 3. Startup and initialization (FW-BOOT)

Startup forces every output safe first, then checks rails, brings up peripherals one at a time without letting any single failure stop the amplifier, and unmutes only when five conditions all hold. Target: audio within 4 s of power-on *(default)*, which overlaps the µPC1237's 3 s speaker-relay delay.

The sequence is drawn in Firmware Specifications §2.

| ID | Requirement | Verify |
| --- | --- | --- |
| FW-BOOT-001 | First code after reset (before C runtime init where possible): K-MUTE muted, DAC XSMT low, K-ANA/K-SRC/K-EQ1/K-EQ2 off, BT\_RST\_N and SPDIF\_RST\_N low, LEDs off. External pull resistors hold the same states while pins are floating (Hardware Specifications §10.3). | IT-02, ST-01 |
| FW-BOOT-002 | Clock from the internal oscillator with PLL to 64 MHz *(proposed; no crystal unless UART baud tolerance to the BT IC requires one)*; 1 ms tick; IWDG started (500 ms). | ST-01 |
| FW-BOOT-003 | Read and log the reset cause (power-on, brown-out, watchdog, software, pin); count consecutive watchdog resets for FW-ERR-006. | NT-09 |
| FW-BOOT-004 | Print the boot banner (FW-DIAG-001). | ST-01 |
| FW-BOOT-005 | Rails ±15 V and 3.3 V within ±8 % within 500 ms of reset, else FAULT (FW-MON-001). ±V\_PA checked too if sensed (DEC-20). | IT-08, HIL-01 |
| FW-BOOT-006 | Initialise the display and draw a static frame; failure → headless operation (FW-DISPLAY-006). | IT-06, NT-06 |
| FW-BOOT-007 | Release BT IC reset; wait for its ready event ≤ TBD s (datasheet); failure → Bluetooth unavailable. | IT-04, NT-04 |
| FW-BOOT-008 | Release CS8416 reset; configure over I²C; verify by read-back; failure → optical unavailable. | IT-05, NT-05 |
| FW-BOOT-009 | Load configuration (FW-CFG-002/003). | NT-03 |
| FW-BOOT-010 | Read both selectors (debounced); invalid → RCA / Bypass. Set routing; wait t\_settle. | UT-02, UT-03 |
| FW-BOOT-011 | Unmute only when all hold: (a) rails OK; (b) selectors valid or defaulted; (c) routing settled; (d) speaker-relay status closed, or 5 s elapsed if that status input is not fitted; (e) for digital sources, FW-INPUT-005/006 met. | ST-01 |

## 4. Functional requirements

Timing values marked *(default)* are proposed firmware constants, kept in one configuration header so bench measurements can replace them; none has been measured. Startup requirements (FW-BOOT) are in §3.

### 4.1 Input selection (FW-INPUT)

| ID | Requirement | Verify |
| --- | --- | --- |
| FW-INPUT-001 | Sample the four source-selector lines every 10 ms; accept a new state after 5 consecutive identical samples (50 ms) *(default)*. | UT-01, IT-01 |
| FW-INPUT-002 | Valid states: exactly one line active (RCA, Jack, Bluetooth, Optical). Zero or several lines active continuously for > 200 ms *(default)* = invalid: keep the last valid source, show "SOURCE SELECTOR FAULT", log it. Invalid at boot: use RCA. Transient invalid codes during rotation (< 200 ms) are ignored. | UT-02, NT-01 |
| FW-INPUT-003 | Transition sequence: (1) assert DAC XSMT low and K-MUTE muted; (2) wait t\_mute = 20 ms *(default)*; (3) set K-ANA (RCA = de-energized), K-SRC (analog = de-energized) and the I²S mux select per the routing table (Firmware Specifications §4.1); (4) wait t\_settle = 50 ms *(default)* for relay bounce; (5) for RCA or jack, unmute; for digital, unmute when FW-INPUT-005/006 conditions are met; (6) update the status line. A new selector change during a transition restarts the sequence from step 1. | IT-03, ST-02 |
| FW-INPUT-004 | Bluetooth selected: command the BT IC to be connectable and discoverable for 120 s *(default)*, then connectable only; reconnect to the last paired device if the BT IC supports it. Bluetooth not selected: BT IC stays powered and connectable but the DAC path is not routed (behaviour while unselected per DEC-09). | IT-04, ST-03 |
| FW-INPUT-005 | Bluetooth unmute condition: BT IC reports an A2DP stream active. Until then the DAC stays soft-muted and the status line shows the link state (Discoverable / Connected / Streaming). The MCU does not route or touch the audio stream; the I²S path is purely hardware. | ST-03, HIL-03 |
| FW-INPUT-006 | Optical unmute condition: CS8416 reports lock, no receiver error, and PCM (non-audio flag clear). Non-PCM: keep DAC muted, show "SET TV TO PCM OUTPUT". Loss of lock: mute DAC within 10 ms of the interrupt *(default)*, show "NO OPTICAL SIGNAL". | IT-05, ST-04, HIL-04 |

### 4.2 EQ-mode management (FW-EQ)

Analog EQ sound is set entirely by the circuitry and pots; firmware only routes the path and reads positions for the display. If the MCU stops, relays fall to bypass and K-MUTE mutes (hardware defaults).

| ID | Requirement | Verify |
| --- | --- | --- |
| FW-EQ-001 | Sample the four mode-selector lines with the same rate, debounce and validity rules as FW-INPUT-001/002. Invalid code > 200 ms: route bypass, show "MODE SELECTOR FAULT". | UT-03, NT-02 |
| FW-EQ-002 | Relay map: Pos 1 → K-EQ1 off, K-EQ2 off (bypass). Pos 2 → K-EQ1 on, K-EQ2 off (graphic). Pos 3 → K-EQ1 on, K-EQ2 on (parametric). Pos 4 → K-EQ1 off, K-EQ2 off (bypass). | UT-04, IT-02 |
| FW-EQ-003 | Every mode change uses the FW-INPUT-003 mute sequence (K-MUTE only; DAC mute not needed). | IT-02, ST-05 |
| FW-EQ-004 | Position 4: no processing, no correction, no claim of operation. Display "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE" with a flat line, mode LED blinking 1 Hz *(default)*, log once per entry. Audio unmuted in bypass (PROP, DEC-06; alternative: stay muted). | UT-04, ST-07 |
| FW-EQ-005 | The firmware shall contain no code path that energizes K-EQ1 for position 4. | Code review, UT-04 |
| FW-EQ-006 | The firmware shall not alter any EQ parameter; L and R networks are driven by shared physical controls. | Inspection |

### 4.3 Display and user interface (FW-DISPLAY)

| ID | Requirement | Verify |
| --- | --- | --- |
| FW-DISPLAY-001 | Layout: status line (source + link/lock state + sample rate for optical, EQ mode, fault icon) and a plot area 20 Hz–20 kHz log × ±15 dB, decade and 3 dB grid (HW-DISP-010/012). | ST-06 |
| FW-DISPLAY-002 | The label "CALCULATED" is drawn whenever a curve is drawn; the word "measured" never appears. Per-mode content per HW-DISP-013. | UT-05, ST-06, ST-07 |
| FW-DISPLAY-003 | Scan the 19 sense channels (mux + ADC) every 20 ms with 4-sample averaging; a channel counts as changed if it moves more than a hysteresis of 8 ADC codes *(default ≈ 0.25 dB equivalent, to be tuned)*. Redraw only the active mode's curve, at most every 100 ms, and only on change or status change. | UT-06, IT-07 |
| FW-DISPLAY-004 | Curve model: each band a second-order peaking section; gain, f0, Q from per-control calibration tables (ADC code → parameter) stored in flash; magnitude summed in dB at 64 log-spaced points; fixed-point arithmetic. Graphic mode uses 10 bands, parametric 3. | UT-06 |
| FW-DISPLAY-005 | Accuracy: computed points within ±0.1 dB of a double-precision reference of the same model (firmware numeric error only). Agreement with the real circuit is a hardware item (DEC-17). | UT-06 |
| FW-DISPLAY-006 | If the display fails to initialise or stops responding, continue operating without it; signal state by LEDs (fault LED on steady) and log. | NT-06 |
| FW-DISPLAY-007 | Backlight via timer PWM at ≥ 25 kHz or fixed on (DEC-16); brightness from config. | IT-06 |

### 4.4 Monitoring and diagnostics (FW-MON)

| ID | Condition | Detection | Firmware response | User indication | Recovery |
| --- | --- | --- | --- | --- | --- |
| FW-MON-001 | ±15 V, 3.3 V rail out of range | ADC every 100 ms; outside ±8 % *(default)* for 3 readings | Mute (K-MUTE, XSMT); state FAULT | "SUPPLY FAULT" + rail name; fault LED | Auto-retry when back in range for 1 s; after 3 faults in 10 min, latch until power cycle |
| FW-MON-002 | ±V\_PA out of range (OPT, DEC-20) | ADC or power-good input | Mute; FAULT | "AMP SUPPLY FAULT" | As FW-MON-001 |
| FW-MON-003 | Over-temperature | Thermal-switch status input active (hardware already cut speakers) | Mute; FAULT | "OVER TEMPERATURE" | Clear when input inactive for 30 s *(default)* |
| FW-MON-004 | Heatsink temperature high (OPT, NTC) | > 70 °C *(default)*, 1 s sampling | Warning only | "TEMP HIGH" icon | Clear below 65 °C |
| FW-MON-005 | Speaker relay open while expected closed | Relay-status input inactive > 5 s after power-good (µPC1237 3 s delay + margin) | Mute; FAULT "PROTECTION ACTIVE" | Fault LED | Clear when relay closes; hardware decides |
| FW-MON-006 | BT IC not responding | No reply to a status query within 500 ms, 3 times | Mark BT unavailable; one hardware reset attempt | "BLUETOOTH UNAVAILABLE" when BT selected | One reset per 60 s; analog and optical unaffected |
| FW-MON-007 | CS8416 I²C failure | NACK or timeout 3 times | Mark optical unavailable; one reset attempt | "OPTICAL UNAVAILABLE" when optical selected | As FW-MON-006 |

### 4.5 Data storage and communication (FW-CFG)

| ID | Requirement | Verify |
| --- | --- | --- |
| FW-CFG-001 | Persist only: config version, backlight level, display options, and a fault log of the last 32 entries (code, uptime, boot count). Selector positions and EQ settings are physical and are **not** stored. BT pairing data lives in the BT IC's own flash. | UT-07 |
| FW-CFG-002 | Store records in two alternating flash pages with sequence number and CRC-32; use the newest valid record. | UT-07, NT-03 |
| FW-CFG-003 | Both records invalid or version mismatch: load defaults, log "CONFIG RESET", continue; never block audio for a config fault. | NT-03 |
| FW-CFG-004 | Write only on change, at most once per 10 s, never during a transition; calibration tables are constant data in program flash, not in the config area. | UT-07 |

Protocols: UART (BT IC command set, per Microchip host-MCU documentation), I²C (CS8416 registers, software mode), SPI (display, write-only), debug UART (text log). Transmitted externally: only the debug log. Timeouts: UART reply 500 ms, I²C 10 ms per transaction *(defaults)*.

### 4.6 Diagnostics (FW-DIAG)

| ID | Requirement |
| --- | --- |
| FW-DIAG-001 | Debug UART, 115 200 Bd 8N1 *(default)*: boot banner with firmware version, build ID and reset cause; one line per state change and fault. |
| FW-DIAG-002 | Console commands (read-mostly): `status`, `faults`, `sense` (raw ADC per channel), `rails`, `bt`, `spdif`, `clearfaults`, and `relay <name> <on/off>` allowed only in a service mode that keeps K-MUTE muted. |
| FW-DIAG-003 | Fault log entries per FW-CFG-001. |
| FW-DIAG-004 | SWD remains enabled in production builds (no read-out protection) unless the product owner decides otherwise. |

### 4.7 Error handling and safe states (FW-ERR)

**Safe state:** K-MUTE muted, DAC XSMT low, K-ANA/K-SRC/K-EQ1/K-EQ2 de-energized (RCA, bypass), backlight on, fault LED on.

| ID | Event | Response |
| --- | --- | --- |
| FW-ERR-001 | Invalid selector reading | Per FW-INPUT-002 / FW-EQ-001 |
| FW-ERR-002 | Peripheral init failure | Mark peripheral unavailable, continue (§3); never block the analog path |
| FW-ERR-003 | Communication timeout | Per FW-MON-006/007; mute only if that source is active |
| FW-ERR-004 | Corrupted config | Per FW-CFG-003 |
| FW-ERR-005 | Rail or temperature fault | Safe state; per FW-MON-001 … 005 |
| FW-ERR-006 | Watchdog | Independent watchdog, 500 ms timeout *(default)*, fed only from the main loop after all tasks run. Watchdog reset → normal boot, reset cause logged; 3 watchdog resets within 60 s → stay in safe state with "FIRMWARE FAULT" until power cycle. |
| FW-ERR-007 | Hard fault / unexpected reset | Handler forces the safe state on GPIO, stores the fault address in RAM retained across reset (if available) and resets. |

**Hardware-only safety responses (must not rely on firmware):** speaker DC protection and power-on delay (µPC1237), over-temperature cut (80 °C switch), rail fuses, SMPS over-current/over-voltage/thermal shutdown, relay default states. Firmware muting is a comfort feature (no thumps, no wrong-source noise), not a safety function.

### 4.8 Firmware update (FW-UPDATE)

| ID | Requirement |
| --- | --- |
| FW-UPDATE-001 | Firmware is programmed through SWD only; no bootloader, no field or wireless update (not justified by the product requirements). |
| FW-UPDATE-002 | Version string `MAJOR.MINOR.PATCH` plus git short hash and build date, embedded at a fixed address and printed at boot and by `status`. |
| FW-UPDATE-003 | Recovery from a failed flash is by reflashing over SWD with connect-under-reset; the SWD header stays accessible inside the chassis. |

## 5. Resource requirements (FW-RES)

The feature scope fits a 128 KB / 36 KB Cortex-M0+ with roughly 30 % flash and 50 % RAM spare; no DSP resources are allocated. All figures are design estimates to be replaced by linker-map and profiling data from the first build.

| Resource | Estimate | Basis | Requirement |
| --- | --- | --- | --- |
| Flash | 75–90 KB | Vendor HAL/LL drivers ≈ 20 KB; display driver + 2 fonts ≈ 20 KB; calibration tables 19 × 256 × 2 B ≈ 10 KB; application ≈ 25–35 KB; reserve | FW-RES-001: ≤ 75 % of flash used, leaving room for fixes |
| RAM | 14–18 KB | Display line buffer (320 px × 2 B × 16 lines) ≈ 10 KB; stacks 2 KB; UART/I²C buffers 1 KB; curve points 2 KB; state | FW-RES-002: ≤ 60 % of RAM, stack overflow guard |
| Non-volatile config | 2 flash pages (2 KB each) | FW-CFG-002 two-slot scheme | FW-RES-003 |
| GPIO | 48 | Hardware Specifications §10.6 | — |
| Timers | 3 | 1 ms system tick; backlight PWM ≥ 25 kHz; LED blink / spare | FW-RES-004 |
| ADC | 1 × 12-bit, 6 channels (3 mux outputs, rails), ratiometric to 3.0 V reference | 19 sense + 3–5 monitor channels every 20 ms ≈ 1 200 conversions/s | FW-RES-005 |
| Interfaces | 1 SPI (display), 1 I²C (CS8416), 2 UART (BT, debug), SWD | — | — |
| DMA | SPI TX (display), UART RX (BT) | Keeps the main loop free | FW-RES-006 |
| Interrupts | SysTick, UART RX/idle, CS8416 INT (EXTI), DMA complete, HardFault | Selectors are polled, not interrupt-driven | — |
| Watchdog | IWDG, 500 ms | FW-ERR-006 | — |
| CPU — curve calculation | ≤ 30 ms worst case for 13 bands × 64 points with fixed-point peaking-magnitude tables | Estimate; Cortex-M0+ has no FPU | FW-RES-007: curve + draw ≤ 100 ms so 10 Hz redraw holds |
| SPI bandwidth | Full plot repaint 320 × 200 × 2 B ≈ 128 KB ≈ 100 ms at 10 MHz | Too slow for every update | FW-RES-008: redraw incrementally (erase previous curve pixels, draw new), full repaint only on mode change |
| Scheduling | Super-loop with 1 ms tick and cooperative tasks (10 ms selectors, 20 ms sense, 100 ms monitor/display) | No RTOS needed | FW-RES-009: no task blocks > 5 ms |

## 6. Test and verification plan

38 tests in five levels verify every firmware requirement. Firmware tests prove control behaviour only: they are never evidence of THD, IMD, noise, frequency response or audio quality, which are closed by the analog measurements in the hardware document. Unit tests run on a PC against the hardware-independent modules (selector decoding, state machine, config, curve model); the rest need the target board.

### 6.1 Unit tests (host PC, e.g. Unity or GoogleTest, hardware abstraction mocked)

| ID | Covers | Precondition | Procedure | Expected / pass criterion |
| --- | --- | --- | --- | --- |
| UT-01 | FW-INPUT-001 | Mock GPIO, mock 10 ms tick | Feed bouncing sequences (1–4 equal samples, then 5) | State changes only after 5 equal samples; 100 % of 1 000 random bounce patterns correct |
| UT-02 | FW-INPUT-002 | Same | Feed 0-hot and 2-hot codes for 150 ms and 250 ms; at boot | 150 ms ignored; 250 ms → fault flag, last valid kept; boot → RCA |
| UT-03 | FW-EQ-001 | Same | All 16 combinations of 4 lines | 4 valid codes decoded; 12 invalid → bypass + fault after 200 ms |
| UT-04 | FW-EQ-002, 004, 005 | Mock relay outputs | Every position, every transition order | Relay map exactly as FW-EQ-002; K-EQ1 never on in pos 4 or fault; pos 4 sets the "not implemented" flag |
| UT-05 | FW-DISPLAY-002 | Mock frame buffer | Render each mode screen | "CALCULATED" present on every curve screen; string "measured" absent from the binary (grep) |
| UT-06 | FW-DISPLAY-003 … 005, IF-06 | Reference model in double precision | 1 000 random control sets per mode; hysteresis vectors | Max error ≤ 0.1 dB at all 64 points; changes below hysteresis cause no redraw |
| UT-07 | FW-CFG-001, 002, 004 | Flash emulated in RAM | Write sequences, power-loss at every byte of a write | Newest valid record always recovered; writes rate-limited to 1 / 10 s |
| UT-08 | State machine (Firmware Specifications §3), FW-ERR-001 … 007 | Event injection | Every event in every state | Transitions match the state table; unknown events ignored and logged |

### 6.2 Integration tests (target board, real peripherals)

| ID | Covers | Procedure | Pass criterion | Equipment |
| --- | --- | --- | --- | --- |
| IT-01 | FW-INPUT-001, IF-07 | Rotate source selector through all four positions 50 times; check K-ANA and K-SRC each time | Correct state each time, logged on console; no spurious changes | Board, console |
| IT-02 | FW-EQ-002, 003 | Rotate mode selector 50 times; probe relay drivers | Relay map correct; K-MUTE active ≥ 20 ms before and ≥ 50 ms after each relay change | Logic analyser |
| IT-03 | FW-INPUT-003, IF-04 | Source changes, capture XSMT, K-MUTE, K-ANA, K-SRC, I2S\_SEL | Order mute → switch → settle → unmute; timings within ±10 % of constants | Logic analyser |
| IT-04 | FW-BOOT-007, FW-INPUT-004/005, IF-01 | Boot, pair a phone, stream, disconnect | Ready event received; states Discoverable / Connected / Streaming shown; DAC unmuted only while streaming | Phone, logic analyser on UART |
| IT-05 | FW-BOOT-008, FW-INPUT-006, IF-02/03 | Feed S/PDIF 44.1/48/96/192 kHz PCM, then a Dolby Digital stream, then unplug | Lock and rate shown; non-PCM muted with message; unplug muted ≤ 10 ms after INT | S/PDIF generator or TV/player |
| IT-06 | FW-BOOT-006, FW-DISPLAY-007, IF-05 | Boot; measure SCK and backlight PWM | Static frame drawn; SCK ≤ 10 MHz; PWM ≥ 25 kHz | Oscilloscope |
| IT-07 | FW-DISPLAY-003, IF-06 | Move each of 19 controls end to end; idle 60 s | Each channel monotonic in console `sense`; no redraw while idle; redraw rate ≤ 10 / s while moving | Console, scope on CS\_N |
| IT-08 | FW-BOOT-005, FW-MON-001, IF-06 | Vary ±15 V and 3.3 V sense with a bench supply on the divider inputs | Fault at ±8 % ± 1 %; recovery after 1 s in range | Bench supply |
| IT-09 | FW-MON-003, 005, IF-07 | Toggle ST\_THERM and ST\_SPKRLY inputs | Correct fault message, mute, recovery | Signal generator / switch |

### 6.3 System tests (complete amplifier, dummy loads)

| ID | Covers | Procedure | Pass criterion |
| --- | --- | --- | --- |
| ST-01 | FW-BOOT-001 … 011, FW-DIAG-001 | 20 power cycles with each source selected | Banner and version printed; unmute ≤ 4 s after power-on *(default target)*; no unmute before the µPC1237 relay closes |
| ST-02 | FW-INPUT-003 | Change between all four sources, including RCA ↔ jack, while a 1 kHz tone plays on each analog input | Correct source audible each time; no wrong-source audio |
| ST-03 | Bluetooth path | Stream SBC and AAC (two phones) 30 min each | Audio continuous; link states correct |
| ST-04 | Optical path | TV optical output, PCM and "auto/bitstream" settings | PCM plays; bitstream muted with "SET TV TO PCM OUTPUT" |
| ST-05 | Analog EQ modes 1–3 | Each source × modes 1–3 (9 cases), tone sweep | Audible EQ change matches mode; display mode matches selector. (EQ accuracy itself is a hardware measurement.) |
| ST-06 | FW-DISPLAY-001 … 004 | Set known control positions; compare displayed curve to the SPICE curve | Firmware draws the model as specified; agreement with SPICE recorded for DEC-17 (not a firmware pass/fail) |
| ST-07 | FW-EQ-004 | Select position 4 from each source | Bypass audio, exact message, flat curve, 1 Hz LED; console shows no processing state |
| ST-08 | FW-ERR-006 | Force a watchdog reset via a service command, then 3 within 60 s | Normal reboot logged; third → latched "FIRMWARE FAULT", muted |

### 6.4 Hardware-in-the-loop tests (fixture drives inputs electrically)

| ID | Covers | Procedure | Pass criterion |
| --- | --- | --- | --- |
| HIL-01 | FW-MON-001/002, FW-BOOT-005 | Fixture DAC drives rail-sense nodes through slow ramps, dips of 10–500 ms | Muted within 300 ms of a sustained fault; no false trips on dips < 300 ms |
| HIL-02 | FW-INPUT, FW-EQ | Fixture toggles selector lines with random bounce for 8 h | Zero wrong states; zero watchdog resets |
| HIL-03 | IF-01 | Fixture breaks BT UART lines / holds CTS | BT marked unavailable, one reset per 60 s, other sources unaffected |
| HIL-04 | IF-03 | Fixture toggles SPDIF\_INT, simulates lock loss | Mute latency ≤ 10 ms over 1 000 events |

### 6.5 Negative and fault-injection tests

| ID | Covers | Fault | Pass criterion |
| --- | --- | --- | --- |
| NT-01 | FW-INPUT-002 | Source selector unplugged (all lines high) | RCA at boot, fault shown |
| NT-02 | FW-EQ-001 | Two mode lines shorted | Bypass + fault |
| NT-03 | FW-CFG-002/003 | Erase or corrupt both config pages | Defaults loaded, "CONFIG RESET" logged, audio unaffected |
| NT-04 | FW-MON-006 | BT IC held in reset / removed | Boot completes; BT unavailable; analog and optical work |
| NT-05 | FW-MON-007 | CS8416 SDA held low | Boot completes; optical unavailable; I²C bus recovery attempted |
| NT-06 | FW-DISPLAY-006 | Display FPC disconnected | Operation continues; fault LED steady; logged |
| NT-07 | FW-MON-001 | −15 V rail removed | Safe state within 300 ms; message (if display powered) |
| NT-08 | FW-ERR-007 | Inject hard fault (invalid pointer) in a test build | Safe GPIO state, reset, fault address logged |
| NT-09 | FW-ERR-006 | Block main loop in a test build | Watchdog reset ≤ 500 ms, logged |

### 6.6 Common data for every test

- **Equipment:** target board or complete amplifier, ST-LINK (or equivalent SWD probe), USB-UART adapter, 8-channel logic analyser, oscilloscope, bench supply, S/PDIF source, two phones (SBC-only and AAC), 8 Ω dummy loads, HIL fixture (a second MCU board with DAC and GPIO — test equipment, not product hardware).
- **Dependencies and limitations:** IT/ST/HIL require the hardware stages in Hardware Specifications §12 to be built; timing pass limits use the *(default)* constants and must be re-baselined when bench values replace them; Bluetooth behaviour depends on the phone's stack and is tested with at least two phones.
- **Records:** test ID, firmware version, hardware revision, date, result, log file.

## 7. Firmware risks and open questions

The hardest firmware part is the Bluetooth host-mode integration, because its command set and configuration live in a third-party IC with its own firmware; the calculated display is second, because its accuracy depends on calibration data from hardware that does not exist yet. Selector handling and relay sequencing are routine.

### 7.1 Required answers

| Question | Answer |
| --- | --- |
| Most difficult part | IS2083BM host-mode control (UART command set, event handling, pairing and reconnection behaviour, interaction with phone stacks), then display calibration tables and fixed-point curve performance on a Cortex-M0+. |
| Still unclear | BT IC configuration method and baud rate (DEC-10); AVRCP volume handling (DEC-09); CS8416 software vs hardware mode (DEC-12); position-4 behaviour (DEC-06); K-MUTE default (DEC-22); whether the MCU monitors ±V\_PA or controls the SMPS (DEC-20); display panel and its init sequence (DEC-16); final MCU confirmation and pin map. |
| Hardware dependencies | Sense-gang pots (RISK-05) define the display data path; relay and mute timings come from bench measurement; protection status wiring (DEC-05); rail divider ratios; panel choice. |
| Needs hardware prototypes first | BT integration (real IC + RF); S/PDIF lock and non-PCM behaviour; click-free switching timings; calibration tables (need built EQ networks); watchdog/brown-out behaviour with the real SMPS. |
| Test first | (1) Selector decoding and relay/mute sequencing on a minimal MCU board with relays — lowest risk, unblocks everything; (2) BT IC bring-up over UART on a breadboard-grade test PCB (test equipment, not product); (3) CS8416 lock and status; (4) display driver and incremental curve redraw timing (FW-RES-007/008). |
| Risks to integration or validation | Listed below. |

### 7.2 Firmware risks (prioritized, relevance assessed against this architecture)

| ID | Risk | Relevance | Why it matters | Mitigation |
| --- | --- | --- | --- | --- |
| FRISK-01 | BT host-mode behaviour differs from documentation or between phones | High | Blocks the Bluetooth source | Early bring-up; test with ≥ 2 phones; keep BT logic in one driver module |
| FRISK-02 | Curve redraw too slow on M0+ (no FPU, SPI bandwidth) | Medium | 10 Hz target missed; display lags controls | Fixed-point tables, incremental redraw; fallback STM32G0B1 or lower rate |
| FRISK-03 | Calibration tables depend on unbuilt EQ networks and pot sourcing | Medium | Display accuracy (DEC-17) | Generate tables by script from SPICE; refresh after bench |
| FRISK-04 | Relay switching clicks despite mute sequencing | Medium | User experience | Timings are constants; tune on the bench |
| FRISK-05 | Power-on sequencing with the SMPS (brown-out, rail order) | Medium | Spurious faults or resets at power-up | BOR level setting; rail checks with hysteresis; HIL-01 |
| FRISK-06 | Optical control (non-PCM detection, lock flapping) | Low–medium | Wrong mute behaviour with TVs | IT-05 with several TVs; debounce lock status |
| FRISK-07 | Selector behaviour (bounce, break-before-make gaps) | Low | Handled by the 200 ms invalid window | UT-01 … 03, HIL-02 |
| FRISK-08 | Peripheral init failures | Low | Designed to degrade gracefully | NT-04 … 06 |
| FRISK-09 | Scope creep toward automatic EQ in firmware | Low | Contradicts FW-SCOPE-001 and needs hardware not fitted | Requirement review; position-4 tests ST-07, UT-04 |
