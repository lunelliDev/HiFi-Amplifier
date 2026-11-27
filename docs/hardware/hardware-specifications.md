# Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.822

Nov 26, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. Older labels in this set are legacy: "Rev. 2.0" is the original amplifier specification (Amplifier.md, superseded), and the earlier issues of these documents were numbered 3.0/3.1 (hardware requirements), 1.0 (hardware specifications), 1.0/1.1 (firmware requirements) and 1.0 (firmware specifications); all are replaced by Rev. 0.1.

## 0. Purpose and status

This document specifies how the hardware meets the *Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.82*: architecture, circuits, component values, interfaces and the power-supply proposal. The requirements document states **what** the product shall do (HW-xxx IDs, decisions DEC-xx, risks RISK-xx); this document states **how**, and every design choice here cites the requirement it serves. Firmware behaviour is in the separate Firmware Requirements and Firmware Specifications documents.

Related documents: Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.82 · Hi-Fi Stereo Amplifier — Hardware Design Calculations Rev. 0.822 (every derivation behind the values in this document) · Hi-Fi Stereo Amplifier — Stage 4 Connection Table Rev. 0.13 (`stage4-connection-table.md`) · Hi-Fi Stereo Amplifier — Power Budget Rev. 0.3 and Power Tree Rev. 0.4 (`power-budget.md`, `power-tree.md`) · Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 · Hi-Fi Stereo Amplifier — Firmware Specifications Rev. 0.2 · Hi-Fi Stereo Amplifier — Stage 4 Simulation Report, Round 1 Rev. 0.11, Round 2 Rev. 0.1 and Round 3 Rev. 0.1 (`docs/simulation-reports/`)

Nothing here has been built or measured. Stage 4 (§8) has been designed and simulated in ngspice (rounds 1–3); those results are design evidence, not verification. Every other value is a design proposal or a figure carried over from Rev. 2.0 of the original specification.

| Tag | Meaning |
| --- | --- |
| **CONF** | Carried over unchanged from Rev. 2.0 and still valid |
| **MOD** | Rev. 2.0 design changed by this revision |
| **NEW** | New design element in the initial scope |
| **PROP** | Proposed solution, not yet validated |
| **FUT** | Future extension, documented only |
| **OPEN** | Blocked by a decision (DEC-xx) or missing information |

