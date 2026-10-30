# Hi-Fi Stereo Amplifier — Firmware Specifications Rev. 0.2

Oct 30, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. Older labels in this set are legacy: "Rev. 2.0" is the original amplifier specification (Amplifier.md, superseded), and the earlier issues of these documents were numbered 3.0/3.1 (hardware requirements), 1.0 (hardware specifications), 1.0/1.1 (firmware requirements) and 1.0 (firmware specifications); all are replaced by Rev. 0.1.

## 0. Purpose

This document specifies how the firmware meets the *Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2*: software architecture, startup sequence, state machine, routing tables, the signal-level hardware interface, and the programming and debugging procedure. Requirement IDs (FW-xxx), test IDs (UT/IT/ST/HIL/NT) and decision IDs (DEC-xx) refer to the Firmware Requirements and the two hardware documents. Nothing here has been implemented; values marked *(default)* are proposed constants to be replaced by bench measurements.

Related documents: Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 · Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.4 · Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.4

**Changes in Rev. 0.2:** protection layer removed (Hardware Requirements CR-22): thermal and speaker-relay status inputs (ST\_THERM, ST\_SPKRLY), heatsink-NTC channels and their constants (TEMP\_WARN\_C, TEMP\_CLEAR\_C, SPKRLY\_TIMEOUT\_S) deleted; IF-07 and the monitor module updated.

**Changes in Rev. 0.1** (since the combined firmware document, legacy Rev. 1.0): the source selector has four positions (RCA, Jack, Bluetooth, Optical) and the firmware drives a fifth relay, K-ANA; the IS2083BM is confirmed as the Bluetooth chip.

## 1. Architecture

The firmware is a single-threaded, event-driven super-loop in three layers: a board-support layer (the only code that touches registers), device drivers, and application modules around one state machine. No RTOS is needed because every task is short and periodic.

&#91;embedded content: Hardware/firmware block diagram · interfaces IF-01 … IF-09\]

Double-headed arrows are bidirectional buses. The I²S audio lines run between the IS2083BM, CS8416, mux and DAC without passing through the MCU (FW-SCOPE-002).

### 1.1 Modules

| Layer | Module | Responsibility | Requirements |
| --- | --- | --- | --- |
| App | state\_machine | States and transitions (§3) | FW-ERR-001 … 007 |
| App | input | Source decode, transition sequence, unmute conditions | FW-INPUT-001 … 006 |
| App | eq\_mode | Mode decode, relay map, position-4 notice | FW-EQ-001 … 006 |
| App | monitor | Rails, peripheral health | FW-MON-001, 002, 006, 007 |
| App | ui | Screen layout, status line, LEDs | FW-DISPLAY-001, 002, 006, 007 |
| App | curve\_model | ADC code → band parameters → 64-point magnitude, fixed point | FW-DISPLAY-003 … 005 |
| App | config\_store | Two-slot CRC-protected flash records, fault log | FW-CFG-001 … 004 |
| App | diag | Banner, console commands, service mode | FW-DIAG-001 … 004 |
| Driver | relays | Five relay outputs, K-MUTE, XSMT, mux select; enforces safe state | FW-BOOT-001 |
| Driver | selectors | 10 ms sampling, debounce, one-hot validation (4 + 4 lines) | FW-INPUT-001, FW-EQ-001 |
| Driver | adc\_sense | Mux addressing, settle, averaging, rail channels | IF-06 |
| Driver | display\_st7789 | Panel init, windowed writes, DMA, incremental curve redraw | IF-05, FW-RES-008 |
| Driver | cs8416 | Register setup, status read, interrupt handling, bus recovery | IF-02, IF-03 |
| Driver | bt\_is2083 | Host-mode command set over UART, event parser, reset | IF-01 |
| BSP | bsp | Clocks, pins, IWDG, DMA, tick, fault handler | FW-BOOT-002, FW-ERR-006/007 |

### 1.2 Scheduling

