# Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.82

Nov 22, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. Older labels in this set are legacy: "Rev. 2.0" is the original amplifier specification (Amplifier.md, superseded), and the earlier issues of these documents were numbered 3.0/3.1 (hardware requirements), 1.0 (hardware specifications), 1.0/1.1 (firmware requirements) and 1.0 (firmware specifications); all are replaced by Rev. 0.1.

## 0. Document control

This document states **what** the amplifier hardware shall do: product definition, the Rev. 2.0 review, the required signal paths, every hardware requirement with its verification method, traceability to firmware, and open decisions. **How** each requirement is met — circuits, values, parts, layout, power-supply design — is in the Hardware Specifications. Rev. 0.1 supersedes legacy Rev. 3.1 and Rev. 3.0 (the combined requirements-and-design issue) and Rev. 2.0 (Amplifier.md). Nothing has been built or measured; Stage 4 has been designed and simulated (Stage 4 Simulation Reports, rounds 1–3), which is design evidence, not verification.

| Document | Contents |
| --- | --- |
| Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.82 (this document) | What the hardware shall do |
| Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.82 | How the hardware does it |
| Hi-Fi Stereo Amplifier — Hardware Design Calculations Rev. 0.81 | Every derivation behind the requirements and specifications |
| Hi-Fi Stereo Amplifier — Power Budget Rev. 0.3 and Power Tree Rev. 0.4 | Supply currents of the confirmed stages; supply networks, sources and boards |
| Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 | What the firmware shall do, and its tests |
| Hi-Fi Stereo Amplifier — Firmware Specifications Rev. 0.2 | How the firmware does it, and the programming manual |

### 0.1 Change history