**Changes in Rev. 0.822** (front-end input parts; author's decision of Nov 26, 2026):

- **§3.1, §11: RCA inputs Same Sky RCJ-2232** (one dual stacked jack, X1 white = L, X2 red = R; right angle, through-hole, mounting tab for the rear panel; both sleeves on one pin). The RCA part is selected again (it was left open in Rev. 0.802); the Kycon KLPX-0848A-2 candidate is dropped. The tab, screwed to the rear panel, takes the plug forces. To confirm on a sample: which stacked jack is X1, and that the tab and locating legs are plastic (not tied to the barrel).
- **§3.1, §11: input ESD diodes Tai-Tech TVSD0402ESXF050-100P** (0402, bidirectional) instead of the Nexperia PESD5V0G1BL, which is out of stock; the PESD stays as the alternative. Same working voltage, lower leakage (≤ 80 nA), clamp ≤ 12 V at 8 kV contact; its datasheet gives no capacitance maximum, so ≤ 18 pF (the PESD's maximum) is assumed and HW-IN-001 holds up to ≈ 31 pF (Calculations Rev. 0.822 §4). Considered and rejected: INPAQ TVL0201015VAA0DG (leakage ≤ 1 µA, ten times the distortion bound; 0201 package).
- §3.1 input-impedance figures recomputed with the new diode (31.5–32.4 kΩ at 20 kHz). §12: input rows list the new parts. Front-End Connection Table Rev. 0.9 (dual jack J601, diode pins). The Hardware Requirements stay at Rev. 0.82 (HW-IN-016 unchanged).

**Changes in Rev. 0.821** (Stage 4 speaker protection, reference grade; author's decision of Nov 23, 2026):

- **§8.2, U304 and U308: TLA431A (1 %) instead of TLA431B (0.5 %).** The B grade cannot be obtained from the supplier; the A grade can, and it is the part already used in the bias network (U101 / U201), so all four shunt references are one part. C306 and C307 stay 100 nF X7R: the TLA431 is stable with any capacitive load (DS), so the high-frequency decoupling of `VREF_DCD` and `VREF_RM` is unchanged. No other part or value changes.
- **Considered and rejected: TI ATL431LIBQDBZRQ1** (ATL431LI-Q1, B grade 0.5 %, obtainable, same pinout). Its 100 nF lies inside its oscillation region at both operating points (DS SNVSBB0A, Fig. 13 and 15: roughly 5 nF … 0.8 µF at U304, 20 nF … 0.5 µF at U308). Removing the capacitors would leave `VREF_DCD` without high-frequency decoupling: the DC detector's thresholds follow the reference instantly while its node is held by C110, so a dip of ≈ 0.12 V (worst-case program) to 0.33 V (idle) latches a false DC fault, and without a capacitor U308 attenuates +12 V noise by only ≈ 24 dB at 1 MHz (≈ 61 dB with 100 nF). Capacitors ≥ 2 µF effective would be stable but slow the references' start (≈ 20–25 ms). Its 27 mV drift (−40 … 125 °C) gives almost the same window as the TLA431A (26.44–27.56 V at best), so it solves nothing.
- **Figures** (Calculations Rev. 0.821 §13.1, §13.2, §13.8, §13.9): connect threshold **26.39–27.61 V** worst case (was 26.53–27.47 V); disconnect 23.1–24.8 V (was 23.3–24.7 V); +12 V watch 10.18–10.61 V falling, 10.65–11.11 V rising (was 10.23–10.56 / 10.71–11.05 V), still above 8.9 V and below 11.4 V; `VREF_DCD` 7.31–7.67 V (was 7.34–7.63 V); DC trip points 1.39–1.60 V (was 1.40–1.60 V), worst-case 20 Hz half-wave margin 35 % (was 36 %), ±28 V fault ≤ 23.6 ms (was 23.5 ms, HW-PROT-002 ≤ 25 ms); C319 hold-up ≥ 3.1 ms (was 3.2 ms; ≈ 1.6 ms needed); short-circuit trip time ≤ 45 ms and boot blanking unchanged.
- **Known limitation (accepted, not fixed), §8.2:** the rail monitor's connect threshold no longer fits 26.5–27.5 V in the worst case; see "Known limitation: rail-monitor connect threshold" under the §8.2 detector table.
- Pending follow-ups: Hardware Requirements (Rev. 0.82, unchanged here) still state the connect threshold as ≥ 26.5 V (HW-PROT-001, HW-PROT-003) and HW-PSU-021 as "26.5–27.5 V always reached"; record the deviation (or restate the threshold) and give HW-PSU-021's follow-up (28.2 V ± 0.3 V) its new weight at its next revision.

**Changes in Rev. 0.82** (CR-40, front-end output section, first part; author's decisions of Nov 21–22, 2026):

- **Signal relays kept and chosen (DEC-13 resolved, §3.1):** every signal switching point (input selectors K-ANA and K-SRC, mode routing, K-MUTE) is a DPDT signal relay, **Omron G6K-2F-Y 5 VDC** (gold-alloy bifurcated crossbar contacts, fully sealed, 100 mW coil, SMD); seven relays, one drive line each. The protection relays (Stage 4, §8.2) are unchanged. Solid-state switching (PhotoMOS, CMOS analog switches) was studied and rejected (§3.1).
- **Mode routing (§4.2):** four switching points, K-GIN and K-PIN (each EQ's input: driven from Stage 2 or grounded), K-EQ2 (which EQ output) and K-EQ1 (bypass or EQ), plus K-MUTE.
- **K-MUTE** becomes series + shunt (one changeover per channel at the output-buffer input: energized = volume wiper, de-energized = buffer input grounded).
- New requirements served (Hardware Requirements Rev. 0.82): volume control (HW-VOL-001), mute depth and transitions (HW-MUTE-001, 002), DC change at the speaker ≤ 10 mV (HW-FE-005), output-buffer drive and stability (HW-FE-006). Pad, volume, buffer and DC handling are the next decisions of this stage (§12).
- §2.1, §3.1, §3.4, §4.1, §4.2, §10.1, §10.3, §10.6, §11, §12: relay drives 5 → 7 lines; GPIO 53 → 55 (+ 2 optional), 61 with the 10 % spare, within the LQFP80's 74. K-ANA's default (jack, Rev. 0.8) corrected in §3.4.
- Follow-ups not edited here: the Hardware Design Calculations (derivation of the relay crosstalk from the datasheet isolation, §3.1); the coil drivers and their 5 V coil supply (control-stage decision 4); the Front-End Connection Table (K-GIN, K-PIN, K-EQ2, K-EQ1, K-MUTE added, G6K-2F-Y pins); the firmware documents (routing tables with K-GIN / K-PIN, seven relay lines).

**Changes in Rev. 0.81** (CR-39, author's decisions of Nov 21, 2026, from the review of the control-stage decisions):

- §4.4: **the DC pilot is removed** (with its pilot resistors, the wiper capacitors C\_W and the per-unit offset calibration): no control or sense signal is put into the audio gangs. Each band's position is read from a **single-gang sense slider, Bourns PTA6043-2010DPB103** (60 mm, 10 kΩ linear, no detent), ganged with the dual-gang audio slider under **one knob cap** (custom part, panel design). The simulated table is kept, with a note on what the final round included (pilot, C\_W).
- §10.2, §11, §12: **the REF3030 is removed**: the sense tracks and the ADC's VREF+ take the same filtered 3.3 V (`+3V3_SNS`), so the readings stay ratiometric; absolute measurements (rail monitoring) use the MCU's internal VREFINT with its factory calibration value. The 0.5 MΩ sense-node problem and the 7-codes-per-1 % limit of the graphic EQ disappear with the pilot.
- Corrections from the review: §10.1 band count (5 parametric + 10 graphic = 15 bands, was "15 parametric"); §10.2 parametric-EQ wiper source ≤ 12.5 kΩ (50 kΩ Q pot, Rev. 0.78; was "≤ 5.5 kΩ"); §10.6 GPIO budget adds the rail-monitoring ADC inputs (±17 V, 3.3 V; ±V\_PA optional): 53 (+ 2 optional), was 50.
- §5.3: sense dividers on the filtered 3.3 V. Front-End Connection Table Rev. 0.7.

**Changes in Rev. 0.802** (author's decision, Nov 21, 2026): the RCA input part is **no longer selected**. The Kycon KLPX-0848A-2 (Rev. 0.801) stays as a **candidate** only; the final part is chosen later and may be an insulated panel-mount RCA with a nut, which takes the plug forces on the rear panel like the front jack's nut. §3.1 and §11 updated; Front-End Connection Table Rev. 0.6 (RCA pins written for the candidate, to confirm). The Hardware Requirements stay at Rev. 0.8.

**Changes in Rev. 0.801** (parts from the datasheets added Nov 21, 2026; author's selections):

- §3.1, §11: **RCA inputs Kycon KLPX-0848A-2** (right-angle PCB-mount single jacks, white L / red R; nickel barrel and tin terminals instead of gold: acceptable for an indoor product at ≈ 98 kΩ input impedance; barrel through the rear panel with clearance, insulated from the chassis); **3.5 mm jack Switchcraft 35RAPC2BH3** (stereo, no switch contacts; M6 × 0.5 threaded bushing with knurled nut, so the front panel takes the plug forces; a nylon insulating shoulder-washer kit keeps the bushing, and so the sleeve, off the chassis).
- §4.5, §11: Bourns PTD90 datasheet read: for PTD902 and above the standard "B" linear taper is the S-shaped curve 3B, not a straight line; the parametric-EQ pots are ordered with the **straight curve B0** (as simulated; order code and the 3- / 5-section footprints to confirm with Bourns), pin style 1 (±10 % total resistance). Pins 1 CCW / 2 wiper / 3 CW per section, R1 nearest the mounting surface.
- §10.2, §10.6, §11, §12: sense multiplexers **2 × CD4097B** (dual 8:1) instead of 4 × CD74HC4051 (out of stock): 32 inputs, 7 MCU pins as before; its on-resistance at 3.3 V is not specified (the settling simulation assumes ≈ 10 kΩ), leakage 0.1 nA typ, 35 pF at the common pin. **REF3030 confirmed** from its datasheet (dropout ≤ 50 mV, load ≤ 25 mA); the REF3030E is not suitable from 3.3 V (dropout up to 200 mV).
- The Hardware Requirements stay at Rev. 0.8 (their document table lists Specifications Rev. 0.8: follow-up at their next revision). Front-End Connection Table Rev. 0.5: the pin numbers of these parts.

**Changes in Rev. 0.8** (control stage (MCU), first part, CR-37; control-stage decisions 1–3 of Nov 20, 2026, written Nov 21, 2026):

- §10.1: MCU **STM32G0C1ME** (LQFP80, 512 KB / 144 KB, 74 GPIO) instead of the proposed STM32G071RBT6; figures from the datasheets (DS13564 Rev 5, DS12232 Rev 1) replace the earlier recollection.
- §10.2: sense acquisition: 4 × CD74HC4051, external REF3030 3.0 V reference for the sense tracks and VREF+, one RC per sense line before the multiplexers, 12-bit sampling at 160.5 cycles with 8× hardware oversampling; 25 control positions + ≥ 2 spare inputs (HW-DISP-021). §5.3 note updated.
- §3.1, §3.4, §10.3: **K-ANA de-energized = jack** (HW-IN-013); the §10.3 default-state table is now the implementation of HW-MCU-005. §10.4 / §10.5: SWD and debug-UART headers (HW-MCU-007; connectors at control-stage decision 7). §10.6: analog-mux row 3 + 4 pins, total 50. §10.7, §11, §12: MCU part, multiplexers, reference.
- Front-End Connection Table Rev. 0.4: K601 (K-ANA) NC ↔ NO swapped to match.
- New requirements served: HW-MCU-005 … 008 (§10). Still open in the control stage: decisions 4–10 (relays, monitoring, digital interfaces, support circuits incl. HW-MCU-008's method, pin map, Zone D layout, checks); RC values by the settling simulation once the CD74HC4051 datasheet is added. The Hardware Design Calculations stay at Rev. 0.781.

**Changes in Rev. 0.781** (parametric EQ, open points of the front-end connection table closed, user decisions Nov 21, 2026):

- §2.4: the parametric EQ gets the same branch filter as the graphic EQ (bead + 47 µF 35 V electrolytic per rail; Calculations §16.8).
- §4.5: ratings and tolerances: integrator capacitors polypropylene 63 V (≥ 20 nF) / C0G 50 V, ±2 %; C\_F 10 pF and C\_FO 22 pF C0G 50 V ±5 %; R\_d (pair), R4, R5 0.1 % thin film; R\_bq, R\_Lq 1 %; re-inverter R\_IO = R\_FO 0.1 % (as R\_IN / R\_F); **integrator leak resistor not fitted** (the filter's own loop sets the integrators' DC; Calculations §16.2); worst-case output DC recorded (≈ 44 mV at the Stage 4 input, inside HW-PA-005).
- §11: graphic-EQ branch-filter row extended to both EQs; new parametric-EQ network row.
- The PTD903 / PTD905 pin numbers stay open until their datasheet is added (connection table). The Hardware Requirements stay at Rev. 0.78.

**Changes in Rev. 0.78** (front-end Stage 3, parametric EQ, second part, CR-36: the simulation round, parametric-EQ decision 10, decided Nov 20, 2026, written Nov 21, 2026):

- §4.5: changes from the SPICE rounds: 22 pF C0G across the re-inverter's feedback resistor and R\_iso 47 Ω at its output (it oscillated at ≈ 7.6 MHz); 10 pF C0G across each stage summing amplifier's feedback resistor (9.6° of phase margin without it); SVF integrators OPA1642 instead of OPA1612 (noise); Q network scaled ×0.5 (Q pot PTD903 50 kΩ, R\_d 4.12 kΩ, R\_bq 7.87 kΩ, R\_Lq 13.3 kΩ; noise and gain law); op-amp split 12 OPA1612 + 30 OPA1642 (42 sections unchanged); fixes simulated and not taken (wiper buffer, log tapers); integrator leak resistor left open; simulated results with the final values (`out/stages/peq_final2`, `peq_loop_final2`) replace the ideal figures of Rev. 0.75.
- §4.8: parametric-EQ noise. §7.3: parametric-EQ rows. §11: Q pot 50 kΩ. §12: parametric-EQ row.

**Changes in Rev. 0.75** (front-end Stage 3, parametric EQ, first part, CR-36; decisions of Nov 18, 2026, written Nov 21, 2026):

- §4.5 rewritten for the 5-band parametric EQ (HW-PEQ-001 … 010): state-variable filter per band and channel, cascade of five single-band stages plus a re-inverter per channel, Bourns PTD905 frequency controls and PTD903 Q and gain controls (linear tracks with shaping resistors), dynamic-range scaling inside each filter, part values from an ideal nodal check, op-amp mix OPA1612 / OPA1642 (42 sections). Values are to be confirmed by the parametric-EQ simulation round (next revision). The 3-band proposal is superseded.
- §4.8: parametric-EQ op-amp count. §7.3: parametric-EQ rows. §5.3, §10.2: sense-count notes (25 controls; the multiplexers follow the control stage). §10.5: control counts (graphic sliders dual-gang since Rev. 0.725, parametric 15 controls). §11: parametric-controls row. §12: parametric-EQ row.
- The Hardware Design Calculations stay at Rev. 0.742 (no parametric-EQ section yet).

**Changes in Rev. 0.742** (open points of the front-end connection table closed, user decisions Nov 21, 2026):

- §2.4: graphic-EQ branch filter per rail: ferrite bead ≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω, then 47 µF 35 V low-ESR aluminium electrolytic (Calculations §15.5).
- §3.1: RF-filter parts 1 kΩ 1 % thin film 0603 and 220 pF C0G 50 V ±5 % 0603; new 10 MΩ 1 % bias resistor from each Z-buffer input to signal ground (holds the input while K-SRC transfers); input impedance recomputed (Calculations §4). §7.3: one dual OPA1642 for both Z-buffer channels.
- §4.4: slider part **Bourns PTA6044-2210DPB203** (60 mm, dual gang, centre detent, linear 20 kΩ); capacitor ratings (band capacitors polypropylene 63 V / C0G 50 V ±2 %, C\_W 10 µF polyester 63 V, C\_F 10 pF C0G 50 V ±5 %); slider-reading offset handled by a **per-unit calibration** in firmware (follow-up: firmware documents, stored data).
- §11: slider, DC-pilot and graphic-EQ network rows; new rows for the graphic-EQ branch filter, the input RF-filter parts and the Z-buffer bias resistor. §12: graphic-EQ and Stage 1 rows.
- Still open in the connection table: connector and relay pin numbers (datasheets to be added) and the K-ANA de-energized state (decided in control-stage decision 1, written with Rev. 0.8). The Hardware Requirements stay at Rev. 0.74.

**Changes in Rev. 0.741** (graphic EQ, Nov 21, 2026): R\_IN, R\_F and R\_B of every graphic-EQ stage set to **0.1 %** thin film (user decision; they set the ±12 dB range, the mirror and the cancellation of the DC pilot: with 1 % the pilot residual alone would reach ≈ 0.1 V, Calculations §15.3). §4.4 part-values and open bullets, §11 graphic-EQ network row, §12 row. The graphic-EQ section of the Front-End Connection Table Rev. 0.1 (`docs/hardware/frontend/`) is written. The Hardware Requirements stay at Rev. 0.74 (no change); their document table still lists Specifications and Calculations Rev. 0.74 (follow-up at their next revision).

**Changes in Rev. 0.74** (front-end Stage 3, graphic EQ completed in simulation, CR-38, decided Nov 20, 2026, written Nov 21, 2026):

- §4.4: part values decided (decision 8: E24 / E96 values of Calculations §15.2, sliders 20 kΩ, R\_B 13.3 kΩ, 10 pF, pilot 60.4 kΩ 0.1 %, C\_W 10 µF film; DEC-15 resolved for the graphic EQ); simulated table replaced by the final round (`out/stages/geq_final_cw10`), with the node-level headroom check; worst-case output DC from datasheet maxima; the slider-reading offset left open; decoupling per §2.4.
- §11: DC-pilot row (C\_W 10 µF), new graphic-EQ network row. §12: graphic-EQ row.

**Changes in Rev. 0.725** (front-end Stage 3, graphic EQ, second part, CR-38, decided Nov 20, 2026):

- §4.4 rewritten: cascade of ten single-band reciprocal stages per channel (HW-EQ-013), 2nd-order MFB band-pass Q 1.0, OPA1612 summing amps and OPA1642 band-pass op-amps (noise), 10 pF across each summing amp's feedback resistor (stability), R\_iso 47 Ω at the last stage, headroom clause (HW-GAIN-001), dual-gang 20 kΩ sliders read by a DC pilot on the audio gang (HW-EQ-014), simulated results, the two known non-compliances (HW-EQ-012, HW-EQ-016) and what is still open (part values proposed in Calculations §15, the pilot's wiper capacitor, the final simulation round).
- §4.8: graphic-EQ op-amp count and simulated noise. §7.3: graphic-EQ rows. §11: slider row, new DC-pilot row. §12: graphic-EQ row.

**Changes in Rev. 0.7** (front-end Stage 3, graphic EQ, first part, CR-35, decided Nov 15, 2026):

- §4.4 rewritten: interpolating constant-Q topology, one active 2nd-order multiple-feedback band-pass filter per band (HW-EQ-013), constant Q (HW-EQ-012), interpolation, band accuracy and boost/cut symmetry targets (HW-EQ-016 … 018). The gyrator-cell proposal and its value table are superseded; the summing stage, the band Q, the sliders and the part values are open.
- §7.3: graphic-EQ rows (band filters; summing stage open). §7.4: stability item reworded. §12: graphic-EQ row.

**Changes in Rev. 0.5.565** (front-end Stage 2 design, CR-34, decided Nov 15, 2026):

- New §4.9, Stage 2 preamp: OPA1612 follower with an output isolation network (R\_iso 47 Ω, R\_f 100 Ω from the load side, C\_f 4.7 nF C0G), stable into 0–10 nF (HW-FE-003); DC-coupled from the Z-buffer, output DC limit (HW-FE-004); decoupling per §2.4.
- §4, §4.1–§4.3: the mode relays switch the input as well as the output of each EQ, and the unselected EQ's input is grounded (HW-MODE-002); HW-EQ-103 restated; each EQ presents ≥ 600 Ω to Stage 2 (HW-EQ-104). §4.7: Stage 2 bullet.
- §7.3 Stage 2 row; §11: new isolation-network row, signal-relay count note; §12: Stage 2 and mode-routing rows.
- Follow-ups: the relay arrangement, §10.3 / §10.6 and the firmware routing table, with the control stage; the PCM5102A's output offset against HW-FE-004 (its datasheet is not yet in `docs/datasheets/`).

**Changes in Rev. 0.5.560** (front-end Stage 1 design, CR-33, decided Nov 15, 2026; the front end is designed stage by stage from this revision on, starting from the proposal below and the front-end simulation round 1):

- §3.1: input network per connector redrawn in order: ESD diode (Nexperia PESD5V0G1BL, HW-IN-016), 4.7 µF polypropylene DC-blocking capacitor (HW-IN-015), 100 kΩ, RF filter 1 kΩ + 220 pF; input impedance stated with frequency (HW-IN-001 restated). Jack ×2 stage: Rf = Rg = 1 kΩ 0.1 %. K-ANA / K-SRC: contact characteristics; the part is chosen with the control stage, where options without relays are compared again.
- §7.3: Stage 1 Z-buffer confirmed as OPA1642. §11: new rows (input ESD diodes, DC-blocking capacitors, jack-stage resistors); signal-relay row: alternatives to be compared again. §12: input rows and Stage 1 updated.

**Changes in Rev. 0.5.559** (Stage 4 heatsink and thermal cut-off, decided Nov 15, 2026):

- §8.1 heatsink: selected, Fischer Elektronik SK 651 cut to 100 mm, natural convection, fins vertical, ≈ 0.39 °C/W (≈ 2–3 % margin); temperature table recomputed (Calculations Rev. 0.5.559 §8.6); §11 row. New recommendation (optional): provision for a slow, quiet fan for more temperature margin, decided after the heat run.
- §8.1 thermal cut-off and §8 "Thermal" row: behaviour on a trip confirmed (automatic restart; speakers through the rail monitor and the power-on delay; the MCU reads "waiting"); the DEC-26 note is closed. §9.5 sequencing note updated.
- §8.1: new local supply decoupling per channel: 1000 µF / 50 V low-ESR electrolytic and 100 nF / 100 V X7R from each rail to `PGND` at the output stage (C115 … C118), and 10 µF X7R + 100 nF C0G across each reference diode string (C119 … C122); figures in Calculations Rev. 0.5.559 §14.11; connection table Rev. 0.12; §11 rows. Not simulated (the rounds used ideal rails).
- §8.2 list of Stage 4 items still under review: none left.

**Changes in Rev. 0.5.558** (Stage 4 bias fail-safe, decided Nov 15, 2026):

- §8.2: the short-circuit detector now also switches the main converter off (CR-31, HW-PROT-011, HW-PSU-023, Hardware Requirements Rev. 0.5.558). U303 comparator 4 has its inputs swapped and its output (`LIM_TRIP`, new pull-up R334) inverted by the new Q307, so the trip still sets both DC latches through D311 / D312, and it now also drives the new open-drain line `PSU_OFF_N` (R335, Q306) to the main converter. A boot blanking (Q305, C321, R336, D315) holds that line released for ≈ 0.26 … 0.65 s after +12 V rises, while C320 charges. An output short now switches the rails off as well. Figures in Calculations Rev. 0.5.558 §13.11; connection table Rev. 0.11.
- §8.1 bias network, fail-safe: the faults that raise the bias are now caught by the bias fail-safe (§8.2).
- §9.2, §9.5: the main converter's latched shutdown input `PSU_OFF_N` (HW-PSU-023); §9.5 sequencing: ±V\_PA starts ≥ 0.65 s after +12 V is in regulation (new HW-PSU-024; HW-PSU-014 now fixes the power-up order); §8.2 "Supply" row updated; §10.5: the `PSU_OFF_N` conductor in the power-supply connectors; §11: new row. Power Tree Rev. 0.4 carries the `PSU_OFF_N` line, the power-up order and the rail fuses (the Rev. 0.5.557 follow-up is closed).
- §8.2: new paragraph, RF immunity of the speaker terminals (CR-32, HW-PROT-012): IEC 61000-4-6 3 V, IEC 61000-4-3 3 V/m, demodulated audio ≤ 89 µV, no added parts; simulated figures in Calculations Rev. 0.5.558 §13.12.
- §8.2 bias fail-safe: figures from the bias-fault simulation (four faults; output ≈ +20 V DC, lower MOSFET 144–174 W, lower LED 13.5–15.3 mA), replacing the hand estimate.
- §8.2 list of Stage 4 items still under review: the bias fail-safe and the RF immunity are done; the 65 °C cut-off remains.

**Changes in Rev. 0.5.557** (Stage 4 idle-current measurement point, output-MOSFET gate clamp, gate stoppers and rail fuses, decided Nov 14–15, 2026):

- §8.1: new gate–source clamps D110 … D113 (D210 … D213), EVVOSEMI SMBJ5349B, two back to back per output MOSFET (CR-29, HW-PROT-010, Hardware Requirements Rev. 0.5.557); output-stage row updated; §11: new part row. Figures in Calculations Rev. 0.5.557 §13.10.
- §8.1 bias set-up: new idle-current test vias TP101 / TP102 (TP201 / TP202), Kelvin-connected across both source resistors in series; the procedure reads **297 mV** for 450 mA (267 … 327 mV for 405 … 495 mA) with no speaker connected (was 149 mV across one source resistor). Layout notes for the sense traces and the R123–R124 joint. Figures in Calculations Rev. 0.5.557 §9.6; connection table Rev. 0.10.
- §8.1: gate stoppers R121 / R122 rated 1 W (were 0.25 W) for the gate-clamp fault; new rail fuses F301 / F302, 2 × T 12.5 A, 5 × 20 mm, at the ±V\_PA entry of Zone P (CR-30), as backup to the main converter's latched over-current shutdown (HW-PSU-022, Hardware Requirements Rev. 0.5.557); §9.5 converter protections; §11 rows. Figures in Calculations Rev. 0.5.557 §14.7, §14.10. Power Tree §3 (fuses at the Zone P entry) is a follow-up at its next revision.
- §8.2 list of Stage 4 items still under review: the idle-current measurement point, the gate–source clamp and the rail fuses are done.

**Changes in Rev. 0.5.556** (CR-28 speaker-terminal ESD protection; output clamp diodes and DC-servo input check, decided Nov 14, 2026):

- §8.2 switch parts: new D109 / D209, Littelfuse SZ1SMB30CAT3G bidirectional TVS from `SPK_x` to `PGND` at the speaker terminal block, for ESD at the terminals (HW-PROT-009, Hardware Requirements Rev. 0.5.556: IEC 61000-4-2 ±8 kV contact, ±15 kV air). D108 stays at `SW_OUT_x` for the inductive kick; with the relay open it cannot reach the terminals. Ratings in Calculations Rev. 0.5.556 §13.5; connection table Rev. 0.9.
- §11: new row for the terminal TVS. §8.2 list of items under review: ESD of the speaker terminals done; their RF immunity remains.
- §8.1: new output clamp diodes D116 / D117 (D216 / D217), XINNUO MURS320, from `OUT_x` to each rail (protection item: output body diodes); §8 "DC handling" row: the DC servo's input needs no over-voltage protection (item: servo input over-voltage); §11: new row; §8.2 list of items under review updated. Figures in Calculations Rev. 0.5.556 §12.8, §14.9; connection table Rev. 0.9.

**Changes in Rev. 0.5.555** (CR-25 speaker protection: remaining block 4 findings F4–F6, decided Nov 13, 2026; +12 V line and CR-27 output short-circuit protection, Nov 14, 2026):

- §8.2 "After a trip" and "+12 V watch" rows: after a drop-out of the rails or of +12 V shorter than ≈ 50 ms the power-on delay is shortened (F4, accepted; HW-PROT-003 restated in Hardware Requirements Rev. 0.5.555). Figures in Calculations Rev. 0.5.555 §13.6.
- Accepted as known limitations, not fixed: F5, the loss of one rail may leave enough DC at the output to latch a DC fault, so the amplifier then waits for a power cycle instead of reconnecting by itself (not simulated); F6, a +12 V dip into ≈ 3–8.2 V that recovers can latch a false DC fault until a power cycle (Calculations §13.1, §13.8). In both cases the speakers are already disconnected.
- §8.2 "Supply" row, §9.1 +12 V row: the +12 V line no longer has to stay on while ±V\_PA is off; it may rise and fall with ±V\_PA in any order, because the rail monitor, the +12 V watch and the arming logic disconnect the speakers safely in either order. 12 V ± 5 %, ≥ 150 mA (HW-PSU-014 restated in Hardware Requirements Rev. 0.5.555); worst-case load ≈ 106 mA (Calculations §13.4). Power Budget and Power Tree Rev. 0.3.
- §8.1: new output current limiter (CR-27, HW-PROT-008, Hardware Requirements Rev. 0.5.555): a V-I (SOA) limiter per output MOSFET, 2N5551 / 2N5401 with Ra 3.3 kΩ, Rb 1.1 kΩ, Rv 82 kΩ, Cb 1 nF and a 220 pF collector–base capacitor that removes the limit cycle found in simulation; the LED of an LTV-827S optocoupler (1 kΩ shunt) in each collector path. §8.2: new short-circuit disconnect (layer 2): the optocouplers' transistors, a 10 kΩ / 220 kΩ / 2.2 µF filter and the spare comparator of U303 set both DC-fault latches ≈ 37 ms into a short; status table row updated. §11: two new rows. Figures in Calculations Rev. 0.5.555 §13.9; connection table Rev. 0.8.
- Still pending: the block 4 state diagram for this section.

**Changes in Rev. 0.5.554** (CR-25 speaker protection: findings F1–F3 from the block 4 state review, decided one by one):

- §8.2, DC detector (block 2): R137 / R237 and the threshold ladder are fed from a 7.49 V reference, `VREF_DCD` (new U308 TLA431B with R325 / R326; R304 becomes its 1.8 kΩ bias, C306 its 100 nF decoupling), instead of +12 V filtered by 47 ms (`+12V_DET`). Before, a sustained +12 V step of ≈ 0.7–0.8 V, or the slow +12 V fall at every power-off, latched a false DC fault, because the thresholds followed +12 V faster than the filtered node. New values R137 162 kΩ, R138 953 kΩ, ladder 39.2 / 10.2 / 105 kΩ; trip points **1.40–1.60 V** worst case (was 1.33–1.68 V), ±28 V fault ≤ 23.5 ms, 20 Hz half-wave margin 36 % worst case; immune to +12 V changes down to 8.9 V. Block 2 now draws ≈ 2.5 mA from +12 V, still inside the ≈ 5 mA detector figure of the "Supply" row.
- §8.2, timing and latch (block 4): Q301 moves from the power-on timer to the `EN_SW` timer. Arming and the power-on delay now overlap, so the speakers connect **1.74–5.40 s** after the rails are OK in every power-up order (HW-PROT-001: 1.5–5.5 s), typically ≈ 3.1 s after +12 V; before, with the rails OK before arming ended, the two added up to 3.6–10.4 s after +12 V. The relay may now close before arming ends, with no current; the MOSFET switch still cannot turn on before the latches are armed. "Power-on delay", "DC detection" and "DC-latch arming" rows and the part tables updated; §11 detector-network row updated.
- Figures in Calculations Rev. 0.5.554 §13.1–§13.4, §13.6, §13.8; connections in the Stage 4 Connection Table Rev. 0.7. Hardware Requirements unchanged (Rev. 0.5.553); its document table still names Specifications / Calculations Rev. 0.5.553 (pending cross-reference update at its next revision).
- §8.2, rail monitor (block 3): U303 becomes a TLV1824 (quad); its third comparator watches +12 V against `VREF_RM` (R327 / R328 divider, R329 hysteresis, C318 filter) and its output joins `RAILS_OK`, so a falling +12 V (§8.2 sketch updated) disconnects the speakers in the right order (MOSFET switch first, relay with no current) like a rail loss: below **10.4 V** (10.23–10.56 V worst case), back above **10.9 V** (10.71–11.05 V), no latch. New C319, 220 µF, at the +12 V entry of Zone P: ≥ 3.2 ms from the +12 V threshold to 8.4 V, where the relay could first drop out, against ≈ 1.6 ms needed. R329 moves the rail disconnect points to 23.3–24.7 V worst case. Not covered: a short on +12 V itself (double fault with a DC fault), and a false DC-fault latch when +12 V goes below ≈ 8.2 V (speakers already off; it stays latched after a deep dip that recovers: follow-up). Follow-up for the Hardware Requirements: HW-PSU-014 should state the +12 V tolerance (±5 % assumed; the reconnect point needs ≥ 11.05 V).
- Pending: the remaining block 4 findings (a short rail glitch reconnects without the power-on delay; the loss of one rail may latch a DC fault) and the block 4 state diagram for this section.

**Changes in Rev. 0.5.553** (CR-25 speaker protection, block 5: status lines to the MCU):

- §8.2: the status lines as designed: three 2N7002 open-drain stages in Zone P (Q302 gate on `EN_SW`, Q303 / Q304 gates on `OK_L` / `OK_R`, 100 kΩ gate pull-downs R323 / R324), sources on `PGND`. Each transistor conducts while its condition is good, so the lines are renamed **SPK\_OFF**, **SPK\_FAULT\_L**, **SPK\_FAULT\_R** (was SPK\_ON high = connected, SPK\_FAULT\_x low = fault) and all read high for "disconnected" or "fault": a broken line, a missing part or an unpowered protection reads as a problem (the earlier statement that a broken line reads as a fault was not true with the old polarity), and the boot state of the latches (Q and Q̄ both high while arming) gives no false fault. MCU-side network recorded for the MCU stage (Zone D): 10 kΩ pull-up to +3.3 V, 4.7 kΩ series, 10 nF at the pin; it is not part of the Stage 4 Connection Table. U307 Q outputs (`FAULT_L` / `FAULT_R`) are no longer used. The "Enable inputs" note of the switch no longer says block 4 is to be designed.
- §10 (MCU interface, GPIO budget) and §11: signal names and parts updated.
- Pending follow-ups (documents not edited in this revision): Power Budget and Power Tree still name the lines SPK\_ON / SPK\_FAULT\_x (the pull-up current, 0.33 mA per line held low, is unchanged); the firmware documents have no status inputs yet.

**Changes in Rev. 0.5.552** (CR-25 speaker protection, block 4: timing and latch):

- §8.2: the timing and latch logic as designed, shared by both channels: two CD4093B Schmitt NAND gates and a CD4013B (one set/reset latch per channel) on +12 V, RC timers, 1N4148 clamp diodes and a 2N7002 that blocks connection until the latches are armed. Power-on delay **3 s nominal (1.7–5.1 s)**, arming 1.9–5.3 s after +12 V, `EN_SW` 32–88 ms after the relay, `EN_SW` off in ≈ 0.4 ms on a fault or rail loss, relay open ≈ 27–71 ms after `EN_SW`. Figures in Calculations Rev. 0.5.552 §13.6; connections in the Stage 4 Connection Table Rev. 0.5. "Power-on delay", "Disconnection order" and "DC-latch arming" rows updated; new table of timing and latch parts.
- §11: CD4093B and CD4013B selected (datasheets checked).

**Changes in Rev. 0.5.551** (CR-25 speaker protection, block 3: rail monitor):

- §8.2: the rail monitor as designed, shared by both channels: a TLA431B 2.49 V reference (`VREF_RM`), a 0.1 % divider for each rail (the −V\_PA divider referred to the reference so its tap stays positive), a TLV1822 dual comparator, open-drain outputs tied as `RAILS_OK` (high = both rails OK) with resistive hysteresis from that output, 10 nF noise filters on the taps. Connect threshold 27.0 V nominal, **26.53–27.47 V** worst case (HW-PROT-001 now ≥ 26.5 V); disconnect 23.2–24.6 V. Figures in Calculations Rev. 0.5.551 §13.2; connections in the Stage 4 Connection Table Rev. 0.4. §8 table, the diagram, the "Power-on delay" and "Rail monitoring" rows updated.
- §11: rail-monitor parts selected (TLV1822, TLA431B; datasheets checked) and values fixed.

**Changes in Rev. 0.5.55** (CR-25 speaker protection, block 2: DC detector):

- §8.2: the DC detector as designed. The output is level-shifted into the +12 V comparator range by a three-resistor network (698 kΩ from the output, 261 kΩ from a filtered `+12V_DET`, 294 kΩ to `PGND`) with a 3.3 µF film capacitor (τ = 0.381 s, was 100 kΩ + 2.2 µF, τ = 0.22 s); a shared threshold ladder sets the ±1.5 V window; one TI TLV1824 quad comparator (open-drain, power-on reset) serves both channels; `+12V_DET` is filtered by 1 kΩ + 47 µF against +12 V disturbances. The slower filter keeps a single full-swing 20 Hz half-wave of program from tripping the latch (32 % worst-case margin; the old filter had 2 %); a ±28 V fault trips in ≤ 24.7 ms worst case, inside HW-PROT-002's new ≤ 25 ms (Hardware Requirements Rev. 0.5.55). Block 4 (timing and latch) must not arm the DC-fault latch until ≥ 2 s after +12 V is up. Figures in Calculations Rev. 0.5.55 §13.1; pin-by-pin connections in the Stage 4 Connection Table Rev. 0.3.
- §11: TLV1824 selected (datasheet checked); detector network parts listed; rail-monitor parts still to select.

**Changes in Rev. 0.5.54** (CR-26 board partition; CR-25 speaker-protection switch parts):

- §1, §2 (CR-26, DEC-30): the power supply is on its own PCB, linked by cables (terminal blocks or PC-style power connectors); every other circuit is on **one main PCB** (two layers, four at most; components on the top side), arranged in zones: Zone A (analog front end), Zone D (control), Zone P (power amplifier, speaker protection, power-supply entry and star point) and Zone S (digital audio). The rear digital-audio board, the front-panel PCB and the power-amplifier board are no longer separate boards. The Bluetooth RF section is deferred because the Bluetooth part may change (DEC-11 reopened); §3.2 stays as the current candidate. §2.3 (star point on the main PCB, beside the power-supply connectors), §2.4, §2.5, §3.1, §3.2, §6.2, §9.2, §9.3 and §10.5 (new row: power-supply connectors) updated.
- §8.2 and §11: the speaker-protection switch (block 1 of the CR-25 design) gets its parts, each checked against its datasheet in `docs/datasheets/`: relay Omron G2RL-2-DC12, two TI CSD19531Q5A N-MOSFETs source to source, Vishay VOM1271 photovoltaic driver, Vishay SMBJ30CA bidirectional TVS (new: clamps the speaker's inductive kick when the MOSFETs break a fault current), 2N7002 coil and LED switches, 1N4148 (SOD-723) flyback diode; the +12 V return is `PGND`. Figures in Calculations Rev. 0.5.54 §13.5. Pin-by-pin connections in the Stage 4 Connection Table Rev. 0.2. The +12 V consumption becomes ≈ 93 mA, 1.1 W (§8.2 table, §9.1).
- Pending follow-ups: the firmware documents still describe a rear board carrying the IS2083BM (DEC-10, DEC-11); they are updated when the Bluetooth part is chosen.

**Changes in Rev. 0.5.53** (speaker output connectors, power-amplifier board):

- Speaker output: one 2-pole PCB screw terminal block per channel on the power-amplifier board (≥ 10 A continuous, ≥ 36 V, 5.0 / 5.08 mm pitch), wired with ≥ 1.5 mm² twisted pairs to insulated 5-way binding posts on the rear panel (4 mm banana, 19 mm spacing, ≥ 10 A); ratings derived in Calculations Rev. 0.5.53 §14.8. §2.1, §10 (user-interface and connector list) and §11 updated.
- §2.1: one power-amplifier board for both channels (one schematic sheet per channel), as required by the shared heatsink of §8.1 (decided Nov 9, 2026; was "Power-amplifier boards ×2", CONF from Rev. 2.0). Whether other stages share this board is decided in their own stages.

**Changes in Rev. 0.5.52** (Stage 4 bias set-up):

- §8.1: the bias network's coarse setting is a 10 kΩ 25-turn cermet trimmer (rheostat, wiper tied to one end) in series with Rb = 3.3 kΩ fixed, replacing the select-on-test Rb (E24 3.3 … 10 kΩ), so no resistor is soldered per MOSFET pair. Range V\_bias 7.9 … 13.6 V, fail-safe kept (a lost wiper lowers the bias), multiplier and its thermal tracking unchanged; set-up procedure rewritten for the two trimmers (Calculations Rev. 0.5.52 §9.4). §8 table and §11 updated.
- Pending follow-ups: Hardware Requirements DEC-25 still reads "TL431 with select-on-test resistor"; updated at its next revision. §11's ratings are brought in line with Calculations §14 in a later revision.

**Changes in Rev. 0.5.51** (CR-25, Stage 4 speaker protection):

- New §8.2: discrete detector and hybrid switch (DPDT relay with contacts in series + MOSFET switch) per channel, with relay-only and MOSFET-only build options; 3 s power-on delay from both rails ≥ 27 V (0.1 % dividers); DC detection at ±1.5 V (100 kΩ + 2.2 µF, τ = 0.22 s), latched; disconnection below 24 V with automatic reconnection; MOSFET off < 1 ms then relay 30 ms later; both channels together; auxiliary 12 V supply, normally open; status lines SPK\_ON, SPK\_FAULT\_L, SPK\_FAULT\_R.
- §8 table, §9.1 (+12 V auxiliary line), §10.1, §10.2 and §10.6 (GPIO 46 → 49), §11 and §12 updated. The remaining Stage 4 protection items are listed in §8.2 for the next issues. Firmware documents unchanged (the three status inputs are a pending follow-up).

**Changes in Rev. 0.5.5** (CR-24, Stage 4 design completed from simulation round 3; the round's recommendations taken as decisions):

- Compensation: two-pole (100 pF + 100 pF, RTP 2.2 kΩ, Rz 330 Ω) replaces the 47 pF Miller capacitor; input-pair degeneration R\_E = 100 Ω (DEC-27 resolved).
- Input and feedback: Rin = Rf = 1 kΩ (equal, and low for thermal noise), Ri 52.3 Ω, Clead 3.3 pF, servo injection 10 kΩ; Stage 4 input impedance 1 kΩ (HW-PA-004); input filter 220 Ω + 2.7 nF kept.
- Drivers: R10 = 2.2 kΩ. Bias network (§8.1): BD139 on the MOSFET body, R1 4.3 kΩ (×5.4), TLA431 in place of the generic TL431, Rb list 3.3–10 kΩ, final trim after 30 min at idle.
- Thiele resistor 4.7 Ω (was 10 Ω); servo op-amp OPA2141; VAS part assignment and supply-filter scope stated (§8).
- §8 rewritten as a complete block table with the simulated performance; §7.3, §8.1, §9.6, §11 and §12 updated. Hardware Requirements and Calculations go to Rev. 0.5.5 with this issue; the firmware documents are unchanged (their references to Hardware Requirements Rev. 0.4 are a pending follow-up).

**Changes in Rev. 0.5** (CR-23, Stage 4 input stage, drivers and DC handling from the round-1 and round-2 simulations):

- Input-pair emitter degeneration added: two options, R\_E = 100 Ω or 220 Ω per side, chosen together with the compensation after round 3 (DEC-27).
- Current-mirror emitter resistors: 470 Ω.
- Tail current source of the input pair: simple (single transistor, no cascode).
- Drivers: TTC004B / TTA004B; the MJE15032 / MJE15033 alternative is dropped (DEC-28).
- DC handling: ESP non-inverting DC servo; coupling capacitors rejected; the Rev. 2.0 servo, an inverting integrator, has a polarity error and is not used (DEC-29).
- §0, §7.3, §8, §11 and §12 updated to match. Pending follow-up in Hardware Design Calculations (Rev. 0.2.1, not changed in this issue): §9.1 still names both driver pairs; the value it uses (2 × 0.65 V) is unchanged.

**Changes in Rev. 0.4** (CR-22, protection layer removed for a from-zero redesign):

- Deleted: µPC1237 speaker protector and speaker relay, 4 A rail fuses, 15 V MOSFET gate Zeners, ground-loop-breaker network, protection status inputs to the MCU (thermal switch, speaker relay, heatsink NTC); GPIO budget 48 → 46.
- Mains-input and converter protections replaced by a list of items to design in the power-supply stage (§9.5).
- Kept: the 65 °C thermal cut-off (§8.1) and protective earth; K-MUTE, DAC soft mute and safe-state pull resistors kept, to be reconsidered in the protection redesign (Hardware Requirements §4.13, DEC-26).

**Changes in Rev. 0.3.5** (CR-21 follow-up, DEC-25 resolved):

- Bias network: the temperature-flat part is a TL431 shunt reference with a select-on-test resistor, replacing the series resistor, because the VAS current source (cascoded BJT, diode-referenced) drifts ≈ −0.31 %/°C (§8.1). TL431 values checked against its datasheet; industrial temperature grade required; no capacitor across the bias network.
- Drivers: two alternative pairs, TTC004B/TTA004B or MJE15032/MJE15033, both mounted on the PCB.
- §8, §8.1, §11 and §12 updated to match.

**Changes in Rev. 0.3** (CR-21, thermal design):

- New §8.1: shared heatsink for both channels (≤ 0.40 °C/W), temperatures, MOSFET safe operating area, 65 °C cut-off of the power-amp rails through the main converter's enable input (replaces the Rev. 2.0 80 °C switch and its speaker-relay connection), two-part bias network with a fail-safe trim and select-on-test resistor.
- §8 thermal row, §9.2, §9.5, §11 and §12 updated to match.
- Derivations moved to the new Hardware Design Calculations document.

**Changes in Rev. 0.2.5** (CR-20, audio performance budget):

- New §4.8: noise, distortion and slew-rate budget behind the front-end (HW-FE) and whole-system (HW-SYS) limits.
- §7.4 open items for the EQ noise budget and front-end THD/IMD now point to those limits; §8 distortion row extended.

**Changes in Rev. 0.2** (CR-19, gain structure):

- Stage 4 closed-loop gain raised from 24 dB (×16) to 26 dB (×20); rated 10 W / 8 Ω at ≈ 0.45 V RMS input.
- Maximum source level 2 V RMS (2.83 V peak); Stage 1 and Stage 2 at ×1 (DEC-03 resolved); front-end rails raised from ±15 V to ±17 V, auxiliary converter from ±19 V to ±20 V.
- −12 dB pad between the K-EQ1 common and the volume pot; master volume kept after the EQ.
- +6 dB gain stage on the jack input; DAC pad set so 0 dBFS = 2.0 V RMS.
- §4.7 rewritten as a full level plan; slew-rate, power-budget, monitoring and inventory entries updated.

**Changes in Rev. 0.1** (since the first combined issue, legacy Rev. 3.0):

- Two analog inputs: the existing RCA pair is kept and a 3.5 mm stereo TRS jack is added (DEC-02 resolved). A new relay, K-ANA, selects between them, and the source selector becomes four-position: RCA, Jack, Bluetooth, Optical.
- Bluetooth: the Microchip IS2083BM chip is confirmed, soldered directly on the product PCB. The BM83 module and any other module are excluded (DEC-11 resolved).
- Requirements and specifications are now separate documents.
- Rated output power lowered to 10 W / 8 Ω and 20 W / 4 Ω with the ±28 V rails kept as headroom, Class A idle current fixed at 450 mA per channel (DEC-04 resolved), THD+N and IMD limits added (CR-18). Stage 4 operating point and power budget updated.

## 1. System architecture

Two boards (DEC-30, CR-26): the **main PCB**, which carries every circuit except the power supply in four zones (Zone A analog front end, Zone D control, Zone P power amplifier, Zone S digital audio), and the **power-supply PCB** with the switching power supply. The Bluetooth RF section is deferred (DEC-11 reopened). Audio flows on solid lines; the MCU's dashed lines only switch relays, mute, configure ICs and read status.

&#91;embedded content: System architecture · four sources, analog front end, control layer, power\]

K-ANA chooses RCA or jack, then K-SRC chooses that analog input or the DAC output. Stage 2 feeds only the selected path (§4.2), so a mode change switches the inputs and outputs of the EQs. Both channels exist at every box; each stereo stage is drawn once.

## 2. PCB architecture and analog front-end section

Every circuit except the power supply sits on **one main PCB** (DEC-30): two layers (four at most), components on the top side. The board is divided into zones. The Z-buffer, preamplifier and both analog EQs are in the analog zone (Zone A), laid out in signal-flow order, with the sliders and knobs mounted directly on the board (HW-PCB-001); control circuitry is in its own zone (Zone D); Stage 4 and the power-supply entry in Zone P; digital audio in Zone S. The power supply is on a separate PCB. No layout has been made (PROP).

### 2.1 Board partitioning (MOD, CR-26)

| Board / zone | Contents | Reason |
| --- | --- | --- |
| **Main PCB — Zone A (analog)** | 3.5 mm jack, its RF filter and +6 dB gain stage (PROP: front panel, DEC-24), K-ANA and K-SRC relay contacts, Stage 1 Z-buffer, Stage 2 preamp, mode relay contacts (K-GIN, K-PIN, K-EQ2, K-EQ1; Rev. 0.82), 10-band graphic EQ, 3-band parametric EQ, −12 dB pad, volume pot, output buffer, K-MUTE relay contacts, local ±17 V post-regulators | CR-01; sliders mount on the board, so EQ networks sit under their controls with no panel wiring |
| **Main PCB — Zone D (control)** | MCU, display connector, sense multiplexers and their filtered 3.3 V, relay coil drivers (seven, Rev. 0.82), LEDs, monitoring inputs, SWD/UART headers, local 3.3 V regulator | MCU next to the controls it reads and the display it drives, outside Zone A |
| **Main PCB — Zone S (digital audio)** | RCA input pair and RF filters, TOSLINK receiver, CS8416, I²S mux, PCM5102A DAC, output filter and level pad, local LDOs; the I²S input for the Bluetooth part | I²S and clock traces stay short and inside one zone; only line-level analog signals and slow control lines leave it |
| **Main PCB — Zone P (power amplifier)** | Stage 4 L and R, one schematic sheet per channel (circuit per §8), speaker protection (§8.2), one 2-pole screw terminal block per channel for the speaker wiring (binding posts on the rear panel), the power-supply connectors and the star point (§2.3); output devices on the shared heatsink at the board edge (§8.1) | High currents stay at one edge, away from Zone A; both channels share the heatsink |
| **Power-supply PCB** | SMPS (§9) in a grounded steel compartment, linked to Zone P by cables: screw terminal blocks or PC-style power connectors (Molex Mini-Fit class), chosen in the power-supply stage | Mains safety (the main PCB carries no mains voltage), EMI containment, the riskiest block can be revised alone |
| **Bluetooth RF section** (deferred) | Bluetooth receiver part with its RF matching and antenna (§3.2, current candidate IS2083BM) | Deferred: the part may change (DEC-11 reopened); its board and layer count are decided with the part |

Zone S feeds Zone A with the RCA (L/R) and DAC output (L/R) pairs as traces on the main PCB. If DEC-24 moves the jack to the rear panel, it joins the RCA pair in Zone S and nothing else changes.

### 2.2 Zone A placement and routing

1. Signal flow runs one way: input relays (K-ANA, K-SRC) → Stage 1 → Stage 2 → EQ split → GEQ and PEQ side by side → K-EQ merge → pad → volume → output buffer → K-MUTE → Stage 4 input in Zone P. No trace doubles back past an earlier stage.
2. Each multi-gang control carries the L and R networks for its band directly beside it; L and R networks mirror about the slider row (HW-PCB-002).
3. Relay contacts sit in Zone A; coils and drivers are fed and returned from Zone D (HW-PCB-003). Coil wiring does not run parallel to audio traces.
4. Each control's sense gang is biased from the 3.0 V reference and routed on dedicated traces with an RC filter at the pot, along the Zone A/D boundary (HW-PCB-004).
5. Audio between zones stays on the main PCB; any audio that leaves it (to a future Bluetooth RF board, if the deferred section becomes one) uses shielded twisted pair, shield bonded at the receiving end only (HW-PCB-005).
6. Crosstalk target L↔R ≥ 70 dB at 10 kHz, and between unselected and selected inputs ≥ 80 dB at 10 kHz (PROP, DEC-08).

### 2.3 Grounding (extends the Rev. 2.0 star ground, CONF)

- Zone A has a continuous ground plane; Zone D its own plane region; they join at one bridge at the zone boundary, and no digital trace crosses elsewhere. In Zone S the DAC's analog and digital grounds meet under the DAC per its datasheet layout guidance.
- **Star point (MOD, CR-26):** on the main PCB in Zone P, beside the power-supply connectors. Each zone's return (Zone A / Stage 4 signal ground `SGND`, the load return `PGND`, Zone D, Zone S) reaches it on its own copper path, and each converter's 0 V arrives on its own cable conductor (§9.4). Load currents (±V\_PA, speakers) stay in Zone P and never flow through another zone's ground.
- Both analog input connectors' grounds (RCA sleeve, jack sleeve) go to the signal ground of their zone (Zone S / Zone A), not to chassis. Chassis bonds to protective earth at the mains inlet; signal ground meets chassis at one point; the network at that point is designed in the power-supply stage with the safety review (DEC-01, DEC-26).
- Relay coil, LED and display return currents flow in Zone D ground only.

### 2.4 Power distribution

- Zone A receives pre-regulated ±20 V from the SMPS auxiliary converter and makes ±17 V locally with low-noise LDOs (3 V of LDO headroom; ±17 V is the highest practical rail under the ±18 V op-amp rating, HW-PSU-013), so no SMPS ripple crosses the board on the final analog rails.
- Every op-amp package gets 100 nF plus 10 µF per rail; each EQ block gets a ferrite-plus-capacitor branch filter. Parametric EQ (Rev. 0.781): the same parts as the graphic EQ below (load 97 mA typ / 123 mA max quiescent; Calculations §16.8). Graphic EQ (Rev. 0.742): per rail a ferrite bead ≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω (14 mV drop at its 136 mA maximum quiescent load), followed by a 47 µF 35 V low-ESR aluminium electrolytic; with the ≈ 200 µF of package ceramics after it the branch resonates near 10 kHz with a low Q and ≤ 0.1 Ω of peak impedance, harmless with the op-amps' supply rejection (≥ 114 dB, DS) (Calculations §15.5).
- Zone D and Zone S each receive +6.5 V and make 3.3 V locally (a separate LDO for the DAC analog supply; the Bluetooth part's supply, 3.8 V for the IS2083BM BAT\_IN, is set with that part); relay coils run from the +6.5 V branch, never from an analog rail.
- Zone P receives ±V\_PA and the +12 V protection line on the power-supply connectors, and ±17 V from Zone A's LDOs over the main PCB (for the Stage 4 DC servo). Sources, returns and on/off states of every network: Power Tree; currents: Power Budget.

### 2.5 Shielding

- SMPS on its own PCB in a grounded steel compartment, magnetics oriented and spaced away from Zone A (distance DEC-08).
- Optional grounded shield can over Stage 1/Stage 2 if prototype noise measurements need it.
- Speaker and rail cables twisted and routed along the chassis floor, away from Zone A.
- The Bluetooth antenna (deferred section, DEC-11) sits behind a non-metallic window, clear of the steel chassis and of Zone A, with the keep-out from Microchip's IS2083 reference design (DEC-07).

## 3. Input circuits and source selection

Four sources reach one analog front end. Two relays choose them: K-ANA picks the RCA pair or the 3.5 mm jack, then K-SRC picks that analog input or the DAC output. Bluetooth and optical streams share one DAC through an I²S multiplexer. The MCU reads a four-position source selector and drives the relays, the multiplexer and the DAC mute; it never carries audio.

### 3.1 Analog inputs (RCA kept, jack added)

| Item | RCA input (CONF) | 3.5 mm stereo jack (NEW) |
| --- | --- | --- |
| Requirement | HW-IN-001 | HW-IN-004 |
| Connector | RCA pair, rear panel, insulated from chassis; **Same Sky RCJ-2232** (Rev. 0.822): one dual stacked jack, X1 white = L, X2 red = R, right-angle PCB mount, mounting tab screwed to the rear panel (the panel takes the plug forces), nickel barrel, tin centre terminals, both sleeves on one pin | 3.5 mm TRS, **Switchcraft 35RAPC2BH3** (stereo, no switch contacts; Rev. 0.801), M6 × 0.5 threaded bushing with knurled nut on the front panel, nylon insulating shoulder-washer kit (insulated from chassis); tip = L, ring = R, sleeve = ground |
| Location | Main PCB, Zone S (rear panel) | Front panel, Zone A (PROP, DEC-24) |
| ESD protection (NEW, Rev. 0.5.560) | Tai-Tech **TVSD0402ESXF050-100P** (Rev. 0.822; was Nexperia PESD5V0G1BL, out of stock): bidirectional, 5 V, ≤ 80 nA, 10 pF typ, ≤ 12 V clamp at 8 kV contact, IEC 61000-4-2 level 4 (±30 kV), 0402; from each signal pin to signal ground, at the connector, before the capacitor (HW-IN-016) | Same, on tip and ring |
| DC blocking (NEW, Rev. 0.5.560) | **4.7 µF polypropylene, ≥ 50 V**, in series after the ESD diode: with the 100 kΩ, −3 dB at 0.34 Hz (HW-IN-015) | Same |
| Input impedance | R\_in = 100 kΩ to signal ground per channel (Rev. 2.0), after the capacitor; with the RF filter: 98.9–99.0 kΩ at 1 kHz, ≈ 56 kΩ at 10 kHz, 31.5–32.4 kΩ at 20 kHz; with the 10 MΩ Z-buffer bias resistor (Rev. 0.742) 97.9–98.0 kΩ at 1 kHz (97.0 kΩ with the 100 kΩ 1 % low), 31.5–32.4 kΩ at 20 kHz, for an ESD-diode capacitance of 10 pF typ to 18 pF (assumed maximum, Rev. 0.822); HW-IN-001 holds up to ≈ 31 pF (HW-IN-001: ≥ 95 kΩ at 1 kHz, ≥ 30 kΩ to 20 kHz; Calculations §4) | Same, 100 kΩ per channel |
| RF filter | 1 kΩ series + 220 pF C0G shunt, f\_c ≈ 723 kHz (Rev. 2.0); ratings (Rev. 0.742): 1 kΩ 1 % thin film 0603, 220 pF C0G 50 V ±5 % 0603 (f\_c ± 6 %) | Same network, placed at the jack |
| Typical sources | CD player, external DAC, streamer | Phone, laptop, portable player |
| Level | 2 V RMS (2.83 V peak) maximum (HW-IN-003) | 1 V RMS maximum; +6 dB local gain brings it to the 2 V RMS line level (HW-IN-014) |

The chosen jack has no switch contacts: input selection is always by the panel selector, with no automatic jack detection (not required). **RCA jack (Rev. 0.822).** Same Sky RCJ-2232 (datasheet `rcj-22`, rev. 1.07): two RCA jacks stacked 14 mm apart in one housing, right angle, through-hole for a 1.6 mm PCB; pins 1 = both sleeves, 2 = X2 centre (red, R), 3 = X1 centre (white, L). A mounting tab (Ø 2.4 mm hole) in the plane of the front face is screwed to the rear panel, so the panel, not the solder joints, takes the plug forces. Contact resistance ≤ 30 mΩ, insulation ≥ 100 MΩ at 500 V DC, 500 V AC for 1 min, −25 … 70 °C, 5000 cycles. **Shared sleeve pin:** both sleeves go to `SGND` (§2) anyway; the signal current through the shared pin is ≤ 28 µA (2.83 V peak into ≈ 100 kΩ), ≈ 0.1 µV across a few mΩ, so the coupling between channels is below −120 dB. **Insulation from the chassis:** the datasheet lists metal only for the barrel and the centre terminals, so the tab and the two locating legs appear to be PBT; the nickel barrel (Ø 8.3 mm, Ø 10.2 mm collar, 7.8 mm beyond the housing face) passes the rear panel through a hole with clearance (or an insulating bush) and never touches the chassis. **To confirm on a sample:** tab and legs not connected to the barrel (ohmmeter); which stacked jack (A top / B bottom in the drawing) is X1, before L and R are fixed on the panel legend.

**Plating (Rev. 0.801; applies to the RCJ-2232 since Rev. 0.822):** the RCJ-22 has a nickel barrel and tin terminals, not gold (as the earlier KLPX candidate); at ≈ 98 kΩ input impedance a contact resistance of even several ohms changes the level by < 0.001 dB, the product is for indoor use (HW-THM-001) and every plug insertion wipes the contact, so the only cost is the long-term risk of an oxidised, noisy contact on a socket that is rarely re-plugged.

**Jack gain stage (HW-IN-014):** one dual OPA1642 next to the jack, one non-inverting ×2 section per channel, **Rf = Rg = 1 kΩ 0.1 %** (Rev. 0.5.560: the lowest noise of the simulated values, 1.68 µV(A); the OPA1642 drives 2 kΩ, 1.4 mA at 2.83 V peak), after the input network (ESD diode, 4.7 µF, 100 kΩ, RF filter), driving the jack throw of K-ANA. Phones and laptops typically deliver 0.5–1 V RMS at full volume (typical figures, not measured here), so a 1 V RMS source arrives at the same 2 V RMS level as an RCA source. A source above 1 V RMS on the jack loses EQ headroom; the jack is specified for 1 V RMS maximum.

**Z-buffer input bias (Rev. 0.742):** 10 MΩ 1 % from each Z-buffer input (the K-SRC common) to signal ground. While K-SRC transfers, the buffer input is connected to neither source for a few ms; the resistor holds it at ground instead of leaving a JFET input floating (the path is muted then, HW-IN-012). It costs ≈ 1 kΩ of input impedance on the RCA path (Calculations §4) and, with no source connected, 20 pA × 10 MΩ = 0.2 mV of offset; on the jack and DAC paths it is shunted by their low source impedance.

**K-ANA relay (HW-IN-013):** DPDT signal relay, both channels; de-energized = **jack**, energized = RCA (Rev. 0.8, CR-37; was de-energized = RCA). Its common contacts feed the "analog" throw of K-SRC. The unselected connector is left open (its own 100 kΩ keeps it defined). Relay type as every signal relay (below).

**Signal relays (Rev. 0.5.560; part chosen Rev. 0.82, CR-40, DEC-13).** Every signal switching point (K-ANA, K-SRC, K-GIN, K-PIN, K-EQ2, K-EQ1, K-MUTE) is one DPDT relay, one pole per channel: **seven relays, one type**. Required of the part: DPDT; gold-clad contacts, preferably bifurcated, rated for dry circuits (minimum load ≤ 10 µA / 10 mV: the contacts carry 28 µA into Stage 1's 100 kΩ up to ≈ 1.7 mA into a 1.66 kΩ EQ input); contact resistance ≤ 100 mΩ initial; open-contact capacitance for ≥ 80 dB input-to-input crosstalk at 10 kHz on a 2 kΩ node (≤ 0.8 pF, DEC-08) and pole-to-pole capacitance for ≥ 70 dB L↔R (≤ 2.5 pF, HW-PCB-006); contact rating ≥ 30 V DC (the contacts see at most the ±17 V rails, and switch only inside the mute); 5 V coil ≤ 150 mW, non-latching (the de-energized states are the safe states of HW-MCU-005); operate and release ≤ 5 ms with bounce, inside the mute window; sealed; leaded SMD or through-hole, top side.

**Chosen: Omron G6K-2F-Y, 5 VDC** (datasheet `G6K-T1_Datasheet_EN.pdf`): DPDT, **bifurcated crossbar contacts, Au alloy**, fully sealed; failure rate (P level) 10 µA at 10 mV DC; contact resistance ≤ 100 mΩ; coil 5 V, 21.1 mA, 237 Ω, ≈ 100 mW, must-operate ≤ 80 % (4.0 V), must-release ≥ 10 %, the rated voltage only on the coil (datasheet note); operate and release ≤ 3 ms (≈ 1.2–1.4 ms typical, without bounce); contact rating 1 A at 30 V DC; mechanical durability ≥ 5 × 10⁷ operations; −40 … +85 °C; outside-L SMD terminals, 10 × 6.5 × 5.2 mm, 0.7 g; tube of 50 (-TR: reel of 900). Isolation in the datasheet's 50 Ω fixture ≈ 87 dB at 1 MHz falling 20 dB/decade, i.e. ≈ 0.07 pF across the open contacts: ≈ −100 dB at 10 kHz on a 2 kΩ node before the PCB's own pad capacitance (derivation: Calculations follow-up); the pole-to-pole capacitance is not in the datasheet (bench, HW-PCB-006). A metal contact has no voltage-dependent capacitance or resistance, so the relays add no distortion (HW-FE-001). Compared (author's datasheets): Panasonic TQ2SA-5V (Ag + Au clad, 140 mW, ≈ 0.25 pF, 14 × 9 mm), KEMET UA2 / UC2 (Ag alloy with Au overlay, 140 / 100 mW, no isolation data, times only typical), Omron G6A (Au-clad AgPd, through-hole only, 200 mW, larger) — the G6K has the lowest coil power, the lowest open-contact capacitance, twin contacts and the smallest footprint. The protection relay G2RL-2 (§8.2) is not usable here: silver-alloy single contacts with a 40 mA minimum load. **Rejected (Rev. 0.82):** PhotoMOS switches (every normally-closed candidate, AQW414 / AQW614 / AQY41xEH / APW412 / APW612, has 100–490 pF of off-state capacitance that varies with the signal voltage: ≈ 0.01–0.03 % THD at 1 kHz and −40 … −50 dB crosstalk at 10 kHz on the input-selector nodes, hand estimate; the low-capacitance AQY225R2V exists only as Form A) and CMOS analog switches (they would need the selection moved to a virtual ground and an extra inverting stage).

### 3.2 Bluetooth receiver chip — Microchip IS2083BM (NEW, current candidate; section deferred)

**Rev. 0.5.54 (CR-26):** the Bluetooth RF section is deferred because the part may change (DEC-11 reopened). This section describes the current candidate and is kept as reference; nothing that depends on it is designed until the part is chosen. Whatever part is chosen still delivers I²S to the mux in Zone S and is controlled by the MCU over UART.

The IS2083BM is a single Bluetooth audio chip soldered directly on the PCB, with discrete RF matching and a PCB antenna. It is **not** the BM83 module (which is built around it) and no module or carrier board is used (HW-CMP-001).

| Item | Specification |
| --- | --- |
| Function | Bluetooth Classic audio sink, receive only; no microphone or call features |
| Bluetooth | v5.0 dual-mode (BR/EDR + LE) |
| Profiles (HW-BT-001) | A2DP 1.3 sink, AVRCP 1.6 target used; HFP/HSP present in the chip but left disabled in its configuration |
| Codecs (HW-BT-002) | SBC and AAC (LDAC exists only on the IS2083BM-2L2 variant, which lacks analog output; not required here) |
| Audio interface (HW-BT-003) | One I²S port configured as host (clock master), 44.1/48 kHz, 16/24-bit, to the I²S mux; the chip's internal analog DAC outputs are left unconnected |
| Control (HW-BT-004) | UART with hardware flow control in host mode, driven by the MCU's command set; reset line and a status GPIO to the MCU |
| Supplies | BAT\_IN 3.2–4.2 V (3.8 V typical) from a dedicated LDO; VDD\_IO 3.0–3.6 V from 3.3 V; ADAP\_IN (charger input) unused |
| Memory | 2 MB flash inside the package (no external flash to fit) |
| Package | 82-ball VFBGA, 5.5 × 5.5 × 0.9 mm |
| RF (HW-BT-005) | RF port with series capacitors and π matching network, values from Microchip's IS2083 reference design; 50 Ω trace to a PCB or chip antenna behind a non-metallic window (DEC-07) |
| Supporting parts | Crystal, decoupling and any external passives exactly as the IS2083 reference design and data sheet list them (to be copied, not invented) |
| Configuration | Profiles, I²S mode, device name and UART settings are set with Microchip's configuration tool and written to the chip's flash through test pads (DEC-10) |

**PCB consequences:** the fine-pitch BGA sets the technology of the board that carries it, which is why the RF section is kept off the two-layer main PCB until the part is chosen (DEC-30). Check the ball pitch in the package drawing; it will likely need a 4-layer board with via-in-pad or microvias under the chip, professional assembly and X-ray inspection (RISK-09). Using a bare chip instead of a pre-certified module also makes the product responsible for its own radio type-approval (RISK-03).

### 3.3 Optical S/PDIF input (NEW)

| Item | Specification |
| --- | --- |
| Optical receiver (HW-SPDIF-001) | TOSLINK-compatible receiver, 3.3 V supply, rated for 192 kHz S/PDIF bit rates (part per §11) |
| Decoder (HW-SPDIF-002) | Cirrus Logic CS8416: 32–192 kHz, I²S output as clock master, compressed-stream detection, error flags, 3.3 V |
| Formats (HW-SPDIF-003) | IEC 60958 two-channel LPCM, 32–192 kHz, 16–24 bit |
| Non-PCM (HW-SPDIF-004) | Dolby Digital/DTS flagged by the decoder; DAC muted, user told to set the TV to PCM |
| Control (HW-SPDIF-005) | I²C software mode, interrupt line to the MCU (DEC-12) |

### 3.4 D/A conversion and source switching

- **DAC (HW-DAC-001):** TI PCM5102A, hardware mode, internal PLL from BCK (no MCLK), 2.1 V RMS ground-centred output, XSMT soft-mute pin, 3.3 V.
- **I²S mux (HW-DAC-002):** SN74LVC157A, 2:1 on BCK, LRCK and DATA; select from the MCU.
- **Level pad (HW-DAC-003):** resistive divider after the DAC, −0.4 dB, so 0 dBFS (2.1 V RMS from the PCM5102A) arrives at K-SRC as 2.0 V RMS, the RCA maximum. Starting values 100 Ω series / 2.0 kΩ shunt (2.1 kΩ load, above the DAC's minimum load; check against the datasheet).
- **K-SRC (HW-IN-010):** DPDT relay; de-energized = analog (from K-ANA), energized = DAC output.
- **Source selector (HW-IN-011):** four-position rotary switch, one-hot to four MCU GPIOs with pull-ups.
- **Muting (HW-IN-012):** DAC XSMT and K-MUTE active before any relay or mux change.

| Selector position | K-ANA | K-SRC | I²S mux |
| --- | --- | --- | --- |
| 1 RCA | on | off | don't care |
| 2 Jack | off | off | don't care |
| 3 Bluetooth | don't care (off) | on | BT |
| 4 Optical | don't care (off) | on | S/PDIF |

With every relay de-energized (MCU off or in reset) the routing is jack → bypass with both EQ inputs grounded, and K-MUTE mutes (K-ANA default jack since Rev. 0.8; this line said RCA until Rev. 0.81).

Sources: [IS2083 data sheet (Microchip, via Farnell)](https://www.farnell.com/datasheets/3622828.pdf) · [CS8416 (Cirrus Logic)](https://cirrus.com/products/cs8416) · [PCM5102A (TI)](https://www.ti.com/product/PCM5102A)

## 4. Equalization implementation

Each EQ setting is made once on a shared multi-gang control and applied to separate L and R analog filter networks (HW-EQ-001/002). Relays connect Stage 2 to the selected EQ (or, in bypass, straight to the pad) and that EQ's output to the volume control; the input of each unselected EQ is grounded (Rev. 0.5.565, HW-MODE-002). Firmware selects the path and reads control positions for the display, but never shapes the sound.

### 4.1 Shared versus independent elements

| Element | Shared | Independent L and R |
| --- | --- | --- |
| User controls | One multi-gang control per parameter (2 audio gangs + 1 sense gang; 4 + 1 for parametric frequency) | — |
| EQ parameters | Set by the shared control | — |
| Filter networks, summing amps | — | One network per channel |
| Mode relays | One coil per relay | DPDT contacts switch each channel; the input and the output of each EQ are switched (Rev. 0.5.565; four relays K-GIN, K-PIN, K-EQ2, K-EQ1, Rev. 0.82) |
| Digital decoding, DAC | One IC each | Two channels inside each IC, never summed |
| MCU, display | One each | — |

### 4.2 Mode routing (HW-MODE-001 … 004)

**Arrangement (Rev. 0.82, CR-40).** Four switching points per channel, each one DPDT signal relay (one pole per channel, §3.1); a relay changeover breaks before it makes:

| Relay | Common | De-energized (NC) | Energized (NO) |
| --- | --- | --- | --- |
| K-GIN | graphic-EQ input | ground | Stage 2 output |
| K-PIN | parametric-EQ input | ground | Stage 2 output |
| K-EQ2 | EQ-select node | graphic-EQ output | parametric-EQ output |
| K-EQ1 | pad input | Stage 2 output (bypass) | EQ-select node |

| Selector position (relay energized = on) | K-GIN | K-PIN | K-EQ2 | K-EQ1 | Path |
| --- | --- | --- | --- | --- | --- |
| 1 Bypass | off | off | off | off | Stage 2 → pad → volume; both EQ inputs grounded |
| 2 Graphic | on | off | off | on | Stage 2 → GEQ → pad → volume; PEQ input grounded |
| 3 Parametric | off | on | on | on | Stage 2 → PEQ → pad → volume; GEQ input grounded |
| 4 Auto digital (not implemented) | off | off | off | off | Same as bypass |

Every relay de-energized = bypass with both EQ inputs grounded and both EQ outputs disconnected, so a dead MCU leaves the path in bypass (HW-MODE-003). Stage 2 drives one load at a time (HW-MODE-002), and each EQ only has to present ≥ 600 Ω (HW-EQ-104). A mode change is muted (HW-MODE-004). **K-MUTE** (§10.3) is the fifth relay of the output section, after K-ANA and K-SRC at the inputs: seven signal relays in total. The rejected alternatives (DEC-13): a multi-pole rotary switch in the audio path, and solid-state switching (§3.1).

### 4.3 Mode 1 — Bypass

Active stages: input RF filter, input relays, Stage 1 (×1), Stage 2 (×1), K-EQ1 contacts, −12 dB pad, volume pot, output buffer, K-MUTE, Stage 4. No EQ op-amp is in the path (HW-EQ-101). Bypass gain equals flat-EQ gain within ±0.5 dB (HW-EQ-102): both EQs are designed for unity gain at 0 dB settings. Only the selected path is connected to Stage 2 (in bypass, the pad) and the EQ inputs are grounded (§4.2). The volume pot is always driven from the pad at the K-EQ1 common, so it sees the same source impedance in every mode, and Stage 2's feedback holds its output level within ±0.05 dB whatever its load (HW-EQ-103, §4.9).

### 4.4 Mode 2 — 10-band graphic EQ (Rev. 0.74 / 0.81, CR-35 / CR-38 / CR-39; designed in simulation)

- Bands (HW-EQ-010): 31.5, 63, 125, 250, 500 Hz, 1, 2, 4, 8, 16 kHz.
- Range ±12 dB ± 1 dB at full slider travel, 0 dB centre detent (HW-EQ-011).
- **Structure (HW-EQ-013, Rev. 0.725): a cascade of ten single-band stages per channel,** in signal order 31.5 Hz → 16 kHz. Each stage is an inverting summing amplifier: R\_IN = R\_F = 10 kΩ from the stage input x and the stage output y, R\_B = 13.3 kΩ from its band-pass output b, so y = −(x + k · b) with k = R\_F / R\_B ≈ 0.75. The slider (one audio gang per channel) runs from x (cut end) to y (boost end); its wiper w drives the band-pass, which gives b = −w at the band centre. Full boost gives 1 / (1 − k), full cut (1 − k): ±12 dB with an exact boost/cut mirror (HW-EQ-018). At the centre detent the wiper sits at (x + y) / 2 = 0 at every frequency, so a centred band has no effect (silent centre). Ten inverting stages make the EQ non-inverting (no re-inverter). The last stage drives the output through R\_iso = 47 Ω outside its loop. Derivation: Calculations §15.
- **Why the cascade (decision 5a, Nov 20, 2026):** the shared-node structures simulated before (`simulations/frontend/run_geq_c.py`: feed-forward S1, reciprocal S2, centre-referenced S3) each failed one or more of boost/cut symmetry, a silent centre, noise (26–50 µV(A)), input impedance (down to 33 Ω), stacking (all ten bands +22 … +58 dB) or stability. In the cascade the bands stack as a sum in dB (all ten at full boost +15.6 dB) and none of those failures occurs.
- **Band filter (decision 5b): 2nd-order multiple-feedback (MFB) band-pass, gain −1 at f₀, Q = 1.0,** with C1 = C2 = C, R2 = R1, R3 = 2 · R1 and f₀ = 1 / (2π · R1 · C) (Calculations §15.2). Q 1.0 gives the least interpolation error at ±6 dB settings among the values simulated (0.75 … 1.8).
- **Part values (decision 8, Rev. 0.74):** per band C from E24 (polypropylene film ≥ 20 nF, C0G below, ±2 %, DEC-15), R1 = R2 and R3 = 2 · R1 from E96, 0.1 % thin film (table in Calculations §15.2: 220 nF / 23.2 kΩ at 31.5 Hz … 470 pF / 21.0 kΩ at 16 kHz; nominal centres within −1.1 … +0.8 %); summing amplifiers R\_IN = R\_F = 10 kΩ, R\_B = 13.3 kΩ (k = 0.752, ±12.1 dB); 10 pF C0G across R\_F; R\_iso 47 Ω at the last stage; sliders 20 kΩ (the DC pilot and C\_W of Rev. 0.725 … 0.802 are removed, Rev. 0.81). **Ratings (Rev. 0.742):** band capacitors polypropylene film 63 V (≥ 20 nF, bands 31.5–250 Hz) or C0G 50 V (below), ±2 %; C\_F 10 pF C0G 50 V ±5 %. Internal signals stay within the ±17 V rails. R\_IN, R\_F and R\_B are **0.1 %** thin film (Rev. 0.741): they set the range and the mirror.
- **Op-amps (§7.3):** summing amplifiers OPA1612 (lowest voltage noise); band-pass filters **OPA1642** (JFET): with OPA1612 there, their current noise into the 44 kΩ network was 62 % of the noise power (19.7 µV(A) flat); with OPA1642, **12.4 µV(A)** (SIM). 20 op-amp sections per channel, 40 in total (10 dual OPA1612, 10 dual OPA1642).
- **Stability:** 10 pF C0G across each summing amplifier's 10 kΩ feedback resistor. Without it the last stage (driving 47 Ω + 100 pF) had −5.6° of phase margin and the others 9–11°; with 10 pF the worst is 59.9° (last stage), ≈ 85° elsewhere, band-pass 90° (simplified OPA1642 model) (SIM).
- **Headroom (HW-GAIN-001, graphic-EQ clause):** inside a stage no node exceeds that stage's own input or output level (the band-pass output is at most the wiper voltage), so the no-clipping guarantee is set by the running total after each stage: it holds for settings whose running total stays ≤ +12 dB. All ten bands at full boost (+15.8 dB) are outside it. The node-level simulation of every op-amp output (final round, Rev. 0.74) gives ≥ 2.73 dB inside the clause (table below).
- **Sliders (HW-EQ-014, Rev. 0.725; part Rev. 0.742):** 20 kΩ linear, **dual-gang** (left and right audio), centre detent: **Bourns PTA6044-2210DPB203** (60 mm travel, no dust cover, dual gang, PC pins, centre detent, 10 mm DP metal lever, linear taper, 20 kΩ; DS: ±20 % track, 3 dB tracking, 0.125 W dual, 200 V DC, −10 … +50 °C, 15 000 cycles; no 3-gang slider is offered). Boost at the top of the travel: the track end that the lever reaches at the top is wired to the stage output. The positions are read from the sense sliders below. 20 kΩ (the nearest standard value to the 22 kΩ of the earlier runs) is used in the final round (Rev. 0.74).
- **Slider sensing (Rev. 0.81, CR-39, HW-EQ-014): a ganged sense slider per band.** Next to each dual-gang audio slider sits a **single-gang Bourns PTA6043-2010DPB103** (60 mm, 10 kΩ linear, no detent, 10 mm DP metal lever: the same body, lever and M2 panel holes as the PTA6044); **one custom knob cap bridges both levers**, so the two move together and act as the 3-gang slider that is not offered. The sense slider is a plain divider from SGND to the filtered 3.3 V `+3V3_SNS` (§10.2), wired like the parametric-EQ sense gangs, its pin-3 end at the top (the reading rises with boost); its wiper goes through its own RC filter to the sense multiplexer. **Nothing of the control stage connects to the audio gangs.** Only the audio slider has a detent (no alignment of two detents). Mechanical items for the panel design: the knob cap (play between the levers, stiffness), two slots per band or one wide slot, about twice the sliding force (30–250 gf per slider, DS). The DC pilot of Rev. 0.725 … 0.802 (a 0.5 V DC injected into the cascade from the REF3030 through 60.4 kΩ, read from the audio wipers through 1 MΩ, with 10 µF wiper capacitors) is removed: it put a control-side reference and its noise into the audio path, it was simulated only with an ideal noiseless source, and slider moves, wiper noise with DC across the track and its 98 mV power-up step at the EQ output were not acceptable to the author.
- **Simulated, final round (SIM, Rev. 0.74: the decided values above, Q 1.0, OPA1642 band-pass as a behavioural model, OPA1612 summing amps, 10 pF, slider 20 kΩ, DC pilot on, C\_W 10 µF — both removed in Rev. 0.81, see the note below the table; `simulations/frontend/run_geq_cas.py`, `out/stages/geq_final_cw10`; design evidence, not a measurement):**

| Quantity | Result | Requirement |
| --- | --- | --- |
| Flat (all sliders centred) | 0.16 dB, mostly the −0.10 dB of R\_iso into the 3.98 kΩ load | ±0.5 dB (HW-EQ-102) |
| Single band at full travel | +11.71 … +12.11 / −11.92 … −12.33 dB | ±12 dB ± 1 dB (HW-EQ-011) |
| Band centre error | ≤ 1.37 % (8 kHz, nominal value −1.1 %, Calculations §15.2) | ±5 % (HW-EQ-017) |
| Boost/cut mirror | 0.33–0.44 dB (twice the −0.10 dB level included) | ±1 dB (HW-EQ-018) |
| Q change, ±3 vs ±12 dB settings | −26 … −28 % boost, −30 … −32 % cut | ±20 % (HW-EQ-012): **known non-compliance** |
| Adjacent pair, between the centres | ±3 dB: ≤ 0.67 dB; ±6 dB: ≤ 1.13 dB; full travel: +1.6 / −3.8 dB | ±1 dB (HW-EQ-016): **known non-compliance above ±3 dB** |
| All ten at full boost | +15.8 dB (five bands 250 Hz–4 kHz: +15.7 dB) | outside the HW-GAIN-001 clause |
| Headroom, node level (every op-amp output, 2.83 V peak in, pilot DC included, against 16.4 V) | ≥ 2.73 dB for every single band at full boost (worst 500 Hz), ≥ 7.4 dB for adjacent pairs at +6 dB, 9.8 dB for all ten at +3 dB; all ten at full boost −0.85 dB (clips) | ≥ 2.5 dB inside the clause (HW-GAIN-001) |
| Input impedance | ≥ 2.90 kΩ (all-ten boost), 5.0 kΩ flat | ≥ 600 Ω (HW-EQ-104) |
| Noise, flat / one band +12 dB | 12.43 / 13.80 µV(A) (all ten at full boost 40.3, outside the clause) | 16.8 µV(A) at the EQ output (§4.8) |
| Phase margin | ≥ 60.2° (last stage, all-ten cut), ≈ 85° other summing amps, 90° band-pass | — |
| Transient (simplified op-amps, all ten and five boosted) | decays, no clipping | — |
| DC pilot (removed, Rev. 0.81) | Simulated with an ideal source; superseded | — |
| C\_W 10 µF (removed, Rev. 0.81) | 31.5 Hz band +11.71 dB, centre −0.03 % with it; without it the band returns to the cascade without a wiper capacitor (as `geq_cas3`, +11.9 dB) | HW-EQ-011, HW-EQ-017 |

Earlier figures (slider 22 kΩ, ideal capacitor values, `out/stages/geq_cas3`, pilot `out/stages/geq_pilot`, Rev. 0.725) are superseded by this table. **Note (Rev. 0.81):** the final round ran with the DC pilot (60.4 kΩ into the first and last summing nodes) and C\_W 10 µF. Without them the circuit is the simulated cascade minus two small changes: the first and last summing nodes lose the 60.4 kΩ (their noise gain drops from 2.92 to 2.75, so noise can only improve slightly), and the wipers drive the band-pass directly (the 31.5 Hz and 63 Hz bands lose the small C\_W shift). The headroom figures include the 0.5 V pilot DC and so are conservative. Not re-simulated.

- **Output DC (Calculations §15.3, datasheet maxima at 25 °C, all adding; Rev. 0.81 without the pilot):** ≤ 7.0 mV per stage (OPA1612 V\_os and I\_b, OPA1642 V\_os through R\_B), ≤ 70 mV over ten stages, plus the preamp's ≤ 5 / 12 mV (HW-FE-004): **≤ 75 mV (RCA, DAC) / ≤ 82 mV (jack) at the EQ output**, ≤ 21 mV after the pad and ≈ 25 mV at the Stage 4 input with the output buffer's own offset, inside HW-PA-005 (±50 mV). Typical values give ≈ 3 mV. The same DC sits across each audio slider track (tens of mV worst case) and drives a µA-level current through its wiper into R1; it is not used for anything.
- **Slider-reading offset (Rev. 0.74 … 0.802): removed with the DC pilot (Rev. 0.81).** The sense sliders are read directly (0–3.3 V span, ≈ 41 ADC codes per 1 % of travel); no per-unit calibration is needed.
- **Known non-compliances (Rev. 0.725, user decisions):** HW-EQ-012 (constant Q within ±20 %): the cascade gives −27 … −33 %, set by the stage form that gives the exact mirror and the silent centre; HW-EQ-016 (interpolation within ±1 dB): met at ±3 dB settings, not at ±6 dB or full travel. Both are recorded, not met.
- **Decoupling (§2.4 rule, Rev. 0.74):** 100 nF C0G/X7R plus 10 µF on each rail of each op-amp package (20 dual packages: one OPA1612 and one OPA1642 per band, each shared by the left and right channels), and one ferrite-plus-capacitor branch filter per rail for the graphic-EQ block.
- **Connection table:** graphic-EQ sections of the Front-End Connection Table (`docs/hardware/frontend/`; Rev. 0.1 with Spec Rev. 0.741, Rev. 0.2 with the Rev. 0.742 decisions).
- **Open (next):** the bench checks (§12). Firmware follow-ups: curve model of the cascade; the ten positions read from the sense sliders like the parametric controls (no pilot averaging, no calibration).
- Parts (HW-EQ-015): polypropylene film (≥ 20 nF) or C0G (below) ±2 % capacitors; 0.1 % thin-film resistors where they set frequency.

**Superseded (Rev. 0.7 … 0.725):** the shared-node "interpolating constant-Q" structures S1 / S2 / S3 (one band-pass per band summed on common nodes); see the decision 5a bullet above.

**Superseded proposal (up to Rev. 0.5.565):** series-resonant gyrator cells (L = R1·R2·C1) on the slider wipers of one non-inverting boost/cut amplifier, proportional Q ≈ 1.8 at full travel, 22 op-amp sections for both channels (value table in git history, derivation in Calculations §11). Front-end round 1 found no value of the boost/cut resistor that met range, noise and headroom together, band centres drifting up to 25 % at the ends, and two adjacent boosted bands reaching up to +20 dB.

### 4.5 Mode 3 — 5-band parametric EQ (Rev. 0.75 / 0.78, CR-36; designed in simulation)

- **Bands (HW-PEQ-001):** Bass 20–200 Hz, Lows 60–600 Hz, Mid 200 Hz–2 kHz, High 600 Hz–6 kHz, Higher 2–20 kHz; each frequency control reaches both ends of its range.
- **Per band:** gain ±12 dB ± 1 dB with a 0 dB centre detent (HW-PEQ-002); Q 0.5–5 on the ±12 dB curve (HW-PEQ-006); boost/cut mirror (HW-PEQ-007); silent at the detent (HW-PEQ-008); bands add in dB (HW-PEQ-009); L/R tracking per control (HW-PEQ-010); non-inverting overall (HW-EQ-105).
- **Band filter (decision 2): state-variable filter (SVF)** per band and channel: a summer and two integrators (3 op-amps). f₀ = 1 / (2π · R\_f · C) is set by a tracking resistor pair (the two integrator input resistors); Q by one damping network without moving f₀; the band-pass peak gain is fixed at ×1 for any Q (the input weight is matched to the damping path). It replaces HW-PEQ-003, which is no longer a requirement.
- **How the bands combine (decision 3): a cascade** of five single-band reciprocal stages in series (Bass → Lows → Mid → High → Higher), the same stage form as the graphic EQ (§4.4): each stage is an inverting summing amplifier (R\_IN = R\_F = 10 kΩ, R\_B = 13.3 kΩ, k = R\_F / R\_B ≈ 0.75 for ±12 dB); the gain pot sits between the stage's input and output, its wiper drives the SVF, and the SVF band-pass returns to the summing node through R\_B. In the ideal circuit this gives an exact dB sum (HW-PEQ-009), an exact mirror (HW-PEQ-007) and an exact silent centre (HW-PEQ-008), and each stage's loop gain stays ≤ 0.75 at any setting. The curve Q at ±12 dB is twice the filter Q, so the SVFs run at Q 0.25–2.5. Five inverting stages invert the signal, so **one re-inverting stage per channel** (10 kΩ / 10 kΩ, OPA1612) restores the polarity (HW-EQ-105).
- **Stability (decision 10, Rev. 0.78):** **10 pF C0G across each stage summing amplifier's 10 kΩ feedback resistor** (phase margin 9.6° without it, at every band and setting; 84.7° with 10 pF; 22 pF gave 86.5° with more HF loss). **Re-inverter: 22 pF C0G across its 10 kΩ feedback resistor and R\_iso = 47 Ω** between its output and the load, outside the loop (as Stage 2, §4.9): without them the 10 kΩ / 10 kΩ OPA1612 oscillated at ≈ 7.6 MHz into the 3.98 kΩ ∥ 100 pF load of the pad and volume control (phase margin −14.6°, and only 3.4° without load, set by the op-amp's input-capacitance pole; R\_iso alone did not help); with both, 85.8° (no load), 63.7° (100 pF), 71.3° (1 nF). R\_iso into 3.98 kΩ costs a fixed −0.10 dB. This oscillation was also why the first full-cascade THD runs never finished (`simulations/frontend/run_reinv_check.py`).
- **Frequency control (decisions 4, 4b):** **Bourns PTD905** 5-gang 9 mm carbon pot per band, linear, 20 kΩ: 4 audio gangs (the two integrator resistors of each channel) + 1 sense gang. Each gang is a divider before its integrator with a bottom resistor R\_bf = 2.43 kΩ, and the integrator input resistor R\_i = 5.62 kΩ loads the wiper so that the law is near-even in octaves over the rotation (≈ 45–55 % of the rotation per half of the 3.3 octaves; the 50 % position lands at the geometric middle of the range). Linear tracks are chosen for the best gang tracking. Factory-order part (distributors stock the 4-gang PTD904). **Taper (Rev. 0.801, PTD90 datasheet):** for PTD902 and above the standard linear "B" is curve 3B, an S-curve (≈ 22 % of the voltage at 30 % rotation, ≈ 80 % at 70 %); every PTD903 / PTD905 of the parametric EQ is ordered with the **straight curve B0**, which the simulations assume, and pin style 1 (±10 % total resistance); the order code and the 3- and 5-section footprints (the datasheet draws only 1, 2, 4, 6 and 8 sections) are confirmed with Bourns. Pins 1 CCW / 2 wiper / 3 CW per section, section R1 nearest the mounting surface. **Open (DEC-14, RISK-05):** minimum order quantity and the gangs' typical tracking — the datasheet guarantees only ±3 dB from −40 to 0 dB, not the ±5 % f₀ of HW-PEQ-010; if short, relax HW-PEQ-010 for f₀ or add a trim.
- **Q control (decision 5; network scaled ×0.5 in Rev. 0.78):** **Bourns PTD903** 3-section, linear, **50 kΩ** (2 audio + 1 sense; a stocked PTD90 value), as a divider from the damping node to the SVF summer's + input: R\_d = **4.12 kΩ** from the gain-pot wiper and from the band-pass output to a common node, Q-pot bottom R\_bq = **7.87 kΩ**, wiper load R\_Lq = **13.3 kΩ** (Rev. 0.75: 100 kΩ, 8.25 kΩ, 15.8 kΩ, 26.7 kΩ; R\_d scales with the pot, or the Q law changes), giving even Q steps on a log scale (filter Q 0.25–2.5 → curve Q 0.5–5). Same tracking check as the frequency pot (HW-PEQ-010: Q ±10 %).
- **Gain control (decision 6):** **Bourns PTD903** 3-section with centre detent, linear, 10 kΩ (2 audio gangs, each between its channel's stage input and output, wiper to the Q network; + 1 sense gang). Ideal single stage: +5.4 dB at 75 % of the travel, +12 dB at 100 %, mirrored for cut. Near the centre the gain moves ≈ 0.2 dB per 1 % of travel, so a detent within ≈ ±2.5 % of the electrical centre is needed for HW-PEQ-008 (±0.5 dB); the supplier is asked for the detent accuracy together with the minimum order and tracking.
- **Headroom (decision 7):** **dynamic-range scaling inside each SVF**: fixed integrator / summer scaling for the minimum filter Q (0.25), so no low-pass, band-pass or high-pass node exceeds the stage's own signal level and the band-pass peak stays ×1 (without scaling the low-pass and high-pass nodes run at ×1 / Q, ×4 at Q 0.25; front-end round 1 found up to 21 dB over). Together with the **running-total rule** of HW-GAIN-001 (no pad, no make-up gain): stage outputs 2.83 V peak + 12 dB = 11.3 V peak against ≈ 15.5 V OPA1612 swing on ±17 V, 2.7 dB of margin. The scaling costs some noise at high Q.
- **Part values (decision 8, Rev. 0.75; Q network, compensation and op-amps revised in decision 10, Rev. 0.78; derivations in Calculations §16):**

| Part (per band and channel) | Value |
| --- | --- |
| Summing R\_IN = R\_F / R\_B | 10 kΩ / 13.3 kΩ 0.1 % (k = 0.752); C\_F 10 pF C0G 50 V ±5 % across R\_F (Rev. 0.78; rating Rev. 0.781) |
| Gain pot | PTD903 10 kΩ linear, centre detent, between stage input and output |
| Q network (Rev. 0.78) | R\_d 2 × 4.12 kΩ 0.1 % (the pair sets the ×1 band-pass peak; Rev. 0.781); Q pot PTD903 50 kΩ (divider to the SVF summer's + input); R\_bq 7.87 kΩ 1 % (bottom); R\_Lq 13.3 kΩ 1 % (wiper load; both shape the Q law only, Rev. 0.781) |
| SVF summer | R5 = R4 = 10 kΩ 0.1 % (high-pass / low-pass feedback; their ratio sets f₀, Rev. 0.781) |
| Frequency network | PTD905 20 kΩ as a divider before each integrator; R\_bf 2.43 kΩ (bottom); R\_i 5.62 kΩ (integrator input, law shaping) |
| Integrator capacitors C2 / C1 (C1 ≈ C2 / 23, dynamic-range scaling) | Bass 620 nF / 27 nF; Lows 200 nF / 9.1 nF; Mid 62 nF / 2.7 nF; High 20 nF / 910 pF; Higher 6.2 nF / 270 pF (E24 ±2 %, HW-EQ-015: polypropylene film 63 V ≥ 20 nF, C0G 50 V below, Rev. 0.781; 620 nF and 62 nF film sourcing to check); no leak resistor (Rev. 0.781) |
| Op-amps (Rev. 0.78) | Stage summer A0 OPA1612; SVF summer A1 and integrators A2, A3 OPA1642 |
| Re-inverter (per channel) | 10 kΩ / 10 kΩ 0.1 %, 22 pF C0G 50 V ±5 % across the feedback resistor, R\_iso 47 Ω 1 % at the output; OPA1612 (Rev. 0.78; ratings Rev. 0.781) |

  Ideal results with the Rev. 0.75 values (op-amp gain 1e8, `simulations/frontend/design/peq_values_check.py`; superseded by the simulated table below): every band ±12.11 dB; ranges 17–219, 52–664, 171–2193, 518–6639 Hz and 1.71–21.9 kHz; curve Q 0.50–5.17; Q law 0.50 / 1.02 / 1.62 / 2.53 / 5.00 at 0 / 25 / 50 / 75 / 100 % of the Q pot; frequency law at 50 % on the geometric middle; mirror exact; low-pass / high-pass nodes ≤ 0.99 × the stage input. **Caveats:** the ±10 % Q-pot tolerance moves the top Q to 4.51–5.55 (HW-PEQ-006's ±10 % marginal); the gain law is compressed near the centre (+3.9 dB at 75 % travel) by the Q network loading the wiper. Both caveats were reworked in decision 10 (below).
- **Op-amps (decision 9, revised in decision 10, Rev. 0.78; HW-PEQ-005 ≤ 42):** **OPA1612** for the five stage summers and the re-inverter of each channel (12 sections, 6 duals); **OPA1642** for the SVF summers and both integrators of every SVF (30 sections, 15 duals). L and R of a band share each dual. Total 4 sections per band × 5 × 2 + 2 = 42. Rev. 0.75 had the integrators on OPA1612: their current noise (1.7 pA/√Hz) into the frequency network made them a third of the noise power.
- **Noise (decision 10, Rev. 0.78):** the budget is kept (16.8 µV(A) at the EQ output, §4.8; REQ-12 / HW-SYS-002 unchanged): the design was changed rather than the target. With the Rev. 0.75 values the flat noise was 22.0 µV(A); the breakdown (`run_eq_noise.py`) gave integrator op-amps 33 % of the power, SVF resistors 26 %, Q network 25 %, summing resistors 7 %, the rest the op-amps A0, A1 and the re-inverter. OPA1642 integrators alone gave 18.2 µV(A); with the Q network ×0.5, **15.3 µV(A) flat** (SIM). A Q network ×0.2 gave 12.7 µV(A) but compressed the gain law (+1.8 dB at 75 % travel) and was not taken.
- **Gain law (no requirement; recorded, Rev. 0.78):** Mid band, Q pot centred: −12.2 / −3.2 / −0.1 / +3.0 / +5.6 / +7.9 / +12.0 dB at 0 / 25 / 50 / 75 / 87.5 / 93.75 / 100 % of the travel: the Q network loading the wiper bunches the boost toward the end of the travel. Simulated and not taken: a wiper buffer (OPA1642 follower per band: even law, +5.3 dB at 75 %, but 17.4 µV(A) of noise and 0.62 dB at a 2.5 % detent offset; with OPA1612, 38° of phase margin) and log / reverse-log gain tracks (centre 4–8 dB off the detent, mirror 8–9 dB: unusable; taper modelled as 15 % at 50 % rotation, Assumption).
- **Integrator leak (decided Rev. 0.781: not fitted, no footprint):** the simulations put 100 MΩ across each integrator capacitor only so ngspice could solve the operating point (1 GΩ did not converge with the TI models; ≈ 0.85 % effect on Q). On the board the filter's own loop sets the integrators' DC (Calculations §16.2), and a 100 MΩ part would be sensitive to board leakage and humidity. The bench checks start-up and the DC at the integrator outputs.
- **Output DC (Rev. 0.781, Calculations §16.2):** worst case from datasheet maxima ≤ 152 / 159 mV at the EQ output (RCA, DAC / jack), dominated by the integrator offsets reaching the stage outputs through R\_B at the lowest frequency setting; ≈ 44 mV at the Stage 4 input, inside HW-PA-005 (±50 mV) with ≈ 12 % margin (graphic EQ: 27 mV). Typical ≈ 16 mV. The same DC drives ≲ 18 µA (worst case) through each gain-pot wiper: wiper noise on rotation to check on the bench.
- **Simulated, final values (SIM, Rev. 0.78; `simulations/frontend/run_peq_c.py`, `out/stages/peq_final2`, loop margins `run_peq_loop.py`, `out/stages/peq_loop_final2`; SVF op-amps as a behavioural OPA1642 because the TI OPA164x model does not converge in the cascade, the others the TI OPA1612 model; integrator leak 100 MΩ; design evidence, not a measurement):**

| Quantity | Result | Requirement |
| --- | --- | --- |
| Ranges (nominal) | Bass 17.1–219 Hz, Lows 51.9–664 Hz, Mid 171–2186 Hz, High 518–6615 Hz, Higher 1.70–21.6 kHz; every band still covers its range with the frequency pot at ×0.9 and ×1.1 | HW-PEQ-001 |
| Gain at full travel | +11.93 … +12.15 / −12.13 … −12.39 dB | ±12 dB ± 1 dB (HW-PEQ-002) |
| Q (curve, ±12 dB) | 0.50 … 4.97; ends within ±10 % with the Q pot at ×0.9 / ×1.1 (4.42–5.41) | 0.5–5, ends ±10 % (HW-PEQ-006) |
| Mirror | 0.21–0.29 dB (includes twice the −0.12 dB fixed level) | ±1 dB (HW-PEQ-007) |
| Detent (0 dB) | ≤ 0.14 dB at mixed frequency / Q settings; ≤ 0.37 dB with the detent 2.5 % off centre | ±0.5 dB (HW-PEQ-008) |
| Stacking against the dB sum | 0.13 dB (two bands), 0.51 dB (five; the −0.12 dB level counted once per extra band) | ±1 dB (HW-PEQ-009) |
| L/R tracking, frequency gang +5 % | f₀ −2.6 %, Q −1.3 %, response ≤ 0.68 dB; Q-pot gang +5 %: Q +2.6 % | f₀ ±5 %, Q ±10 %, 1 dB (HW-PEQ-010) |
| Flat, polarity, input impedance | 0.13 dB; −0.28° at 1 kHz (non-inverting); Z\_in ≥ 1.66 kΩ | HW-EQ-102 / 105 / 104 |
| Headroom (running total ≤ +12 dB) | ≥ 2.67 dB at every op-amp output; SVF summer + inputs ≥ 21.1 dB below the OPA1642's +13.5 V common-mode limit | ≥ 2.5 dB (HW-GAIN-001) |
| Noise | **15.27 µV(A) flat**; one band at +12 dB 16.47 (Q min) / **18.30 (Q max)**; all five at +12 dB 50.4 (outside HW-GAIN-001); all five at −12 dB 5.8 | 16.8 µV(A) at the EQ output (§4.8): met flat; a band boosted at high Q raises the noise in its band like the signal |
| THD, Mid +12 dB, 1 kHz | 7.8 × 10⁻⁸ % (2.81 V out) / 1.0 × 10⁻⁷ % (11.26 V out); the behavioural OPA1642 models no distortion → bench | 0.002 % (HW-FE-001) |
| Phase margin | stage summers ≥ 84.7°; SVF summers and integrators ≈ 90° (behavioural OPA1642); re-inverter 63.7° (100 pF load) | — |
| Transient (behavioural op-amps) | every case decays, no clipping | — |
- **Controls:** 15 (frequency, Q and gain per band); gangs: 5 × (4 + 1) + 10 × (2 + 1) = 40 audio and 15 sense gangs (HW-PEQ-004).
- **Fallbacks if the 5-gang control cannot be sourced (DEC-14, RISK-05):** (a) tune both channels from one control voltage through matched VCA / OTA cells (one gang, but distortion must meet the system target); (b) stepped frequency switches with matched resistor ladders (exact L/R matching; a resistor-coded sense pole for the MCU).

**Superseded proposal (up to Rev. 0.742):** 3 bands (Low 20–400 Hz, Mid 200 Hz–5 kHz, High 1–20 kHz), one SVF per band and channel with its band-pass output on a boost/cut pot around one inverting summing stage per channel, 9 controls (24 audio + 9 sense gangs), 20 op-amp sections. Front-end round 1 (`docs/simulation-reports/frontend-round1.md`) evaluated it; its conclusions remain as history.

### 4.6 Mode 4 — Automatic digital EQ (FUT, documentation only)

Not implemented: no algorithm, coefficients, control loop or DSP hardware is in the initial scope.

- **Role:** a future process that measures the acoustic response with a microphone and computes correction filters.
- **Position in the path:** a DSP between the I²S mux and the DAC (digital sources need no ADC); for the analog inputs, an ADC after Stage 2 feeding that DSP.
- **Future interfaces:** I²S in/out on the DSP; SPI or I²C from the MCU; microphone preamp + ADC; coefficient storage; a route from the DAC output back into the analog path for analog sources.
- **Dependencies:** DSP choice, ADC/DAC sample-rate plan, MCU bus capacity, firmware states for measuring/correcting/failed, a measured-response display mode.
- **Selecting is not operating:** position 4 only produces a selector reading.
- **Current behaviour (DEC-06):** bypass routing, display shows "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE", flat trace, distinct LED pattern; no correction applied.
- **Low-cost reservation:** route the I²S lines between mux and DAC through 0 Ω links or test points so a later board revision can insert a DSP. No ADC, DSP or microphone is fitted (CR-09).

### 4.7 Gain staging (HW-GAIN-001 … 005, CR-19)

The signal stays at line level (2 V RMS) through the front end and the EQ, where the noisy stages are, and is attenuated only after the EQ, so EQ noise falls with the volume. Only the unity-gain output buffer and Stage 4 follow the volume control.

- **Front-end limit:** ±17 V rails; with ≈ 1.5 V allowed for op-amp output swing (OPA1612 swings within 0.6 V of the rails into 2 kΩ), the front end clips at ≈ 15.5 V peak (≈ 11.0 V RMS).
- **Sources:** RCA 2 V RMS (2.83 V peak); jack 1 V RMS × 2 (+6 dB, §3.1) = 2 V RMS; DAC 0 dBFS through its pad = 2.0 V RMS. All three arrive at Stage 1 at the same 2 V RMS maximum.
- **Stage 1 and Stage 2:** ×1 (HW-GAIN-002); Stage 2 is a follower with an output isolation network (§4.9).
- **Pad (HW-GAIN-004):** −12 dB divider at the K-EQ1 common, before the volume pot: 3.0 kΩ series, 1.0 kΩ shunt (in parallel with the volume pot, taken as 50 kΩ from the 12.5 kΩ worst-case source impedance in §7.3): ratio 0.246, −12.2 dB, 0.74 kΩ output impedance, 4.0 kΩ load on the EQ outputs and Stage 2 (2.8 mA peak at full boost). Starting values; final values in SPICE.
- **Stage 4:** ×20.12, 26.1 dB (HW-GAIN-003; Rf 1 kΩ / Ri 52.3 Ω). The output buffer's 47 Ω and Stage 4's 1 kΩ input divide by 0.955 (−0.40 dB), so from the buffer the gain is ×19.2 (25.7 dB): rated 10 W / 8 Ω at ≈ 0.47 V RMS from the buffer; ±28 V swing limit (≈ 20 V peak, ≈ 25 W / 8 Ω) at ≈ 0.74 V RMS (Calculations §5.2).

| Point | Flat EQ | +12 dB EQ boost | Limit / note |
| --- | --- | --- | --- |
| Source (RCA, jack after +6 dB, DAC) | 2.0 V RMS | 2.0 V RMS | HW-IN-003 |
| After Stage 1 and Stage 2 (×1) | 2.0 V RMS | 2.0 V RMS | — |
| After EQ | 2.0 V RMS (2.83 V peak) | 7.96 V RMS (11.3 V peak) | 15.5 V peak: margin ≈ 2.8 dB at full boost (HW-GAIN-001) |
| After −12 dB pad | 0.50 V RMS | 2.0 V RMS | — |
| Volume at maximum → output buffer (×1) | 0.50 V RMS | 2.0 V RMS | — |
| Stage 4 output (×19.2 from the buffer) | ≈ 9.6 V RMS ≈ 13.6 V peak: ≈ 11.5 W / 8 Ω, ≈ 3.4 dB below clipping | Overdriven: turn the volume down ≈ 9 dB | Rated 10 W at volume ≈ −0.6 dB |

The volume control cannot protect the EQ from clipping, because the EQ comes first; that is handled by the level plan above. Adjacent graphic bands boosted together can exceed +12 dB and use up the 2.8 dB margin; this is checked in the gain-staging SPICE (Hardware Requirements §6.3, experiment 1).

### 4.8 Noise, distortion and slew-rate budget (HW-FE, HW-SYS, CR-20)

The whole-system limits are split between the parts of the chain so each stage can be designed and tested on its own. All figures are allocations, not predictions; the SPICE noise analysis (experiment 1) and the bench confirm them.

**Noise (A-weighted, at the speaker terminals, volume at maximum, RCA input shorted).** 100 dB(A) below 8.94 V RMS allows 89 µV(A) in total. With the volume at maximum, the gain from the EQ output to the speaker is −12 dB (pad) + 26 dB (Stage 4) = +14 dB, ×5.

| Contribution | Allowance at the speaker | Referred to its own output | Requirement |
| --- | --- | --- | --- |
| Output buffer + Stage 4 (residual) | ≤ 30 µV(A) | — | HW-SYS-003 |
| Front end + EQ + pad (Stage 1 to the volume pot) | ≤ 84 µV(A) | ≤ 17 µV(A) at the EQ output | HW-SYS-001/002 |
| **Total** (RMS sum) | **≤ 89 µV(A)**, SNR ≥ 100 dB(A) | — | HW-SYS-001/002 |

The EQ's 17 µV(A) is the tightest figure in the budget (RISK-11): it covers Stage 1, Stage 2, the active EQ (graphic EQ: 40 op-amp sections, 12.4 µV(A) flat simulated, Rev. 0.725, §4.4; parametric EQ: 42 sections, 15.3 µV(A) flat simulated, Rev. 0.78, §4.5) and the pad's thermal noise. It favours low resistor values in the EQ networks and the OPA1612 wherever the source impedance is low (§7.3).

**Distortion (worst-case sum, power stage + front end).**

| Measure | Power stage (§8) | Front end | Whole system |
| --- | --- | --- | --- |
| THD+N, 1 kHz, 10 W / 8 Ω | ≤ 0.005 % (REQ-07) | ≤ 0.002 % (HW-FE-001) | ≤ 0.007 % (HW-SYS-004) |
| THD+N, 20 Hz–20 kHz, 10 W / 8 Ω, 80 kHz BW | ≤ 0.01 % (HW-DIST-002) | ≤ 0.002 % | ≤ 0.012 % (HW-SYS-005) |
| SMPTE IMD | ≤ 0.01 % (HW-DIST-004) | ≤ 0.002 % (HW-FE-002) | ≤ 0.012 % (HW-SYS-006) |
| CCIF IMD | ≤ 0.005 % (HW-DIST-005) | 0.002 % allowance | ≤ 0.007 % (HW-SYS-007) |

**Slew rate.** Stage 4 alone ≥ 40 V/µs (REQ-06); every front-end op-amp ≥ 10 V/µs (HW-OPA-001, 9.7 V/µs needed at 15.5 V peak, 100 kHz); whole system ≥ 25 V/µs at the speaker (HW-SYS-008). In the whole chain the limit is Stage 4 and the overall bandwidth, not the front end: the front end runs at ≤ 2.8 V peak for rated power, and the input RF filter (723 kHz) and the pad/volume network (≤ 0.74 kΩ source) are far faster than the need.

**Digital sources.** The PCM5102A adds its own noise and distortion on the Bluetooth and optical paths; these are not inside the HW-SYS limits, which are verified on the RCA input. The DAC's datasheet figures are to be checked and recorded at the digital-input bring-up (experiment 6).

### 4.9 Stage 2 preamp (CR-34, Rev. 0.5.565)

Stage 2 is a unity-gain follower (HW-GAIN-002) between the Stage 1 Z-buffer and the mode relays. It is kept apart from the Z-buffer because the two jobs need different op-amps: the Z-buffer faces up to 100 kΩ of source impedance (JFET OPA1642, negligible bias current), while Stage 2 drives the selected EQ input or the pad (bipolar OPA1612: lowest voltage noise, strong output). One dual OPA1612 serves both channels (HW-OPA-003).

**Circuit (per channel):**

- The op-amp output drives the Stage 2 output through **R\_iso = 47 Ω**.
- Feedback at audio frequencies is taken after R\_iso, from the Stage 2 output through **R\_f = 100 Ω** to the inverting input, so the drop across R\_iso is inside the loop and the gain stays ×1 whatever the load (HW-EQ-103).
- **C\_f = 4.7 nF C0G** from the op-amp output to the inverting input takes over the feedback above 1 / (2π · R\_f · C\_f) ≈ 340 kHz, ahead of R\_iso, so the load capacitance no longer adds phase lag inside the loop (HW-FE-003). The plain follower of the earlier proposal had 14° of phase margin with 330 pF and oscillated with 1 nF or more.
- DC-coupled from the Z-buffer, with no capacitor in the path: a coupling capacitor at the input would add offset from the OPA1612's bias current or need hundreds of µF, and one at the output would need ≈ 530 µF into 600 Ω (Calculations §5.5). The input capacitors of §3.1 already stop the sources' DC; what remains is the op-amps' own offset (HW-FE-004).
- Supply: ±17 V from Zone A's LDOs; 100 nF X7R at each supply pin and 10 µF X7R, 50 V, 1206 per rail at the package (§2.4).

| Part (per channel) | Value | Function |
| --- | --- | --- |
| Op-amp | ½ OPA1612 (SOIC-8 dual, L and R) | Follower ×1 |
| R\_iso | 47 Ω 1 %, thin film, ≥ 0.1 W | Isolates the load capacitance from the op-amp output (≤ 16 mW at a 15.5 V peak sine into 600 Ω) |
| R\_f | 100 Ω 1 %, thin film | Feedback from the load side of R\_iso |
| C\_f | 4.7 nF C0G, 50 V, 5 % | High-frequency feedback ahead of R\_iso |
| Decoupling (per package) | 2 × 100 nF X7R 50 V 0603; 2 × 10 µF X7R 50 V 1206 | §2.4 |

**Simulated (SIM, Stage 2 alone, TI OPA1612 model, loads 361 Ω / 1.4 kΩ / 100 kΩ, each with 0–10 nF; `simulations/frontend/run_stage2_iso.py`; design evidence, not a measurement):**

| Quantity | Result | Requirement |
| --- | --- | --- |
| Phase margin | ≥ 67° at every load; the loop phase never reaches −180° up to 100 MHz | ≥ 45° (HW-FE-003) |
| ±1 V square wave, 20 ns edges | 0 % overshoot up to 1 nF; ≤ 15.8 % at 10 nF, settling | No sustained oscillation (HW-FE-003) |
| Closed-loop response | ≤ 2.0 dB peaking (10 nF, above the audio band) | — |
| Gain | 1 kHz within 0.0001 dB; 20 Hz–20 kHz within 0.03 dB | ×1 ± 0.1 dB (HW-GAIN-002) |
| Level change, 100 kΩ → 361 Ω load | 0.00002 dB at 1 kHz, 0.006 dB at 20 kHz | ±0.05 dB (HW-EQ-103) |
| Output noise, A-weighted | 0.20 µV(A), 1.80 nV/√Hz at 1 kHz (plain follower 0.14 µV(A)); the rise is R\_f's thermal noise | Front-end allowance 16.8 µV(A) at the EQ output (§4.8) |
| THD, 2.83 V peak, 1 kHz and 20 kHz | At the simulation's numerical floor | ≤ 0.002 % for the whole front end (HW-FE-001) |

With 1 kΩ / 470 pF (same time constant) the network was as stable, but R\_f's noise gave 0.51 µV(A); 100 Ω / 4.7 nF was chosen. At the minimum load of 600 Ω, Stage 2 delivers 4.7 mA peak at 2.83 V and 25.8 mA at the 15.5 V peak front-end clipping level (OPA1612 short-circuit current 62 mA typical, DS). Output DC, worst case from datasheet maxima: ≤ 4.0 mV on the RCA path plus the DAC's own offset on the DAC path, ≤ 11.0 mV on the jack path (Calculations §5.5).

## 5. Frequency-response display

A 320 × 240 SPI colour TFT shows a Bode-style magnitude plot (dB versus log frequency) that the MCU **calculates** from the sensed positions of the EQ controls; it is never a measurement, and it says so on screen. Redraws happen only when a control moves, at most 10 times per second, so the display bus is quiet almost all the time.

### 5.1 Display hardware

- **Panel (HW-DISP-001):** 2.4–2.8 in, 320 × 240 IPS TFT, ST7789V-class controller on glass, 4-wire write-only SPI, bare panel with FPC on a board connector in Zone D (no breakout board).
- **Backlight (HW-DISP-002):** LED string with a constant-current driver; fixed, or PWM-dimmed at ≥ 25 kHz with an RC-filtered drive to keep products out of the audio band (DEC-16).
- **SPI (HW-DISP-003):** clock ≤ 10 MHz with series damping resistors at the MCU, chosen for low EMI rather than frame rate.
- Rejected: e-paper (≥ 1 s refresh cannot follow a slider) and any graphics processor (not needed at this redraw rate). Alternative: 256 × 64 greyscale OLED (SSD1322 class), no backlight but burn-in risk from static grid lines.

### 5.2 Plot content

- Axes (HW-DISP-010): 20 Hz–20 kHz log with decade grid; ±15 dB linear, grid every 3 dB.
- Label (HW-DISP-011): "CALCULATED" beside the curve always; "measured" never appears in the initial scope.
- Status line (HW-DISP-012): source (RCA / Jack / Bluetooth + link state / Optical + lock and sample rate), EQ mode, fault icon.
- Per mode (HW-DISP-013): flat 0 dB "BYPASS"; graphic curve plus 10 band markers; parametric curve plus a marker at each f0; position 4 shows "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE" with a flat line.

### 5.3 How settings are obtained

- Each control's sense gang (or, for the graphic EQ, its sense slider) is a divider across the same filtered 3.3 V that feeds the MCU ADC's VREF+, so readings are ratiometric (HW-DISP-020; Rev. 0.81, was a 3.0 V reference).
- 19 sense outputs (10 graphic + 9 parametric) reach the ADC through three 8:1 analog multiplexers with an RC filter of ≤ 100 Hz each (HW-DISP-021). Rev. 0.75 (CR-36): the parametric EQ has 15 controls, so 25 sense inputs; the multiplexer count follows the control stage. Rev. 0.8 (CR-37) / 0.81 (CR-39): 25 control positions (10 graphic-EQ sense sliders, 15 parametric-EQ sense gangs) through the sense multiplexers with ≥ 2 spare inputs (§10.2; 2 × CD4097B since Rev. 0.801).
- Per-control calibration tables in MCU flash convert ADC codes to band gain (dB), f0 (Hz) and Q, capturing pot taper and network behaviour; generated from SPICE of the final networks and confirmed on the bench (HW-DISP-022).

### 5.4 Calculated-response model and its limits

- Each band modelled as a second-order peaking section; the curve is the dB sum of the bands at ≥ 64 log-spaced points.
- Ignored: band interaction, component tolerances, gang mismatch, and everything outside the EQ (preamp, volume, power amp, loudspeaker, room). Accuracy target ±1 dB against SPICE of the nominal network at each band centre (DEC-17).
- Changing EQ component values requires regenerating the tables.

### 5.5 Update behaviour (HW-DISP-030)

Controls are scanned every 20 ms; a change beyond a hysteresis band (≈ 0.25 dB equivalent) triggers a redraw; redraws are limited to 10 per second; with no change there is no SPI traffic apart from status updates.

### 5.6 Future digital EQ representation (FUT)

A future DSP EQ could be drawn by evaluating its active coefficients with the same code, labelled "DIGITAL EQ — CALCULATED". A measured acoustic response would need the future microphone path and a different line style labelled "MEASURED". Neither is implemented.

## 6. ADC, DAC and digital audio routing

The initial design has no audio ADC and no DSP (HW-ADC-001/002). Both analog inputs stay analog from connector to loudspeaker; the only conversion is one D/A step for the Bluetooth and optical streams, before K-SRC (HW-DAC-010). The MCU's internal ADC reads control positions and monitoring voltages only.

### 6.1 Implemented paths

| Source | Conversions | Chain |
| --- | --- | --- |
| RCA | None | RCA → RF filter → K-ANA (on) → K-SRC (off) → front end |
| 3.5 mm jack | None | Jack → RF filter → K-ANA (off) → K-SRC (off) → front end |
| Bluetooth | One D/A | IS2083BM I²S (host) → SN74LVC157A → PCM5102A → pad → K-SRC (on) |
| Optical | Optical-to-electrical, one D/A | TOSLINK → CS8416 (I²S host) → SN74LVC157A → PCM5102A → pad → K-SRC (on) |

### 6.2 Digital audio interfaces

| Interface | Signals | Direction | Purpose |
| --- | --- | --- | --- |
| I²S-BT | BCK, LRCK, DATA, 3.3 V CMOS | IS2083BM → mux | Bluetooth audio |
| I²S-OPT | BCK, LRCK, DATA, 3.3 V CMOS | CS8416 → mux | Optical audio |
| I²S-DAC | BCK, LRCK, DATA | mux → PCM5102A | Selected stream; future DSP insertion point (0 Ω links) |
| DAC-AOUT | Line level, ground-centred L/R | PCM5102A → pad → K-SRC | Analog result |

The I²S lines are kept short inside Zone S; only the 3.3 V select and mute lines from the MCU in Zone D cross into it.

### 6.3 Future digital-processing path (FUT, not fitted)

| Element | Future function |
| --- | --- |
| DSP (SigmaDSP-class audio processor) | Automatic EQ filters, inserted at I²S-DAC |
| Stereo audio ADC after Stage 2 | Digitize RCA or jack input for the DSP |
| Microphone preamp + ADC | Acoustic measurement |
| Return path DAC → analog front end for analog sources | Not designed |

Automatic EQ, measured-response display, room correction and any digital processing of the analog inputs are unimplemented; selector position 4 enables none of them.

## 7. Operational amplifiers

The front end needs only 1.95 V/µs for full-swing 20 kHz, and 9.7 V/µs to honour 100 kHz bandwidth at full swing on ±17 V rails; both recommended op-amps exceed 20 V/µs. The real selection drivers are noise at each stage's source impedance and bias current at high impedances. Hence a JFET-input part where impedances are high (input buffer, gyrators, integrators) and a low-noise bipolar part where they are low (preamp, summing, output buffer). TL072 is removed from the audio path.

### 7.1 Slew-rate derivation

SR ≥ 2π · f · V\_peak

| Stage group | V\_peak | f | Minimum SR |
| --- | --- | --- | --- |
| Front end (±17 V) | 15.5 V | 20 kHz | 1.95 V/µs |
| Front end (±17 V) | 15.5 V | 100 kHz | 9.74 V/µs |
| Stage 4 (full ±28 V swing) | 20 V | 20 kHz | 2.51 V/µs |
| Stage 4 (full ±28 V swing) | 20 V | 100 kHz | 12.6 V/µs (REQ-06 specifies 40 V/µs, ≈ 3.2× margin) |

Hence HW-OPA-001: SR ≥ 10 V/µs for every front-end op-amp.

### 7.2 Candidate devices (datasheet typical values)

| Part | Input | SR | GBW | e\_n at 1 kHz | THD+N at 1 kHz | I\_B | Supply | Use |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [OPA1642](https://www.ti.com/product/de-de/OPA1642) | JFET | 20 V/µs | 11 MHz | 5.1 nV/√Hz | 0.00005 % | 20 pA max | ±2.25 to ±18 V | High-Z stages |
| [OPA1612](https://www.ti.com/product/OPA1612-Q1) | Bipolar | 27 V/µs | 40 MHz | 1.1 nV/√Hz | 0.000015 % | 250 nA max | ±2.25 to ±18 V | Low-Z stages; swing within 0.6 V of rails into 2 kΩ |
| OPA2134 | JFET | 20 V/µs | 8 MHz | 8 nV/√Hz | 0.00008 % | ≈ 5 pA | ±2.5 to ±18 V | CONF Rev. 2.0 Stage 1; acceptable |
| NE5532 | Bipolar | 9 V/µs | 10 MHz | 5 nV/√Hz | — | ≈ 200 nA | ±5 to ±15 V | Below HW-OPA-001 margin |
| TL072 | JFET | 13 V/µs | 3 MHz | ≈ 18 nV/√Hz | ≈ 0.003 % | ≈ 30 pA | ±18 V | DC servo only |

OPA1642 and OPA1612 figures are from TI product pages; their datasheet test conditions (typically G = +1, 3 V RMS, 2 kΩ, 80 kHz bandwidth) must be checked before relying on them. OPA2134, NE5532 and TL072 figures are from memory and **unverified**. IMD is not stated on the product pages and is **OPEN** until measured in circuit.

### 7.3 Stage assignment

| Stage | Source impedance | Part | Reason |
| --- | --- | --- | --- |
| Jack gain stage (×2) | Up to 100 kΩ | OPA1642 | JFET: same reason as Stage 1 |
| Stage 1 Z-buffer | Up to 100 kΩ | OPA1642 (confirmed Rev. 0.5.560), one dual for both channels (Rev. 0.742) | JFET: bias current × 100 kΩ negligible (≤ 20 pA × 101 kΩ ≈ 2 µV); a follower clips at +13.5 V (input common mode ≤ V+ − 3.5 V), 13.6 dB above the 2.83 V peak it carries (Calculations §5.1) |
| Stage 2 preamp | Low (Z-buffer output) | OPA1612 (confirmed Rev. 0.5.565) | Lowest voltage noise; drives the selected EQ input (≥ 600 Ω, HW-EQ-104) or the pad through R\_iso 47 Ω, with feedback taken after it (§4.9) |
| GEQ band-pass filters (20, MFB, Rev. 0.7; op-amp Rev. 0.725) | Slider wiper through the 21–23 kΩ MFB input; 42–46 kΩ in the feedback | OPA1642 (Rev. 0.725) | JFET: the OPA1612's current noise into the 44 kΩ network was 62 % of the graphic EQ's noise power; with OPA1642 12.4 µV(A) flat (SIM, §4.4) |
| GEQ/PEQ summing | ≈ 10 kΩ | OPA1612 | Low noise, high loop gain; graphic EQ: one per cascade stage, 10 pF across the 10 kΩ feedback resistor (Rev. 0.725, §4.4); parametric EQ: the five stage summers (10 pF across R\_F) and the re-inverter (22 pF, R\_iso 47 Ω) of each channel (12 sections, Rev. 0.78, §4.5) |
| PEQ SVF summers and integrators (30; Rev. 0.78) | Q network (≈ 1.7–7 kΩ) at the summer's + input; frequency network (≈ 5.6–11 kΩ: R\_i plus the pot divider) at the integrators | OPA1642 | JFET: the OPA1612's current noise (1.7 pA/√Hz) into these networks was a third of the EQ noise power (§4.5) |
| Output buffer | ≤ 12.5 kΩ (volume pot) | OPA1612 | Drives Stage 4's 1 kΩ input and cable via 47 Ω (2.7 mA peak at full level; the OPA1612 is characterised down to 600 Ω) |
| DC servo (Stage 4, §8) | 2.2 MΩ | OPA2141 (MOD, CR-24; was OPA134 / TL071) | Outside the forward path; the output offset equals the op-amp's own Vos: ≤ 3.5 mV at the OPA141's datasheet maximum (REQ-08); one dual for both channels |

### 7.4 Open evaluation items

| Parameter | Status |
| --- | --- |
| Output swing and current into each load (incl. volume pot at minimum) | Verify by simulation |
| Common-mode range and JFET phase-reversal margin near the negative rail | OPEN |
| Stability of the graphic-EQ summing loop (band filters inside a feedback loop, depending on the structure) and of the parametric-EQ SVFs with layout parasitics | OPEN — SPICE + bench |
| System noise budget for 40 EQ sections | Target set: ≤ 17 µV(A) at the EQ output (§4.8, HW-SYS-002); verify by SPICE noise analysis |
| Front-end THD/IMD target | Target set: ≤ 0.002 % (HW-FE-001/002) |
| Channel matching | Dual packages per stage (HW-OPA-003); pot tracking dominates |

## 8. Power amplifier (Stage 4)

Stage 4 keeps the topology of Rev. 2.0 §4 (CONF): Lin topology with a differential input pair, current-mirror active load, cascoded VAS, emitter-follower drivers on the PCB and IRFP240/IRFP9240 source followers, ±28 V rails, Zobel and Thiele networks and 0.33 Ω / 5 W source resistors. CR-18 lowers the rated power and sets the idle current to 450 mA per channel; CR-19 raises the closed-loop gain to 26 dB (×20). The Rev. 2.0 protection parts (gate Zeners, speaker-protection IC and relay, 80 °C switch, rail fuses) were removed in Rev. 0.4 (CR-22); Stage 4's protections are redesigned from zero (Hardware Requirements §4.13), apart from the 65 °C cut-off of §8.1.

**Status.** The circuit values below are complete. They were set and checked in three ngspice simulation rounds with manufacturer models (Stage 4 Simulation Reports, Rounds 1–3, `docs/simulation-reports/`; CR-23, CR-24): every Stage 4 limit of Hardware Requirements §4.9 is met in simulation with margin. Simulation is design evidence, not verification; the bench tests of Hardware Requirements §6.3 (experiment 3) remain.

| Block | Specification | Req. |
| --- | --- | --- |
| Supply | ±V\_PA = ±28 V from the SMPS (§9). The small-signal stages (input pair and tail, mirror, VAS and its current source, both diode strings) run from the rails through a 22 Ω + 100 µF RC filter per rail (Rev. 2.0, kept; ≈ 12 mA, 0.24 V drop); drivers and MOSFETs run from the main rails. With the filter, rail-to-speaker rejection at 20 kHz is −94 dB (+V\_PA) and −76 dB (−V\_PA); without it −V\_PA gives only −30 dB | HW-PA-001 |
| Input (MOD, CR-24) | **Rin = 1 kΩ** to ground (the output buffer's load; was 3.3 kΩ, HW-PA-004), then the **input filter: 220 Ω + 2.7 nF C0G** into the input-pair base (≈ 222 kHz with the buffer's 47 Ω and Rin). The filter is outside the feedback loop and does not change it; it keeps every input step slower than the amplifier can follow (no square-wave overshoot, against 19 % without it), limits the bandwidth to 219 kHz (≈ 900 kHz without) and stops RF at the input transistor, for 1.3 µV(A) of extra noise. The buffer's 47 Ω and Rin divide the level by 0.955 (−0.40 dB). DC-coupled; the DC servo removes offsets (below) | HW-PA-004, HW-PA-005, REQ-06 |
| Input pair and tail (MOD, CR-23/24) | DMMT5401 matched dual; **R\_E = 100 Ω per side** (DEC-27 resolved); 2 mA tail from a simple 2N5401 current source (330 Ω emitter resistor, base two diodes below the filtered rail on the upper 1N4148W string, shared with the VAS current source); no cascode on the tail (no measurable benefit in simulation) | REQ-07, HW-DIST-001 … 005, HW-SYS-003, DEC-27 |
| Active load (MOD, CR-23) | DMMT5551 matched-dual current mirror, **470 Ω emitter resistors**: lowest noise of the values that fit; ≈ 1 kΩ would saturate the mirror with this VAS (keep ≤ ≈ 500 Ω) | HW-SYS-003 |
| VAS (MOD, CR-24: part assignment) | 2N5551 with 68 Ω emitter resistor and a 2N5551 cascode (base on the lower three-diode string, 1N4148W); load: 2N5401 current source (100 Ω, 6.5 mA) with a 2N5401 cascode (Rev. 2.0 values; TO-92 parts carry the ≈ 0.18 W of the cascodes) | — |
| Compensation (MOD, CR-24) | **Two-pole compensation**: VAS input – 100 pF – junction – 100 pF – Rz 330 Ω – VAS output, with **RTP = 2.2 kΩ** from the junction to ground; C0G capacitors, ±5 %. Replaces the Rev. 2.0 single Miller capacitor (47 pF), with which no tested setting met HW-DIST-002 at 20 kHz. Simulated: phase margin 59.7°, gain margin 27.0 dB, crossover 1.15 MHz; 58.4–60.6° and 24.4–28.1 dB over ±5 % parts, Clead 0–2.2 pF, a 35 °C room, 4 Ω and open loads, mismatched duals and the input filter off; not conditionally stable (phase ≥ −166° below crossover, where the loop gain is still ≥ 45 dB) | REQ-06, HW-DIST-002 … 005, DEC-27 |
| Feedback and gain (MOD, CR-24) | **Rf = 1 kΩ** (metal film, ≥ 0.6 W: ≈ 0.2 W near clipping) ∥ **Clead = 3.3 pF** (C0G), **Ri = 52.3 Ω** (E96, 1 %): gain 20.12 (26.07 dB). Rf equals Rin, so both input bases see the same DC resistance, and both are low for thermal noise (7.9 µV(A) against 8.5 µV(A) at 3.3 kΩ and 13 µV(A) at 22 kΩ). With the 0.40 dB of the input divider, 10 W / 8 Ω needs ≈ 0.47 V RMS at the output buffer (25.72 dB from the buffer input) | HW-GAIN-003 |
| DC handling (MOD, CR-23/24) | **ESP non-inverting DC servo**: output → 2.2 MΩ / 100 nF low-pass → integrator (2.2 MΩ to ground, 100 nF feedback) → **10 kΩ** (10 × Rf) into the feedback node. **Servo op-amp: OPA2141** (one dual for both channels, HW-OPA-003). Output offset = the op-amp's Vos: ≤ 3.5 mV at its datasheet maximum. The servo nulls up to ≈ 65 mV of DC arriving from the front end, which keeps it within ±50 mV (HW-PA-005). Coupling capacitors rejected (7–163 mV of offset in simulation); the Rev. 2.0 servo (inverting integrator into the inverting input) has a polarity error and is not used; input protection: the 2.2 MΩ input resistor R129 limits the current into the OPA2141's input clamp diodes to ≈ 5 µA when the output sits at a rail, against the 10 mA the datasheet allows, also with ±17 V off; no added parts (Rev. 0.5.556, Calculations §12.8) | REQ-08, REQ-05, HW-PA-005, DEC-29 |
| Bias | Two-part bias network: BD139 multiplier on the MOSFET body (×5.4, thermal tracking, fine trimmer) in series with a TLA431 shunt reference (temperature-flat, coarse trimmer); both trimmers fail-safe, set after 30 min at idle (§8.1) | HW-THM-006, DEC-25 |
| Drivers (MOD, CR-23/24) | **TTC004B / TTA004B** on the PCB (not on the heatsink); **R10 = 2.2 kΩ** between their emitters (Rev. 2.0: 470 Ω): ≈ 4.0 mA standing current, 0.094 W each (6 % of the 1.5 W free-air rating, ≈ 8 °C self-heating), ≤ 4.4 mA even at 20 kHz into 4 Ω, ten times the MOSFET gate current needed. Stability, slew rate and distortion do not depend on R10 between 470 Ω and 3.3 kΩ; what changes is the drivers' heat, which the bias network cannot follow from a cold start: the idle current after a cold start is 425 mA at 2.2 kΩ, 416 mA at 1.5 kΩ and below the 405 mA limit under 1.5 kΩ (344 mA at 470 Ω) | HW-THM-006, REQ-06, DEC-28 |
| Output stage | IRFP240 / IRFP9240 (Rev. 2.0), 220 Ω gate stoppers, 0.33 Ω / 5 W non-inductive source resistors; gate–source clamps, two back-to-back 12 V Zeners per MOSFET (Rev. 0.5.557, below) | REQ-02 … REQ-04, HW-PROT-010 |
| Output networks (MOD, CR-24) | Zobel 10 Ω / 2 W + 100 nF / 100 V film to ground (Rev. 2.0). Thiele: 1.5 µH ∥ **4.7 Ω / 5 W** (Rev. 2.0: 10 Ω): with 10 Ω a capacitive load (open ∥ 2.2 µF) still rings ±425 mV 100–150 µs after a step; 4.7 Ω cuts that to ±28 mV, keeps ≥ 59° of phase margin into every load and does not change distortion | REQ-07 |
| Thermal | Shared heatsink for both channels; 65 °C normally-closed thermostat in the main converter's enable line switches off ±V\_PA, automatic restart; on a trip the speakers follow the rail monitor and the MCU reads "waiting" (§8.1, §8.2) | HW-PA-003, HW-THM-001 … 006, DEC-26 |
| Speaker protection (NEW, CR-25) | Discrete detector and hybrid relay + MOSFET switch per channel: 3 s power-on delay from both rails ≥ 26.5 V (nominal 27 V), DC detection at ±1.5 V (latched), disconnection below 24 V, status to the MCU (§8.2) | HW-PROT-001 … 007 |
| Operating point | Rated output 12.6 V peak for 10 W / 8 Ω (1.6 A) and 20 W / 4 Ω (3.2 A); Iq = 450 mA per channel gives Class A to ≈ 3.2 W / 8 Ω and ≈ 25 W idle dissipation per channel. Simulated clipping (ideal ±28 V rails): 1 % THD at 21.3 V peak / 28.4 W into 8 Ω, 4.5 dB above 10 W; into 4 Ω 0.91 % THD at 20.0 V peak / 50.2 W, ≈ 4.0 dB above 20 W (RISK-06) | REQ-02 … REQ-04, DEC-04 |
| Performance (simulated, Stage 4 Simulation Report, Round 3, §10) | THD 0.00005 % (1 kHz) and 0.0032 % (20 kHz) at 10 W / 8 Ω; 0.00007 % at 20 W / 4 Ω; SMPTE IMD 0.0004 %; CCIF 0.00001 %; noise of the output buffer + Stage 4 7.9 µV(A); slew rate +43 / −59 V/µs with the input filter bypassed, +36 / −39 V/µs with it; −3 dB at 0.0725 Hz and 219 kHz (8 Ω), 182 kHz (4 Ω), no peaking. Measured at the speaker terminals per Hardware Requirements §4.9 | REQ-05 … REQ-07, REQ-11, HW-DIST-001 … 005, HW-SYS-003 |

Findings carried from the requirements review: F-04 is closed by the restated REQ-05 (servo low corner 0.0725 Hz); F-05 (4 Ω headroom) and F-06 (idle current) are closed by CR-18 and DEC-04, and the 4 Ω headroom is confirmed in simulation (RISK-06).

### 8.1 Thermal design and bias network (HW-THM, CR-21)

All derivations, inputs and assumptions are in Hardware Design Calculations §8 (thermal) and §9 (bias network); the bias values were set by simulation (Stage 4 Simulation Reports, Rounds 1–3). Datasheets used: IRFP240 and IRFP9240 (Vishay), BD139 (onsemi), TLA431 (TI), TTC004B / TTA004B (Toshiba), in `docs/datasheets/`.

**Heat sources.** With 450 mA idle on ±28 V, idle is the hottest steady condition into 8 Ω:

| Condition (per channel) | Stage 4 dissipation | Per MOSFET |
| --- | --- | --- |
| Idle | 25.2 W | 12.6 W |
| 10 W into 8 Ω, continuous sine | 22.9 W | 11.4 W |
| 20 W into 4 Ω, continuous sine | 38.7 W | 19.3 W |
| Worst case: 4 Ω sine at ≈ 38 W output (inside the headroom) | 41.4 W | 20.7 W |

**Heatsink.** One finned extrusion carries both channels' MOSFETs, each channel's BD139 sensing transistor (clamped to the body of one of its own MOSFETs, §8.1 bias network) and the cut-off thermostat (HW-THM-002). Design point: idle, both channels, 50.4 W, at 35 °C ambient and ≤ 55 °C heatsink (HW-THM-003):

- Required heatsink-to-ambient thermal resistance: **≤ 0.40 °C/W**, natural convection, fins vertical (RISK-12).
- **Selected (Rev. 0.5.559): Fischer Elektronik SK 651, cut to 100 mm** (400 mm wide, 42 mm fins, 11.3 mm base plate, black anodised; `docs/datasheets/`). Mounted with its length vertical, i.e. a 400 mm wide × 100 mm tall panel with vertical fins at the Zone P board edge (for example as part of the rear panel); the chassis must give ≥ ≈ 100 mm of height and free air above and below the fins. **≈ 0.39 °C/W** natural convection: the maker's curve read by eye and corrected with the distributor's 0.45 °C/W for the 75 mm cut (Calculations §8.6). Only ≈ 2–3 % margin, inside the reading error: the heat run on the first prototype decides (RISK-12); fallback: the same profile cut to 150 mm (≈ 0.34 °C/W). The four MOSFETs spread along the 400 mm width, both channels' BD139s on their MOSFETs, the thermostat between the channels.
- **Recommendation (optional, not required; Rev. 0.5.559): provision for a fan.** The design meets HW-THM-003 without a fan, with little margin. A slow fan across the fins would cut the heatsink temperature well below the limit: the distributor lists 0.124 °C/W forced air for the 75 mm cut, at an airflow it does not state. Suggested provision: room and fixing holes for a 120 mm fan at the fins; a 3-pin header (+12 V, `PGND`, tachometer) in Zone P fed from +12 V through its own filter and a fixed dropper; a fan of ≤ 20 dB(A) at 1 m run at a fixed low speed (e.g. a Noctua NF-A12x25-class part at reduced voltage); the tachometer to the MCU for monitoring only. The 65 °C thermostat stays the protection if the fan stops (with the fan stopped the heatsink is back to ≈ 0.39 °C/W, ≈ 55 °C at idle). If a fan is fitted, HW-PSU-014 (≥ 150 mA, worst-case load ≈ 106 mA) must be raised by the fan current, and the fan's current returns to `PGND` at the star point, away from the amplifier's signal returns. Decide after the heat run on the first prototype (RISK-12).
- Mounting: TO-247 tabs are the drains (at ±V\_PA), so each MOSFET and each BD139 sits on an insulating pad; ≈ 0.5 °C/W case-to-heatsink is assumed (the datasheet's 0.24 °C/W applies only to a bare, greased tab).

| Case | Heatsink (35 °C ambient) | Heatsink (25 °C ambient) | Hottest MOSFET junction |
| --- | --- | --- | --- |
| Idle | 55 °C (54.7 °C) | 45 °C | 72 °C |
| 10 W into 8 Ω continuous | 53 °C | 43 °C | — |
| Music into 4 Ω (≈ 1/8 of full power) | 54 °C | 44 °C | — |
| 20 W into 4 Ω continuous sine | 65 °C: inside the 62–68 °C trip band | 55 °C | — |
| At the latest trip, worst device power | 68 °C | — | 96 °C average; ≤ 119 °C at the worst instantaneous point (limit 125 °C, HW-THM-004) |

Continuous full-power sine into 4 Ω is a test-bench condition, not music; the power and distortion tests into 4 Ω are run at a 25 °C lab ambient (Hardware Requirements §4.12).

**Safe operating area.** The datasheets give only pulse lines (10 µs to 10 ms at a 25 °C case) and no DC line, so continuous operation is limited by the thermal rating: P ≤ (150 °C − T\_case) / 0.83 °C/W. The worst instantaneous point is 49 W at V\_DS = 14 V, I\_D = 3.5 A (4 Ω, 14 V output), inside that limit and at low V\_DS.

**Thermal cut-off (HW-THM-005).** A normally-closed bimetal thermostat, 65 °C ± 3 °C, screwed to the heatsink between the two channels, in series with the enable/brown-in input of the main (LLC) converter controller. Above 65 °C it opens, the controller stops, and ±V\_PA falls for both channels: the MOSFETs lose their supply, so the 50 W idle heat stops too. When the heatsink has cooled by the thermostat's reset differential (typically 10–15 °C, part-dependent), the contact closes and the rails restart through the normal soft start. Only the logic-level enable line passes through the thermostat, so a small part suffices. The auxiliary converter keeps running, so the MCU and front end stay powered. **On a trip (confirmed Rev. 0.5.559):** as ±V\_PA falls below ≈ 24 V the rail monitor opens the speaker switch (§8.2), the speakers stay disconnected while the rails are off, and when the rails return they reconnect through the normal power-on delay (≈ 1.7 … 5.4 s after the rails are OK; ±V\_PA restarts ≥ 0.65 s after +12 V, which is already up, HW-PSU-024). The MCU reads "waiting" on the status lines (`SPK_OFF` high, no fault), as at power-up; no separate over-temperature line. With the selected heatsink a trip needs long hard drive in a warm room (continuous sine into 4 Ω at 35 °C); at idle the heatsink stays ≈ 7 °C below the earliest trip (62 °C).

**Bias network (HW-THM-006, MOD CR-24).** The bias voltage between the two driver bases is split in two parts with separate jobs:

```
 VAS current source (6.5 mA, top driver base)
        │
        ├── R1 = 4.3 kΩ ──┐                      BD139 on a MOSFET body: thermal tracking, fine trim
     BD139 C           BD139 B
        │                 │
     BD139 E ── R2 = 910 Ω + 200 Ω trimmer (rheostat, wiper tied to one end)
        │
        ├────────┬─────── TLA431 cathode
        │     Ra = 10 kΩ                         TLA431 on the PCB: temperature-flat, coarse setting
        │       REF
        │     Rb = 3.3 kΩ + 10 kΩ coarse trimmer (rheostat, wiper tied to one end)
        │        │
        └────────┴─────── TLA431 anode
        │
 VAS output (bottom driver base)
```

V\_bias ≈ 10 V (simulated, typical parts) = V\_T (BD139 multiplier, ≈ 3.5 V, ≈ −10.7 mV/°C: tracks the MOSFETs and the drivers) + V\_flat (TLA431, ≈ 6.5 V, temperature-flat, set once per MOSFET pair with the coarse trimmer).

| Part | Values (VAS current 6.5 mA) | Function |
| --- | --- | --- |
| BD139 multiplier, clamped to the plastic body of its channel's IRFP240 (Rev. 2.0 position) | R1 (base–collector) = **4.3 kΩ**; R2 (base–emitter) = 910 Ω fixed + 200 Ω 25-turn trimmer wired as a rheostat; divider current ≈ 0.65 mA | Multiplication ×4.87 … ×5.73 (×5.4 typical after trim), V\_T = 3.2 … 3.7 V, −9.7 … −11.5 mV/°C |
| TLA431 shunt reference, I temperature grade (−40 … +85 °C), on the PCB, in series under the multiplier | Ra (cathode–REF) = 10 kΩ; Rb (REF–anode) = 3.3 kΩ fixed + 10 kΩ 25-turn cermet trimmer wired as a rheostat (MOD, Rev. 0.5.52; was select-on-test), Rb = 3.3 … 13.3 kΩ, V\_flat = 10.06 … 4.37 V typ; ≈ 6.1 mA cathode current, ≈ 40 mW | Coarse setting: covers the MOSFETs' gate-threshold spread (V\_bias 7.9 … 13.6 V against the 8.6 … 12.6 V needed) and the TLA431's ±1 % tolerance; a typical pair needs ≈ 2.9 kΩ on the trimmer (Rb 6.2 kΩ, 6.52 V), about mid-travel |
| R10 between the driver emitters | 2.2 kΩ (was 470 Ω) | Sets the drivers' standing current (≈ 4.0 mA) and cuts their self-heating to ≈ 8 °C |
| Capacitor across the bias network | **None fitted.** The TLA431 is stable with any capacitive load (datasheet), so one could be added later; the simulations need none | — |

- **Sensor on the MOSFET body, n ≈ 5.4 (MOD from the Rev. 0.3 ×4 heatsink sensor).** The Rev. 0.3 network tracked the heatsink but not the junction's rise above it or the drivers' warm-up, and settled at 600–770 mA when hot (simulation rounds 1 and 2). With the BD139 on the MOSFET body, R10 = 2.2 kΩ and R1 = 4.3 kΩ, the simulated idle current stays at 442 … 468 mA from a 0 °C to a 35 °C room, and 425 mA at a cold start (Stage 4 Simulation Report, Round 3, §10.7). Higher multiplications (R1 4.7–5.6 kΩ) reach 496–525 mA in a 0 °C room. A hand estimate (every part following the room temperature) gives n ≈ 6 (Calculations §9.4); the simulation, which includes the VAS current-source and reference drift and each model's own coefficients, places the optimum at ≈ 5.4, which the bench heat run confirms or corrects.
- **Why a TL431-class reference, not a resistor (DEC-25):** the VAS current source drifts ≈ −0.31 %/°C; through a resistor that would remove ≈ 240 mA over a 20 °C chassis rise. The TLA431 holds V\_flat ≈ 2.495 V × (1 + Ra/Rb) independently of the current through it (0.2 Ω typ dynamic impedance). The TLA431 replaces the generic TL431 of Rev. 0.3.5: same pinout and function, an industrial grade, 0.2 mA minimum current, and stability with any capacitive load.
- **Trim, two trimmers (MOD, Rev. 0.5.52):** the **coarse** trimmer in Rb sets the TLA431 part once per MOSFET pair (≈ 130 mA of idle current per turn at the typical setting, 28 … 458 mA per turn over its travel), so no resistor is soldered per pair. The **fine** trimmer in R2 gives ≈ 0.56 V over its whole travel, ≈ ±140 mA, ≈ 11 mA per turn. The coarse adjustment stays in the temperature-flat part on purpose: the multiplier keeps n ≈ 5.4 whatever the pair. A larger fine trimmer covering the whole spread would move n from ≈ 2.3 to ≈ 8.4 and its drift from −4.6 to −16.9 mV/°C, ≈ ±75 mA over a 25 °C room change, beyond HW-THM-006 (Calculations §9.4).
- **Fail-safe:** both trimmers are rheostats with their wipers tied to one end. A lost wiper sends R2 or Rb to its maximum, and in both cases the bias goes **down**. An open Rb resistor or trimmer track also lowers the bias (the TLA431 falls to 2.5 V). An open Ra or TLA431 raises the bias, as an open element in any bias network does; these are fixed parts. Such a fault (also an open BD139 or R116, or RV102 at zero with R119 shorted) leaves the bias string open: the output is driven to ≈ +20 V DC and the lower MOSFET dissipates ≈ 145–175 W in its current limit (simulated). The bias fail-safe (CR-31, §8.2, Rev. 0.5.558) detects the continuous limiting and switches the main converter off within ≤ 100 ms.
- **Drivers on the PCB:** their V\_BE follows the chassis air and their own 0.094 W, and is tracked only through the multiplication chosen above; it is part of the heat run. R10 sets how far they warm up: below 1.5 kΩ the cold-start idle current falls under 405 mA (Round 3, §9).

**Bias set-up procedure (first power-up of each channel).** The final trim is made warm, because the requirements' measurements are made after 30 min at idle (Hardware Requirements §4.9). A cold trim (every part at 25 °C) leaves the idle current 22 mA high at equilibrium in a 25 °C room and 42 mA high (492 mA, 3 mA inside the limit) in a 0 °C room; the warm trim centres the operating range on 450 mA (simulation, Round 3, §10.7).

1. Coarse trimmer at maximum resistance and fine trimmer at mid-travel: minimum bias (V\_bias ≤ 8.1 V, below any pair's need, so no idle current flows). Power-amp rails from a current-limited bench supply or through series resistors. **No speaker connected** to J101 / J201, so the whole idle current flows through both source resistors. Multimeter on its DC millivolt range between the test vias TP101 and TP102 (TP201 / TP202 for the right channel).
2. Raise the idle current with the coarse trimmer to ≈ 450 mA (≈ 297 mV between the test vias, across both 0.33 Ω source resistors).
3. Set 450 mA exactly with the fine trimmer: 297 mV.
4. Close the case, idle both channels for 30 min in a room near 25 °C, then re-trim to 450 mA (297 mV) with the fine trimmer. If it reaches an end of its travel, re-centre it and correct with the coarse trimmer.
5. Check: 405–495 mA (267–327 mV) after a cold start and at equilibrium (HW-THM-006).

**Idle-current test vias (Rev. 0.5.557).** Per channel two large plated vias, sized to take a multimeter probe tip without slipping onto a neighbour, placed next to the bias trimmers: **TP101 on `SRC_HI_x`** and **TP102 on `SRC_LO_x`** (TP201 / TP202 for the right channel). They read the idle current across both source resistors in series (R123 + R124 = 0.66 Ω): **297 mV = 450 mA**, 267 … 327 mV = 405 … 495 mA (HW-THM-006), with no speaker connected so the whole idle current flows through both. Layout: each via is reached by a thin **Kelvin sense trace** that leaves the resistor's MOSFET-side pad itself (R123 pin 1, R124 pin 1), not the high-current trace from the MOSFET; the two sense traces carry no current and run side by side. R123 and R124 sit side by side, and the output-node joint between their other pads (pin 2), which carries the idle current and lies inside the reading, is short and wide: ≤ 1 square of copper (≈ 0.5 mΩ, < 0.1 % of the reading; 2 cm of 2 mm trace would add ≈ 0.8 %; Calculations §9.6). No series resistors and no amplifier: the vias are probe-safe by their size, and nothing extra is attached permanently to the output stage.

**Gate–source clamps (CR-29, HW-PROT-010; Rev. 0.5.557).** Each output MOSFET gets two **EVVOSEMI SMBJ5349B** Zener diodes (12 V ±5 %, 5 W, SMB) in series, back to back (anodes joined), from its gate pin to its source pin: D110 / D111 on Q111 (`GATE_HI_x` → `ZG_HI_x` ← `SRC_HI_x`), D112 / D113 on Q112 (`GATE_LO_x` → `ZG_LO_x` ← `SRC_LO_x`); D210 … D213 on the right channel. Either polarity is clamped at V\_Z + V\_F: from ≈ 11.7 V (never reached in use: V\_GS ≤ 6.9 V with the limiter, ≤ 9.2 V in an unlimited 50 A short) to ≈ 14.2 V at the ≈ 80 mA a fault can push through the 220 Ω gate stopper, inside the ±16 V of HW-PROT-010 (Calculations §13.10). Mount them at the MOSFET pins, after the gate stopper (the source connection on the MOSFET's source pin, not after the 0.33 Ω resistor), on **enlarged pads**: in that fault the blocking Zener dissipates ≈ 1.05 W continuously, and the recommended footprint (90 °C/W) gives only ≈ 1.0 W at 60 °C; ≤ 82 °C/W is needed. They are a backup: with the current limiter (CR-27, above) V\_GS stays within ±7 V. Their capacitance is not given by the datasheet; it is **assumed not to affect stability** (decided Nov 14, 2026); measure a sample (LCR meter, 0 V and ≈ 5 V) and check the square-wave response with the clamps fitted on the bench. In the same fault the gate stoppers R121 / R122 dissipate ≈ 1 W (≈ 66 mA at the 28.5 V rail): they are rated **1 W** (metal film, non-inductive, 2512 or MELF 0207; Rev. 0.5.557, Calculations §14.7) and carry it until the converter's over-current shutdown or the rail fuses act.

**Rail fuses (CR-30; Rev. 0.5.557).** **F301** in +V\_PA and **F302** in −V\_PA, one per rail and shared by both channels, at the ±V\_PA entry of Zone P before the split to the channels: 5 × 20 mm cartridge, **time-lag T 12.5 A**, in PCB clips or a PCB fuse holder rated ≥ 15 A, replaceable; DC rating ≥ 32 V DC. Part not selected: a typical inexpensive IEC 60127-2 time-lag fuse is assumed (Calculations §14.10). They are the **backup**: the main protection against a rail over-current is the main converter's latched shutdown (HW-PSU-022, power-supply stage); the Stage 4 current limiter and latched disconnect handle ordinary output shorts. Rated above the 10 A × 10 ms peaks of HW-PSU-001, they never open in use. New nets: `+VPA_IN` / `-VPA_IN` from the power-supply connector (PT-3) to the fuses.

**Local supply decoupling (Rev. 0.5.559).** The simulations used ideal rails; on the board ±V\_PA arrives by cable from the power-supply PCB (≈ 0.5–1 µH, Assumption), so each output stage gets its own decoupling (left designators; right channel 2xx):

| Ref | Part | Connected | Job |
| --- | --- | --- | --- |
| C115 / C116 | 1000 µF ±20 %, 50 V, 105 °C, low-ESR electrolytic (≥ 2 A ripple at 100 kHz) | `+VPA` → `PGND` / `PGND` → `-VPA`, within ≈ 20–30 mm of the MOSFET drain pins | Supplies the fast part of the 10 A peaks locally, instead of through the cable |
| C117 / C118 | 100 nF X7R, 100 V, 1206 | `+VPA` → `PGND` / `PGND` → `-VPA`, directly at the MOSFET drain pins and the driver collectors | High-frequency bypass: stability, RF |
| C119 / C121 | 10 µF X7R, 25 V, 1206 | `PNP_BASE_x` → `+VPA_F_x` (across D101–D102) / `NPN_CASC_x` → `-VPA_F_x` (across D104–D106) | Keeps supply and switching noise off the bases of the tail source, the VAS active load and the VAS cascode |
| C120 / C122 | 100 nF C0G, 50 V, 1206 | in parallel with C119 / C121, at the transistor bases | RF bypass of the same nodes |

- **Layout:** C115 … C118 return to `PGND` by a short, wide path beside the Zobel and the speaker-minus return, never through `SGND`; the loop rail → MOSFET → speaker → `PGND` → capacitor stays small on the two-layer board. C119 … C122 sit at the bases they serve, their rail side on the filtered rail (`±VPA_F_x`), not on `SGND`.
- **Interactions:** the cable inductance resonates with the 1000 µF at ≈ 5 kHz, damped only by the capacitor ESR and the cable resistance (Q ≈ 0.7, estimate): to check with the power-supply stage's output filter (§9.3). At power-up the fuses and the soft start (≥ 20 ms) also charge 2 × 1000 µF per rail; the string capacitors charge in ≈ 5 ms. **Not simulated:** bench check of stability and ripple with the real supply.


**Output current limiter (CR-27, HW-PROT-008; Rev. 0.5.555).** One V-I (SOA) limiter per output MOSFET; values and derivations in Calculations §13.9 (from the limiter simulations of Nov 12–14, 2026). Per channel (left designators; right channel 2xx):

| Ref | Part | Connected | Job |
| --- | --- | --- | --- |
| Q117 / Q118 | 2N5551 (upper) / 2N5401 (lower), TO-92 | emitter on `OUT_x`, base on `LIM_B_HI_x` / `LIM_B_LO_x`, collector on `LIM_C_HI_x` / `LIM_C_LO_x` | Limiter transistors: when they conduct they steal the driver's drive |
| R139 / R142 (Ra) | 3.3 kΩ 1 % | `SRC_HI_x` / `SRC_LO_x` → base | Brings in the current signal (0.33 Ω source resistor) |
| R140 / R143 (Rb) | 1.1 kΩ 1 % | base → `OUT_x` | Sets the current limit |
| R141 / R144 (Rv) | 82 kΩ 1 % | `+VPA` / `-VPA` → base | Adds the voltage across the MOSFET: the SOA slope |
| C111 / C113 (Cb) | 1 nF C0G | base → `OUT_x` | Ignores fast spikes |
| C112 / C114 (Ccb) | **220 pF C0G, ≥ 100 V** | collector → base | **Removes the limit cycle** the limiter showed in simulation (0.6 MHz, 16–17 A first peaks); the limiter loop crosses over at ≈ 7 kHz with ≈ 92° of phase margin |
| D114 / D115 | 1N4148W, SOD-123 | `BIAS_TOP_x` → `LIM_D_HI_x` / `LIM_D_LO_x` → `VAS_OUT_x` | One-way path for the stolen drive (upper: from the driver input; lower: into the VAS output) |
| U103 LEDs | Lite-On LTV-827S (dual optocoupler), LED 1 / LED 2 | in series in the collector paths: `LIM_D_HI_x` → `LIM_C_HI_x` (upper), `LIM_C_LO_x` → `LIM_D_LO_x` (lower) | Signal "limiter acting" to the short-circuit disconnect (§8.2) |
| R145 / R146 | 1 kΩ 1 % | across each LED | Threshold: below ≈ 1 mA the current bypasses the LED (normal-use pulses ≤ 0.71 mA stay dark); also holds the LED's reverse voltage near 0 V |

- **Limit (25 °C, simulation):** upper 6.66 / 5.03 / 3.40 A and lower 6.97 / 5.34 / 3.71 A at 14 / 28 / 42 V across the MOSFET (≈ 8.6 A − 0.12 A per volt); ≈ 0.45 A lower at 50 °C. It never acts on rated program and lets 4 Ω, 3.2 Ω and 4 Ω at ±45° reach clipping (margin ≥ 0.8 A at 50 °C); at clipping it changes the output by ≤ 16 mV into 4 Ω and ≤ 0.14 V into 3.2 Ω, at the rated level ≤ 0.2 mV.
- **In a short (simulation, 1 kHz and 20 Hz, up to hard clipping):** peak ≤ 6.2 A, ≈ 68–72 W average per MOSFET (≈ 270 W without the limiter), ≤ 3.6 J per 20 Hz half-cycle, V\_GS within −5 … +6.9 V. That is safe for the first moments only; the disconnect of §8.2 must act within ≤ 100 ms (HW-PROT-008), so the junction stays ≈ 125–140 °C (estimate).
- **Side effect of Ccb:** when the amplifier recovers from clipping the lower limiter conducts for ≈ 2 µs per cycle (≈ 3.6 mA); it only shows at the clipping level.
- **Layout:** each limiter next to its driver; R139 / R142 taken from the MOSFET-side pad of the source resistor; the LED side of U103 at output potential (keep it clear of the +12 V / PGND logic, as an isolation barrier).

**Output clamp diodes (Rev. 0.5.556).** Two ultrafast rectifiers per channel at the output node, next to the MOSFETs: **D116** from `OUT_x` (anode) to `+VPA` (cathode) and **D117** from `-VPA` (anode) to `OUT_x` (cathode); right channel D216 / D217. Part: **XINNUO MURS320** (200 V, 3 A, t\_rr ≤ 35 ns, V\_F ≤ 0.95 V at 3 A, I\_FSM 110 A, 25 pF, SMC). If anything drives the output beyond a rail (stored speaker energy, a cone pushed, an external voltage), they return the current to the rail at ≈ 1 V past it. Without them the path is the MOSFETs' body diodes in series with the 0.33 Ω source resistors: ≈ 4.5 V past +V\_PA and ≈ 7 V past −V\_PA at 9 A (IRFP9240 body diode V\_SD ≤ 5.0 V at 12 A), enough to make the speaker-side TVSs (33–37 V) conduct. In use they are reverse-biased (≤ 56 V across them) and leak ≪ 1 µA (Calculations §14.9).

### 8.2 Stage 4 speaker protection (CR-25)

Every Stage 4 output reaches its speaker terminal through a protection switch commanded by a discrete detector (HW-PROT-001 … 007). The protection is hardware-only (FW-SCOPE-004); the MCU only reads its status. Derivations in Hardware Design Calculations §13.

```
 Stage 4 output ─ Zobel / Thiele ─┬─[ MOSFET switch ]─[ relay, 2 contacts in series ]─── speaker terminal (+)
                                  │      (EN_SW)             (EN_RLY)
                                  │
                                  └─ 698 kΩ ─┬─ window comparator ±1.5 V ─┐
                                   level shift, 3.3 µF film                ├─ detector logic ─ EN_SW, EN_RLY
 +V_PA, −V_PA ─ dividers ─ comparators 27 V (connect) / 24 V (disconnect) ─┤        │   (RAILS_OK)
 +12 V ─ divider ─ comparator 10.9 V (connect) / 10.4 V (disconnect) ──────┘        │
                                                                           SPK_OFF, SPK_FAULT_L, SPK_FAULT_R → MCU
```

**Switch (per channel).** A hybrid: a DPDT relay with both contacts in series (double gap) and a MOSFET switch (two N-MOSFETs source to source, photovoltaic gate driver, active gate discharge) in series with it, between the Thiele network and the speaker terminal. The relay gives galvanic isolation when off (HW-PROT-005); the MOSFET switch makes and breaks the current, so the relay always switches with no current and a DC fault is interrupted without arcing. Ordinary silver-alloy relay contacts suffice.

**Build options.** The layout lets the switch be built three ways without redesign:

| Build | Fitted | Bypass link fitted | Detector outputs used |
| --- | --- | --- | --- |
| **Hybrid (specified)** | Relay + MOSFET switch | None | EN\_RLY, EN\_SW |
| Relay only (two contacts in series) | Relay | JP101 / JP201, across the MOSFET-switch footprint | EN\_RLY |
| MOSFET only (no galvanic isolation) | MOSFET switch | JP102 / JP202, across the relay footprint | EN\_SW |

**Switch parts (NEW, Rev. 0.5.54; per channel, designators L / R).** Every part checked against its datasheet in `docs/datasheets/`; figures in Calculations §13.5; pin-by-pin connections in the Stage 4 Connection Table Rev. 0.5.

| Ref (L / R) | Part | Function | Key figures |
| --- | --- | --- | --- |
| Q113, Q114 / Q213, Q214 | TI CSD19531Q5A, SON 5 × 6 mm | MOSFET switch: sources joined, gates joined; Q113's drain on the amplifier side (`SPK_PRE_x`), Q114's on the relay side (`SW_OUT_x`); blocks both polarities when off | 100 V; R\_DS(on) ≤ 7.8 mΩ at V\_GS = 6 V; Q\_g 37 nC |
| U102 / U202 | Vishay VOM1271, SOP-4 | Photovoltaic gate driver with integrated turn-off; its output floats with the sources, so no isolated supply is needed | V\_OC ≥ 7.8 V and I\_SC ≥ 6 µA at I\_F = 10 mA |
| R132 / R232 | 10 MΩ | Gate–source resistor: holds the switch off when the driver is dark | 0.8 µA at 8.4 V |
| R133 / R233 | 1 kΩ 1 %, 0.5 W | Driver LED current from +12 V, ≈ 10.6 mA | — |
| Q115 / Q215 | 2N7002, SOT-23 | Switches the driver LED; gate on `EN_SW` | 60 V, 115 mA |
| R134 / R234 | 100 kΩ | Pull-down on `EN_SW`: an unpowered detector leaves the MOSFET switch open (HW-PROT-006) | — |
| K101 / K201 | Omron G2RL-2-DC12 | Relay, 12 V coil; both contacts in series (COM 1 → NO 1 → COM 2 → NO 2), NC contacts unused | 33.3 mA, 400 mW; 8 A carry at 70 °C; ≤ 100 mΩ per contact |
| Q116 / Q216 | 2N7002, SOT-23 | Switches the relay coil; gate on `EN_RLY` | — |
| R135 / R235 | 100 kΩ | Pull-down on `EN_RLY` (HW-PROT-006) | — |
| D107 / D207 | 1N4148, SOD-723 | Coil flyback diode (the relay opens with no current, so its slower release does not matter) | 80 V, 100 mA |
| D108 / D208 | Vishay SMBJ30CA, SMB, bidirectional | TVS from `SW_OUT_x` to `PGND`: when the MOSFETs break a fault current, the speaker's inductance drives the switch output negative or positive; the TVS gives that current a path and holds the MOSFETs at ≤ 77 V (80 % rule, Calculations §13.5) | V\_WM 30 V, V\_C 48.4 V at 12.4 A, 600 W (10/1000 µs) |
| D109 / D209 | Littelfuse SZ1SMB30CAT3G, SMB, bidirectional (Rev. 0.5.556) | TVS from `SPK_x` to `PGND` at the speaker terminal block J101 / J201: clamps electrostatic discharges at the terminals whether the relay is open or closed (HW-PROT-009, CR-28), since D108 sits behind the relay contacts. Mount it next to the terminal block, with short, wide traces to both pins. It joins the + terminal only to the − terminal (`PGND`), so the terminals stay isolated from the amplifier while the relay is open (HW-PROT-005) | V\_WM 30 V; V\_BR 33.3–36.8 V; V\_C 48.4 V at 12.4 A; 600 W (10/1000 µs); IEC 61000-4-2 30 kV contact / 30 kV air |
| JP101, JP102 / JP201, JP202 | Wire links, ≥ 1 mm², not fitted | Build-option bypasses (table above) | — |

- **Enable inputs:** `EN_SW` and `EN_RLY` come from the timing and latch logic (block 4): active high, 0 / 12 V, shared by both channels.
- **Supply:** +12 V protection line (Power Tree N3); every return of the switch (coil, LED, TVS) is `PGND`.
- **Turn-off time:** the VOM1271 datasheet gives 65 µs typical into 200 pF; the two gates present ≈ 6 nF, so the < 1 ms disconnection (HW-PROT-005 order) is a **bench check**. If it is too slow, a discrete gate-discharge transistor is added.

**Detector and timing.**

| Function | Specification | Req. |
| --- | --- | --- |
| Power-on delay (MOD, Rev. 0.5.554) | Starts when `RAILS_OK` goes high (both ±V\_PA ≥ 26.5 V; nominal threshold 27 V); after **3 s nominal (1.7–5.3 s)** the relay closes, the MOSFET switch turns on **≈ 50 ms (32–92 ms)** later, but never before the DC latches are armed (row "DC-latch arming"). The speakers connect **1.74–5.40 s after the rails are OK**, in every order in which +12 V and the rails come up; typically ≈ 3.1 s after +12 V | HW-PROT-001 |
| DC detection (MOD, Rev. 0.5.554) | Per channel: single-pole low-pass on the amplifier side of the switch, level-shifted into the +12 V range, with offset and thresholds from a 7.49 V reference so that +12 V changes do not move them down to +12 V = 8.9 V (parts below), **τ = 0.381 s** (corner 0.42 Hz), then a window comparator at **±1.5 V** (1.39–1.60 V worst case; TLA431A reference, Rev. 0.821). A single full-swing 20 Hz half-wave of program reaches 0.86 V (43 % margin, 35 % worst case); a steady 20 Hz tone 0.44 V (70 %). A ±28 V fault trips in 21 ms (≤ 23.6 ms worst case), a 3 V fault in ≈ 0.26 s. Load on the amplifier ≤ 38 µA | HW-PROT-002 |
| Rail monitoring (MOD, Rev. 0.5.554, Rev. 0.821) | Both rails, one circuit for both channels: connect at **27.0 V** nominal (**26.39–27.61 V** worst case: **outside** 26.5 V and the rails' 27.5 V low end by up to 0.11 V at each end, known limitation below), disconnect at **≈ 24 V** (23.1–24.8 V), by hysteresis; output `RAILS_OK` high only while both rails **and +12 V** are OK, to the timing and latch logic (block 4). TLA431A reference (1 %; the 0.5 % B grade is not obtainable, Rev. 0.821), **0.1 % divider resistors**. Covers mains loss, the 65 °C cut-off, a converter fault and the loss of one rail | HW-PROT-001, HW-PROT-003, HW-PSU-021 |
| Disconnection order | MOSFET switch off in **< 1 ms** (≈ 0.4 ms), relay open **≈ 30 ms** later (27–71 ms) | HW-PROT-005 |
| +12 V watch (NEW, Rev. 0.5.554) | Third comparator of the rail monitor: +12 V below **10.4 V** (10.18–10.61 V) pulls `RAILS_OK` low, so the speakers disconnect in the order above while the logic still runs; above **10.9 V** (10.65–11.11 V) they reconnect through the power-on delay (shorter after a drop-out < ≈ 50 ms, row "After a trip"). Nothing latches. The 220 µF hold-up capacitor C319 keeps +12 V above the relay's 8.4 V must-operate level for ≥ 3.1 ms after the threshold (≈ 1.6 ms needed). A short on +12 V itself is not covered | HW-PROT-005, HW-PROT-006 |
| After a trip | **DC fault:** latched, both channels disconnected, until a full power cycle (the detector's supply goes away); hardware reset only. **Under-voltage** (rails or +12 V): automatic reconnection through the 3 s delay; after a drop-out shorter than ≈ 50 ms the delay is shorter, because the power-on timer has not emptied: ≈ 50 ms (32–92 ms) after a drop-out shorter than 7.5–18.5 ms (the relay stays closed, only the MOSFET switch turns off and on), then rising to the full delay (Calculations §13.6; accepted, HW-PROT-003) | HW-PROT-003, HW-PROT-004 |
| DC-latch arming (NEW, Rev. 0.5.55; MOD Rev. 0.5.552, Rev. 0.5.554) | The DC-fault latches are held reset for **1.9–5.3 s after +12 V is up** (the detector needs ≥ 1.23 s to settle and reads as "negative DC" until then), and the MOSFET switch, which connects the speakers, cannot turn on before that, whatever the order in which +12 V and the rails come up (Q301 holds the `EN_SW` timer, Rev. 0.5.554). The power-on delay runs meanwhile, so the relay may close earlier, with no current; if a DC fault is present when arming ends, it opens again 27–71 ms later. No real fault is hidden: once armed, a ±28 V fault trips in ≤ 25 ms | HW-PROT-002, HW-PROT-004 |
| Channels | Detection per channel; any trip disconnects **both** channels | HW-PROT-002 |
| Supply | A **+12 V** line, 12 V ± 5 %, ≥ 150 mA (HW-PSU-014); it may fall with ±V\_PA in any order: whichever falls first, the rail monitor or the +12 V watch opens the MOSFET switch first; at power-up it comes first, ≥ 0.65 s before ±V\_PA starts (HW-PSU-024, Rev. 0.5.558, for the bias fail-safe), and the arming logic would hold the switch off in either order anyway. Relay coils on the same line; normally-open switching, so an unpowered detector leaves the speakers disconnected; ≈ 93 mA, 1.1 W while connected (two 0.4 W G2RL-2 coils, two 10.6 mA driver LEDs, detector), ≈ 106 mA worst case (Calculations §13.4) | HW-PROT-006, HW-PSU-014 |
| Status to the MCU (MOD, Rev. 0.5.553) | Three open-drain lines, pulled up to 3.3 V on the MCU side, each held **low while its condition is good**: **SPK\_OFF** (low = speakers connected, i.e. the MOSFET switch is on; high = disconnected), **SPK\_FAULT\_L**, **SPK\_FAULT\_R** (low = no DC fault latched on that channel; high = fault latched). A broken line, a missing part or an unpowered protection reads high, i.e. as a problem, never as "connected, no fault". Read-only; parts below (block 5) | HW-PROT-007 |

**Known limitation: rail-monitor connect threshold (Rev. 0.821; accepted, not fixed).** With the TLA431A (1 %) the worst-case connect threshold spans **26.39–27.61 V**, 1.22 V wide, wider than the 1.0 V between HW-PROT-001's 26.5 V and the rails' 27.5 V low end (HW-PSU-021, 28 V ± 0.5 V), so no choice of divider fits it (Calculations §13.2). Possible failures:

- **L1, connection slightly early:** a unit may connect with the rails at 26.39 V, up to 0.11 V below HW-PROT-001's 26.5 V (HW-PROT-003's reconnection likewise). No practical effect: the power-on delay still runs, the DC detection is armed and the rails are within 4 % of their low end.
- **L2, no connection at all:** a unit whose threshold lies near the top of its band (up to 27.61 V) with rails near the bottom of theirs (27.5 V) never connects the speakers: the amplifier stays silent while everything else works. Fail-safe (disconnected, no damage), but a functional failure. It needs both tolerances at their unfavourable ends at once (reference, its temperature, the dividers, the comparator offset).
- **Removed** if the power-supply stage sets the rails at 28.2 V ± 0.3 V (HW-PSU-021 follow-up): the lowest rail, 27.9 V, is then 0.29 V above the highest threshold. **Otherwise checked at the bench:** measure each unit's connect threshold (rails raised slowly until `RAILS_OK` goes high) and, if it lies above that unit's rail set point less ≈ 0.2 V, lower it with a select-on-test R307 (+V\_PA, raise it) or R310 (−V\_PA, lower it), ≈ 0.25 V per 1 % (Calculations §13.2).
- The TLA431B would restore 26.53–27.47 V if it becomes obtainable again (same footprint, no other change).

**DC detector parts (NEW, Rev. 0.5.55; MOD Rev. 0.5.554; block 2).** Figures in Calculations §13.1; connections in the Stage 4 Connection Table Rev. 0.7. Designators L / R; shared parts 3xx.

| Ref | Part | Function | Key figures |
| --- | --- | --- | --- |
| R136 / R236 | 698 kΩ 0.1 % | From `SPK_PRE_x` to the detector node `DCD_X_x` | Load on the amplifier ≤ 38 µA |
| R137 / R237 | 162 kΩ 0.1 % | From `VREF_DCD` to `DCD_X_x`: shifts the node to 5.35 V at 0 V output | 13 µA |
| R138 / R238 | 953 kΩ 0.1 % | From `DCD_X_x` to `PGND` | Node 0.63–10.06 V for a ±28.5 V output |
| C110 / C210 | 3.3 µF ±5 % film (PET), 50 V | From `DCD_X_x` to `PGND`: the filter, τ = 0.381 s | ≤ 10 V across it |
| R301, R302, R303 | 39.2 kΩ, 10.2 kΩ, 105 kΩ, 0.1 % | Threshold ladder from `VREF_DCD` to `PGND`: `DCD_HI` = 5.591 V, `DCD_LO` = 5.096 V, shared by both channels; trip points +1.489 / −1.502 V nominal | 49 µA |
| U308 | TI TLA431A (1 %), SOT-23 (MOD Rev. 0.821; was TLA431B) | Detector reference `VREF_DCD` = 7.49 V (7.31–7.67 V worst case), REF on R325 / R326; shared by both channels | 0.26–2.4 mA, ≤ 18 mW; regulates while +12 V ≥ 8.9 V |
| R325, R326 | 10.0 kΩ, 4.99 kΩ, 0.1 % | Sets `VREF_DCD` = 2.49 V × (1 + R325 / R326) | 0.5 mA |
| R304, C306 | 1.8 kΩ 1 %; 100 nF X7R 50 V | Bias from `+12V` and decoupling of `VREF_DCD` (the TLA431 is stable with any capacitive load, DS) | ≤ 15 mW; ≈ 2.5 mA from +12 V |
| U302 | TI TLV1824, SOIC-14 | Quad comparator, open-drain: comparators 1–2 for L, 3–4 for R; each channel's two outputs tied as `DCF_x_N` (low = DC fault), to block 4, which provides the pull-ups | V\_OS ±4 mV, I\_B ≤ 1.2 nA, rail-to-rail input, power-on reset (outputs off during power-up), ≈ 40 µA |
| C305 | 100 nF X7R, 50 V | U302 decoupling | — |

**Rail-monitor parts (NEW, Rev. 0.5.551; MOD Rev. 0.5.554; block 3; shared, on the L sheet).** Figures in Calculations §13.2 and §13.8; connections in the Stage 4 Connection Table Rev. 0.7.

| Ref | Part | Function | Key figures |
| --- | --- | --- | --- |
| U304 | TI TLA431A, SOT-23 (cathode and REF tied; MOD Rev. 0.821, was TLA431B) | 2.49 V reference `VREF_RM` | 1 % at 25 °C; ≤ 17 mV drift (DS); 0.85–1.23 mA |
| R305 | 8.25 kΩ 1 % | Reference bias from `+12V` | — |
| C307 | 100 nF X7R | `VREF_RM` decoupling (TLA431 stable with any capacitive load, DS) | — |
| R306, R307 | 237 kΩ, 24.9 kΩ, 0.1 % | +V\_PA divider to `VPA_P_SNS` | 0.11 mA from the rail |
| R308 | 750 kΩ 0.1 % | + hysteresis, from `RAILS_OK` to `VPA_P_SNS` | — |
| R309, R310 | 12.7 kΩ, 174 kΩ, 0.1 % | −V\_PA divider from `VREF_RM` to `-VPA`, tap `VPA_N_SNS` (0.38–2.32 V) | 0.17 mA from the rail |
| R311, R312 | 35.7 kΩ, 8.87 kΩ, 0.1 % | Compare level `VREF_M` = 0.487 V for the −V\_PA comparator | — |
| R313 | 348 kΩ 0.1 % | − hysteresis, from `RAILS_OK` to `VREF_M` | — |
| R314 | 47.5 kΩ 1 % | `RAILS_OK` pull-up to `+12V` (high ≈ 9.9 V with R329; 10.2 V before Rev. 0.5.554) | — |
| C309, C310 | 10 nF X7R | Noise filters on `VPA_P_SNS` and `VPA_N_SNS` | τ 0.22 / 0.12 ms |
| U303 | TI TLV1824, SOIC-14 (quad, open-drain; TLV1822 dual before Rev. 0.5.554) | Comparator 1: +V\_PA; comparator 2: −V\_PA; comparator 3: +12 V watch; outputs 1–3 tied as `RAILS_OK`; comparator 4 unused (IN4+ on `VREF_RM`, IN4− and OUT4 on `PGND`, DS) | Same part as U302 |
| C308 | 100 nF X7R | U303 decoupling | — |
| R327, R328 | 53.6 kΩ, 16.2 kΩ, 0.1 % | +12 V watch divider, tap `V12_SNS` | 0.17 mA |
| R329 | 953 kΩ 0.1 % | +12 V watch hysteresis, from `RAILS_OK` to `V12_SNS` (0.49 V) | ≤ 8 µA |
| C318 | 10 nF X7R | `V12_SNS` noise filter | τ 0.12 ms |
| C319 | 220 µF ±20 % 25 V electrolytic, 105 °C | +12 V hold-up at the +12 V entry of Zone P, to `PGND` | ≥ 3.1 ms from 10.18 V to 8.4 V at 0.1 A |

**Timing and latch parts (NEW, Rev. 0.5.552; MOD Rev. 0.5.554; block 4; shared, on the L sheet).** Figures in Calculations §13.6; connections in the Stage 4 Connection Table Rev. 0.7. Each CD4093B gate is used as an inverter: signal on input "a" (pins 1, 5, 8, 12), other input tied to `+12V`.

| Ref | Part | Function | Key figures |
| --- | --- | --- | --- |
| U305 | TI CD4093B, SOIC-14 | A: arming (`ARM_RC` → `LATCH_RST`); B, C: invert `DCF_L_N` / `DCF_R_N` into `SET_L` / `SET_R`; D: power-on timer (`T3_RC` → `CONN_N`) | V\_P 5.5–8.6 V, V\_N 3.1–6.1 V at 12 V |
| U306 | TI CD4093B, SOIC-14 | A: `CONN_N` → `CONN`; B: relay off-delay (`Y_RC` → `EN_RLY`); C, D: switch on-delay (`Z_RC` → `EN_SW`) | — |
| U307 | TI CD4013B, SOIC-14 | Two set/reset latches (D, CLK to `PGND`): Q = `FAULT_L` / `FAULT_R` (not used since Rev. 0.5.553), Q̄ = `OK_L` / `OK_R` (also to block 5) | Set and reset asynchronous, active high |
| Q301 | 2N7002, SOT-23 | Holds the `EN_SW` timer (`Z_CLAMP`) at zero while `LATCH_RST` is high, so the MOSFET switch cannot turn on before the latches are armed (Rev. 0.5.554; before, it held the power-on timer) | ≤ 20 µA |
| R315, C311, D301 | 1.00 MΩ 1 %; 3.3 µF ±5 % PET film; 1N4148 | Arming timer, 1.9–5.3 s; D301 discharges C311 at power-off | — |
| R316, C312, D302 | 1.00 MΩ 1 %; 3.3 µF ±5 % PET film; 1N4148 | Power-on timer, 1.7–5.3 s; D302 discharges C312 at power-off | — |
| R317, D303–D305 | 3.3 kΩ 1 %; 3 × 1N4148 | Clamp the power-on timer while `RAILS_OK`, `OK_L` or `OK_R` is low | ≤ 3.3 mA |
| R318, C313 | 620 kΩ 1 %; 100 nF ±5 % C0G | Switch on-delay, 32–92 ms | — |
| R319, D306–D309 | 2.2 kΩ 1 %; 4 × 1N4148 | Pull the switch on-delay node low while `CONN`, `RAILS_OK`, `OK_L` or `OK_R` is low (and Q301 holds it while `LATCH_RST` is high): `EN_SW` off in ≈ 0.4 ms | ≤ 4.9 mA (≈ 4–7 mA into one `OK_x` output together with R317, Calculations §13.6) |
| R320, C314, D310 | 383 kΩ 1 %; 100 nF ±5 % C0G, **returned to `+12V`**; 1N4148 | Relay off-delay, 20–52 ms; D310 holds the node low while `CONN_N` is low; the +12 V return keeps `EN_RLY` low at power-up | — |
| R321, R322 | 100 kΩ 1 % | Pull-ups of the open-drain `DCF_L_N` / `DCF_R_N` | 0.12 mA each during a fault |
| C315, C316, C317 | 100 nF X7R, 50 V | Decoupling of U305, U306, U307 | — |

**Status-line parts (NEW, Rev. 0.5.553; block 5; shared, on the L sheet).** Figures in Calculations §13.7; connections in the Stage 4 Connection Table Rev. 0.6. Every source on `PGND`; the drains run across the main PCB to the MCU in Zone D.

| Ref | Part | Function | Key figures |
| --- | --- | --- | --- |
| Q302 | 2N7002, SOT-23 | Gate on `EN_SW` (pull-downs R134 / R234 already there); drain = **SPK\_OFF**: low while the MOSFET switch is on, i.e. the speakers are connected (on last, off first, in all three build options) | V\_DS ≤ 3.6 V, I\_D ≤ 0.36 mA |
| Q303, Q304 | 2N7002, SOT-23 | Gates on `OK_L` / `OK_R` (U307 Q̄); drains = **SPK\_FAULT\_L** / **SPK\_FAULT\_R**: low while no DC fault is latched on that channel. During arming Q̄ is high (Calculations §13.6), so no false fault at power-up | — |
| R323, R324 | 100 kΩ 1 % | Gate pull-downs of Q303 / Q304: with +12 V off the lines read high (protection unpowered) | 0.12 mA from `OK_x` while high |

**MCU side (noted for the MCU stage, Zone D; not in the Stage 4 Connection Table).** Per line: **10 kΩ** pull-up to +3.3 V on the line, **4.7 kΩ** in series into the GPIO, **10 nF** from the GPIO to the Zone D ground (falling edge τ 47 µs, rising 147 µs; Calculations §13.7). The pins are 5 V-tolerant (FT) inputs with no clamp to V\_DD, so the series resistor does not protect them if a failed 2N7002 put +12 V on the line: whether to add a clamp (e.g. a Schottky to +3.3 V) is decided with the MCU stage.

| SPK\_OFF | SPK\_FAULT\_L | SPK\_FAULT\_R | Reading |
| --- | --- | --- | --- |
| low | low | low | Connected, normal |
| high | low | low | Waiting: power-on delay, arming, rail under-voltage (includes the 65 °C cut-off) or +12 V under-voltage |
| high | high | low | DC fault latched on L; both channels off until a power cycle |
| high | low | high | DC fault latched on R |
| high | high | high | Both faults, a latched output short or bias fault (CR-27, CR-31, below; the rails are switched off too), or the +12 V protection supply off, or the lines open |
| low | high | any | Not possible in operation: wiring or part fault |
| low | any | high | Not possible in operation: wiring or part fault |

**Short-circuit disconnect and bias fail-safe (layer 2; CR-27, HW-PROT-008, Rev. 0.5.555; CR-31, HW-PROT-011, Rev. 0.5.558).** The current limiter (§8.1) holds the output MOSFETs in a short; this circuit opens the speaker switch when the limiting goes on, latches like a DC fault and, since Rev. 0.5.558, switches the main converter off through `PSU_OFF_N`:

| Ref | Part | Connected | Job |
| --- | --- | --- | --- |
| U103 / U203 | Lite-On LTV-827S, phototransistors 1 and 2 | collectors (pins 8, 6) on `LIM_PT`, emitters (pins 7, 5) on `PGND` | Four transistors, wired together: any limiter acting pulls `LIM_PT` low |
| R330 | 10 kΩ 1 % | `LIM_PT` → `LIM_RC` | Discharge path: sets the trip time |
| R331 | 220 kΩ 1 % | `+12V` → `LIM_RC` | Pull-up: holds the filter charged |
| C320 | 2.2 µF ±5 % PET film, 50 V | `LIM_RC` → `PGND` | Filter: τ ≈ 21 ms while discharging |
| U303D | TLV1824 comparator 4 | IN4+ `VREF_RM` (2.49 V), IN4− `LIM_RC`, OUT4 `LIM_TRIP` (inputs swapped in Rev. 0.5.558) | Releases its output (high) when the filter falls below 2.49 V |
| R334 | 100 kΩ 1 % | `+12V` → `LIM_TRIP` | Pull-up of the open-drain output: `LIM_TRIP` ≈ 12 V on a trip, ≈ 0 V otherwise |
| Q307 | 2N7002, SOT-23 | gate `LIM_TRIP`, source `PGND`, drain `LIM_TRIP_N` | Inverter: pulls `LIM_TRIP_N` low on a trip, as the comparator did before Rev. 0.5.558 |
| D311 / D312 | 1N4148, SOD-723 | anodes on `DCF_L_N` / `DCF_R_N`, cathodes on `LIM_TRIP_N` | Set both DC-fault latches (block 4) |
| R335 | 10 kΩ 1 % | `LIM_TRIP` → `PSU_G` | Gate drive of Q306 |
| Q306 | 2N7002, SOT-23 | gate `PSU_G`, source `PGND`, drain `PSU_OFF_N` (port to the power-supply connector) | Open-drain shutdown of the main converter (HW-PSU-023) |
| Q305 | 2N7002, SOT-23 | gate `BLANK_RC`, source `PGND`, drain `PSU_G` | Boot blanking: holds Q306 off while C320 charges at power-up |
| C321 | 220 nF X7R, 50 V | `+12V` → `BLANK_RC` | Blanking timer (τ = 0.22 s with R336) |
| R336 | 1 MΩ 1 % | `BLANK_RC` → `PGND` | Blanking timer |
| D315 | 1N4148, SOD-723 | anode `PGND`, cathode `BLANK_RC` | Holds `BLANK_RC` at ≈ −0.7 V when +12 V falls, so C321 resets and the next power-up is blanked again |

- **Trip:** in a short at least one LED carries ≥ 2 mA during 97.5–99.6 % of the time (5–8 mA once settled); the filter crosses 2.49 V after **≈ 37 ms** (≤ ≈ 45 ms worst case), both latches set, `EN_SW` falls 0.4 ms later and the relay opens 27–71 ms after that: the speakers are disconnected ≈ 40 ms after the short starts, **latched until a power cycle** (HW-PROT-004, HW-PROT-008). At the same moment Q306 pulls `PSU_OFF_N` low and the main converter stops within ≤ 50 ms (HW-PSU-023), latched on its side: ±V\_PA is off ≤ ≈ 95 ms after the limiting starts (HW-PROT-011). Status lines: both `SPK_FAULT_x` high, like a DC fault on both channels.
- **No false trips:** in normal use the LEDs stay dark (≤ 0.71 mA through the limiter, all of it in the 1 kΩ shunts); a short touch of the wires shorter than ≈ 35 ms is carried by the limiter alone and does not latch.
- **Power-up:** C320 starts empty and passes 2.49 V after ≈ 0.11 s (≤ 0.13 s), while block 4 still holds the latches in reset (arming ≥ 1.9 s) and Q305 holds Q306 off: C321 jumps to +12 V with the supply and discharges through R336, so Q305 stays on for **≈ 0.26 … 0.65 s** (2N7002 threshold 1 … 2.5 V, C321 −20 / +10 % including its DC-bias loss), ≥ 2 × the C320 time. No false fault and no false shutdown (Calculations §13.11).
- **Bias fail-safe (CR-31, HW-PROT-011).** Single faults that open the bias string (open R118 / Ra, TLA431, BD139 or R116; RV102 at zero with R119 shorted) drive the output stage into conduction with no output short. Simulated (all four faults, no load and 8 Ω, drivers at 25 / 50 °C): the output goes to **≈ +19 … +20 V DC**; the upper MOSFET carries 3.1 … 6.2 A at ≈ 8 V (21–45 W, not limited), the **lower MOSFET is held by its limiter at 3.1 … 3.8 A with ≈ 46 V across it, 144–174 W**; the lower LED carries **13.5 … 15.3 mA** continuously (the upper one stays dark). The DC detection disconnects the speakers (≥ 19 V against the ±1.5 V threshold, ≤ 25 ms), but the current goes on; switching the rails off stops it: the same trip, rails off ≤ ≈ 95 ms after the fault. In that time the lower MOSFET's junction may briefly pass its 150 °C rating (estimate ≈ 174–184 °C from a 45–55 °C heatsink, Calculations §13.11): the fail-safe prevents the destruction (sustained, the junction would pass 250 °C within seconds), it does not keep the MOSFETs inside their rating. Accepted (Nov 15, 2026): a faster converter would gain only ≈ 5–10 K, because the rail capacitors keep feeding the fault after it stops. **Service:** after a bias-fault trip, replace the channel's output MOSFETs when the bias network is repaired. A fault already there at power-up: ±V\_PA starts only after the blanking is over (≥ 0.65 s after +12 V, HW-PSU-024, §9.5), so the same ≤ 95 ms trip applies; from a cold heatsink the junction reaches ≈ 145–150 °C (Calculations §13.11).
- **After a trip:** with the rails gone the limiters stop, `LIM_RC` recharges and `PSU_OFF_N` is released ≈ 0.1 s later: the converter keeps itself off with its own latch (HW-PSU-023). Both channels stay disconnected (DC latches); recovery is a power cycle. If +12 V comes from the same converter as ±V\_PA (Power Tree PT-2), the status lines read "protection unpowered" instead of both faults.
- **Interface:** `PSU_OFF_N` is referred to `PGND` and runs in the power-supply cable. On the power-supply side: a pull-up to ≤ 15 V sinking ≤ 5 mA (for example through the LED of an optocoupler to the primary-side controller), the latch and the ≤ 50 ms shutdown, designed in the power-supply stage. Q306: 60 V, 115 mA (DS).

**RF immunity of the speaker terminals (CR-32, HW-PROT-012; Rev. 0.5.558).** The speaker cable is an antenna, and RF reaching the output can enter the feedback loop and be demodulated. Required: IEC 61000-4-6 at 3 V (0.15–80 MHz) and IEC 61000-4-3 at 3 V/m (80 MHz–6 GHz), 80 % AM at 1 kHz, with ≤ 89 µV of demodulated audio at the speaker terminals, no trip or latch. **No parts are added:** the Thiele network (1.5 µH ∥ 4.7 Ω), the Zobel (10 Ω + 100 nF), the terminal TVS D109 (≈ 200 pF) and the loop's own bandwidth already keep it far below that. Simulated (`run_rf.py`, 3 V EMF behind 150 Ω at the speaker node, with layout parasitics: TVS 3 nH, Zobel 10 nH, Thiele 5 pF, MOSFET source leads 7 nH): ≤ 0.001 mV below 100 MHz; GSM 900 ≈ 34 µV and LTE 700 ≈ 35 µV (indicative above 300 MHz), 5G 3.5 GHz ≈ 9 µV, Wi-Fi 5.5 GHz ≤ 2 µV; 1.8–2.4 GHz did not converge and is left to the EMC test. The DC shifts (≤ 0.1 mV) are 10⁴ times below the DC detector's ±1.5 V, so no false DC trip; the limiter was off in these runs (its behaviour under RF is a bench check). Layout: keep the Zobel, the Thiele network and D109 / D209 at the output with short, wide connections (their inductance sets the high-frequency result); route the feedback take-off from the output node, not from the speaker terminal. Figures in Calculations §13.12.

**Stage 4 protection items still under review** (CR-25 list): none (Rev. 0.5.559: the 65 °C cut-off is confirmed, §8.1; the ESD protection and RF immunity of the speaker terminals are done: D109 / D209, CR-28; CR-32). The whole protection set is reviewed again with the other stages (DEC-26).

## 9. Power supply — low-noise switching proposal

The linear toroidal supply is replaced by two isolated converters: a **resonant LLC half-bridge** for the power-amplifier rails and a small **auxiliary flyback** for the analog and digital rails, followed by LC filtering and ultra-low-noise linear post-regulators. This is a proposal only: nothing has been built, simulated or validated, and an offline SMPS needs qualified mains-safety review (DEC-01).

### 9.1 Rails and power budget (estimates)

| Rail | Load | Voltage | Current (estimate) | Power |
| --- | --- | --- | --- | --- |
| ±V\_PA | Stage 4, both channels | ±28 V nominal (see §9.6) | 2.0 A average per rail at rated 20 W into 4 Ω, both channels; 10 A peak per rail at full swing | ≈ 113 W + idle |
| — idle | Class A bias | — | 0.45 A per channel (DEC-04) | ≈ 50 W |
| ±20 V → ±17 V | Front-end op-amps, servos, jack gain stage | LDO | ≤ 150 mA per rail | ≈ 6 W |
| +12 V (auxiliary) | Speaker-protection relays and detector (§8.2); may rise and fall with ±V\_PA | Regulated, 12 V ± 5 % | ≈ 93 mA, ≈ 106 mA worst case (HW-PSU-014: ≥ 150 mA) | ≈ 1.1 W |
| +6.5 V → 3.3 / 3.8 V | MCU, display, IS2083BM, CS8416, DAC, relays, LEDs | LDOs | ≤ 0.6 A | ≈ 4 W |
| **Total** |  |  |  | **≈ 175 W** at rated power (idle counted on top, conservative) |

Rating per HW-PSU-001: ≥ 1.25 × total (≈ 220 W); ±V\_PA delivers 10 A peaks per rail for ≥ 10 ms with ≤ 1 V droop, so transients use the full headroom.

### 9.2 Topology

1. **Input:** IEC inlet, then the input protection and EMI filter listed in §9.5 (to be designed in the power-supply stage).
2. **PFC (conditional, DEC-19):** CCM boost PFC only if the input power and target region bring IEC 61000-3-2 harmonic limits into force (> 75 W equipment).
3. **Main converter:** LLC half-bridge, ZVS, minimum switching frequency ≥ 100 kHz at all loads, centre-tapped secondary with soft-recovery or synchronous rectification. Candidate controller: TI UCC25640x family (datasheet check required). Its enable/brown-in input is wired through the 65 °C heatsink thermostat (§8.1, HW-THM-005). It also has a latched shutdown input, `PSU_OFF_N`, pulled low by the Stage 4 protection on continuous current limiting (HW-PSU-023, §8.2, Rev. 0.5.558).
4. **Auxiliary converter:** small quasi-resonant flyback producing ±20 V and +6.5 V; starts before the main converter.
5. **Post-regulation:** ±17 V by low-noise LDOs in Zone A of the main PCB (TPS7A4701 / TPS7A3301 candidates); 3.3 V by low-noise LDOs in Zone D and Zone S; a separate LDO for the DAC analog supply.

Why LLC: soft switching means low dV/dt and di/dt, so less conducted and radiated EMI than a hard-switched converter at this power, typically with > 90 % efficiency. Why a separate auxiliary converter: bass-transient loading of the main rails does not modulate the analog rails, and control rails come up first.

### 9.3 Noise, ripple and EMI

- ±V\_PA: damped second-stage LC filter, then bulk capacitance sized from HW-PSU-001; ripple ≤ 50 mV p-p at the power-supply connectors in Zone P (HW-PSU-010).
- ±17 V: ≤ 10 µV RMS, 10 Hz–100 kHz, at the LDO outputs in Zone A (HW-PSU-011).
- No switching component below 20 kHz at any load, including light-load burst modes (HW-PSU-012).
- Common-mode chokes on secondary outputs, RC snubbers on rectifiers, steel compartment, Y-capacitor return kept inside the compartment.
- Pre-compliance conducted and radiated scans on the first prototype (CISPR 32 as working reference, pending DEC-01).

### 9.4 Grounding and returns

Each converter's secondary 0 V joins the star point on its own conductor; ±V\_PA return never shares a conductor with the front-end return. Primary currents stay on the primary side; only the transformer and Y capacitors bridge the isolation barrier. Protective earth bonds to chassis at the inlet (Class I).

### 9.5 Thermal, protection, safety, sequencing

- Efficiency ≥ 90 % at 50 % load (target): ≈ 20 W of loss at full load, convection-cooled, no fan (DEC-21 resolved).
- **Protections to design in the power-supply stage** (CR-22; values depend on DEC-01 and DEC-19). Check points carried from the protection review:
  - Mains fuse: time-lag (T), high breaking capacity (H), rated ≥ 1.5 × the maximum input RMS current at minimum mains after temperature derating (≈ 0.9–3.2 A RMS input depending on mains and PFC, Hardware Design Calculations §10).
  - Surge suppression: a thermally protected MOV after the fuse, line to neutral, rated for the mains range.
  - EMI filter: X-capacitor discharge after unplugging (IEC 62368-1); earth leakage ≤ 3.5 mA for Class I.
  - Inrush limiting (e.g. NTC with bypass relay): peak current and absorbed energy within the limiter's rating; relay contacts rated for the input current; relay closes after the bulk capacitor is charged, re-opens on mains loss (hot restart), and the limiter survives a relay that fails to close.
  - Converter protections: over-current, over-voltage, over-temperature, brown-in/out and output short circuit for the main and auxiliary converters; on ±V\_PA the over-current shutdown is latched and acts before the main-PCB rail fuses (HW-PSU-022, Rev. 0.5.557); a latched shutdown input `PSU_OFF_N` from the Stage 4 protection stops ±V\_PA within ≤ 50 ms (HW-PSU-023, Rev. 0.5.558).
- Safety: reinforced isolation in transformer and opto feedback; creepage and clearance per IEC 62368-1 (working reference, DEC-01; RISK-02).
- Sequencing in hardware: auxiliary rails → main rails (soft start); when the speakers may connect is set by the Stage 4 speaker protection (§8.2). The 65 °C heatsink thermostat holds the main converter off while open and lets it restart through the same sequence (§8.1). **±V\_PA starts ≥ 0.65 s after +12 V is in regulation** (HW-PSU-024, Rev. 0.5.558), at every start of the main converter: the boot blanking of `PSU_OFF_N` (≤ 0.644 s, §8.2) is then over before the rails exist; ±V\_PA may fall in any order. The MCU only monitors (DEC-20).

### 9.6 Power-amplifier rail regulation study

Regulating the power-amp rails is feasible and almost free, because an LLC converter regulates its output by design. Variable (tracking) rails are feasible but not justified.

| Effect | Fixed regulated rails (recommended) | Unregulated linear (Rev. 2.0) | Tracking rails, Class G/H (rejected) |
| --- | --- | --- | --- |
| Output power | Same on peaks and continuous; independent of mains | Higher on short peaks, lower when sagging | Full power on peaks |
| Peak current | Bulk capacitors + converter OCP; must cover 10 A per rail | Transformer and capacitors | Tracking-converter bandwidth |
| Dynamic headroom | None beyond set rail; set ≈ 1–2 V higher | ≈ 1–2 dB from sag | High |
| Transient response | Loop bandwidth plus bulk capacitors | Capacitor bank only | Demanding; artefact risk |
| Efficiency / dissipation | Predictable | Rectifier and transformer losses | Lowest |
| Complexity | Low | Low | High |

Recommendation: fixed regulated ±V\_PA at the Rev. 2.0 value of ±28 V, which gives ≈ 20 V peak swing, ≈ 4 dB of headroom above the rated 10 W / 20 W. Stage 4 simulation round 3 confirms the swing with ideal ±28 V rails: 1 % THD at 21.3 V peak into 8 Ω (4.5 dB above 10 W), and 0.91 % THD at 20.0 V peak into 4 Ω (≈ 4.0 dB above 20 W) (RISK-06); the bench confirms it on the real rails. Raise the rail slightly only if that headroom is not reached, after re-checking device voltage ratings, SOA and Class A dissipation. Regulating the rails keeps supply voltage constant; it does not limit or compress the audio output (the dynamic limiter remains postponed).

## 10. Control platform and hardware interfaces

One STM32G0-series microcontroller in Zone D coordinates source selection, EQ routing, display, monitoring and diagnostics. It is control-only and never carries or processes audio (HW-MCU-001). Every damage-preventing protection stays in hardware and works with the MCU absent.

### 10.1 Microcontroller

**Chosen (Rev. 0.8, control-stage decision 2): ST STM32G0C1ME** (Cortex-M0+, 64 MHz, 512 KB flash, 144 KB RAM, LQFP80 12 × 12 mm, 74 GPIO, 16 external ADC channels, 6 USART, 3 I²C, 3 SPI, VREFBUF, programmable brown-out reset; DS13564 Rev 5, Table 2). It replaces the proposed STM32G071RBT6 (128 KB / 36 KB, LQFP64; DS12232 Rev 1) and its STM32G0B1RE fallback. Why: the pin need is ≈ 50–54 (§10.6 counts 55 since Rev. 0.82, with seven relay drives), ≈ 55–60 with the 10 % spare of HW-MCU-004; an LQFP64 (60 GPIO) leaves no room, the LQFP80 gives 74. Flash: the firmware estimate (75–90 KB, FW Requirements §7, made for 19 controls) is 59–70 % of 128 KB against FW-RES-001 (≤ 75 %), < 20 % of 512 KB. Same STM32G0 family and STM32CubeG0 tooling.

| Criterion | Need | Fit |
| --- | --- | --- |
| GPIO | 55 (+ 2 optional) (§10.6, Rev. 0.82) + ≥ 10 % spare (HW-MCU-004) | 74 GPIO in LQFP80 (count written at the pin map, decision 8) |
| Peripherals | SPI, I²C, 2 × UART, 12-bit ADC, timers, IWDG | Present |
| Processing | 15 peaking bands (10 graphic + 5 parametric) × 64 points ≤ 10 times/s, fixed point (no FPU) | Adequate (firmware resource estimate) |
| Display | SPI write ≤ 10 MHz, no frame buffer | Adequate |
| Debug | SWD + UART console | STM32CubeIDE, OpenOCD, ST-LINK |
| Power | < 20 mA | Negligible |
| Availability | Mainstream family | Check ST longevity programme (RISK-08) |

Configuration storage uses MCU flash with wear-levelled emulation; no external EEPROM (HW-MCU-003).

### 10.2 Monitored signals

| Signal | Need | Hardware |
| --- | --- | --- |
| Source selector (RCA, Jack, BT, Optical) | Essential | 4 GPIO, one-hot, pull-ups |
| EQ mode selector | Essential | 4 GPIO, one-hot, pull-ups |
| 25 control positions (10 graphic-EQ sense sliders, HW-EQ-014, Rev. 0.81; 15 parametric-EQ sense gangs; HW-DISP-021) | Essential for the display | Ratiometric (sense tracks and VREF+ on the filtered 3.3 V, HW-DISP-020) → one RC per line → 2 × CD4097B → ADC (below; Rev. 0.801) |
| ±17 V, 3.3 V rails | Essential | Dividers → ADC |
| ±V\_PA | Optional (DEC-20) | High-ratio dividers or power-good comparator |
| Speaker protection: SPK\_OFF, SPK\_FAULT\_L, SPK\_FAULT\_R (CR-25) | Display only (read-only; protection is hardware) | 3 GPIO, open-drain from Zone P, high = disconnected / fault; 10 kΩ pull-ups to 3.3 V, 4.7 kΩ + 10 nF at the pin (§8.2) |
| PSU power-good | Optional (DEC-20) | Opto → GPIO |
| IS2083BM status, CS8416 lock/error | Essential | UART events; I²C + interrupt |
| Jack-insertion detect, mains, current, humidity, microphones | Not needed | Not fitted |

**Sense acquisition (Rev. 0.8, control-stage decision 3; HW-DISP-020, 021):**

- **Multiplexers (Rev. 0.801):** **2 × CD4097B** (TI, dual 8:1, SOIC-24) → 32 inputs: 25 control positions + ≥ 2 spare (HW-DISP-021) + 5 free; 7 MCU pins (4 ADC inputs + the 3 address lines shared by both chips; the four sections switch together, the firmware converts the four outputs at each address). Rev. 0.8 had 4 × CD74HC4051 (out of stock). DS (CD4067B / CD4097B, SCHS052D): supply 3–18 V, so 3.3 V works; on-resistance is specified only at 5 / 10 / 15 V (470 Ω typ, 1050 Ω max at 5 V) and is higher at 3.3 V, mid-scale: the settling simulation assumes ≈ 10 kΩ (the ADC load is only ≈ 40 pF); leakage 0.1 nA typ (the ±100 nA maximum is a test limit); 35 pF at each common output (an ADG726 dual 16:1 had 175 pF and a high cost).
- **Reference (Rev. 0.81): no external reference.** One filtered 3.3 V node, `+3V3_SNS` (the 3.3 V rail through an RC or ferrite filter with local decoupling; values at control-stage decision 7), feeds every sense track (10 graphic-EQ sense sliders, 15 parametric-EQ sense gangs) and the MCU's VREF+ (LQFP80: VDD = VDDA on one pin, separate VREF+ ≤ VDDA, DS13564). A position reading is the wiper voltage over VREF+, so the absolute value and slow drift of that voltage cancel. Absolute measurements (rail monitoring, §10.6) use the internal VREFINT channel and its factory calibration value (DS13564) to compute the actual VREF+. Load ≈ 10 × 0.33 mA (graphic sense sliders, 10 kΩ) + ≈ 2.6 mA (parametric sense gangs) ≈ 6 mA. The REF3030 of Rev. 0.8 / 0.801 is removed: it only existed for a precision that ratiometric reading does not need, and through the DC pilot it put a control-side reference into the audio path (§4.4).
- **Filtering:** one RC per sense line **before** the multiplexer, corner ≤ 100 Hz (HW-DISP-021): an RC after the multiplexer would need ≈ 8 ms per channel switch at 100 Hz (≈ 0.2 s per scan against the 20 ms that HW-DISP-030 allows). All 25 lines (graphic sense sliders and parametric sense gangs) and the spare inputs get their own RC (Rev. 0.81: the graphic-EQ 0.5 MΩ sense nodes are gone with the DC pilot). Values from a settling / accuracy simulation with the CD4097B (datasheet in `docs/datasheets/`, cd4067b.pdf).
- **ADC:** 12 bit, longest sampling time (160.5 cycles), 8× hardware oversampling averaged to 12 bits: ≈ 1.1 ms per 27-channel scan. Sources: a graphic-EQ sense slider ≤ 2.5 kΩ, a parametric-EQ sense wiper ≤ 12.5 kΩ (the 50 kΩ Q pot, Rev. 0.78; Rev. 0.8 said ≤ 5.5 kΩ), plus its RC resistor and the CD4097B: below the ADC's 50 kΩ limit (DS13564 Tables 63–64), no buffer (C\_ADC 5 pF). Total unadjusted error ±6.5 LSB max (DS13564 Table 65) against ≈ 41 LSB for 1 % of travel of every control (full 0–3.3 V span). Criterion: each control monotonic, noise ≤ 1 % of travel.

### 10.3 Controlled hardware

| Device | Drive | Default with MCU off or in reset |
| --- | --- | --- |
| K-ANA (RCA / jack) | GPIO → low-side coil driver (transistor or MOSFET + flyback diode; control-stage decision 4) | De-energized = **jack** (Rev. 0.8, HW-IN-013) |
| K-SRC (analog / DAC) | Same | De-energized = analog |
| K-GIN, K-PIN (each EQ input: Stage 2 / ground; Rev. 0.82) | Same, one line each | De-energized = EQ input grounded |
| K-EQ2 (graphic / parametric output) | Same | De-energized = graphic output |
| K-EQ1 (bypass / EQ) | Same | De-energized = bypass |
| K-MUTE (series + shunt at the output-buffer input, Rev. 0.82: energized = volume wiper, de-energized = buffer input grounded) | Same | De-energized = **muted** (DEC-22) |
| I²S mux select | GPIO | Pull-down = BT |
| DAC XSMT | GPIO | Pull-down = muted |
| IS2083BM reset, CS8416 reset | GPIO, open-drain | Held in reset by pull-down |
| Backlight | Timer PWM ≥ 25 kHz → constant-current driver | Off |
| LEDs (power, fault, BT link, EQ mode) | GPIO | Off |
| Main SMPS enable | Optional (DEC-20) | Enabled by hardware sequencing |

Relays: seven DPDT signal relays, Omron G6K-2F-Y 5 VDC (§3.1, Rev. 0.82; were five, unchosen). With the MCU dead the amplifier is silent (K-MUTE), so firmware failure cannot produce unmuted transients. **This table is the implementation of HW-MCU-005 (Rev. 0.8):** every state in the right-hand column is set by hardware (pull resistors, de-energized relays) and holds while the MCU is unpowered, in reset (HW-MCU-008) or stopped; the coil drivers, their 5 V coil supply and the pull values are chosen at control-stage decision 4 (coils ≈ 21 mA each; at most six energized at once, ≈ 130 mA, ≈ 0.65 W). No protection depends on these lines (HW-MCU-006, §8.2).

### 10.4 Communication interfaces

| ID | Interface | Endpoints | Purpose |
| --- | --- | --- | --- |
| IF-01 | UART + RTS/CTS, 3.3 V | MCU ↔ IS2083BM | Bluetooth control and events |
| IF-02 | I²C, 3.3 V | MCU → CS8416 | Decoder configuration and status |
| IF-03 | GPIO interrupt | CS8416 → MCU | Lock/error change |
| IF-04 | I²S ×2 + mux | IS2083BM, CS8416 → mux → DAC | Audio (MCU not involved) |
| IF-05 | SPI, write-only | MCU → TFT | Display |
| IF-06 | ADC + analog muxes | Sense gangs, rails, NTCs → MCU | Control and monitoring |
| IF-07 | GPIO | Selectors, relays, mutes, LEDs, status | Discrete control |
| IF-08 | SWD | Probe ↔ MCU | Programming and debug; header SWDIO, SWCLK, NRST, 3.3 V, GND on the main PCB, inside the chassis (HW-MCU-007) |
| IF-09 | Debug UART | MCU ↔ USB-UART adapter | Diagnostics; 3.3 V header TX, RX, GND, inside the chassis (HW-MCU-007) |
| IF-10 | Microchip programming interface | PC tool ↔ IS2083BM | Chip configuration (DEC-10) |

Signal-level detail is in the Firmware Specifications. No user-facing USB, Wi-Fi, network or app interface.

### 10.5 Power and I/O elements

| Element | Qty | Location / rail |
| --- | --- | --- |
| RCA input pair | 1 pair | Main PCB, Zone S |
| 3.5 mm stereo jack | 1 | Front panel, Zone A (DEC-24) |
| TOSLINK receptacle | 1 | Main PCB, Zone S, 3.3 V |
| Bluetooth antenna | 1 | Deferred RF section (DEC-11), behind non-metallic window |
| Source selector, 4-position | 1 | MCU GPIO |
| EQ mode selector, 4-position | 1 | MCU GPIO |
| Graphic EQ sliders: dual-gang audio slider + single-gang sense slider under one knob cap (Rev. 0.81) | 10 + 10 | Front panel, Zone A; sense slider to the sense multiplexers |
| Parametric controls (5-gang f, 3-gang Q and gain; Rev. 0.75) | 15 | Zone A + sense |
| Volume pot, dual log | 1 | Zone A |
| TFT display | 1 | 3.3 V |
| LEDs | 4 | 3.3 V |
| Buttons | None (service button optional, DEC-23) | — |
| SWD header, debug-UART header (NEW, Rev. 0.8, HW-MCU-007) | 1 each | Main PCB, Zone D, inside the chassis; connector types at control-stage decision 7 |
| Speaker terminals | 2 pairs of 5-way binding posts, rear panel | Wired to the terminal blocks J101 / J201 in Zone P (§11) |
| Power-supply connectors | ±V\_PA with `PGND`, ±20 V, +12 V, +6.5 V and their returns, by cable from the power-supply PCB; the `PSU_OFF_N` shutdown line from Zone P to the main converter (HW-PSU-023, Rev. 0.5.558) | Zone P, beside the star point; type chosen in the power-supply stage (terminal blocks or PC-style power connectors) |
| Mains inlet, fuse, switch | 1 | Primary |

### 10.6 GPIO budget

| Function | Pins |
| --- | --- |
| Source selector (4) + mode selector (4) | 8 |
| Relay drives (K-ANA, K-SRC, K-GIN, K-PIN, K-EQ2, K-EQ1, K-MUTE; Rev. 0.82, were 5) | 7 |
| I²S mux select, DAC XSMT | 2 |
| IS2083BM UART (4) + reset + status | 6 |
| CS8416 I²C (2) + interrupt + reset | 4 |
| Display SPI (SCK, MOSI, CS, D/C, RST) + backlight PWM | 6 |
| Analog mux address (3) + ADC inputs (4; 2 × CD4097B dual 8:1, Rev. 0.801) | 7 |
| Rail monitoring, ADC inputs (±17 V, 3.3 V; Rev. 0.81, was missing) + ±V\_PA (optional, DEC-20) | 3 (+ 2) |
| LEDs | 4 |
| PSU power-good (optional, DEC-20) | 1 |
| Speaker-protection status (SPK\_OFF, SPK\_FAULT\_L, SPK\_FAULT\_R) | 3 |
| SWD + console UART | 4 |
| **Total** | **55** (+ 2 optional; + ≥ 10 % spare, HW-MCU-004: 61 of the LQFP80's 74; count written at the pin map) |

### 10.7 Component-level compliance (CR-14)

| Function | Implementation | Complies |
| --- | --- | --- |
| Bluetooth | IS2083BM chip + discrete RF match + PCB antenna; no BM83 or other module | Yes (DEC-11 resolved) |
| S/PDIF | TOSLINK receiver + CS8416 | Yes |
| DAC | PCM5102A | Yes |
| Control | Bare STM32G0C1ME (no Nucleo or dev board; Rev. 0.8) | Yes |
| Display | Bare TFT glass with FPC | Yes (a breakout board would not) |
| SMPS | Controller ICs + discrete magnetics and power devices | Yes (no open-frame module) |
| EQ, buffers | Op-amp ICs and passives | Yes |

## 11. Component recommendation list

New and changed parts only; Rev. 2.0 Stage 4 parts are carried over. "Checked" means the key figures were read from the manufacturer's page or datasheet for this revision; "to verify" means a known candidate whose figures must be confirmed against its current datasheet.

| Function | Part (manufacturer) | Selection criteria | Datasheet check | Alternatives |
| --- | --- | --- | --- | --- |
| MCU (MOD Rev. 0.8) | **STM32G0C1ME** (ST), LQFP80 | 74 GPIO, 512 KB / 144 KB, 16 ADC channels, 6 USART, 3 I²C, 3 SPI, SWD, programmable BOR | Checked (`docs/datasheets/` DS_stm32g0c1ve, DS13564 Rev 5) | STM32G0C1VE (LQFP100) if pins run short |
| Bluetooth chip | **IS2083BM (Microchip) — confirmed** | A2DP sink, SBC + AAC, I²S host, UART host control, bare chip (82-ball VFBGA) | [Checked](https://www.farnell.com/datasheets/3622828.pdf) | None needed |
| S/PDIF decoder | CS8416 (Cirrus Logic) | 32–192 kHz, I²S out, I²C/SPI or hardware mode, 3.3 V, active | [Checked](https://cirrus.com/products/cs8416) | TI DIX9211, AKM AK4113 (availability to verify) |
| Optical receiver | TOSLINK receiver, 3.3 V, ≥ 15 Mb/s (e.g., Everlight PLR135, Toshiba TORX series) | Supply, data rate for 192 kHz, panel mount | To verify | — |
| RCA input (selected Rev. 0.822) | **Same Sky RCJ-2232**, one dual stacked RCA jack (X1 white = L, X2 red = R), right angle, through-hole, mounting tab; pin 1 both sleeves, 2 X2 centre, 3 X1 centre | Insulated from chassis; plug forces carried by the rear panel (screw through the tab); nickel barrel and tin terminals accepted (§3.1) | Checked (`docs/datasheets/` rcj-22 rev. 1.07: 30 mΩ max, 100 MΩ at 500 V DC, 500 V AC 1 min, −25 … 70 °C, 5000 cycles); to confirm on a sample: tab and legs plastic, X1 = top or bottom jack | Kycon KLPX-0848A-2 single jacks (candidate Rev. 0.801–0.821) |
| 3.5 mm jack (MOD Rev. 0.801) | **Switchcraft 35RAPC2BH3**, horizontal stereo, no switch contacts, M6 × 0.5 bushing + knurled nut; nylon insulating shoulder-washer kit; pin 1 sleeve, 2 ring, 5 tip | Panel nut takes the plug forces; sleeve insulated from chassis; 20 mΩ initial, 5000 cycles | Checked (`docs/datasheets/` 35rapc__h3_cd); washer kit to select | 35RAPC4BH3 (with switch contacts, unused) |
| I²S mux | SN74LVC157A (TI) | 4 × 2:1, 3.3 V, low skew | To verify | 74LVC2G157 ×3 |
| DAC | PCM5102A (TI) | No MCLK needed, 2.1 V RMS ground-centred out, hardware mode, XSMT | [Product page](https://www.ti.com/product/PCM5102A), to verify | PCM5122 (I²C control) |
| Op-amp, high-Z | OPA1642 (TI) | JFET, 20 V/µs, 5.1 nV/√Hz, 20 pA max, ±18 V | [Checked](https://www.ti.com/product/de-de/OPA1642) | OPA2134 (CONF) |
| Op-amp, low-Z | OPA1612 (TI) | Bipolar, 27 V/µs, 1.1 nV/√Hz, ±18 V | [Checked](https://www.ti.com/product/OPA1612-Q1) | LME49720 / LM4562 (to verify) |
| Stage 2 isolation network (NEW, Rev. 0.5.565) | Per channel: 47 Ω and 100 Ω 1 % thin film, 4.7 nF C0G 50 V 5 % | Stability into 0–10 nF with ×1 gain and low noise (§4.9) | — | — |
| DC servo op-amp | OPA2141 (TI), one dual for both channels (MOD, CR-24) | JFET input, Ib ±20 pA max, Vos ±3.5 mV max, ±2.25 … ±18 V | Checked (`docs/datasheets/` opa141) | OPA2134 / TL072H (OPA134 maximum offset to verify) |
| Analog mux (sense) | **CD4097B (TI) ×2**, dual 8:1, SOIC-24 (MOD Rev. 0.801; was 4 × CD74HC4051, out of stock) | 32 inputs for 25 positions + spares; 3.3 V; 35 pF; leakage 0.1 nA typ | Checked (`docs/datasheets/` cd4067b); on-resistance at 3.3 V not specified (settling simulation) | ADG726 (dual 16:1, 175 pF, costly) |
| ADC reference 3.0 V | Removed (Rev. 0.81): sense tracks and VREF+ on the filtered 3.3 V `+3V3_SNS`, VREFINT for absolute readings (§10.2); was REF3030 | — | — | — |
| ±17 V post-regulators | TPS7A4701 / TPS7A3301 (TI) | Ultra-low-noise LDOs | To verify | LT3045 / LT3094 (ADI) |
| 3.3 V / 3.8 V LDOs | TPS7A20 (TI) or similar | Low noise for DAC and IS2083BM supplies | To verify | — |
| LLC controller | UCC256404 family (TI) | LLC with integrated HV gate driver | To verify | NCP1399 (onsemi), L6599A (ST) |
| Auxiliary flyback | Integrated QR flyback controller (UCC28881 class) | ≤ 15 W, multiple outputs | To verify | — |
| Display | 2.4–2.8 in 320 × 240 IPS TFT, ST7789V on glass, FPC | SPI, no breakout board | Per panel datasheet (DEC-16) | 256 × 64 OLED, SSD1322 |
| Signal relays ×7 (MOD Rev. 0.82: K-GIN, K-PIN added; were 5) | **Omron G6K-2F-Y 5 VDC**: DPDT, Au-alloy bifurcated crossbar contacts, fully sealed, 100 mW coil, SMD 10 × 6.5 × 5.2 mm | Requirements and figures in §3.1 (dry circuit 10 µA / 10 mV, ≤ 100 mΩ, ≈ 0.07 pF open contacts, ≤ 3 ms) | Chosen (Rev. 0.82) | Panasonic TQ2SA, KEMET UA2 / UC2, Omron G6A; PhotoMOS and CMOS analog switches rejected (§3.1) |
| Input ESD diodes (NEW, Rev. 0.5.560; part changed Rev. 0.822) | **Tai-Tech TVSD0402ESXF050-100P** ×4 (RCA L/R, jack tip/ring): bidirectional, V\_RWM 5 V, V\_BR ≥ 5.5 V (7.0 V typ), I\_R ≤ 80 nA (1 nA typ), C\_ESD 10 pF typ (no maximum in the datasheet; ≤ 18 pF assumed, HW-IN-001 holds up to ≈ 31 pF), V\_C ≤ 8 V at 1 A and ≤ 12 V at 8 A (8/20 µs), ≤ 12 V at 8 kV contact, R\_dyn 0.2 Ω typ, IEC 61000-4-2 ±30 kV contact / air, AEC-Q101, −55 … 125 °C, 0402 (1.0 × 0.6 mm) | HW-IN-016; the -050-100P of the series (the -0R3P, -2R5P and -120-060P clamp at 16–25 V or are rated ±15 kV only); Tai-Tech 0402 land pattern (DS §9-1), reflow or hot air | Checked (`docs/datasheets/` TVSD0402ESXF) | Nexperia PESD5V0G1BL (chosen Rev. 0.5.560–0.821, out of stock; DFN1006-2, ≤ 100 nA, 18 pF max); Bourns CDSOD323-T05C-Q (SOD-323; leakage only ≤ 5 µA at 5 V). Rejected (Rev. 0.822): INPAQ TVL0201015VAA0DG (leakage ≤ 1 µA, ten times the distortion bound of Calculations §4; 0201; no capacitance maximum or temperature range in the datasheet) |
| Input DC-blocking capacitors (NEW, Rev. 0.5.560) | 4.7 µF polypropylene film, ≥ 50 V, ×4 | HW-IN-015; low corner 0.34 Hz | To select | — |
| Jack-stage resistors (Rev. 0.5.560) | Rf = Rg = 1 kΩ, 0.1 % thin film, ×4 | Gain +6.0 dB ± 0.02 dB (HW-IN-014) | — | — |
| Relay coil drivers (MOD Rev. 0.82) | 7 channels: transistor or MOSFET low-side + flyback diode, or a ULN2003A-class array; 5 V coil supply from the +6.5 V branch | ≥ 21.1 mA per coil, flyback protection, coil at its rated 5 V | Control-stage decision 4 | — |
| EQ sliders (MOD Rev. 0.725; part Rev. 0.742) | **Bourns PTA6044-2210DPB203** × 10: 20 kΩ linear, **dual-gang** (L / R audio), centre detent, 60 mm, PC pins, 10 mm metal lever | Gang tracking 3 dB (DS); no 3-gang part: position read from a ganged sense slider (§4.4); −10 … +50 °C | Checked (`docs/datasheets/` pta); sourcing to confirm (RISK-05) | PTA4544-2210DPB203 (45 mm); TT PS60M, L taper (the B taper is 3B) |
| Graphic-EQ sense sliders (NEW, Rev. 0.81; replace the DC pilot of Rev. 0.725 … 0.802) | **Bourns PTA6043-2010DPB103** × 10: single gang, 60 mm, 10 kΩ linear, no detent, PC pins, 10 mm DP metal lever; one custom knob cap per band bridging it and the PTA6044 | Position read without touching the audio (HW-EQ-014) | Checked (`docs/datasheets/` pta, single-gang drawing); knob cap: panel design | — |
| Graphic-EQ networks (NEW, Rev. 0.74) | Per band and channel: C1 = C2 from E24, polypropylene film ≥ 20 nF / C0G below, ±2 %, polypropylene 63 V / C0G 50 V (Rev. 0.742); R1 = R2, R3 E96 0.1 % thin film (Calculations §15.2); R\_IN = R\_F 10 kΩ, R\_B 13.3 kΩ, 0.1 % thin film (Rev. 0.741); 10 pF C0G 50 V ±5 %; last stage R\_iso 47 Ω | HW-EQ-011, 015, 017, 018; pilot cancellation (§4.4) | — | — |
| EQ branch filters (NEW, Rev. 0.742; parametric EQ Rev. 0.781) | Per rail and EQ (graphic, parametric): ferrite bead ≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω (0805 / 1206); 47 µF 35 V low-ESR aluminium electrolytic | Spec §2.4 branch filter; low-Q resonance (Calculations §15.5) | Part to select | — |
| Input RF-filter parts (Rev. 0.742) | 1 kΩ 1 % thin film 0603 × 4; 220 pF C0G 50 V ±5 % 0603 × 4 | f\_c 723 kHz ± 6 % (§3.1) | — | — |
| Z-buffer bias resistor (NEW, Rev. 0.742) | 10 MΩ 1 % 0603 × 2, Z-buffer input to signal ground | Holds the input during K-SRC transfers (§3.1) | — | — |
| Parametric controls (MOD Rev. 0.75) | Bourns **PTD905** 5-gang 9 mm, 20 kΩ linear × 5 (frequency; factory order); **PTD903** 3-gang, 50 kΩ linear × 5 (Q; Rev. 0.78, was 100 kΩ); **PTD903** 3-gang, 10 kΩ linear, centre detent × 5 (gain); all straight curve B0 (not the standard 3B), pin style 1 (±10 %) (Rev. 0.801) | Tracking (HW-PEQ-010), gang count, detent accuracy (HW-PEQ-008) | Datasheet checked (`docs/datasheets/` ptd90: pins, taper curves, 1 / 2 / 4 / 6 / 8-section drawings); to confirm with Bourns: B0 order code, 3- / 5-section footprints, minimum order, tracking, detent (DEC-14, RISK-05) | §4.5 fallbacks |
| Parametric-EQ networks (NEW, Rev. 0.781) | Per band and channel: R\_IN = R\_F 10 kΩ, R\_B 13.3 kΩ, R\_d 2 × 4.12 kΩ, R4 = R5 10 kΩ, R\_bf 2 × 2.43 kΩ, R\_i 2 × 5.62 kΩ, 0.1 % thin film; R\_bq 7.87 kΩ, R\_Lq 13.3 kΩ 1 %; C1, C2 E24 ±2 %, polypropylene 63 V / C0G 50 V; C\_F 10 pF C0G 50 V ±5 %. Per channel: re-inverter 2 × 10 kΩ 0.1 %, 22 pF C0G 50 V ±5 %, R\_iso 47 Ω 1 % | HW-PEQ-001, 002, 006 … 010, HW-EQ-015 (§4.5) | — | — |
| EQ capacitors | Polypropylene film (WIMA FKP/MKP class) or C0G ±2 % | Low dielectric absorption | To verify | — |
| Output MOSFETs | IRFP240 / IRFP9240 (Vishay), CONF from Rev. 2.0 | R\_thJC ≤ 0.83 °C/W, T\_J ≤ 150 °C, 150 W at T\_C = 25 °C | Checked (`docs/datasheets/`) | — |
| Bias sensing transistor | BD139 (onsemi), CONF from Rev. 2.0, clamped to the body of its channel's IRFP240 (MOD, CR-24) | V\_BE ≈ 0.65 V at 10 mA, ≈ −2.0 mV/°C (datasheet Fig. 4) | Checked (`docs/datasheets/`) | — |
| Heatsink | **Fischer Elektronik SK 651, cut to 100 mm** (400 × 42 mm profile, 11.3 mm base, black anodised), one for both channels, fins vertical; ≈ 0.39 °C/W natural convection (Rev. 0.5.559) | ≤ 0.40 °C/W (only ≈ 2–3 % margin: heat run decides); mounting for 4 TO-247 + 2 TO-225 + thermostat; drilled and tapped to the board layout | Checked against the maker's curve and the distributor's 0.45 °C/W at 75 mm (`docs/datasheets/` SK 651) | Same profile cut to 150 mm (≈ 0.34 °C/W) |
| Thermal cut-off | Normally-closed bimetal thermostat, 65 °C ± 3 °C, auto-reset, screw-mount (KSD-301 class) | Tolerance ≤ ±3 °C, reset differential, logic-level contact rating | To verify | — |
| Insulating pads | Silicone or polyimide pads for TO-247 and TO-225 | ≈ 0.5 °C/W case-to-heatsink with mounting torque per datasheet | To verify | Mica + thermal grease |
| Bias trimmers | Fine (R2): 200 Ω; coarse (Rb, MOD Rev. 0.5.52): 10 kΩ; both 25-turn cermet, wired as rheostats, one of each per channel | Fail-safe wiring (§8.1); TC ≤ 100 ppm/°C | To verify | — |
| Bias flat reference | TLA431 (TI), I temperature grade (−40 … +85 °C), A (1 %) or B (0.5 %) grade, one per channel, with Ra = 10 kΩ and Rb = 3.3 kΩ + 10 kΩ coarse trimmer (MOD, CR-24; Rb trimmer Rev. 0.5.52) | V\_ref 2.495 V, Z\_KA 0.2 Ω typ, I\_KA(min) ≤ 0.2 mA, stable with any capacitive load, 36 V | Checked (`docs/datasheets/` tla431) | Industrial-grade TL431 (no capacitor across it) |
| Drivers | TTC004B / TTA004B (Toshiba), on the PCB (DEC-28) | hFE 140–280 at 0.1 A, Cob 12 pF (TTC) / 17 pF (TTA) typ, fT 100 MHz typ | Checked (`docs/datasheets/`); SOA at the standing current to verify | MJE15032 / MJE15033 dropped (slower rising edge, overshoot; Stage 4 round-2 report §5) |
| Stage 4 small-signal parts (CR-24) | DMMT5401 (input pair) and DMMT5551 (mirror), matched duals; 2N5551 / 2N5401 (VAS, cascodes, current sources); 1N4148W (bias strings); C0G capacitors for the two-pole network (2 × 100 pF), Clead (3.3 pF) and input filter (2.7 nF); feedback resistor Rf 1 kΩ metal film ≥ 0.6 W | DMMT matching (hFE, V\_BE) | DMMT datasheet to add (simulated with MMDT models and an assumed 2 mV / 10 % mismatch) | — |
| Output current limiter (CR-27; NEW, Rev. 0.5.555) | **2N5551 / 2N5401** (TO-92, one per output MOSFET), 3.3 kΩ / 1.1 kΩ / 82 kΩ 1 %, Cb 1 nF C0G, **Ccb 220 pF C0G ≥ 100 V**, 1N4148W, 1 kΩ LED shunts | Keeps each output MOSFET in its SOA in a short (HW-PROT-008); Ccb removes the limiter's limit cycle | Simulated (limiter studies, Nov 12–14, 2026) | — |
| Output-MOSFET gate clamp (CR-29; NEW, Rev. 0.5.557) | **EVVOSEMI SMBJ5349B** ×8 (two back to back per MOSFET): V\_Z 12 V ±5 % at I\_ZT 100 mA, Z\_ZT ≤ 2.5 Ω, I\_R ≤ 2 µA at 8.6 V, I\_ZM 395 mA, 5 W at T\_L = 25 °C, R\_θJA 90 °C/W on the recommended footprint, SMB | Keeps V\_GS within ±16 V in an output short without current limiting (HW-PROT-010); enlarged pads for ≈ 1.05 W continuous | Checked (`docs/datasheets/` SMBJ53xxA; capacitance and temperature coefficient not given) | — |
| Local rail decoupling (NEW, Rev. 0.5.559) | Per channel: 2 × 1000 µF / 50 V low-ESR 105 °C electrolytic (≥ 2 A ripple at 100 kHz, e.g. Panasonic FR class), 2 × 100 nF / 100 V X7R 1206 | Low rail impedance at the output stage (§8.1) | To select | — |
| Bias-string decoupling (NEW, Rev. 0.5.559) | Per channel: 2 × 10 µF / 25 V X7R 1206, 2 × 100 nF / 50 V C0G 1206 | Noise off the current-source and cascode bases (§8.1) | — | — |
| Rail fuses (CR-30; NEW, Rev. 0.5.557) | 2 × 5 × 20 mm **time-lag T 12.5 A** cartridge (ceramic preferred), DC rating ≥ 32 V DC, in PCB clips / holder rated ≥ 15 A | Backup to the converter's over-current shutdown (HW-PSU-022) | Part not selected: typical IEC 60127-2 T behaviour assumed | — |
| Gate stoppers (MOD, Rev. 0.5.557) | R121 / R122 (R221 / R222): 220 Ω 1 %, **1 W** metal film, non-inductive (2512 or MELF 0207) | Carry ≈ 1 W in the gate-clamp fault (§8.1) | — | — |
| Thiele resistor | 4.7 Ω / 5 W non-inductive, across the 1.5 µH coil (MOD, CR-24; was 10 Ω) | Pulse rating for capacitive loads | To verify | — |
| Speaker-protection relay (CR-25; selected Rev. 0.5.54) | **Omron G2RL-2-DC12**: DPDT, 12 V coil 33.3 mA / 400 mW, Ag-alloy contacts, 8 A carry at 70 °C (5 A at 85 °C), ≤ 100 mΩ per contact; both contacts in series per channel; one per channel | Switches without current in the hybrid build; 8 A at 30 V DC switching rating if the relay-only build is used | Checked (`docs/datasheets/` en-g2rl) | Finder 40.52 (12 V DC; not checked) |
| Speaker-protection MOSFET switch (CR-25; selected Rev. 0.5.54) | **TI CSD19531Q5A** ×2 per channel, source to source: 100 V, R\_DS(on) ≤ 7.8 mΩ at V\_GS = 6 V, Q\_g 37 nC, E\_AS 180 mJ, SON 5 × 6 mm | V\_DS ≤ 80 % with the TVS clamp; full enhancement from the photovoltaic driver | Checked (`docs/datasheets/` csd19531q5a) | — |
| Speaker-protection gate driver (CR-25; NEW, Rev. 0.5.54) | **Vishay VOM1271**: photovoltaic MOSFET driver with integrated turn-off, SOP-4, V\_OC ≥ 7.8 V and I\_SC ≥ 6 µA at I\_F = 10 mA | Floating gate drive without an isolated supply; turn-off with the ≈ 6 nF gate load to confirm on the bench (< 1 ms) | Checked (`docs/datasheets/` vom1271) | — |
| Speaker-switch TVS (CR-25; NEW, Rev. 0.5.54) | **Vishay SMBJ30CA**, bidirectional, SMB: V\_WM 30 V, V\_BR 33.3–36.8 V, V\_C 48.4 V at 12.4 A, 600 W (10/1000 µs) | Clamps the speaker's inductive kick at switch-off; no conduction up to the 28.5 V rail | Checked (`docs/datasheets/` smbj) | — |
| Speaker-terminal ESD TVS (CR-28; NEW, Rev. 0.5.556) | **Littelfuse SZ1SMB30CAT3G**, bidirectional, SMB (DO-214AA), AEC-Q101: V\_WM 30 V, I\_R ≤ 5 µA, V\_BR 33.3–36.8 V, V\_C 48.4 V at 12.4 A, 600 W (10/1000 µs), IEC 61000-4-2 30 kV contact / 30 kV air | ESD at the speaker terminals (HW-PROT-009); also shares the inductive kick with D108 through the closed relay | Checked (`docs/datasheets/` Littelfuse SZ1SMB) | — |
| Output clamp diodes (NEW, Rev. 0.5.556) | **XINNUO MURS320** ×4 (MURS320–MURS360 series, version 02): ultrafast glass-passivated rectifier, V\_RRM 200 V, I\_F(AV) 3 A, I\_FSM 110 A, V\_F ≤ 0.95 V at 3 A, I\_R ≤ 5 µA at 200 V (25 °C), t\_rr ≤ 35 ns, C\_J 25 pF typ, SMC (DO-214AB) | Clamp each output to the rails at ≈ 1 V past them | Checked (`docs/datasheets/` 1736903849382412.pdf; its feature list wrongly says "majority carrier conduction", the electrical table is taken as the reference) | — |
| Speaker-switch small parts (CR-25; NEW, Rev. 0.5.54) | **2N7002** (onsemi, SOT-23: 60 V, 115 mA, ≤ 7.5 Ω at V\_GS = 10 V) for coil and driver-LED switching; **1N4148** (SLKOR, SOD-723: 80 V, 100 mA) coil flyback | Ratings against coil 33.3 mA and LED 10.6 mA (Calculations §13.5) | Checked (`docs/datasheets/` NDS7002A-D, 1N4148 SOD-723) | 1N4148W (SOD-123), easier to hand-solder |
| Speaker-protection DC-detector comparator (CR-25; selected Rev. 0.5.55) | **TI TLV1824**, quad, open-drain, SOIC-14: 2.4–40 V supply, rail-to-rail input, V\_OS ±4 mV and I\_B ±1.2 nA over −40 … 125 °C, power-on reset | Single +12 V supply, inputs from 0 V, wired-OR outputs, no false output at power-up | Checked (`docs/datasheets/` tlv1824) | LM2901B (TI; rejected: V\_OS ±5.5 mV, no power-on reset) |
| Speaker-protection DC-detector network (CR-25; Rev. 0.5.55, MOD Rev. 0.5.554) | 0.1 % resistors 698 kΩ, 162 kΩ, 953 kΩ per channel, 39.2 / 10.2 / 105 kΩ ladder and 10.0 / 4.99 kΩ reference divider; 3.3 µF ±5 % PET film 50 V per channel; **TI TLA431A** reference (SOT-23, 1 %; Rev. 0.821, was the TLA431B, not obtainable) with 1.8 kΩ 1 % bias and 100 nF X7R | Trip-point accuracy and immunity to +12 V changes (Calculations §13.1) | To select (values fixed); TLA431 checked (`docs/datasheets/` tla431) | TLA431B (0.5 %) if obtainable; ATL431LI-Q1 B grade rejected (oscillates with the 100 nF decoupling, DS `atl431li-q1`) |
| Speaker-protection rail monitor and +12 V watch (CR-25; selected Rev. 0.5.551, MOD Rev. 0.5.554) | **TI TLV1824** quad comparator (open-drain, SOIC-14; was the TLV1822 dual) and **TI TLA431A** reference (SOT-23, 1 %; Rev. 0.821, was the TLA431B); 0.1 % dividers 237 k / 24.9 k, 12.7 k / 174 k, 35.7 k / 8.87 k, +12 V watch 53.6 k / 16.2 k; hysteresis 750 k, 348 k, 953 k; pull-up 47.5 kΩ 1 %; 8.25 kΩ reference bias; 10 nF / 100 nF X7R; **220 µF 25 V 105 °C electrolytic** +12 V hold-up | Connect threshold 26.39–27.61 V worst case (outside 26.5–27.5 V: known limitation, §8.2); +12 V watch 10.18–10.61 V / 10.65–11.11 V (Calculations §13.2, §13.8) | Checked (`docs/datasheets/` tlv1824, tla431) | TLA431B (0.5 %, 26.53–27.47 V) if obtainable; ATL431LI-Q1 B grade rejected (see the DC-detector row); REF5025 precision reference, if the literal 27.0–27.5 V window is ever needed |
| Speaker-protection timing and latch logic (CR-25; selected Rev. 0.5.552) | **TI CD4093B** ×2 (quad 2-input NAND Schmitt trigger) and **TI CD4013B** (dual D flip-flop with set/reset), SOIC-14, on +12 V; 2N7002; 10 × 1N4148 (SOD-723); 3.3 µF PET film ±5 % ×2, 100 nF C0G ±5 % ×2; 1 % resistors | Schmitt inputs for the RC timers, asynchronous active-high set/reset, 3–18 V supply | Checked (`docs/datasheets/` cd4093b, cd4013b) | Comparator-based timers (≈ ±10 %), not needed |
| Speaker-protection status lines (CR-25; selected Rev. 0.5.553) | **2N7002** (onsemi NDS7002A/D) ×3, open drain, sources on `PGND`; 2 × 100 kΩ 1 % gate pull-downs. MCU side (MCU stage): 10 kΩ pull-up, 4.7 kΩ series, 10 nF per line | V\_DS ≤ 3.6 V of 60 V, V\_GS ≤ 12.6 V of 20 V, I\_D ≤ 0.36 mA; low level ≤ 5 mV, high level ≥ 3.0 V against the STM32G0 0.99 V / 2.31 V input thresholds (Calculations §13.7) | Checked (`docs/datasheets/` NDS7002A-D, STM32G0C1 DS13564 as the family reference) | — |
| Short-circuit disconnect (CR-27; NEW, Rev. 0.5.555) | **Lite-On LTV-827S** (dual phototransistor optocoupler, SMD gull-wing DIP-8) ×2: CTR 50–600 % at I\_F = 5 mA, V\_CEO 35 V, I\_CEO ≤ 100 nA, I\_F ≤ 50 mA, V\_iso 5 kV, t\_r ≤ 18 µs; 10 kΩ / 220 kΩ 1 %, 2.2 µF PET film, 2 × 1N4148; U303 comparator 4 | Latched disconnect ≤ 100 ms into a short (HW-PROT-008) | Checked (`docs/datasheets/` LTV-8X7 Rev. S) | — |
| Bias fail-safe shutdown line (CR-31; NEW, Rev. 0.5.558) | 3 × **2N7002** (SOT-23; Q305–Q307), 100 kΩ / 10 kΩ / 1 MΩ 1 %, 220 nF X7R 50 V, 1N4148 SOD-723; U303 comparator 4 inputs swapped | Rails off, latched, ≤ 100 ms after continuous current limiting (HW-PROT-011, HW-PSU-023) | Checked (`docs/datasheets/` NDS7002A, 1N4148 SOD-723) | — |
| Speaker terminal block, board (NEW, Rev. 0.5.53) | 2-pole PCB screw terminal block per channel (J101 / J201), 5.0 / 5.08 mm pitch, ≥ 10 A continuous, ≥ 36 V, accepts 1.5–2.5 mm²; a pluggable header type (Phoenix Contact MSTB class) lets the board come out without unscrewing wires | Current and voltage per Calculations §14.8 | To select | Fixed screw terminal block |
| Speaker binding posts, rear panel (NEW, Rev. 0.5.53) | 5-way binding posts, red/black pair per channel, 4 mm banana, 19 mm (¾") spacing between + and −, ≥ 25 mm between the pairs; ≥ 10 A, ≥ 36 V; insulating bushings (− is PGND and must not touch a metal panel); wired to J101 / J201 with ≥ 1.5 mm² twisted pairs, as short as possible | Current and voltage per Calculations §14.8; check banana-socket rules for the target market | To select | — |

Rev. 2.0 parts kept: DMMT5401, DMMT5551, 2N5551, 2N5401, BD139, TTC004B, TTA004B, IRFP240, IRFP9240. The MJE15032 / MJE15033 alternative driver pair (Rev. 0.3.5) is dropped (DEC-28). Superseded: KBPC2504, LM7815/LM7915 and the toroidal transformer (replaced by the SMPS and LDOs).

## 12. Incomplete and undesigned stages inventory

No stage is fully designed. Stage 4 is the most complete (all values exist) but has no simulation or measurement evidence. Rev. 2.0 had no dedicated "incomplete stages" section; its incomplete items were Stage 5 ("Definición Base") and the postponed limiter. Status: **Partial** = values exist, unverified; **Proposal** = architecture chosen, no circuit; **Undesigned** = no circuit.

| Stage | 1. Status | 2. Required changes | 3. Added parts | 4. Depends on | 5. Interfaces | 6. Unresolved | 7. Completion criteria | 8. Scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RCA input + RF filter | Designed (Rev. 0.5.560; front-end round 1 without the new capacitor and ESD diode) | ESD diode, 4.7 µF DC block (CR-33) | RCJ-2232, K-ANA relay, TVSD0402ESXF050-100P, 4.7 µF | — | RCA → K-ANA | — | Zin ≥ 95 kΩ at 1 kHz, ≥ 30 kΩ at 20 kHz measured; RF f\_c within 10 %; ESD per HW-IN-016 | Initial |
| 3.5 mm jack input + RF filter + gain stage | Designed (Rev. 0.5.560; front-end round 1) | New | Jack, TVSD0402ESXF050-100P, 4.7 µF, RF filter, 100 kΩ, dual OPA1642 (×2), Rf = Rg = 1 kΩ | DEC-24 | Jack → K-ANA | Panel position | Same as RCA; gain +6 dB ± 0.2 dB; jack-to-RCA crosstalk ≥ 80 dB at 10 kHz | Initial |
| Input relays K-ANA, K-SRC | Specified (Rev. 0.82: Omron G6K-2F-Y; K-ANA de-energized = jack, Rev. 0.8); drive with the control stage | New | 2 relays, drivers | MCU | Inputs → Stage 1 | Coil drive (control-stage decision 4) | All four sources routed per §3.4; input-to-input crosstalk ≥ 80 dB at 10 kHz (DEC-08) | Initial |
| Stage 1 Z-buffer | Designed (Rev. 0.5.560; front-end round 1: −0.009 dB, 0.72 µV(A); one dual OPA1642 and a 10 MΩ input bias resistor, Rev. 0.742) | Op-amp OPA1642 confirmed; TL072 dropped | — | §7 | K-SRC → Stage 2 | — | 0 dB ± 0.1 dB; noise budget met | Initial |
| Stage 2 preamp | Designed (Rev. 0.5.565; simulated alone, `run_stage2_iso.py`) | Gain ×1 (CR-19, DEC-03 resolved); ±17 V rails; output isolation network, DC-coupled (CR-34) | R\_iso 47 Ω, R\_f 100 Ω, C\_f 4.7 nF per channel | §7 | Stage 1 → mode relays | — | 0 dB ± 0.1 dB; stable into 600 Ω … open ∥ 0–10 nF (square wave); output DC within HW-FE-004; level change between modes ≤ ±0.05 dB; no clipping at 2 V RMS + 12 dB, ≥ 2.5 dB margin | Initial |
| Mode routing (K-GIN, K-PIN, K-EQ2, K-EQ1) | Specified (Rev. 0.82, §4.2: four G6K-2F-Y relays) | New; inputs and outputs of each EQ switched, unselected EQ input grounded (CR-34, CR-40) | 4 relays, drivers | MCU | Stage 2 → EQs → pad | DC handling (next decision); coil drive | Correct path in all input × mode cases; transitions ≤ 10 mV at the speaker (HW-MUTE-002) | Initial |
| 10-band graphic EQ | Designed in simulation (Rev. 0.74: cascade of ten single-band stages, MFB band-pass Q 1.0, OPA1612 + OPA1642; ganged sense sliders since Rev. 0.81 (DC pilot removed); part values decided; final simulation round done) | Replaces 5-band Stage 3; gyrator and shared-node proposals superseded (CR-35, CR-38) | 10 summing + 10 band-pass op-amps per channel, dual-gang audio sliders + single-gang sense sliders, knob caps | Slider sourcing | Stage 2 → mode relays | Slider sourcing (RISK-05); knob cap (panel design); HW-EQ-012 / 016 known non-compliances | f0 within ±5 %, ±12 dB ± 1 dB, boost/cut mirror within ±1 dB, interpolation (±3 dB settings), L/R tracking ≤ 1 dB, slider readings monotonic | Initial |
| 5-band parametric EQ | Designed in simulation (Rev. 0.75 / 0.78: SVF, cascade, controls, values; final simulation round done) | Replaces the 3-band proposal (CR-36) | 21 dual op-amps (6 OPA1612 + 15 OPA1642), PTD905 / PTD903 pots | DEC-14 | Stage 2 → mode relays | DEC-14, RISK-05; integrator leak; connection table | HW-PEQ-001 … 010 met in SPICE and bench | Initial |
| Sense network + muxes | Specified (Rev. 0.8 / 0.801 / 0.81: 2 × CD4097B, filtered 3.3 V for the tracks and VREF+, one RC per line, 12 bit + 8× oversampling); RC values by simulation | New | 2 × CD4097B, RC filters, `+3V3_SNS` filter | Sense gangs, graphic-EQ sense sliders | Sense → MCU | Settling simulation (CD4097B on-resistance at 3.3 V); `+3V3_SNS` filter (decision 7) | Each control monotonic, noise ≤ 1 % of travel | Initial |
| Pad + volume + output buffer + K-MUTE | Partial (Rev. 0.82: requirements HW-VOL-001, HW-MUTE-001 / 002, HW-FE-005 / 006; K-MUTE series + shunt) | −12 dB pad added (CR-19); op-amp OPA1612 | Pad resistors, volume pot, buffer, K-MUTE relay (G6K-2F-Y), DC handling | — | K-EQ1 → Stage 4 | DC handling, pad, volume, buffer (next decisions) | Pad −12 dB ± 0.5 dB; Zout ≤ 50 Ω; volume L/R ≤ 1 dB; mute ≥ 90 dB; DC change at the speaker ≤ 10 mV | Initial |
| Bluetooth (IS2083BM chip) | Undesigned (part chosen) | New | Chip, RF match, antenna, crystal, LDO | DEC-07, DEC-10 | I²S, UART | Radio approval route | Pairs; SBC + AAC 1 h without dropout at 5 m | Initial |
| Optical + CS8416 | Undesigned | New | TOSLINK, CS8416 | DEC-12 | I²S, I²C | — | Locks 32–192 kHz; mutes on non-PCM | Initial |
| I²S mux + DAC + pad | Undesigned | New | SN74LVC157A, PCM5102A | — | I²S → K-SRC | — | 0 dBFS = 2.0 V RMS ± 0.5 dB at K-SRC | Initial |
| Control (MCU) | In design (Rev. 0.8: requirements, MCU part STM32G0C1ME, sense acquisition; decisions 4–10 open) | New | STM32G0C1ME, drivers, headers | All interfaces | §10.4 | DEC-20, DEC-22, DEC-23 | Firmware test plan passed | Initial |
| Display | Undesigned | New | TFT, backlight driver | DEC-16 | SPI | DEC-16, DEC-17 | Curve within ±1 dB of SPICE at band centres | Initial |
| Stage 4 power amp | Designed (simulated, rounds 1–3; no measurement) | Iq 450 mA (CR-18), gain 26 dB (CR-19), two-part bias network and shared heatsink (CR-21), interfaces; input stage, drivers, DC servo (CR-23); two-pole compensation, R\_E 100 Ω, Rin = Rf = 1 kΩ, input filter, R10 2.2 kΩ, bias network on the MOSFET body with TLA431 and warm trim, Thiele 4.7 Ω, every value stated (CR-24) | Full Stage 4 parts list (§8, §11) | SMPS, DEC-26 | Buffer → speakers | Bench verification (Hardware Requirements §6.3, experiment 3); front-end DC at the Stage 4 input (HW-PA-005) | REQ-02 … REQ-08, REQ-11 and HW-DIST-001 … 005 measured; idle current 450 mA ± 10 % cold to hot (HW-THM-006) | Initial |
| Stage 5 power supply | Linear superseded; SMPS proposal | Full design | LLC, flyback, filters, LDOs | DEC-01, DEC-19 | All rails | DEC-01, DEC-19, DEC-20 | §9.3 targets met; EMI pre-scan; safety review | Initial |
| Mechanical / thermal | Proposal (thermal budget §8.1) | New | Shared heatsink ≤ 0.40 °C/W, 65 °C thermostat, chassis, antenna window | DEC-07, DEC-24 | Heatsink → main converter enable | Heatsink part, jack position | Heatsink ≤ 55 °C at idle, 35 °C ambient; cut-off trips at 65 °C ± 3 °C and restarts (HW-THM-003/005) | Initial |
| Protection layer (speaker protection, over-current, DC, ESD) | Stage 4 speaker protection designed (CR-25, §8.2), output short-circuit protection (CR-27, §8.1, §8.2), speaker-terminal ESD TVS (CR-28); the rest undesigned (removed in Rev. 0.4, CR-22) | Design from zero | — | DEC-26 | Stage 4 output, Zone D, PSU | All | Protection requirements written and verified | Initial |
| Dynamic limiter | Postponed | — | — | — | — | — | — | Future |
| Automatic digital EQ | Documentation only | — | DSP, ADC, microphone path | §4.6 | I²S insertion point | All | — | Future |