| Task | Period | Budget |
| --- | --- | --- |
| Selector sampling | 10 ms | < 0.1 ms |
| Sense scan (19 channels, 4× averaging) | 20 ms | < 1 ms |
| Monitor (rails, status) | 100 ms | < 0.5 ms |
| Curve compute + incremental redraw | On change, ≤ every 100 ms | ≤ 100 ms total, split into ≤ 5 ms slices (FW-RES-009) |
| BT / CS8416 event handling | Event-driven (UART RX DMA, EXTI) | < 1 ms per event |
| Watchdog feed | End of each loop pass | — |

### 1.3 Configuration constants (all *(default)*, in `fw_config.h`)

| Constant | Value | Used by |
| --- | --- | --- |
| SEL\_SAMPLE\_MS / SEL\_DEBOUNCE\_N | 10 ms / 5 | FW-INPUT-001, FW-EQ-001 |
| SEL\_INVALID\_MS | 200 ms | FW-INPUT-002 |
| T\_MUTE\_MS / T\_SETTLE\_MS | 20 ms / 50 ms | FW-INPUT-003, FW-EQ-003 |
| BT\_DISCOVERABLE\_S | 120 s | FW-INPUT-004 |
| OPT\_MUTE\_LATENCY\_MS | 10 ms | FW-INPUT-006 |
| SENSE\_PERIOD\_MS / SENSE\_HYST\_CODES | 20 ms / 8 | FW-DISPLAY-003 |
| REDRAW\_MIN\_MS | 100 ms | FW-DISPLAY-003 |
| RAIL\_TOL\_PCT / RAIL\_RECOVER\_MS | 8 % / 1000 ms | FW-MON-001 |
| UART\_TIMEOUT\_MS / I2C\_TIMEOUT\_MS | 500 / 10 ms | FW-MON-006/007 |
| IWDG\_TIMEOUT\_MS | 500 ms | FW-ERR-006 |
| CFG\_WRITE\_MIN\_S | 10 s | FW-CFG-004 |
| DBG\_BAUD | 115 200 | FW-DIAG-001 |

## 2. Startup sequence

Startup implements FW-BOOT-001 … 011: outputs are forced safe first, rails are checked, peripherals are brought up one at a time without any single failure stopping the amplifier, and audio is unmuted only when every condition holds. Target: audio within 4 s of power-on *(default)*.

&#91;embedded content: Startup flowchart · reset to NORMAL, with fault and degraded branches\]

An invalid source reading at boot selects RCA (all relays off); an invalid mode reading selects bypass. Either case is shown as a selector fault but does not block startup.

## 3. Main state machine

Seven states cover all behaviour; position 4 is drawn as its own state so it can never be mistaken for an operating auto-EQ. Events come from the 10 ms selector poll, the 100 ms monitor and peripheral interrupts.

&#91;embedded content: Main state machine · 7 states including position 4\]

Moving between positions 1–3 and position 4 also passes through EQ TRANS., and every source change (RCA ↔ Jack included) passes through INPUT TRANS. A fault in any state leads to FAULT.

| State | Entry actions | Exits |
| --- | --- | --- |
| INIT | Safe outputs, startup sequence (§2) | Unmute conditions met → NORMAL; rail fault → FAULT |
| NORMAL · positions 1–3 | Routing per §4, unmuted, curve drawn | Source change → INPUT TRANS.; mode change → EQ TRANS.; fault → FAULT |
| NORMAL · position 4 | Bypass relays, "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE", flat curve, LED 1 Hz | Same as above |
| INPUT TRANS. | Mute; set K-ANA, K-SRC, I2S\_SEL per §4.1; settle; wait for unmute condition | Done → NORMAL; new change → restart; fault → FAULT |
| EQ TRANS. | Mute; set K-EQ1, K-EQ2 per §4.2; settle; unmute | Done → NORMAL; fault → FAULT |
| FAULT | Safe state, message, log | Cause cleared for its recovery time → NORMAL via re-routing and unmute checks; 3rd fault in 10 min or 3rd watchdog reset in 60 s → LATCHED |
| LATCHED | Safe state, "FAULT — POWER CYCLE" | Power cycle only |

