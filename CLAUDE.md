# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository state

Git repo (branch `main`). Markdown design documents for a Hi-Fi stereo amplifier live in `docs/`; `firmware/` holds only the empty planned folder skeleton (`.gitkeep` placeholders) — no source code or build system yet. `simulations/` holds the ngspice simulations (see below). Nothing has been built or measured; simulation results are design evidence, not verification. Do not claim any behaviour is "implemented" or "verified".

The documents form a requirements → specification chain for hardware and for firmware. Other documents refer to each other by title ("Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.1"), not file name:

| Document | Role |
| --- | --- |
| `docs/hardware/hardware-requirements.md` | *What* the hardware shall do. HW-xxx requirements, DEC-xx decisions, RISK-xx, HW↔FW traceability matrix (§5). |
| `docs/hardware/hardware-specifications.md` | *How* the hardware does it: zones/PCB, signal paths, EQ, display, PSU, MCU pin/GPIO budget (§10), parts list (§11), undesigned stages (§12). |
| `docs/hardware/hardware-calculations.md` | Every derivation (formula, inputs tagged REQ/DS/Assumption, result) behind the hardware numbers. When a value changes in the requirements or specs, recompute and update it here too. §14: Stage 4 component ratings (power, voltage, tolerance) traced to requirements. |
| `docs/hardware/power-budget.md` | Current and power each **confirmed** stage draws from each supply network (Stage 4 only so far); add stages as they are designed. |
| `docs/hardware/power-tree.md` | Where each supply network (N1 ±VPA, N2 ±17 V, N3 +12 V, N4 +3V3) comes from, which boards/zones it reaches, returns, on/off states. Zone P (Stage 4) takes N1–N3 only. |
| `docs/hardware/stage4-connection-table.md` / `.csv` | Stage 4 (both channels in Zone P of the main PCB, one sheet per channel) pin-by-pin connection table with net labels, for drawing the schematic; Drawn/Checked columns track progress. Includes the speaker-protection switch, DC detector, rail monitor and timing/latch logic and status lines to the MCU (CR-25 blocks 1–5; the MCU-side pull-up network is left to the MCU stage). The table is a guide only: the author's schematic may use other net names, designators and part letters. |
| `docs/datasheets/` | Component datasheets (PDF) used as sources (Stage 4 transistors, op-amps, TLA431/TL431, speaker-protection switch parts). Local only — ignored by git (`.gitignore`). |
| `docs/simulation-reports/` | Simulation reports in Markdown (e.g. `stage4-round1.md`), figures in `img/<report>/`. Every number comes from the run's `out/summary.json`. |
| `docs/hardware/Amplifier.md` | Legacy Rev. 2.0 original specification (Spanish). **Read-only reference — never modify.** Local only — ignored by git. |
| `docs/firmware/firmware-requirements.md` | *What* the firmware shall do. FW-xxx requirements and the full test plan (UT/IT/ST/HIL/NT). |
| `docs/firmware/firmware-specifications.md` | *How* the firmware does it: modules, scheduling, `fw_config.h` constants, state machine, routing tables, interface table IF-01…IF-10, provisional programming/flashing manual. |

File names carry no revision; the revision is the one in each document's internal heading (hardware requirements, specifications and calculations Rev. 0.5.557, Stage 4 connection table Rev. 0.10, power budget and power tree Rev. 0.3, firmware documents Rev. 0.2), and git history tracks changes. Pre-release revisions are 0.x; **Rev. 1.0 is reserved for the final product** — never number a working issue 1.0 or above. "Rev. 2.0" inside the docs is the legacy original spec (`Amplifier.md`), not a revision of these files. Docs authored by Cristian Camilo Osorio Mesa.

## Simulations (`simulations/`)