**Rev. 0.82 (Nov 22, 2026; decisions of Nov 21–22, 2026):** CR-40 front-end output section, first part (author's decisions 1 and 2 of the output section). **Signal switching stays on relays (DEC-13 resolved):** every signal switching point (K-ANA, K-SRC, the mode routing, K-MUTE) is a DPDT signal relay, **Omron G6K-2F-Y 5 VDC** (gold-alloy bifurcated crossbar contacts, fully sealed, 100 mW coil); solid-state switching was studied and rejected: every normally-closed PhotoMOS candidate has 100–490 pF of off-state capacitance that varies with the signal voltage (≈ 0.01–0.03 % THD at 1 kHz and −40 … −50 dB input-to-input crosstalk at 10 kHz on the input-selector nodes, hand estimate), and CMOS switches would need the selection moved to a virtual ground. **HW-MODE-002** confirmed (relays). New **HW-VOL-001** (volume control: log taper, L/R tracking ≤ 1 dB to −40 dB, ≥ 70 dB attenuation), **HW-MUTE-001** (mute by series disconnect + shunt to ground, active with the relay de-energized, ≥ 90 dB at 1 kHz, ≥ 80 dB at 20 kHz), **HW-MUTE-002** (mute, unmute and mode-change transitions ≤ 10 mV peak at the speaker), **HW-FE-005** (DC change at the speaker ≤ 10 mV for any mode, source or EQ-control change; the worst-case DC study `simulations/frontend/run_dc_worst.py` found up to ≈ 0.8 V without a DC block), **HW-FE-006** (output buffer: 1 kΩ Stage 4 input plus a cable of 0–10 nF, phase margin ≥ 45°, output impedance ≤ 50 Ω, noise within HW-SYS-003). Specifications Rev. 0.82 §3.1 (relay requirements and part), §4.2 (four switching points K-GIN, K-PIN, K-EQ2, K-EQ1; K-MUTE series + shunt; seven relays), §10, §11, §12. New CR-40 rows. The Hardware Design Calculations are unchanged (Rev. 0.81). **Follow-ups:** the next output-section decisions (DC handling, pad, volume, output buffer, simulation); the coil drivers and their supply (control-stage decision 4); the Front-End Connection Table (K-GIN, K-PIN, K-EQ2, K-EQ1 and K-MUTE relays, G6K pins); the firmware documents (routing tables with K-GIN / K-PIN).

**Rev. 0.81 (Nov 21, 2026):** CR-39 graphic-EQ slider sensing and the sense reference, from the review of the control-stage decisions. **HW-EQ-014** restated: the MCU reads each graphic-EQ slider from a **separate sense element ganged with it under one knob**, and no control or sense signal is put into the audio gangs (the DC pilot of Rev. 0.725 … 0.802 put a 0.5 V DC from the sense reference into the audio cascade; it is removed with its wiper capacitors and its per-unit calibration). **HW-DISP-020** restated: positions are read ratiometrically, the sense tracks and the ADC reference taking the same filtered 3.3 V (was "from a 3.0 V reference"; the REF3030 is removed, absolute readings use the MCU's internal reference). **HW-DISP-021**: the 25 positions are now 10 graphic-EQ sense sliders and 15 parametric-EQ sense gangs. Specifications Rev. 0.81 §4.4 (sense slider Bourns PTA6043-2010DPB103 ganged with the PTA6044 by one knob cap), §5.3, §10.1, §10.2, §10.5, §10.6 (rail-monitoring ADC inputs added: 53 pins), §11, §12; Calculations Rev. 0.81 §15.3. New CR-39 rows. The firmware documents are not edited (follow-up: graphic-EQ positions read like the parametric controls; no pilot averaging or calibration).

**Rev. 0.8 (Nov 21, 2026; decisions of Nov 20, 2026):** CR-37 control stage (MCU), first part (requirements, control-stage decisions 1–3). **HW-MCU-004** no longer states a fixed pin count (it said ≥ 46 while Specifications §10.6 already counted 49): the MCU provides the I/O of Specifications §10.6 plus at least 10 % spare pins; the count is written when the pin map is fixed. **HW-DISP-021** follows the controls: every control position (25: the 10 graphic-EQ DC-pilot sense nodes of HW-EQ-014 and the 15 parametric-EQ sense gangs) reaches the MCU ADC through multiplexers, with at least 2 spare multiplexer inputs (was 19 channels). **HW-IN-013** changed: the RCA/jack relay selects the **jack** when de-energized (was RCA). New **HW-MCU-005**: with the MCU unpowered, in reset or stopped, hardware holds every MCU-driven line in a safe state (muted, bypass, analog source, jack, digital-audio chips in reset, backlight off). New **HW-MCU-006**: every damage-preventing protection works without the MCU, which only reads protection status. New **HW-MCU-007**: SWD and debug-UART headers on the main PCB, inside the chassis. New **HW-MCU-008**: the MCU is held in reset while its 3.3 V supply is out of range. HW-MCU-001 … 003 unchanged. Specifications Rev. 0.8: MCU **STM32G0C1ME** (LQFP80; was the proposed STM32G071RBT6), sense acquisition with 4 × CD74HC4051, an external REF3030 reference, one RC per sense line and 12-bit sampling with 8× oversampling (§10); K-ANA de-energized = jack (§3.1, §3.4, §10.3). New CR-37 rows. The Hardware Design Calculations are unchanged (Rev. 0.781). **Follow-ups:** the firmware documents (Rev. 0.2: source routing with K-ANA de-energized = RCA, safe state "RCA", 19 sense channels, STM32G071RBT6) are not edited; the CD74HC4051 and REF3030 datasheets are to be added; the HW-MCU-004 count is written at control-stage decision 8 (pin map).

**Rev. 0.78 (Nov 21, 2026; decisions of Nov 20, 2026):** CR-36 front-end Stage 3, parametric EQ, second part: the simulation round (parametric-EQ decision 10). No requirement text changes. The noise allocation is kept (16.8 µV(A) at the EQ output; REQ-12 / HW-SYS-002 unchanged): the design was changed instead (OPA1642 integrators, Q network scaled ×0.5 with a 50 kΩ Q pot) and gives 15.3 µV(A) flat (SIM); one band at +12 dB and maximum Q reaches 18.3 µV(A). Stability fixes: 10 pF across each stage summing amplifier's feedback resistor, 22 pF and R\_iso 47 Ω at the re-inverter (it oscillated at ≈ 7.6 MHz). **HW-PEQ-005** stays at ≤ 42 sections, now 12 OPA1612 + 30 OPA1642. Every parametric-EQ requirement (HW-PEQ-001, 002, 006 … 010, HW-EQ-102, 104, 105, HW-GAIN-001) is met in simulation with the final values (`out/stages/peq_final2`). **DEC-15 resolved** for both EQs (E24 capacitors). RISK-11 updated with the simulated noise of both EQs; the CR-36 row of §5 lists the simulations. Specifications Rev. 0.78 §4.5, §4.8, §7.3, §11, §12; Calculations Rev. 0.78 §16 (new). Open: the integrator leak resistor (fit or not), the PTD905 / PTD903 supplier check (DEC-14, RISK-05), the parametric-EQ section of the front-end connection table; firmware follow-ups of Rev. 0.75 unchanged.

**Rev. 0.75 (Nov 21, 2026; decisions of Nov 18, 2026):** CR-36 front-end Stage 3, parametric EQ, first part (requirements and design decisions 1–9; the simulation round, decision 10, follows in the next revision). The parametric EQ grows from 3 to **5 bands** (bass, lows, mid, high, higher), each covering at least a 10:1 range. Gain ±12 dB ± 1 dB with a 0 dB centre detent; **Q defined on the ±12 dB response curve** (f₀ divided by the bandwidth between the half-gain points), 0.5–5; boost/cut mirror ±1 dB; a band at its 0 dB detent stays flat within ±0.5 dB for any frequency and Q setting; **bands combine as a dB sum** (no interaction); left/right tracking set per control (HW-PEQ-001 … 010). HW-PEQ-003 (state-variable filter) removed from the requirements: the band filter is chosen in the Specifications. HW-PEQ-004: 15 controls. HW-PEQ-005 (op-amp budget) reopened and set to ≤ 42 sections. HW-GAIN-001 qualified for stacked parametric bands (running-total clause, as for the graphic EQ). New HW-EQ-105: the same absolute polarity in every EQ mode. HW-EQ-002 refers to HW-PEQ-010 for the parametric controls. DEC-14 and RISK-05 updated (five 5-gang frequency controls). Specifications Rev. 0.75 §4.5 rewritten (state-variable filter, cascade of single-band stages, Bourns PTD905 / PTD903 controls with shaping resistors, dynamic-range scaling, values from an ideal nodal check, op-amp mix), §4.8, §7.3, §10.5, §11, §12. New CR-36 rows. The Hardware Design Calculations are unchanged (Rev. 0.742): the parametric-EQ derivations follow with the simulated values. **Follow-ups:** sense inputs grow to 25 (10 graphic + 15 parametric), more than three CD74HC4051 multiplexers read (control stage, Rev. 0.8 draft); the firmware documents (Rev. 0.2: 19 sense controls, 3-band curve model) are not edited; the front-end round-1 report's parametric-EQ conclusions (3 bands) remain as history.

**Rev. 0.74 (Nov 21, 2026):** CR-38 front-end Stage 3, graphic EQ, completed in simulation. **Part values decided (decision 8):** the E24 capacitors and E96 resistors of Hardware Design Calculations Rev. 0.74 §15.2, 20 kΩ dual-gang sliders, R\_B 13.3 kΩ, 10 pF across each summing amplifier's feedback resistor, DC pilot 60.4 kΩ 0.1 %, wiper capacitors C\_W 10 µF film. **DEC-15 resolved** for the graphic EQ: E24 capacitors. The final simulation round with these values (`simulations/frontend/run_geq_cas.py`, `out/stages/geq_final_cw10`) meets every graphic-EQ requirement except the two known non-compliances, whose figures are updated: **HW-EQ-012** −26 … −32 %, **HW-EQ-016** 1.13 dB at ±6 dB and +1.6 / −3.8 dB at full travel; all ten bands at full boost +15.8 dB (HW-GAIN-001 clause). The node-level headroom check of every op-amp output gives ≥ 2.73 dB for settings inside the HW-GAIN-001 clause (RISK-04). Worst-case output DC from datasheet maxima: ≤ 92 mV at the EQ output, ≤ 27 mV at the Stage 4 input (HW-PA-005 ±50 mV); the same DC errors can shift the slider readings by up to ≈ 18 % of a band's span in the worst case (≈ 0.6 % typical): left open (Specifications §4.4). Requirement wording unchanged; only the simulated figures in the remarks of HW-EQ-012 and HW-EQ-016, the example in HW-GAIN-001, DEC-15, RISK-04 and the CR-38 row of §5 are updated. Specifications Rev. 0.74 §4.4, §11, §12; Calculations Rev. 0.74 §15. The firmware documents are unchanged (follow-ups of Rev. 0.725 still pending).

**Rev. 0.725 (Nov 20, 2026):** CR-38 front-end Stage 3, graphic EQ, second part (CR-36 and CR-37 are held by the parametric-EQ and control-stage drafts, not yet written). **Structure decided: a cascade of ten single-band stages per channel**, each an inverting summing amplifier with its own 2nd-order band-pass filter and the slider between the stage's input and output (exact boost/cut mirror, silent centre, bands stacking as a dB sum); the shared-node structures simulated before (feed-forward, reciprocal, centre-referenced) failed symmetry, noise, input impedance, stacking or stability. **HW-EQ-013** restated for the cascade. Band-pass Q 1.0. **HW-EQ-012** relaxed from ±10 % to ±20 % and kept although the cascade does not meet it (−27 … −33 %, simulated): recorded as a **known non-compliance**. **HW-EQ-016** kept at ±1 dB: met at ±3 dB settings, **known non-compliance** at ±6 dB (1.1 dB) and at full travel (+1.5 / −3.5 dB). **HW-EQ-014** changed: dual-gang sliders, the position read by the MCU without a separate sense gang (no 3-gang slider in the datasheets checked; DC-pilot sensing, Specifications §4.4). **HW-GAIN-001**: graphic-EQ clause (no-clipping guarantee for running totals ≤ +12 dB after each stage). Specifications Rev. 0.725 §4.4, §4.8, §7.3, §11, §12; Calculations Rev. 0.725 §15 (new). New CR-38 rows. Still open for the graphic EQ: part values (proposed), the wiper capacitor of the DC pilot, the final simulation round with a node-level headroom check, decoupling. The firmware documents are unchanged (follow-up: curve model of the cascade, ten positions read from the DC pilot with ≈ 1 s averaging).

**Rev. 0.7 (Nov 15, 2026):** CR-35 front-end Stage 3, graphic EQ, first part (revisions 0.7 … below 0.75 are kept for the graphic EQ, 0.75 … below 0.8 for the parametric EQ). Topology changed from gyrator cells on one summing amplifier to an **interpolating constant-Q** EQ: each band has its own active 2nd-order band-pass filter (multiple-feedback, one op-amp), and the slider sets how much of that band is added or removed. The proposal's problems (simulated in front-end round 1: range against noise, band frequencies drifting up to 25 %, neighbouring boosts adding up to +20 dB) came from all cells loading the same two nodes. **HW-EQ-011** gains a tolerance (±12 dB ± 1 dB). **HW-EQ-012** restated for constant Q (each band's Q varies by ≤ ±10 % between the ±3 dB and ±12 dB settings; the value is set by design). **HW-EQ-013** restated for the new topology. New **HW-EQ-016** (interpolation: two adjacent sliders at the same setting give a response within ±1 dB of that setting between their centres), **HW-EQ-017** (band centres within ±5 %) and **HW-EQ-018** (boost/cut symmetry within ±1 dB). Still open for the graphic EQ: the summing stage and the band Q (being simulated), headroom with several bands boosted, sliders, part values, op-amps and noise share, stability. Specifications Rev. 0.7 §4.4, §7.3, §7.4, §12; Calculations Rev. 0.7 §11 (gyrator cells, superseded). New CR-35 rows. The firmware documents are unchanged (still ten sliders with sense gangs).

**Rev. 0.5.565 (Nov 15, 2026):** CR-34 front-end Stage 2 design (preamp). **HW-EQ-103** restated around its purpose: the preamp's output level changes by no more than ±0.05 dB (20 Hz–20 kHz) between modes and over the whole EQ control range, and the volume control is fed from the same source impedance in every mode. "Load the preamp equally in every mode" could not be met (the pad hangs on the preamp only in bypass, and the EQ controls change the load) and is not needed once the preamp's output is corrected by its feedback. **HW-MODE-002** changed: the mode relays switch the input as well as the output of each EQ, and the input of an unselected EQ is grounded, so the preamp drives one load at a time; the relay arrangement is chosen with the control stage. New **HW-EQ-104**: each EQ presents ≥ 600 Ω to the preamp, 20 Hz–20 kHz, at every control position (the lowest load for which the preamp op-amp's datasheet gives figures). New **HW-FE-003**: the preamp stays stable (phase margin ≥ 45°, no sustained oscillation) into any load from 600 Ω to open circuit in parallel with 0–10 nF. New **HW-FE-004**: DC at the preamp output ≤ ±5 mV on the RCA and DAC paths and ≤ ±12 mV on the jack path, worst case from datasheet maxima. Specifications Rev. 0.5.565 §4, §4.9 (new), §7.3, §11, §12; Calculations Rev. 0.5.565 §5.5 (new). New CR-34 rows. Follow-ups: if the input switching needs more relay coils, the firmware mode-routing table (K-EQ1, K-EQ2) and the GPIO budget (Specifications §10.6) change; this is settled with the control stage. The firmware documents are unchanged.

**Rev. 0.5.560 (Nov 15, 2026):** CR-33 front-end Stage 1 design (the front-end design restarted from the Specifications' proposal, stage by stage). **HW-IN-001** restated: Z\_in ≥ 95 kΩ at 1 kHz and ≥ 30 kΩ up to 20 kHz (nominal 100 kΩ input resistor); "≥ 100 kΩ" could not hold together with the RF filter it also asks for (99 kΩ at 1 kHz, ≈ 33 kΩ at 20 kHz). **HW-IN-014** refers to it. New **HW-IN-015**: block DC from the sources at each analog input (low corner ≤ 0.5 Hz), so a source's DC offset can no longer reach the volume control or Stage 4 (it reopens CR-24's DC-coupled front end; F-04 updated). **REQ-05** now applies to Stage 4 alone (≤ 0.1 Hz); the whole amplifier from its analog inputs is ≤ 0.5 Hz. New **HW-IN-016**: the RCA and jack inputs withstand IEC 61000-4-2 level 4 ESD (±8 kV contact, ±15 kV air) without damage. Specifications Rev. 0.5.560 §3.1, §7.3, §11, §12; Calculations Rev. 0.5.560 §4, §5.1 (front-end clipping limits per op-amp). New CR-33 rows; DEC-26 updated. The firmware documents are unchanged.

**Rev. 0.5.559 (Nov 15, 2026):** Stage 4 thermal cut-off confirmed (the last Stage 4 item of the §4.13 list): HW-THM-005 unchanged, 65 °C ± 3 °C with automatic restart; on a trip the speakers are disconnected by the rail monitor and reconnected through the power-on delay, and the MCU reads "waiting" (Hardware Specifications Rev. 0.5.559 §8.1). Heatsink selected for HW-THM-003 (natural convection, no fan; DEC-21 stands): Fischer Elektronik SK 651 cut to 100 mm, ≈ 0.39 °C/W, only ≈ 2–3 % margin on the 0.40 °C/W need (Hardware Design Calculations Rev. 0.5.559 §8.6); RISK-12 updated; Hardware Specifications §8.1 recommends (optionally) a provision for a slow, quiet fan, to be decided after the heat run. Local supply decoupling added to Stage 4 (Hardware Specifications Rev. 0.5.559 §8.1): low-ESR bulk and HF capacitors on each rail at each output stage, and capacitors across the reference diode strings. The front-end buffer fault (Calculations §14.7 item 5) is deferred to the front-end stage. No requirement text changes. The firmware documents are unchanged.

**Rev. 0.5.558 (Nov 15, 2026):** CR-31 Stage 4 bias fail-safe: new **HW-PROT-011**: continuous current limiting in either channel switches the main converter (±V\_PA) off, latched until a power cycle, within ≤ 100 ms. Some single faults of the bias network (an open Ra, TLA431, BD139 or multiplier base resistor, or the coarse trimmer at zero with its series resistor shorted) leave the bias string open: the output is driven to ≈ +19 … +20 V DC and the lower output MOSFET is held by its current limiter at ≈ 3.1 … 3.8 A with ≈ 46 V across it, ≈ 145–175 W, with no output short (simulated). The DC detection disconnects the speakers, but that does not stop this current; neither does the disconnect of HW-PROT-008. Met by the existing short-circuit detector (it sees any continuous limiting) driving a new shutdown line to the main converter (Hardware Specifications Rev. 0.5.558 §8.2, Hardware Design Calculations Rev. 0.5.558 §13.11). New **HW-PSU-023**: the main converter has a latched shutdown input `PSU_OFF_N` (open drain, active low, ±V\_PA stops within ≤ 50 ms). New **HW-PSU-024**: ±V\_PA starts only ≥ 0.65 s after +12 V is in regulation, so the boot blanking of the shutdown line is over before the rails exist and a bias fault present at power-up is also cut within ≤ 100 ms (without it, up to ≈ 0.7 s). **HW-PSU-014** changed accordingly: +12 V may still fall with ±V\_PA in any order, but at power-up it comes first. The junction of the lower output MOSFET may briefly exceed 150 °C during the trip (estimate ≈ 174–184 °C with the simulated power): accepted (Hardware Design Calculations Rev. 0.5.558 §13.11). An output short (HW-PROT-008) now also switches the rails off. New CR-31 rows in the change-request table and §5; the bias fail-safe is removed from the §4.13 list. The firmware documents are unchanged (the trip still reads as a DC fault on both status lines). **CR-32 speaker-terminal RF immunity (Nov 15, 2026):** new **HW-PROT-012**: with IEC 61000-4-6 conducted RF at 3 V (0.15–80 MHz) on the speaker cable and an IEC 61000-4-3 field of 3 V/m (80 MHz–6 GHz), both 80 % AM at 1 kHz, no damage, no protection trip or latch, normal operation continues, and the demodulated audio at the speaker terminals stays ≤ 89 µV, the whole-system noise at maximum volume (HW-SYS-001). Met without added parts; simulated worst case ≈ 35 µV at 700–900 MHz, 1.8–2.4 GHz not simulated (Hardware Specifications Rev. 0.5.558 §8.2, Hardware Design Calculations Rev. 0.5.558 §13.12). New CR-32 rows; RF immunity removed from the §4.13 list.

**Rev. 0.5.557 (Nov 14–15, 2026):** CR-29 output-MOSFET gate–source clamp: new **HW-PROT-010**: the gate–source voltage of every output MOSFET stays within ±16 V (80 % of ±20 V) under any load, including a short at the speaker terminal with no current limiting. In such a short the simulation drove the IRFP9240 to +26.4 V (Hardware Design Calculations Rev. 0.5.557 §13.10). Met by two back-to-back 12 V Zener diodes from gate to source of each output MOSFET (Hardware Specifications Rev. 0.5.557 §8.1). New CR-29 rows in the change-request table and §5. Stage 4 idle-current measurement point (an item of the §4.13 list): two large test vias per channel, Kelvin-connected across both source resistors in series, read with a multimeter during the bias set-up (Hardware Specifications Rev. 0.5.557 §8.1, Hardware Design Calculations Rev. 0.5.557 §9.6). No requirement text changes; it serves HW-THM-006. Both items are removed from the §4.13 list of Stage 4 items still under review. **Rail fuses and supply over-current shutdown (CR-30, Nov 15, 2026):** new **HW-PSU-022**: the main converter shuts ±V\_PA down on an over-current or short circuit of either rail, above the 10 A × 10 ms music peaks and before the main-PCB rail fuses open, latched until a power cycle; it is the main protection for a short that the Stage 4 current limiter does not stop (a failed limiter, a rail-to-rail short after a MOSFET failure). Backed up by two T 12.5 A 5 × 20 mm fuses, one per rail, at the ±V\_PA entry of the main PCB (Hardware Specifications Rev. 0.5.557 §8.1). The gate stoppers are rated 1 W for the gate-clamp fault (Hardware Design Calculations Rev. 0.5.557 §14.7). Rail fuses removed from the §4.13 list. The firmware documents are unchanged.

**Rev. 0.5.556 (Nov 14, 2026):** CR-28 speaker-terminal ESD protection: new **HW-PROT-009**: the speaker terminals withstand electrostatic discharges per IEC 61000-4-2 level 4 (±8 kV contact, ±15 kV air) without damage, powered or unpowered, with the speakers connected or disconnected. Until now the only TVS of the speaker path sat behind the relay contacts, so the terminals were unprotected while the relay was open. Met by a bidirectional TVS at each speaker terminal block (Hardware Specifications Rev. 0.5.556 §8.2, Hardware Design Calculations Rev. 0.5.556 §13.5). RF immunity of the speaker terminals remains under review. New CR-28 row in §5. Also in this revision (Nov 14, 2026), without new requirement text: output clamp diodes from each Stage 4 output to both rails (item of §4.13; Hardware Specifications Rev. 0.5.556 §8.1), and the DC servo's input checked against over-voltage, which needs no added parts (Hardware Design Calculations Rev. 0.5.556 §12.8). Both are removed from the §4.13 list. The firmware documents are unchanged.

**Rev. 0.5.555 (Nov 13–14, 2026):** CR-25 speaker protection, short drop-outs: HW-PROT-003 now states that after a rail drop-out shorter than ≈ 50 ms the power-on delay may be shorter than HW-PROT-001's, down to ≈ 30 ms. The power-on timer is not emptied at once when a rail drops out, so a short drop-out leaves part of its charge; accepted because the MOSFET switch still breaks and makes the current (HW-PROT-005), the rails are back above the connect threshold and the DC detection stays armed; the effect is an audio gap of ≈ 30 ms to 3 s (Hardware Design Calculations Rev. 0.5.555 §13.6). The same holds for a +12 V drop-out, which the hardware treats like a rail drop-out since Hardware Specifications Rev. 0.5.554. **+12 V line (Nov 14, 2026):** HW-PSU-014 restated as 12 V ± 5 % (including ripple, load regulation, temperature and load steps) and ≥ 150 mA (was ≥ 100 mA, no tolerance). The clause "stays on while ±V\_PA is switched off" is removed: the same supply may switch both lines, and the protection disconnects the speakers safely whatever the order in which +12 V and the rails rise and fall (Hardware Specifications Rev. 0.5.555 §8.2). The worst-case load is ≈ 106 mA, above the old ≥ 100 mA (Hardware Design Calculations Rev. 0.5.555 §13.4; Power Budget Rev. 0.3, PB-2 closed). **Output short circuit (CR-27, Nov 14, 2026):** new **HW-PROT-008**: a short at the speaker terminals, at any drive level and of any duration, causes no damage; every output MOSFET stays within its safe operating area, and the speakers are disconnected within ≤ 100 ms of continuous current limiting, latched until a power cycle like a DC fault; the limit never acts on rated program, nor up to clipping into 4 Ω, 3.2 Ω or 4 Ω at ±45°. Met by a V-I (SOA) current limiter per output MOSFET and an optocoupler-based latched disconnect (Hardware Specifications Rev. 0.5.555 §8.1, §8.2; Hardware Design Calculations Rev. 0.5.555 §13.9). Without it, a simulated short drove ≈ 52 A and ≈ 270 W average into each MOSFET. New CR-27 rows in the change-request table and §5; removed from the §4.13 list of items still under review. (Rev. 0.5.554 changed only the Specifications and Calculations.) The firmware documents are unchanged (a latched short reads as a DC fault on both status lines).

**Rev. 0.5.553 (Nov 12, 2026):** CR-25 status lines (block 5): the three read-only lines to the MCU are named **SPK\_OFF**, **SPK\_FAULT\_L** and **SPK\_FAULT\_R** (were SPK\_ON, SPK\_FAULT\_L, SPK\_FAULT\_R) and all read **high** for "disconnected" or "fault", so a broken line or an unpowered protection reads as a problem, never as "connected, no fault" (Hardware Specifications Rev. 0.5.553 §8.2). Traceability §5 (CR-25 row) updated. No requirement text changes. The firmware documents are unchanged (the three status inputs remain a pending follow-up).

**Rev. 0.5.552 (Nov 12, 2026):** CR-25 timing and latch logic (block 4): the power-on delay of HW-PROT-001 is stated as **3 s nominal (1.5–5.5 s)**. It is set by RC timers and CMOS Schmitt-trigger gates whose thresholds spread widely between parts (Hardware Design Calculations Rev. 0.5.552 §13.6); no requirement depended on its exact value. The firmware documents are unchanged.

**Rev. 0.5.551 (Nov 12, 2026):** CR-25 rail monitor (block 3): the connect threshold of HW-PROT-001 and HW-PROT-003 is stated as **≥ 26.5 V** (nominal 27 V) instead of ≥ 27 V. With a TLA431B reference over its temperature range, 0.1 % dividers and the comparator offset, the threshold lies within 26.53–27.47 V; a literal 27.0 V minimum could not be guaranteed below the rails' 27.5 V low end (Hardware Design Calculations Rev. 0.5.551 §13.2). HW-PSU-021 updated to match, with a follow-up for the power-supply stage: consider 28.2 V ± 0.3 V for more margin above the connect threshold. The firmware documents are unchanged.

**Rev. 0.5.55 (Nov 11, 2026):** HW-PROT-002 trip time for a ±28 V fault relaxed from ≤ 20 ms to **≤ 25 ms** (CR-25 detector design, block 2): with component tolerances, 20 ms left only ≈ 23 % margin against a single full-swing 20 Hz half-wave of program; 25 ms gives ≈ 32 % worst case (Hardware Design Calculations Rev. 0.5.55 §13.1). The extra 5 ms adds ≈ 0.6 J (8 Ω speaker) to ≈ 1.2 J (4 Ω) into the voice coil on such a fault, a few kelvin. The firmware documents are unchanged.

**Rev. 0.5.54 (Nov 11, 2026):** CR-26 board partition: new DEC-30 (resolved): the power supply on its own PCB, linked by cables; every other circuit on one main PCB of two layers (four at most) with components on the top side; the Bluetooth RF section deferred. DEC-11 reopened (the Bluetooth part may change); the "Blocks" entries of DEC-07, DEC-10 and DEC-12 renamed for the new boards. DEC-25 brought in line with Hardware Specifications Rev. 0.5.52 (coarse bias trimmer instead of the select-on-test resistor; pending since then). No requirement text changes. The firmware documents are unchanged (their rear-board and IS2083BM references wait for the Bluetooth decision).

**Rev. 0.5.51 (Nov 9, 2026):** CR-25 Stage 4 speaker protection: new HW-PROT-001 … 007 (3 s power-on delay from both rails ≥ 27 V, DC detection at ±1.5 V latched until a power cycle, disconnection below 24 V with automatic reconnection, galvanic isolation without contact arcing, fail-safe normally-open switching, read-only status to the MCU); power-supply interface requirements HW-PSU-014 (12 V auxiliary line) and HW-PSU-021 (rails 28 V ± 0.5 V); DEC-26 partly resolved. The firmware documents are unchanged (the three new status inputs are a pending follow-up).

**Rev. 0.5.5 (Nov 8, 2026):** CR-24 Stage 4 design completed from simulation round 3, with the round's recommendations taken as decisions: DEC-27 resolved (R\_E 100 Ω, two-pole compensation); REQ-05 restated (−3 dB ≤ 0.1 Hz to > 100 kHz, F-04 resolved); REQ-06 measurement condition stated (input filter bypassed); HW-PA-004 changed to a 1 kΩ Stage 4 input (Rin = Rf = 1 kΩ); new HW-PA-005 (front-end DC at the Stage 4 input ≤ ±50 mV, inside the servo's range); DEC-25 now names the TLA431; RISK-06 and experiment 3 updated with the simulation results. The firmware documents are unchanged (their references to Hardware Requirements Rev. 0.4 are a pending follow-up).

**Rev. 0.5 (Nov 8, 2026):** CR-23 Stage 4 design decisions from simulation rounds 1 and 2: DEC-28 resolved (drivers TTC004B/TTA004B; the MJE15032/MJE15033 alternative dropped), DEC-29 resolved (DC handling by an ESP non-inverting DC servo; coupling capacitors rejected; the Rev. 2.0 servo has a polarity error), new DEC-27 (input-pair emitter degeneration 100 Ω or 220 Ω, decided together with the compensation after simulation round 3). Input-stage details (470 Ω mirror resistors, simple tail current source) are in the Hardware Specifications §8. No requirement changed.

**Rev. 0.4 (Oct 30, 2026):** CR-22 protection layer removed for a from-zero redesign: µPC1237 speaker protector and speaker relay, rail fuses, MOSFET gate Zeners, ground-loop breaker and protection status lines to the MCU deleted; mains-input and SMPS protections moved to the power-supply stage as items to design. Kept: the 65 °C thermal cut-off (HW-THM-005) and protective earth; K-MUTE, DAC soft mute and safe-state pull resistors kept but to be reconsidered. HW-PA-002 superseded, HW-PA-003 and HW-MCU-004 modified, DEC-05 superseded, new §4.13 and DEC-26.

**Rev. 0.3.5 (Oct 30, 2026):** DEC-25 resolved: the temperature-flat part of the bias network is a TL431 shunt reference with a select-on-test resistor, because the VAS current source (cascoded BJT, diode-referenced) drifts ≈ −0.31 %/°C. Two alternative driver pairs recorded (TTC004B/TTA004B or MJE15032/MJE15033, on the PCB) in the Hardware Specifications.

**Rev. 0.3 (Oct 29, 2026):** CR-21 thermal design: operating ambient 0–35 °C; both channels' output MOSFETs, bias-sensing transistors and the thermal cut-off on one shared heatsink; heatsink ≤ 55 °C in normal use, natural convection (DEC-21 resolved); MOSFET junction ≤ 125 °C; 65 °C hardware cut-off that switches off the power-amp rails (replaces the Rev. 2.0 80 °C switch; F-07 resolved); idle-current drift ≤ ±10 % with a fail-safe bias trim. New HW-THM-001 … 006, DEC-25, RISK-12; HW-PA-003 modified. All derivations moved to the new Hardware Design Calculations document. Speaker-relay action and MCU status on a thermal trip are deferred to the protection review (DEC-05).

**Rev. 0.2.5 (Oct 29, 2026):** CR-20 audio performance budget (DEC-18 resolved): SNR ≥ 100 dB(A) in bypass and with the EQ; residual noise ≤ 30 µV(A); front-end THD+N and SMPTE IMD ≤ 0.002 %; whole-system (input to speaker) THD+N, IMD, SNR and slew-rate limits. New REQ-12, HW-FE-001/002, HW-SYS-001 … 008, RISK-11.

**Rev. 0.2 (Oct 29, 2026):** CR-19 gain structure: Stage 4 gain raised to 26 dB (×20); maximum input 2 V RMS (2.83 V peak) with Stage 1 and Stage 2 at unity gain (DEC-03 resolved, F-03 closed); front-end rails raised from ±15 V to ±17 V for headroom; −12 dB pad between the EQ and the volume control; master volume position confirmed; jack input given +6 dB local gain (1 V RMS maximum); DAC full scale set to 2.0 V RMS. New HW-GAIN-002 … 005, HW-IN-014, HW-PSU-013; HW-GAIN-001, HW-IN-003, HW-DAC-003, HW-PSU-011 modified. REQ-06 margin note corrected to the full ±28 V swing.

**Rev. 0.1 (Oct 29, 2026):** revision scheme reset to 0.x; CR-18 lowers the rated power to 10 W / 8 Ω and 20 W / 4 Ω with the ±28 V rails kept as headroom, fixes the Class A idle current at 450 mA (DEC-04 resolved) and adds THD+N and IMD requirements (REQ-07, REQ-11, HW-DIST-001 … 005).

**Legacy Rev. 3.1:**

- Requirements and specifications split into separate documents.
- **Two analog inputs:** the RCA pair is kept and a 3.5 mm stereo jack is added (DEC-02 resolved; new HW-IN-004, HW-IN-013; HW-IN-011 now a four-position source selector).
- **Bluetooth:** the Microchip IS2083BM chip, mounted directly on the product PCB, is confirmed; modules are excluded (DEC-11 resolved).
- New decision DEC-24: front or rear position of the jack.

### 0.2 Status legend and identifiers

| Tag | Meaning |
| --- | --- |
| **CONF** | Carried over unchanged from Rev. 2.0 and still valid |
| **MOD** | Rev. 2.0 requirement changed |
| **NEW** | New requirement in the initial scope |
| **PROP** | Proposed value, to be confirmed by analysis or measurement |
| **FUT** | Future extension, documented only |
| **OPEN** | Blocked by a decision (DEC-xx) or missing information |
| **SUPERSEDED** | Rev. 2.0 content replaced |

Rev. 2.0 IDs REQ-01 … REQ-10 are kept; REQ-11 (IMD, CR-18) extends that top-level performance list. New hardware requirements use `HW-<AREA>-nnn`; decisions `DEC-nn`; risks `RISK-nn`; review findings `F-nn`.

### 0.3 Change requests

| CR | Requested change | Requirements |
| --- | --- | --- |
| CR-01 | Z-buffer, preamp and analog EQ on one PCB section | HW-PCB |
| CR-02 | Inputs: analog, Bluetooth, optical S/PDIF | HW-IN, HW-BT, HW-SPDIF, HW-DAC |
| CR-03 | Stereo EQ, shared controls, independent L/R paths | HW-EQ-001/002 |
| CR-04 | Four-position EQ selector | HW-MODE |
| CR-05 | 10-band graphic EQ | HW-EQ-010 … 015, 101 … 103 |
| CR-06 | Analog parametric EQ | HW-PEQ |
| CR-07 | Automatic digital EQ: documentation only | HW-MODE-003, HW-ADC |
| CR-08 | Bode-style calculated-response display | HW-DISP |
| CR-09 | ADC only if the future digital path is enabled | HW-ADC |
| CR-10 | Op-amp review | HW-OPA |
| CR-11 | Low-noise switching supply | HW-PSU, HW-PA-001 |
| CR-12 | Study of power-amp rail regulation | HW-PSU-020 |
| CR-13 | Microcontroller control layer | HW-MCU, HW-PA-003 |
| CR-14 | Discrete ICs only: no SoC boards, dev boards or modules | HW-CMP-001 |
| CR-15 | Incomplete-stage review | Hardware Specifications §12 |
| CR-16 | Keep RCA, add 3.5 mm jack (two analog inputs) | HW-IN-001 … 004, 011, 013 |
| CR-17 | Bluetooth as a chip on the PCB, not a module | HW-BT-006, HW-CMP-001 |
| CR-18 | Lower the rated output power to 10 W / 8 Ω and 20 W / 4 Ω while keeping the ±28 V rails as headroom, fix the Class A idle current at 450 mA, and specify THD+N and IMD | REQ-02, REQ-03, REQ-04, REQ-07, REQ-11, HW-DIST-001 … 005, HW-PSU-001 |
| CR-19 | Gain structure: Stage 4 at the 26 dB industry gain, 2 V RMS (2.83 V peak) sources without clipping at full EQ boost, front-end rails raised for headroom, pad before the volume control, local gain for the jack input | HW-GAIN-001 … 005, HW-IN-003, HW-IN-014, HW-DAC-003, HW-PSU-011, HW-PSU-013 |
| CR-20 | Audio performance budget: SNR, front-end distortion, and total THD, IMD, SNR and slew rate for the whole audio system | REQ-12, HW-FE-001/002, HW-SYS-001 … 008 |
| CR-21 | Thermal design: shared heatsink for both channels, temperature limits, 65 °C cut-off of the power-amp rails, thermally stable bias with a fail-safe trim | HW-THM-001 … 006, HW-PA-003 |
| CR-22 | Remove the protection layer of uncertain origin and redesign every protection from zero; mains-input and SMPS protections designed in the power-supply stage | §4.13, HW-PA-002 (superseded), HW-PA-003, HW-MCU-004, DEC-26 |
| CR-23 | Stage 4 design from simulation rounds 1 and 2: input-pair degeneration (two options), mirror resistors, simple tail current source, driver pair, DC handling | REQ-05 (F-04), REQ-07, REQ-08, HW-DIST-001 … 003, DEC-27, DEC-28, DEC-29 |
| CR-24 | Complete the Stage 4 design from simulation round 3: compensation and input-pair degeneration, input filter, input and feedback network, driver resistor, bias network and its set-up, output networks, servo op-amp; restate REQ-05 and the REQ-06 test condition | REQ-05, REQ-06, REQ-07, REQ-08, REQ-11, HW-PA-004, HW-PA-005, HW-DIST-001 … 005, HW-THM-006, DEC-25, DEC-27, RISK-06 |
| CR-25 | Stage 4 speaker protection: power-on delay, DC detection, rail monitoring, hybrid relay + MOSFET switch, status to the MCU | HW-PROT-001 … 007, HW-PSU-014, HW-PSU-021, DEC-26 |
| CR-26 | Board partition: power supply on its own PCB; every other circuit on one two-layer main PCB; Bluetooth RF section deferred (the part may change) | DEC-30, DEC-11, HW-PCB-001 … 006 |
| CR-27 | Stage 4 output short-circuit protection: SOA current limiter per output MOSFET and a latched disconnect | HW-PROT-008, DEC-26 |
| CR-28 | Stage 4 speaker-terminal ESD protection: IEC 61000-4-2 level 4 at the speaker terminals | HW-PROT-009, DEC-26 |
| CR-29 | Stage 4 output-MOSFET gate–source clamp | HW-PROT-010, DEC-26 |
| CR-30 | Stage 4 rail fuses and supply over-current shutdown | HW-PSU-022, DEC-26 |
| CR-31 | Stage 4 bias fail-safe: continuous current limiting switches the main converter off, latched | HW-PROT-011, HW-PSU-023, HW-PSU-024, DEC-26 |
| CR-33 | Front-end Stage 1 design: input DC blocking, input-connector ESD, input impedance qualified with frequency, per-op-amp clipping limits | HW-IN-001, HW-IN-014 … 016, REQ-05, HW-GAIN-001, DEC-26 |
| CR-32 | Stage 4 speaker-terminal RF immunity: IEC 61000-4-6 3 V and IEC 61000-4-3 3 V/m, demodulated audio ≤ 89 µV | HW-PROT-012, DEC-26 |
| CR-34 | Front-end Stage 2 design: preamp output isolation and capacitive-load stability, EQ input and output selection, minimum EQ input impedance, preamp DC limit; HW-EQ-103 restated | HW-EQ-103, HW-EQ-104, HW-MODE-002, HW-FE-003, HW-FE-004 |
| CR-35 | Front-end Stage 3 graphic EQ, first part: interpolating constant-Q topology with active 2nd-order band-pass filters; range tolerance, constant Q, interpolation, band accuracy, boost/cut symmetry | HW-EQ-011, HW-EQ-012, HW-EQ-013, HW-EQ-016 … 018 |
| CR-36 | Front-end Stage 3 parametric EQ, first part: five bands, gain tolerance and centre detent, Q defined on the response curve, boost/cut mirror, silent centre, no band interaction, per-control L/R tracking, headroom with stacked bands, equal polarity in every mode | HW-PEQ-001 … 010, HW-EQ-002, HW-GAIN-001, HW-EQ-105 |
| CR-37 | Control stage (MCU), first part: I/O count with spare instead of a fixed number, 25 sense channels plus spare multiplexer inputs, jack as the de-energized input, hardware safe state with the MCU dead, protections independent of the MCU, programming and debug access, supply supervision | HW-MCU-004 … 008, HW-DISP-021, HW-IN-013 |
| CR-38 | Front-end Stage 3 graphic EQ, second part: cascade of single-band stages, constant-Q limit relaxed and kept as a known non-compliance, interpolation kept as a known non-compliance above ±3 dB, slider position read without a sense gang, headroom clause | HW-EQ-012 … 014, HW-EQ-016, HW-GAIN-001 |
| CR-39 | Graphic-EQ slider sensing without anything in the audio gangs (ganged sense slider, DC pilot removed); ratiometric sense reading from a filtered supply (REF3030 removed) | HW-EQ-014, HW-DISP-020, HW-DISP-021 |
| CR-40 | Front-end output section, first part: signal relays chosen for every signal switching point (DEC-13), mode routing with four switching points, volume control, series + shunt mute, DC change at the speaker, output-buffer drive | HW-MODE-002, HW-VOL-001, HW-MUTE-001, HW-MUTE-002, HW-FE-005, HW-FE-006, DEC-13 |

## 1. Product definition and intended use

The product is a 2.0 stereo integrated amplifier that drives one pair of passive 4 Ω or 8 Ω loudspeakers from an RCA, 3.5 mm jack, Bluetooth or optical source, with switchable analog tone shaping. Fidelity takes priority over raw power (Rev. 2.0 §1, CONF).

### 1.1 Required answers

| Question | Answer | Basis |
| --- | --- | --- |
| What does the product do? | Accepts a line-level stereo signal from one of four sources (RCA, 3.5 mm jack, Bluetooth, optical), optionally equalizes it in the analog domain, and amplifies it to drive passive loudspeakers. It displays the calculated EQ response. | Rev. 2.0 §1 + CR-02, CR-04, CR-08 |
| Primary function | High-fidelity stereo power amplification (≥ 10 W RMS/ch into 8 Ω, ≥ 20 W into 4 Ω, Class A to ≈ 3.2 W into 8 Ω, THD+N ≤ 0.005 %, IMD ≤ 0.01 % SMPTE / ≤ 0.005 % CCIF). | REQ-01 … REQ-04, REQ-07, REQ-11 (CR-18) |
| Intended users | Listeners using the amplifier for domestic listening and critical multimedia listening, including connecting a television over optical. Advanced users who want manual parametric adjustment. | Rev. 2.0 §1 "escucha doméstica y multimedia crítica"; CR-02 (televisions), CR-06 (advanced adjustment) |
| Problem solved | One unit replaces a separate preamp, tone control/EQ, Bluetooth receiver, optical DAC and power amplifier, while keeping a low-distortion discrete analog signal path. | Inferred from combined requirements; no market study exists |

No target market, price point, sales volume or certification region is stated in the source documentation; these are recorded as **DEC-01** (§6).

### 1.2 Operating environment and interaction model

- **Environment (CONF/OPEN):** indoor domestic use, ambient 0–35 °C (HW-THM-001). Humidity, mains voltage/frequency and safety-certification region are not specified (DEC-01).
- **Interaction (NEW):** all user control is local and physical: a four-position source selector, a four-position EQ-mode selector, 10 graphic-EQ sliders, parametric-EQ knobs, a volume knob, a display and status LEDs. No remote control, app, network interface or field firmware update is required (none is justified by the product requirements).
- **Loads (CONF):** passive loudspeakers, 4 Ω and 8 Ω. Headphone output and 2.1 subwoofer output remain discarded (Rev. 2.0 §1).

### 1.3 Feature scope classification

| Feature | Classification |
| --- | --- |
| Stereo power amplifier Stage 4 | CONF (initial scope); its protections are redesigned from zero (§4.13) |
| High-Z buffer, fixed-gain preamplifier, volume, output buffer | CONF / MOD (initial scope) |
| Analog inputs: RCA pair and 3.5 mm jack | CONF (RCA) + NEW (jack), initial scope |
| Bluetooth and optical S/PDIF inputs, DAC | NEW (initial scope) |
| Four-position EQ-mode selector; modes 1–3 | NEW (initial scope) |
| 10-band graphic EQ | MOD of REQ-10 (initial scope) |
| Parametric EQ, 3 bands | NEW (initial scope, band count PROP) |
| Calculated-response Bode display | NEW (initial scope) |
| Microcontroller control layer | NEW (initial scope) |
| Low-noise switching power supply | MOD of Stage 5 (initial scope, PROP design) |
| Automatic digital EQ (selector position 4) | FUT — documented only, not implemented |
| Measured-response display, room-correction microphone | FUT |
| Dynamic limiter | Postponed (Rev. 2.0, unchanged) |

## 2. Review of Rev. 2.0

Four of the ten Rev. 2.0 requirements remain valid as written; REQ-05 was reworded (CR-24), REQ-10 is modified, CR-18 modifies REQ-02, REQ-03, REQ-04 and REQ-07 (lower rated power, fixed idle current, defined distortion test conditions) and adds REQ-11 (IMD). Nine findings were recorded; F-01, F-03, F-04, F-05 and F-06 are now resolved, and the others still need decisions before schematic capture.

### 2.1 Disposition of Rev. 2.0 requirements

| ID | Parameter | Disposition | Note |
| --- | --- | --- | --- |
| REQ-01 | 2.0 independent stereo | CONF | Applies to every new stage: no L/R summing anywhere |
| REQ-02 | ≥ 10 W RMS/ch, 8 Ω, both channels driven, THD+N ≤ 0.005 % at 1 kHz | MOD (CR-18) | Was ≥ 25 W. Rated swing 12.6 V peak, 1.6 A peak; the ±28 V rails allow ≈ 20 V peak, ≈ 4 dB of headroom above rated power. Test conditions in §4.9 |
| REQ-03 | ≥ 20 W RMS/ch, 4 Ω, Ipeak 3.2 A, THD+N per HW-DIST-003 | MOD (CR-18) | Was ≈ 50 W / 5 A. Same 12.6 V peak rated swing as REQ-02, same headroom; closes F-05 |
| REQ-04 | Class A to ≈ 3.2 W / 8 Ω (≈ 1.6 W / 4 Ω), Iidle 450 mA per channel | MOD (CR-18) | DEC-04 resolved; closes F-06. Push-pull Class A limit P = 2·Iq²·R\_L |
| REQ-05 | Stage 4: −3 dB from ≤ 0.1 Hz to > 100 kHz, into 8 Ω and 4 Ω. Whole amplifier from the analog inputs: low corner ≤ 0.5 Hz (HW-IN-015) | MOD (CR-24; CR-33) | Restated from "0 Hz": the DC servo sets a sub-hertz low corner by design (F-04 closed). Rev. 0.5.560: the input DC-blocking capacitors set the whole amplifier's low corner (0.34 Hz). Simulated: 0.0725 Hz to 219 kHz (8 Ω), 182 kHz (4 Ω) |
| REQ-06 | Slew rate ≥ 40 V/µs, measured on Stage 4 with its input filter bypassed | MOD (CR-24) | Margin ≈ 3.2× over the 12.6 V/µs need at the full ±28 V swing, 20 V peak at 100 kHz (Hardware Specifications §7.1). With the input filter in place the edges are set by the filter (≈ 222 kHz with the buffer's source resistance) and the whole-system limit is HW-SYS-008. Simulated: +43 / −59 V/µs bypassed, +36 / −39 V/µs with the filter |
| REQ-07 | THD+N ≤ 0.005 % at 1 kHz, 10 W, 8 Ω | MOD (CR-18) | Test conditions added (§4.9); companion limits HW-DIST-001 … 005. Applies to the power stage; whole-system limits in REQ-12 |
| REQ-08 | Output DC offset ≤ ±5 mV | CONF | — |
| REQ-09 | Input impedance ≥ 100 kΩ | CONF | Both analog inputs (RCA and jack); DAC path is internal |
| REQ-10 | EQ ±12 dB, 5 ISO bands | MOD | Now 10 bands (HW-EQ-010); ±12 dB kept |
| REQ-11 | IMD ≤ 0.01 % SMPTE (60 Hz + 7 kHz, 4:1) and ≤ 0.005 % CCIF (19 + 20 kHz, 1:1), at the 10 W / 8 Ω peak level | NEW (CR-18) | Applies to the power stage; detailed limits and conditions HW-DIST-004/005 (§4.9). Whole-system limits in REQ-12 |
| REQ-12 | Whole audio system, input to speaker terminals: SNR ≥ 100 dB(A) in every EQ mode, THD+N ≤ 0.007 %, IMD ≤ 0.012 % SMPTE / ≤ 0.007 % CCIF, slew rate ≥ 25 V/µs | NEW (CR-20) | Detailed limits and conditions HW-SYS-001 … 008 (§4.11); front-end limits HW-FE-001/002 |

Rev. 2.0 stage descriptions keep their status: Stage 1 buffer and Stage 2 preamp CONF (op-amp choice and Stage 2 gain MOD); Stage 3 5-band EQ SUPERSEDED by the 10-band graphic and parametric EQs; volume and output buffer CONF; Stage 4 CONF except its idle current (CR-18) and closed-loop gain (CR-19); Stage 5 linear supply SUPERSEDED by the SMPS; star-ground scheme CONF and extended. Their designs are in the Hardware Specifications.

### 2.2 Inconsistencies and gaps found

| ID | Finding | Impact | Resolution path |
| --- | --- | --- | --- |
| F-01 | Rev. 2.0 shows an **RCA** input; the change request calls it the existing **stereo jack**. | Connector, panel layout | Resolved: both — RCA kept, 3.5 mm jack added (DEC-02, CR-16) |
| F-02 | REQ-10 lists 5 bands; CR-05 requires 10. Rev. 2.0 gyrator values (Q ≈ 3.9 at 63 Hz) suit 5 bands, not octave spacing. | Stage 3 redesign | Superseded by HW-EQ-010 … 015 |
| F-03 | **Gain staging.** Preamp gain is ×3 (+9.5 dB) and the EQ (+12 dB boost) sits *before* the volume control. A 1 V RMS source becomes 3 V RMS, then up to 12 V RMS at a boosted band — above the 9.54 V RMS swing on ±15 V. A 2 V RMS DAC source clips at +3.6 dB boost. | Audible clipping in modes 2 and 3 | Resolved by CR-19 (DEC-03): Stage 2 ×1, 2 V RMS maximum input, front-end rails ±17 V; ≈ 2.8 dB margin at +12 dB boost (HW-GAIN-001); volume stays after the EQ (HW-GAIN-005) |
| F-04 | REQ-05 claims flat response to 0 Hz, but the DC servo (1 MΩ, 1 µF) removes DC by design, creating a sub-hertz high-pass corner. The DC-coupled front end also passes any source DC offset to Stage 4. | Spec wording, servo range | **Resolved (CR-24):** REQ-05 restated as −3 dB ≤ 0.1 Hz (simulated 0.0725 Hz with the ESP servo); the servo nulls up to ≈ 65 mV of DC from the front end (Stage 4 Simulation Report, Round 3, §10.8), and HW-PA-005 keeps the front end within ±50 mV. Rev. 0.5.560 (CR-33): DC-blocking capacitors at the analog inputs (HW-IN-015) stop the source's DC; only the front end's own op-amp offsets remain |
| F-05 | 50 W into 4 Ω needs 20 V peak at 5 A. From ±28 V unregulated rails, the source-follower output stage loses gate drive headroom (V\_GS at 5 A), 1.65 V across the 0.33 Ω source resistor and driver drops, plus rail sag under load. | REQ-03 may not be met | Resolved by CR-18: rated 20 W into 4 Ω needs only 12.6 V peak at 3.2 A, well inside ±28 V; the remaining swing is headroom for transients, not a rated figure (Hardware Specifications §9.6) |
| F-06 | Rev. 2.0 §1 says Class A to 9 W at 750 mA with a "base adjustment of 100 mA". At ±28 V, 750 mA idle is ≈ 42 W per channel (84 W total) of continuous dissipation, which the 120–160 VA transformer cannot sustain alongside 2 × 50 W. | Heatsink, PSU sizing | Resolved: DEC-04 sets 450 mA per channel, ≈ 25 W per channel (≈ 50 W total) at ±28 V |
| F-07 | The 80 °C bimetallic switch has no stated action (what it interrupts). The µPC1237 has no stated interface to any controller. | Protection behaviour | Thermal part resolved by CR-21: a 65 °C cut-off switches off the power-amp rails (HW-THM-005). The µPC1237 and the speaker relay were removed in Rev. 0.4 (CR-22); speaker protection is redesigned from zero (DEC-26) |
| F-08 | Rev. 2.0 allows TL072 as an alternative in Stage 1. Its input noise is ≈ 2× OPA2134's. | Noise floor | Drop TL072 from the audio path (HW-OPA-001) |
| F-09 | No mains voltage, mains frequency or safety region is stated. | SMPS input stage, certification | DEC-01 |

## 3. Required audio signal paths

Every source shall end up as a line-level analog signal at the common front end, so all four sources pass through the same Z-buffer, preamp, EQ section and power amplifier (HW-DAC-010). Digital processing in the initial scope is limited to Bluetooth decoding, S/PDIF decoding and one DAC; no ADC is in any implemented path (HW-ADC-001). L and R shall stay separate at every stage (REQ-01, HW-EQ-001).

### 3.1 Path segments

| Segment | Stages (each L and R) | Domain |
| --- | --- | --- |
| **A1 — RCA** | RCA pair → RF filter → analog-input selection (RCA) → source selection (analog) | Analog |
| **A2 — 3.5 mm jack** | Jack → RF filter → jack gain (+6 dB) → analog-input selection (jack) → source selection (analog) | Analog |
| **B — Bluetooth** | Antenna → IS2083BM chip (A2DP decode) → I²S → stream selection → DAC → level pad → source selection (digital) | Digital up to the DAC, then analog |
| **C — Optical** | TOSLINK receiver → S/PDIF decoder → I²S → stream selection → DAC → level pad → source selection (digital) | Digital up to the DAC, then analog |
| **F — Front end** | Z-buffer (×1) → preamp (×1) | Analog |
| **E1 — Bypass** | No EQ stage in the path | Analog |
| **E2 — Graphic EQ** | 10-band analog graphic EQ | Analog |
| **E3 — Parametric EQ** | 5-band analog parametric EQ (Rev. 0.75, CR-36) | Analog |
| **E4 — Position 4** | Same path as E1 (DEC-06) | Analog |
| **P — Power** | Pad (−12 dB) → volume → output buffer → mute → Stage 4 (26 dB) → loudspeakers (speaker protection to be redesigned, DEC-26) | Analog |

### 3.2 Matrix: input × EQ selector position

| Input | Pos. 1 Bypass | Pos. 2 Graphic | Pos. 3 Parametric | Pos. 4 Auto digital (not implemented) |
| --- | --- | --- | --- | --- |
| RCA | A1 → F → E1 → P · all analog · **implemented** | A1 → F → E2 → P · **implemented** | A1 → F → E3 → P · **implemented** | A1 → F → E1 → P · "not implemented" notice · **no processing** |
| 3.5 mm jack | A2 → F → E1 → P · all analog · **implemented** | A2 → F → E2 → P · **implemented** | A2 → F → E3 → P · **implemented** | A2 → F → E1 → P · notice · **no processing** |
| Bluetooth | B → F → E1 → P · **implemented** | B → F → E2 → P · **implemented** | B → F → E3 → P · **implemented** | B → F → E1 → P · notice · **no processing** |
| Optical | C → F → E1 → P · **implemented** | C → F → E2 → P · **implemented** | C → F → E3 → P · **implemented** | C → F → E1 → P · notice · **no processing** |

All 16 cases are verified by the mode-routing completion criterion in the Hardware Specifications §12.

### 3.3 Future digital path (FUT, not implemented)

A future automatic EQ would insert a DSP between stream selection and the DAC for B and C (no ADC needed), and an ADC after the front end for A1 and A2, plus a measurement-microphone input. None of this hardware is required in the initial scope.

## 4. Hardware requirements register

Every hardware requirement in one place, each with the method that closes it: **T** test, **M** measurement, **A** analysis/simulation, **I** inspection. Top-level performance requirements REQ-01 … REQ-11 are in §2.1. The Hardware Specifications section that meets each group is named in its heading.

### 4.1 PCB and construction (Spec §2, §10.7)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-PCB-001 | Place the Z-buffer, preamp, graphic EQ and parametric EQ in one analog zone of one PCB, with one-directional signal flow | NEW | I |
| HW-PCB-002 | Place each shared control's L and R networks beside it, mirrored | PROP | I |
| HW-PCB-003 | Feed and return relay coils and drivers from the control zone, not the analog zone | NEW | I |
| HW-PCB-004 | Route control-sense traces away from audio stages, RC-filtered | NEW | I |
| HW-PCB-005 | Use shielded twisted pair for inter-board audio, shield bonded at the receiver | PROP | I |
| HW-PCB-006 | Achieve L↔R crosstalk ≥ 70 dB and unselected-to-selected input crosstalk ≥ 80 dB at 10 kHz | PROP (DEC-08) | M |
| HW-CMP-001 | Use individual ICs and discrete components only: no development boards, carrier boards, pre-assembled modules or open-frame supplies | NEW | I (BOM review) |

### 4.2 Inputs and source selection (Spec §3)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-IN-001 | Provide an RCA stereo input pair with an RF filter (1 kΩ + 220 pF) per channel and Zin ≥ 95 kΩ at 1 kHz and ≥ 30 kΩ up to 20 kHz (nominal 100 kΩ input resistor) | CONF; MOD Rev. 0.5.560 (CR-33) | M |
| HW-IN-002 | Provide exactly two analog inputs: the RCA pair (HW-IN-001) and a 3.5 mm stereo jack (HW-IN-004) | NEW (DEC-02 resolved) | I |
| HW-IN-003 | Accept 2 V RMS (2.83 V peak) maximum on the RCA input and 1 V RMS maximum on the jack, without clipping at +12 dB EQ boost (HW-GAIN-001) | NEW (CR-19, DEC-03 resolved) | A, M |
| HW-IN-004 | Provide a 3.5 mm TRS stereo jack (tip L, ring R, sleeve ground) with the same Zin and RF filter as the RCA input; panel position per DEC-24 | NEW | M, I |
| HW-IN-010 | Select between the analog-input path and the DAC output with a signal relay whose de-energized state is analog | NEW | T |
| HW-IN-011 | Provide a four-position source selector (RCA, Jack, Bluetooth, Optical) read by the MCU as one-hot lines | NEW (MOD from 3-position) | T |
| HW-IN-012 | Mute before any source change and unmute only after switching has settled | NEW | T, M |
| HW-IN-013 | Select between RCA and jack with a signal relay whose de-energized state is the **jack**; no automatic jack detection | NEW; MOD Rev. 0.8 (CR-37, de-energized state was RCA; user decision with HW-MCU-005) | T |
| HW-IN-014 | Amplify the jack input by +6 dB ± 0.2 dB before the input selection, keeping the input impedance of HW-IN-001, so a 1 V RMS portable source reaches the 2 V RMS line level | NEW (CR-19); MOD Rev. 0.5.560 | M |
| HW-IN-015 | Block DC at each analog input (RCA, jack), so no DC from a source reaches the front end, with the low-frequency −3 dB point ≤ 0.5 Hz | NEW (CR-33) | A, M |
| HW-IN-016 | Withstand electrostatic discharges at the RCA and jack inputs (signal contacts) per IEC 61000-4-2 level 4 (±8 kV contact, ±15 kV air) without damage, powered or not; normal operation continues afterwards (a click during the discharge is allowed) | NEW (CR-33) | T |

### 4.3 Bluetooth (Spec §3.2)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-BT-001 | Act as an A2DP sink and AVRCP target; call profiles disabled | NEW | T |
| HW-BT-002 | Decode SBC and AAC | NEW | T |
| HW-BT-003 | Output I²S with the Bluetooth chip as clock host at 44.1/48 kHz, 16/24-bit | NEW | T |
| HW-BT-004 | Be controlled by the MCU over UART with hardware flow control, plus reset and status lines | NEW | T |
| HW-BT-005 | Use an antenna and matching network per the chip vendor's reference design, clear of the steel chassis | NEW (DEC-07) | M |
| HW-BT-006 | Implement Bluetooth with the Microchip IS2083BM chip soldered on the product PCB; no Bluetooth module | NEW (DEC-11 resolved) | I |

### 4.4 Optical and DAC (Spec §3.3–3.4, §6)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-SPDIF-001 | Receive optical S/PDIF with a TOSLINK receiver rated for 192 kHz streams | NEW | I, T |
| HW-SPDIF-002 | Decode S/PDIF with clock recovery, I²S output and error flags | NEW | T |
| HW-SPDIF-003 | Play two-channel LPCM, 32–192 kHz, 16–24 bit | NEW | T |
| HW-SPDIF-004 | Mute non-PCM streams and allow the user to be told to select PCM | NEW | T |
| HW-SPDIF-005 | Report decoder status to the MCU (I²C + interrupt) | NEW (DEC-12) | T |
| HW-DAC-001 | Convert the selected digital stream with one stereo DAC | NEW | T |
| HW-DAC-002 | Select the Bluetooth or optical I²S stream under MCU control | NEW | T |
| HW-DAC-003 | Scale the DAC output so 0 dBFS gives 2.0 V RMS ± 0.5 dB at K-SRC, equal to the RCA maximum | NEW (CR-19) | M |
| HW-DAC-010 | Perform D/A conversion before the common analog front end | NEW | I |
| HW-ADC-001 | Contain no audio ADC in the initial scope | NEW | I |
| HW-ADC-002 | Contain no DSP in the initial scope | NEW | I |
| HW-ADC-003 | Keep audio samples out of the MCU | NEW | I |

### 4.5 Equalization and mode selection (Spec §4)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-EQ-001 | Never sum L and R | NEW (REQ-01) | I, M |
| HW-EQ-002 | Track L and R of each shared control within 1 dB (parametric EQ: see HW-PEQ-010) | PROP (DEC-14); note added Rev. 0.75 (CR-36) | M |
| HW-EQ-010 | Provide 10 graphic bands at 31.5, 63, 125, 250, 500 Hz, 1, 2, 4, 8, 16 kHz | MOD (REQ-10) | M |
| HW-EQ-011 | Provide ±12 dB ± 1 dB per band at full slider travel, with a 0 dB centre detent | MOD (REQ-10); MOD Rev. 0.7 (CR-35) | M |
| HW-EQ-012 | Give each band a constant bandwidth: its Q varies by no more than ±20 % between the ±3 dB and ±12 dB settings (the Q value is set by the design) | PROP; MOD Rev. 0.7 (CR-35, was Q ≈ 1.8 ± 20 % at full boost/cut, proportional Q); MOD Rev. 0.725 (CR-38, was ±10 %). **Known non-compliance:** the cascade (Spec §4.4) gives −26 … −32 % (SIM, Q 1.0, final values, Rev. 0.74); recorded, not met | A, M |
| HW-EQ-013 | Implement the graphic EQ as a cascade of ten single-band stages, each with one active 2nd-order band-pass filter, one network per channel | MOD Rev. 0.7 (CR-35, was gyrator cells); MOD Rev. 0.725 (CR-38, was "an interpolating constant-Q equalizer with one active 2nd-order band-pass filter per band") | A, I |
| HW-EQ-014 | Use 10 shared physical sliders (one audio gang per channel); the MCU reads each slider's position for the display from a separate sense element moved by the same knob, and no control or sense signal (DC, pilot or other) is put into the audio gangs | PROP; MOD Rev. 0.725 (CR-38, was "each with a sense gang"; position read from the audio gang by a DC pilot); MOD Rev. 0.81 (CR-39: DC pilot removed; sense slider ganged with the audio slider under one knob cap, Spec §4.4) | I, T |
| HW-EQ-015 | Use film/C0G ±2 % capacitors and 0.1 % resistors where they set frequency | PROP | I |
| HW-EQ-016 | With two adjacent sliders at the same setting, keep the response between their centre frequencies within ±1 dB of that setting (interpolation) | NEW (CR-35). **Known non-compliance** (Rev. 0.725, CR-38): met at ±3 dB settings (≤ 0.67 dB, SIM); 1.13 dB at ±6 dB and +1.6 / −3.8 dB at full travel (Q 1.0, final values, Rev. 0.74, Spec §4.4); recorded, not met | A, M |
| HW-EQ-017 | Keep each band's centre frequency within ±5 % of its nominal value | NEW (CR-35) | A, M |
| HW-EQ-018 | Make boost and cut mirror images: a cut and the equal boost of the same band differ by no more than ±1 dB in shape (boost + cut within ±1 dB, 20 Hz–20 kHz) | NEW (CR-35) | A, M |
| HW-EQ-101 | In bypass, keep only buffer, preamp, pad, volume and output buffer in the path | NEW | I, M |
| HW-EQ-102 | Make bypass gain equal flat-EQ gain within ±0.5 dB | PROP | M |
| HW-EQ-103 | Keep the preamp output level within ±0.05 dB, 20 Hz–20 kHz, between modes and over the whole EQ control range, and feed the volume control from the same source impedance in every mode | NEW; MOD Rev. 0.5.565 (CR-34) | A, M |
| HW-EQ-104 | Present an input impedance ≥ 600 Ω to the preamp from each EQ, 20 Hz–20 kHz, at every control position | NEW (CR-34) | A, M |
| HW-EQ-105 | Keep the same absolute polarity (non-inverting overall) in every EQ mode: bypass, graphic and parametric | NEW Rev. 0.75 (CR-36) | A, M |
| HW-PEQ-001 | Provide 5 parametric bands, each covering at least its range: Bass 20–200 Hz, Lows 60–600 Hz, Mid 200 Hz–2 kHz, High 600 Hz–6 kHz, Higher 2–20 kHz (each frequency control reaches both ends of its range and may go beyond) | PROP; MOD Rev. 0.75 (CR-36, was 3 bands: Low 20–400 Hz, Mid 200 Hz–5 kHz, High 1–20 kHz) | M |
| HW-PEQ-002 | Provide ±12 dB ± 1 dB per band at full travel of its gain control, at any frequency and Q setting, with a 0 dB centre detent | PROP; MOD Rev. 0.75 (CR-36, was "gain ±12 dB and Q 0.5–5 per band"; Q moved to HW-PEQ-006) | A, M |
| HW-PEQ-003 | ~~Implement each band as a state-variable filter per channel~~ | SUPERSEDED Rev. 0.75 (CR-36): removed from the requirements; the band filter is a Specifications choice (Spec §4.5) | — |
| HW-PEQ-004 | Adjust frequency, Q and gain of each band with analog controls (15 controls), each with a sense gang | PROP; MOD Rev. 0.75 (CR-36, 9 → 15 controls) | A |
| HW-PEQ-005 | Use ≤ 42 op-amp sections (21 dual packages) for the stereo parametric EQ | PROP; MOD Rev. 0.75 (CR-36, was ≤ 20 sections for 3 bands; set for 5 cascaded state-variable-filter bands, Spec §4.5); Rev. 0.78: 12 OPA1612 + 30 OPA1642 | I |
| HW-PEQ-006 | Provide a Q of 0.5–5 per band (range ends within ±10 %), Q being defined on the ±12 dB response curve as f₀ divided by the bandwidth between the half-gain (±6 dB) points. Q at smaller gain settings is not required to stay constant | NEW Rev. 0.75 (CR-36) | A, M |
| HW-PEQ-007 | Make boost and cut mirror images: at any frequency and Q setting, a cut and the equal boost of the same band differ by no more than ±1 dB in shape (boost + cut within ±1 dB, 20 Hz–20 kHz) | NEW Rev. 0.75 (CR-36; as HW-EQ-018) | A, M |
| HW-PEQ-008 | With a band's gain control at its 0 dB detent, keep the response within ±0.5 dB of flat, 20 Hz–20 kHz, for any frequency and Q setting of that band | NEW Rev. 0.75 (CR-36; first set at ±0.1 dB, relaxed to ±0.5 dB because a mechanical detent lands only within a few % of the electrical centre — matches HW-EQ-102) | A, M |
| HW-PEQ-009 | Keep the bands independent: the combined response equals the sum, in dB, of the single-band responses within ±1 dB, 20 Hz–20 kHz, for any settings, including two or more bands at the same frequency | NEW Rev. 0.75 (CR-36) | A, M |
| HW-PEQ-010 | Track left and right of each shared parametric control at any setting: gain within 1 dB, centre frequency within ±5 %, Q within ±10 % (limits to be checked against the chosen controls) | NEW Rev. 0.75 (CR-36; refines HW-EQ-002 for the parametric EQ) | M |
| HW-MODE-001 | Provide a four-position EQ selector read by the MCU as one-hot lines | NEW | T |
| HW-MODE-002 | Route modes with signal relays (bypass/EQ, graphic/parametric) that switch both the input and the output of each EQ; ground the input of an unselected EQ, so the preamp drives only the selected path | PROP (DEC-13); MOD Rev. 0.5.565 (CR-34); CONF Rev. 0.82 (CR-40, DEC-13 resolved: signal relays) | T |
| HW-MODE-003 | Fall back to bypass with all relays de-energized; position 4 uses the bypass path and applies no processing | NEW | T |
| HW-MODE-004 | Mute every mode change | NEW | T, M |

### 4.6 Display (Spec §5)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-DISP-001 | Provide a 320 × 240 SPI TFT, bare panel | PROP (DEC-16) | I |
| HW-DISP-002 | Drive the backlight fixed or with PWM ≥ 25 kHz | PROP | M |
| HW-DISP-003 | Limit display SPI clock to ≤ 10 MHz with damping | PROP | M |
| HW-DISP-010 | Show 20 Hz–20 kHz log × ±15 dB | NEW | I |
| HW-DISP-011 | Always label the curve "CALCULATED" | NEW | I |
| HW-DISP-012 | Show source (RCA / Jack / Bluetooth / Optical), mode and faults | NEW | I |
| HW-DISP-013 | Show per-mode content, including the position-4 notice | NEW (DEC-06) | T |
| HW-DISP-020 | Read control positions ratiometrically: every sense track and the ADC reference take the same filtered supply | NEW; MOD Rev. 0.81 (CR-39, was "from a 3.0 V reference") | M |
| HW-DISP-021 | Bring every control position (25: the 10 graphic-EQ sense sliders, HW-EQ-014, and the 15 parametric-EQ sense gangs) to the MCU ADC through multiplexers, with at least 2 spare multiplexer inputs, RC ≤ 100 Hz | NEW; MOD Rev. 0.8 (CR-37, was "19 sense channels"); MOD Rev. 0.81 (CR-39, graphic-EQ sense sliders) | M |
| HW-DISP-022 | Provide calibration data derived from SPICE and bench | NEW | A, M |
| HW-DISP-030 | Support a 20 ms scan and redraw-on-change ≤ 10 per second | NEW | T |

### 4.7 Op-amps, power amplifier, power supply (Spec §7–§9)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-OPA-001 | Use front-end op-amps with SR ≥ 10 V/µs | NEW | I |
| HW-OPA-002 | Use op-amps rated ≥ ±18 V | NEW | I |
| HW-OPA-003 | Put L and R of a stage in one dual package | NEW | I |
| HW-PA-001 | Supply Stage 4 from the SMPS, keeping the Rev. 2.0 front-end RC filter | MOD | I |
| HW-PA-002 | *Removed in Rev. 0.4* (was: µPC1237 as sole speaker protection); speaker protection is redesigned from zero (§4.13, DEC-26) | SUPERSEDED (CR-22) | — |
| HW-PA-003 | Act on over-temperature in hardware by switching off the power-amp rails (HW-THM-005) | MOD (CR-21, CR-22) | T |
| HW-PA-004 | Drive Stage 4's 1 kΩ input from the output buffer | MOD (CR-24; was 3.3 kΩ) | M |
| HW-PA-005 | Deliver no more than ±50 mV of DC to the Stage 4 input (output buffer and everything before it), so the Stage 4 DC servo (range ≈ ±65 mV) keeps the output offset within REQ-08 | NEW (CR-24) | A, M |
| HW-PSU-001 | Rate the SMPS ≥ 1.25 × total load at rated power and deliver 10 A peaks per rail (2 × 5 A at full ±28 V swing into 4 Ω) with ≤ 1 V droop | PROP (CR-18) | M |
| HW-PSU-010 | Keep ±V\_PA ripple ≤ 50 mV p-p | PROP | M |
| HW-PSU-011 | Keep ±17 V noise ≤ 10 µV RMS, 10 Hz–100 kHz | PROP (CR-19) | M |
| HW-PSU-012 | Produce no switching component below 20 kHz at any load | NEW | M |
| HW-PSU-013 | Supply the front-end op-amps from ±17 V ± 2 % low-noise rails, the highest practical value below the ±18 V op-amp rating (HW-OPA-002) | NEW (CR-19) | M |
| HW-PSU-014 | Provide a +12 V line for the speaker protection: **12 V ± 5 %** (11.4–12.6 V) including ripple, load regulation, temperature and load steps between 5 mA and full load; **≥ 150 mA**. It may fall together with ±V\_PA, in any order; at power-up it is in regulation before ±V\_PA starts (HW-PSU-024) | NEW (CR-25); MOD Rev. 0.5.558 (CR-31) | M |
| HW-PSU-020 | Regulate the power-amp rails at a fixed voltage chosen from the 4 Ω swing measurement; no tracking rails | PROP | A, M |
| HW-PSU-021 | Hold the ±V\_PA set point at 28 V ± 0.5 V, so the speaker protection's connect threshold (HW-PROT-001: 26.5–27.5 V) is always reached. Follow-up for the power-supply stage: consider 28.2 V ± 0.3 V for more margin (Rev. 0.5.551) | NEW (CR-25); MOD Rev. 0.5.551 | M |
| HW-PSU-022 | Shut the main converter (±V\_PA) down on an over-current or short circuit of either rail: never on the 10 A × 10 ms peaks of HW-PSU-001, and always before the T 12.5 A rail fuses of the main PCB open; latched until a power cycle. Threshold and response time set in the power-supply stage | NEW (CR-30) | T |
| HW-PSU-023 | Provide a shutdown input `PSU_OFF_N` on the main converter, driven by the Stage 4 protection (hardware only, not the MCU): open drain, active low, pull-up and isolation on the power-supply side. Pulled low, it stops ±V\_PA within ≤ 50 ms and keeps it off, latched, until a power cycle, also after the line is released. Released or open, the converter runs normally | NEW (CR-31) | T |
| HW-PSU-024 | Start ±V\_PA only ≥ 0.65 s after +12 V (HW-PSU-014) is in regulation, at every start of the main converter (power-up, restart after a mains drop-out); ±V\_PA may fall before, with or after +12 V | NEW (CR-31) | T |

### 4.8 Control platform (Spec §10)

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-MCU-001 | Keep the MCU out of the audio path | NEW | I |
| HW-MCU-002 | Not implement automatic EQ in the MCU | NEW | I |
| HW-MCU-003 | Store configuration in MCU flash, wear-levelled | PROP | T |
| HW-MCU-004 | Provide the MCU I/O needed for the functions listed in Specifications §10.6 plus at least 10 % spare pins (rounded up); the resulting count is written when the pin map is fixed | MOD (CR-22); MOD Rev. 0.8 (CR-37, was "≥ 46 MCU I/O for the functions listed in Spec §10.6"; §10.6 counted 49) | I |
| HW-MCU-005 | With the MCU unpowered, held in reset or with its firmware stopped, hold every MCU-driven line in a safe state set by hardware (pull resistors, de-energized relays): output muted (K-MUTE, DAC XSMT), bypass (HW-MODE-003), analog source (HW-IN-010), jack input (HW-IN-013), Bluetooth and S/PDIF receiver chips held in reset, display backlight off | NEW Rev. 0.8 (CR-37; the states of Specifications §10.3 become a requirement) | T |
| HW-MCU-006 | Keep every damage-preventing protection (speaker protection, output short-circuit limiter and latched disconnect, bias fail-safe with `PSU_OFF_N`, 65 °C thermal cut-off, power-supply protections) working with the MCU absent, unpowered, held in reset or misbehaving; the MCU only reads protection status lines and never drives a protection | NEW Rev. 0.8 (CR-37; hardware counterpart of FW-SCOPE-004) | T |
| HW-MCU-007 | Provide on the main PCB, reachable only inside the chassis, an SWD programming header (SWDIO, SWCLK, NRST, 3.3 V, GND; IF-08) and a 3.3 V debug-UART header (TX, RX, GND; IF-09); connector types in the Specifications | NEW Rev. 0.8 (CR-37) | I |
| HW-MCU-008 | Hold the MCU in reset whenever its 3.3 V supply is outside the MCU's operating range (power-up, power-down, brown-out), so the safe state of HW-MCU-005 applies meanwhile; the method (the MCU's internal brown-out reset or an external supervisor) is chosen in the Specifications | NEW Rev. 0.8 (CR-37) | T |

Verify for HW-MCU-005 / 006 / 008: T = test with the MCU held in reset or unpowered (check every line's state; trip every protection) and a supply-ramp test.

### 4.9 Audio performance — power amplifier (Spec §8)

Common test conditions for REQ-02, REQ-03, REQ-07, REQ-11 and HW-DIST: measured at the speaker terminals with Stage 4 driven at its input; both channels driven; resistive load; after 30 min at idle; THD+N measurement bandwidth 22 kHz (AES17 low-pass) unless stated; measurement-system residual at least 10 dB below each limit. Front-end and whole-system limits are in §4.11.

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-DIST-001 | Keep THD+N ≤ 0.005 % at 1 kHz, 1 W into 8 Ω | PROP (CR-18) | M |
| HW-DIST-002 | Keep THD+N ≤ 0.01 % from 20 Hz to 20 kHz at 10 W into 8 Ω, measured in an 80 kHz bandwidth so high-frequency harmonics are included | PROP (CR-18) | M |
| HW-DIST-003 | Keep THD+N ≤ 0.01 % at 1 kHz, 20 W into 4 Ω | PROP (CR-18) | M |
| HW-DIST-004 | Keep SMPTE IMD (60 Hz + 7 kHz, 4:1) ≤ 0.01 % at a peak level equal to the 10 W / 8 Ω sine peak (12.6 V), 8 Ω | PROP (CR-18) | M |
| HW-DIST-005 | Keep CCIF IMD (19 kHz + 20 kHz, 1:1) ≤ 0.005 %, measured as the 1 kHz difference product, at a peak level equal to the 10 W / 8 Ω sine peak, 8 Ω | PROP (CR-18) | M |

### 4.10 Gain structure and signal levels (Spec §4.7)

Signal levels are set once for the whole chain: sources at up to 2 V RMS, unity gain through the front end so the EQ has the most headroom, a fixed pad and the master volume after the EQ so EQ noise falls with the volume, and the industry-standard 26 dB in the power stage.

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-GAIN-001 | Not clip anywhere from the input to the output buffer with the HW-IN-003 maximum input plus 12 dB EQ boost, keeping ≥ 2.5 dB margin below clipping on the ±17 V front-end rails. **Graphic EQ:** this holds for any setting whose running total — the response after each cascade stage in signal order (31.5 Hz → 16 kHz) — is ≤ +12 dB at every frequency; stacked boosts beyond that (e.g. all ten bands at full boost, +15.8 dB) are outside the guarantee. **Parametric EQ:** the same holds for any setting whose running total — the response after each cascade stage in signal order (Bass → Lows → Mid → High → Higher) — is ≤ +12 dB at every frequency; stacked boosts above +12 dB, including intermediate totals that a later band cuts back, are outside this requirement | MOD (CR-19); MOD Rev. 0.725 (CR-38, graphic-EQ clause); MOD Rev. 0.75 (CR-36, parametric-EQ clause) | A, M |
| HW-GAIN-002 | Run Stage 1 (Z-buffer) and Stage 2 (preamp) at unity gain, ×1 ± 0.1 dB | NEW (CR-19, DEC-03 resolved) | A, M |
| HW-GAIN-003 | Give Stage 4 a closed-loop gain of 26 dB (×20): rated 10 W / 8 Ω at ≈ 0.45 V RMS input | MOD (CR-19; Rev. 2.0 was 24 dB) | M |
| HW-GAIN-004 | Attenuate by 12 dB ± 0.5 dB between the EQ merge (K-EQ1 common) and the volume control, so a 2 V RMS source at flat EQ and maximum volume drives Stage 4 to ≈ 12.6 W / 8 Ω, just above rated power and ≈ 3 dB below its clipping point | NEW (CR-19) | A, M |
| HW-GAIN-005 | Place the master volume after the EQ section, followed only by the unity-gain output buffer, K-MUTE and Stage 4 | CONF (Rev. 2.0 position, confirmed by CR-19) | I |
| HW-VOL-001 | Use a master volume control with a logarithmic (audio) taper, left/right tracking within 1 dB from 0 to −40 dB (2 dB to −60 dB), and ≥ 70 dB of attenuation at its minimum | NEW Rev. 0.82 (CR-40) | M |
| HW-MUTE-001 | Mute by disconnecting the signal from the output buffer and grounding the buffer input (series + shunt), the mute being active whenever its relay is de-energized; mute depth ≥ 90 dB at 1 kHz and ≥ 80 dB at 20 kHz | NEW Rev. 0.82 (CR-40; was a shunt to ground) | T, M |
| HW-MUTE-002 | Keep every mute, unmute and mode-change transition within 10 mV peak at the speaker terminals | NEW Rev. 0.82 (CR-40) | A, M |

### 4.11 Audio performance — front end and whole system (Spec §4.8)

The power stage has its own limits (§4.9). These add limits for the front end (input to output buffer) and for the whole audio system (input to speaker terminals), so no part of the chain is left without a target.

**Front-end conditions (HW-FE):** measured at the output buffer, driven from the RCA input; 1 kHz, 2 V RMS at the output buffer; in mode 1 (bypass) and in modes 2 and 3 with all controls flat; 22 kHz (AES17) bandwidth.

**Whole-system conditions (HW-SYS):** RCA input driven from a low-impedance generator; measured at the speaker terminals; both channels driven; resistive load; after 30 min at idle; volume at maximum for noise and set for the stated power for distortion; every limit applies in mode 1 (bypass) and in modes 2 and 3 with all controls flat; THD+N in a 22 kHz (AES17) bandwidth unless stated; SNR A-weighted, referred to 10 W / 8 Ω (8.94 V RMS); measurement-system residual at least 10 dB below each limit.

**Allocation rule:** each whole-system distortion limit is the power-stage limit plus the front-end limit (worst-case sum, as if both distortions added in phase). Digital sources add the DAC's own noise and distortion; they are not covered by these limits, which are verified on the RCA input.

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-FE-001 | Keep front-end THD+N ≤ 0.002 % | NEW (CR-20, DEC-18 resolved) | M |
| HW-FE-002 | Keep front-end SMPTE IMD (60 Hz + 7 kHz, 4:1) ≤ 0.002 % at a 2 V RMS-equivalent peak level | NEW (CR-20) | M |
| HW-FE-003 | Keep the preamp (Stage 2) stable, with ≥ 45° phase margin and no sustained oscillation, into any load from 600 Ω to open circuit in parallel with 0–10 nF | NEW (CR-34) | A, M |
| HW-FE-004 | Keep the DC at the preamp output within ±5 mV on the RCA and DAC paths and ±12 mV on the jack path, worst case from datasheet maxima | NEW (CR-34) | A, M |
| HW-FE-005 | Keep the change of DC at the speaker terminals caused by any mode change, source change or EQ-control movement within 10 mV | NEW Rev. 0.82 (CR-40; worst case without a DC block ≈ 0.8 V, `run_dc_worst.py`) | A, M |
| HW-FE-006 | Drive Stage 4's 1 kΩ input (with its 220 Ω + 2.7 nF input filter) from the output buffer, together with an internal cable up to 1 m in parallel with 0–10 nF: phase margin ≥ 45°, output impedance ≤ 50 Ω, noise within HW-SYS-003 together with Stage 4 | NEW Rev. 0.82 (CR-40) | A, M |
| HW-SYS-001 | Give a whole-system SNR ≥ 100 dB(A) in mode 1 (bypass), RCA input shorted, volume at maximum (≤ 89 µV(A) at the speaker) | NEW (CR-20) | A, M |
| HW-SYS-002 | Give a whole-system SNR ≥ 100 dB(A) in modes 2 and 3 with all controls flat, same conditions | NEW (CR-20) | A, M |
| HW-SYS-003 | Keep the residual output noise ≤ 30 µV(A) with the volume at minimum (output buffer and Stage 4 only) | NEW (CR-20) | M |
| HW-SYS-004 | Keep whole-system THD+N ≤ 0.007 % at 1 kHz, 10 W into 8 Ω (REQ-07 + HW-FE-001) | NEW (CR-20) | M |
| HW-SYS-005 | Keep whole-system THD+N ≤ 0.012 % from 20 Hz to 20 kHz at 10 W into 8 Ω, in an 80 kHz bandwidth (HW-DIST-002 + HW-FE-001) | NEW (CR-20) | M |
| HW-SYS-006 | Keep whole-system SMPTE IMD (60 Hz + 7 kHz, 4:1) ≤ 0.012 % at the 10 W / 8 Ω peak level (HW-DIST-004 + HW-FE-002) | NEW (CR-20) | M |
| HW-SYS-007 | Keep whole-system CCIF IMD (19 kHz + 20 kHz, 1:1) ≤ 0.007 %, 1 kHz difference product, at the 10 W / 8 Ω peak level (HW-DIST-005 + 0.002 % front-end allowance) | NEW (CR-20) | M |
| HW-SYS-008 | Give a whole-system slew rate ≥ 25 V/µs at the speaker terminals, 8 Ω, for a 20 V peak-to-peak square-wave output, volume at maximum (2× the 12.6 V/µs needed for a 20 V peak swing at 100 kHz) | NEW (CR-20) | M |

### 4.12 Thermal design (Spec §8.1; Hardware Design Calculations §8–§9)

Idle is the hottest steady condition into 8 Ω (25.2 W per channel), so the heatsink is sized for idle plus music. A continuous full-power sine into 4 Ω at 35 °C ambient exceeds the normal limit and can trip the 65 °C cut-off by design; REQ-03 and HW-DIST-003 are therefore measured at a lab ambient of 25 °C ± 3 °C.

| ID | The hardware shall… | Status | Verify |
| --- | --- | --- | --- |
| HW-THM-001 | Operate in an indoor ambient of 0–35 °C | NEW (CR-21) | A, M |
| HW-THM-002 | Mount the output MOSFETs of both channels, each channel's bias-sensing transistor and the thermal cut-off on one shared heatsink, so both channels see the same thermal conditions | NEW (CR-21) | I |
| HW-THM-003 | Keep the heatsink ≤ 55 °C at its hottest point at idle, at 10 W / 8 Ω continuous and with music into 4 Ω or 8 Ω, at 35 °C ambient, with natural convection (no fan) | NEW (CR-21, DEC-21 resolved) | A, M |
| HW-THM-004 | Keep every output-MOSFET junction ≤ 125 °C in all conditions up to the thermal cut-off | NEW (CR-21) | A |
| HW-THM-005 | Switch off the power-amp rails (±V\_PA) of both channels in hardware when the heatsink reaches 65 °C ± 3 °C, and restart automatically through the normal soft start once it has cooled | NEW (CR-21) | T, M |
| HW-THM-006 | Keep the idle current at 450 mA ± 10 % per channel from a cold start to thermal equilibrium, with a fail-safe bias trim (a lost trimmer contact lowers the bias) | NEW (CR-21) | M |

### 4.13 Protection layer (removed in Rev. 0.4, redesigned from zero)

The protection layer carried from earlier revisions (µPC1237 speaker protector and speaker relay, rail fuses, MOSFET gate Zeners, mains-input and SMPS protections, ground-loop breaker, protection status lines to the MCU) had no verified origin and was removed by CR-22. Every protection is now specified from zero, item by item (DEC-26). Until then:

- **Kept:** the 65 °C thermal cut-off of the power-amp rails (HW-THM-005, designed in CR-21), and protective earth with reinforced mains isolation (basic safety; designed in the power-supply stage).
- **Kept, to reconsider:** K-MUTE (muted when unpowered), the DAC soft mute (XSMT) and the pull resistors that hold a safe state when the MCU is absent. They are muting and routing functions rather than damage protection; their role is reviewed with the protection design (DEC-22).
- **Power-supply stage:** mains fuse, surge suppression, EMI filter (with X-capacitor discharge and earth-leakage limits), inrush limiting with its bypass relay, and the converters' own protections are designed with the power supply (Hardware Specifications §9.5).
- **Rule kept:** no damage-preventing protection may depend on the firmware (Firmware Requirements FW-SCOPE-004).

**Stage 4 protections (CR-25).** Each stage's design includes its own protections; the whole set is reviewed again in the protection redesign (DEC-26). Stage 4's speaker protection is specified below. No Stage 4 item is under review any more: the thermal cut-off was confirmed in Rev. 0.5.559 (HW-THM-005, Hardware Specifications §8.1); the ESD protection and RF immunity of the speaker terminals are specified by HW-PROT-009 and HW-PROT-012.

| ID | Requirement | Status | Verify |
| --- | --- | --- | --- |
| HW-PROT-001 | Connect the speakers only after a delay of 3 s nominal (1.5–5.5 s) once both ±V\_PA have reached ≥ 26.5 V in magnitude (nominal threshold 27 V), and never while an output carries DC above the HW-PROT-002 limit | NEW (CR-25); MOD Rev. 0.5.551 (was ≥ 27 V), Rev. 0.5.552 (delay tolerance) | T, M |
| HW-PROT-002 | Disconnect the speakers of both channels when either channel's output carries a DC component above ±1.5 V: within ≤ 25 ms for a ±28 V fault; never on rated program down to 20 Hz at full swing | NEW (CR-25); MOD Rev. 0.5.55 (was ≤ 20 ms) | A, T |
| HW-PROT-003 | Disconnect the speakers when either ±V\_PA falls below 24 V in magnitude (mains loss, thermal cut-off, converter fault, loss of one rail), and reconnect automatically through HW-PROT-001 when both are back at ≥ 26.5 V (nominal 27 V). After a drop-out shorter than ≈ 50 ms the delay may be shorter than HW-PROT-001's, down to ≈ 30 ms (accepted: the switching order of HW-PROT-005 still holds) | NEW (CR-25); MOD Rev. 0.5.551, Rev. 0.5.555 | T |
| HW-PROT-004 | Latch a DC-fault disconnection (HW-PROT-002) until a full power cycle, reset by hardware only | NEW (CR-25) | T |
| HW-PROT-005 | Isolate the speaker terminals galvanically when disconnected, and interrupt a 28 V / 3.5 A DC fault current without contact arcing | NEW (CR-25) | I, T |
| HW-PROT-006 | Leave the speakers disconnected whenever the protection circuit is unpowered (normally open switching) | NEW (CR-25) | T |
| HW-PROT-007 | Report to the MCU, read-only: speakers connected, and a latched DC fault per channel; no protection function depends on the MCU (FW-SCOPE-004) | NEW (CR-25) | T |
| HW-PROT-008 | Survive a short circuit at the speaker terminals at any drive level and for any duration without damage: keep every output MOSFET within its safe operating area, and disconnect the speakers within ≤ 100 ms of continuous current limiting, latched until a power cycle (as HW-PROT-004). The limit shall not act on rated program, nor up to clipping into 4 Ω, 3.2 Ω or 4 Ω at ±45° | NEW (CR-27) | A, T |
| HW-PROT-009 | Withstand electrostatic discharges at the speaker terminals per IEC 61000-4-2 level 4 (±8 kV contact, ±15 kV air) without damage, whether the amplifier is powered or not and the speakers connected or disconnected; normal operation continues afterwards | NEW (CR-28) | T |
| HW-PROT-010 | Keep the gate–source voltage of every output MOSFET within ±16 V (80 % of its ±20 V absolute maximum) under any output load, including a short circuit at the speaker terminal with no current limiting | NEW (CR-29) | A, T |
| HW-PROT-011 | Switch the main converter (±V\_PA) off, latched until a power cycle, within ≤ 100 ms of continuous current limiting in either channel, whatever the cause (output short, a bias-network fault that drives the output stage into conduction, any other fault), including a fault already present at power-up (with the power-up order of HW-PSU-024). Never in normal use, nor at power-up without a fault | NEW (CR-31) | A, T |
| HW-PROT-012 | With RF on the speaker terminals and cable, 80 % AM at 1 kHz: conducted per IEC 61000-4-6 at 3 V (0.15–80 MHz) and radiated per IEC 61000-4-3 at 3 V/m (80 MHz–6 GHz), speakers connected, amplifier idle and at the rated level: no damage, no protection trip or latch, normal operation continues, and the demodulated audio at the speaker terminals ≤ 89 µV (the whole-system noise at maximum volume, HW-SYS-001), measured A-weighted with the input shorted | NEW (CR-32) | A, T |

## 5. Hardware/firmware traceability matrix

Each change request traces to the hardware requirements, the firmware requirements that depend on them, the interfaces involved (IF-xx, Firmware Specifications §5) and the tests that verify them (Firmware Requirements §6). Hardware-only requirements are closed by measurement and have no firmware link.

| CR | Hardware requirements | Firmware requirements | Interfaces | Tests |
| --- | --- | --- | --- | --- |
| CR-01 | HW-PCB-001 … 006 | — | — | Bench: noise, crosstalk (M) |
| CR-02 / CR-16 analog (RCA + jack) | HW-IN-001 … 004, HW-IN-010 … 013 | FW-BOOT-010, FW-INPUT-001 … 003 | IF-07 | UT-01, UT-02, IT-01, IT-03, ST-02, NT-01 |
| CR-02 / CR-17 Bluetooth | HW-BT-001 … 006, HW-DAC-001 … 003 | FW-BOOT-007, FW-INPUT-004, FW-INPUT-005, FW-MON-006 | IF-01, IF-04, IF-07, IF-10 | IT-04, ST-03, HIL-03, NT-04 |
| CR-02 optical | HW-SPDIF-001 … 005, HW-DAC-001 … 003 | FW-BOOT-008, FW-INPUT-006, FW-MON-007 | IF-02, IF-03, IF-04 | IT-05, ST-04, HIL-04, NT-05 |
| CR-03 | HW-EQ-001, HW-EQ-002 | FW-EQ-006 | — | Bench: L/R tracking (M) |
| CR-04 | HW-MODE-001 … 004 | FW-EQ-001 … 005 | IF-07 | UT-03, UT-04, IT-02, ST-05, NT-02 |
| CR-05 | HW-EQ-010 … 015, HW-EQ-101 … 103 | FW-DISPLAY-004 | IF-06 | UT-06, ST-06, bench (M) |
| CR-06 | HW-PEQ-001 … 005 | FW-DISPLAY-004 | IF-06 | UT-06, ST-06, bench (M) |
| CR-07 | HW-MODE-003, HW-ADC-001/002 | FW-SCOPE-001, FW-EQ-004, FW-DISPLAY-002 | IF-07 | UT-04, ST-07 |
| CR-08 | HW-DISP-001 … 030 | FW-BOOT-006, FW-DISPLAY-001 … 007 | IF-05, IF-06 | UT-05, UT-06, IT-06, IT-07, ST-06, NT-06 |
| CR-09 | HW-ADC-001 … 003, HW-DAC-010 | FW-SCOPE-002 | — | Inspection |
| CR-10 | HW-OPA-001 … 003 | — | — | Bench (M) |
| CR-11 | HW-PSU-001, 010 … 012, HW-PA-001 | FW-BOOT-005, FW-MON-001, FW-MON-002 | IF-06 | IT-08, HIL-01, NT-07 |
| CR-12 | HW-PSU-020 | — | — | Analysis + bench (M) |
| CR-13 | HW-MCU-001 … 004, HW-PA-003 | FW-BOOT-001 … 004, 009, 011, FW-CFG-001 … 004, FW-ERR-001 … 007, FW-DIAG-001 … 004, FW-UPDATE-001 … 003 | IF-07 … IF-09 | UT-07, UT-08, ST-01, ST-08, HIL-02, NT-03, NT-08, NT-09 |
| CR-14 / CR-17 | HW-CMP-001, HW-BT-006 | — | — | Inspection (BOM review) |
| CR-15 | Hardware Specifications §12 | — | — | Stage completion criteria |
| CR-18 | REQ-02 … REQ-04, REQ-07, REQ-11, HW-DIST-001 … 005, HW-PSU-001 | — | — | Bench: output power, THD+N, IMD, idle temperature (M) |
| CR-19 | HW-GAIN-001 … 005, HW-IN-003, HW-IN-014, HW-DAC-003, HW-PSU-011, HW-PSU-013 | FW-BOOT-005, FW-MON-001 (±17 V rail monitoring, firmware Rev. 0.2) | IF-06 | IT-08, NT-07; gain-staging SPICE and bench levels (A, M) |
| CR-20 | REQ-12, HW-FE-001/002, HW-SYS-001 … 008 | — | — | SPICE noise analysis (A); bench: SNR, THD+N, IMD, slew rate (M) |
| CR-21 | HW-THM-001 … 006, HW-PA-003 | — (firmware Rev. 0.2 has no thermal status line; status signals are redefined in the protection redesign, DEC-26) | — | Thermal calculation (A); heat run, cut-off trip and restart, idle-current drift (M, T) |
| CR-22 | §4.13, HW-PA-002 (superseded), HW-PA-003, HW-MCU-004 | FW-SCOPE-004, FW-BOOT-011, FW-MON (protection status inputs removed in firmware Rev. 0.2) | IF-07 | — (protection requirements and their tests are written in the redesign, DEC-26) |
| CR-23 | REQ-05 (F-04), REQ-07, REQ-08, HW-DIST-001 … 003 | — | — | Stage 4 simulation, rounds 1–3 (A); output offset, THD+N and square-wave response on the bench (M) |
| CR-24 | REQ-05, REQ-06, REQ-07, REQ-08, REQ-11, HW-PA-004, HW-PA-005, HW-DIST-001 … 005, HW-THM-006 | — | — | Stage 4 simulation, round 3 (A); bench experiment 3 (M, T) |
| CR-25 | HW-PROT-001 … 007, HW-PSU-014, HW-PSU-021 | Pending: three read-only status inputs (SPK\_OFF, SPK\_FAULT\_L, SPK\_FAULT\_R; high = disconnected / fault, Rev. 0.5.553) and their display messages; the firmware documents are updated in a later issue | Pending (new interface) | Stage 4 protection simulation (A); bench: power-up, DC fault, rail loss, thermal trip (T) |
| CR-26 | HW-PCB-001 … 006 (DEC-30) | Pending: the Bluetooth driver and its interface follow the part chosen under DEC-11 | IF-01, IF-04, IF-10 (Bluetooth; pending DEC-11) | Layout inspection (I) |
| CR-27 | HW-PROT-008 | — (a latched short reads as a DC fault on both status lines; no new firmware input) | — | Limiter and disconnect simulation (A); bench: output short at 20 Hz and 1 kHz, trip time, square wave into the limit (T) |
| CR-28 | HW-PROT-009 | — | — | ESD test per IEC 61000-4-2 at the speaker terminals, powered and unpowered (T) |
| CR-29 | HW-PROT-010 | — | — | Simulation of an output short without current limiting (A); bench: V\_GS during an output short, square-wave stability with the clamps fitted (T) |
| CR-30 | HW-PSU-022 | — | — | Power-supply stage: over-current shutdown test on each rail, latch, no trip on 10 A × 10 ms peaks (T) |
| CR-31 | HW-PROT-011, HW-PSU-023, HW-PSU-024 | — (the trip reads as a DC fault on both status lines; the rails off read as "waiting") | — | Hand calculation of the trip and blanking times; bias-fault simulation, four faults (A); bench: bias string opened with a current-limited supply, trip time, rails latched off; power-up with no fault, no trip; power-up delay of ±V\_PA after +12 V and `PSU_OFF_N` shutdown time in the power-supply stage (T) |
| CR-32 | HW-PROT-012 | — | — | RF simulation of the speaker terminal with layout parasitics (A; 1.8–2.4 GHz not converged); EMC test per IEC 61000-4-6 / -4-3 with demodulated-audio measurement and protection-status check (T) |
| CR-33 | HW-IN-001, HW-IN-014 … 016, REQ-05, HW-GAIN-001 | — | — | Hand calculation and front-end round 1 (A; the input capacitor and ESD diode are not yet in a simulation); bench: Zin at 1 kHz and 20 kHz, low corner, THD with a 1 kΩ source at 2 V RMS, ESD per IEC 61000-4-2 at RCA and jack (M, T) |
| CR-34 | HW-EQ-103, HW-EQ-104, HW-MODE-002, HW-FE-003, HW-FE-004 | — (pending: the mode-routing table, if the input switching adds relay coils) | — | Stage 2 simulation (A: `simulations/frontend/run_stage2_iso.py`: loop gain, square wave, load regulation, noise, THD); hand calculation of the DC budget (A); bench: square wave into 600 Ω ∥ 0–10 nF, output DC on each path, level change between modes (M) |
| CR-35 | HW-EQ-011, HW-EQ-012, HW-EQ-013, HW-EQ-016 … 018 | — (FW-DISPLAY curve model follows the final band shape; the controls are unchanged) | — | Graphic-EQ structure simulation (A: `simulations/frontend/run_geq_c.py`); bench: each band at ±3 / ±6 / ±12 dB, centre frequency, adjacent pairs, boost against mirrored cut (M) |
| CR-36 | HW-PEQ-001 … 010, HW-EQ-002, HW-EQ-105, HW-GAIN-001 | — (FW-DISPLAY curve model and sense-gang reading grow from 9 to 15 parametric controls, 25 in total — firmware documents not edited, follow-up pending) | IF-06 (sense multiplexers) | Parametric-EQ simulation (A: `simulations/frontend/run_peq_c.py`, final values `out/stages/peq_final2`; loop margins `run_peq_loop.py`, `out/stages/peq_loop_final2`; re-inverter `run_reinv_check.py`; noise `run_eq_noise.py`, `run_eq_noise2.py`; Rev. 0.78); ideal nodal check of the Rev. 0.75 values (A: `simulations/frontend/design/peq_values_check.py`); bench: band ranges, ±12 dB, Q at ±12 dB, boost/cut mirror, 0 dB detent flatness, stacked bands, L/R tracking, polarity per mode (M) |
| CR-37 | HW-MCU-004 … 008, HW-DISP-021, HW-IN-013 | FW-BOOT-001 (safe outputs first; external pulls hold the same states), FW-INPUT-003 and FW Spec §4.1 source routing (K-ANA de-energized now = jack), FW Spec safe-state line (§4, "RCA, bypass"), FW-SCOPE-004 (protections), sense-channel count 19 → 25 (FW-DISPLAY, `adc_sense`), MCU part (STM32G071RBT6 → STM32G0C1ME) — firmware documents not edited, follow-up pending | IF-06, IF-07, IF-08, IF-09 | Test with the MCU held in reset / unpowered (line states, protection trips), supply-ramp test for HW-MCU-008, inspection of headers and pin budget |
| CR-38 | HW-EQ-012 … 014, HW-EQ-016, HW-GAIN-001 | — (FW-DISPLAY curve model: cascade of single-band responses at Q 1.0, the dB sum of the bands; the ten slider positions are read from the DC pilot with ≈ 1 s averaging instead of sense gangs — firmware documents not edited, follow-up pending) | IF-06 (sense multiplexers) | Graphic-EQ cascade simulation (A: `simulations/frontend/run_geq_cas.py`, `out/stages/geq_cas3`, DC pilot `out/stages/geq_pilot`; final round with the decided values, node-level headroom included, `out/stages/geq_final_cw10`, Rev. 0.74); hand calculation of the worst-case output DC (A, Calculations §15.3); bench: each band at ±3 / ±6 / ±12 dB, centre frequency, adjacent pairs, boost against mirrored cut, constant-Q change, slider readings against position, output DC (M) |
| CR-39 | HW-EQ-014, HW-DISP-020, HW-DISP-021 | — (FW-DISPLAY / `adc_sense`: the ten graphic-EQ positions read from sense sliders like the parametric controls; the pilot averaging and the offset calibration of Rev. 0.725 … 0.802 are dropped; absolute rail readings through VREFINT — firmware documents not edited, follow-up pending) | IF-06 | Bench: each sense slider monotonic, ganged with its audio slider (no lag between them), no audible effect of slider moves beyond the EQ change itself (M, T) |
| CR-40 | HW-MODE-002, HW-VOL-001, HW-MUTE-001, HW-MUTE-002, HW-FE-005, HW-FE-006 | — (routing tables: K-GIN / K-PIN added, seven relays with one drive line each, K-MUTE energized = unmuted — firmware documents not edited, follow-up pending) | IF-07 | Worst-case DC simulation (A: `simulations/frontend/run_dc_worst.py`, `out/stages/dc_worst`); bench: every mode and source, de-energized safe state, transitions at the speaker, mute depth, volume tracking, DC change at the speaker, input-to-input crosstalk (M, T) |

## 6. Decisions, risks and first experiments

Ten decisions are now closed: both analog inputs (DEC-02), gain staging (DEC-03), the Class A idle current (DEC-04), the noise and distortion targets (DEC-18), cooling without a fan (DEC-21), the TL431-class reference in the bias network (DEC-25), for Stage 4 the compensation and input-pair degeneration (DEC-27), the driver pair (DEC-28) and the DC servo (DEC-29), and the board partition (DEC-30). The Bluetooth part (DEC-11) was reopened in Rev. 0.5.54. The protection layer was removed in Rev. 0.4 and is being redesigned from zero (DEC-26). The SMPS safety and EMI route (DEC-01, RISK-01/02) still blocks the most work; multi-gang control sourcing (RISK-05) is the most likely to force a design change.

### 6.1 Decisions

| ID | Decision | Status / recommended option | Blocks |
| --- | --- | --- | --- |
| DEC-01 | Mains range, target region, safety standard (ambient range set by HW-THM-001) | Open — define before SMPS design | PSU, compliance |
| DEC-02 | Analog input connectors | **Resolved:** RCA pair kept + 3.5 mm stereo jack added | — |
| DEC-03 | Nominal/max input levels and front-end gain | **Resolved (CR-19):** 2 V RMS maximum (RCA, DAC full scale), jack 1 V RMS with +6 dB local gain; Stage 1 and Stage 2 ×1; front-end rails ±17 V | — |
| DEC-04 | Class A idle current | **Resolved:** 450 mA per channel (Class A to ≈ 3.2 W / 8 Ω, CR-18) | — |
| DEC-05 | Thermal cut-off and µPC1237 status to the MCU; speaker-relay action on a thermal trip | **Superseded (Rev. 0.4):** the µPC1237, the speaker relay and the status lines were removed; status signals are redefined in the protection redesign (DEC-26) | — |
| DEC-06 | Position-4 behaviour | Open — bypass + explicit "not implemented" notice | FW-EQ-004 |
| DEC-07 | Antenna placement | Open — rear-panel non-metallic window | Mechanical, Bluetooth RF section (deferred, DEC-11) |
| DEC-08 | Crosstalk and separation targets | Open — 70 dB L↔R, 80 dB input-to-input at 10 kHz | Layout |
| DEC-09 | AVRCP absolute-volume handling | Open — ignore (analog volume is master) | IS2083BM configuration |
| DEC-10 | IS2083BM configuration and programming method, test pads | Open — per Microchip tools; follows DEC-11 | Bluetooth RF section (deferred) |
| DEC-11 | Bluetooth implementation | **Reopened (Rev. 0.5.54, CR-26):** the Bluetooth part may change; the RF section is deferred and nothing that depends on the part is designed until it is chosen. Current candidate: IS2083BM chip soldered on the PCB, no module (resolved in Rev. 0.1; HW-CMP-001 still applies) | Bluetooth RF section, DEC-10, firmware Bluetooth driver |
| DEC-12 | CS8416 software (I²C) vs hardware mode | Open — software mode | Firmware, main PCB Zone S |
| DEC-13 | Relay routing vs multi-pole rotary switching | **Resolved (Rev. 0.82, CR-40):** signal relays, seven DPDT Omron G6K-2F-Y 5 VDC (gold-alloy bifurcated crossbar contacts, fully sealed); solid-state switches (PhotoMOS, CMOS) and a rotary switch in the audio path rejected (Specifications §4.2) | — |
| DEC-14 | Multi-gang pot sourcing / parametric frequency method | Open — Rev. 0.75 (CR-36): Bourns PTD905 (5-gang, frequency, factory order) and PTD903 (3-gang, Q and gain) chosen; confirm the supplier (minimum order, gang tracking against HW-PEQ-010, detent accuracy) before layout | PEQ |
| DEC-15 | E12 vs E24 EQ capacitors | **Resolved:** E24 (±2 %, HW-EQ-015) for both EQs: graphic EQ Rev. 0.74 (CR-38, Calculations §15.2), parametric EQ Rev. 0.75 / 0.78 (CR-36, Specifications §4.5, Calculations §16) | — |
| DEC-16 | Display panel and backlight scheme | Open — 2.8 in IPS, fixed or ≥ 25 kHz PWM | Zone D |
| DEC-17 | Display accuracy target | Open — ±1 dB vs SPICE at band centres | Firmware model |
| DEC-18 | System noise and THD targets for the front end | **Resolved (CR-20):** HW-FE-001/002, HW-SYS-001 … 008 | — |
| DEC-19 | PFC required? | Open — depends on DEC-01 and final power | PSU |
| DEC-20 | MCU monitoring/control of PSU and ±V\_PA | Open — monitoring only | PSU, firmware |
| DEC-21 | Fan | **Resolved (CR-21):** none; natural convection (HW-THM-003) | — |
| DEC-22 | K-MUTE default = muted | Open — yes. K-MUTE, the DAC soft mute and the safe-state pull resistors are kept but reconsidered in the protection redesign (DEC-26) | Firmware, Zone A |
| DEC-23 | Service button | Open — none; console only | Panel |
| DEC-24 | 3.5 mm jack position: front or rear panel | **New** — front panel (portable sources), in Zone A | Panel, Zone A |
| DEC-25 | Temperature-flat part of the bias network: select-on-test resistor or TL431 shunt reference | **Resolved (Rev. 0.3.5):** TL431 with select-on-test Rb; the diode-referenced VAS current source drifts ≈ −0.31 %/°C, too much for a resistor (Spec §8.1, Calculations §9.5). Rev. 0.5.5 (CR-24): the part is the TLA431 (industrial grade, stable with any capacitive load), with the BD139 on the MOSFET body and a warm trim. Spec Rev. 0.5.52: Rb is a 10 kΩ 25-turn coarse trimmer in series with 3.3 kΩ instead of a select-on-test resistor | — |
| DEC-26 | Protection layer designed from zero (CR-22): speaker protection (power-on delay, DC detection, power-off release), output over-current and short circuit, MCU status signals, ESD on accessible connectors; mains-input and SMPS protections in the power-supply stage | Open — protection review in progress. **Stage 4 speaker protection resolved (CR-25):** discrete detector, hybrid relay + MOSFET switch, HW-PROT-001 … 007. **Output short circuit resolved (CR-27):** HW-PROT-008. **Speaker-terminal ESD resolved (CR-28):** HW-PROT-009. **Output-MOSFET gate clamp resolved (CR-29):** HW-PROT-010. **Rail fuses and supply over-current shutdown (CR-30):** HW-PSU-022. **Bias fail-safe (CR-31):** HW-PROT-011, HW-PSU-023, HW-PSU-024. **Speaker-terminal RF immunity (CR-32):** HW-PROT-012. **Input-connector ESD (CR-33):** HW-IN-016. **65 °C cut-off confirmed (Rev. 0.5.559):** HW-THM-005 unchanged. Every Stage 4 item is now specified; the whole set is reviewed again with the other stages. The UPC1237 alternative was not chosen (no SPICE model, transformer-AC sensing ill-suited to the SMPS) | Stage 4 output, Zone D, PSU |
| DEC-27 | Stage 4 input-pair emitter degeneration R\_E and compensation | **Resolved (CR-24):** R\_E = 100 Ω with two-pole compensation (100 pF + 100 pF, RTP 2.2 kΩ, Rz 330 Ω). Round 3: no Miller setting meets HW-DIST-002 at 20 kHz (and R\_E 220 Ω with Miller fails SMPTE IMD); the chosen design gives 0.0032 % at 20 kHz, 59.7° of phase margin, 27 dB of gain margin and +43 V/µs with the input filter bypassed (Spec §8) | — |
| DEC-28 | Stage 4 driver pair: TTC004B/TTA004B or MJE15032/MJE15033 | **Resolved (CR-23):** TTC004B/TTA004B. In simulation the MJE pair's ≈ 90 pF base–collector capacitance slows the rising edge (21 against 32 V/µs), overshoots 18 % on a square wave and gives the smallest stability margins (Spec §8) | — |
| DEC-29 | Stage 4 DC handling: DC servo or coupling capacitors | **Resolved (CR-23):** ESP non-inverting DC servo. Coupling capacitors gave 7–163 mV of output offset in every simulated variant (REQ-08: ±5 mV); with the servo the offset is the servo op-amp's own Vos. The Rev. 2.0 servo is positive feedback at DC (polarity error) and is not used (Spec §8) | — |
| DEC-30 | Board partition (CR-26) | **Resolved (Rev. 0.5.54):** the power supply on its own PCB in its steel compartment, linked to the main PCB by cables (screw terminal blocks or PC-style power connectors, chosen in the power-supply stage); every other circuit on **one main PCB**, two layers (four at most), components on the top side, divided into zones (Spec §2.1); the Bluetooth RF section deferred (DEC-11). Rejected: the power supply on the main PCB (the whole board would carry mains voltage, the converter's fields would sit beside the 47–100 kΩ EQ nodes on a board without a solid ground plane, and a revision of the riskiest block would mean remaking the whole board) | Layout, power-supply stage |

### 6.2 Technical risks (prioritized)

| ID | Risk | Why it matters | Mitigation |
| --- | --- | --- | --- |
| RISK-01 | SMPS noise or EMI degrades the noise floor or fails emission limits | Core fidelity goal; legal sale | Early pre-compliance scan; LDO post-regulation; steel compartment |
| RISK-02 | Offline SMPS safety approval effort | Mains safety; schedule | Qualified safety review |
| RISK-03 | Radio type-approval with a bare Bluetooth chip | A chip, unlike a module, carries no radio certification; cost and time | Copy the vendor reference RF layout exactly; budget for RF testing |
| RISK-04 | Front-end clipping (F-03) | Audible distortion in EQ modes | DEC-03 closed (CR-19), ≈ 2.8 dB margin at +12 dB boost. Adjacent graphic bands boosted together can exceed +12 dB and use up that margin: check in SPICE (experiment 1). Graphic EQ (Rev. 0.74, SIM node-level): ≥ 2.73 dB at every op-amp output for settings inside the HW-GAIN-001 clause; all ten bands at full boost −0.85 dB (clips, outside the clause) |
| RISK-05 | 3- and 5-gang controls unavailable or poor tracking | Blocks EQ and display design | Supplier quotes first; fallbacks in Spec §4.5. Rev. 0.75: 5 × PTD905 (5-gang) and 10 × PTD903 (3-gang) for the parametric EQ; the PTD905 is a factory-order part, and its datasheet guarantees tracking only to ±3 dB (−40 … 0 dB), not the ±5 % f₀ of HW-PEQ-010 |
| RISK-06 | 4 Ω swing at ±28 V short of the ≈ 4 dB headroom (gate drive, source-resistor and driver drops at 5 A) | Clean transients above rated power | Simulated (round 3, ideal rails): 0.91 % THD at 20.0 V peak / 50.2 W into 4 Ω, ≈ 4.0 dB above 20 W; bench on the real rails; rail may be raised slightly (Spec §9.6) |
| RISK-07 | Relay switching clicks (seven relays since Rev. 0.82; were five) | User experience | Mute sequencing (HW-MUTE-002); measure transients |
| RISK-08 | Component longevity (CS8416, MCU) | Maintainability | Lifecycle check; discrete fallback |
| RISK-09 | Fine-pitch BGA (IS2083BM, 82-ball VFBGA) assembly and rework | Prototype yield; PCB technology (via-in-pad/microvias) | Professional assembly, X-ray inspection |
| RISK-10 | Display SPI or backlight PWM noise audible | Fidelity | Low SPI clock, quiet when idle, PWM ≥ 25 kHz |
| RISK-11 | SNR ≥ 100 dB(A) with the EQ is tight: it leaves ≤ 17 µV(A) of noise at the EQ output for the whole front end and ≈ 80 EQ op-amp sections (graphic 40, parametric ≤ 42, Spec §4.8) | HW-SYS-002 | SPICE noise analysis before EQ layout; low-impedance EQ networks; low-noise op-amps where the source impedance allows. Status (SIM): graphic EQ 12.4 µV(A) flat (Rev. 0.74), parametric EQ 15.3 µV(A) flat (Rev. 0.78), each alone; one parametric band at +12 dB and maximum Q 18.3 µV(A) |
| RISK-12 | Thermal margin of 7 °C between the 55 °C normal heatsink limit and the earliest trip of the 65 °C ± 3 °C cut-off; the worst instantaneous junction reaches ≈ 119 °C at the latest trip (Calculations §8.5); the MOSFET temperature coefficients used for the bias network are read from typical datasheet curves | Nuisance trips; idle-current drift outside ±10 % | Thermostat with ≤ ±3 °C tolerance; heatsink Fischer SK 651, 100 mm (Rev. 0.5.559): ≈ 0.39 °C/W read from the maker's curve, only ≈ 2–3 % margin, so the heat run on the first prototype (experiment 3) decides; fallback: a longer cut of the same profile (150 mm ≈ 0.34 °C/W), or the optional fan recommended in Hardware Specifications §8.1 |

### 6.3 Recommended first experiments

1. **Gain-staging SPICE** of jack gain → Stage 1 → Stage 2 → GEQ/PEQ → pad → volume → buffer on ±17 V rails, for 2 V RMS (RCA) and 1 V RMS (jack) at +12 dB boost, including adjacent graphic bands boosted together (confirms the HW-GAIN-001 margin), plus a noise analysis of the same chain against the HW-SYS-001/002 budget (RISK-11).
2. **Sourcing check** of 3-gang sliders and 5-gang rotary pots (closes RISK-05 or triggers the fallback).
3. **Stage 4 bench test** (simulation done: Stage 4 Simulation Reports, Rounds 1–3), at ±28 V and 450 mA idle: loop stability with layout parasitics (square wave into 8 Ω, 8 Ω ∥ 2.2 µF and open load), 4 Ω maximum swing and headroom on the real rails, THD+N and IMD (§4.9), output offset and servo low-frequency corner, then a heat run on the shared heatsink: heatsink temperature (HW-THM-003), idle-current drift with the two-part bias network after the warm trim (HW-THM-006), cut-off trip and restart (HW-THM-005).
4. **Single-band gyrator prototype** (1 kHz) with the proposed op-amps: f0, Q, THD, noise.
5. **Input-relay board:** RCA + jack + K-ANA + K-SRC; measure input-to-input crosstalk and switching transients.
6. **Digital-input bring-up:** CS8416 + PCM5102A first, then the IS2083BM on a test PCB built to the vendor reference layout; measure DAC level and noise (confirms the 0 dBFS = 2.0 V RMS pad, HW-DAC-003).
7. **SMPS noise experiment:** LDO-post-regulated rail from a representative converter feeding one preamp channel; measure the output noise spectrum.