A missing peripheral (IS2083BM or CS8416) is not a FAULT: the system stays in NORMAL and that source shows "unavailable" while selected (FW-MON-006/007).

## 4. Routing tables

The firmware holds these two tables as constant data; the relay outputs for any state are the source row combined with the mode row, plus K-MUTE and XSMT from the mute sequence.

### 4.1 Source selector → outputs (FW-INPUT)

| Code (one-hot) | Source | K-ANA | K-SRC | I2S\_SEL | DAC XSMT after transition | Unmute condition |
| --- | --- | --- | --- | --- | --- | --- |
| SRC\_RCA | RCA | 0 | 0 | unchanged | low (DAC unused) | Settle elapsed |
| SRC\_JACK | 3.5 mm jack | 1 | 0 | unchanged | low (DAC unused) | Settle elapsed |
| SRC\_BT | Bluetooth | 0 | 1 | BT | high when streaming | A2DP stream active (FW-INPUT-005) |
| SRC\_OPT | Optical | 0 | 1 | S/PDIF | high when locked PCM | Lock, no error, PCM (FW-INPUT-006) |
| none / several > 200 ms | invalid | keep last valid (boot: RCA) |  |  |  | Fault shown (FW-INPUT-002) |

### 4.2 Mode selector → outputs (FW-EQ)

| Code (one-hot) | Mode | K-EQ1 | K-EQ2 | Display | LED |
| --- | --- | --- | --- | --- | --- |
| MODE\_1 | Bypass | 0 | 0 | Flat "BYPASS" | Mode LED steady |
| MODE\_2 | Graphic | 1 | 0 | 10-band calculated curve | Steady |
| MODE\_3 | Parametric | 1 | 1 | 3-band calculated curve | Steady |
| MODE\_4 | Auto digital (not implemented) | 0 | 0 | "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE", flat | Blink 1 Hz |
| invalid > 200 ms | — | 0 | 0 | "MODE SELECTOR FAULT" | Fault LED |

### 4.3 Safe state

K-MUTE = muted, DAC XSMT = low, K-ANA = K-SRC = K-EQ1 = K-EQ2 = 0 (RCA, bypass), BT and CS8416 resets as last commanded (held low only at boot), backlight on, fault LED on. The same levels are held by external pull resistors whenever the MCU pins float.

## 5. Hardware/firmware interface specification

Ten interfaces connect firmware to hardware. Pin assignments, bus addresses and exact timing are TBD until schematic capture and datasheet review; voltage levels are given only where the hardware documents fix them.