- `simulations/models/`: every device model; netlists include `models/all.lib`. Manufacturer models are **never tracked** (licence): `.gitignore` keeps only `all.lib`, `behavioural.lib`, `build_vendor_libs.py` and `README.md` there; new vendor models go in their own (ignored) file, included from `all.lib`, and are listed in `models/README.md`. The IRFP240/IRFP9240 models carry a `vtotc` correction (the stock VDMOS gate-voltage drift has the wrong sign).
- `simulations/stage4/`: `stage4.py` builds parametrised netlists (every option is a `cfg(...)` key; defaults reproduce round 1 exactly), `run_studies.py` runs round 1 (`out/summary.json`), `run_round2.py` runs round 2 with the vendor models (`out/round2/summary.json`, `plots/round2/`), `run_round3.py` runs round 3 (candidates × input filter, input/feedback and R10 sweeps, checks of the recommended design selected with `R3_REC`, `R3_FB`, `R3_R10`, `R3_FILT`; `out/round3/`, `plots/round3/`), `make_plots.py` adds figures to `plots/`, `run_stress.py` gives every part's power/voltage stress at the 28.5 V rail limit for Calculations §14 (`out/stress/summary.json`). `run_limiter.py` studies the output current limiter (protection item #4: V-I limiter, the 220 pF collector–base fix of its limit cycle, the optocoupler LED of the latched disconnect; `out/limiter/`, `plots/limiter/`) and `run_rf.py` the RF immunity of the speaker terminal (`out/rf/`, `plots/rf/`). `simulations/model_check/check_models.py` checks each model against its datasheet. `simulations/qucs/` holds the user's Qucs-S prototype schematics (reference only).
- Run with the user's Python venv: `source ~/PythonEnvs/Numpy/bin/activate`, then `cd simulations/stage4 && python run_studies.py [loop closed slew thd noise thermal servo]` or `python run_round2.py [loop closed slew psrr dc thermal noise thd]` (THD runs 10 in parallel, ≈ 1 h), or `python run_round3.py <study> ...` (see its docstring). Requires `ngspice` (v47).
- ngspice pitfalls met so far: node names must not collide with existing ones (servo nodes vs MOSFET sources `sp`/`sn`); in subcircuits use `B` sources with `min`/`max` (an `E … value={limit(...)}` output silently stayed at 0 V); check THD runs for oscillation before trusting them; TI op-amp models need `set ngbehavior=psa` (written to `.spiceinit` by `run()`) and do not converge inside the power amplifier (use the parametrised behavioural `OPAMP`); never put a literal 0 Ω resistor in a netlist (transient fails); the servo senses the output after the loop-break source VINJ (round 3 onward), so `loop_full` measures the whole loop 0.01 Hz–200 MHz; run square waves DC-coupled (with the servo on, the operating point is solved at the pulse's start value); with the TI OPA1612 buffer as source (`buffer="opa1612"`) use ≥ 20 ns edges and expect the relaxed-tolerance (and occasionally gear) retry in THD runs.
- Reports are written by hand in `docs/simulation-reports/` as Markdown only (no HTML report).

## Conventions when editing the docs

- **Every documentation change requires a new revision.** Before editing, bump the revision of each document whose content changes (0.1 → 0.2 → …; the user may choose intermediate numbers such as 0.2.5 — ask or follow their numbering; never reach 1.0), update its date and add an entry to its change history. Documents can have different revisions. Do not edit an untouched document (e.g. firmware docs during a hardware change) just to update its cross-references or derived values; note the pending follow-up in the changed document instead. One revision per committed change set; edits before the commit stay in the same revision.
- Requirements and specs are deliberately split; keep "what" in the Requirements docs and "how" in the Specifications docs, and keep cross-references consistent.
- ID schemes: `HW-<AREA>-nnn`, `FW-<AREA>-nnn`, `DEC-nn` (decisions), `RISK-nn` / `FRISK-nn`, `IF-nn` (interfaces), tests `UT/IT/ST/HIL/NT-nn`. Every FW requirement carries a "Verify" test ID; when adding or renumbering a requirement update the test tables (FW Requirements §6) and traceability (HW Requirements §5).
- Status tags: CONF / MOD / NEW / PROP / FUT / OPEN / SUPERSEDED (HW); CONF / NEW / OPT / OPEN (FW). Proposed values are italicised *(default)* and are meant to live in a single `fw_config.h`; unresolved items are tracked as DEC-xx, not guessed.
- Honest-status wording matters: the display shows a *calculated* curve (the word "CALCULATED" must appear, "measured" must never appear — FW-DISPLAY-002/UT-05), and position 4 (auto digital EQ) is "not implemented".

## Architecture (the big picture)

**Product:** 2.0 integrated amp (≥10 W/ch @ 8 Ω, ≥20 W @ 4 Ω, Class A to ≈3.2 W @ 8 Ω with 450 mA idle — CR-18), discrete-IC design (no modules/dev boards, CR-14). Sources: RCA, 3.5 mm jack, Bluetooth (Microchip IS2083BM chip), optical S/PDIF (CS8416 → PCM5102A DAC). Analog EQ with four mode positions: 1 bypass, 2 10-band graphic, 3 3-band parametric, 4 auto digital EQ (**FUT**, documentation only → behaves as bypass with a "not implemented" notice). Rev. 2.0 (`Amplifier.md`) is superseded and not in this directory.

**Key principle — the MCU is a control plane only** (STM32G071RBT6, proposed, Cortex-M0+):
- Never touches audio samples (FW-SCOPE-002); I²S runs IS2083BM/CS8416 → SN74LVC157A mux → PCM5102A in hardware.
- Never sets EQ parameters (physical pots; MCU only reads 19 "sense gangs" via 3× CD74HC4051 muxes + ADC to *draw* the curve).
- Implements no damage-preventing protection (FW-SCOPE-004): protection is hardware-only. The whole protection layer was removed in HW Rev. 0.4 / FW Rev. 0.2 (CR-22) and is being redesigned from zero (HW Requirements §4.13, DEC-26); only the 65 °C thermal cut-off of the power-amp rails (HW-THM-005) and protective earth remain. Mains-input and SMPS protections are designed in the power-supply stage. Firmware muting (K-MUTE, XSMT) is a comfort feature, kept but to be reconsidered in the redesign.

**Firmware design** (single-threaded super-loop, no RTOS; 1 ms tick, cooperative tasks, no task >5 ms, IWDG 500 ms fed at end of loop):
- Layers: `bsp` (only code touching registers) → drivers (`relays, selectors, adc_sense, display_st7789, cs8416, bt_is2083`) → app (`state_machine, input, eq_mode, monitor, ui, curve_model, config_store, diag`).
- One 7-state machine: INIT, NORMAL (pos 1–3), NORMAL (pos 4), INPUT TRANS., EQ TRANS., FAULT, LATCHED.
- Output for any state = source routing row (K-ANA, K-SRC, I2S_SEL, XSMT) + mode routing row (K-EQ1, K-EQ2) + mute sequence; both tables are constant data (FW Spec §4).
- Every source or mode change follows the same sequence: mute → wait t_mute → switch relays/mux → wait t_settle → unmute (digital sources unmute only after BT streaming / CS8416 lock + PCM). A new change restarts it.
- Boot forces safe outputs first, brings peripherals up one at a time, tolerates BT/CS8416/display failure (degrade, never block the analog path), and unmutes only when four conditions hold (FW-BOOT-011).
- Display curve: 19 controls → calibration tables (ADC code→gain/f0/Q, generated from SPICE/bench into `data/`) → fixed-point peaking-filter sum at 64 log points; incremental redraw ≤10 Hz over SPI.
- Persistent data only: backlight/display config + 32-entry fault log, two alternating flash pages with CRC-32. EQ and selector positions are never stored.

## Planned firmware tooling (provisional — FW Spec §6, no code exists yet)

Layout `firmware/{config,cmake,bsp,drivers,app,data,tests,tools}` (folders already created, empty); arm-none-eabi-gcc + STM32CubeG0 LL drivers + CMake/Ninja; host unit tests (Unity/GoogleTest) for hardware-independent modules; cppcheck, warnings as errors. Build types Debug / Release / Test (Test = fault-injection hooks, never shipped). Documented command forms:

```
cmake -S firmware -B build -G Ninja -DCMAKE_TOOLCHAIN_FILE=cmake/arm-gcc-toolchain.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build
STM32_Programmer_CLI -c port=SWD mode=UR -w build/amp_fw.elf -v -rst
```

Check the linker map against FW-RES-001/002 (≤75 % flash, ≤60 % RAM) after each build. The MCU and pin map are unconfirmed; these commands are "typical forms to check", not verified.

## Open decisions to check before assuming behaviour

DEC-06 (position-4 behaviour), DEC-09 (AVRCP volume / BT while unselected), DEC-10 (IS2083BM config & baud), DEC-11 (Bluetooth part — **reopened** Rev. 0.5.54: the part may change, the RF section is deferred; don't design anything that depends on the IS2083BM), DEC-12 (CS8416 software vs hardware mode), DEC-16 (display panel/backlight), DEC-20 (PSU control / ±V_PA sensing), DEC-22 (K-MUTE default), DEC-23 (service button), DEC-24 (jack front/rear), DEC-26 (protection layer, redesigned from zero). Stage 4 is designed in simulation (rounds 1–3, CR-23/CR-24: two-pole compensation, R_E 100 Ω, Rin = Rf = 1 kΩ, input filter, R10 2.2 kΩ, TLA431 bias network on the MOSFET body with a warm trim); only bench verification remains. Board partition decided (DEC-30, CR-26): power supply on its own PCB, everything else on one two-layer main PCB (components on top) in Zones A / D / P / S. Stage 4 speaker protection is specified (CR-25, HW-PROT-001 … 007, Spec §8.2); its switch (block 1), DC detector (block 2, TLV1824, ±1.5 V, τ 0.38 s, HW-PROT-002 ≤ 25 ms; offset and thresholds from its own 7.49 V TLA431B reference since Rev. 0.5.554) and rail monitor (block 3, TLA431B + TLV1824, connect ≥ 26.5 V / 27 V nominal, disconnect ≈ 24 V, output `RAILS_OK`; its third comparator is a +12 V watch, 10.4 V off / 10.9 V on, with a 220 µF hold-up capacitor, Rev. 0.5.554) and timing/latch logic (block 4, CD4093B ×2 + CD4013B on +12 V, power-on delay 3 s nominal 1.7–5.3 s, arming 1.9–5.3 s, overlapping since Rev. 0.5.554: connection 1.74–5.40 s after the rails are OK) and status lines (block 5, three 2N7002 open-drain lines SPK_OFF / SPK_FAULT_L / SPK_FAULT_R, high = disconnected / fault) are designed. The output short-circuit protection is specified (CR-27, HW-PROT-008, Rev. 0.5.555): a V-I limiter per output MOSFET (2N5551 / 2N5401, Ra 3.3 kΩ, Rb 1.1 kΩ, Rv 82 kΩ, 220 pF collector–base against a limit cycle) and a latched disconnect within ≤ 100 ms (LTV-827S LEDs in the limiter collectors, 10 kΩ / 220 kΩ / 2.2 µF, U303 comparator 4 into both DC latches). Block 3 is drawn and merged into `main`; blocks 4–5 are committed on branch `beta`, not yet drawn; the other Stage 4 protection items are being decided one by one under DEC-26. Full list in HW Requirements §6.1.
