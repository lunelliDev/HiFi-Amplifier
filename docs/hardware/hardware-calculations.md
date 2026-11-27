# Hi-Fi Stereo Amplifier — Hardware Design Calculations Rev. 0.822

Nov 26, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. This is the first issue of this document.

## 0. Purpose and conventions

This document holds every derivation behind the numbers in the *Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.82* (what) and *Hardware Specifications Rev. 0.822* (how). Each section gives the formula, its inputs, the result and the requirement it supports, so any value can be re-checked or recomputed when an input changes. Nothing here has been measured. Where a Stage 4 value was finally set by simulation (Stage 4 Simulation Reports, Rounds 1–3, `docs/simulation-reports/`), the section gives the hand estimate and the simulated value side by side; the bench confirms both.

Every input is tagged with its source:

| Tag | Meaning |
| --- | --- |
| **REQ** | A decided requirement value |
| **DS** | Read from a datasheet in `docs/datasheets/` (IRFP240, IRFP9240: Vishay; BD139: onsemi BD135/D; TLA431: TI SNVSCR4D; TTC004B / TTA004B: Toshiba; OPA141: TI; TL431: SLKOR, SOT-23, used up to Rev. 0.2.1; speaker-protection switch, Rev. 0.5.54: G2RL: Omron en-g2rl; CSD19531Q5A: TI SLPS406B; VOM1271: Vishay 83469 Rev. 1.9; SMBJ: Vishay SMBJ5.0A thru SMBJ188A; 2N7002: onsemi NDS7002A/D Rev. 11; 1N4148 SOD-723: SLKOR Rev. 1; DC detector, Rev. 0.5.55: TLV1824: TI SNOSDC8E; rail monitor, Rev. 0.5.551: TLV1822 (same datasheet), TLA431B (TI SNVSCR4D; TLA431A from Rev. 0.821, same datasheet); ATL431LI-Q1, Rev. 0.821 (considered, rejected): TI SNVSBB0A; timing and latch, Rev. 0.5.552: CD4093B: TI SCHS115D, CD4013B: TI SCHS023; status lines, Rev. 0.5.553: STM32G0C1xC/xE: ST DS13564 Rev. 5, used as the STM32G0-family reference for the I/O characteristics until the selected MCU's own datasheet is added; short-circuit disconnect, Rev. 0.5.555: LTV-827S: Lite-On LTV-8X7 series DS-70-96-0016 Rev. S; speaker-terminal TVS, Rev. 0.5.556: SZ1SMB series: Littelfuse, revised 10/25/24 v.2; output clamp diodes, Rev. 0.5.556: MURS320: XINNUO MURS320 thru MURS360, version 02; gate–source clamp, Rev. 0.5.557: SMBJ5333A–SMBJ5388A Zener diodes: EVVOSEMI; heatsink, Rev. 0.5.559: Fischer Elektronik SK 651 75 SA data sheet page, with the Digi-Key product attributes of the same part; front end, Rev. 0.5.560: PESD5V0G1BL: Nexperia product data sheet (used up to Rev. 0.821); input ESD diode, Rev. 0.822: TVSD0402ESXF050-100P: Tai-Tech TVSD0402ESXF series data sheet; OPA1612: TI, V\_os, I\_b, short-circuit current (Rev. 0.5.565); OPA1642: TI, input common-mode range (V−) − 0.1 V to (V+) − 3.5 V) |
| **SIM** | Result of the Stage 4 simulations (ngspice, manufacturer models), with the report section |
| **DS-curve** | Read by eye from a typical-characteristics graph; lower accuracy |
| **Rev. 2.0** | Carried over from the original amplifier specification or the first prototype |
| **Assumption** | An engineering estimate, to be replaced by a measured or selected value |

**Changes in Rev. 0.822:** §4: the input ESD diode becomes the Tai-Tech TVSD0402ESXF050-100P (Hardware Specifications Rev. 0.822; the PESD5V0G1BL is out of stock). Input-impedance table recomputed for C\_ESD 10 pF typ and 18 pF (assumed maximum, none in the datasheet); HW-IN-001 holds up to C\_ESD ≈ 31 pF. ESD clamp, signal margin and leakage bound restated with its figures (≤ 12 V at 8 kV contact; V\_BR ≥ 5.5 V; ≤ 80 nA, bound 0.0028 %). The INPAQ TVL0201015VAA0DG was checked and rejected: its ≤ 1 µA gives a 0.035 % bound. DS list updated. The Hardware Requirements stay at Rev. 0.82.

**Changes in Rev. 0.821:** U304 (rail monitor) and U308 (DC detector) become TLA431A (1 %) instead of TLA431B (0.5 %), which cannot be obtained (Hardware Specifications Rev. 0.821); C306 / C307 stay 100 nF. Reference band 2.4485 … 2.537 V (was 2.4615 … 2.524 V), every worst case recomputed by the same corner search: §13.1 `VREF_DCD` 7.305 … 7.671 V, trip points 1.39 … 1.60 V, 20 Hz half-wave worst-case margin 35 %, ±28 V fault ≤ 23.6 ms, U308 ≤ 18 mW, R304 ≤ 16 mW; §13.2 connect **26.39 … 27.61 V** (outside 26.5 … 27.5 V: new "Known limitation" paragraph), disconnect 23.14 … 24.84 V, margin to normal operation 1.7 V; §13.3 detection plus switching ≤ 23.6 ms + < 1 ms; §13.8 +12 V watch 10.65 … 11.11 V rising, 10.18 … 10.61 V falling, hold-up 3.1 ms; §13.9 / §13.11 short-circuit trip time ≈ 33 … 41 ms and C320 boot time ≤ 0.129 s, unchanged in effect. Why the ATL431LI-Q1 B grade was not used: §13.2.

**Changes in Rev. 0.81:** §15.3 rewritten (CR-39): the DC-pilot slider sensing is removed; the sense slider ganged with each graphic-EQ slider (reading, resolution, load on the filtered 3.3 V, knob-cap play); worst-case output DC recomputed without the pilot (≤ 75 / 82 mV at the EQ output, ≈ 25 mV at the Stage 4 input); headroom without the pilot DC. §15 introduction: what the final simulation round included.

**Changes in Rev. 0.781:** §16.2: the integrators' DC without a leak resistor, and the worst-case output DC of the parametric EQ (≈ 44 mV at the Stage 4 input, HW-PA-005 ±50 mV); §16.4: resistor tolerances (R\_d pair, R4 / R5, R\_bq / R\_Lq); new §16.8: the parametric-EQ supply branch filter. The Hardware Requirements stay at Rev. 0.78.

**Changes in Rev. 0.78:** new §16, the parametric-EQ cascade (CR-36, Hardware Specifications Rev. 0.78 §4.5): stage relations, the state-variable filter (transfer, f₀, Q, unity band-pass peak), the frequency network and its law, the Q network (×0.5 values) and its load on the gain-pot wiper, dynamic-range scaling, compensation of the stage summers and the re-inverter, noise, and the simulated figures (tagged SIM, `simulations/frontend/run_peq_c.py`, `out/stages/peq_final2`). (Rev. 0.75 changed only the Requirements and Specifications.)

**Changes in Rev. 0.742:** §4: input impedance with the new 10 MΩ Z-buffer bias resistor; RF-filter tolerance. §15.3: slider-reading offset handled by a per-unit calibration (residual). New §15.5: graphic-EQ supply branch filter (bead + 47 µF electrolytic): drop, resonance, peak impedance. The Hardware Requirements stay at Rev. 0.74.

**Changes in Rev. 0.741:** §15.3: R\_IN, R\_F and R\_B of the graphic EQ are 0.1 % (user decision, was an assumption of the output-DC bound); the bound is unchanged. The Hardware Requirements stay at Rev. 0.74.

**Changes in Rev. 0.74:** §15 completed for the graphic EQ (CR-38): §15.2 values adopted (decision 8; DEC-15 resolved for the graphic EQ, E24); SIM figures replaced by the final round with those values (`out/stages/geq_final_cw10`: slider 20 kΩ, C\_W 10 µF, pilot on, node-level headroom); §15.3: C\_W set to 10 µF, worst-case output DC from datasheet maxima (new), slider-reading offset from the same DC errors (new; the Rev. 0.725 pilot residual of ≈ 1 mV was understated: ≈ 10 mV), headroom at node level.

**Changes in Rev. 0.725:** new §15, the graphic-EQ cascade (CR-38, Hardware Specifications Rev. 0.725 §4.4): stage relations and range, the MFB band-pass formulas and the proposed E24 / E96 values at Q 1.0 (decision 8 open), the DC-pilot slider sensing (pilot level, sense span and resolution, RC, headroom), and the simulated figures (tagged SIM, `simulations/frontend/run_geq_cas.py`).

**Changes in Rev. 0.7:** §11 (graphic-EQ gyrator cells) marked superseded: the graphic EQ changed to an interpolating constant-Q design with one 2nd-order multiple-feedback band-pass filter per band (CR-35, Hardware Specifications Rev. 0.7 §4.4). Its calculations follow when the summing stage and values are decided.

**Changes in Rev. 0.5.565:** new §5.5, the Stage 2 preamp (front-end Stage 2, CR-34): the output isolation network (feedback crossover, R\_iso dissipation), output current at the 600 Ω minimum load (HW-EQ-104), noise of R\_f, the output DC budget (HW-FE-004) and why no coupling capacitor is used. Simulated figures from `simulations/frontend/run_stage2_iso.py` are tagged SIM.

**Changes in Rev. 0.5.560:** §4 extended to the whole input network (front-end Stage 1, CR-33): input impedance against frequency with the RF filter, the DC-blocking capacitor and the ESD diode; low corner; ESD clamp and leakage. §5.1 restated with the clipping limit of each front-end op-amp in its own configuration (was one ±15.5 V level). DS list: Nexperia PESD5V0G1BL; OPA1642.

**Changes in Rev. 0.5.559:** new §14.11, local supply and bias-string decoupling (C115 … C122); §14.7 item 5: the front-end buffer fault is deferred to the front-end stage. New §8.6, the selected heatsink (Fischer SK 651 cut to 100 mm): thermal resistance from the maker's length curve and the distributor's 75 mm value, margin, temperatures recomputed, cut-off margin. DS list: Fischer SK 651 data sheet.

**Changes in Rev. 0.5.558:** new §13.11, the bias fail-safe (HW-PROT-011, HW-PSU-023, HW-PSU-024, CR-31): the bias-string faults and their power, why neither the converter's over-current shutdown nor the rail fuses stop them, LED current and trip time, the rails-off time budget, junction estimates during the trip, the boot blanking (C321 / R336 / Q305) against the C320 power-up time, ratings of the new parts; the junction excursion during the trip accepted; the power-up order of HW-PSU-024 derived from the blanking time; the fault simulated (`biasfault`: four faults, output +19 … +20 V, lower MOSFET 144–174 W, lower LED 13.5–15.3 mA). New §13.12: RF immunity of the speaker terminals (HW-PROT-012, CR-32), simulated results against the ≤ 89 µV criterion. §13.9: comparator 4 inputs swapped and output inverted by Q307 (pointer to §13.11).

**Changes in Rev. 0.5.557:** §14.7 item 7 closed: gate stoppers R121 / R122 rated 1 W (§14.2 row); new §14.10, rail fuses (2 × T 12.5 A) as backup to the converter's over-current shutdown (HW-PSU-022, CR-30). new §13.10, the output-MOSFET gate–source clamp (HW-PROT-010, CR-29): two back-to-back SMBJ5349B per MOSFET, clamp levels, fault current and power, pad area, capacitance assumption; §14.7: new follow-up on the gate stoppers' dissipation in that fault; DS list: EVVOSEMI SMBJ5333A–5388A. §9.6: the set-up value is read between the new test vias across both source resistors in series, 297 mV for 450 mA (was 149 mV across one), with the error from the output-node copper inside the reading and the meter resolution. §14 (tolerances, R123 / R124): restated for the two-resistor reading.

**Changes in Rev. 0.5.556:** §12.8: input over-voltage of the DC servo checked, no parts needed; new §14.9: output clamp diodes D116 / D117 (MURS320) from the output to each rail. §13.5: new "Speaker-terminal TVS" paragraph and rating row: D109 / D209 (Littelfuse SZ1SMB30CAT3G, bidirectional) from `SPK_x` to `PGND` at the speaker terminal block for ESD (HW-PROT-009, CR-28, Hardware Requirements Rev. 0.5.556): stand-off, ESD rating, clamp, sharing of the inductive kick with D108, temperature derating, capacitance. DS list: Littelfuse SZ1SMB datasheet.

**Changes in Rev. 0.5.555:** §13.6: new "Short drop-outs" paragraph: how much of the power-on delay remains after a rail or +12 V drop-out of a given length (HW-PROT-003 restated in Hardware Requirements Rev. 0.5.555). §13.1, §13.8: the false DC-fault latch after a deep +12 V dip is accepted as a known limitation (was a follow-up). New §13.9 (Nov 14, 2026): the output current limiter (V-I, set v1, 220 pF collector–base fix) and the latched short-circuit disconnect (LTV-827S, 1 kΩ LED shunts, 10 kΩ / 220 kΩ / 2.2 µF, U303 comparator 4), HW-PROT-008, CR-27; §14.7 item 5 updated; DS list: Lite-On LTV-8X7. §13.4: worst-case +12 V load ≈ 106 mA (12.6 V, coil resistance −10 %), against HW-PSU-014 restated as ≥ 150 mA (Nov 14, 2026). §13.2, §13.5, §13.8: the +12 V tolerance of 12 V ± 5 % is now a requirement (HW-PSU-014, REQ); it was an Assumption.

**Changes in Rev. 0.5.554:** §13.1: the DC detector's offset and threshold ladder are fed from a 7.49 V TLA431B reference (`VREF_DCD`) instead of +12 V filtered by 47 ms (`+12V_DET`), which let a sustained +12 V step of ≈ 0.7–0.8 V, or the slow +12 V fall at every power-off, latch a false DC fault (the thresholds followed +12 V within 47 ms, the node only within 0.381 s). New R137, R138, ladder and reference values; trip points 1.40 … 1.60 V worst case (was 1.33 … 1.68 V), ±28 V fault trip ≤ 23.5 ms (was 24.7 ms), 20 Hz half-wave margin 36 % worst case (was 32 %); immune to +12 V changes down to 8.9 V; block 2 now draws ≈ 2.5 mA. §13.3: detection plus switching ≤ 25 ms. §13.4: detector line updated (≈ 4.5 mA, still ≈ 5 mA). New §13.8 and §13.2: a +12 V watch on a third comparator of U303 (now a TLV1824 quad), output into `RAILS_OK`, disconnects the speakers in order at 10.23 … 10.56 V and reconnects at 10.71 … 11.05 V; new 220 µF hold-up capacitor C319 gives 3.2 ms to switch the MOSFETs off before the relay can drop out; rail-monitor disconnect points now 23.29 … 24.69 V. §13.6: Q301 moved from the power-on timer to the `EN_SW` timer, so arming and the power-on delay overlap: connection 1.74 … 5.40 s after the rails are OK in every power-up order (was up to 10.4 s after +12 V when the rails came up before arming ended); the CD4013B clamp-current figure corrected (4 … 7 mA). Hardware Requirements unchanged (Rev. 0.5.553).

**Changes in Rev. 0.5.553:** new §13.7, the status lines to the MCU (block 5): 2N7002 open-drain stages driven by `EN_SW`, `OK_L`, `OK_R`, logic levels against the STM32G0 input thresholds, leakage, edge times of the MCU-side network, fail-safe reading, the over-voltage limit of the MCU's FT pins. §13.6: the boot note now says block 5 uses Q̄ (`OK_x`), so the latches' boot state gives no false fault. §13.4: the detector line covers blocks 2–5.

**Changes in Rev. 0.5.552:** new §13.6, the speaker protection's timing and latch logic (block 4): CD4093B Schmitt thresholds at 12 V, the arming, 3 s, 50 ms and 30 ms RC timers with their worst-case spread, the fast switch-off paths, clamp currents, power-up behaviour (Hardware Requirements and Specifications Rev. 0.5.552).

**Changes in Rev. 0.5.551:** §13.2 rewritten for the rail monitor as designed (block 3): TLA431B reference at ≈ 1 mA, +V\_PA divider, −V\_PA divider referred to the reference, hysteresis from the shared open-drain output `RAILS_OK`, worst-case thresholds including the reference's temperature drift and its lower operating current (left out in Rev. 0.5.51), which led to the connect threshold being stated as ≥ 26.5 V (Hardware Requirements Rev. 0.5.551).

**Changes in Rev. 0.5.55:** §13.1 rewritten for the DC detector as designed (block 2): level-shifted window on +12 V (three-resistor network, 3.3 µF film, τ = 0.381 s, shared threshold ladder, TLV1824), the single-half-wave music check that the Rev. 0.5.51 design (τ = 0.22 s) nearly failed, worst-case tolerances, trip times against HW-PROT-002's new ≤ 25 ms, speaker power with the voice-coil resistance R\_e instead of the nominal impedance, the DC-servo failure case, the power-up arming requirement for block 4 (≥ 2 s), the filtered `+12V_DET` branch against +12 V disturbances. §13.3 fault energy and §13.4 detector note updated (Hardware Requirements and Specifications Rev. 0.5.55).

**Changes in Rev. 0.5.54:** new §13.5, the speaker-protection switch with its selected parts (Hardware Specifications Rev. 0.5.54 §8.2): MOSFET gate drive against temperature, conduction loss and series resistance, off-state voltage with the TVS clamp, inductive energy at switch-off, driver turn-on time, driver LED current, relay coil and carry current, small-part ratings. §13.4 recomputed for the selected parts (≈ 93 mA, 1.1 W, was ≈ 100 mA, 1.2 W) and its standby statement corrected (the detector keeps drawing ≈ 5 mA while the speakers are disconnected).

**Changes in Rev. 0.5.53:** new §14.8, speaker output connectors: current and voltage of the board terminal blocks J101 / J201 and the rear-panel binding posts, with a connector derating rule D4 (Assumption, like D1–D3), and the resistance of the board-to-panel wiring (Hardware Specifications Rev. 0.5.53). The Hardware Requirements are unchanged.

**Changes in Rev. 0.5.52:** new §14 with the Stage 4 component ratings: stresses simulated at the 28.5 V upper rail limit (`run_stress.py`), power, voltage and semiconductor checks against derating rules (stated as assumptions: no derating requirement exists yet), pulse stresses (RC-filter resistors at power-up, Zobel with square waves), and every tolerance traced to its requirement (source resistors 1 % for HW-THM-006, input-stage and mirror resistors 0.1 % for the simulated matching, tail resistor 1 % for REQ-06, servo parts for REQ-05 and REQ-08); follow-ups listed in §14.7. §9.4: the bias network's coarse setting is a 10 kΩ 25-turn trimmer (RV102) in series with R\_b = 3.3 kΩ fixed (R119), replacing the select-on-test R\_b, so no part is soldered per MOSFET pair: range, resolution, power and fail-safe derived; §14 ratings and tolerances updated to match (Hardware Specifications Rev. 0.5.52). The Hardware Requirements are unchanged.

**Changes in Rev. 0.5.51** (CR-25): new §13 with the Stage 4 speaker-protection figures: DC-detector filter, music margin and trip times, load on the amplifier, rail-threshold tolerances, switching timing and supply power.

**Changes in Rev. 0.5.5** (CR-23, CR-24; numbered with the Hardware Requirements and Specifications): §5.2 recomputed for the Stage 4 gain of 20.12 and the 0.40 dB divider at its 1 kΩ input. §9 reworked for the bias network as designed: BD139 on the MOSFET body with multiplication ≈ 5.4 (hand estimate ≈ 6; set by simulation), TLA431 data in place of the SLKOR TL431, Rb list 3.3–10 kΩ, R10 2.2 kΩ, warm trim; drivers TTC004B / TTA004B only. New §12: Stage 4 circuit values (input stage, crossover, two-pole compensation, slew rate, input network and feedback, input filter, supply filter, DC servo, drivers and R10, Thiele network, mirror headroom). §3 gives the simulated slew rates.

**Changes in Rev. 0.2.1:** new §10.1 with the mains-input figures (input power and current, inrush, X-capacitor discharge, earth leakage) kept as input data for the power-supply stage, after the protection layer was removed for redesign (CR-22). No other value changed.

**Changes in Rev. 0.2:** §9.4–§9.5 updated for DEC-25: the flat part of the bias network is a TL431, with its values checked against its datasheet (SLKOR TL431, SOT-23); select-on-test table with tolerance spread; industrial temperature grade and no capacitor across the bias network required; the drift of the actual VAS current source is derived; drivers are confirmed on the PCB, with two alternative pairs.

**Changes in Rev. 0.1:** first issue. Collects the calculations behind CR-18 (output power, Class A), CR-19 (gain structure), CR-20 (noise and distortion budget) and CR-21 (thermal design and bias network), plus the earlier slew-rate, power-supply, EQ and RF-filter figures.

## 1. Output power, voltage and current (REQ-02, REQ-03)

For a sine wave into a resistive load R\_L:

V\_RMS = √(P · R\_L)  V\_peak = √2 · V\_RMS  I\_peak = V\_peak / R\_L

| Case | V\_RMS | V\_peak | I\_peak |
| --- | --- | --- | --- |
| 10 W into 8 Ω (REQ-02) | 8.94 V | 12.65 V | 1.58 A |
| 20 W into 4 Ω (REQ-03) | 8.94 V | 12.65 V | 3.16 A |

The 4 Ω figure is twice the 8 Ω figure because the same voltage swing drives twice the current into half the impedance.

**Headroom (CR-18).** With the ±28 V rails (Rev. 2.0), the output can swing ≈ 20 V peak (28 V minus ≈ 8 V of gate-drive, source-resistor and driver drops; Rev. 2.0 design, to be confirmed by simulation, RISK-06):

- Maximum power: 20² / (2 · 8) = 25 W into 8 Ω; 20² / (2 · 4) = 50 W into 4 Ω (5 A peak).
- Headroom above rated power: 20 · log₁₀(20 / 12.65) = **4.0 dB**.

**Loudness reference (used to choose the rated power).** Sound pressure at the listener:

SPL = S + 10 · log₁₀(P / 1 W) − 20 · log₁₀(d / 1 m)

With S = 87 dB/W/m (Assumption: typical bookshelf speaker) and d = 2.5 m (Assumption):

| Power | 1 W | 5 W | 10 W | 25 W |
| --- | --- | --- | --- | --- |
| Peak SPL at the listener | 79 dB | 86 dB | 89 dB | 93 dB |

## 2. Class A region (REQ-04)

In a push-pull output stage both devices conduct while the load current stays below twice the idle current I\_q. The largest sine that stays in Class A therefore has I\_peak = 2 · I\_q:

P\_A = (2 · I\_q)² · R\_L / 2 = **2 · I\_q² · R\_L**

| I\_q | Class A into 8 Ω | Class A into 4 Ω |
| --- | --- | --- |
| 450 mA (REQ-04) | 3.24 W | 1.62 W |
| 750 mA (Rev. 2.0, check) | 9.0 W | 4.5 W |

The Rev. 2.0 figure (Class A to 9 W at 750 mA) agrees with the formula.

## 3. Slew rate (REQ-06, HW-OPA-001, HW-SYS-008)

The slope of a sine wave is largest at its zero crossing:

SR\_min = 2π · f · V\_peak

| Stage | V\_peak | at 20 kHz | at 100 kHz | Requirement and margin |
| --- | --- | --- | --- | --- |
| Front end, ±17 V rails | 15.5 V (§5.1) | 1.95 V/µs | 9.74 V/µs | HW-OPA-001: ≥ 10 V/µs |
| Stage 4, full ±28 V swing | 20 V | 2.51 V/µs | 12.57 V/µs | REQ-06: 40 V/µs, 3.2× margin |
| Whole system | 20 V | — | 12.57 V/µs | HW-SYS-008: ≥ 25 V/µs (2× the need) |

Simulated Stage 4 (SIM: Round 3 §10.4): +43 / −59 V/µs with the input filter bypassed (REQ-06 as restated), +36 / −39 V/µs with it; the filter (§12.6) is what limits the edge, by design.

## 4. Input network (HW-IN-001, HW-IN-014 … 016; Stage 1, CR-33)

Per connector, in signal order (Hardware Specifications §3.1, Rev. 0.5.560): ESD diode (TVSD0402ESXF050-100P since Rev. 0.822; PESD5V0G1BL before) to ground → 4.7 µF in series → 100 kΩ to ground → 1 kΩ series → 220 pF to ground → Z-buffer (RCA) or jack ×2 stage.

**RF filter.** f\_c = 1 / (2π · R · C) = 1 / (2π · 1 kΩ · 220 pF) = **723 kHz** (Rev. 2.0 values), far above the audio band and the 100 kHz bandwidth target.

**Input impedance** (Rev. 0.5.560). Z\_in = 1/(jω · 4.7 µF) + [100 kΩ ∥ (1 kΩ + 1/(jω · 220 pF)) ∥ 1/(jω · C\_ESD)], C\_ESD = 10 pF typ (DS; no maximum given) / 18 pF (Assumption: the PESD5V0G1BL's maximum, 1.8 × typical; Rev. 0.822, was 11 / 18 pF of the PESD); the buffer input is negligible:

| Frequency | No ESD diode | C\_ESD 10 pF | C\_ESD 18 pF | HW-IN-001 |
| --- | --- | --- | --- | --- |
| 1 kHz | 99.0 kΩ | 99.0 kΩ | 98.9 kΩ | ≥ 95 kΩ: met (−1 % for a 1 % resistor: 97.9 kΩ) |
| 10 kHz | 58.2 kΩ | 56.6 kΩ | 55.3 kΩ | — |
| 20 kHz | 33.7 kΩ | 32.4 kΩ | 31.5 kΩ | ≥ 30 kΩ: met, ≈ 5 % margin at 18 pF; the limit is C\_ESD ≈ 31 pF (with the bias resistor below) |

**With the Z-buffer bias resistor** (Rev. 0.742: 10 MΩ from the buffer input, i.e. across the 220 pF, to ground): Z\_in = 1/(jω · 4.7 µF) + [100 kΩ ∥ (1 kΩ + (1/(jω · 220 pF) ∥ 10 MΩ)) ∥ 1/(jω · C\_ESD)]: **98.00 / 97.93 kΩ at 1 kHz** (C\_ESD 10 / 18 pF; Rev. 0.822), 96.98 kΩ with the 100 kΩ 1 % low; 56.4 / 55.1 kΩ at 10 kHz; **32.41 / 31.45 kΩ at 20 kHz**; 30.0 kΩ is reached at C\_ESD = 31.1 pF: HW-IN-001 still met (≥ 95 kΩ, ≥ 30 kΩ). At DC 100 kΩ ∥ 10.001 MΩ = 99.0 kΩ, so the low corner stays 1 / (2π · 99.0 kΩ · 4.7 µF) = 0.34 Hz. Offset with no source connected: I\_b · 10 MΩ ≤ 20 pA · 10 MΩ = 0.2 mV (DS); with a source, ≤ 20 pA · 101 kΩ ≈ 2 µV. Thermal noise of 10 MΩ, as a current √(4kT / R) = 0.04 pA/√Hz into the ≈ 100 kΩ node: 4 nV/√Hz, against the 100 kΩ's own 40 nV/√Hz (+0.5 % in power).

**RF-filter tolerance** (Rev. 0.742): 1 kΩ 1 % and 220 pF ±5 % → f\_c = 723 kHz ± ≈ 6 %.

The 220 pF filter capacitor already loads the input from ≈ 1 kHz up; "≥ 100 kΩ" (Rev. 0.5.559 and earlier) could not hold with it. With a 1 kΩ source the level change is ≤ 0.014 dB over 20 Hz–20 kHz (front-end round 1, §2).

**DC blocking** (HW-IN-015). f\_L = 1 / (2π · 100 kΩ · 4.7 µF) = **0.34 Hz**; at 20 Hz −0.0012 dB and 0.97° of phase. Whole amplifier from the analog inputs, with Stage 4's 0.0725 Hz (SIM, round 3): ≈ √(0.34² + 0.07²) ≈ **0.35 Hz** ≤ 0.5 Hz (REQ-05 restated). The capacitor sees at most the source's DC plus the signal (a few V) and the ESD diode's 13 V clamp: ≥ 50 V rating, polypropylene for low dielectric absorption and distortion.

**ESD** (HW-IN-016; Rev. 0.822). TVSD0402ESXF050-100P (DS): V\_RWM 5 V, V\_BR ≥ 5.5 V (7.0 V typ) at 1 mA, V\_C ≤ 8 V at 1 A and ≤ 12 V at 8 A (8/20 µs), V\_CL ≤ 12 V at 8 kV contact (IEC 61000-4-2, measuring point not stated), R\_dyn 0.2 Ω typ (TLP 100 ns), ±30 kV contact and air. At the 8 kV first peak (≈ 30 A) the estimate is 7.0 V + 30 A × 0.2 Ω ≈ **13 V**; the datasheet's ≤ 12 V figure is at a later point of the pulse. The 13 V estimate is kept for the checks below (unchanged from the PESD5V0G1BL, which gave the same 13 V: 6.8 V + 30 A × 0.2 Ω).

- Powered: 13 V is below the +17 V rail, so the op-amp's input diodes do not conduct.
- Unpowered (rails at 0 V): the pulse passes the 4.7 µF; the 1 kΩ + 220 pF filter (τ = 220 ns) slows it at the op-amp pin, so during the ≈ 60 ns pulse the pin stays well below 13 V and the current into the input diode is a fraction of (13 − 0.7) V / 1 kΩ ≈ 12 mA (Assumption: within the op-amp's pulse capability; the OPA1642 datasheet limits input current to 10 mA). Bench: ESD test powered and unpowered.
- Signal never reaches the diode's breakdown: 2.83 V peak (RCA maximum) against V\_BR ≥ 5.5 V.
- Leakage: ≤ 80 nA at 5 V (1 nA typ, DS), flowing into the source (the diode sits before the capacitor). A leakage that varied with the signal would add distortion through the source resistance: with a 1 kΩ source the worst-case bound (80 nA, all of it non-linear) is 0.08 mV, 0.0028 % of 2.83 V peak; with the typical 1 nA it is 0.00004 %. The bound is far above reality (the 80 nA is at 5 V, not 2.8 V), but the datasheet gives no lower figure: bench THD with a 1 kΩ source at 2 V RMS (front end ≤ 0.002 %, HW-FE-001).
- Rejected alternative (Rev. 0.822): INPAQ TVL0201015VAA0DG, leakage ≤ 1 µA at 5 V: the same bound is 1 mV, 0.035 %, above the 0.002 % front-end target, and its datasheet gives no lower figure.

## 5. Gain structure and signal levels (CR-19, HW-GAIN)

### 5.1 Front-end headroom (HW-GAIN-001)

- Worst signal: 2 V RMS source (REQ: HW-IN-003) × unity front end × 12 dB EQ boost: 2 · 10^(12/20) = 7.96 V RMS = **11.26 V peak**, at the EQ output.
- **Clipping limits per op-amp and configuration** (Rev. 0.5.560; was one ±15.5 V level for the whole front end, an Assumption). On ±17 V rails: the output swing limit, and for a follower also the input common-mode limit, whichever is lower (DS; front-end round 1, §0 and §2):

| Stage | Op-amp, configuration | Limit | Largest signal | Margin (≥ 2.5 dB) |
| --- | --- | --- | --- | --- |
| Jack ×2 stage | OPA1642, gain 2 | ±16.65 V (output 0.35 V from the rails) | 2.83 V peak (1 V RMS × 2) | 15.4 dB |
| Stage 1 Z-buffer | OPA1642, follower | **+13.5 V** (input common mode ≤ V+ − 3.5 V) / −16.5 V; simulated +13.5 / −16.5 V | 2.83 V peak | 13.6 dB |
| Stage 2 preamp | OPA1612, follower | ±15 V (input common mode) | 2.83 V peak | 14.5 dB |
| EQ summing / output stages | OPA1612 | ±16.4 V (output 0.6 V from the rails) | 11.26 V peak | 3.3 dB |
| EQ internal stages (gyrators, filters) | — | per design | — | to be set when the EQs are designed |

- The tightest point is the EQ output: 20 · log₁₀(16.4 / 11.26) = **3.3 dB** (the single ±15.5 V level gave 2.8 dB). An OPA1642 follower carrying more than ≈ 11 V peak would fail; none does in Stage 1.

For comparison, the earlier ±15 V rails (13.5 V peak) gave 1.6 dB, and the Rev. 2.0 preamp gain of ×3 limited the source to 13.5 / √2 / 3 / 3.98 = 0.80 V RMS (finding F-03).

### 5.2 Stage 4 gain (HW-GAIN-003)

- 26 dB → G = 10^(26/20) = **19.95 ≈ 20** (Rev. 2.0: 16, 24.08 dB). In a non-inverting feedback stage G = 1 + R\_f / R\_g, so R\_f / R\_g changes from 15 to 19.
- As designed (CR-24): R\_f = 1 kΩ, R\_g = R\_i = 52.3 Ω (E96) → G = 1 + 1000 / 52.3 = **20.12** (26.07 dB).
- Input divider: the output buffer drives Stage 4 through 47 Ω into R\_in = 1 kΩ, so Stage 4 receives 1000 / 1047 = **0.955** of the buffer's output (−0.40 dB). Gain from the buffer: 20.12 × 0.955 = **19.22** (25.67 dB; SIM: 25.72 dB).
- Buffer output for rated power: 8.94 V / 19.22 = **0.465 V RMS** (0.445 V RMS at the Stage 4 input).
- Buffer output at the swing limit (20 V peak = 14.14 V RMS): 14.14 / 19.22 = **0.736 V RMS**.
- Level plan (Spec §4.7): with the volume at maximum and the EQ flat the buffer gives 0.50 V RMS → 0.50 × 19.22 = 9.61 V RMS (13.6 V peak, 11.5 W / 8 Ω), 20 · log(20 / 13.6) = **3.4 dB** below the 20 V peak limit; rated 10 W at 20 · log(0.465 / 0.50) = **−0.6 dB** of volume.
- If an overall 26.0 dB from the buffer is wanted: R\_i = 49.9 Ω gives 1 + 1000 / 49.9 = 21.04 inside Stage 4 and 21.04 × 0.955 = 20.10 (26.06 dB) overall.

### 5.3 Pad before the volume control (HW-GAIN-004)

The pad is a divider whose lower leg is in parallel with the volume pot (50 kΩ, Assumption from the 12.5 kΩ worst-case source impedance in Spec §7.3):

R\_sh′ = R\_sh ∥ R\_pot = 1.0 kΩ ∥ 50 kΩ = 980 Ω  ratio = R\_sh′ / (R\_s + R\_sh′)

| Quantity | Formula | Value (R\_s = 3.0 kΩ, R\_sh = 1.0 kΩ) |
| --- | --- | --- |
| Ratio | 980 / (3000 + 980) | 0.246 → **−12.2 dB** |
| Output impedance | R\_s ∥ R\_sh′ | 739 Ω |
| Load on the EQ outputs and Stage 2 | R\_s + R\_sh′ | 3.98 kΩ |
| Peak current at full EQ boost | 11.26 V / 3.98 kΩ | 2.8 mA |

Levels with a 2 V RMS source, flat EQ, volume at maximum:

- Nominal −12 dB: 2 · 0.251 = 0.502 V RMS → × 19.95 = 10.0 V RMS → **12.6 W into 8 Ω**, ≈ 3 dB below the 25 W swing limit.
- With the E24 values (−12.2 dB): 9.83 V RMS → 12.1 W.
- Rated 10 W is reached at a volume setting of 20 · log₁₀(0.448 / 0.502) = **−1.0 dB**.

### 5.4 Jack gain and DAC pad (HW-IN-014, HW-DAC-003)

- Jack stage ×2 (R\_f = R\_g): 20 · log₁₀(2) = **+6.0 dB**, so a 1 V RMS portable source reaches 2 V RMS.
- DAC pad: 2.1 V RMS full scale (DS, PCM5102A product page) → 2.0 V RMS: ratio 2.0 / 2.1 = 0.952 = **−0.42 dB**. Starting values 100 Ω series / 2.0 kΩ shunt: 2000 / 2100 = 0.952.

### 5.5 Stage 2 preamp (HW-FE-003, HW-FE-004, HW-EQ-103, HW-EQ-104; CR-34, Rev. 0.5.565)

OPA1612 follower with R\_iso = 47 Ω at the output, R\_f = 100 Ω from the load side to the inverting input and C\_f = 4.7 nF from the op-amp output to the inverting input (Hardware Specifications §4.9). SIM figures: Stage 2 alone, TI OPA1612 model, `simulations/frontend/run_stage2_iso.py`.

**Isolation network.**

- Crossover between the two feedback paths: f\_x = 1 / (2π · R\_f · C\_f) = 1 / (2π · 100 Ω · 4.7 nF) = **339 kHz**. Below it the feedback comes from the load side of R\_iso (gain ×1 whatever the load); above it, from the op-amp output (the load capacitance is outside the loop).
- Same time constant as the 1 kΩ / 470 pF set (470 ns); both are stable (SIM: phase margin ≥ 67° and ≥ 74° from 0 to 10 nF); they differ in noise (below).
- Level change with load (HW-EQ-103, ±0.05 dB): SIM 0.00002 dB at 1 kHz and 0.006 dB at 20 kHz between 100 kΩ and 361 Ω (with 100 pF).
- R\_iso dissipation, worst case: a 15.5 V peak sine (front-end clipping, §5.1) into the 600 Ω minimum load (REQ: HW-EQ-104): I\_RMS = 15.5 / √2 / 600 Ω = 18.3 mA; P = (18.3 mA)² × 47 Ω = **15.7 mW** (0.1 W part).

**Output current at the minimum load (HW-EQ-104).** 2.83 V peak (REQ: HW-IN-003) / 600 Ω = **4.7 mA** peak; at the 15.5 V peak clipping level, 15.5 / 600 = **25.8 mA** peak. OPA1612 short-circuit current −62 mA typical (DS). DS Figure 27 (output voltage against output current), read on the ≈ 60 °C curve: at 25.8 mA the output voltage moves by only a few mV (DS-curve), so the ±16.4 V output limit of §5.1 still holds at the minimum load. SIM: 1.43 mA RMS at 2.83 V peak, 20 kHz into 1.4 kΩ ∥ 100 pF, of which 40 µA flows in C\_f.

**Noise.** Thermal noise of R\_f, which sits in series with the inverting input: √(4kTR) = √(4 × 1.38 × 10⁻²³ × 300 K × 100 Ω) = **1.29 nV/√Hz** (Assumption: 300 K). With the plain follower's SIM 1.25 nV/√Hz: √(1.25² + 1.29²) = 1.80 nV/√Hz (SIM: 1.80 nV/√Hz, **0.20 µV(A)**; plain follower 0.14 µV(A); with R\_f = 1 kΩ, 0.51 µV(A)). Against the 16.8 µV(A) allowed at the EQ output (§6) it is negligible: √(16.8² − 0.20²) = 16.799 µV(A) is left for the rest.

**Output DC (HW-FE-004).** Datasheet maxima at 25 °C, all assumed to add (temperature drift not included). DS: OPA1642 V\_os ≤ 3.5 mV (±18 V), I\_b ≤ 20 pA; OPA1612 V\_os ≤ 0.5 mV (±15 V), I\_b ≤ 300 nA (350 nA over temperature).

| Contribution | RCA / DAC path | Jack path |
| --- | --- | --- |
| Jack ×2 stage: OPA1642 V\_os × 2 | — | 7.0 mV |
| Z-buffer: OPA1642 V\_os (I\_b × 101 kΩ ≈ 2 µV, negligible) | 3.5 mV | 3.5 mV |
| Stage 2: OPA1612 V\_os + I\_b × R\_f = 0.5 mV + 300 nA × 100 Ω | 0.53 mV | 0.53 mV |
| **Total** | **4.0 mV** (≤ 5 mV) | **11.0 mV** (≤ 12 mV) |

On the DAC path the PCM5102A's own output offset adds to the 4.0 mV and must stay ≤ 1 mV for the limit to hold; its datasheet is not yet in `docs/datasheets/` (to check). Downstream, the pad divides the DC by 4 (§5.3): ≤ 2.7 mV at the volume control, far inside HW-PA-005 (±50 mV at the Stage 4 input) and the servo's ±67 mV range (§12.8).

**Why no coupling capacitor.** At the Stage 2 input a capacitor needs a bias resistor R\_b, whose drop I\_b × R\_b is a new offset: 300 nA × 100 kΩ = 30 mV, worse than without it; a low R\_b needs hundreds of µF to keep the low corner (HW-IN-015 allows ≤ 0.5 Hz for the whole chain and the input network already takes 0.34 Hz, §4). At the output, into 600 Ω for 0.5 Hz: C = 1 / (2π × 600 Ω × 0.5 Hz) = **530 µF**, an electrolytic in the signal path.

## 6. Noise budget (HW-SYS-001 … 003)

- Allowed total noise at the speaker for SNR = 100 dB(A) referred to 10 W / 8 Ω: 8.94 V × 10^(−100/20) = **89.4 µV(A)**.
- Residual allocation (output buffer + Stage 4, HW-SYS-003): 30 µV(A).
- Remainder for the front end, EQ and pad (noise adds as root-sum-of-squares): √(89.4² − 30²) = **84.3 µV(A)** at the speaker.
- Gain from the EQ output to the speaker at maximum volume: pad × Stage 4 = 0.251 × 19.95 = 5.01 (+14 dB).
- Allowed noise at the EQ output: 84.3 / 5.01 = **16.8 µV(A)** (the tightest figure, RISK-11).

Audibility check: noise power into 8 Ω is (89.4 µV)² / 8 Ω = 1.0 × 10⁻⁹ W; with the §1 loudness formula this is 87 − 90 − 8 = **−11 dB SPL** at the listener, below the threshold of hearing.

## 7. Distortion allocation (HW-SYS-004 … 007)

Each whole-system limit is the worst-case linear sum of the power-stage limit and the front-end limit (both distortions assumed to add in phase):

| Measure | Power stage | Front end | Whole system |
| --- | --- | --- | --- |
| THD+N, 1 kHz, 10 W / 8 Ω | 0.005 % | 0.002 % | 0.007 % |
| THD+N, 20 Hz–20 kHz | 0.010 % | 0.002 % | 0.012 % |
| SMPTE IMD | 0.010 % | 0.002 % | 0.012 % |
| CCIF IMD | 0.005 % | 0.002 % | 0.007 % |

## 8. Thermal design (CR-21, HW-THM)

### 8.1 Inputs

| Input | Value | Source |
| --- | --- | --- |
| Rails ±V\_PA = V\_cc | 28 V | Rev. 2.0 |
| Idle current I\_q | 0.45 A per channel | REQ-04 |
| Source resistors R\_S | 0.33 Ω | Rev. 2.0 |
| Output devices | 1 × IRFP240 + 1 × IRFP9240 per channel | Rev. 2.0 |
| Junction-to-case R\_thJC | ≤ 0.83 °C/W (both parts) | DS |
| Case-to-heatsink R\_thCS | 0.24 °C/W bare and greased (DS); **0.5 °C/W with an insulating pad** | DS / Assumption |
| Maximum junction temperature | 150 °C (both parts); design limit 125 °C | DS / REQ (HW-THM-004) |
| Maximum power dissipation | 150 W at T\_C = 25 °C, derating 1.2 W/°C (= 1 / 0.83) | DS |
| Ambient | 35 °C maximum | REQ (HW-THM-001) |
| Normal heatsink limit / cut-off | 55 °C / 65 °C ± 3 °C | REQ (HW-THM-003/005) |

The TO-247 tab is the drain, at ±V\_PA, so an insulating pad is needed on a shared heatsink; this is why R\_thCS is taken as 0.5 °C/W instead of the datasheet's 0.24 °C/W.

### 8.2 Output-stage dissipation model

For a load current i(t) = I\_p · sin(ωt) and output voltage v(t) = I\_p · R\_L · sin(ωt), the device currents in a class AB push-pull stage are:

- while |i| ≤ 2 · I\_q (Class A region): i\_N = I\_q + i/2, i\_P = I\_q − i/2
- beyond that: the conducting device carries |i|, the other carries 0

Each device dissipates the average of (supply-to-output voltage) × (its current):

P\_N = ⟨(V\_cc − v) · i\_N⟩  P\_P = ⟨(V\_cc + v) · i\_P⟩  P\_channel = P\_N + P\_P

The drop across R\_S is neglected (0.45² × 0.33 = 0.07 W per resistor at idle). The averages were evaluated numerically over one cycle (2000 points). Results per channel:

| Condition | P\_channel | Per device |
| --- | --- | --- |
| Idle: 2 · V\_cc · I\_q | 25.2 W | 12.6 W |
| 1 W into 8 Ω | 24.2 W | 12.1 W |
| 1.25 W into 8 Ω (music, 1/8 of rated) | 23.9 W | 12.0 W |
| 10 W into 8 Ω | 22.9 W | 11.4 W |
| 2.5 W into 4 Ω (music, 1/8 of rated) | 24.3 W | 12.2 W |
| 20 W into 4 Ω | 38.7 W | 19.3 W |
| Worst case: 4 Ω at 17.4 V peak (≈ 38 W output) | **41.4 W** | 20.7 W |

Into 8 Ω the maximum is at idle: with this much bias, delivering power to the load lowers the stage's own dissipation. Cross-check against the Class B textbook maximum, 2 · V\_cc² / (π² · R\_L) = 19.9 W (8 Ω) and 39.7 W (4 Ω): the 4 Ω worst case above is close to it, as expected once the output leaves the Class A region.

### 8.3 Thermal chain and heatsink size

T\_heatsink = T\_ambient + P\_total · R\_thSA  T\_junction = T\_heatsink + P\_device · (R\_thJC + R\_thCS)

With R\_thJC + R\_thCS = 0.83 + 0.5 = 1.33 °C/W. Sizing at the design point (idle, both channels, P\_total = 50.4 W):

R\_thSA ≤ (55 − 35) / 50.4 = **0.40 °C/W** (one shared heatsink, natural convection)

Two separate heatsinks would each need ≤ 0.80 °C/W, but HW-THM-002 requires one shared heatsink.

### 8.4 Temperatures with R\_thSA = 0.40 °C/W

| Condition | P\_total (both channels) | Heatsink at 35 °C | Heatsink at 25 °C | Hottest junction |
| --- | --- | --- | --- | --- |
| Idle | 50.4 W | 55.2 °C | 45.2 °C | 55.2 + 12.6 × 1.33 = 72 °C |
| 10 W into 8 Ω | 45.8 W | 53.3 °C | 43.3 °C | — |
| Music into 4 Ω | 48.6 W | 54.4 °C | 44.4 °C | — |
| 20 W into 4 Ω, continuous sine | 77.4 W | 66.0 °C: **inside the 62–68 °C trip band** | 56.0 °C | — |
| Worst-case 4 Ω sine | 82.8 W | 68.1 °C: cut-off trips | 58.1 °C | — |
| At the latest trip (65 + 3 = 68 °C), worst device power | — | 68 °C | — | 68 + 20.7 × 1.33 = **95.5 °C** |

- Device power allowed at the latest trip (68 °C heatsink) for a 125 °C junction: (125 − 68) / 1.33 = 42.9 W, against 20.7 W worst case.
- Continuous full-power sine into 4 Ω at 35 °C ambient exceeds 55 °C and reaches the trip band, so REQ-03 and HW-DIST-003 are measured at a 25 °C lab ambient (Hardware Requirements §4.12).
- Cut-off margin: normal maximum 55 °C, earliest trip 65 − 3 = 62 °C, so **7 °C margin** (it was 2 °C with a 60 °C cut-off); a thermostat with ≤ ±3 °C tolerance is still required (RISK-12).

### 8.5 Safe operating area

The datasheet SOA graphs (Fig. 8) show only 10 µs … 10 ms pulse lines at T\_C = 25 °C and no DC line, so continuous linear operation is limited by the thermal rating:

P\_allowed = (150 °C − T\_C) / 0.83 °C/W

- Worst instantaneous point into 4 Ω: at v = V\_cc / 2 = 14 V, i = 14 / 4 = 3.5 A, P = 14 × 3.5 = **49 W** at V\_DS = 14 V.
- Case temperature at the latest trip (68 °C heatsink) with the worst average device power: T\_C ≈ 68 + 20.7 × 0.5 = 78 °C.
- Treating the 49 W peak as DC (conservative; a 20 Hz half-cycle lasts 25 ms): T\_J ≈ 78 + 49 × 0.83 = **119 °C** < 125 °C. This is the tightest junction figure in the design; the real value is lower because the peak lasts a fraction of the thermal time constant (Fig. 11).
- The worst point is at low V\_DS (14 V), where vertical MOSFETs are least exposed to linear-mode hot-spotting.

### 8.6 Selected heatsink: Fischer SK 651, 100 mm (Rev. 0.5.559)

**Data.** Profile SK 651: 400 mm wide, 42 mm fins, 11.3 mm base plate, black anodised (DS). The data sheet gives one curve, R\_th against cut length from 50 to 200 mm, quoted as "0.52 – 0.27 K/W": the range runs over the length, it is not natural against forced convection. The curve's conditions are not printed on the page; Fischer's catalogue curves are for natural convection with the fins vertical (Assumption). The distributor (Digi-Key) lists the 75 mm cut at **0.45 °C/W natural convection** and 0.124 °C/W forced air (airflow not stated).

| Cut length | Curve, read by eye (DS-curve) | Corrected × 0.45 / 0.40 (distributor at 75 mm) | Against 0.40 °C/W (§8.3) |
| --- | --- | --- | --- |
| 75 mm | ≈ 0.40 | 0.45 (distributor) | fails |
| **100 mm** | ≈ 0.345 | **≈ 0.39** | passes, ≈ 2–3 % margin |
| 150 mm | ≈ 0.30 | ≈ 0.34 | passes, ≈ 15 % margin |
| 200 mm | ≈ 0.27 | ≈ 0.30 | passes, ≈ 25 % margin |

Selected (Nov 15, 2026): **100 mm**, mounted with the length vertical. The ≈ 2–3 % margin is inside the uncertainty of reading the curve (and of its unknown ΔT condition), so the heat run on the first prototype decides (RISK-12); the fallback is a longer cut of the same profile.

**Temperatures with R\_thSA = 0.39 °C/W** (powers from §8.4):

| Condition | P\_total | Heatsink at 35 °C | Heatsink at 25 °C | Hottest junction |
| --- | --- | --- | --- | --- |
| Idle | 50.4 W | **54.7 °C** (≤ 55 °C, HW-THM-003) | 44.7 °C | 54.7 + 12.6 × 1.33 = 71.5 °C |
| 10 W into 8 Ω | 45.8 W | 52.9 °C | 42.9 °C | — |
| Music into 4 Ω | 48.6 W | 54.0 °C | 44.0 °C | — |
| 20 W into 4 Ω, continuous sine | 77.4 W | 65.2 °C: inside the 62–68 °C trip band | 55.2 °C | — |
| Worst-case 4 Ω sine | 82.8 W | 67.3 °C: may trip | 57.3 °C | — |

- Cut-off margin at idle: 62 − 54.7 = **7.3 °C** (7 °C at the 0.40 °C/W limit, §8.4). Even at 0.42 °C/W (curve 10 % optimistic again) the idle heatsink is 56.2 °C, below the earliest trip: no nuisance trip at idle; only HW-THM-003's 55 °C would be exceeded by ≈ 1 °C.
- The trip case is unchanged (§8.4: the junction limit at the latest trip does not depend on R\_thSA).
- **Optional fan (recommendation, Hardware Specifications §8.1).** The distributor lists 0.124 °C/W forced air for the 75 mm cut, airflow not stated; a slow fan should bring the 100 mm cut well under 0.40 °C/W (no figure at a known airflow is available; Assumption). With the fan stopped the heatsink returns to ≈ 0.39 °C/W (table above). +12 V budget: worst-case load ≈ 106 mA (§13.4) against HW-PSU-014's ≥ 150 mA, so a fan of more than ≈ 40 mA needs HW-PSU-014 raised.
- Spreading: the four TO-247 sit along the 400 mm width on an 11.3 mm base; the curve assumes the heat spread over the base (Assumption), which a row of four sources at ≈ 80–100 mm pitch approaches. The thermostat sits between the channels, on the base.

## 9. Bias network (CR-21, HW-THM-006)

### 9.1 Required bias voltage

The bias network sits between the two driver bases and sets both gates:

V\_bias = V\_GS,N + |V\_GS,P| + 2 · I\_q · R\_S + 2 · V\_BE,driver

| Term | Value | Source |
| --- | --- | --- |
| V\_GS,N at 0.45 A (IRFP240) | ≈ 4.7 V | DS-curve (Fig. 3, 25 °C) |
| \|V\_GS,P\| at 0.45 A (IRFP9240) | ≈ 4.3 V | DS-curve (Fig. 3, near the bottom of the graph) |
| 2 · I\_q · R\_S | 2 × 0.45 × 0.33 = 0.30 V | Rev. 2.0 / REQ |
| 2 · V\_BE,driver (TTC004B / TTA004B as emitter followers) | 2 × 0.65 = 1.3 V | Assumption (Rev. 2.0 topology) |
| **V\_bias, typical** | **10.6 V** (SIM: 10.0 V with the manufacturer models) | — |

Spread: V\_GS(th) is 2.0 … 4.0 V for both parts (DS), so each V\_GS can sit ≈ ±1 V from typical, and V\_bias must be adjustable over ≈ **8.6 … 12.6 V**.

### 9.2 Temperature coefficients

| Element | Coefficient | Source |
| --- | --- | --- |
| IRFP240 V\_GS at 0.45 A | ≈ −5 mV/°C | DS-curve (Fig. 3, 25 °C vs 150 °C; the curves cross near 7–8 A) |
| IRFP9240 \|V\_GS\| at 0.45 A | ≈ −3 mV/°C | DS-curve (Fig. 3; lowest plotted current ≈ 0.6 A) |
| MOSFET pair, total | **≈ −8 mV/°C** | Sum |
| BD139 V\_BE at 10 mA | (0.41 − 0.65) V / 125 °C = **−1.9 ≈ −2.0 mV/°C** | DS-curve (Fig. 4: 0.65 V at 25 °C, 0.41 V at 150 °C) |

The drivers (TTC004B / TTA004B) sit on the PCB, not on the heatsink, so their V\_BE drift follows the air temperature inside the chassis and their own heating (≈ 8 °C at 0.094 W with R10 = 2.2 kΩ, §12.9); it is included in the multiplication chosen in §9.4 and checked in the heat run.

### 9.3 Plain multiplier (why the first prototype misbehaved)

A single multiplier making the whole V\_bias: n = V\_bias / V\_BE = 10.6 / 0.65 = **16.3**.

- Its drift on the heatsink: 16.3 × (−2.0) = **−32.6 mV/°C**, four times the MOSFETs' −8 mV/°C.
- From 25 °C to 55 °C (Δ = 30 °C): the multiplier drops 0.98 V, the MOSFETs need 0.24 V less: **0.74 V excess**.
- Idle-current sensitivity: k = ΔI\_q / ΔV\_bias ≈ 0.5 A/V (Assumption: per device 1 / (1/g\_m + R\_S) with g\_m ≈ 1.5 S, and ΔV\_bias shared between the two gates). The excess removes ≈ 0.74 × 0.5 = **0.37 A** of the 0.45 A idle current.
- The trimmer covers the whole ±2 V spread at ×16, so each ohm moves the bias a lot, and changing the trimmer also changes the thermal compensation.

### 9.4 Two-part network

V\_bias = V\_T + V\_flat, with V\_T made by the BD139 multiplier and V\_flat by a temperature-flat TLA431 in series, carrying the whole VAS current I\_VAS = **6.5 mA** (Rev. 2.0, first prototype).

**Thermal part: what the multiplier must track.** At idle every self-heating offset is constant (junction above heatsink, body above heatsink, drivers above chassis air), so between the warm trim and any other room temperature every part moves by the same ΔT. V\_bias must then follow everything in the bias loop (§9.1):

n · (−2.0 mV/°C) = (−8 mV/°C, MOSFET pair) + 2 · (−2.0 mV/°C, drivers) → **n ≈ 6** (hand estimate)

| Placement (round history) | Result | Source |
| --- | --- | --- |
| BD139 on the heatsink, n = 4 (Rev. 0.3, this document Rev. 0.2) | Misses the junction's rise above the heatsink and the drivers' warm-up: 600–770 mA hot | SIM: Rounds 1–2 §6 / §8 |
| BD139 on the MOSFET body, n ≈ 6, R10 2.2 kΩ, trimmed warm | 496 / 469 / 450 / 431 mA at 0 / 15 / 25 / 35 °C room; cold start 454 mA | SIM: Round 3 §10.7 |
| **BD139 on the MOSFET body, n ≈ 5.4, R10 2.2 kΩ, trimmed warm** | **468 / 458 / 450 / 442 mA; cold start 425 mA** | SIM: Round 3 §10.7 |

The simulation includes what the hand estimate leaves out (the VAS current-source and reference drift, each model's own coefficients) and places the optimum at n ≈ 5.4, which is used; the bench heat run confirms or corrects it.

- Divider current I\_d ≈ 10 % of I\_VAS = 0.65 mA (Assumption): R2 (base–emitter) ≈ V\_BE / I\_d ≈ 1.0 kΩ, so R1 (base–collector) = (n − 1) · R2 ≈ 4.4 kΩ → **4.3 kΩ** (E24).
- Trim: R2 = 910 Ω fixed + 200 Ω rheostat, range 910 … 1110 Ω.

| R2 | n = 1 + R1/R2 | V\_T (V\_BE ≈ 0.65 V) | Drift |
| --- | --- | --- | --- |
| 910 Ω (trimmer at 0) | 5.73 | 3.72 V | −11.5 mV/°C |
| 986 Ω (simulated trim, Rb 6.2 kΩ) | 5.36 | 3.48 V | −10.7 mV/°C |
| 1110 Ω (trimmer at max) | 4.87 | 3.17 V | −9.7 mV/°C |

- Trim span: 3.72 − 3.17 = 0.56 V → ≈ 0.28 A total (≈ ±140 mA) at k = 0.5 A/V → ≈ **11 mA per turn** on a 25-turn trimmer.
- Fail-safe: with the wiper tied to one end, a lost wiper contact makes R2 = 1110 Ω (maximum), so n and V\_bias go to their minimum.

**Flat part (TLA431, DEC-25).** A TLA431 shunt reference in series under the multiplier holds

V\_flat = [V\_ref + (ΔV\_ref/ΔV\_KA) · (V\_flat − V\_ref)] · (1 + R\_a / R\_b) + I\_ref · R\_a

TLA431 data (DS: TI TLA431, SNVSCR4D, T\_A = 25 °C):

| Parameter | Typ | Limits | Effect here |
| --- | --- | --- | --- |
| V\_ref | 2.495 V | 2.470 … 2.520 V (A grade, 1 %); 2.483 … 2.507 V (B grade) | ±1 % on V\_flat, absorbed by the coarse trimmer in R\_b |
| ΔV\_ref / ΔV\_KA (ΔV\_KA = 10 V − V\_ref) | −1.4 mV/V | −2.7 mV/V max | Static: ≈ −15 mV at 6.5 V, absorbed by the coarse trimmer |
| I\_ref | 2 µA | 4 µA max | Static: +20 mV typ (+40 mV max) through R\_a = 10 kΩ |
| Minimum cathode current | 0.15 mA | 0.2 mA max | Met: ≈ 6 mA flows |
| Dynamic impedance Z\_KA (1 … 100 mA) | 0.2 Ω | 0.5 Ω max | A 1 mA change moves V\_flat by 0.2 … 0.5 mV |
| V\_ref deviation over −40 … 85 °C (I grade) | 8 mV | 17 mV max | See §9.5 |
| Cathode voltage | — | 36 V maximum | V\_KA ≈ 6.5 V |
| Stability | Stable with any capacitive load | — | A capacitor across the bias network would be allowed; none is fitted |

**Coarse setting (Rev. 0.5.52).** R\_a = 10 kΩ fixed (R118); R\_b = 3.3 kΩ fixed (R119) + a 10 kΩ 25-turn cermet trimmer wired as a rheostat, wiper tied to one end (RV102), so R\_b = 3.3 … 13.3 kΩ. It replaces the select-on-test R\_b (E24 3.3 … 10 kΩ) of Rev. 0.5.5, which needed a resistor soldered per MOSFET pair. The coarse trimmer acts on the temperature-flat part only: the multiplier keeps n ≈ 5.4 and its tracking whatever the MOSFET pair. (A larger fine trimmer in R2 was rejected: covering the ±2 V spread there would move n from ≈ 2.3 to ≈ 8.4 and the drift from −4.6 to −16.9 mV/°C against the −10.7 mV/°C needed, ≈ ±75 mA over a 25 °C room change, beyond HW-THM-006's ±45 mA; the same fault as §9.3.)

V\_flat ≈ 2.495 V × (1 + R\_a/R\_b), and V\_bias with V\_T = 3.5 V. "Per turn" is the local slope on the 25-turn trimmer (400 Ω per turn) at k = 0.5 A/V:

| Trimmer setting | 10 k | 8 k | 6 k | 5 k | 4 k | **2.9 k** | 2 k | 1 k | 0.5 k | 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R\_b = 3.3 kΩ + trimmer | 13.3 k | 11.3 k | 9.3 k | 8.3 k | 7.3 k | **6.2 k** | 5.3 k | 4.3 k | 3.8 k | 3.3 k |
| V\_flat (typ) | 4.37 V | 4.70 V | 5.18 V | 5.50 V | 5.91 V | **6.52 V** | 7.20 V | 8.30 V | 9.06 V | 10.06 V |
| V\_bias | 7.87 V | 8.20 V | 8.68 V | 9.00 V | 9.41 V | **10.02 V** | 10.70 V | 11.80 V | 12.56 V | 13.56 V |
| Idle current per turn | 28 mA | 39 mA | 58 mA | 72 mA | 94 mA | **130 mA** | 178 mA | 270 mA | 346 mA | 458 mA |
| R\_a/R\_b divider current | 0.19 mA | 0.22 mA | 0.27 mA | 0.30 mA | 0.34 mA | 0.40 mA | 0.47 mA | 0.58 mA | 0.66 mA | 0.76 mA |

- The range covers the 8.6 … 12.6 V spread of §9.1 with margin at both ends (7.87 … 13.56 V); a typical pair needs ≈ 2.9 kΩ on the trimmer, about mid-travel (SIM: V\_bias 10.0 V with R\_b 6.2 kΩ). Set once per channel on the assembled board, then the fine trimmer (≈ 11 mA per turn) finishes the setting.
- Resolution: the coarse trimmer only has to land inside the fine trimmer's ±140 mA. At the typical setting that is ±1 turn; at the high-bias end (pairs needing ≈ 12.6 V, trimmer ≈ 0.5 kΩ) it is ±0.4 turn, still workable on a 25-turn part.
- Trimmer stress: the current through R\_b is 2.495 V / R\_b ≤ 0.76 mA, so the trimmer dissipates ≤ **0.47 mW** (maximum at 3.3 kΩ setting) and sees < 2.5 V; R119 ≤ 1.9 mW (trimmer at 0).
- Minimum-bias start: trimmer at maximum (13.3 kΩ) gives V\_flat 4.37 V; with the fine trimmer anywhere in its range, V\_bias ≤ 8.1 V, below the lowest pair's ≈ 8.6 V, so the first power-up starts with no idle current.
- Cathode current: the whole 6.5 mA reaches the TLA431 node, so I\_K = 6.5 mA − divider current ≈ **5.7 … 6.3 mA**, far above the 0.2 mA minimum; dissipation ≈ 6.5 V × 6.1 mA ≈ 40 mW.
- Fail-safe: the coarse trimmer's wiper is tied to one end, so a lost wiper contact sends R\_b to 13.3 kΩ and the bias falls (V\_flat 4.37 V); an open R119 or trimmer track leaves REF pulled to the cathode through R\_a, so the TLA431 regulates at ≈ 2.5 V and the bias falls further. An open R\_a or TLA431 raises the bias, as an open element in any bias network does; these are fixed parts.
- **Temperature grade:** the TLA431 I grade covers −40 … +85 °C, enough for chassis air of up to ≈ 55 °C plus its own small self-heating (Assumption, §8).

### 9.5 Why not a resistor: VAS current-source drift (DEC-25)

A resistor in place of the TLA431 would make V\_flat = I\_VAS · R\_flat, so any drift of I\_VAS with the air temperature inside the chassis would move the bias:

ΔV\_flat = V\_flat · α · ΔT\_air  ΔI\_q ≈ k · ΔV\_flat

The VAS current source is a BJT with a cascode, its base referenced to two diodes (Rev. 2.0, first prototype). The voltage across its emitter resistor and its drift are:

V\_RE = 2 · V\_D − V\_BE ≈ 0.65 V  dV\_RE/dT = 2 · (−2 mV/°C) − (−2 mV/°C) = −2 mV/°C

α = −2 mV/°C / 650 mV = **−0.31 %/°C** (the cascode improves the output impedance, not the drift)

- With a resistor (V\_flat = 6.5 V, ΔT\_air = 20 °C, Assumption): ΔV\_flat = 6.5 × (−0.0031) × 20 = −0.40 V → ΔI\_q ≈ −0.20 A. Not acceptable.
- With the TLA431, V\_flat does not depend on I\_VAS: its dynamic impedance is 0.2 Ω typ, 0.5 Ω max (DS), so a 1 mA change moves V\_flat by 0.2 … 0.5 mV.
- The TLA431's own drift (DS: 8 mV typ, 17 mV max over −40 … 85 °C, I grade), scaled by 1 + R\_a/R\_b = 2.61 at 6.5 V: 0.17 mV/°C typ, 0.36 mV/°C max. Over the 20 °C chassis rise: 3 … 7 mV → ΔI\_q ≈ **2 … 4 mA**, well inside ±45 mA. The I\_ref drift adds at most a few mV over the same range.

### 9.6 Set-up value

Idle current read between the test vias TP101 / TP102 (Spec §8.1, Rev. 0.5.557), across both source resistors in series, with no speaker connected so the whole idle current flows through both: V = I\_q · (R123 + R124) = 0.45 × 0.66 = **297 mV** (405 … 495 mA: **267 … 327 mV**). Rev. 0.5.556 and earlier read 149 mV across R123 alone.

- **Copper inside the reading.** The Kelvin sense traces leave the MOSFET-side pads of R123 and R124, so the copper from the MOSFETs is outside the reading; the output-node joint between R123 pin 2 and R124 pin 2 carries the idle current and is inside it. Its resistance is R = ρ\_□ · L / W, with ρ\_□ ≈ 0.5 mΩ per square for 35 µm copper (Assumption). 2 cm of 2 mm trace = 10 squares ≈ 5 mΩ → 0.45 A × 5 mΩ = 2.3 mV, **0.8 %** of the reading; a joint of ≤ 1 square (resistors side by side, short wide copper) ≈ 0.5 mΩ → 0.2 mV, **< 0.1 %**.
- **Meter.** On a 6000-count meter's 600 mV range the resolution is 0.1 mV (0.03 % of 297 mV); a typical accuracy of ±0.5 % (Assumption) is 1.5 mV ≈ 2 mA, against the ±45 mA window and the fine trimmer's ≈ 11 mA per turn. On a 2000-count meter (2 V range, 1 mV) the resolution is 1 mV ≈ 1.5 mA, still sufficient.
- **Resistor tolerance:** both resistors are in the reading; with ≤ 1 % each, the sum is within ≤ 1 % (§14).

Trim warm: after 30 min at idle in a room near 25 °C (the requirements' measurement condition). Trimmed cold (every part at 25 °C), the same network settles 22 mA high at equilibrium in a 25 °C room and 42 mA high in a 0 °C room (SIM: Round 3 §10.7: 492 mA, 3 mA inside the limit, against 468 mA trimmed warm).

## 10. Power-supply budget (HW-PSU-001, Spec §9.1)

- Average current per rail at rated 20 W into 4 Ω, both channels: each rail delivers one half-wave per channel, whose average is I\_peak / π, so I\_avg = 2 · I\_peak / π = 2 × 3.16 / π = **2.01 A**; power from both rails 2.01 × 56 V = **113 W**.
- Idle: 2 channels × 0.45 A × 56 V = **50.4 W** (counted on top, conservative).
- Front end ≈ 6 W, digital and control ≈ 4 W (Assumptions, Spec §9.1).
- Total ≈ 113 + 50 + 10 = **173 ≈ 175 W**; rating ≥ 1.25 × total = **216 ≈ 220 W**.
- Peak current per rail at full ±28 V swing into 4 Ω: 2 channels × 20 V / 4 Ω = **10 A**.
- Converter loss at 90 % efficiency: 175 / 0.9 − 175 ≈ **20 W**.

### 10.1 Mains input (data for the power-supply stage)

These figures support the mains-input protections to be designed with the power supply (Hardware Specifications §9.5). They depend on the mains range (DEC-01) and on PFC (DEC-19), which are still open.

- Input power: 175 W / 0.90 = **194 W** at rated output; idle (50.4 W + ≈ 10 W) / 0.85 (Assumption: lower light-load efficiency) = **71 W**. The IEC 61000-3-2 harmonic limits apply above 75 W, so they apply at full power but not at idle.
- Input RMS current I = P\_in / (V\_mains · PF), with PF ≈ 0.95 with PFC and ≈ 0.6 without (Assumptions: typical values):

| Mains | With PFC | Without PFC |
| --- | --- | --- |
| 230 V | 0.89 A | 1.41 A |
| 120 V | 1.71 A | 2.70 A |
| 100 V (universal, low end) | 2.05 A | 3.24 A |

- Inrush (bulk capacitor charged from the mains peak at +10 %): I\_peak = V\_peak / R\_limit, energy E = ½ · C · V\_peak².

| Mains | Bulk capacitor (Assumption) | Peak, wiring only (≈ 0.5 Ω) | Peak with limiter | Energy in the limiter |
| --- | --- | --- | --- | --- |
| 230 V (V\_peak = 358 V) | 220 µF | ≈ 716 A | 10 Ω → 36 A | 14 J |
| 120 V (V\_peak = 187 V) | 470 µF | ≈ 373 A | 5 Ω → 37 A | 8 J |

- Inrush I²t with the limiter: I\_peak² · R · C / 2 = 36² × 10 Ω × 220 µF / 2 ≈ **1.4 A²s** (230 V); 37² × 5 Ω × 470 µF / 2 ≈ **1.6 A²s** (120 V).
- X-capacitor discharge (1 µF total, Assumption) from 264 V × √2 to 60 V in 1 s: R = t / (C · ln(373 / 60)) ≈ **540 kΩ**, dissipating ≈ 0.13 W at 264 V. The limit (voltage and time) must be confirmed in IEC 62368-1.
- Earth leakage of the Y capacitors: I = 2π · f · C · V = 2π × 60 Hz × 4.7 nF × 264 V ≈ **0.47 mA**, below the 3.5 mA Class I limit.

## 11. Graphic EQ gyrator cells (superseded, Rev. 0.7)

**Superseded (CR-35):** the graphic EQ is now an interpolating constant-Q design with one 2nd-order multiple-feedback band-pass filter per band (Hardware Specifications §4.4). This section is kept as the record of the earlier proposal.

Each band is a series-resonant cell made from a capacitor C\_s and a gyrator-simulated inductor:

L\_eq = R1 · R2 · C1  f₀ = 1 / (2π · √(L\_eq · C\_s))  Q\_cell = √(L\_eq / C\_s) / R1

with R1 = 1 kΩ and R2 = 47 kΩ (Spec §4.4). Worked example, 1 kHz band (C\_s = 82 nF, C1 = 6.8 nF):

- L\_eq = 1 kΩ × 47 kΩ × 6.8 nF = 0.320 H
- f₀ = 1 / (2π · √(0.320 × 82 × 10⁻⁹)) = **983 Hz**
- Q\_cell = √(0.320 / 82 × 10⁻⁹) / 1 kΩ = **1.97**

The same formulas give the other nine rows of the Spec §4.4 table. The slider and summing resistances shift the effective Q, so the table values are starting points for SPICE.

## 12. Stage 4 circuit values (CR-23, CR-24, Spec §8)

Hand estimates for the values in Hardware Specifications §8, each beside its simulated value (SIM: Stage 4 Simulation Report, Round 3, unless stated). V\_T = kT/q ≈ 26 mV at 25 °C; 4kT = 1.65 × 10⁻²⁰ J at 25 °C.

### 12.1 Input stage

- Tail current: I\_tail = (2 · V\_D − V\_BE) / 330 Ω ≈ 0.65 V / 330 Ω ≈ **2.0 mA**, 1 mA per side (Rev. 2.0).
- Emitter resistance per side r\_e = V\_T / 1 mA = 26 Ω; transconductance of the degenerated pair g\_m = 1 / (r\_e + R\_E):

| R\_E | g\_m | Note |
| --- | --- | --- |
| 0 Ω (prototype) | 38 mS | Loop crosses 0 dB too high: 15° of phase margin, oscillates (SIM: Round 1 §2) |
| **100 Ω** | **7.9 mS** | Chosen (DEC-27): half the distortion and 2.2 µV(A) less noise than 220 Ω (SIM: §3, §7) |
| 220 Ω | 4.1 mS | 6 dB more gain margin, but twice the 20 kHz distortion and more noise |

### 12.2 Loop crossover

With a single integrating capacitor C, the loop gain crosses 0 dB near f\_u ≈ g\_m / (2π · C) × β, with the feedback fraction β = R\_i / (R\_f + R\_i) = 52.3 / 1052.3 = 1 / 20.12:

| Case | Estimate | SIM |
| --- | --- | --- |
| Miller 47 pF, R\_E 220 Ω | 4.1 mS / (2π · 47 pF) / 20.12 = 0.68 MHz | 0.62 MHz |
| Miller 47 pF, R\_E 100 Ω | 7.9 mS / (2π · 47 pF) / 20.12 = 1.34 MHz | 1.19 MHz |
| **Two-pole (50 pF at high frequency), R\_E 100 Ω** | 7.9 mS / (2π · 50 pF) / 20.12 = **1.26 MHz** | **1.15 MHz** |

The estimates run ≈ 10 % high because the output stage's gain is slightly below 1 and adds phase near crossover.

### 12.3 Two-pole compensation

Two capacitors C1 = C2 = 100 pF in series between the VAS input and output, with R\_TP from their junction to ground:

- At high frequency R\_TP is bypassed and the network is C1 · C2 / (C1 + C2) = **50 pF**, close to the 47 pF Miller capacitor, so the crossover and the margins near it barely move (§12.2).
- Below f\_TPC ≈ 1 / (2π · R\_TP · (C1 + C2)) = 1 / (2π · 2.2 kΩ · 200 pF) ≈ **362 kHz**, R\_TP shunts part of the feedback current to ground and the loop gain rises at 40 dB per decade instead of 20 dB.
- Extra loop gain at 20 kHz ≈ 20 · log(362 kHz / 20 kHz) ≈ **25 dB** (SIM: 59.7 dB against 35.8 dB with Miller, R\_E 100 Ω: +24 dB). The 20 kHz distortion falls by about the same factor (SIM: 0.0173 % → 0.0032 %).
- In that region the phase approaches −180° (SIM: −166° at ≈ 47 kHz) while the loop gain is still ≈ 45 dB; it never reaches −180°, so the loop is not conditionally stable (Round 3 §2).
- Smaller R\_TP raises f\_TPC (more distortion reduction, less phase margin); larger R\_TP the reverse (SIM: R\_TP 1.5 / 2.2 / 3.3 kΩ give 53° / 59° / 65°).

### 12.4 Slew rate

- Falling edge, Miller: I\_tail / C\_c = 2 mA / 47 pF ≈ 43 V/µs (SIM: −50 V/µs, filter bypassed).
- Rising edge: the VAS current source (6.5 mA) charges the driver and MOSFET-gate capacitances; the TTC004B's 12 pF against the MJE15032's ≈ 90 pF is why the TTC pair is faster (SIM: +32 against +21 V/µs, Round 2 §5).
- Two-pole, R\_E 100 Ω, input filter bypassed: SIM +43 / −59 V/µs (REQ-06: 40 V/µs); with the filter, the edge is the filter's (§12.6).

### 12.5 Input network and feedback (HW-PA-004, HW-GAIN-003)

- Gain: 1 + R\_f / R\_i = 1 + 1 kΩ / 52.3 Ω = **20.12** (26.07 dB); with the 47 Ω / 1 kΩ input divider, 25.67 dB from the buffer (§5.2).
- **Equal and low** (designer's criteria). R\_in = R\_f = 1 kΩ.
  - With Stage 4's input open or driven from a high impedance, both input bases then see the same DC resistance, so the base currents (≈ 1 mA / hFE ≈ 8 µA, MMDT5401 model hFE ≈ 126) cause no offset.
  - With the buffer connected, the non-inverting base sees 220 Ω + (47 Ω ∥ 1 kΩ) = 265 Ω and the inverting base sees R\_f ∥ R\_i = 49.7 Ω. The difference gives ≈ 8 µA × 215 Ω ≈ **1.7 mV** of input offset, which the servo removes (§12.8; SIM: output offset 1.0 mV in every case).
- Thermal noise of the feedback network: R\_f ∥ R\_i appears in series with the inverting input, e\_n = √(4kT · R\_f ∥ R\_i), amplified by the gain:

| R\_f / R\_i | R\_f ∥ R\_i | e\_n | At the output (× gain) | SIM total, buffer + Stage 4 |
| --- | --- | --- | --- | --- |
| **1 kΩ / 52.3 Ω** | **49.7 Ω** | **0.90 nV/√Hz** | **18 nV/√Hz** | **7.9 µV(A)** |
| 2.2 kΩ / 115 Ω | 109 Ω | 1.34 nV/√Hz | 27 nV/√Hz | 8.3 µV(A) |
| 3.3 kΩ / 174 Ω | 165 Ω | 1.65 nV/√Hz | 33 nV/√Hz | 8.5 µV(A) |
| 22 kΩ / 1.15 kΩ | 1.09 kΩ | 4.24 nV/√Hz | 85 nV/√Hz | 13.0 µV(A) |

- R\_in is shunted by the buffer's 47 Ω, so its own noise barely reaches the input (SIM: R\_in 3.3 kΩ and 22 kΩ give the same noise).
- Clead: R\_f · Clead = 1 kΩ × 3.3 pF = 3.3 ns (zero at ≈ 48 MHz), as in Rev. 2.0's 2.2 kΩ × 1.5 pF (SIM: 0 to 2.2 pF moves the phase margin by −1.3 / −0.5°).
- Feedback resistor dissipation, current through R\_f + R\_i ≈ V\_out / 1052 Ω: at 10 W / 8 Ω (8.94 V RMS) R\_f takes **72 mW**; near clipping (21.3 V peak, 15.1 V RMS) **0.20 W** → a ≥ 0.6 W metal-film part. R\_i takes 4 … 11 mW.
- Output-buffer load: 2.83 V peak (2 V RMS, the front end's maximum) / (47 Ω + 1 kΩ) = **2.7 mA** peak (0.84 mA with 3.3 kΩ), against the OPA1612's ±55 mA short-circuit current (DS).
- The divider loss depends on R\_in: −0.12 dB at 3.3 kΩ, −0.18 dB at 2.2 kΩ, **−0.40 dB at 1 kΩ**.

### 12.6 Input filter

- With the buffer connected the filter sees 220 Ω + (47 Ω ∥ 1 kΩ) = 265 Ω: corner 1 / (2π · 265 Ω · 2.7 nF) ≈ **222 kHz** (268 kHz for the 220 Ω alone).
- The steepest edge it lets through on a 28 V step is 28 V × 2π × 222 kHz ≈ **39 V/µs**, below the amplifier's slew rate (+43 / −59 V/µs), so the amplifier never slews (SIM with the filter: +36 / −39 V/µs, no overshoot; without it, 19 % overshoot).
- Noise: the 220 Ω resistor's √(4kT · 220 Ω) = 1.9 nV/√Hz × 20 ≈ 38 nV/√Hz at the output (SIM: +1.3 µV(A) with the filter).

### 12.7 Supply RC filter (HW-PA-001)

- Corner: 1 / (2π · 22 Ω · 100 µF) ≈ **72 Hz**; attenuation at 20 kHz ≈ 20 · log(20 kHz / 72 Hz) ≈ **49 dB** (SIM: −V\_PA rejection at 20 kHz from −29 dB to −76 dB, +47 dB).
- Load: VAS 6.5 mA + tail 2 mA + diode strings ≈ 2.5 mA ≈ 11 mA → 0.24 V across 22 Ω (SIM: 0.24 V).

### 12.8 DC servo (REQ-08, HW-PA-005)

- Integrator time constant 2.2 MΩ × 100 nF = 0.22 s; low corner of the amplifier SIM: 0.0725 Hz (REQ-05).
- Injection resistor 10 × R\_f = **10 kΩ**.
- Output offset ≈ V\_os(op-amp) + I\_b · 2.2 MΩ: OPA141 3.5 mV max (DS) + 20 pA × 2.2 MΩ = 0.04 mV → **≤ 3.5 mV** (REQ-08: ±5 mV).
- Correction range: the servo output reaches the feedback node through 10 kΩ, working against R\_f ∥ R\_i = 49.7 Ω, so it cancels an input DC of up to V\_servo,max × 49.7 / 10 000. With the simulation's ±13.5 V that is **±67 mV** (SIM: ≈ 65 mV); the OPA141's own swing to within ≈ 0.4 V of its ±17 V rails gives ≈ ±82 mV. HW-PA-005 keeps the front end within ±50 mV.
- **Input over-voltage (Rev. 0.5.556).** The servo input is the output through R129 = 2.2 MΩ into `SRV_P_x` (C108 100 nF to `SGND`) and the OPA2141's non-inverting input, on ±17 V. With the output stuck at a rail (DC fault, 28.5 V) `SRV_P_x` rises past 17.5 V and the input's clamp diode to +17 V conducts: (28.5 − 17.5 − 0.7) V / 2.2 MΩ ≈ **5 µA**, against the ≤ 10 mA the datasheet allows for inputs driven beyond the rails (DS: "input terminals are diode-clamped to the power-supply rails; signals more than 0.5 V beyond the rails should be current limited to 10 mA"). With ±17 V off while the rails are still up, the same few µA flow into the unpowered op-amp: harmless. Above (V+) − 3.5 V the input leaves its common-mode range, but the OPA141 has no phase reversal (DS), and this only happens in a DC fault, which the DC detector clears in ≤ 23.5 ms (§13.1). C108 sees ≤ 28.5 V on its 50 V rating (57 %). No added parts.

### 12.9 Drivers and R10

- The voltage across R10 is about the two gate-to-source voltages plus the two source-resistor drops: **8.79 V** (SIM), whatever R10.
- Standing current I = 8.79 V / R10.
- Dissipation per driver ≈ (28 V − ≈ 4.5 V at the emitter) · I.
- Self-heating = dissipation × ≈ 83 °C/W (DS: 1.5 W at 25 °C free air → (150 − 25) / 1.5).

| R10 | Standing current | Dissipation | Self-heating | Cold-start idle current (SIM, warm trim) |
| --- | --- | --- | --- | --- |
| 470 Ω (Rev. 2.0) | 18.7 mA | 0.44 W | 36 °C | 344 mA |
| 680 Ω | 12.9 mA | 0.30 W | 25 °C | 376 mA |
| 1 kΩ | 8.8 mA | 0.21 W | 17 °C | 399 mA |
| 1.5 kΩ | 5.9 mA | 0.14 W | 11 °C | 416 mA |
| **2.2 kΩ** | **4.0 mA** | **0.094 W** | **8 °C** | **425 mA** |
| 3.3 kΩ | 2.7 mA | 0.063 W | 5 °C | 432 mA |

- **Why the cold start depends on R10.** The drivers' V\_BE is in the bias loop (§9.1) but the drivers are on the PCB, so the multiplier cannot follow their self-heating. After a warm trim, a cold start finds their V\_BE higher by ≈ 2 mV/°C × (self-heating + air warm-up), and the idle current falls. Only R10 ≥ 1.5 kΩ keeps that inside 405 mA.
- **Gate drive.** The MOSFET gates take only charging current (SIM: +0.4 mA at 20 kHz into 4 Ω), so 4.0 mA standing is ten times what they need.

### 12.10 Thiele network with a capacitive load

- Resonance of the 1.5 µH coil with a load capacitance C: f = 1 / (2π · √(L · C)) = 1 / (2π · √(1.5 µH · 2.2 µF)) ≈ **88 kHz**.
- Damping by the parallel resistor R (open load): Q = R · √(C / L) = R × 1.21 for 2.2 µF: **Q ≈ 12 with 10 Ω**, **≈ 5.7 with 4.7 Ω** (SIM: ringing 100–150 µs after a step ±425 mV → ±28 mV).
- Coil reactance at 20 kHz: 2π · 20 kHz · 1.5 µH ≈ 0.19 Ω, so the resistor value does not affect the audio band (SIM: 20 kHz THD unchanged).

### 12.11 Mirror headroom

- VAS input (mirror output): V\_EE + V\_BE + I\_VAS · 68 Ω ≈ 0.65 + 0.44 ≈ **1.1 V** above the negative rail.
- Mirror base: V\_EE + 1 mA · R\_M + V\_BE: 0.47 + 0.65 ≈ **1.12 V** at R\_M = 470 Ω, so the output transistor works at V\_CB ≈ 0; with R\_M ≈ 1 kΩ its base rises to ≈ 1.65 V and it saturates (SIM, round 2: 0.12 V across it). **R\_M ≤ ≈ 500 Ω** with this VAS.

## 13. Stage 4 speaker protection (CR-25, Spec §8.2)

### 13.1 DC detector (HW-PROT-002; block 2, Rev. 0.5.55; reference-fed since Rev. 0.5.554)

**Rev. 0.5.55 replaces the Rev. 0.5.51 design** (100 kΩ + 2.2 µF, τ = 0.22 s). That design was checked only against a *steady* 20 Hz tone (49 % margin); a *single* full-swing 20 Hz half-wave of program, a sub-bass hit, drives its filter to 1.48 V against the 1.5 V threshold (2 % margin), and the trip latches (HW-PROT-004). The fix is a slower filter: τ × V\_th sets both the trip speed and the margin, and with component tolerances the 20 ms limit capped the worst-case margin at ≈ 23 %, so HW-PROT-002 was relaxed to ≤ 25 ms (Hardware Requirements Rev. 0.5.55).

**Circuit (per channel; designators L / R).** The protection has only +12 V (Power Tree N3), but it must see DC of either polarity, so the output is level-shifted into the comparator's 0–12 V range by a three-resistor network. Since Rev. 0.5.554 the offset and the thresholds come from a 7.49 V reference, `VREF_DCD`, instead of a filtered +12 V (`+12V_DET`, Rev. 0.5.55): see "+12 V disturbances" below for why.

- R136 = 698 kΩ from the amplifier output `SPK_PRE_x` (amplifier side of the switch, so the detector also watches during the power-on delay and after a trip), R137 = 162 kΩ from `VREF_DCD`, R138 = 953 kΩ to `PGND`, all meeting at node `DCD_X_x`; C110 = 3.3 µF film from that node to `PGND`.
- Node voltage: V\_X = a · V\_out + x\_0, with a = (1/R136) / G = **0.1655**, x\_0 = (V\_R / R137) / G = **5.345 V** at V\_R = 7.494 V, where G = 1/R136 + 1/R137 + 1/R138; the filter sees R\_th = 1/G = 115.5 kΩ, so **τ = R\_th · C110 = 0.381 s** (corner 0.42 Hz).
- Thresholds: a ladder from `VREF_DCD`, R301 = 39.2 kΩ, R302 = 10.2 kΩ, R303 = 105 kΩ (shared by both channels, 49 µA): `DCD_HI` = 7.494 × 115.2 / 154.4 = **5.591 V**, `DCD_LO` = 7.494 × 105 / 154.4 = **5.096 V**, a window of +0.246 / −0.249 V around x\_0. Trip points at the amplifier output: (5.591 − 5.345) / 0.1655 = **+1.489 V** and (5.345 − 5.096) / 0.1655 = **−1.502 V** (E96 values; the exact ±1.500 V needs non-standard resistors).
- Reference: U308, TLA431A (1 %; Rev. 0.821, was the TLA431B, not obtainable), cathode on `VREF_DCD`, REF on the divider R325 = 10.0 kΩ (cathode to REF) / R326 = 4.99 kΩ (REF to `PGND`), 0.1 %; biased from +12 V through R304 = 1.8 kΩ; C306 = 100 nF X7R across it (the TLA431 is stable with any capacitive load, DS). V\_R = V\_ref · (1 + R325 / R326) + I\_ref · R325 (DS). Typical: V\_ref 2.495 V less 1.4 mV/V × 5.0 V for the higher cathode voltage (ΔV\_ref / ΔV\_KA, DS) = 2.488 V, I\_ref 2 µA → **V\_R = 7.494 V**. Band: V\_ref 2.4485 … 2.537 V (25 °C tolerance of the A grade, temperature drift and low-current shift, as in §13.2), ΔV\_ref / ΔV\_KA 0 … −2.7 mV/V, I\_ref 0 … 4 µA, R325 / R326 ±0.1 %: **7.305 … 7.671 V** (−2.5 / +2.4 %; with the TLA431B, Rev. 0.5.554: 7.344 … 7.632 V).
- Reference current: the loads draw 0.575 mA (divider 0.50 mA, ladder 49 µA, R137 / R237 2 × 13 µA); I\_KA = (V\_12 − V\_R) / R304 − 0.575 mA = **1.60 mA** at 11.4 V, **2.26 mA** at 12.6 V. Regulation needs I\_KA ≥ 0.2 mA (DS), so the reference holds while +12 V ≥ **8.9 V**.
- Comparator: TLV1824 quad, open-drain (DS: V\_OS ±4 mV over temperature, I\_B ≤ 1.2 nA, rail-to-rail input, power-on reset), two comparators per channel, outputs tied: `DCF_x_N` low = DC fault on that channel. I\_B × 115 kΩ ≈ 0.1 mV: negligible.
- Node range: for V\_out = ±28.5 V, V\_X = 5.345 ∓ 4.72 = **0.63 … 10.06 V**, inside the comparator's input range (rail to rail) at any +12 V within ±5 %.
- Both x\_0 and the thresholds are proportional to V\_R, so the trip points scale with the reference (−2.5 / +2.4 % with the TLA431A), no longer with +12 V (±5 %, Rev. 0.5.55).

**Tolerances.** 0.1 % on the six network and ladder resistors (corner search over all of them: ≈ ±3 % on the trip points, because the window is a small difference of two ≈ 5.5 V levels), the reference band 7.305 … 7.671 V, ±4 mV comparator offset (÷ a = ±0.024 V), ±5 % on C110 (τ = 0.362 … 0.400 s): trip points **1.39 … 1.60 V** worst case (+1.394 … 1.583 V, −1.401 … 1.603 V; Rev. 0.821, TLA431A; with the TLA431B 1.40 … 1.60 V, +1.402 … 1.575 V, −1.408 … 1.595 V). Rev. 0.5.55, with the thresholds taken from +12 V ± 5 %, gave 1.33 … 1.68 V. With 1 % resistors the spread would be about ten times larger; hence 0.1 %.

**Music must not trip it.** Full swing is 21.3 V peak (Stage 4 Simulation Report, Round 3). Steady tones reach the comparator reduced by |H| = 1 / √(1 + (2π f τ)²); a single half-wave (the worst program case) is integrated by the filter and peaks at its end (numerical, 10 µs steps):

| 21.3 V peak at | \|H\| | Steady tone | Margin | Single half-wave | Margin (nominal) |
| --- | --- | --- | --- | --- | --- |
| 20 Hz | 0.0209 | 0.44 V | 70 % | **0.86 V** | **43 %** |
| 30 Hz | 0.0139 | 0.30 V | 80 % | 0.58 V | 61 % |
| 50 Hz | 0.0084 | 0.18 V | 88 % | 0.35 V | 77 % |

Worst case (C110 −5 %, lowest trip point 1.39 V): the 20 Hz half-wave (0.90 V) keeps a **35 %** margin (36 % with the TLA431B; 32 % in Rev. 0.5.55).

**A fault must trip it.** For an output stuck at V\_f, the node moves as a · V\_f · (1 − e^(−t/τ)), so the trip time is t = −τ · ln(1 − V\_th / V\_f):

| DC fault V\_f | 28 V | 20 V | 10 V | 5 V | 3 V | 2 V |
| --- | --- | --- | --- | --- | --- | --- |
| Trip time, nominal (≈ 1.50 V) | **21.0 ms** | 30 ms | 62 ms | 0.14 s | 0.26 s | 0.53 s |
| Trip time, worst (τ +5 %, V\_th 1.603 V; Rev. 0.821) | **23.6 ms** | 33 ms | 70 ms | 0.15 s | 0.31 s | 0.65 s |
| Power meanwhile, 8 Ω speaker (R\_e ≈ 6.4 Ω) | 122 W | 62 W | 16 W | 4 W | 1.4 W | 0.6 W |
| Power meanwhile, 4 Ω speaker (R\_e ≈ 3.2 Ω) | 245 W | 125 W | 31 W | 8 W | 2.8 W | 1.3 W |

R\_e, the voice coil's DC resistance, is taken as 0.8 × the nominal impedance (Assumption: typical driver; measure the actual speakers with a multimeter). HW-PROT-002 asks ≤ 25 ms at ±28 V: met in the worst case (23.6 ms; 23.5 ms with the TLA431B). DC that never trips it (≤ 1.5 V nominal, ≤ 1.60 V worst) puts **0.35 W** into an 8 Ω speaker and 0.70 W into a 4 Ω one (0.40 / 0.80 W at 1.60 V): harmless thermally; it only offsets the bass driver's cone (≈ 1–2 mm with typical Bl and suspension, Assumption), and a passive speaker's tweeter sees none of it (series capacitor). Rev. 0.5.51 gave 0.28 / 0.56 W using the nominal impedance.

**DC-servo failure.** The servo can move the output by at most ±13.5 V × R\_f / 10 kΩ = **±1.35 V** (§12.8). A servo stuck at a rail leaves ≈ 1.2–1.5 V at the output (with the amplifier's own offset), at or below the trip point: it may not trip, and it is harmless (≤ 0.35 W). The detector is aimed at the faults the servo cannot correct: a shorted output MOSFET or driver, a failed VAS or input stage, a front-end op-amp stuck at a rail (Stage 4 is DC-coupled), the loss of one rail.

**Load on the amplifier:** ≤ (21.3 + 5.3) V / 698 kΩ = **38 µA**.

**Power-up (requirement on block 4).** When +12 V comes up, the reference settles within ≈ 1 ms (R304 · C306 = 0.18 ms) while C110 starts at 0 V, so the node rises as x\_0 · (1 − e^(−t/τ)); it is below `DCD_LO` (a "negative DC" indication) until t = −τ · ln(1 − 5.096 / 5.345) = **1.17 s** (1.23 s with τ +5 %; unchanged by Rev. 0.5.554). The TLV1824's power-on reset only covers the first ≈ 200 µs (DS). **Block 4 must therefore not arm the DC-fault latch until the node has settled, ≥ 1.23 s after +12 V is up** (Rev. 0.5.552: block 4 arms after 1.9–5.3 s, §13.6; Rev. 0.5.55 asked ≥ 2 s as a margin). This hides no real fault: the speakers connect only 3 s after both rails reach 27 V (HW-PROT-001), and once armed the detector trips a ±28 V fault in ≤ 25 ms.

**+12 V disturbances.** Rev. 0.5.55 fed R137 and the ladder from `+12V_DET`, +12 V filtered by 1 kΩ and 47 µF (τ = 47 ms). The thresholds then followed a +12 V change within ≈ 47 ms, but the node followed it only through C110 (0.381 s): a step of ΔV moved the thresholds and the node apart by up to ≈ 0.31 · ΔV for ≈ 0.12 s, so a sustained step of ≈ 0.7–0.8 V (≈ 6 %) latched a false DC fault, and a slow +12 V fall at every power-off did the same. **Rev. 0.5.554** feeds both from the reference: a change on +12 V changes the TLA431's current, which moves V\_R by only |Z\_KA| · (1 + R325 / R326) / R304 = 0.5 Ω × 3.0 / 1.8 kΩ ≈ **0.8 mV per volt** (DS, |Z\_KA| ≤ 0.5 Ω); the comparator's own supply rejection is ≥ 100 dB (DS). A false trip would need a step of hundreds of volts: none occurs while +12 V stays ≥ 8.9 V. Below ≈ 8.9 V the reference drops out and follows +12 V, so the Rev. 0.5.55 mechanism returns: a dip that deep, or the end of a power-off, can still latch a false DC fault. The +12 V watch (§13.8) disconnects the speakers at 10.2 … 10.6 V, before that happens, so the speakers are already off; what remains is the latch: with the reference out of regulation V\_R ≈ 0.88 · V\_12 (R304 against the 13 kΩ load), and the thresholds fall below the node once +12 V < ≈ 8.2 V. At the end of a power-off this only shows on the status lines (`SPK_FAULT_x` high); after a dip into ≈ 3 … 8.2 V that recovers without resetting the arming timer (D301 resets it only below ≈ 2.5 … 5.5 V), the false fault stays latched until a power cycle. Accepted as a known limitation, not fixed (Rev. 0.5.555).

**With +12 V off** (e.g. mains loss while an output still carries DC): the node reaches at most ≈ 28.5 × 0.1655 = 4.72 V (with `VREF_DCD` at 0 V); the TLV1824 inputs are diode-clamped and allow ≤ 10 mA (DS); through R136 the current is ≤ 28.5 V / 698 kΩ ≈ 41 µA.

**Ratings.** R136: ≤ 28 V across it, 1.1 mW; R137 / R138, ladder: < 1 mW; R325 2.5 mW, R326 1.3 mW; R304: ≤ (12.6 − 7.305)² / 1.8 kΩ = **16 mW** (0.125 W part, 13 %, D1). U308: ≤ 7.305 V × 2.38 mA (lowest V\_R, highest current) = **17.4 mW** (SOT-23; Rev. 0.821, was 17 mW). C110: ≤ 10.1 V on a 50 V film part (20 %, D2). C306: ≤ 7.7 V on a 50 V X7R part (15 %, D2). Block 2 draws **≈ 2.5 mA** from +12 V (2.2 … 2.9 mA over 11.4 … 12.6 V): the reference bias (V\_12 − V\_R) / R304, which also feeds the divider, ladder and offset resistors, plus the TLV1824 ≤ 4 × 10 µA (DS). Rev. 0.5.55 drew ≈ 0.14 mA.

### 13.2 Rail monitor (HW-PROT-001, HW-PROT-003, HW-PSU-021; block 3, Rev. 0.5.551; +12 V watch added Rev. 0.5.554, §13.8)

**Rev. 0.5.551 replaces the Rev. 0.5.51 estimate**, which counted only the reference's 0.5 % initial tolerance (27 V ± 0.18 V). The TLA431B's drift over temperature and its lower operating current roughly double that, so a threshold between 27.0 V and the rails' 27.5 V low end cannot be guaranteed. HW-PROT-001 / 003 now ask for connection at **≥ 26.5 V** (nominal 27 V; Hardware Requirements Rev. 0.5.551).

**Circuit (shared by both channels; Spec §8.2).**

- Reference: U304, TLA431A (cathode and REF tied; Rev. 0.821, was the TLA431B, 2.483–2.507 V, not obtainable), fed from +12 V through R305 = 8.25 kΩ: `VREF_RM`. DS: 2.470–2.520 V at 25 °C and I\_KA = 10 mA; deviation over −40 … 85 °C ≤ 17 mV; |Z\_KA| ≤ 0.5 Ω, so running at ≈ 1 mA instead of 10 mA lowers it by up to 9 mA × 0.5 Ω = 4.5 mV. Band used: **2.4485 … 2.537 V** (centre 2.4928 V; TLA431B: 2.4615 … 2.524 V). Cathode current 0.85 … 1.23 mA after the dividers' 0.22 mA (minimum 0.2 mA, DS).
- +V\_PA: R306 = 237 kΩ to `VPA_P_SNS`, R307 = 24.9 kΩ to `PGND`; comparator 1 of U303 (TLV1824 quad since Rev. 0.5.554, TLV1822 dual before; comparator 3 is the +12 V watch of §13.8, comparator 4 unused) releases its output while `VPA_P_SNS` > `VREF_RM`.
- −V\_PA: R309 = 12.7 kΩ from `VREF_RM` to `VPA_N_SNS`, R310 = 174 kΩ to `-VPA`, so the tap stays positive: V\_N = (V\_REF / R309 − V\_rail / R310) / (1/R309 + 1/R310) = 2.32 V (rail at 0 V), 0.69 V (24 V), 0.38 V (28.5 V). Comparator 2 compares it with `VREF_M` = V\_REF × R312 / (R311 + R312) = 0.487 V (R311 = 35.7 kΩ, R312 = 8.87 kΩ) and releases its output while V\_N < `VREF_M`. A low compare level keeps the comparator offset small at the rail: the threshold moves by (V\_th + V\_M) / (V\_REF − V\_M) ≈ 14 times the offset, against ≈ 24 times at V\_REF / 2.
- Output and hysteresis: both open-drain outputs (and, since Rev. 0.5.554, the +12 V watch's, §13.8) are tied as `RAILS_OK`, pulled up by R314 = 47.5 kΩ to +12 V (high ≈ 9.9 V with the +12 V watch's R329 loading it, 10.2 V before; low ≤ 0.05 V), to block 4. R308 = 750 kΩ from `RAILS_OK` to `VPA_P_SNS` and R313 = 348 kΩ to `VREF_M` inject current while the output is high, which moves both thresholds down to ≈ 24 V. While the output is low the two resistors only load their nodes by a fixed amount, so the connect threshold is set precisely by the 0.1 % resistors and the reference. Tied outputs: a rail below its lower threshold pulls `RAILS_OK` low, which also removes the other comparator's hysteresis, so reconnection needs **both** rails above the connect threshold (HW-PROT-003).
- Noise: C309, C310 = 10 nF on the two taps (τ = 0.22 ms and 0.12 ms) against switching noise on the rails; the 3 V hysteresis already prevents chatter.

**Thresholds** (Rev. 0.821, TLA431A; R329 of §13.8 on `RAILS_OK` since Rev. 0.5.554; nominal: V\_REF = 2.4928 V; worst case: every corner of V\_REF 2.4485 … 2.537 V, all eight 0.1 % resistors, comparator offset ±4 mV (DS), output low 0 … 50 mV, +12 V ± 5 % (REQ, HW-PSU-014), R314 ± 1 %):

| Threshold | +V\_PA nominal | −V\_PA nominal | Worst case, both rails | Requirement |
| --- | --- | --- | --- | --- |
| Connect (rising) | 27.00 V | 27.00 V | **26.39 … 27.61 V** (TLA431B, Rev. 0.5.554: 26.53 … 27.47 V) | **Not met** in the worst case, by up to 0.11 V at each end (known limitation below): ≥ 26.5 V (HW-PROT-001), and ≤ 27.5 V so the lowest legitimate rail always connects (HW-PSU-021) |
| Disconnect (falling) | 23.87 V | 24.08 V | **23.14 … 24.84 V** (TLA431B: 23.29 … 24.69 V; Rev. 0.5.551, without R329: 23.19 … 24.62 V) | ≈ 24 V (HW-PROT-003); not critical |

- **Margin to normal operation:** the lowest legitimate rail is 27.5 V − 1 V of droop at current peaks (HW-PSU-001) = 26.5 V, 1.7 V above the highest disconnect threshold (1.8 V with the TLA431B), so bass peaks never disconnect the speakers.
- **Loads:** the +V\_PA divider draws 0.11 mA, the −V\_PA divider 0.17 mA; the largest dissipation is 4.8 mW (R310) and 2.8 mW (R306): 0.125 W parts are far inside D1. Block 3 draws ≈ 1.7 mA from +12 V (reference bias 1.1–1.2 mA, pull-up ≤ 0.25 mA, +12 V watch divider 0.17 mA, TLV1824 ≈ 40 µA), inside the ≈ 5 mA detector estimate of §13.4.
- **With +12 V off** while the rails decay: `VPA_P_SNS` reaches ≈ 2.9 V and `VPA_N_SNS` ≈ −2 V on the unpowered comparator; both are current-limited by the 237 kΩ / 174 kΩ resistors to ≈ 0.12–0.17 mA, inside the TLV1824's 10 mA input clamp rating (DS). The TLA431's cathode, pulled below its anode through R309, conducts through its internal diode at the same current. The speakers are disconnected anyway (HW-PROT-006).
- **Follow-up for the power-supply stage (option C):** rails at 28.2 V ± 0.3 V would put the lowest rail (27.9 V) 0.29 V above the highest connect threshold (TLA431A, Rev. 0.821), instead of 0.11 V below it (0.43 V and 0.03 V above with the TLA431B).

**Known limitation (Rev. 0.821; accepted, not fixed).** The worst-case connect window is 1.22 V wide: the reference band (−1.78 / +1.77 % of 27 V ≈ ±0.48 V) plus the 0.1 % resistors, the ±4 mV comparator offset and the 0 … 50 mV output-low level (≈ ±0.13 V). The 1.0 V between HW-PROT-001's 26.5 V and the rails' 27.5 V low end cannot hold it, whatever the divider; centred at 27.0 V it is 26.39 … 27.61 V. Consequences (Hardware Specifications Rev. 0.821 §8.2):

- L1: connection with the rails at as little as 26.39 V, up to 0.11 V below 26.5 V; no practical effect.
- L2: if a unit's threshold is near 27.61 V and its rails sit at their 27.5 V low end, the speakers never connect (fail-safe, silent). Needs the unfavourable corners of the reference (25 °C tolerance and drift), the dividers and the comparator offset together with a low rail set point.
- Removed by rails at 28.2 V ± 0.3 V (follow-up above). Otherwise a bench check per unit: measure the connect threshold (rails raised slowly until `RAILS_OK` goes high); to lower it, raise R307 (+V\_PA comparator: V\_th ≈ (V\_REF + V\_OS) · (1 + R306 / R307 + R306 / R308), −0.24 V per +1 % on R307) or lower R310 (−V\_PA comparator: threshold ≈ proportional to R310, −0.27 V per −1 %).
- Alternatives examined (Nov 23, 2026): the **ATL431LI-Q1 B grade** (TI SNVSBB0A; 0.5 %, I\_min 80 µA, same pinout 1 K / 2 REF / 3 A) has a 25 °C band of 2.487 … 2.512 V at 1 mA but a 27 mV deviation over −40 … 125 °C, so its band is 2.4598 … 2.539 V and the window 1.12 V wide (26.51 … 27.63 V with these dividers, 26.44 … 27.56 V re-centred): no better. It is also not stable with 100 nF: the region that may oscillate spans ≈ 5 nF … 0.8 µF at U304 (V\_KA = V\_ref, ≈ 1 mA) and ≈ 20 nF … 0.5 µF at U308 (V\_KA 7.5 V, 0.26 … 2.3 mA) (DS Fig. 13, 15, typical curves). Without the capacitor its impedance rises from 0.3 Ω to ≈ 40 Ω at 1 MHz (DS Fig. 9, V\_KA = V\_ref; ≈ ×3 at U308's 7.5 V), so U308 behind R304 = 1.8 kΩ would attenuate +12 V noise by only ≈ 24 dB at 1 MHz, against ≈ 61 dB with 100 nF. That matters for the DC detector: its thresholds follow `VREF_DCD` at once while its node is held by C110 (τ 0.381 s), so a dip of 0.246 V / 0.746 ≈ 0.33 V at idle, ≈ 0.12 V at the worst-case 20 Hz program peak (35 % margin), latches a false DC fault. A capacitor ≥ 2 µF effective (e.g. 10 µF X7R 25 V) would be stable but delays the references by ≈ 20–25 ms at power-up.

### 13.3 Switching timing (HW-PROT-001, HW-PROT-005)

- **Connect:** the relay closes 3 s after both rails reach 27 V. Relay bounce typically settles within 10 ms, so the MOSFET switch turns on 50 ms later and the relay contacts never carry current while they move.
- **Disconnect:** the MOSFET switch turns off in < 1 ms (active gate discharge) and breaks the current. The relay opens 30 ms later, with no current through it.
- **Detection plus switching on a ±28 V fault (Rev. 0.5.554):** 21.0 ms nominal, ≤ 23.6 ms worst (§13.1, Rev. 0.821), + < 1 ms ≈ **≤ 25 ms**, during which the voice coil receives ≈ 122 W × 25 ms ≈ 3.1 J (8 Ω speaker, R\_e ≈ 6.4 Ω) or ≈ 6.1 J (4 Ω, R\_e ≈ 3.2 Ω) (Rev. 0.5.55: ≤ 26 ms, 3.2 / 6.4 J). With a ≈ 2 g copper voice coil (Assumption; c = 0.39 J/(g·K)) that is a temperature rise of ≈ 4–8 K, far below what a voice coil tolerates: its thermal time constant is seconds. (Rev. 0.5.51: ≈ 13 ms, 1.3 J with the nominal 8 Ω.)

### 13.4 Supply (HW-PROT-006, HW-PSU-014)

| Consumer (12 V auxiliary line) | Current | Power |
| --- | --- | --- |
| Relay coils, 2 × G2RL-2-DC12 (DS: 33.3 mA, 400 mW) | 2 × 33.3 mA | 0.80 W |
| Photovoltaic-driver LEDs, 2 × 10.5 mA (§13.5) | 21 mA | 0.25 W |
| Enable pull-downs, 4 × 100 kΩ at 12 V (only while enabled) | 0.5 mA | 0.01 W |
| Detector (comparators, references, dividers, latch, status gate pull-downs; Assumption; designed so far: block 2 ≈ 2.5 mA (≤ 2.9 mA, §13.1, Rev. 0.5.554), block 3 ≈ 1.7 mA (§13.2, with the +12 V watch), block 5 ≈ 0.24 mA (§13.7): ≈ 4.5 mA, ≤ 5.1 mA at 12.6 V) | ≈ 5 mA | 0.06 W |
| **Total while connected** | **≈ 93 mA** | **≈ 1.1 W** |

(Rev. 0.5.51 estimated 2 × 0.45 W coils and 2 × 10 mA LEDs: ≈ 100 mA, 1.2 W.) **Worst case** (Rev. 0.5.555): +12 V at 12.6 V (top of HW-PSU-014's 12 V ± 5 %, REQ) and the coil resistance at its −10 % tolerance, 324 Ω (DS): coils 2 × 12.6 V / 324 Ω = 2 × 38.9 mA = 77.8 mA; LEDs 2 × 11.4 mA = 22.8 mA (§13.5); pull-downs 0.5 mA; detector ≤ 5.1 mA: **≈ 106 mA, 1.34 W**. That exceeded the ≥ 100 mA HW-PSU-014 asked for until Rev. 0.5.555; it now asks for **≥ 150 mA**, ≈ 40 % above the worst case, with room for protection items not designed yet (Power Budget PB-2, closed).

While the speakers are disconnected the coils and LEDs are off and only the detector draws (≈ 5 mA, 0.06 W): it must stay powered to hold a latched DC fault (HW-PROT-004). With the product off nothing is drawn. For scale, the Class A idle dissipation is ≈ 50 W for both channels (§8.2).

### 13.5 Switch parts (block 1; HW-PROT-005, HW-PROT-006; Rev. 0.5.54)

Per channel: two CSD19531Q5A source to source (Q113, Q114), VOM1271 driver (U102) with 10 MΩ gate–source resistor (R132) and 1 kΩ LED resistor (R133), G2RL-2-DC12 relay with both contacts in series (K101), 2N7002 LED and coil switches (Q115, Q116), 1N4148 flyback (D107), SMBJ30CA TVS from the switch output to `PGND` (D108). Designators: left channel; the right channel is 2xx.

**Inputs.**

| Input | Value | Source |
| --- | --- | --- |
| Rail, maximum | 28.5 V | REQ (HW-PSU-021) |
| Speaker current, 20 W into 4 Ω | 2.24 A RMS | §1 |
| Speaker current, sine at the clipping limit into 4 Ω | 3.54 A RMS, 5.0 A peak | §14.8 |
| DC fault current | 28.5 V / 3.2 Ω = **8.9 A**, unless the current limiter (protection item #4, pending) sets it lower | Assumption: voice-coil resistance R\_e ≈ 0.8 × 4 Ω |
| Speaker inductance | ≤ 2 mH | Assumption: large woofer voice coil |
| +12 V line | 12 V ± 5 % | REQ (HW-PSU-014, Rev. 0.5.555; an Assumption before) |
| Board temperature at the switch | ≤ 60 °C | Assumption: inside the case near Zone P; the switch dissipates almost nothing itself |

**Gate drive.** The VOM1271's output is the gate–source voltage. At I\_F = 10 mA: V\_OC ≥ 7.8 V, 8.4 V typical at 25 °C (DS). It falls with temperature, ≈ 0.035–0.04 V/°C: ≈ 7.2 V typical at 60 °C, ≈ 6.2 V at 80 °C (DS-curve, Fig. 4). Taking the datasheet minimum 0.6 V below typical at every temperature: **≥ 6.6 V at 60 °C**, above the 6 V at which the MOSFET's R\_DS(on) is specified (≤ 7.8 mΩ, DS). At 80 °C the worst case (≈ 5.6 V) drops below that point, still well above the 3.3 V maximum threshold (DS) but with a higher on-resistance: keep U102 / U202 away from the heatsink edge, and measure V\_GS at the hottest case temperature on the bench. R132 loads the driver with 8.4 V / 10 MΩ = 0.84 µA against I\_SC ≥ 6 µA (DS), 14 %; the output voltage hardly changes down to a 1 MΩ load (DS-curve, Fig. 2).

**Conduction.** R\_DS(on) ≤ 7.8 mΩ at V\_GS = 6 V, 25 °C (DS), × 1.5 at T\_J = 100 °C (DS-curve, Fig. 8) = **11.7 mΩ** per MOSFET.

- Loss per MOSFET: 2.24² × 0.0117 = **0.06 W** at 20 W into 4 Ω; 3.54² × 0.0117 = **0.15 W** at the clipping limit. With R\_θJA = 50 °C/W on a 1 in² pad (DS) that is ≤ 7 °C of self-heating: far inside D3.
- **Series resistance** of the whole switch: 2 × 11.7 mΩ + 2 × 100 mΩ (relay contacts, DS maximum) = **0.22 Ω** worst case; ≈ 0.04 Ω typical (2 × 5.3 mΩ, DS, + 2 × ≈ 15 mΩ contacts, Assumption). It sits outside the feedback loop. Worst case it lowers the level by 20 · log₁₀(4 / 4.22) = **−0.47 dB** into 4 Ω and −0.24 dB into 8 Ω, and limits the damping factor at 8 Ω to 8 / 0.22 ≈ **36** (≈ 200 typical). No requirement covers this yet; it is a bench check.

**Off-state voltage and the TVS.** When the switch opens on a DC fault, the amplifier side stays at up to 28.5 V while the speaker's inductance drives the switch output to the opposite polarity until the TVS clamps it.

- MOSFET V\_DS ≤ 28.5 V + V\_C = 28.5 + 48.4 = **76.9 V**, 77 % of 100 V: within D3 (≤ 80 %). SMBJ33CA (V\_C 53.3 V, DS) would give 81.8 V, 82 %, outside D3: hence the 30 V part.
- In normal operation the switch output follows the amplifier, at most ±28.5 V, below V\_WM = 30 V: leakage ≤ 1 µA (DS), no conduction.
- Energy at switch-off: E = ½ · L · I² = ½ × 2 mH × 8.9² = **79 mJ**. The TVS conducts for ≈ L · I / V\_C = 2 mH × 8.9 A / 48.4 V ≈ 0.37 ms, starting at ≈ 8.9 × 48.4 ≈ 430 W and falling to zero (≈ 215 W average): inside the 600 W rating, which is given for a longer 10/1000 µs pulse (DS). The MOSFETs never avalanche (77 V < 100 V); their 180 mJ avalanche rating (DS) remains a backup.

**Speaker-terminal TVS (D109 / D209; HW-PROT-009, CR-28, Rev. 0.5.556).** D108 sits behind the relay, so while the relay is open (amplifier off, starting up, after a trip) nothing but the open contacts stands between a discharge at the terminal and the circuit. D109 (Littelfuse SZ1SMB30CAT3G, bidirectional, SMB) goes from `SPK_x` to `PGND` at J101; D108 stays. Checked against the part specification set on Nov 14, 2026:

- Bidirectional, because the output swings both ways (a unidirectional TVS would conduct every negative half-wave at ≈ −0.7 V). Stand-off V\_WM = 30 V ≥ 28.5 V maximum output (REQ, HW-PSU-021); I\_R ≤ 5 µA at 30 V; V\_BR 33.3 … 36.8 V (DS). V\_BR has a positive temperature coefficient (DS), so it is lower in the cold: with ≈ 0.1 %/°C (Assumption, typical for this voltage class; the datasheet gives the formula, not the value for this part) it is ≈ 31.8 V at −20 °C, still above 28.5 V.
- ESD: rated to IEC 61000-4-2 30 kV contact / 30 kV air (DS), against the ±8 kV contact / ±15 kV air of HW-PROT-009. For scale, an 8 kV contact discharge has a first current peak of ≈ 30 A rising in ≈ 1 ns (IEC 61000-4-2, 3.75 A/kV).
- Clamp: V\_C = 48.4 V at 12.4 A (DS), the same as D108. With the relay closed and the MOSFET switch off (after a trip, until the relay opens 27 … 71 ms later; during connection, 32 … 92 ms, §13.6) the MOSFETs see ≤ 28.5 + 48.4 = **76.9 V**, 77 % of 100 V (D3), as with D108 alone.
- Inductive kick: D108 and D109 are in parallel through the closed relay (≤ 2 × 100 mΩ contacts, DS); with equal ratings they share the current, but part spread decides the split, so each is checked for the whole kick: 8.9 A peak, 79 mJ in ≈ 0.37 ms (above). Derated to 60 °C board temperature (≈ 88 %, DS-curve, Fig. 3): ≈ 530 W, I\_PP ≈ 10.9 A ≥ 8.9 A; the pulse is shorter than the 1 ms rating pulse, for which the datasheet allows more power (DS-curve, Fig. 1).
- Capacitance ≈ 150 … 250 pF at 0 V (DS-curve, Fig. 5, between the curves of the 18 V and 48 V parts): it sits after the Thiele network, and the amplifier is designed for 2.2 µF loads; at 20 kHz and 28 V peak it draws ≈ 2 · π · 20 kHz × 28 V × 250 pF ≈ 0.9 mA.
- Isolation: D109 joins the + terminal only to the − terminal (`PGND`); with the relay open the terminals remain isolated from the amplifier (HW-PROT-005).
- An ESD hit on the − post enters `PGND` directly; its path to the chassis is set with the earthing scheme of the power-supply stage (follow-up).

**Driver LED.** I\_F = (V\_12 − V\_F − V\_DS(Q115)) / R133, with V\_F = 1.2–1.6 V (DS) and Q115's drop ≈ 10.5 mA × 7.5 Ω = 0.08 V (DS):

- Typical (12 − 1.4 − 0.08) / 1 kΩ = **10.5 mA**; range 9.7 mA (11.4 V, V\_F 1.6 V) … 11.4 mA (12.6 V, V\_F 1.2 V); absolute maximum 50 mA (DS).
- R133: 11.4² mA² × 1 kΩ = 0.13 W, 26 % of 0.5 W (D1). A 0.25 W part would be at 52 %, outside D1.

**Turn-on and turn-off.**

- Gate charge to ≈ 8 V: ≈ 30 nC per MOSFET (DS-curve, gate-charge figure; 37 nC at 10 V, DS), ≈ 60 nC for the pair. The driver's current falls as its voltage rises (DS-curve, Fig. 8), so take half the short-circuit current as the average: 15 µA typical, 6 µA minimum (DS), less 0.8 µA in R132. t\_on ≈ 60 nC / (7.5 − 0.8) µA ≈ **9 ms** typical, 60 nC / (3 − 0.8) µA ≈ **27 ms** worst, at 25 °C: inside the 50 ms between relay closing and switch-on (§13.3). I\_SC also falls with temperature (DS-curve, Fig. 3), so the bench check is made at the hottest case temperature.
- Turn-off: 65 µs typical into 200 pF at I\_F = 20 mA (DS); the two gates present ≈ 2 × 2.98 nF = 6 nF (C\_iss, DS), 30 times more, and the datasheet gives no figure for such a load. The < 1 ms disconnection (§13.3) is a **bench check**.

**Relay.**

- Carry: 3.54 A RMS at the clipping limit against 8 A at 70 °C (DS): 44 %, within the connector rule D4 (≤ 50 %, §14.8). A DC fault adds up to 8.9 A for ≈ 13 ms (§13.3) through closed contacts: a carry pulse, not a switching duty.
- Coil: 12 V / 360 Ω = 33.3 mA, 0.40 W (DS), 37 mA at −10 % resistance. Must-operate voltage ≤ 70 % = 8.4 V (DS): the relay pulls in down to 8.4 V on the +12 V line.
- Timing: operate ≤ 15 ms (DS), so contact bounce is over well before the MOSFET switch turns on 50 ms later. Release ≤ 5 ms without a diode (DS); the flyback diode makes it slower, which does not matter because the relay opens 30 ms after the MOSFET switch has already broken the current.

**Small parts (D3).**

| Part | Stress | Rating (DS) | Use |
| --- | --- | --- | --- |
| Q116 (2N7002, coil) | V\_DS 12.6 V + 0.7 V flyback = 13.3 V; I\_D ≤ 37 mA; P = 37² mA² × 13.5 Ω (125 °C, V\_GS 10 V) = 18 mW | 60 V; 115 mA | 22 %; 32 %; negligible |
| Q115 (2N7002, LED) | V\_DS ≤ 12.6 V; I\_D ≤ 11.4 mA | 60 V; 115 mA | 21 %; 10 % |
| Gate drive of Q115 / Q116 | 0 / 12 V from block 4 (EN\_SW, EN\_RLY) | V\_GS ±20 V | 60 % |
| D107 (1N4148 SOD-723) | Coil current at release ≤ 37 mA, decaying; V\_R ≤ 12.6 V | I\_O 100 mA; V\_R 80 V | 37 %; 16 % |
| D108 (SMBJ30CA) | See above | 600 W | — |
| D109 (SZ1SMB30CAT3G) | See above ("Speaker-terminal TVS") | 600 W; IEC 61000-4-2 30 kV | — |
| R132 (10 MΩ) | 8.4² V² / 10 MΩ = 7 µW | Any size | — |
| R134, R135 (100 kΩ) | 12.6² V² / 100 kΩ = 1.6 mW | Any size | — |

### 13.6 Timing and latch logic (HW-PROT-001 … 006; block 4, Rev. 0.5.552; Q301 moved Rev. 0.5.554)

CMOS logic on +12 V, shared by both channels (Spec §8.2): two CD4093B quad Schmitt NAND gates (U305, U306), each gate used as an inverter with the signal on its "a" input (pins 1, 5, 8, 12) and the other input tied to +12 V; one CD4013B (U307) as two set/reset latches (D and CLK tied to `PGND`); a 2N7002 (Q301). Designators and nets: Stage 4 Connection Table §14.

**Thresholds.** CD4093B, single-input switching, DS table at V\_DD = 10 V and 15 V, interpolated to 12 V (Assumption: linear between the two): positive-going V\_P = 5.48 … 8.58 V (typical 7.06 V), negative-going V\_N = 3.10 … 6.08 V. As fractions of V\_DD, k\_P = 0.457 … 0.715. Every timer charges from the same +12 V that supplies the gates, so the +12 V tolerance cancels; the threshold spread dominates.

**Timers.** A capacitor charging through R from V\_0 toward V\_DD reaches V\_P after t = R · C · ln((V\_DD − V\_0) / (V\_DD − V\_P)). Worst case: k\_P 0.457 … 0.715, capacitors ±5 % (film or C0G), resistors ±1 %, and for the long timer the CD4093B's maximum input leakage (1 µA, DS, a test limit at 18 V and full temperature) through 1 MΩ.

| Timer | R, C | Start | Result | Requirement |
| --- | --- | --- | --- | --- |
| Arming: `LATCH_RST` high after +12 V comes up (U305A) | R315 1.00 MΩ, C311 3.3 µF | 0 V | **1.89 … 5.31 s** (2.93 s typical) | ≥ 1.23 s, the DC detector's settling time (§13.1) ✔ |
| Power-on delay: rails OK → `CONN` (U305D, U306A) | R316 1.00 MΩ, C312 3.3 µF | 0 … 0.7 V (0 V if the rails are OK as +12 V comes up; ≈ 0.7 V when released by D303) | **1.71 … 5.30 s** (2.73 … 2.93 s typical) | 3 s nominal, 1.5–5.5 s (HW-PROT-001) ✔ |
| `EN_SW` on-delay after `CONN`, or after arming ends if that is later (U306C, U306D) | R318 620 kΩ, C313 100 nF | ≈ 0.7 V (released by D306) or ≈ 0.04 V (released by Q301) | **32 … 92 ms** (51 … 55 ms typical) | > relay operate time, ≤ 15 ms (§13.5) ✔ |
| `EN_RLY` off-delay after `CONN_N` rises (U306B) | R320 383 kΩ, C314 100 nF | ≈ 0.7 V | **20 … 52 ms** (32 ms typical) | > MOSFET-switch turn-off, < 1 ms ✔ |

**Arming before connection (Rev. 0.5.554).** While `LATCH_RST` is high, Q301 holds the `EN_SW` timer at zero through `Z_CLAMP` (≤ 12.6 V / 620 kΩ = 20 µA), so the MOSFET switch, which is what connects the speakers, can never turn on before the DC latches are armed, whatever the order in which +12 V and the rails come up. The power-on timer runs during arming, so the relay may close before arming ends; it closes with no current, because the MOSFET switch is still off. If a DC fault is present when arming ends, the latch sets at once, `EN_SW` stays off and the relay opens again ≈ 27 … 71 ms later (fast switch-off below), still with no current. Rev. 0.5.552 had Q301 on the power-on timer instead: arming and the delay then ran in series, and with the rails OK before arming ended the speakers connected 3.6 … 10.4 s after +12 V (≈ 5.7 s typical), outside HW-PROT-001.

**Connection time.** `EN_SW` rises at the later of (rails OK + power-on delay) and (end of arming), plus the on-delay. Counted from rails OK (which can never come before +12 V, since `RAILS_OK` is pulled up from +12 V): **1.74 … 5.40 s** (latest: arming 5.31 s + 92 ms) against HW-PROT-001's 1.5–5.5 s ✔. Typical, with the rails OK ≈ 0.3 s after +12 V (Assumption: the main converter's soft start, power-supply stage): ≈ 0.3 + 2.73 + 0.05 ≈ **3.1 s** after +12 V.

**Fast switch-off.** On a latched DC fault (`OK_L` / `OK_R` low) or a rail loss (`RAILS_OK` low), the `EN_SW` timer node is discharged through R319 = 2.2 kΩ and a diode: τ ≈ (2.2 kΩ + ≈ 1 kΩ output) × 100 nF = 0.32 ms, below V\_N min (3.1 V) after ≈ **0.42 ms**, then two gate delays (< 1 µs): within the < 1 ms of §13.3. The power-on timer is discharged through R317 = 3.3 kΩ: τ ≈ 12–14 ms, below V\_N in 7.5 … 18.5 ms; `CONN_N` then rises and the `EN_RLY` off-delay starts, so the relay opens ≈ **27 … 71 ms** after `EN_SW` fell, always with no current through it.

**Short drop-outs (HW-PROT-003; accepted, Rev. 0.5.555).** When `RAILS_OK` goes low (a rail or +12 V drop-out), the power-on timer is not reset at once: C312 discharges through R317 from its top level (≈ 10.5 V, set by D303 against the high `RAILS_OK`) toward the clamp level (≈ 0.7 V) with τ ≈ 12–14 ms, and when `RAILS_OK` returns it recharges through R316 from wherever it got to. The remaining delay is t = R316 · C312 · ln((V\_DD − V\_T3) / (V\_DD − V\_P)). Typical values (τ = 13 ms, V\_P 7.06 V, V\_N ≈ 4.6 V, R316 · C312 = 3.3 s):

| Drop-out length | `T3_RC` when `RAILS_OK` returns | Relay | Speakers back after |
| --- | --- | --- | --- |
| < ≈ 12 ms (7.5 … 18.5 ms worst case) | above V\_N: `CONN` never dropped | stays closed | **32 … 92 ms** (the `EN_SW` on-delay only) |
| 15 ms | ≈ 3.8 V | opens and closes again | ≈ 1.7 s |
| 20 ms | ≈ 2.8 V | opens and closes again | ≈ 2.0 s |
| 30 ms | ≈ 1.7 V | opens and closes again | ≈ 2.4 s |
| ≥ 50 ms | ≈ 0.9 V | opens and closes again | ≈ 2.7 s (within 2 % of the full 2.73 s) |

HW-PROT-003 is stated accordingly: after a drop-out shorter than ≈ 50 ms the delay may be shorter than HW-PROT-001's, down to ≈ 30 ms. Accepted because nothing is at risk: the MOSFET switch breaks and makes the current (the relay, if it moves at all, switches with no current: HW-PROT-005), `RAILS_OK` returns only once the rails are back above the connect threshold (and +12 V above 10.9 V), and the DC latches stay armed throughout. The effect is an audio gap of ≈ 30 ms to 3 s, possibly with a click. Making every drop-out run the full delay would need a fast discharge of C312 driven by an inverted `RAILS_OK` (no spare gate; R317 cannot be made much smaller because the comparator and CD4013B outputs sink it).

**Clamp currents.** When `RAILS_OK` goes low it absorbs both discharges at once: (11.4 − 0.6) V / 3.3 kΩ + (11.4 − 0.6) V / 2.2 kΩ ≈ 8.2 mA peak, inside the TLV1822's 10 mA output rating (DS). On a DC fault one CD4013B Q̄ output (`OK_L` or `OK_R`) absorbs both discharges, through D304 and D308: ≈ 10.2 V / (1.32 kΩ + R\_out) ≈ **4 … 7 mA** for an output resistance of 1 … 0.2 kΩ, for a few milliseconds, ≤ 10 mW in the output transistor against 100 mW (DS) (Rev. 0.5.552 said ≤ 5 mA, which holds only for the 1 kΩ case). While `RAILS_OK` is high (≈ 10.2 V), D303 and D307 stop `T3_RC` and `Z_RC` rising at ≈ 10.8 V; the highest switching threshold is 8.58 V, so no timer is affected, and the ≤ 3 µA they return into `RAILS_OK` moves the rail monitor's disconnect point by a few tens of millivolts.

**Power-up and power-down.** C311, C312 and C313 start at 0 V, so the latches are reset, the speakers stay disconnected and `EN_SW` stays low while +12 V ramps; C314 is returned to +12 V, so its node starts high and `EN_RLY` cannot pulse. D301 and D302 discharge C311 and C312 into the collapsing +12 V, so a short power cycle re-arms and restarts the 3 s delay. While both latch inputs are high during arming (DC detector still settling, §13.1), the CD4013B drives Q and Q̄ high (DS function table): `FAULT_L` / `FAULT_R` may read high for up to ≈ 1.2 s after power-up; for that reason the status lines (block 5, §13.7) are driven from Q̄ (`OK_L` / `OK_R`), which reads "no fault" in that state, and Q is left unused. Q̄ high keeps the connection path free, but Q301 holds `EN_SW` off until arming ends anyway.

**Loads.** Static CMOS current is negligible; the `DCF_x_N` pull-ups (R321, R322, 100 kΩ) draw 0.12 mA each only during a fault; the enable outputs drive the 2N7002 gates and two 100 kΩ pull-downs each (already in §13.4).

### 13.7 Status lines to the MCU (HW-PROT-007; block 5, Rev. 0.5.553)

Three open-drain lines, each a 2N7002 on the L sheet with its source on `PGND`, pulled up to +3.3 V on the MCU side (Zone D). Each transistor conducts while its condition is good, so "high" means disconnected or fault, and a broken line, a missing part or an unpowered protection reads the same way.

| Line | Transistor, gate | Low | High |
| --- | --- | --- | --- |
| SPK\_OFF | Q302, `EN_SW` | Speakers connected (MOSFET switch on) | Disconnected |
| SPK\_FAULT\_L | Q303, `OK_L` | No DC fault latched on L | Fault latched, or +12 V off |
| SPK\_FAULT\_R | Q304, `OK_R` | No DC fault latched on R | Fault latched, or +12 V off |

| Input | Value | Source |
| --- | --- | --- |
| MCU supply | 3.3 V, ≤ 3.6 V | Assumption (Zone D LDO); STM32G0 V\_DDIO 1.62–3.6 V (DS) |
| MCU-side network per line | R\_PU = 10 kΩ to +3.3 V on the line; R\_S = 4.7 kΩ in series into the GPIO; C\_F = 10 nF at the GPIO | Choice (Nov 12, 2026), to be built in the MCU stage |
| 2N7002 R\_DS(on) | ≤ 7.5 Ω at V\_GS = 10 V (25 °C); ≤ 13.5 Ω at 100 °C | DS |
| 2N7002 V\_GS(th) | 1.0–2.5 V | DS |
| 2N7002 I\_DSS | ≤ 1 µA at V\_DS = 60 V, 25 °C (≤ 0.5 mA at 125 °C) | DS |
| 2N7002 I\_GSS; ratings | ≤ 100 nA at V\_GS = 20 V; V\_DS 60 V, V\_GS ±20 V | DS |
| Gate drive | `EN_SW`, `OK_x` high ≈ +12 V (CMOS outputs, CD4013B I\_OH ≥ 1.1 mA at V\_O = V\_DD − 0.5 V, 85 °C) | §13.6, DS |
| GPIO thresholds | V\_IL ≤ 0.3 V\_DDIO = 0.99 V; V\_IH ≥ 0.7 V\_DDIO = 2.31 V (at 3.3 V); hysteresis 200 mV | DS (DS13564 Table 55) |
| GPIO leakage | ≤ ±70 nA (FT pins, 0 < V\_IN ≤ V\_DDIO) | DS |
| GPIO maximum input | FT pins: V\_DD + 4.0 V (FT\_c: 5.5 V); positive current injection not possible (no clamp to V\_DD) | DS (Tables 21, 22) |
| Ground offset, `PGND` to the Zone D ground | ≤ 0.1 V (both meet at the star point, §2.3 of the Specifications; the sources join `PGND` at the logic, not on the speaker return) | Assumption |

**Low level.** I = 3.6 V / 10 kΩ = 0.36 mA; V\_DS ≤ 0.36 mA × 13.5 Ω = **4.9 mV** (hot, worst case). No DC current flows through R\_S, so the GPIO sees the same, plus the ground offset: ≤ 0.11 V against V\_IL 0.99 V (**≥ 0.88 V margin**). V\_GS ≈ 11.4 V minimum, far above V\_GS(th) 2.5 V, so the 10 V R\_DS(on) figure applies.

**High level.** The line drops by (I\_DSS + I\_lkg) × R\_PU. At 25 °C: (1 µA + 0.07 µA) × 10 kΩ ≈ 11 mV. I\_DSS is given only at 60 V; at V\_DS ≤ 3.6 V it is lower. Hot board (70 °C, leakage doubling every 10 °C from the 25 °C maximum, Assumption): ≈ 23 µA, drop ≈ 0.23 V, line ≥ **3.0 V** against V\_IH 2.31 V (≥ 0.7 V margin). The 125 °C figure (0.5 mA) would pull the line low, but Zone P logic does not reach 125 °C.

**Edges.** Falling (transistor on): C\_F discharges through R\_S, τ = 4.7 kΩ × 10 nF = **47 µs**. Rising: C\_F charges through R\_PU + R\_S, τ = 14.7 kΩ × 10 nF = **147 µs**; settled (5τ) in ≈ 0.7 ms. Both edges are far faster than any change the MCU needs to show; the filter removes fast noise coupled along the line across the board. `SPK_OFF` goes high within ≈ 0.4 ms + 0.15 ms of a fault (§13.6) and low 32–88 ms after the relay closes.

**Gate pull-downs (R323, R324, 100 kΩ).** With +12 V off, the CD4013B is unpowered; the pull-downs hold Q303 / Q304 off, so the fault lines read high (protection unpowered). `EN_SW` already has R134 / R234. Load on `OK_x` while high: 12 V / 100 kΩ = **0.12 mA**, against ≥ 1.1 mA (DS): the output drops < 0.05 V. Gate leakage ≤ 100 nA × 100 kΩ = 10 mV: no effect.

**Boot and power-off.** During arming the CD4013B drives Q and Q̄ high (§13.6): `OK_x` high, fault lines low ("no fault"); `SPK_OFF` high ("waiting"). No false fault at power-up. With the MCU off and +12 V on, a conducting transistor only pulls an unpowered pull-up to ground: no current into the MCU. With +12 V off and the MCU on, all three lines read high.

**Part stress.** V\_DS ≤ 3.6 V (6 % of 60 V); V\_GS ≤ 12.6 V (63 % of 20 V); I\_D ≤ 0.36 mA; power < 2 µW.

**Over-voltage on the GPIO (follow-up for the MCU stage).** If a 2N7002 failed with its gate shorted to its drain, the line would follow the +12 V gate drive. The FT pins have no clamp diode to V\_DD (DS), so R\_S = 4.7 kΩ does not limit the pin voltage: it would exceed the V\_DD + 4 V maximum. A clamp at the pin (e.g. a Schottky to +3.3 V: (12.6 − 3.6) V / 4.7 kΩ ≈ 1.9 mA into the +3.3 V rail, below the MCU's own load) is decided with the MCU stage. The failure is unlikely at these stresses.

**Supply currents.** +3.3 V: 0.36 mA per line held low, ≤ **1.1 mA** with all three low (normal operation). +12 V: ≈ 0.24 mA in the two gate pull-downs while no fault is latched; already inside the ≈ 5 mA detector estimate of §13.4.

### 13.8 +12 V watch and hold-up (HW-PROT-005, HW-PROT-006; block 3, Rev. 0.5.554)

**Why.** Every timer, the latches, the DC detector's reference, the relay coils and the MOSFET drivers run from +12 V. If +12 V collapsed while the speakers were connected, nothing guaranteed that the MOSFET switch opened before the relay (HW-PROT-005: the relay must never break current). Until Rev. 0.5.554 a slow +12 V fall happened to trip the DC detector first (§13.1), which gave the right order by accident; with the detector now fed from its own reference that no longer happens above 8.9 V.

**Circuit (shared, L sheet; Spec §8.2).** U303 becomes a TLV1824 (quad; same family and datasheet as the TLV1822). Comparator 3: R327 = 53.6 kΩ from `+12V` and R328 = 16.2 kΩ to `PGND` make the tap `V12_SNS` (IN3+), compared with `VREF_RM` (IN3−, §13.2); its open-drain output joins `RAILS_OK`, so a low +12 V acts exactly like a low rail (block 4 clamps, ordered switch-off, no latch, reconnection through the power-on delay). R329 = 953 kΩ from `RAILS_OK` to `V12_SNS` gives hysteresis while the output is high; C318 = 10 nF on the tap (R\_th 12.3 kΩ, τ = 0.12 ms) filters noise. Comparator 4 is unused: IN4+ on `VREF_RM`, IN4− on `PGND` (the DS asks for ≥ 50 mV between the inputs of an unused channel, never tied together), OUT4 on `PGND` (DS: allowed for an unused open-drain output).

**Thresholds.** Rising (output low, R329 to ≈ 0 V): V\_on = V\_REF · (1 + R327 / (R328 ∥ R329)) = **10.88 V**. Falling (output high, `RAILS_OK` ≈ 8.6 V at that +12 V): **10.40 V**, i.e. 0.49 V of hysteresis. Worst case, by the method of §13.2 (V\_REF 2.4485 … 2.537 V, TLA431A, Rev. 0.821; 0.1 % resistors, R314 ± 1 %, comparator offset ±4 mV, output low 0 … 50 mV): rising **10.65 … 11.11 V** (10.71 … 11.05 V with the TLA431B), below the 11.4 V low end of +12 V ± 5 % (REQ, HW-PSU-014), so a legitimate +12 V always connects; falling **10.18 … 10.61 V** (10.23 … 10.56 V), above 8.9 V, where the DC detector's reference stops regulating (§13.1). The −V\_PA and +V\_PA disconnect points move by ≈ +0.1 V because R329 loads `RAILS_OK` (§13.2 table).

**Hold-up.** The G2RL-2-DC12 must operate at ≤ 70 % of 12 V = 8.4 V (DS); a relay that is already closed holds at least down to its operate voltage, so it cannot open while +12 V > 8.4 V. The MOSFET switch must therefore be off before +12 V falls from the watch threshold to 8.4 V. Needed: the tap filter (≈ 0.12 ms), the comparator (0.42 µs, DS), the `EN_SW` node discharge (0.42 ms, §13.6) and the VOM1271 turn-off with the ≈ 6 nF gate load (target < 1 ms, a bench check, §13.5): **≈ 1.6 ms**. Available, with a local electrolytic C319 = 220 µF (−20 %: 176 µF) at the +12 V entry of Zone P and the full ≈ 0.1 A load (§13.4; the coils draw less as the voltage falls, so this is conservative): t = C · (10.18 − 8.4) V / 0.1 A = **3.1 ms**, about twice the need (3.2 ms with the TLA431B). Without C319 the time would depend on the power-supply board and the cable. C319: ≤ 12.6 V on 25 V (50 %, D2); ripple current negligible.

**Not covered.**
- A short on +12 V itself: C319 discharges into the short, so the order is not guaranteed. With music the relay then breaks a small AC current (ordinary relay duty); only a DC fault at the same moment (a double fault) could make its contacts arc.
- The false DC-fault latch when +12 V goes below ≈ 8.2 V (§13.1): the speakers are already disconnected by then; at the end of a power-off it only shows on the status lines, and after a dip into ≈ 3 … 8.2 V that recovers it stays latched until a power cycle. Accepted as a known limitation, not fixed (Rev. 0.5.555).

**Current.** Divider 12 V / 69.8 kΩ = 0.17 mA; R329 ≤ 8 µA; the two extra comparators ≈ 20 µA (DS): ≈ 0.2 mA more for block 3 (§13.4).

### 13.9 Output current limiter and short-circuit disconnect (HW-PROT-008, CR-27; Rev. 0.5.555)

Simulation: `simulations/stage4/run_limiter.py` (CR-24 design, bias trimmed to 450 mA at 28 V), `out/limiter/summary.json`; keys named below. The figures are design evidence, not measurements.

**The fault.** A short at the speaker terminal with no limiter (1 kHz drive at clipping): 51.5 / 45.4 A peak, 655 W peak and **267 / 278 W average** per MOSFET (upper / lower); at 20 Hz 13.4 / 14.2 J per half-cycle; the off MOSFET's gate reached +26.4 V (IRFP9240) and −17.3 V (IRFP240) (SIM: `short_v2`, `short20_v1`, `short_vgs_v1`). The IRFP240 / IRFP9240 are rated 150 W at 25 °C case, −1.2 W/°C (DS).

**Limiter (one per output MOSFET).** A small transistor with its emitter on the output; Ra from the MOSFET source and Rb to the output divide the source-resistor voltage, Rv from the own rail adds the voltage across the MOSFET; when V\_BE reaches ≈ 0.7 V it steals the driver's drive. Limit:

I ≈ (0.7 V × (1/Ra + 1/Rb + 1/Rv) − V\_DS / Rv) × Ra / 0.33 Ω

With Ra 3.3 kΩ, Rb 1.1 kΩ, Rv 82 kΩ (set "v1"): **I ≈ 8.6 A − 0.12 A/V × V\_DS**. Simulated (`curve` study, with the LED of layer 2): upper 6.666 / 5.031 / 3.395 A, lower 6.969 / 5.341 / 3.712 A at V\_DS = 14 / 28 / 42 V, 25 °C; ≈ 0.45 A lower at 50 °C (V\_BE −2 mV/K). The alternative set "v2" (Rb 1.27 kΩ, Rv 76.8 kΩ, ≈ 7.7 A − 0.13 A/V) gives less heat in a short but limits 3.2 Ω and 4 Ω ±45° loads at 50 °C; v1 was chosen with the ≤ 100 ms disconnect (Nov 14, 2026).

| Load at the 1 % clipping point (20 V peak) | Margin to the v1 limit, 25 °C / 50 °C (load-line, upper device) | Output change, limiter on vs off (SIM `led_v1_ccb220p`) |
| --- | --- | --- |
| 8 Ω | +4.9 / +4.4 A | 0.06 mV |
| 4 Ω | +2.4 / +1.9 A | 15.7 mV |
| 3.2 Ω | +1.3 / +0.8 A | 141 mV |
| 4 Ω +45° / −45° | +1.3 / +0.8 A | 4.8 / 3.2 mV |
| 4 Ω ±60° (information) | +0.7 / +0.2 A | — |
| Any load at the rated level | — | ≤ 0.2 mV |

**Limit cycle and the 220 pF fix.** Without Ccb every limited short oscillated at 0.60–0.64 MHz (I\_D 2.2 ↔ 6.2 A) and a step into the limit peaked at 16–17 A (SIM: `stab_diag`, `stab_screen`). Mechanism: the limiter pulls the driver input 4.7 V below the driver emitter, the driver cuts off, the gate drains only through 220 Ω + 2.2 kΩ, the saturated limiter releases late and the 6.3 mA VAS current source refills `BIAS_TOP_x` at ≈ 30 V/µs; the cycle repeats. A collector–base capacitor (Miller) of **220 pF** makes the limiter a smooth integrator: limiter loop crossover ≈ 7 kHz, phase margin ≈ 92°, gain margin ≥ 13 dB (upper half; the lower half's small-signal figure is unreliable, its transient tests settle in ≈ 4 µs); step peak 6.9 A (7.6 A with the LED); limit curve unchanged (< 0.001 A); amplifier loop 59.61° / 26.01 dB at 8 Ω (59.66° / 26.95 dB without limiter) (SIM: `fixchk_*`, `fine20_ccb100p_ccb220p`). Rejected: larger Cb (worse), collector series resistor, snubber, base stopper; 100 pF disturbs clipping less but lets the step peak reach 9.5–11 A; 470 pF settles too slowly. Cost: at clip recovery the falling VAS output couples through Ccb and the lower limiter conducts ≈ 2 µs per cycle (≈ 3.6 mA).

**In a short, final design** (v1 + 220 pF + LED; SIM `led_v1_ccb220p`):

| Short | Peak I\_D upper / lower | Average power per MOSFET | Energy per half-cycle | V\_GS |
| --- | --- | --- | --- | --- |
| 1 kHz, clipping drive | 5.80 / 6.15 A | 67.8 / 71.9 W | 0.068 / 0.072 J | −4.98 … +6.93 V |
| 20 Hz, clipping drive | 5.24 / 5.64 A | 68.5 / 72.5 W | 3.43 / 3.63 J | −4.91 … +6.92 V |
| 20 Hz, drivers at 50 °C | 4.71 / 5.13 A | 62.0 / 66.3 W | 3.10 / 3.32 J | −4.85 … +6.68 V |

**Why ≤ 100 ms.** Junction estimate for the lower MOSFET (72 W average, 147 W during its 25 ms half-cycles at 20 Hz), heatsink at 55 °C (§8): sustained, with the case warmed (0.5 K/W case to sink, transient Z\_th ≈ 0.5–0.6 K/W read by eye from DS Fig. 11): ≈ 155–165 °C, above the 150 °C maximum (DS). Within ≤ 100 ms the case stays near the heatsink: ≈ 125–140 °C. Hence the latched disconnect within ≤ 100 ms (HW-PROT-008).

**Layer 2: detection.** The LED of an LTV-827S (DS) sits in series with each limiter collector (after the 1N4148W), shunted by 1 kΩ. LED current (SIM, without shunt; per channel, either LED):

| Condition | LED current |
| --- | --- |
| Short, 1 kHz / 20 Hz | ≥ 2 mA during 97.5 … 99.6 % of the time; average 3.0–4.7 mA; settled 6.3 mA (upper) / 9.4 mA (lower); longest gap ≤ 0.12 ms |
| Rated level, any load | ≤ 0.008 mA |
| 1 % clipping, 1 kHz | ≤ 0.25 mA (3.2 Ω) |
| 1 % clipping, 20 kHz, 4 Ω −45° (worst) | 0.71 mA peak, > 0.5 mA during 9.8 % of the time |

With the 1 kΩ shunt the LED takes current only above ≈ 1 V: at 0.71 mA the shunt carries it all (0.71 V) and the LED, which needs ≈ 0.95 V for 0.1 mA (DS-curve, Fig. 4; ≈ 0.1 V less at 60 °C), passes nA; at 6.3 / 9.4 mA total the LED carries ≈ 5 / 8 mA (LED model of the simulation, 1.24 V at 10 mA). The shunt adds ≈ 1.2 mA to the collector current at 1.2 V: the simulated LED alone raised the limit by 8–10 mA; the shunt only adds to that order. CTR: ≥ 50 % at I\_F = 5 mA (DS), × ≈ 0.85 at 60 °C (DS-curve, Fig. 7), × ≈ 0.8 at 3 mA (Fig. 5): the phototransistor can sink ≥ 2.1 mA (upper) / ≥ 3.4 mA (lower), against 1.2 mA needed below.

**Layer 2: filter and trip time.** R331 = 220 kΩ from +12 V, R330 = 10 kΩ from the transistors, C320 = 2.2 µF:

- Discharged level: V\_low = 12 V × 10 / 230 = 0.52 V (the transistors saturate: 12 V / 10 kΩ = 1.2 mA ≤ 2.1 mA).
- τ = 2.2 µF × (10 kΩ ∥ 220 kΩ = 9.57 kΩ) = 21 ms; trip at V\_REF = 2.49 V: t = τ · ln((12 − 0.52) / (2.49 − 0.52)) = 21 ms × 1.76 = **37 ms**. Worst case (C ±5 %, V\_REF 2.4485 … 2.537 V (TLA431A, Rev. 0.821; the wider band moves the bounds by < 0.2 ms), +12 V ± 5 %, 2.5 % of LED gaps): ≈ 33 … 41 ms, **≤ 45 ms**; then `EN_SW` falls in 0.42 ms (§13.6): disconnection ≈ 40 ms after the limiting starts, inside ≤ 100 ms.
- Gaps of ≤ 0.12 ms recharge the node through R331 (τ = 0.48 s) by < 0.1 %: no effect. A limiting episode shorter than ≈ 35 ms (wires brushing) does not latch: the limiter alone carries it.
- Power-up: C320 charges from 0 V through R331 and passes 2.49 V after 0.48 s × ln(12 / (12 − 2.49)) = **0.11 s**; meanwhile `LIM_TRIP_N` low holds `DCF_x_N` low, which the arming of block 4 ignores (≥ 1.89 s, §13.6): no false fault.
- Dark current: ≤ 100 nA per transistor at 25 °C (DS), ≈ 0.05 µA typical at 60 °C (DS-curve, Fig. 9): 4 × 0.1 µA × 220 kΩ ≈ 0.09 V on the node. The datasheet gives no hot maximum; even 2.5 µA per transistor at 60 °C (Assumption) would leave the node at ≈ 9.8 V, far above 2.49 V.
- Comparator: U303D (TLV1824, rail-to-rail input up to V+, DS), IN4+ `LIM_RC`, IN4− `VREF_RM` (Rev. 0.5.558: inputs swapped, output `LIM_TRIP` inverted by Q307 onto `LIM_TRIP_N`, same result; §13.11); its open-drain output pulls `DCF_L_N` and `DCF_R_N` through D311 / D312 to ≈ 0.7 V, below the CD4093B's lowest negative-going threshold (3.1 V, §13.6), sinking 2 × 0.12 mA from R321 / R322. No hysteresis is needed: the action is latched.

**Ratings (D1–D3).** Q117 / Q118: V\_CE ≤ ≈ 57 V against 160 V / 150 V (DS), dissipation ≤ 10 mA × a few volts. Rv: ≤ 56 V, ≤ 38 mW. Ra, Rb: < 5 mW. Ccb: V\_CB up to ≈ 60 V (rail to output) → **100 V C0G** (60 %, D2). Cb: < 1 V. LED: I\_F ≤ 10 mA settled, ≤ ≈ 18 mA in transients, against 50 mA (derated above 60 °C, DS); reverse voltage held near 0 V by the shunt (rating 6 V). R145 / R146: (1.25 V)² / 1 kΩ = 1.6 mW. D114 / D115 (1N4148W): ≤ 18 mA. R331: 0.65 mW; R330: ≤ 14 mW; C320: ≤ 12.6 V on 50 V film. +12 V load: 55 µA in the pull-up, inside the detector estimate of §13.4.

### 13.10 Output-MOSFET gate–source clamp (HW-PROT-010, CR-29; Rev. 0.5.557)

**Why.** The IRFP240 / IRFP9240 gate oxide is rated ±20 V (DS); beyond it the gate fails at once. In an output short with no current limiting the simulation drove the off MOSFET's gate in reverse: IRFP9240 V\_GS **+26.4 V**, IRFP240 **−17.3 V**, while the conducting device carried ≈ 52 A (SIM: `simulations/stage4/out/limiter/summary.json`, keys `short_vgs_v1`, `short_vgs_v2`, 1 kHz and 20 Hz shorts). With the current limiter (CR-27, §13.9) V\_GS stayed within −5 … +6.9 V; in normal use ≈ ±5.5 V. The clamp is the backup for a failed or absent limiter, and for any other event that drives a gate. The gate drive behind the 220 Ω stopper reached ≈ 26 V (Assumption for the fault: ≤ 30 V).

**Circuit.** Two SMBJ5349B (EVVOSEMI SMBJ5333A–5388A series, "B" = ±5 %, DS) in series, anodes joined, from gate pin to source pin of each output MOSFET; the blocking one works at V\_Z, the other conducts forward. Symmetric, so it clamps both polarities.

| Quantity | Value | Source |
| --- | --- | --- |
| V\_Z | 11.4 … 12.6 V at I\_ZT = 100 mA | DS |
| Z\_ZT | ≤ 2.5 Ω at 100 mA | DS |
| I\_R | ≤ 2 µA at 8.6 V | DS |
| I\_ZM | 395 mA | DS |
| V\_F | ≤ 1.2 V at 1 A; ≈ 0.8 V at 80 mA | DS; Assumption |
| Temperature coefficient of V\_Z | ≈ +0.08 %/K | Assumption (not given in the DS) |
| Capacitance | not given | — |
| P\_D | 5 W at T\_L = 25 °C; R\_θJA 90 °C/W (recommended footprint, 1 oz), R\_θJL 25 °C/W | DS |

- **Lowest clamp level:** V\_Z min less the knee at low current (≈ 0.3 V, Z\_ZK 125 Ω at 1 mA, DS) and the cold drift (−20 °C: −0.4 V), plus ≈ 0.6 V forward at low current: **≈ 11.3 … 11.7 V**, above the 9.2 V of an unlimited 50 A short and the ≤ 6.9 V in use: the clamp never conducts in operation. Leakage at the ≤ 7 V in use: ≤ 2 µA (DS, at 8.6 V), which the driver supplies without effect on the bias.
- **Fault current:** (30 − 13) V / 220 Ω ≈ **80 mA** (Assumption: ≤ 30 V of drive), < I\_ZM.
- **Highest clamp level at 80 mA:** 12.6 V + (80 − 100) mA × 2.5 Ω (≈ 0) + hot drift (junction ≈ 100 °C: +0.08 %/K × 75 K × 12.6 V ≈ +0.8 V) + 0.8 V forward ≈ **14.2 V**, inside ±16 V (HW-PROT-010, 80 % of ±20 V, D3).
- **Power in the fault:** the blocking Zener ≈ 13 V × 80 mA ≈ **1.05 W**, the forward one ≈ 0.06 W. Nothing guarantees the fault ends quickly if the limiter has failed, so it is rated as continuous: at 60 °C board temperature P\_max = (150 − 60) / R\_θJA needs **R\_θJA ≤ 86 °C/W**, i.e. ≤ 61 °C/W from the leads to the air; the recommended footprint gives 90 °C/W (1.0 W): **enlarge the pads** (a few cm² of copper per Zener; confirm at layout).
- **Capacitance:** not in the datasheet. A 5 W junction is large, so it may be hundreds of pF per Zener (the 3 W onsemi 1SMB5927B, rejected, specifies ≈ 550 pF at 0 V); a back-to-back pair at V\_GS ≈ 5 V would add a fraction of the MOSFET's ≈ 1.3 nF. **Assumed not to affect stability** (decided Nov 14, 2026, without simulation); bench: measure a sample (LCR meter, 0 V and ≈ 5 V reverse) and check the square-wave response with the clamps fitted.
- **Gate stoppers in the same fault:** R121 / R122 carry the current: with the driver emitter at ≈ +V\_PA − 1 V = 27.5 V (rail 28.5 V) and the gate clamped at ≈ 13 V, (27.5 − 13) V / 220 Ω ≈ 66 mA, **≈ 1.0 W** (≈ 1.3 W with the pessimistic 30 V above); rated **1 W** since Rev. 0.5.557 (§14.7).

### 13.11 Bias fail-safe: rails off on continuous limiting (HW-PROT-011, HW-PSU-023, CR-31; Rev. 0.5.558)

**The fault.** A single fault that opens the bias string between the driver bases: open R118 (Ra), open TLA431 U101, open BD139 Q108, open R116 (the multiplier's base gets no drive), or RV102 at zero with R119 shorted (TLA431 REF on its anode, so it stops conducting). The VAS current source (≈ 6.3 mA, §13.9) then pulls the upper driver base to the rail.

Simulated (SIM: `run_limiter.py biasfault`, `out/limiter/summary.json` key `biasfault`; the four open faults, no load and 8 Ω, drivers at 25 / 50 °C, 1 kΩ LED shunts in the model, settled values over 60–80 ms; the shorted-Rb case acts like the open TLA431):

| Quantity | Simulated, all faults | Baseline (no fault) |
| --- | --- | --- |
| Output DC voltage | +18.7 … +20.4 V | 1 mV |
| Upper MOSFET | 3.1 … 3.7 A (no load), 5.6 … 6.2 A (8 Ω) at ≈ 7–8 V: 21–45 W, not limited | 0.45 A, 12.5 W |
| Lower MOSFET | **3.1 … 3.8 A at ≈ 45–47 V: 144–174 W**, held by its limiter | 0.45 A, 12.5 W |
| Lower LED (diode current, with the 1 kΩ shunt) | **13.5 … 15.3 mA**, continuous from the start | 0 |
| Upper LED | 0 (the upper limiter does not act) | 0 |
| V\_GS upper / lower | +5.1 … +5.6 V / −4.5 … −4.6 V | +4.3 / −4.2 V |
| Oscillation | none (one flag at 50 °C, 8 Ω, open R116, checked: a 1.9 µV numerical artefact) | none |

The output does not stay at 0 V: the upper MOSFET is driven on, the loop pulls the lower one on as far as its limiter allows, and the output settles where the two currents balance. Model caveats: the TLA431 model outside regulation, no bench data.

- **Nothing else stops it.** Each rail carries ≈ 3–4 A per faulted channel without load (≈ 6 A with the speaker until the DC detection opens the switch), below the 10 A × 10 ms peaks that the converter's over-current shutdown must ignore (HW-PSU-022), and ≤ 0.5 × I\_N of the T 12.5 A fuses, which then never open (§14.10). The DC detection disconnects the speakers (+19 V ≫ 1.5 V, ≤ 25 ms, §13.1), which does not stop this current.
- **Sustained:** T\_j ≈ T\_sink + P · (R\_θJC + R\_θCS) = 55 + 172 × (0.83 + 0.5) ≈ **285 °C** (R\_θJC 0.83 K/W, DS; case to sink 0.5 K/W, §13.9), and the heatsink would rise by ≈ 200 W × 0.40 K/W ≈ 80 K on top: the MOSFET fails within seconds.

**Detection.** The lower LED carries 13.5 … 15.3 mA (SIM), against the ≥ 2 mA the trip needs: the phototransistor sinks ≥ 50 % × 0.85 × 13.5 mA ≈ 5.7 mA (DS, DS-curve Fig. 7) ≥ the 1.2 mA that saturates it (§13.9). LED rating: 15.3 mA continuous until the rails go, against 50 mA (DS). The hand estimate of Rev. 0.5.558's first draft (≈ 5 mA in the upper LED) is superseded: in the simulation the upper limiter never acts.

**Rails-off time in operation.**

| Step | Time | Source |
| --- | --- | --- |
| Filter C320 falls to 2.49 V | 37 ms nominal, 33 … 45 ms | §13.9 |
| U303D releases `LIM_TRIP`; R334 charges Q306's and Q307's gates (≈ 2 × 30 pF … 50 pF through 100 kΩ) | ≈ 10 µs | DS (2N7002 C\_iss ≤ 50 pF) |
| Main converter stops after `PSU_OFF_N` falls | ≤ 50 ms | HW-PSU-023 (REQ) |
| **Total** | **≤ ≈ 95 ms** | ≤ 100 ms (HW-PROT-011) |

After the converter stops, the rail capacitors discharge through the same path; their charge (Assumption: ≈ 10 mF per rail, ≈ 4 J at 28 V; set in the power-supply stage) adds a few joules while the dissipation falls with the voltage.

**Junction during the trip.** T\_j ≈ T\_sink + P\_idle · (R\_θJC + R\_θCS) + (P − P\_idle) · Z\_th(t), for the lower MOSFET at P = 172 W (SIM, 25 °C). P\_idle = 0.45 A × 28 V = 12.6 W → 17 K; Z\_th(≈ 0.1 s) ≈ 0.7 K/W (DS-curve, IRFP240 Fig. 11, single pulse; the IRFP9240 has the same R\_θJC) → (172 − 12.6) × 0.7 ≈ 112 K. Heatsink 45 … 55 °C (room 25 … 35 °C, §8): **T\_j ≈ 174 … 184 °C**, plus a few K from the rail capacitors: a brief excursion **above the 150 °C rating** (DS). The fail-safe prevents the destruction of the sustained fault; it does not keep the MOSFETs inside their rating. A faster converter would gain little: after it stops, the rail capacitors keep feeding the fault while the rails fall (≈ 3–4 A from ≈ 10 mF, Assumption: ≈ 70–90 ms to 0 V, ≈ 4 J into the lower MOSFET, the equivalent of ≈ 25–30 ms at full power), so ≤ 10 ms instead of ≤ 50 ms lowers T\_j by only ≈ 5–10 K. Only stopping the current inside the amplifier (collapsing the bias at the trip) or a shorter filter would keep T\_j inside the rating; the 37 ms filter is set by the short-circuit design (no trip on brief limiting, §13.9). **Decided (Nov 15, 2026): accepted as is** (first decided on the hand estimate of 158 … 168 °C, re-confirmed the same day with the simulated power, 174 … 184 °C). The excursion happens only in a single-fault condition, and the fail-safe prevents destruction; after a bias-fault trip the output MOSFETs of that channel are suspect and are replaced at the repair of the bias network (Hardware Specifications §8.2).

**Boot blanking.** At power-up C320 starts empty, so `LIM_RC` is below 2.49 V and `LIM_TRIP` is high until C320 charges; without blanking Q306 would shut the converter down at every power-up.

- C320 time (§13.9, worst case): 220 kΩ × 1.01 × 2.2 µF × 1.05 = 0.513 s; × ln(11.4 / (11.4 − 2.537)) = 0.252 → **≤ 0.129 s** (0.11 s nominal; 0.128 s with the TLA431B).
- Blanking: C321 (220 nF) follows +12 V up, so `BLANK_RC` starts at V\_12 and decays through R336 (1 MΩ): τ = 0.22 s. Q305 holds `PSU_G` low while `BLANK_RC` ≥ ≈ V\_th of Q305 (it sinks only 12 V / 110 kΩ ≈ 0.11 mA, less than the 250 µA at which V\_th is specified, so it holds slightly below V\_th). t = τ · ln(V\_12 / V\_th), with V\_th 1.0 … 2.5 V (2N7002, DS):
  - shortest: τ = 0.99 MΩ × 176 nF (220 nF −10 % tolerance, −10 % DC-bias loss at 12 V on a 50 V X7R: Assumption) = 0.174 s; V\_12 = 11.4 V, V\_th = 2.5 V → 0.174 × ln(4.56) = **0.264 s**, ≥ 2 × the C320 time;
  - longest: τ = 1.01 MΩ × 242 nF = 0.244 s; V\_12 = 12.6 V, V\_th ≈ 0.9 V → 0.244 × ln(14) = **0.644 s**.
- A +12 V rise of ≤ 50 ms (Assumption) lowers the starting point of `BLANK_RC` by ≤ 11 % and delays C320 by about as much: no effect on the margin.
- When +12 V falls, C321 drives `BLANK_RC` negative; D315 clamps it at ≈ −0.7 V and C321 discharges, so a quick re-power is blanked again (Q305 V\_GS stays within ±20 V, DS, anyway). In operation a +12 V step of +0.6 V (5 %) moves `BLANK_RC` by 0.6 V, below V\_th: no blanking; a dip only makes `BLANK_RC` negative for a moment, which leaves Q306 free to act.
- **Fault present at power-up.** Without a fixed power-up order the rails would go off only when the blanking ends, ≤ 0.644 s + 50 ms ≈ 0.69 s: Z\_th(0.7 s) ≈ 0.8 K/W (DS-curve) → 172 W × 0.8 ≈ 138 K, plus the case rising over its pad (Assumption ≈ 10 … 30 K after 0.7 s): T\_j ≈ 175 … 195 °C from a cold heatsink, ≈ 30 K more after a hot re-power. Hence **HW-PSU-024** (Nov 15, 2026): ±V\_PA starts ≥ 0.65 s after +12 V is in regulation, after the longest blanking (0.644 s, counted from the start of the +12 V rise, so the margin is the +12 V rise time plus 6 ms). The fault then starts after the blanking and the normal ≤ 95 ms trip applies: from a cold heatsink (25 °C, no idle heat yet) T\_j ≈ 25 + 172 × 0.7 ≈ **145 °C**, plus a few K from the rail capacitors: at the rating.

**After a trip.** With ±V\_PA gone the limiters stop, C320 recharges and `LIM_TRIP` falls ≈ 0.11 s later, releasing `PSU_OFF_N`: the converter must hold itself off (HW-PSU-023, latched). The DC latches stay set (block 4, §13.6).

**Ratings (D1–D3).** Q305 / Q306 / Q307 (2N7002: 60 V, 115 mA, V\_GS ±20 V, DS): V\_DS ≤ 12.6 V (Q306 ≤ 15 V from the power-supply-side pull-up), I\_D ≤ 0.24 mA (Q307: R321 / R322 through D311 / D312), ≤ 5 mA (Q306, HW-PSU-023 interface), 0.11 mA (Q305); V\_GS ≤ 12.6 V, ≥ −0.7 V. R334: (12.6 V)² / 100 kΩ = 1.6 mW, continuous while comparator 4 holds `LIM_TRIP` low. R335: < 0.1 mW. R336: ≤ 0.16 mW. C321: ≤ 12.6 V on 50 V X7R (25 %, D2). D315 (1N4148, SOD-723): reverse ≤ 12.6 V; forward only while C321 discharges after +12 V falls. +12 V load: 0.13 mA in R334, inside the ≈ 5 mA detector estimate of §13.4.

### 13.12 RF immunity of the speaker terminals (HW-PROT-012, CR-32; Rev. 0.5.558)

**Requirement.** IEC 61000-4-6 at 3 V (0.15–80 MHz) and IEC 61000-4-3 at 3 V/m (80 MHz–6 GHz), 80 % AM at 1 kHz: demodulated audio at the speaker terminals ≤ 89 µV (REQ: the whole-system noise allowed at maximum volume by HW-SYS-001, 100 dB below 10 W into 8 Ω: 8.94 V × 10^(−100/20) = 89 µV).

**Simulation** (SIM: `simulations/stage4/run_rf.py`, `out/rf/summary.json`, Nov 14, 2026; CR-24 design, current limiter off, 8 Ω). The RF is injected at the speaker node from a 150 Ω source (the IEC 61000-4-6 coupling impedance) with 3 V RMS at 80 % AM: 7.64 V carrier peak at the AM peak. Above 80 MHz the same injection stands in for the 3 V/m field (Assumption: the field-to-cable coupling is not modelled; the bench test decides). Layout parasitics included (key `sens_cw_para`): terminal TVS 200 pF + 3 nH, Zobel 10 nH, Thiele coil 5 pF, MOSFET source leads 7 nH each, injection lead 20 nH. Audio = square-law detection of the carrier's DC shift, scaled by the service's envelope (key `services_para_full`).

| Carrier / service | Demodulated audio (RMS) | dB re 2.83 V | Against 89 µV |
| --- | --- | --- | --- |
| 0.15 … 30 MHz, AM 80 % 1 kHz | ≤ 0.2 µV | ≤ −141 | pass |
| 100 MHz (FM, constant envelope) | DC shift 0.4 µV only | — | pass |
| LTE 700 | 35 µV | −98.2 | pass, 8.1 dB margin |
| GSM 900 | 34 µV | −98.4 | pass, 8.3 dB margin |
| 5G NR 3.5 GHz | 9.3 µV | −109.7 | pass |
| Wi-Fi 5.5 GHz | ≤ 1.7 µV | ≤ −124.4 | pass |
| 1.7 … 2.6 GHz (GSM / LTE 1800, Wi-Fi, Bluetooth 2.4 GHz) | runs failed (no output; probably memory) | — | open: EMC test |

Results above ≈ 300 MHz are indicative only (lumped model). The bands that did not converge lie between 900 MHz (34 µV) and 3.5 GHz (9 µV); accepted as bounded by them (Nov 14, 2026), confirmed by the EMC test. The audio frequencies of the pulsed services (217 Hz, 500 Hz) are attenuated by A-weighting (≈ −10 dB at 217 Hz, ≈ −3 dB at 500 Hz), which the unweighted figures above do not take: the margin with A-weighting is larger.

**Protection under RF.** The largest DC shift at the output is 0.10 mV (GSM 900), against the DC detector's ±1.5 V threshold (§13.1): no false DC trip. The current limiter was off in these runs; with the limiter on, its LED must stay dark under RF (bench check with the EMC test). The RF reaches the input stage mainly through the feedback network (−66 … −105 dB at the feedback node, key `ac`).

## 14. Stage 4 component ratings (power, voltage, tolerance)

This section checks the rating of every Stage 4 part against the stress it sees, and traces each tolerance to the requirement it protects. Designators are those of the *Stage 4 Connection Table Rev. 0.1* (left channel 1xx; the right channel 2xx is identical; shared parts 3xx). The protection additions (CR-25 and the items under review, DEC-26) are not included. Stresses are simulated with `simulations/stage4/run_stress.py` (SIM; `out/stress/summary.json`): the CR-24 design, bias trimmed to 450 mA at 28 V, parts at 25 °C.

### 14.1 Conditions and rating rules

| Input | Value | Source |
| --- | --- | --- |
| Power-amp rails | 28 V ± 0.5 V → stresses computed at **28.5 V** | REQ: HW-PSU-021 |
| Front-end rails (servo, buffer) | ±17 V ± 2 % → **±17.34 V** | REQ: HW-PSU-013 |
| Air inside the chassis | ≤ **55 °C** (35 °C room + 20 °C rise) | REQ: HW-THM-001; Assumption (§8, §9.4) |
| Largest signal at the output buffer | 2 V RMS × 12 dB boost × −12.2 dB pad, volume at maximum = 1.96 V RMS = **2.8 V peak** | REQ: HW-IN-003, HW-GAIN-001; §5.3 |
| **Normal worst case** | Continuous sine at the 1 % clipping point, 1 kHz, into 4 Ω (20.0 V peak) and 8 Ω (21.2 V peak); 20 kHz at rated 20 W into 4 Ω; idle | REQ-02, REQ-03 (headroom tests, §4.9); SIM |
| **Overload** | Hard clipping, 1 kHz into 4 Ω, 3.0 V peak at the buffer input (above the 2.8 V peak maximum) | SIM |

The Hardware Requirements contain no derating rule. The rules below are therefore an **Assumption** (common industry practice), proposed as a requirement for the next Hardware Requirements revision (pending follow-up, §14.7):

- **D1 Resistors:** average power ≤ 50 % of the rating in the normal worst case; ≤ 100 % in overload; pulses within the part's pulse-load chart.
- **D2 Capacitors:** peak working voltage ≤ 80 % of the rated voltage.
- **D3 Discrete semiconductors:** V\_CE / V\_DS / V\_KA ≤ 80 % of the absolute maximum; power ≤ 50 % of the rating derated to 55 °C air. The output MOSFETs follow the thermal design instead (§8, HW-THM-004); op-amps follow their recommended operating range (HW-OPA-002, HW-PSU-013).

### 14.2 Resistors (D1)

| Ref | Value | Normal worst (W) | Overload (W) | Rating | Use (normal / overload) | Note |
| --- | --- | --- | --- | --- | --- | --- |
| R101, R102 (RC filter) | 22 Ω | 0.0027 | 0.0015 | 0.25 W + pulse (§14.5) | 1 % / 1 % | Power-up pulse is the real stress |
| R103 (Rin) | 1 kΩ | 0.0006 | 0.0041 | 0.25 W | 0.2 % / 1.6 % | Buffer fault at 17.34 V DC: 0.30 W (§14.7) |
| R104 (input filter) | 220 Ω | < 0.0001 | < 0.0001 | 0.25 W | < 1 % | — |
| R105, R106 (diode strings) | 10 kΩ | 0.069 | 0.071 | 0.25 W | 28 % / 28 % | 26.9 V across it (within any 1206 / 0805 limiting voltage) |
| R107 (tail) | 330 Ω | 0.0014 | 0.0010 | 0.25 W | < 1 % | — |
| R108, R109 (R\_E) | 100 Ω | 0.0001 | 0.0002 | 0.25 W | < 1 % | — |
| R110, R111 (mirror) | 470 Ω | 0.0005 | 0.0001 | 0.25 W | < 1 % | — |
| R112 (VAS emitter) | 68 Ω | 0.0028 | 0.0042 | 0.25 W | 1 % / 2 % | — |
| R113 (VAS current source) | 100 Ω | 0.0041 | 0.0029 | 0.25 W | 2 % / 1 % | — |
| R114 (RTP), R115 (Rz) | 2.2 kΩ, 330 Ω | < 0.0001 | < 0.0001 | 0.25 W | < 1 % | — |
| R116 … R119, RV101, RV102 (bias network) | 4.3 kΩ, 910 Ω, 10 kΩ, 3.3 kΩ; trimmers 200 Ω, 10 kΩ | ≤ 0.0019 | ≤ 0.0013 | 0.25 W (trimmers per their datasheet) | < 1 % | R119 ≤ 1.9 mW and RV102 ≤ 0.47 mW over the coarse trimmer's whole travel (§9.4) |
| R120 (R10) | 2.2 kΩ | 0.035 | 0.024 | 0.25 W | 14 % / 9 % | 10 V across it |
| R121, R122 (gate stoppers) | 220 Ω | < 0.0001 | 0.0003 | **1 W** (Rev. 0.5.557; was 0.25 W) | < 1 % | Sized for the gate-clamp fault, ≈ 1 W for seconds (§13.10, §14.7) |
| R123, R124 (source) | 0.33 Ω | **2.45** (4 Ω, 1 % clip); 0.69 (8 Ω); 0.85 (20 kHz, 20 W / 4 Ω); 0.068 (idle) | **4.12** | 5 W (Spec §8) | **49 %** / **82 %** | Within D1. Short-circuit pulses belong to protection item #4 (DEC-26) |
| R125 (Zobel) | 10 Ω | 0.125 (20 kHz, 20 W / 4 Ω); 0.31 (20 kHz at 20 V peak, scaled) | 0.005 | 2 W (Spec §8) | 16 % | Square-wave tests: §14.5 |
| R126 (Thiele) | 4.7 Ω | 0.038 (20 kHz, 20 W / 4 Ω) | 0.002 | 5 W (Spec §8, capacitive-load pulses) | < 1 % | — |
| R127 (Rf) | 1 kΩ | 0.217 (8 Ω, 1 % clip) | 0.323 | ≥ 0.6 W (Spec §8) | **36 %** / 54 % | 21.2 V peak across it |
| R128 (Ri) | 52.3 Ω | 0.011 | 0.017 | 0.25 W | 5 % / 7 % | — |
| R129, R130 (servo 2.2 MΩ), R131 (10 kΩ) | — | ≤ 0.0002 | ≤ 0.0002 | 0.25 W | < 1 % | — |

All resistors meet D1. The only parts near a limit are the source resistors in overload (82 % of 5 W, inside the 100 % overload limit) and Rf in overload (54 %, inside it as well).

### 14.3 Capacitors (D2)

| Ref | Value | Peak voltage | Required (÷ 0.8) | Rating | Use | Note |
| --- | --- | --- | --- | --- | --- | --- |
| C101, C102 (RC filter) | 100 µF electrolytic | 28.3 V (SIM at 28.5 V rails) | ≥ 35.4 V | **50 V**, 105 °C grade | 57 % | 35 V would be 81 %. 105 °C grade: Assumption for life in 55 °C air |
| C103 (input filter) | 2.7 nF C0G | 2.9 V (overload); 17.34 V on a buffer fault | ≥ 21.7 V | 50 V | 35 % | — |
| C104, C105 (two-pole) | 100 pF C0G | 28.5 V (C104: VAS base at −27.2 V to the 0 V junction; C105: ±27.6 V) | ≥ 35.6 V | **100 V** | 29 % | — |
| C106 (Zobel) | 100 nF film | ±21.2 V | ≥ 26.5 V | 100 V (Spec §8) | 21 % | Polypropylene, dV/dt ≥ 20 V/µs (§14.5) |
| C107 (Clead) | 3.3 pF C0G | ±20.1 V | ≥ 25.1 V | **100 V** | 20 % | — |
| C108 (servo low-pass) | 100 nF | 0.04 V; 28.5 V if the output sticks at a rail (fault) | ≥ 35.6 V | **50 V** | 57 % (fault) | Film, low leakage (§14.4) |
| C109 (servo integrator) | 100 nF | 0.87 V; ±17 V when the servo saturates | ≥ 21.7 V | **50 V** | 35 % | Film, low leakage (§14.4) |
| C301, C303 (OPA2141 decoupling) | 100 nF X7R | 17.34 V | ≥ 21.7 V | **50 V** | 35 % | X7R loses capacitance with DC bias; 50 V keeps most of it |
| C302, C304 (OPA2141 decoupling) | 10 µF | 17.34 V | ≥ 21.7 V | **35 V** (50 V if ceramic) | 50 % | — |

### 14.4 Discrete semiconductors (D3)

Power ratings derated to 55 °C air with the datasheet's linear derating (DS): 2N5401 / 2N5551 625 mW − 5 mW/°C × 30 °C = **475 mW**; MMDT5401 / MMDT5551 200 mW to zero at 150 °C → **152 mW**; TTC004B / TTA004B 1.5 W free air to zero at 150 °C → **1.14 W**; BD139 on the heatsink, 12.5 W at T\_C = 25 °C.

| Ref | Part | V max (SIM) | V rating | V use | P max (SIM) | P rating at 55 °C | P use |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q101 (tail) | 2N5401 | 29.7 V | 150 V | 20 % | 55 mW | 475 mW | 12 % |
| Q106 / Q107 (VAS source / cascode) | 2N5401 | 0.7 V / **44.6 V** | 150 V | 30 % | 4 / **155 mW** | 475 mW | 33 % |
| Q104 / Q105 (VAS / cascode) | 2N5551 | 1.7 V / **54.5 V** | 160 V | 34 % | 6 / **142 mW** | 475 mW | 30 % |
| Q102 (input pair, both halves) | DMMT5401 | 29.8 V | 150 V | 20 % | 57 mW (package) | 152 mW | 38 % |
| Q103 (mirror, both halves) | DMMT5551 | 1.4 V | 160 V | 1 % | 2 mW | 152 mW | 1 % |
| Q108 (multiplier) | BD139 | 4.7 V | 80 V | 6 % | 20 mW | heatsink-mounted | < 1 % |
| U101 (flat reference) | TLA431 | V\_KA 6.5 V | 36 V | 18 % | 39 mW, I\_K 6.1 mA (≤ 100 mA) | T\_J = 55 + 0.039 × 218.8 °C/W = **64 °C** (I grade 85 °C) | — |
| Q109 (upper driver) | TTC004B | 46.7 V | 160 V | 29 % | 102 mW | 1.14 W | 9 % |
| Q110 (lower driver) | TTA004B | **55.7 V** | 160 V | 35 % | 97 mW | 1.14 W | 9 % |
| Q111 / Q112 (output) | IRFP240 / IRFP9240 | 49.7 V | 200 V | 25 % | 20.2 W per device (4 Ω, 1 % clip, continuous) | Thermal design §8: 20.7 W worst case, T\_J ≤ 125 °C (HW-THM-004) | — |
| D101 … D106 | 1N4148W | — (forward only) | — | — | I\_F ≈ 2.7 mA | — | — |
| U301 (servo) | OPA2141 | ±17.34 V supply | ±18 V operating, ±20 V absolute | 96 % / 87 % | — | — | — |

Every discrete part meets D3. The OPA2141 runs at 96 % of its recommended supply and 87 % of its absolute maximum. Its rail is the decided ±17 V ± 2 % (HW-PSU-013, "the highest practical value below the ±18 V op-amp rating"), so it is governed by HW-OPA-002 and not by D3. The 1N4148W datasheet is not yet in `docs/datasheets/` (to add).

### 14.5 Pulses and dynamic stresses

- **R101 / R102 at power-up.** Each 22 Ω charges its 100 µF from the rail. With a step (worst case): energy ½ · C · V² = ½ · 100 µF · 28.5² = **41 mJ**, 37 W at the first instant, τ = 2.2 ms. With a linear rail ramp of duration T ≫ τ: E = (C · V)² · R / T = 1.79 × 10⁻⁴ J·s / T, so **8.9 mJ at T = 20 ms** (0.45 W during the ramp) and 3.6 mJ at 50 ms. Either the ±V\_PA soft start is ≥ 20 ms (power-supply stage) or R101 / R102 must take a 41 mJ single pulse in their pulse-load chart (e.g. MELF 0207 or through-hole metal film). Pending: the soft-start time is set in the power-supply stage.
- **Zobel R125 with square waves.** Each edge of a ΔV step dissipates ½ · C · ΔV² in the resistor, so a square wave of ΔV peak-to-peak at frequency f gives P = C · ΔV² · f. For the HW-SYS-008 test level (20 V p-p): 40 µJ × f → **0.4 W at 10 kHz, 0.8 W at 20 kHz** (40 % of 2 W). A full-swing square wave at 100 kHz would give 4 W, above the rating, so the square-wave tests are limited to ≤ 20 kHz (Assumption for the test plan, HW-SYS-008 states no frequency).
- **Zobel C106 dV/dt.** The 10 Ω limits the capacitor current to ΔV / R, so its dV/dt is at most ΔV / (R · C) = 20 V / 1 µs = **20 V/µs**. Polypropylene film rated ≥ 20 V/µs.

### 14.6 Tolerances traced to requirements

| Ref | Tolerance / TC | Why | Requirement |
| --- | --- | --- | --- |
| R123, R124 (0.33 Ω) | **≤ 1 %** | The idle current is set by measuring 297 mV across both source resistors in series (Rev. 0.5.557; 149 mV across one before), so their tolerance is a direct error in the 450 mA setting (≤ 1 % each, ≤ 1 % on the sum). Simulated drift after the trim is 425 … 468 mA (Spec §8.1), leaving 20 mA below and 27 mA above the 405 … 495 mA window: the resistor may take at most 405 / 425 → 4.7 % low side, so 5 % parts would use up the whole margin. 1 % uses 4.5 mA | HW-THM-006 |
| R108, R109 (R\_E) and R110, R111 (mirror) | **0.1 %, ≤ 25 ppm/°C** | The mirror's current imbalance is ΔI / I ≈ ΔV / (V\_T + I · R\_M) = ΔV / (25.7 mV + 470 mV). Round 3 simulated a 2 mV V\_BE mismatch: **0.40 %**. Two 1 % resistors in opposite directions give 2 % × 0.47 V = 9.4 mV: **1.9 %**, 4.7 times what was simulated; 0.1 % gives **0.19 %**. For R\_E (100 Ω at 1 mA), 1 % parts give a 2 mV equivalent (the whole simulated mismatch) and 0.1 % parts 0.2 mV. 0.1 % keeps the input stage inside the mismatch for which the distortion was simulated. Offset is not affected (servo) | HW-DIST-001 … 005 (SIM round 3) |
| R107 (tail, 330 Ω) | **1 %** | Slew rate ∝ tail current = (2 · V\_D − V\_EB) / 330 Ω. Simulated +43 V/µs against the 40 V/µs limit: 7.5 % margin. Diode and V\_EB spread ≈ ±3 %; a 1 % resistor keeps the total ≈ 4 %, a 5 % resistor could reach 8 % | REQ-06 |
| R127, R128 (Rf, Ri) | **1 %** (Ri E96) | Gain 1 + R\_f / R\_i = 20.12, worst case 19.74 … 20.51 (**±1.9 %, ±0.17 dB**); left–right difference ≤ 0.33 dB. No requirement sets a gain tolerance or channel balance (pending follow-up, §14.7) | HW-GAIN-003 |
| R116 … R119 (bias network); RV101, RV102 (trimmers) | **1 %, ≤ 50 ppm/°C**; trimmers cermet **≤ 100 ppm/°C** | The two trimmers absorb the initial tolerance. Drift: at the typical setting R\_b is 3.3 kΩ (50 ppm/°C) + 2.9 kΩ of trimmer (100 ppm/°C), ≈ 73 ppm/°C, so the R\_a/R\_b ratio moves ≤ 123 ppm/°C; over the 20 °C chassis rise that moves V\_flat by 0.62 × 0.25 % × 6.5 V ≈ 10 mV, and V\_T by ≈ 6 mV; with the trim slope of ≈ 0.5 A/V (Spec §8.1: ±140 mA over 0.56 V) that is ≤ **8 mA**, small against ±45 mA | HW-THM-006 |
| C104, C105 (two-pole) | **±5 % C0G** | Stability checked over ±5 % in round 3: phase margin 58.4 … 60.6°, gain margin 24.4 … 28.1 dB | REQ-07, HW-DIST, DEC-27 |
| C103 (input filter) | ±5 % C0G | Corner 222 kHz ± 5 %, above the 100 kHz of REQ-05 | REQ-05 |
| C108, C109 + R129 … R131 (servo) | C **±10 %** film; R 1 % | Low corner f\_L ≈ (R\_f / R\_inj) / (2π · R\_S6 · C\_S2) = 0.1 / (2π · 2.2 MΩ · 100 nF) = 0.0723 Hz (SIM: 0.0725 Hz). Worst case with these tolerances: 0.0723 × 1.02 / (0.99 × 0.90) = **0.083 Hz** ≤ 0.1 Hz | REQ-05 |
| C108, C109 (leakage) | Film (PET or PP) | Output offset ≈ V\_os + leakage × 2.2 MΩ. With 3.5 mV max V\_os and 0.04 mV from I\_b, ≤ 5 mV allows **≤ 0.66 nA** of total leakage at the servo inputs. Film insulation (≥ 30 GΩ, Assumption) leaks ≤ 0.03 nA at 0.87 V. PCB leakage must stay within the same budget (clean board, no flux residue) | REQ-08 |
| C101, C102 | ±20 % | Filter corner 72 Hz → 90 Hz at −20 %: 47 dB instead of 49 dB at 20 kHz (simulated PSRR −76 dB has margin) | HW-PA-001 |
| Other resistors | 1 % (5 % for R101, R102, R125, R126) | No requirement depends on them; 1 % is the standard grade | — |

### 14.7 Pending follow-ups

1. **Derating requirement:** D1–D3 are assumptions. Propose a component-derating requirement in the next Hardware Requirements revision.
2. **Gain tolerance and channel balance:** no requirement exists; 1 % parts give ±0.17 dB per channel and ≤ 0.33 dB between channels.
3. **Soft start of ±V\_PA:** ≥ 20 ms, or pulse-rated R101 / R102 (§14.5); to be set in the power-supply stage.
4. **Square-wave test frequency (HW-SYS-008):** ≤ 20 kHz at full level, to protect the Zobel resistor (§14.5).
5. **Faults for the protection review (DEC-26):** buffer stuck at +17.34 V puts 0.30 W in R103 (above its 0.25 W) and drives the output to a rail (the DC detection disconnects the speakers); **deferred to the front-end stage** (decided Nov 15, 2026), where its risk and remedy are set with the buffer design; an output short is covered by the current limiter and the latched disconnect (§13.9, Rev. 0.5.555).
6. **Hardware Specifications §11 and the Stage 4 Connection Table** carry these ratings; the Specifications are updated in their next revision (not edited in this issue).
7. **Gate stoppers in the gate-clamp fault (Rev. 0.5.557, §13.10):** in an output short without current limiting, R121 / R122 would carry ≈ 80 mA and dissipate ≈ 1.3 W against 0.25 W. Decided (Rev. 0.5.557): **1 W** metal film, non-inductive (2512 or MELF 0207). At the 28.5 V rail the fault is ≈ 66 mA, ≈ 1.0 W, until the converter's over-current shutdown (HW-PSU-022) or the rail fuses (§14.10) act: a fault-only load for seconds, inside the usual short-time overload of film resistors (2.5 × rated for 5 s, IEC 60115-1).

### 14.8 Speaker output connectors (Rev. 0.5.53)

Each channel's speaker output leaves the board through a 2-pole PCB screw terminal block (J101 / J201) and is wired to a pair of 5-way binding posts on the rear panel (Hardware Specifications §2.1, §11). Rating rule, an **Assumption** like D1–D3:

- **D4 Connectors:** continuous RMS current ≤ 50 % of the rated current; peak working voltage ≤ 80 % of the rated voltage (as D2).

| Case | Current | Source |
| --- | --- | --- |
| Rated output, 20 W into 4 Ω | √(20 / 4) = 2.24 A RMS, 3.16 A peak | REQ-03 |
| Continuous sine at the 1 % clipping point into 4 Ω (largest continuous current) | 20.0 V / 4 Ω = 5.0 A peak, **3.54 A RMS** | §14.1 |
| Same into 8 Ω | 21.2 V / 8 Ω = 2.65 A peak, 1.87 A RMS | §14.1 |
| DC fault, a rail at 28.5 V into 4 Ω, until the speaker protection opens | 28.5 / 4 = 7.1 A for ≤ 20 ms (≈ 12 ms for a full-rail fault) | HW-PROT-002, Spec §8.2 |
| Output short | Set by the current limiter and the latched disconnect (CR-27, §13.9) | Done (Rev. 0.5.555) |

- **Current:** 3.54 A RMS / 0.5 = **≥ 7.1 A → 10 A** (next common catalogue rating). Contact heating follows the RMS current; the 7.1 A DC fault lasts ≤ 20 ms and does not set the rating.
- **Voltage:** the largest voltage at the terminal is a rail stuck at 28.5 V: 28.5 / 0.8 = **≥ 36 V**. This is below 60 V DC (safety extra-low voltage), so touch-proof terminals are not required; insulated posts are used because the − terminal is PGND and must not touch a metal panel (§2.3 star ground).
- **Wiring, board to panel:** 1.5 mm² copper ≈ 12.1 mΩ/m (Assumption, IEC 60228 class 5 conductor); 0.2 m each way → **≈ 4.8 mΩ**, plus a few mΩ of screw contacts. Against 4 Ω that is ≈ 0.1 % (0.01 dB), and smaller than the speaker-protection switch in series (Spec §8.2), so it has no audible effect. 1.5 mm² carries 3.54 A RMS with a large margin.

### 14.9 Output clamp diodes (Rev. 0.5.556)

D116 (`OUT_x` → `+VPA`) and D117 (`-VPA` → `OUT_x`) per channel, XINNUO MURS320 (DS: version 02 of the MURS320–MURS360 series).

- **Without them:** a current forced out of the output beyond a rail returns through a MOSFET's body diode and its 0.33 Ω source resistor. IRFP240: V\_SD ≤ 2.0 V at 20 A, t\_rr ≤ 610 ns; IRFP9240: V\_SD ≤ **5.0 V** at 12 A, t\_rr ≤ 300 ns (DS). At 9 A (a 4 Ω speaker's peak current, rounded up): ≈ 1.5 V + 3.0 V ≈ 4.5 V past +V\_PA, ≈ 4 V + 3.0 V ≈ 7 V past −V\_PA (body-diode voltages read from DS-curve Fig. 7), i.e. down to ≈ −35.5 V at 28.5 V rails: the speaker-side TVSs (D108, D109; V\_BR ≥ 33.3 V) would conduct.
- **With them:** V\_F ≤ 0.95 V at 3 A (DS), ≈ 1.1 V at 9 A (DS-curve, Fig. 2): the output stays within ≈ rail + 1.1 V, below the TVSs' breakdown; the body diodes and source resistors carry little of the current.
- **Ratings (D3):** reverse voltage ≤ 2 × 28.5 V = 57 V on 200 V (29 %); a 9 A pulse against I\_FSM = 110 A (8.3 ms half-sine); average current zero in use. Leakage at 57 V (28 % of V\_RRM): ≈ 0.1 µA at 25 °C, a few µA at 100 °C (DS-curve, Fig. 4), from both rails in opposite directions: negligible against the output stage, and the DC servo removes any residue. Capacitance 25 pF typical (DS) from the output to each rail, against the 2.2 µF the amplifier is designed to drive. t\_rr ≤ 35 ns (DS).
- **When they conduct:** practically never in normal use — at clipping the output stays ≈ 7 V inside the rails and a reactive load's reverse current flows through the channel of the MOSFET that is driven on; the switch-off kick of the speaker happens on the speaker side, where D108 clamps it (§13.5). They cover the unusual events: a speaker's stored energy at a fault, a cone driven mechanically, an external voltage on the output.
- **Package:** SMC (DO-214AB), larger than the SMA / SMB first asked; the same type is offered in SMB by other makers if space is short (check at layout).

### 14.10 Rail fuses (CR-30; Rev. 0.5.557)

F301 (+V\_PA) and F302 (−V\_PA): 5 × 20 mm time-lag T 12.5 A, one per rail, shared by both channels. Part not selected; a typical inexpensive IEC 60127-2 time-lag fuse is assumed (Assumption: at 2.75 × I\_N it opens in ≈ 0.4–10 s, at 4 × I\_N in ≈ 0.15–3 s, at 10 × I\_N in ≈ 20–150 ms; cold resistance ≈ 5–10 mΩ; melting I²t ≫ 10 A²s).

| Rail current (both channels, Power Budget §6) | Value | Against T 12.5 A |
| --- | --- | --- |
| Idle | 0.93 A | — |
| 20 W into 4 Ω, both channels | 2.13 A average | — |
| Continuous sine at clipping, 4 Ω, both channels | 3.26 A average, ≈ 4–5 A RMS | ≤ 40 % of I\_N: never opens |
| Music peaks (HW-PSU-001) | 10 A for ≥ 10 ms: I²t ≈ 1 A²s | far below the melting I²t |
| Unlimited output short (failed limiter, §13.9) | ≈ 50 A peaks per conducting device, ≈ 20–25 A average on the rail | ≈ 2–4 × I\_N: opens in ≈ 0.15 s … minutes |

The fuses are therefore slow for a short: the main protection is the converter's latched over-current shutdown (HW-PSU-022), which must act above the 10 A × 10 ms peaks and before the fuse; the fuses remain the last resort if it fails. Voltage drop: ≈ 10 A × 10 mΩ = 0.1 V at a music peak. DC rating ≥ 32 V DC (rail 28.5 V); breaking capacity to be confirmed against the rail capacitors' short-circuit current in the power-supply stage.

### 14.11 Local supply and bias-string decoupling (Rev. 0.5.559)

**Rail decoupling, per channel and rail (C115 / C116 1000 µF electrolytic, C117 / C118 100 nF X7R).**

- **Need.** ±V\_PA comes by cable from the power-supply PCB: L ≈ 0.5–1 µH for the conductor pair (Assumption). The fastest current change at full swing into 4 Ω at 20 kHz is dI/dt = 2π · 20 kHz · 5 A ≈ 0.63 A/µs, so without local capacitance the cable alone would drop L · dI/dt ≈ 0.3–0.6 V at the output stage, on top of HW-PSU-001's ≤ 1 V droop budget and with the MOSFET drains on an inductive supply.
- **With 1000 µF, ESR ≈ 20–30 mΩ** (low-ESR 105 °C class, Assumption until a part is selected): a 5 A step drops ≈ 0.1–0.15 V at the capacitor; impedance 8 mΩ at 20 kHz. The low-frequency part of the current still comes from the power-supply bulk capacitance (1000 µF is 8 Ω at 20 Hz).
- **Resonance with the cable:** f = 1 / (2π √(L C)) ≈ 5 kHz (1 µH) … 7 kHz (0.5 µH); characteristic impedance √(L / C) ≈ 22–32 mΩ, against ≈ 20–30 mΩ ESR plus ≈ 10–20 mΩ cable resistance: Q ≈ 0.5–1, damped (estimate). To be checked with the power-supply output filter (Hardware Specifications §9.3).
- **Ripple current:** the rail current is a half-wave per rail: ≈ 5 A peak, ≈ 1.6 A RMS per channel at 20 W into 4 Ω; the share in the local capacitor depends on the cable impedance; ≥ 2 A RMS rating at 100 kHz covers it (Assumption, bench check).
- **Ratings (D2):** 28.5 V on 50 V = 57 % (electrolytics); 100 V X7R at 28.5 V = 29 % (its DC-bias loss leaves ≥ ≈ 40 nF, enough for an HF bypass).
- **Side effects:** power-up charge 2 × 1000 µF per rail through the fuses within the ≥ 20 ms soft start: ≈ 2 mF × 28 V / 20 ms ≈ 2.8 A average, far below the T 12.5 A fuses; bias-fault energy (§13.11): + ≈ 0.8 J per rail, negligible.

**Bias-string decoupling, per channel (C119 / C121 10 µF X7R, C120 / C122 100 nF C0G).**

- The upper string carries ≈ (28 − 3 × 0.65) V / 10 kΩ ≈ 2.6 mA: each 1N4148W has r\_d ≈ 26 mV / 2.6 mA ≈ 10 Ω, so `PNP_BASE_x` sees ≈ 20 Ω to `+VPA_F_x` (two diodes) and `NPN_CASC_x` ≈ 30 Ω to `-VPA_F_x` (three diodes).
- Corner with 10 µF: 1 / (2π · 20 Ω · 10 µF) ≈ 0.8 kHz (upper), ≈ 0.5 kHz (lower): ≈ 40 dB less disturbance at 100 kHz (SMPS switching) on the bases of the tail source (Q101), the VAS active load (Q106) and the VAS cascode (Q105). The diodes' own noise is ≈ 0.3 nV/√Hz each (shot noise × r\_d) and R105's current noise gives ≈ 26 pV/√Hz: negligible already; the capacitors are for external disturbances.
- The 100 nF C0G in parallel keeps the bypass low-impedance into the RF range (X7R 10 µF self-resonates near 1–2 MHz, Assumption).
- **Ratings (D2):** ≈ 1.3 V (upper) and ≈ 2 V (lower) across them, against 25 V / 50 V; no DC-bias loss worth counting. Power-up: the 2.6 mA string current charges 10 µF to 1.3–2 V in ≈ 5–8 ms, inside the ≥ 20 ms soft start; the current sources ramp up with it.
- **Not simulated** (the rounds used ideal rails and no string capacitors); a small change to `stage4.py` would add both, if a check is wanted.

## 15. Graphic EQ cascade (HW-EQ-010 … 018, HW-GAIN-001; CR-38, Rev. 0.725, completed Rev. 0.74)

Hardware Specifications §4.4. Ten single-band stages per channel in series; SIM figures from `simulations/frontend/run_geq_cas.py`, final round (Rev. 0.74): Q 1.0, the §15.2 values, OPA1612 summing, OPA1642 band-pass as a behavioural model, 10 pF, slider 20 kΩ, DC pilot on, C\_W 10 µF (`out/stages/geq_final_cw10`; C\_W 22 µF in `out/stages/geq_final_cw22`). **Rev. 0.81:** that round included the DC pilot and C\_W, both since removed; see Specifications §4.4 for what changes (not re-simulated). The Rev. 0.725 figures (slider 22 kΩ, ideal capacitor values, `out/stages/geq_cas3`, `out/stages/geq_pilot`) are superseded.

### 15.1 Stage relations and range

- Summing amplifier: y = −(x · R\_F / R\_IN + b · R\_F / R\_B), R\_IN = R\_F = 10 kΩ, R\_B = 13.3 kΩ → **k = R\_F / R\_B = 0.752**.
- Slider from x (a = 0) to y (a = 1), unloaded wiper: w = (1 − a) · x + a · y. Band-pass at its centre: b = −w.
- Full boost (a = 1, w = y): y = −x + k · y → |y / x| = 1 / (1 − k) = 1 / 0.248 = 4.03 = **+12.1 dB**. Full cut (a = 0, w = x): |y / x| = 1 − k = **−12.1 dB**: exact mirror (HW-EQ-018). Centre (a = 0.5, y = −x at every frequency once the band is silent): w = (x + y) / 2 = 0 → b = 0, the band has no effect.
- SIM: +11.71 … +12.11 / −11.92 … −12.33 dB (the −0.10 dB of R\_iso = 47 Ω into the 3.98 kΩ load is included in every figure; the spread comes from the E24 / E96 values); mirror 0.33–0.44 dB, of which 0.2 dB is that level counted twice.
- Polarity: ten inverting stages → non-inverting overall.

### 15.2 Band-pass filter and values (decision 8, adopted Rev. 0.74)

Multiple-feedback band-pass with C1 = C2 = C (R1 input, R2 to ground, R3 feedback):

f₀ = 1 / (2π · C) · √((R1 + R2) / (R1 · R2 · R3))  Q = ½ · √(R3 · (R1 + R2) / (R1 · R2))  gain at f₀ = −R3 / (2 · R1)

With **R2 = R1 and R3 = 2 · R1**: f₀ = 1 / (2π · R1 · C), Q = 1, gain −1. C is taken from E24 (±2 %, HW-EQ-015; film ≥ 20 nF, C0G below), R1 from E96 near 1 / (2π · f₀ · C); f₀ below uses the nominal values:

| Band | C | R1 = R2 | R3 | f₀ | Error | Q / gain |
| --- | --- | --- | --- | --- | --- | --- |
| 31.5 Hz | 220 nF film | 23.2 kΩ | 46.4 kΩ | 31.18 Hz | −1.0 % | 1.000 / 1.000 |
| 63 Hz | 110 nF film | 23.2 kΩ | 46.4 kΩ | 62.36 Hz | −1.0 % | 1.000 / 1.000 |
| 125 Hz | 56 nF film | 22.6 kΩ | 45.3 kΩ | 125.6 Hz | +0.5 % | 1.001 / 1.002 |
| 250 Hz | 30 nF film | 21.0 kΩ | 42.2 kΩ | 252.0 Hz | +0.8 % | 1.002 / 1.005 |
| 500 Hz | 15 nF C0G | 21.0 kΩ | 42.2 kΩ | 504.1 Hz | +0.8 % | 1.002 / 1.005 |
| 1 kHz | 7.5 nF C0G | 21.0 kΩ | 42.2 kΩ | 1008 Hz | +0.8 % | 1.002 / 1.005 |
| 2 kHz | 3.6 nF C0G | 22.1 kΩ | 44.2 kΩ | 2000 Hz | 0.0 % | 1.000 / 1.000 |
| 4 kHz | 1.8 nF C0G | 22.1 kΩ | 44.2 kΩ | 4001 Hz | 0.0 % | 1.000 / 1.000 |
| 8 kHz | 910 pF C0G | 22.1 kΩ | 44.2 kΩ | 7914 Hz | −1.1 % | 1.000 / 1.000 |
| 16 kHz | 470 pF C0G | 21.0 kΩ | 42.2 kΩ | 16.09 kHz | +0.5 % | 1.002 / 1.005 |

With C at ±2 % (f₀ ∝ 1 / C) the worst centre error is ≈ −3.1 % / +2.8 % (−1.1 % − 2 %, +0.8 % + 2 %), inside ±5 % (HW-EQ-017); the slider and the summing node shift the centres a little more (SIM with these values: ≤ 1.37 %, at 8 kHz, whose nominal error is −1.1 %).

### 15.3 Slider sensing, output DC and headroom (HW-EQ-014; Rev. 0.81, CR-39)

- **Sense slider:** Bourns PTA6043-2010DPB103, 10 kΩ linear, a divider from SGND to `+3V3_SNS` (≈ 3.3 V, Specifications §10.2), moved by the same knob cap as the band's audio slider. Wiper voltage v = a · V\_SNS (a = 0 … 1 along the travel). The ADC uses the same node as VREF+, so the code is a · 4096, whatever the exact supply voltage and the ±20 % track tolerance (DS): **≈ 41 codes per 1 % of travel**; the ADC's total unadjusted error (±6.5 LSB, DS13564 Table 65) is ≈ 0.16 % of travel. Wiper source ≤ 10 kΩ / 4 = **2.5 kΩ** (plus its RC resistor), below the ADC's 50 kΩ limit. Load: 3.3 V / 10 kΩ = 0.33 mA per slider, **3.3 mA for the ten**.
- **Knob-cap play:** any play between the two levers appears as a position offset of the sense reading. Assumption: ≤ 0.5 mm of the 60 mm travel ≈ 0.8 % of travel; near the centre the band changes by ≈ 15 dB per unit of travel (SIM: +3 dB at a = 0.695), so ≈ 0.12 dB on the displayed curve. Bench check with the real cap.
- **DC of a stage:** the MFB band-pass has no DC gain (b\_DC = 0), so y\_DC = −x\_DC whatever the slider.
- **Output DC (worst case, Rev. 0.81 without the pilot).** DS maxima at 25 °C, all adding with the same sign, drift not included: OPA1612 V\_os ≤ 0.5 mV, I\_b ≤ 300 nA; OPA1642 V\_os ≤ 3.5 mV, I\_b ≤ 20 pA; non-inverting inputs grounded directly; R\_IN, R\_F, R\_B 0.1 %.
  - Band-pass op-amp at DC: C1 and C2 are open, so node m is cut off from the op-amp and the op-amp is a follower of its own offset through R3: b\_DC ≤ 3.5 mV, reaching the stage output as × R\_F / R\_B = 0.752 → **2.63 mV**.
  - Summing op-amp: noise gain 1 + R\_F / (R\_IN ∥ R\_B) = 2.75 → 1.38 mV from V\_os; I\_b · R\_F = **3.0 mV**.
  - Per stage ≤ **7.01 mV**; each stage passes the DC before it with gain −1, so ten stages add to ≤ **70.1 mV**; the preamp's ≤ 5 / 12 mV (HW-FE-004, §5.5) passes with gain +1.
  - **Total at the EQ output ≤ 75 mV (RCA, DAC) / ≤ 82 mV (jack)**; after the pad (÷ 4, §5.3) ≤ 21 mV; with the output buffer's own offset (Assumption, OPA1612 follower: 0.5 mV + 300 nA · ≤ 12.5 kΩ ≈ 4.3 mV) **≈ 25 mV at the Stage 4 input**, inside HW-PA-005 (±50 mV). Typical values ≈ 3 mV.
  - Across each audio slider track the DC difference is that of one stage plus what came before (tens of mV worst case); the wiper carries ≤ w\_DC / (R1 + R2) ≈ 82 mV / 42 kΩ ≈ 2 µA into the band-pass input, a few nA typical.
- **Headroom:** the largest internal audio peak is 11.26 V (§5.1): 20 · log₁₀(16.4 V / 11.26 V) = **3.3 dB** ≥ 2.5 dB (HW-GAIN-001); the EQ output carries no DC. SIM node level (final round, with the 0.5 V pilot DC still present): ≥ 2.73 dB inside the clause, so conservative now.
- **Superseded (Rev. 0.725 … 0.802):** the DC-pilot sensing (60.4 kΩ from the REF3030 into the first and last summing nodes, ±0.497 V on the slider tracks, wiper read through 1 MΩ into a 1 MΩ / 1 µF sense node, 10 µF wiper capacitors, pilot residual ≤ 9.9 mV, per-unit offset calibration) is removed (Specifications Rev. 0.81 §4.4); its derivations stay in the git history.

### 15.4 Stacking, noise and stability (SIM)

- Two adjacent bands at the same setting, between their centres: ±3 dB settings ≤ 0.67 dB; ±6 dB ≤ 1.13 dB; full travel +1.6 / −3.8 dB (HW-EQ-016 known non-compliance above ±3 dB). Half-gain Q at ±3 dB against ±12 dB (31.5 Hz, 1 kHz, 16 kHz): boost 1.47 … 1.50 / 1.99 … 2.06, change −26 … −28 %; cut 1.34 … 1.37 / 1.95 … 1.97, −30 … −32 % (HW-EQ-012 known non-compliance).
- All ten at full boost: +15.8 dB; five (250 Hz–4 kHz) +15.7 dB (outside the HW-GAIN-001 clause; the bands add in dB, the skirts of neighbours lift each centre).
- Noise (flat, pilot on): 12.43 µV(A); one band at full boost 13.80 µV(A) (all ten at full boost 40.3, outside the clause). With OPA1612 band-pass op-amps it was 19.74 µV(A) (Rev. 0.725: 62 % of the power from their current noise, 1.7 pA/√Hz into ≈ 44 kΩ). Budget 16.8 µV(A) (§6).
- Phase margin with 10 pF across each 10 kΩ feedback resistor: ≥ 60.2° (last stage, 47 Ω + 100 pF load, all-ten cut), ≈ 85° (other summing amps), 90° (band-pass, simplified model); without it −5.6° (last stage, Rev. 0.725).

### 15.5 Graphic-EQ supply branch filter (Specifications §2.4, Rev. 0.742)

Per rail: ferrite bead (≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω) from the ±17 V rail, then 47 µF 35 V low-ESR aluminium electrolytic, then the 20 op-amp packages, each with 100 nF + 10 µF X7R per rail.

- **Load:** 10 × OPA1612 dual (2 × 3.6 mA typ, 4.5 mA max, DS) + 10 × OPA1642 dual (2 × 1.8 mA typ, 2.3 mA max, DS) = **108 mA typ / 136 mA max** quiescent per rail, plus the signal current. Drop: 136 mA × 0.1 Ω = **14 mV**.
- **Resonance:** the bead behaves as an inductor at audio frequencies (Assumption: ≈ 1 µH, part not chosen). Downstream capacitance ≈ 20 × 10 µF + 47 µF ≈ 247 µF (X7R at 17 V keeps perhaps 60–70 % of 10 µF; Assumption): f\_r = 1 / (2π · √(1 µH · 247 µF)) ≈ **10 kHz** (≈ 12 kHz with the derated ceramics); characteristic impedance Z₀ = √(L / C) ≈ 0.064 Ω.
- **Damping:** the bead's R\_DC (≤ 0.1 Ω) and the electrolytic's ESR (≈ 0.1–0.5 Ω, Assumption) give Q ≈ Z₀ / R ≲ 1, and a peak impedance ≈ Z₀² / R\_DC ≈ 0.04–0.1 Ω. The electrolytic is too small (47 µF < 247 µF) to be an optimal damping branch; it is not needed for that here, because the peak is already below 0.1 Ω.
- **Effect:** a 1 mA signal-current change against 0.1 Ω is 0.1 mV on the rail; with the op-amps' supply rejection (OPA1612 ≤ 1 µV/V, ≥ 120 dB; OPA1642 ≤ 2 µV/V, DS) it reaches the signal as < 1 nV, negligible against the 12.4 µV(A) EQ noise. Upstream LDO noise near 10 kHz is passed with a gain ≈ Q ≲ 1 and also rejected by the op-amps. A simulation of the branch is optional (not run).

## 16. Parametric EQ cascade (HW-PEQ-001 … 010, HW-GAIN-001, HW-EQ-105; CR-36, Rev. 0.78)

Hardware Specifications §4.5. Five single-band stages per channel in series (Bass → Lows → Mid → High → Higher) and one re-inverter. SIM figures from `simulations/frontend/run_peq_c.py`, final values (`out/stages/peq_final2`; loop margins `run_peq_loop.py`, `out/stages/peq_loop_final2`): OPA1612 stage summers and re-inverter (TI model), OPA1642 SVF summers and integrators (behavioural model: the TI OPA164x model does not converge in the cascade), 100 MΩ across each integrator capacitor, load 3.98 kΩ ∥ 100 pF.

### 16.1 Stage relations and polarity

- Each stage is the reciprocal stage of §15.1: y = −(x · R\_F / R\_IN + b · R\_F / R\_B), R\_IN = R\_F = 10 kΩ, R\_B = 13.3 kΩ → k = 0.752; gain pot (10 kΩ) from x (cut end) to y (boost end), wiper w into the SVF, whose band-pass output gives b = −w at f₀ (§16.2). Full boost 1 / (1 − k) = **+12.1 dB**, full cut **−12.1 dB**, exact mirror; at the centre w = (x + y) / 2 = 0 and the band is silent (HW-PEQ-007, 008).
- The stages are in series, so their responses multiply and their dB add exactly (HW-PEQ-009, ideal).
- Five inverting stages invert; the re-inverter (10 kΩ / 10 kΩ) makes the EQ non-inverting (HW-EQ-105). SIM: −0.28° at 1 kHz.
- R\_iso = 47 Ω into the 3.98 kΩ load: 20 · log₁₀(3.98 / 4.027) = **−0.10 dB** fixed (SIM flat 0.13 dB; mirror 0.21–0.29 dB includes this level twice).

### 16.2 State-variable filter

Summer A1 (OPA1642): + input q, R5 from its own output hp and R4 from lp to its − input, R5 = R4 → **hp = 2 · q − lp**. Integrators A2, A3 (OPA1642): **bp = −hp / (s · τ₁)**, **lp = −bp / (s · τ₂)**, τ₁ = R\_eq · C1, τ₂ = R\_eq · C2 (R\_eq from the frequency network, §16.3). Q network: R\_d from w and R\_d from bp to node m (Thevenin (w + bp) / 2 behind R\_d / 2), Q pot from m to its wiper q (P\_q · t\_q) and on to R\_bq (P\_q · (1 − t\_q) + R\_bq to ground), R\_Lq from q to ground; the + input draws no current, so

γ = Z\_q / (R\_d / 2 + P\_q · t\_q + Z\_q), Z\_q = R\_Lq ∥ (P\_q · (1 − t\_q) + R\_bq), q = γ · (w + bp) / 2.

Solving: **bp / w = −γ · s · τ₂ / (s² · τ₁ · τ₂ + γ · s · τ₂ + 1)**, so

- **f₀ = 1 / (2π · R\_eq · √(C1 · C2))** (both integrators use the same law, two gangs of the frequency pot);
- **filter Q = √(C1 / C2) / γ**: the Q pot changes γ only, so f₀ does not move;
- **at f₀, bp = −w for any γ**: the band-pass peak is ×1 at every Q (the input weight equals the damping weight, both R\_d), which the stage relations of §16.1 need.

The response curve's Q at ±12 dB (f₀ over the half-gain bandwidth, HW-PEQ-006) is ≈ 2 × the filter Q in the reciprocal stage (SIM, below).

**DC without a leak resistor (Rev. 0.781).** At DC both integrators must have zero input current, so hp = 0 (integrator A2) and bp = 0 (A3); then hp = 2 · q − lp gives **lp = 2 · q = γ · w** (w and bp through the equal R\_d): the loop itself defines every node. The 100 MΩ of the simulations was for the solver only; not fitted.

**Output DC (Rev. 0.781, worst case, DS maxima at 25 °C adding, drift not included; as §15.3).** With no current in R\_i, each integrator's input divider node sits at the op-amp's own V\_os, so bp\_DC = V\_os,A3 / D and hp\_DC = V\_os,A2 / D, D = (P\_f · t\_f + R\_bf) / (P\_f + R\_bf) = 0.108 (t\_f = 0, lowest frequency) … 1 (t\_f = 1). Worst case bp\_DC ≤ 3.5 mV / 0.108 = **32 mV** (OPA1642 V\_os ≤ 3.5 mV, DS), reaching the stage output through R\_B as × 0.752 = 24.3 mV; the stage summer adds 2.75 × 0.5 mV + 300 nA × 10 kΩ = 4.4 mV (OPA1612, DS): **≤ 28.7 mV per stage**. Five stages 143 mV, the re-inverter 2 × 0.5 mV + 3.0 mV = 4.0 mV, the preamp's ≤ 5 / 12 mV (HW-FE-004) passed with gain +1: **≤ 152 mV (RCA, DAC) / 159 mV (jack) at the EQ output**; after the pad (÷ 4) ≤ 40 mV, with the output buffer's ≈ 4.3 mV (Assumption, §15.3) **≈ 44 mV at the Stage 4 input: inside HW-PA-005 (±50 mV) with ≈ 12 % margin**, about twice the graphic EQ's 27 mV (there C\_W blocks the band-pass input). Typical values (OPA1642 1 mV, OPA1612 0.1 mV / 60 nA, random signs): ≈ 7 mV per stage at t\_f = 0, ≈ 16 mV over the cascade. The leak resistor would not change this (with 100 MΩ the integrators' DC gain is still 1 400 … 18 000). The same DC appears across the gain-pot track (x\_DC ≠ y\_DC) and drives a small DC current through its wiper into R\_d: ≲ (w − bp) / (2 · R\_d) ≈ 0.15 V / 8.2 kΩ ≈ 18 µA worst case, a few µA typical (wiper noise when the pot turns: bench).

### 16.3 Frequency network and law

Each gang of the PTD905 (P\_f = 20 kΩ linear) is a divider from hp (resp. bp) with R\_bf = 2.43 kΩ at its bottom; its wiper feeds the integrator through R\_i = 5.62 kΩ to the virtual ground. With R\_top = P\_f · (1 − t\_f) and Z\_bot = (P\_f · t\_f + R\_bf) ∥ R\_i: **R\_eq = R\_i · (R\_top + Z\_bot) / Z\_bot**.

- t\_f = 1: R\_eq = R\_i = 5.62 kΩ; t\_f = 0: Z\_bot = 2.43 ∥ 5.62 = 1.70 kΩ, R\_eq = 5.62 · 21.70 / 1.70 = **71.9 kΩ**: a **12.8 : 1** range for every band (HW-PEQ-001 asks 10 : 1).
- t\_f = 0.25 / 0.5 / 0.75: R\_eq = 32.0 / 20.1 / 12.2 kΩ. At 50 % the frequency is at the geometric middle of the range within 0.2 % (the R\_i load on the linear track bends the law toward even octaves, decision 4b).

| Band | C2 / C1 | √(C1 · C2) | f₀ at t\_f 0 / 0.5 / 1 | SIM range |
| --- | --- | --- | --- | --- |
| Bass | 620 nF / 27 nF | 129.4 nF | 17.1 / 61.1 / 219 Hz | 17.1–219 Hz |
| Lows | 200 nF / 9.1 nF | 42.7 nF | 51.9 / 185 / 664 Hz | 51.9–664 Hz |
| Mid | 62 nF / 2.7 nF | 12.9 nF | 171 / 611 / 2189 Hz | 171–2186 Hz |
| High | 20 nF / 910 pF | 4.27 nF | 519 / 1852 / 6638 Hz | 518–6615 Hz |
| Higher | 6.2 nF / 270 pF | 1.29 nF | 1.71 / 6.11 / 21.9 kHz | 1.70–21.6 kHz |

- Gang mismatch: f₀ ∝ 1 / √(R\_eq1 · R\_eq2), so one gang +5 % moves f₀ by ≈ −2.5 % (SIM −2.6 %, HW-PEQ-010 ±5 %); the ±20 % absolute track tolerance (Assumption, PTD90 class) moves both ends together and the ranges keep their 10 : 1 cover (SIM with the pot at ×0.9 / ×1.1).

### 16.4 Q network (Rev. 0.78 values) and its load on the gain pot

P\_q = 50 kΩ, R\_d = 4.12 kΩ, R\_bq = 7.87 kΩ, R\_Lq = 13.3 kΩ (×0.5 of Rev. 0.75; R\_d scales with the pot so the law stays the same). √(C1 / C2) = 0.209 (Bass, Mid, Higher) / 0.213 (Lows, High).

| t\_q | Z\_q | γ | Filter Q | ≈ 2 × filter Q | Load on the wiper |
| --- | --- | --- | --- | --- | --- |
| 0 | 10.8 kΩ | 0.840 | 0.248 | 0.50 | 7.1 kΩ |
| 0.25 | 10.3 kΩ | 0.414 | 0.504 | 1.01 | 7.6 kΩ |
| 0.5 | 9.47 kΩ | 0.259 | 0.805 | 1.61 | 7.8 kΩ |
| 0.75 | 8.05 kΩ | 0.169 | 1.235 | 2.47 | 7.9 kΩ |
| 1 | 4.94 kΩ | 0.0867 | 2.41 | 4.81 | 8.0 kΩ |

- SIM curve Q 0.50 … 4.97; with the Q pot at ×0.9 / ×1.1 the top end is 4.42–5.41 (HW-PEQ-006: ends within ±10 %, marginal at the top).
- **Wiper load:** the network presents R\_d + R\_d ∥ (P\_q · t\_q + Z\_q) ≈ 7.1–8.0 kΩ to the gain-pot wiper (bp is an op-amp output). Against the 10 kΩ pot (up to 2.5 kΩ source at mid-travel) this bends the gain law toward the ends of the travel: SIM (Mid, t\_q 0.5) −12.2 / −3.2 / −0.1 / +3.0 / +5.6 / +7.9 / +12.0 dB at 0 / 25 / 50 / 75 / 87.5 / 93.75 / 100 %. With the ×0.2 network (≈ 3 kΩ load) +1.8 dB at 75 %; with the Rev. 0.75 ×1 network +3.9 dB (ideal).
- **Tolerances (Rev. 0.781).** With R\_d1 ≠ R\_d2, q = γ · (w · R\_d2 + bp · R\_d1) / (R\_d1 + R\_d2) and the band-pass peak becomes bp = −(R\_d2 / R\_d1) · w = −(1 + ε) · w. In §16.1: full boost 1 / (1 − k · (1 + ε)), full cut 1 − k · (1 + ε): the cut is still the inverse of the boost (mirror exact) and the centre stays silent (w = 0 there); only the range moves, +0.27 dB per 1 % of ε. 0.1 % parts (ε ≤ 0.2 %): ≤ 0.05 dB; 1 % parts would give up to 0.54 dB per band and the same between L and R (HW-PEQ-010: 1 dB). R4 ≠ R5 (ρ = R5 / R4): hp = (1 + ρ) · q − ρ · lp, so f₀ ∝ √ρ and the band-pass peak is unchanged; 0.1 % gives ≤ 0.1 % of f₀. R\_bq and R\_Lq only scale γ (the Q law) by ≲ 1 % with 1 % parts, small against the ±20 % track of the Q pot itself (Assumption, PTD90 class).
- Noise: the network's thermal noise scales with √R, so ×0.5 lowers its voltage noise by 3 dB, and the OPA1642's negligible current noise makes the summer's + input insensitive to the source impedance.

### 16.5 Dynamic-range scaling and headroom

- From §16.2: lp → γ · w well below f₀, hp → γ · w well above f₀, and at f₀ |hp| = |lp| = √(C1 / C2) · |w| ≈ 0.21 · |w|; the resonant peak of lp and hp for filter Q > 0.707 is ≈ γ · Q · |w| = √(C1 / C2) · |w|. Every SVF node therefore stays ≤ max(γ, 0.21) · |w| ≤ **0.84 · |w|** (γ largest at the minimum Q), and the band-pass output is ≤ |w|. Without the C1 ≈ C2 / 23 ratio (C1 = C2) lp and hp would reach |w| / filter Q, ×4 at Q 0.25 (front-end round 1: up to 21 dB over).
- Stage outputs: 2.83 V peak + 12 dB running total = 11.3 V peak against ≈ 15.5 V OPA1612 swing on ±17 V: 20 · log₁₀(15.5 / 11.3) = 2.7 dB. SIM: **≥ 2.67 dB** at every op-amp output for running totals ≤ +12 dB (HW-GAIN-001); SVF summer + inputs (q) ≥ 21.1 dB below the OPA1642's +13.5 V common-mode limit.

### 16.6 Compensation

- Stage summer A0: noise gain 1 + R\_F / (R\_IN ∥ R\_B) = 2.75 (as §15.3); C\_F = 10 pF across R\_F = 10 kΩ puts the feedback zero at 1 / (2π · 10 kΩ · 10 pF) = **1.59 MHz**. SIM phase margin 9.6° → **84.7°** (22 pF: 86.5°, more HF loss).
- Re-inverter: 10 kΩ / 10 kΩ, noise gain 2; C\_FO = 22 pF across R\_FO: closed-loop pole at 1 / (2π · 10 kΩ · 22 pF) = **723 kHz** (−0.003 dB at 20 kHz); R\_iso 47 Ω isolates the 100 pF load from the loop. SIM: without them −14.6° (oscillation at 7.66 MHz, 1.36 V p-p in the TI model); with them 85.8° (no load), **63.7° (100 pF)**, 71.3° (1 nF).

### 16.7 Noise and op-amps (SIM)

- Op-amps per channel: 5 stage summers + 1 re-inverter OPA1612, 5 SVF summers + 10 integrators OPA1642: 21; stereo **42** (HW-PEQ-005), 6 + 15 duals (one dual per function and band, L and R).
- Flat noise with the Rev. 0.75 values 22.0 µV(A): integrator op-amps 33 % of the noise power, SVF resistors 26 %, Q network 25 %, summing resistors 7 %, A0 4 %, A1 3 %, re-inverter ≈ 2 % (`run_eq_noise.py`). OPA1642 integrators: 18.2 µV(A) (`run_eq_noise2.py`); plus the Q network ×0.5: **15.27 µV(A)** flat (unweighted 17.3 µV, 149 nV/√Hz at 1 kHz) ≤ 16.8 µV(A) (§6). One band +12 dB: 16.47 µV(A) at Q min, **18.30 µV(A) at Q max**; all five +12 dB 50.4 µV(A) (outside HW-GAIN-001); all five −12 dB 5.8 µV(A).
- Other SIM figures (final values): gain at full travel +11.93 … +12.15 / −12.13 … −12.39 dB; detent ≤ 0.14 dB (≤ 0.37 dB with the detent 2.5 % off centre); stacking ≤ 0.51 dB against the dB sum (five bands); Z\_in ≥ 1.66 kΩ; THD (Mid +12 dB, 1 kHz) 1.0 × 10⁻⁷ % at 11.26 V out (no distortion modelled in the OPA1642, bench); transients decay with behavioural op-amps. Full table: Hardware Specifications §4.5.

### 16.8 Supply branch filter (Specifications §2.4, Rev. 0.781)

The same parts as the graphic EQ (§15.5): per rail a ferrite bead (≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω) and 47 µF 35 V low-ESR electrolytic.

- **Load:** 6 × OPA1612 dual (2 × 3.6 mA typ, 4.5 mA max, DS) + 15 × OPA1642 dual (2 × 1.8 mA typ, 2.3 mA max, DS) = **97 mA typ / 123 mA max** quiescent per rail. Drop ≤ 123 mA × 0.1 Ω = 12 mV.
- **Resonance:** downstream ≈ 21 × 2 × 10 µF ≈ 420 µF + 47 µF ≈ 467 µF; with ≈ 1 µH (Assumption, as §15.5): f\_r ≈ 1 / (2π · √(1 µH · 467 µF)) ≈ **7.4 kHz**, Z₀ ≈ 0.046 Ω, peak impedance ≈ Z₀² / R\_DC ≈ 0.02–0.05 Ω: lower than the graphic EQ's, and harmless for the same reason (supply rejection ≥ 114 dB, DS).