| IF | Connected components | Signals (direction from MCU) | Protocol / signalling | Levels | Timing | Initialization | Error conditions | Hardware dependency | Verification |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IF-01 | MCU ↔ IS2083BM chip | BT\_TX (out), BT\_RX (in), BT\_RTS (out), BT\_CTS (in), BT\_RST\_N (out, open-drain), BT\_STATUS (in) | UART 8N1 + HW flow control, Microchip host command set | 3.3 V CMOS (VDD\_IO 3.0–3.6 V) | Baud rate TBD (chip config); reset pulse TBD (datasheet) | Hold reset ≥ TBD ms, release, wait for ready event ≤ TBD s | No ready event; no reply in 500 ms; framing errors | IS2083BM configuration (DEC-10) | IT-04, NT-04 |
| IF-02 | MCU → CS8416 | SCL, SDA (bidir), SPDIF\_RST\_N (out) | I²C master, software mode | 3.3 V (VL) | 100 kHz *(default)*; address TBD from strapping | Release reset, write control registers, read ID | NACK, 10 ms timeout, unexpected ID | DEC-12 | IT-05, NT-05 |
| IF-03 | CS8416 → MCU | SPDIF\_INT (in, EXTI) | Level/edge per register config | 3.3 V | Mute ≤ 10 ms after event *(default)* | Interrupt mask set in IF-02 init | Stuck active | IF-02 | IT-05, HIL-04 |
| IF-04 | IS2083BM / CS8416 → SN74LVC157A → PCM5102A | I2S\_SEL (out), DAC\_XSMT (out) | GPIO; the I²S audio lines are not touched by the MCU | 3.3 V | XSMT ramp per PCM5102A datasheet (TBD) | I2S\_SEL = BT, XSMT low (pull-downs) | Not detectable by MCU | Hardware Spec §3.4 | IT-03, ST-03, ST-04 |
| IF-05 | MCU → TFT (ST7789V class) | SCK, MOSI, CS\_N, DC, LCD\_RST\_N (out), BL\_PWM (out) | SPI, write-only | 3.3 V | SCK ≤ 10 MHz; PWM ≥ 25 kHz | Reset, panel init sequence (TBD), static frame | No read-back unless MISO wired (TBD) | Panel (DEC-16) | IT-06, NT-06 |
| IF-06 | Sense gangs, rail dividers → 3 × CD74HC4051 → ADC | MUX\_A0..A2 (out), ADC\_MUX0..2 (in), ADC\_RAILS (in) | Analog, ratiometric to 3.0 V reference | 0–3.0 V | Settle ≥ TBD µs after address change; 20 ms scan | ADC calibration; reference check channel | Out-of-range reading; reference missing | REF3030, RC values | UT-06, IT-07, IT-08 |
| IF-07 | Selectors, relays, LEDs, status | SRC\_RCA, SRC\_JACK, SRC\_BT, SRC\_OPT (in, pull-up); MODE\_1..4 (in, pull-up); K\_ANA, K\_SRC, K\_EQ1, K\_EQ2, K\_MUTE (out → drivers); LED ×4 (out); ST\_PG (in, opto, optional, DEC-20) | GPIO | 3.3 V; relay coils 5 V via drivers | Debounce 50 ms; relay settle 50 ms *(defaults)* | Outputs to safe state before any other init | Invalid one-hot codes, stuck inputs | DEC-20, DEC-22 | UT-01 … 04, IT-01 … 03 |
| IF-08 | Debug probe ↔ MCU | SWDIO, SWCLK, NRST, GND, VTref | Arm SWD | 3.3 V | Probe-defined | Always enabled | Cannot connect → connect-under-reset | Header in Zone D | §6 |
| IF-09 | MCU ↔ USB-UART adapter | DBG\_TX (out), DBG\_RX (in) | UART 115 200 8N1 *(default)* | 3.3 V | — | Banner at boot | — | Header in Zone D | ST-01 |
| IF-10 | PC tool ↔ IS2083BM | Per Microchip programming method (TBD) | TBD | 3.3 V | — | Factory configuration | — | DEC-10 | Production step |

## 6. Programming, flashing and debugging manual

**PROVISIONAL.** The STM32G071RBT6 is proposed, not confirmed, and no schematic exists. The workflow below is the expected one for that family. Commands are typical forms to check against the installed tool versions, and no pin numbers are assigned. Re-issue this section once the MCU is confirmed and the board is drawn.

### 6.1 Selection criteria if the MCU changes

SWD (or equivalent) programming and debugging with free tools; GCC toolchain; vendor low-level drivers; the peripheral set of Hardware Spec §10.1; connect-under-reset recovery.

### 6.2 Tools

| Item | Proposed |
| --- | --- |
| Compiler | Arm GNU Toolchain (arm-none-eabi-gcc), version pinned in the repository |
| SDK / drivers | STM32CubeG0, LL drivers preferred over HAL for size and determinism |
| Pin/clock planning | STM32CubeMX, generated code kept in its own folder |
| Build | CMake + Ninja |
| IDE (optional) | STM32CubeIDE or VS Code with Cortex-Debug |
| Programmer | STM32CubeProgrammer (GUI/CLI) or OpenOCD |
| Probe | ST-LINK/V3 or V2, or a CMSIS-DAP probe (test equipment, not product) |
| Serial terminal | Any, via a 3.3 V USB-UART adapter |
| Unit tests | Unity or GoogleTest on the host |
| Static analysis | cppcheck; warnings as errors |

### 6.3 Project organization

```
firmware/
  CMakeLists.txt
  cmake/arm-gcc-toolchain.cmake
  config/fw_config.h        # all (default) timing constants and thresholds
  bsp/                      # pin map, clocks, LL init (only layer touching registers)
  drivers/                  # relays, selectors, adc_sense, display_st7789, cs8416, bt_is2083
  app/                      # state machine, input, eq_mode, monitor, ui, curve_model, config_store, diag
  data/                     # calibration tables generated from SPICE/bench
  tests/                    # host unit tests with driver mocks
  tools/                    # table generator, version stamping
```

Build types: `Debug` (-Og, asserts on, verbose console), `Release` (-Os, asserts log and enter safe state), `Test` (fault-injection hooks for NT-08/NT-09; never shipped).

### 6.4 Building

```
cmake -S firmware -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=cmake/arm-gcc-toolchain.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

Outputs `amp_fw.elf`, `amp_fw.hex`, `amp_fw.map`; check the map against FW-RES-001/002 after every build.

### 6.5 Programming interface

A 2 × 5 1.27 mm Cortex Debug header in Zone D (SWDIO, SWCLK, NRST, GND, VTref) and a 3-pin debug-UART header (TX, RX, GND), both inside the chassis. Pin positions TBD at schematic capture.

### 6.6 Flashing

1. Power the amplifier with speakers disconnected or dummy loads fitted.
2. Connect the probe; confirm VTref reads 3.3 V.
3. Flash and verify with connect-under-reset (typical forms):

```
STM32_Programmer_CLI -c port=SWD mode=UR -w build/amp_fw.elf -v -rst
# or
openocd -f interface/stlink.cfg -f target/stm32g0x.cfg -c "program build/amp_fw.elf verify reset exit"
```

4. On a new MCU, check option bytes: brown-out level, boot from flash, read-out protection level 0 (FW-DIAG-004).

### 6.7 First-boot verification

1. Open the console at 115 200 8N1 and power-cycle.
2. Confirm the banner: version, build hash, reset cause "power-on".
3. `status`: rails OK, BT ready, CS8416 ID read, display OK.
4. `sense`: move every control; each value changes monotonically.
5. Rotate both selectors through all four positions each; confirm logged states and relay clicks, including K-ANA for RCA ↔ Jack.
6. Only then connect loudspeakers and run ST-01.

### 6.8 Debugging and fault diagnosis

| Symptom | Check |
| --- | --- |
| Probe cannot connect | NRST wired; connect-under-reset; VTref; option bytes not at RDP level 1 |
| No console output | Baud rate, TX/RX swap, adapter at 3.3 V |
| Stays muted | `status` names the unmet unmute condition |
| Wrong analog input heard | K-ANA drive and relay; SRC\_RCA / SRC\_JACK wiring in `status` |
| Repeated resets | Reset cause in banner; `faults` log; watchdog or brown-out |
| Display blank | Panel reset/init sequence, SPI mode, backlight PWM |
| BT not ready | BT\_RST\_N level, UART flow-control lines, IS2083BM configuration (DEC-10) |
| Optical not locking | CS8416 register dump, input selection, TOSLINK receiver supply |

Use breakpoints only with speakers disconnected: a halted MCU freezes relays and mutes in their current state.

### 6.9 Version identification

Per FW-UPDATE-002: printed in the banner and by `status`, and readable over SWD at a fixed version-block address (TBD in the linker script). The release tag matches `MAJOR.MINOR.PATCH`.

### 6.10 Recovery and reflashing

An interrupted flash leaves the MCU without valid firmware; relays stay de-energized and K-MUTE mutes, so the amplifier is silent. Recover by mass-erase and reflash over SWD with connect-under-reset. There is no bootloader or field update (FW-UPDATE-001). The IS2083BM is configured with Microchip's own tools via IF-10 (procedure TBD, DEC-10).
