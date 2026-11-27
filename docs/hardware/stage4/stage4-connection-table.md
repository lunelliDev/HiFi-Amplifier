
# Hi-Fi Stereo Amplifier — Stage 4 Connection Table Rev. 0.13

**Date:** Nov 23, 2026 · **Author:** Cristian Camilo Osorio Mesa · **Status:** design (simulated, not built)

**Source:** Hardware Specifications Rev. 0.5.559 §8, §8.1 and §8.2 (circuit values), simulation round 3 netlist (`simulations/stage4/stage4.py`, topology), datasheets in `docs/datasheets/` (pinouts). Companion file: `stage4-connection-table.csv` (one row per pin and channel, with Drawn / Checked columns).

**Change history**

- Rev. 0.13 (Nov 23, 2026): reference grade (Hardware Specifications Rev. 0.821 §8.2, Calculations Rev. 0.821 §13.1, §13.2). U308 (§12, DC detector) and U304 (§13, rail monitor): TI TLA431B (0.5 %) → **TI TLA431A (1 %)**, the B grade not being obtainable; same package and pins (SOT-23 1 K, 2 REF, 3 A), no connection changes. C306 / C307 stay 100 nF.
- Rev. 0.12 (Nov 15, 2026): local supply decoupling (Hardware Specifications Rev. 0.5.559 §8.1, Calculations Rev. 0.5.559 §14.11). §9: C115 / C116 (1000 µF / 50 V low-ESR electrolytic) and C117 / C118 (100 nF / 100 V X7R) from `+VPA` / `-VPA` to `PGND` at each output stage (right channel 2xx). §3: C119 / C121 (10 µF X7R) and C120 / C122 (100 nF C0G) across the reference diode strings, `PNP_BASE_x` → `+VPA_F_x` and `NPN_CASC_x` → `-VPA_F_x`. Rows on those nets and the net index list the new pins. Open point 2 closed.
- Rev. 0.11 (Nov 15, 2026): bias fail-safe (CR-31, HW-PROT-011; Hardware Specifications Rev. 0.5.558 §8.2, Calculations Rev. 0.5.558 §13.11). §13: U303 comparator 4 inputs swapped (IN4+ pin 11 = `VREF_RM`, IN4− pin 10 = `LIM_RC`), so OUT4 is now `LIM_TRIP`, active high, pulled up by the new R334 (100 kΩ); new Q307 (2N7002) inverts it onto `LIM_TRIP_N` (D311 / D312 unchanged); new R335 (10 kΩ) and Q306 (2N7002, open drain) drive the new port `PSU_OFF_N` to the main converter (HW-PSU-023); boot blanking of that line: Q305 (2N7002), C321 (220 nF), R336 (1 MΩ), D315 (1N4148). New nets `LIM_TRIP`, `PSU_G`, `BLANK_RC`, `PSU_OFF_N`. Rows on `VREF_RM`, `LIM_RC`, `LIM_TRIP_N` and the net index updated.
- Rev. 0.10 (Nov 14–15, 2026): §1: rail fuses F301 / F302 (T 12.5 A, 5 × 20 mm in clips) between the supply connector (`+VPA_IN` / `-VPA_IN`) and `+VPA` / `-VPA` (CR-30). §8: gate stoppers R121 / R122 (R221 / R222) now 1 W. §9: output-MOSFET gate–source clamps D110 … D113 (D210 … D213), EVVOSEMI SMBJ5349B, two back to back (anodes joined) per MOSFET, new nets `ZG_HI_x` / `ZG_LO_x` (CR-29, Hardware Specifications Rev. 0.5.557 §8.1, Calculations Rev. 0.5.557 §13.10); GATE and SRC rows and the net index list them. New idle-current test vias TP101 / TP102 (TP201 / TP202) on `SRC_HI_x` / `SRC_LO_x`, Kelvin sense traces from the MOSFET-side pads of R123 / R124 (Hardware Specifications Rev. 0.5.557 §8.1, Calculations Rev. 0.5.557 §9.6). Q111.3, Q112.3, R123.1, R124.1 and the net index now list them.
- Rev. 0.9 (Nov 14, 2026): §9: output clamp diodes D116 / D117 (D216 / D217), XINNUO MURS320, from `OUT_x` to `+VPA` / `-VPA` (Hardware Specifications Rev. 0.5.556 §8.1, Calculations §14.9); `OUT_x` rows and the net index list them. §10: new D109 / D209 (Littelfuse SZ1SMB30CAT3G, bidirectional TVS) from `SPK_x` to `PGND` at the speaker terminal block, for ESD at the terminals (CR-28, HW-PROT-009; Hardware Specifications Rev. 0.5.556 §8.2, ratings from Calculations Rev. 0.5.556 §13.5). J101.1, K101.5, JP102.2 and the net index now list D109.
- Rev. 0.8 (Nov 14, 2026): output short-circuit protection (CR-27, HW-PROT-008; Hardware Specifications Rev. 0.5.555 §8.1, §8.2, Calculations Rev. 0.5.555 §13.9). §9: the current limiter per output MOSFET, Q117 / Q118, R139–R146, C111–C114, D114 / D115 and the dual optocoupler U103 (right channel 2xx), new nets `LIM_B_HI_x`, `LIM_C_HI_x`, `LIM_D_HI_x`, `LIM_B_LO_x`, `LIM_C_LO_x`, `LIM_D_LO_x` and `LIM_PT` (crosses both sheets). §13: the short-circuit disconnect, R330, R331, C320, D311, D312; U303 comparator 4 (was unused) now compares `LIM_RC` with `VREF_RM` and drives `LIM_TRIP_N`. Rows on `OUT_x`, `SRC_x`, `BIAS_TOP_x`, `VAS_OUT_x`, `DCF_x_N`, `VREF_RM` and the net index list the new pins.
- Rev. 0.7 (Nov 13, 2026): CR-25 block 2 and block 4 changes (Hardware Specifications Rev. 0.5.554 §8.2, figures from Calculations Rev. 0.5.554 §13.1 and §13.6). §12: the DC detector is fed from its own 7.49 V reference instead of filtered +12 V: new U308 (TLA431B), R325, R326 and net `VREF_DCD_FB`; net `+12V_DET` renamed `VREF_DCD`; R304 1 kΩ → 1.8 kΩ (reference bias), C306 47 µF electrolytic → 100 nF X7R; R137 / R237 261 kΩ → 162 kΩ, R138 / R238 294 kΩ → 953 kΩ, R301 130 kΩ → 39.2 kΩ, R302 10.0 kΩ → 10.2 kΩ, R303 102 kΩ → 105 kΩ. Drawn / Checked boxes of the changed rows cleared. §14: Q301 drain moves from `T3_CLAMP` to `Z_CLAMP` (holds the `EN_SW` timer, not the power-on timer, while the latches are being armed). §13: U303 becomes a TLV1824 (quad, SOIC-14; pins renumbered: comparator 1 = 5 / 4 / 2, comparator 2 = 7 / 6 / 1, supply 3 / 12); comparator 3 is a +12 V watch (new R327, R328, R329, C318, net `V12_SNS`) whose output joins `RAILS_OK`; comparator 4 unused; new C319, 220 µF +12 V hold-up capacitor. Net index updated.
- Rev. 0.6 (Nov 12, 2026): new §15, the speaker-protection status lines (CR-25 block 5, shared, L sheet; Hardware Specifications Rev. 0.5.553 §8.2, figures from Calculations Rev. 0.5.553 §13.7): Q302–Q304 (2N7002, open drain to the MCU) and gate pull-downs R323 / R324; new nets `SPK_OFF`, `SPK_FAULT_L`, `SPK_FAULT_R` (ports until the MCU stage; the MCU-side pull-ups, series resistors and capacitors are not in this table). `EN_SW`, `OK_L`, `OK_R` gain the new pins; U307 Q outputs (`FAULT_L`, `FAULT_R`) and `CONN` no longer go to block 5. Sections 15–19 renumbered 16–20.
- Rev. 0.5 (Nov 12, 2026): new §14, the speaker-protection timing and latch logic (CR-25 block 4, shared, L sheet; Hardware Specifications Rev. 0.5.552 §8.2, figures from Calculations Rev. 0.5.552 §13.6): two CD4093B, one CD4013B, RC timers, clamp diodes, Q301; `DCF_L_N` / `DCF_R_N` pull-ups; `EN_SW` / `EN_RLY` now driven; sections 14–18 renumbered 15–19.
- Rev. 0.4 (Nov 12, 2026): new §13, the speaker-protection rail monitor (CR-25 block 3, shared by both channels, L sheet; Hardware Specifications Rev. 0.5.551 §8.2, figures from Calculations Rev. 0.5.551 §13.2): TLA431B reference, ±V\_PA dividers, TLV1822 dual comparator, `RAILS_OK` output with hysteresis; sections 13–17 renumbered 14–18.
- Rev. 0.3 (Nov 11, 2026): new §12, the speaker-protection DC detector of both channels (CR-25 block 2; Hardware Specifications Rev. 0.5.55 §8.2, figures from Calculations Rev. 0.5.55 §13.1): level-shift network and filter per channel, shared threshold ladder, `+12V_DET` filter and TLV1824 quad comparator; new global nets `+12V_DET`, `DCD_HI`, `DCD_LO`; `SPK_PRE_x` also feeds R136; sections 12–16 renumbered 13–17. Drawn column ticked for the L sheet of the speaker-protection switch (§11, except the not-fitted links JP101 / JP102, not drawn) and DC detector (§12); both reviewed against the author's schematic on Nov 11, 2026 (CSV Checked column).
- Rev. 0.2 (Nov 11, 2026): new §11, the speaker-protection switch of both channels (CR-25 block 1; Hardware Specifications Rev. 0.5.54 §8.2, ratings from Calculations Rev. 0.5.54 §13.5); J101 / J201 pin 1 moves from `SPK_PRE_x` to `SPK_x` (after the switch); new global nets `+12V`, `EN_SW`, `EN_RLY`; OPA2141 library part letters matched to the user's Altium part (B = supply pins, C = op-amp B); the board is the main PCB, Zone P (DEC-30). Sections 11–15 renumbered 12–16. Open points 1 and 5 closed.
- Rev. 0.1 (Nov 9, 2026; Drawn column Nov 11, 2026): first issue; Stage 4 without the protection additions, for drawing the schematic; ratings from Hardware Design Calculations Rev. 0.5.52 §14; bias coarse setting by trimmer RV102 / RV202 in series with R119 / R219 = 3.3 kΩ (Hardware Specifications Rev. 0.5.52, replaces the select-on-test R119); speaker output J101 / J201 is a 2-pole PCB screw terminal block wired to rear-panel binding posts (Hardware Specifications Rev. 0.5.53, Calculations §14.8).

## 0. How to read this table

- **Scope:** Stage 4, as designed in simulation rounds 1–3 (CR-23, CR-24), plus the speaker-protection switch (CR-25 block 1, §11) DC detector (block 2, §12), rail monitor (block 3, §13) and timing and latch logic (block 4, §14) and status lines (block 5, §15). The protection items still under review are added step by step as they are designed.
- **Sheets:** both channels in Zone P of the main PCB (DEC-30), one schematic sheet per channel. Designators: **1xx = left**, **2xx = right**; shared parts **3xx** (the OPA2141 dual, as in your Altium library: part A = op-amp A on the L sheet, part C = op-amp B on the R sheet, part B = supply pins, placed with the decoupling on the L sheet; the TLV1824 quad U302: comparators 1–2 (A, B) on the L sheet, 3–4 (C, D) on the R sheet, supply pins with the decoupling, the ladder and the `VREF_DCD` reference (U308, R325, R326, R304, C306) on the L sheet. Match the part letters to your Altium library).
- **Net labels:** channel nets end in `_L` / `_R`; the table shows `NAME_x` and `Ref L / Ref R`. Global nets: `+VPA`, `-VPA` (±28 V main rails), `+17V`, `-17V` (front-end rails, for the servo), `SGND` (signal ground), `PGND` (load return: Zobel, speaker −, and the +12 V return), `+12V` (speaker-protection supply, Power Tree N3), `VREF_DCD` (7.49 V reference for the DC detector, Rev. 0.7), `DCD_HI`, `DCD_LO` (DC-detector thresholds, shared by both channels), `DCF_R_N` (from U302 on the R sheet to block 4 on the L sheet: a port or global label), `EN_SW`, `EN_RLY` (switch and relay enables from the protection's timing and latch logic, block 4: active high, 0 / 12 V, shared by both channels). SGND and PGND meet only at the star point (Spec §2.3). Draw only these as power ports; every `_x` net is a net label.
- **Pin numbers** are the package pins from the datasheets: TO-92 2N5551/2N5401 1 E, 2 B, 3 C; TO-225 BD139 1 E, 2 C, 3 B; TO-126N TTC004B/TTA004B 1 E, 2 C, 3 B; TO-247 IRFP240/IRFP9240 1 G, 2 D, 3 S; SOT-23 TLA431 1 K, 2 REF, 3 A; SOT-363 duals 1 E1, 2 B1, 6 C1 / 4 E2, 5 B2, 3 C2; SOIC-8 OPA2141 standard dual pinout; SOD-123 1N4148W 1 K, 2 A; polarised capacitors 1 +, 2 −. Switch (§11): SON 5 × 6 CSD19531Q5A 1–3 S, 4 G, 5–8 and the pad D (one row per group); SOP-4 VOM1271 1 LED anode, 2 LED cathode, 3 output −, 4 output +; SOT-23 2N7002 1 G, 2 S, 3 D; SOD-723 1N4148 1 K, 2 A; G2RL-2 relay 1 and 8 coil (no polarity), 3 COM 1, 4 NO 1, 2 NC 1, 6 COM 2, 5 NO 2, 7 NC 2; SMBJ30CA bidirectional, no polarity. Timing and latch (§14): SOIC-14 CD4093B 1 A, 2 B → 3 J; 5 C, 6 D → 4 K; 8 E, 9 F → 10 L; 12 G, 13 H → 11 M; 7 VSS, 14 VDD (inputs A, C, E, G are the "a" inputs of the datasheet thresholds); SOIC-14 CD4013B 1 Q1, 2 Q̄1, 3 CLOCK1, 4 RESET1, 5 D1, 6 SET1, 7 VSS, 8 SET2, 9 D2, 10 RESET2, 11 CLOCK2, 12 Q̄2, 13 Q2, 14 VDD; SOD-723 1N4148 1 K, 2 A. Current limiter (§9, Rev. 0.8): SMD-8 LTV-827S 1 A1, 2 K1, 3 A2, 4 K2, 5 E2, 6 C2, 7 E1, 8 C1 (LED 1 / transistor 1 = upper limiter, 2 = lower). Output clamp diodes (§9, Rev. 0.9): SMC MURS320 1 K, 2 A. Rail monitor (§13): SOIC-14 TLV1824, same pinout as U302 (Rev. 0.7; was a SOIC-8 TLV1822); TLA431B as above. DC detector (§12): SOIC-14 TLV1824 1 OUT2, 2 OUT1, 3 V+, 4 IN1−, 5 IN1+, 6 IN2−, 7 IN2+, 8 IN3−, 9 IN3+, 10 IN4−, 11 IN4+, 12 V−, 13 OUT4, 14 OUT3. Check each against your Altium library symbol and footprint.
- **Ratings** (power, voltage, tolerance, TC) come from Hardware Design Calculations Rev. 0.5.554 §14 (§13.5 for the switch, §13.1 for the DC detector, §13.2 for the rail monitor, §13.6 for the timing and latch, §13.7 for the status lines), where each one is checked against its stress and traced to a requirement. Hardware Specifications §11 still lists the earlier ratings; it is brought in line in a later revision.
- **Connects to** lists the other pins of the same net on the L sheet (the R sheet is the same with 2xx).
- **L / R columns** (the CSV's *Drawn* column): ticked when that pin is drawn on the L or R sheet; "—" when the pin does not exist on that sheet. The CSV's *Checked* column is for the review of the drawn sheet.

## 1. Supply: RC filter for the small-signal stages

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F301 | Fuse, +V\_PA (shared, at the Zone P supply entry, before the split to both channels) | 5 × 20 mm time-lag T 12.5 A, ≥ 32 V DC, in PCB clips ≥ 15 A | 1 | 1 | `+VPA_IN` | port to the power-supply connector (PT-3) | [ ] | — |
|  |  |  | 2 | 2 | `+VPA` | global net (see net index) | [ ] | — |
| F302 | Fuse, −V\_PA (shared) | 5 × 20 mm time-lag T 12.5 A, ≥ 32 V DC, in PCB clips ≥ 15 A | 1 | 1 | `-VPA` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `-VPA_IN` | port to the power-supply connector (PT-3) | [ ] | — |
| R101 / R201 | Resistor | 22 Ω 5 %, 0.25 W + 41 mJ power-up pulse unless soft start ≥ 20 ms (Calc §14.5) | 1 | 1 | `+VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `+VPA_F_x` | C101.1, D101.2, R107.1, R113.1, C119.2, C120.2 | [x] | [ ] |
| C101 / C201 | Electrolytic capacitor | 100 µF ±20 %, 50 V, 105 °C | 1 | + | `+VPA_F_x` | R101.2, D101.2, R107.1, R113.1, C119.2, C120.2 | [x] | [ ] |
|  |  |  | 2 | − | `SGND` | global net (see net index) | [x] | [ ] |
| R102 / R202 | Resistor | 22 Ω 5 %, 0.25 W + 41 mJ power-up pulse unless soft start ≥ 20 ms (Calc §14.5) | 1 | 1 | `-VPA_F_x` | C102.2, D106.1, R110.2, R111.2, R112.2, C121.2, C122.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA` | global net (see net index) | [x] | [ ] |
| C102 / C202 | Electrolytic capacitor | 100 µF ±20 %, 50 V, 105 °C | 1 | + | `SGND` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | − | `-VPA_F_x` | R102.1, D106.1, R110.2, R111.2, R112.2, C121.2, C122.2 | [x] | [ ] |

## 2. Input network

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R103 / R203 | Resistor (Rin) | 1 kΩ 1 %, 0.25 W | 1 | 1 | `PA_IN_x` | R104.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| R104 / R204 | Resistor (input filter) | 220 Ω 1 %, 0.25 W | 1 | 1 | `PA_IN_x` | R103.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `LTP_B_x` | C103.1, Q102A.2 | [x] | [ ] |
| C103 / C203 | Capacitor C0G (input filter) | 2.7 nF C0G ±5 %, 50 V | 1 | 1 | `LTP_B_x` | R104.2, Q102A.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |

## 3. Reference diode strings

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| D101 / D201 | 1N4148W (SOD-123) | upper string, 1st | 2 | A | `+VPA_F_x` | R101.2, C101.1, R107.1, R113.1, C119.2, C120.2 | [x] | [ ] |
|  |  |  | 1 | K | `DSU_x` | D102.2 | [x] | [ ] |
| D102 / D202 | 1N4148W (SOD-123) | upper string, 2nd | 2 | A | `DSU_x` | D101.1 | [x] | [ ] |
|  |  |  | 1 | K | `PNP_BASE_x` | D103.2, Q101.2, Q106.2, C119.1, C120.1 | [x] | [ ] |
| D103 / D203 | 1N4148W (SOD-123) | upper string, 3rd | 2 | A | `PNP_BASE_x` | D102.1, Q101.2, Q106.2, C119.1, C120.1 | [x] | [ ] |
|  |  |  | 1 | K | `PNP_CASC_x` | R105.1, Q107.2 | [x] | [ ] |
| R105 / R205 | Resistor (upper string) | 10 kΩ 1 %, 0.25 W (71 mW) | 1 | 1 | `PNP_CASC_x` | D103.1, Q107.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| R106 / R206 | Resistor (lower string) | 10 kΩ 1 %, 0.25 W (71 mW) | 1 | 1 | `SGND` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `NPN_CASC_x` | D104.2, Q105.2, C121.1, C122.1 | [x] | [ ] |
| D104 / D204 | 1N4148W (SOD-123) | lower string, 1st | 2 | A | `NPN_CASC_x` | R106.2, Q105.2, C121.1, C122.1 | [x] | [ ] |
|  |  |  | 1 | K | `DSL1_x` | D105.2 | [x] | [ ] |
| D105 / D205 | 1N4148W (SOD-123) | lower string, 2nd | 2 | A | `DSL1_x` | D104.1 | [x] | [ ] |
|  |  |  | 1 | K | `DSL2_x` | D106.2 | [x] | [ ] |
| D106 / D206 | 1N4148W (SOD-123) | lower string, 3rd | 2 | A | `DSL2_x` | D105.1 | [x] | [ ] |
|  |  |  | 1 | K | `-VPA_F_x` | R102.1, C102.2, R110.2, R111.2, R112.2, C121.2, C122.2 | [x] | [ ] |
| C119 / C219 | Capacitor (upper string decoupling; Rev. 0.12) | 10 µF X7R, 25 V, 1206 | 1 | 1 | `PNP_BASE_x` | D102.1, D103.2, Q101.2, Q106.2, C120.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `+VPA_F_x` | R101.2, C101.1, D101.2, R107.1, R113.1, C120.2 | [ ] | [ ] |
| C120 / C220 | Capacitor C0G (upper string RF bypass; Rev. 0.12) | 100 nF C0G, 50 V, 1206 | 1 | 1 | `PNP_BASE_x` | D102.1, D103.2, Q101.2, Q106.2, C119.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `+VPA_F_x` | R101.2, C101.1, D101.2, R107.1, R113.1, C119.2 | [ ] | [ ] |
| C121 / C221 | Capacitor (lower string decoupling; Rev. 0.12) | 10 µF X7R, 25 V, 1206 | 1 | 1 | `NPN_CASC_x` | R106.2, D104.2, Q105.2, C122.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R110.2, R111.2, R112.2, C122.2 | [ ] | [ ] |
| C122 / C222 | Capacitor C0G (lower string RF bypass; Rev. 0.12) | 100 nF C0G, 50 V, 1206 | 1 | 1 | `NPN_CASC_x` | R106.2, D104.2, Q105.2, C121.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R110.2, R111.2, R112.2, C121.2 | [ ] | [ ] |

## 4. Differential input stage (tail source, input pair, current mirror)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R107 / R207 | Resistor (tail source emitter) | 330 Ω 1 %, 0.25 W (REQ-06) | 1 | 1 | `+VPA_F_x` | R101.2, C101.1, D101.2, R113.1, C119.2, C120.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `TAIL_E_x` | Q101.1 | [x] | [ ] |
| Q101 / Q201 | 2N5401 (TO-92), tail current source 2 mA | PNP | 1 | E | `TAIL_E_x` | R107.2 | [x] | [ ] |
|  |  |  | 2 | B | `PNP_BASE_x` | D102.1, D103.2, Q106.2, C119.1, C120.1 | [x] | [ ] |
|  |  |  | 3 | C | `TAIL_x` | R108.2, R109.2 | [x] | [ ] |
| Q102A / Q202A | DMMT5401 (SOT-363) half A, input transistor | PNP matched dual | 1 | E1 | `LTP_E1_x` | R108.1 | [x] | [ ] |
|  |  |  | 2 | B1 | `LTP_B_x` | R104.2, C103.1 | [x] | [ ] |
|  |  |  | 6 | C1 | `VAS_B_x` | Q103A.6, Q104.2, C104.1 | [x] | [ ] |
| Q102B / Q202B | DMMT5401 (SOT-363) half B, feedback transistor | PNP matched dual | 4 | E2 | `LTP_E2_x` | R109.1 | [x] | [ ] |
|  |  |  | 5 | B2 | `FB_x` | R127.2, C107.2, R128.1, R131.2 | [x] | [ ] |
|  |  |  | 3 | C2 | `MIR_x` | Q103A.2, Q103B.3, Q103B.5 | [x] | [ ] |
| R108 / R208 | Resistor (R_E, input side) | 100 Ω 0.1 %, ≤ 25 ppm/°C (matching) | 1 | 1 | `LTP_E1_x` | Q102A.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `TAIL_x` | Q101.3, R109.2 | [x] | [ ] |
| R109 / R209 | Resistor (R_E, feedback side) | 100 Ω 0.1 %, ≤ 25 ppm/°C (matching) | 1 | 1 | `LTP_E2_x` | Q102B.4 | [x] | [ ] |
|  |  |  | 2 | 2 | `TAIL_x` | Q101.3, R108.2 | [x] | [ ] |
| Q103A / Q203A | DMMT5551 (SOT-363) half A, mirror output | NPN matched dual | 6 | C1 | `VAS_B_x` | Q102A.6, Q104.2, C104.1 | [x] | [ ] |
|  |  |  | 2 | B1 | `MIR_x` | Q102B.3, Q103B.3, Q103B.5 | [x] | [ ] |
|  |  |  | 1 | E1 | `MIR_E1_x` | R110.1 | [x] | [ ] |
| Q103B / Q203B | DMMT5551 (SOT-363) half B, mirror diode | NPN matched dual | 3 | C2 | `MIR_x` | Q102B.3, Q103A.2, Q103B.5 | [x] | [ ] |
|  |  |  | 5 | B2 | `MIR_x` | Q102B.3, Q103A.2, Q103B.3 | [x] | [ ] |
|  |  |  | 4 | E2 | `MIR_E2_x` | R111.1 | [x] | [ ] |
| R110 / R210 | Resistor (mirror emitter) | 470 Ω 0.1 %, ≤ 25 ppm/°C (matching) | 1 | 1 | `MIR_E1_x` | Q103A.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R111.2, R112.2, C121.2, C122.2 | [x] | [ ] |
| R111 / R211 | Resistor (mirror emitter) | 470 Ω 0.1 %, ≤ 25 ppm/°C (matching) | 1 | 1 | `MIR_E2_x` | Q103B.4 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R110.2, R112.2, C121.2, C122.2 | [x] | [ ] |

## 5. VAS (voltage amplifier, cascode, current-source load)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q104 / Q204 | 2N5551 (TO-92), VAS | NPN | 1 | E | `VAS_E_x` | R112.1 | [x] | [ ] |
|  |  |  | 2 | B | `VAS_B_x` | Q102A.6, Q103A.6, C104.1 | [x] | [ ] |
|  |  |  | 3 | C | `VAS_C_x` | Q105.1 | [x] | [ ] |
| R112 / R212 | Resistor (VAS emitter) | 68 Ω 1 %, 0.25 W | 1 | 1 | `VAS_E_x` | Q104.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R110.2, R111.2, C121.2, C122.2 | [x] | [ ] |
| Q105 / Q205 | 2N5551 (TO-92), VAS cascode | NPN | 1 | E | `VAS_C_x` | Q104.3 | [x] | [ ] |
|  |  |  | 2 | B | `NPN_CASC_x` | R106.2, D104.2, C121.1, C122.1 | [x] | [ ] |
|  |  |  | 3 | C | `VAS_OUT_x` | R115.2, U101.3, RV102.2, RV102.3, Q110.3, D115.1 | [x] | [ ] |
| R113 / R213 | Resistor (current source emitter) | 100 Ω 1 %, 0.25 W | 1 | 1 | `+VPA_F_x` | R101.2, C101.1, D101.2, R107.1, C119.2, C120.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `CCS_E_x` | Q106.1 | [x] | [ ] |
| Q106 / Q206 | 2N5401 (TO-92), VAS current source 6.5 mA | PNP | 1 | E | `CCS_E_x` | R113.2 | [x] | [ ] |
|  |  |  | 2 | B | `PNP_BASE_x` | D102.1, D103.2, Q101.2, C119.1, C120.1 | [x] | [ ] |
|  |  |  | 3 | C | `CCS_C_x` | Q107.1 | [x] | [ ] |
| Q107 / Q207 | 2N5401 (TO-92), current-source cascode | PNP | 1 | E | `CCS_C_x` | Q106.3 | [x] | [ ] |
|  |  |  | 2 | B | `PNP_CASC_x` | D103.1, R105.1 | [x] | [ ] |
|  |  |  | 3 | C | `BIAS_TOP_x` | Q108.2, R116.1, Q109.3, D114.2 | [x] | [ ] |

## 6. Compensation (two-pole)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C104 / C204 | Capacitor C0G | 100 pF C0G ±5 %, 100 V | 1 | 1 | `VAS_B_x` | Q102A.6, Q103A.6, Q104.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `TPC_J_x` | R114.1, C105.1 | [x] | [ ] |
| R114 / R214 | Resistor (RTP, junction to ground) | 2.2 kΩ 1 %, 0.25 W | 1 | 1 | `TPC_J_x` | C104.2, C105.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| C105 / C205 | Capacitor C0G | 100 pF C0G ±5 %, 100 V | 1 | 1 | `TPC_J_x` | C104.2, R114.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `TPC_Z_x` | R115.1 | [x] | [ ] |
| R115 / R215 | Resistor (Rz) | 330 Ω 1 %, 0.25 W | 1 | 1 | `TPC_Z_x` | C105.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `VAS_OUT_x` | Q105.3, U101.3, RV102.2, RV102.3, Q110.3, D115.1 | [x] | [ ] |

## 7. Bias network (BD139 multiplier + TLA431)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q108 / Q208 | BD139 (TO-225), clamped to the body of Q111; tab = collector, insulating pad | NPN | 1 | E | `BIAS_MID_x` | RV101.2, RV101.3, U101.1, R118.1 | [x] | [ ] |
|  |  |  | 2 | C | `BIAS_TOP_x` | Q107.3, R116.1, Q109.3, D114.2 | [x] | [ ] |
|  |  |  | 3 | B | `BIAS_B_x` | R116.2, R117.1 | [x] | [ ] |
| R116 / R216 | Resistor (R1, base–collector) | 4.3 kΩ 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_TOP_x` | Q107.3, Q108.2, Q109.3, D114.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_B_x` | Q108.3, R117.1 | [x] | [ ] |
| R117 / R217 | Resistor (R2 fixed part, base–emitter) | 910 Ω 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_B_x` | Q108.3, R116.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_TRIM_x` | RV101.1 | [x] | [ ] |
| RV101 / RV201 | Trimmer 25-turn as rheostat (wiper tied to pin 3: fail-safe) | 200 Ω | 1 | end | `BIAS_TRIM_x` | R117.2 | [x] | [ ] |
|  |  |  | 2 | wiper | `BIAS_MID_x` | Q108.1, RV101.3, U101.1, R118.1 | [x] | [ ] |
|  |  |  | 3 | end | `BIAS_MID_x` | Q108.1, RV101.2, U101.1, R118.1 | [x] | [ ] |
| U101 / U201 | TLA431 (SOT-23 DBZ), I grade | shunt reference | 1 | CATHODE | `BIAS_MID_x` | Q108.1, RV101.2, RV101.3, R118.1 | [x] | [ ] |
|  |  |  | 2 | REF | `BIAS_REF_x` | R118.2, R119.1 | [x] | [ ] |
|  |  |  | 3 | ANODE | `VAS_OUT_x` | Q105.3, R115.2, RV102.2, RV102.3, Q110.3, D115.1 | [x] | [ ] |
| R118 / R218 | Resistor (Ra, cathode–REF) | 10 kΩ 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_MID_x` | Q108.1, RV101.2, RV101.3, U101.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_REF_x` | U101.2, R119.1 | [x] | [ ] |
| R119 / R219 | Resistor (Rb fixed part, REF–coarse trimmer) | 3.3 kΩ 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_REF_x` | U101.2, R118.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_RB_x` | RV102.1 | [x] | [ ] |
| RV102 / RV202 | Trimmer 25-turn as rheostat, Rb coarse setting (wiper tied to pin 3: fail-safe) | 10 kΩ cermet, ≤ 100 ppm/°C | 1 | end | `BIAS_RB_x` | R119.2 | [x] | [ ] |
|  |  |  | 2 | wiper | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.3, Q110.3, D115.1 | [x] | [ ] |
|  |  |  | 3 | end | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.2, Q110.3, D115.1 | [x] | [ ] |

## 8. Drivers and gate stoppers

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q109 / Q209 | TTC004B (TO-126N), on the PCB | NPN driver | 1 | E | `DRV_HI_x` | R120.1, R121.1 | [x] | [ ] |
|  |  |  | 2 | C | `+VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | B | `BIAS_TOP_x` | Q107.3, Q108.2, R116.1, D114.2 | [x] | [ ] |
| Q110 / Q210 | TTA004B (TO-126N), on the PCB | PNP driver | 1 | E | `DRV_LO_x` | R120.2, R122.1 | [x] | [ ] |
|  |  |  | 2 | C | `-VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | B | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.2, RV102.3, D115.1 | [x] | [ ] |
| R120 / R220 | Resistor (R10, between driver emitters) | 2.2 kΩ 1 %, 0.25 W (35 mW) | 1 | 1 | `DRV_HI_x` | Q109.1, R121.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `DRV_LO_x` | Q110.1, R122.1 | [x] | [ ] |
| R121 / R221 | Resistor (gate stopper, upper) | 220 Ω 1 %, 1 W metal film, non-inductive (Rev. 0.10; was 0.25 W) | 1 | 1 | `DRV_HI_x` | Q109.1, R120.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `GATE_HI_x` | Q111.1, D110.1 | [x] | [ ] |
| R122 / R222 | Resistor (gate stopper, lower) | 220 Ω 1 %, 1 W metal film, non-inductive (Rev. 0.10; was 0.25 W) | 1 | 1 | `DRV_LO_x` | Q110.1, R120.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `GATE_LO_x` | Q112.1, D112.1 | [x] | [ ] |

## 9. Output MOSFETs and source resistors

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q111 / Q211 | IRFP240 (TO-247) on the shared heatsink; tab = drain, insulating pad | N-MOSFET | 1 | G | `GATE_HI_x` | R121.2, D110.1 | [x] | [ ] |
|  |  |  | 2 | D | `+VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | S | `SRC_HI_x` | R123.1, R139.1, TP101.1, D111.1 | [x] | [ ] |
| Q112 / Q212 | IRFP9240 (TO-247) on the shared heatsink; tab = drain, insulating pad | P-MOSFET | 1 | G | `GATE_LO_x` | R122.2, D112.1 | [x] | [ ] |
|  |  |  | 2 | D | `-VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | S | `SRC_LO_x` | R124.1, R142.1, TP102.1, D113.1 | [x] | [ ] |
| R123 / R223 | Resistor (source, upper) | 0.33 Ω 1 %, 5 W non-inductive (HW-THM-006) | 1 | 1 | `SRC_HI_x` | Q111.3, R139.1, TP101.1, D111.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
| R124 / R224 | Resistor (source, lower) | 0.33 Ω 1 %, 5 W non-inductive (HW-THM-006) | 1 | 1 | `SRC_LO_x` | Q112.3, R142.1, TP102.1, D113.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R123.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
| D116 / D216 | Diode, output clamp to +V\_PA (next to the MOSFETs) | XINNUO MURS320, SMC: 200 V, 3 A, ultrafast | 1 | K | `+VPA` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | A | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D117.1 | [ ] | [ ] |
| D117 / D217 | Diode, output clamp to −V\_PA (next to the MOSFETs) | XINNUO MURS320, SMC: 200 V, 3 A, ultrafast | 1 | K | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2 | [ ] | [ ] |
|  |  |  | 2 | A | `-VPA` | global net (see net index) | [ ] | [ ] |
| Q117 / Q217 | 2N5551 (TO-92), current limiter, upper (CR-27) | NPN | 1 | E | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [ ] | [ ] |
|  |  |  | 2 | B | `LIM_B_HI_x` | R139.2, R140.1, R141.2, C111.1, C112.2 | [ ] | [ ] |
|  |  |  | 3 | C | `LIM_C_HI_x` | C112.1, R145.2, U103.2 | [ ] | [ ] |
| R139 / R239 | Resistor (limiter Ra, upper) | 3.3 kΩ 1 %, 0.125 W | 1 | 1 | `SRC_HI_x` | Q111.3, R123.1, TP101.1, D111.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_B_HI_x` | Q117.2, R140.1, R141.2, C111.1, C112.2 | [ ] | [ ] |
| R140 / R240 | Resistor (limiter Rb, upper) | 1.1 kΩ 1 %, 0.125 W | 1 | 1 | `LIM_B_HI_x` | Q117.2, R139.2, R141.2, C111.1, C112.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [ ] | [ ] |
| R141 / R241 | Resistor (limiter Rv, upper) | 82 kΩ 1 %, 0.25 W (≤ 38 mW) | 1 | 1 | `+VPA` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_B_HI_x` | Q117.2, R139.2, R140.1, C111.1, C112.2 | [ ] | [ ] |
| C111 / C211 | Capacitor (limiter Cb, upper) | 1 nF C0G, 50 V | 1 | 1 | `LIM_B_HI_x` | Q117.2, R139.2, R140.1, R141.2, C112.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [ ] | [ ] |
| C112 / C212 | Capacitor (limiter Ccb, upper; collector–base, removes the limit cycle) | 220 pF C0G, 100 V | 1 | 1 | `LIM_C_HI_x` | Q117.3, R145.2, U103.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_B_HI_x` | Q117.2, R139.2, R140.1, R141.2, C111.1 | [ ] | [ ] |
| D114 / D214 | Diode (limiter collector path, upper) | 1N4148W, SOD-123 | 1 | K | `LIM_D_HI_x` | R145.1, U103.1 | [ ] | [ ] |
|  |  |  | 2 | A | `BIAS_TOP_x` | Q107.3, Q108.2, R116.1, Q109.3 | [ ] | [ ] |
| R145 / R245 | Resistor (LED shunt, upper: threshold ≈ 1 mA) | 1 kΩ 1 %, 0.125 W | 1 | 1 | `LIM_D_HI_x` | D114.1, U103.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_C_HI_x` | Q117.3, C112.1, U103.2 | [ ] | [ ] |
| Q118 / Q218 | 2N5401 (TO-92), current limiter, lower (CR-27) | PNP | 1 | E | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, R143.2, C113.2, D116.2, D117.1 | [ ] | [ ] |
|  |  |  | 2 | B | `LIM_B_LO_x` | R142.2, R143.1, R144.1, C113.1, C114.2 | [ ] | [ ] |
|  |  |  | 3 | C | `LIM_C_LO_x` | C114.1, R146.1, U103.3 | [ ] | [ ] |
| R142 / R242 | Resistor (limiter Ra, lower) | 3.3 kΩ 1 %, 0.125 W | 1 | 1 | `SRC_LO_x` | Q112.3, R124.1, TP102.1, D113.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_B_LO_x` | Q118.2, R143.1, R144.1, C113.1, C114.2 | [ ] | [ ] |
| R143 / R243 | Resistor (limiter Rb, lower) | 1.1 kΩ 1 %, 0.125 W | 1 | 1 | `LIM_B_LO_x` | Q118.2, R142.2, R144.1, C113.1, C114.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, C113.2, D116.2, D117.1 | [ ] | [ ] |
| R144 / R244 | Resistor (limiter Rv, lower) | 82 kΩ 1 %, 0.25 W (≤ 38 mW) | 1 | 1 | `LIM_B_LO_x` | Q118.2, R142.2, R143.1, C113.1, C114.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `-VPA` | global net (see net index) | [ ] | [ ] |
| C113 / C213 | Capacitor (limiter Cb, lower) | 1 nF C0G, 50 V | 1 | 1 | `LIM_B_LO_x` | Q118.2, R142.2, R143.1, R144.1, C114.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, D116.2, D117.1 | [ ] | [ ] |
| C114 / C214 | Capacitor (limiter Ccb, lower; collector–base) | 220 pF C0G, 100 V | 1 | 1 | `LIM_C_LO_x` | Q118.3, R146.1, U103.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_B_LO_x` | Q118.2, R142.2, R143.1, R144.1, C113.1 | [ ] | [ ] |
| R146 / R246 | Resistor (LED shunt, lower: threshold ≈ 1 mA) | 1 kΩ 1 %, 0.125 W | 1 | 1 | `LIM_C_LO_x` | Q118.3, C114.1, U103.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `LIM_D_LO_x` | D115.2, U103.4 | [ ] | [ ] |
| D115 / D215 | Diode (limiter collector path, lower) | 1N4148W, SOD-123 | 1 | K | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.2, RV102.3, Q110.3 | [ ] | [ ] |
|  |  |  | 2 | A | `LIM_D_LO_x` | R146.2, U103.4 | [ ] | [ ] |
| U103 / U203 | Optocoupler, dual (LED side in the limiter collector paths; transistor side to the short-circuit disconnect) | Lite-On LTV-827S, SMD-8 | 1 | A1 | `LIM_D_HI_x` | D114.1, R145.1 | [ ] | [ ] |
|  |  |  | 2 | K1 | `LIM_C_HI_x` | Q117.3, C112.1, R145.2 | [ ] | [ ] |
|  |  |  | 3 | A2 | `LIM_C_LO_x` | Q118.3, C114.1, R146.1 | [ ] | [ ] |
|  |  |  | 4 | K2 | `LIM_D_LO_x` | R146.2, D115.2 | [ ] | [ ] |
|  |  |  | 5 | E2 | `PGND` | global net (see net index) | [ ] | [ ] |
|  |  |  | 6 | C2 | `LIM_PT` | U103.8, R330.1, U203.6 (R sheet), U203.8 (R sheet) | [ ] | [ ] |
|  |  |  | 7 | E1 | `PGND` | global net (see net index) | [ ] | [ ] |
|  |  |  | 8 | C1 | `LIM_PT` | U103.6, R330.1, U203.6 (R sheet), U203.8 (R sheet) | [ ] | [ ] |
| TP101 / TP201 | Test via, idle current (large plated via, probe-tip size; next to the bias trimmers) | Kelvin sense trace from R123's MOSFET-side pad (pin 1), no current | 1 | 1 | `SRC_HI_x` | Q111.3, R123.1, D111.1, R139.1 | [ ] | [ ] |
| TP102 / TP202 | Test via, idle current (large plated via, probe-tip size; next to TP101) | Kelvin sense trace from R124's MOSFET-side pad (pin 1), no current | 1 | 1 | `SRC_LO_x` | Q112.3, R124.1, D113.1, R142.1 | [ ] | [ ] |
| D110 / D210 | Zener, gate clamp (upper; back to back with D111, at Q111's pins; enlarged pads) | EVVOSEMI SMBJ5349B, SMB: 12 V ±5 %, 5 W | 1 | K (band) | `GATE_HI_x` | R121.2, Q111.1 | [ ] | [ ] |
|  |  |  | 2 | A | `ZG_HI_x` | D111.2 | [ ] | [ ] |
| D111 / D211 | Zener, gate clamp (upper; source side) | EVVOSEMI SMBJ5349B, SMB: 12 V ±5 %, 5 W | 1 | K (band) | `SRC_HI_x` | Q111.3, R123.1, TP101.1, R139.1 | [ ] | [ ] |
|  |  |  | 2 | A | `ZG_HI_x` | D110.2 | [ ] | [ ] |
| D112 / D212 | Zener, gate clamp (lower; back to back with D113, at Q112's pins; enlarged pads) | EVVOSEMI SMBJ5349B, SMB: 12 V ±5 %, 5 W | 1 | K (band) | `GATE_LO_x` | R122.2, Q112.1 | [ ] | [ ] |
|  |  |  | 2 | A | `ZG_LO_x` | D113.2 | [ ] | [ ] |
| D113 / D213 | Zener, gate clamp (lower; source side) | EVVOSEMI SMBJ5349B, SMB: 12 V ±5 %, 5 W | 1 | K (band) | `SRC_LO_x` | Q112.3, R124.1, TP102.1, R142.1 | [ ] | [ ] |
|  |  |  | 2 | A | `ZG_LO_x` | D112.2 | [ ] | [ ] |
| C115 / C215 | Electrolytic capacitor (local +V\_PA decoupling, next to the MOSFETs; Rev. 0.12) | 1000 µF ±20 %, 50 V, 105 °C, low-ESR (≥ 2 A ripple at 100 kHz) | 1 | + | `+VPA` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | − | `PGND` | global net (see net index) | [ ] | [ ] |
| C116 / C216 | Electrolytic capacitor (local −V\_PA decoupling; Rev. 0.12) | 1000 µF ±20 %, 50 V, 105 °C, low-ESR (≥ 2 A ripple at 100 kHz) | 1 | + | `PGND` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | − | `-VPA` | global net (see net index) | [ ] | [ ] |
| C117 / C217 | Capacitor (+V\_PA HF bypass at Q111 drain and Q109 collector; Rev. 0.12) | 100 nF X7R, 100 V, 1206 | 1 | 1 | `+VPA` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | [ ] |
| C118 / C218 | Capacitor (−V\_PA HF bypass at Q112 drain and Q110 collector; Rev. 0.12) | 100 nF X7R, 100 V, 1206 | 1 | 1 | `PGND` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | 2 | `-VPA` | global net (see net index) | [ ] | [ ] |

Q117–U103 (Rev. 0.8): output current limiter, one per output MOSFET, with the LED side of the short-circuit disconnect (CR-27; Spec §8.1). Take R139 / R142 from the MOSFET-side pad of the source resistor; keep U103's LED side (output potential) clear of the +12 V / PGND logic. D116 / D117 (Rev. 0.9): output clamp diodes, next to the MOSFETs with short traces to `+VPA` / `-VPA`.

TP101–TP102 read **297 mV for 450 mA** (both source resistors in series, no speaker connected; Spec §8.1). Take each sense trace from the resistor pad itself, and keep the `OUT_x` joint between R123.2 and R124.2 short and wide (≤ 1 square of copper). D110 … D113: mount at the MOSFET pins, on enlarged pads (≈ 1.05 W in a fault; Spec §8.1).


## 10. Output networks and speaker terminal

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R125 / R225 | Resistor (Zobel) | 10 Ω 5 %, 2 W | 1 | 1 | `OUT_x` | R123.2, R124.2, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `ZOB_x` | C106.1 | [x] | [ ] |
| C106 / C206 | Film capacitor (Zobel) | 100 nF polypropylene film, 100 V, dV/dt ≥ 20 V/µs | 1 | 1 | `ZOB_x` | R125.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | [ ] |
| L101 / L201 | Inductor (Thiele) | 1.5 µH | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SPK_PRE_x` | R126.2, Q113.5–8, JP101.1, R136.1 | [x] | [ ] |
| R126 / R226 | Resistor (Thiele, across L101) | 4.7 Ω 5 %, 5 W non-inductive | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SPK_PRE_x` | L101.2, Q113.5–8, JP101.1, R136.1 | [x] | [ ] |
| J101 / J201 | PCB screw terminal block, 2-pole, to the rear-panel binding posts | 5.0 / 5.08 mm pitch, ≥ 10 A, ≥ 36 V (Calc §14.8) | 1 | + | `SPK_x` | K101.5, JP102.2, D109.1 | [ ] | [ ] |
|  |  |  | 2 | − | `PGND` | global net (see net index) | [ ] | [ ] |
| D109 / D209 | TVS, bidirectional (ESD at the speaker terminal; place next to J101 / J201, short wide traces to both pins) | Littelfuse SZ1SMB30CAT3G, SMB: V\_WM 30 V, V\_C 48.4 V at 12.4 A, 600 W, IEC 61000-4-2 30 kV | 1 | 1 | `SPK_x` | K101.5, J101.1, JP102.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | [ ] |

## 11. Speaker-protection switch (CR-25, block 1)

Between the Thiele network (`SPK_PRE_x`) and the speaker terminal (`SPK_x`): the MOSFET switch, then the relay with both contacts in series (Spec §8.2). The relay-only and MOSFET-only build options use the not-fitted links JP101 / JP102. `EN_SW` and `EN_RLY` come from block 4 (not designed yet).

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q113 / Q213 | N-MOSFET, amplifier side of the switch | TI CSD19531Q5A, SON 5 × 6 mm: 100 V, ≤ 7.8 mΩ at V\_GS 6 V; drain pad to copper (Calc §13.5) | 1, 2, 3 | S | `SW_S_x` | Q114.1–3, U102.3, R132.2 | [x] | [ ] |
|  |  |  | 4 | G | `SW_G_x` | Q114.4, U102.4, R132.1 | [x] | [ ] |
|  |  |  | 5–8, pad | D | `SPK_PRE_x` | L101.2, R126.2, JP101.1, R136.1 | [x] | [ ] |
| Q114 / Q214 | N-MOSFET, relay side of the switch | TI CSD19531Q5A, as Q113 | 1, 2, 3 | S | `SW_S_x` | Q113.1–3, U102.3, R132.2 | [x] | [ ] |
|  |  |  | 4 | G | `SW_G_x` | Q113.4, U102.4, R132.1 | [x] | [ ] |
|  |  |  | 5–8, pad | D | `SW_OUT_x` | K101.3, D108.1, JP101.2, JP102.1 | [x] | [ ] |
| U102 / U202 | Photovoltaic MOSFET driver | Vishay VOM1271, SOP-4; keep away from the heatsink edge (Calc §13.5) | 1 | LED A | `SW_LED_A_x` | R133.2 | [x] | [ ] |
|  |  |  | 2 | LED K | `SW_LED_K_x` | Q115.3 | [x] | [ ] |
|  |  |  | 3 | OUT − | `SW_S_x` | Q113.1–3, Q114.1–3, R132.2 | [x] | [ ] |
|  |  |  | 4 | OUT + | `SW_G_x` | Q113.4, Q114.4, R132.1 | [x] | [ ] |
| R132 / R232 | Resistor (gate–source, holds the switch off) | 10 MΩ 5 %, any size (7 µW) | 1 | 1 | `SW_G_x` | Q113.4, Q114.4, U102.4 | [x] | [ ] |
|  |  |  | 2 | 2 | `SW_S_x` | Q113.1–3, Q114.1–3, U102.3 | [x] | [ ] |
| R133 / R233 | Resistor (driver LED current, ≈ 10.5 mA) | 1 kΩ 1 %, 0.5 W (0.13 W max, Calc §13.5) | 1 | 1 | `+12V` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `SW_LED_A_x` | U102.1 | [x] | [ ] |
| Q115 / Q215 | N-MOSFET (driver LED switch) | 2N7002, SOT-23: 60 V, 115 mA | 1 | G | `EN_SW` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | D | `SW_LED_K_x` | U102.2 | [x] | [ ] |
| R134 / R234 | Resistor (pull-down on EN_SW, switch open when unpowered) | 100 kΩ 1 %, any size (1.6 mW) | 1 | 1 | `EN_SW` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | [ ] |
| K101 / K201 | Relay, DPDT, both contacts in series | Omron G2RL-2-DC12: 12 V coil 33.3 mA; 8 A carry at 70 °C | 1 | Coil | `+12V` | global net (see net index) | [x] | [ ] |
|  |  |  | 8 | Coil | `K_COIL_x` | D107.2, Q116.3 | [x] | [ ] |
|  |  |  | 3 | COM 1 | `SW_OUT_x` | Q114.5–8, D108.1, JP101.2, JP102.1 | [x] | [ ] |
|  |  |  | 4 | NO 1 | `K_MID_x` | K101.6 | [x] | [ ] |
|  |  |  | 2 | NC 1 | (no connect) | — (place a no-connect mark) | [x] | [ ] |
|  |  |  | 6 | COM 2 | `K_MID_x` | K101.4 | [x] | [ ] |
|  |  |  | 5 | NO 2 | `SPK_x` | J101.1, JP102.2, D109.1 | [x] | [ ] |
|  |  |  | 7 | NC 2 | (no connect) | — (place a no-connect mark) | [x] | [ ] |
| D107 / D207 | Diode (coil flyback) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `+12V` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | A | `K_COIL_x` | K101.8, Q116.3 | [x] | [ ] |
| Q116 / Q216 | N-MOSFET (relay coil switch) | 2N7002, SOT-23: 60 V, 115 mA | 1 | G | `EN_RLY` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | D | `K_COIL_x` | K101.8, D107.2 | [x] | [ ] |
| R135 / R235 | Resistor (pull-down on EN_RLY, relay open when unpowered) | 100 kΩ 1 %, any size (1.6 mW) | 1 | 1 | `EN_RLY` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | [ ] |
| D108 / D208 | TVS, bidirectional (clamps the inductive kick at switch-off) | Vishay SMBJ30CA, SMB: V\_WM 30 V, V\_C 48.4 V at 12.4 A, 600 W | 1 | 1 | `SW_OUT_x` | Q114.5–8, K101.3, JP101.2, JP102.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | [ ] |
| JP101 / JP201 | Wire link, NOT FITTED (fit only for the relay-only build: bypasses the MOSFET switch) | ≥ 1 mm² wire, ≥ 10 A | 1 | 1 | `SPK_PRE_x` | L101.2, R126.2, Q113.5–8, R136.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SW_OUT_x` | Q114.5–8, K101.3, D108.1, JP102.1 | [ ] | [ ] |
| JP102 / JP202 | Wire link, NOT FITTED (fit only for the MOSFET-only build: bypasses the relay) | ≥ 1 mm² wire, ≥ 10 A | 1 | 1 | `SW_OUT_x` | Q114.5–8, K101.3, D108.1, JP101.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SPK_x` | K101.5, J101.1, D109.1 | [ ] | [ ] |

## 12. Speaker-protection DC detector (CR-25, block 2)

Per channel, the amplifier output `SPK_PRE_x` (amplifier side of the switch) is level-shifted into the +12 V range and filtered at node `DCD_X_x`; two comparators of the shared TLV1824 check it against the window `DCD_HI` / `DCD_LO` (±1.5 V at the output). The node's offset (R137) and the threshold ladder are fed from `VREF_DCD`, a 7.49 V reference made by U308 from +12 V (Rev. 0.7), so changes on +12 V do not move them. Each channel's two open-drain outputs are tied as `DCF_x_N` (low = DC fault) and go to block 4 (timing and latch, not designed yet), which provides their pull-ups; until then, put a port on each. Block 4 must not arm the latch until ≥ 2 s after +12 V is up (Calc §13.1). Shared parts (3xx) other than comparators 3–4 go on the L sheet.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R136 / R236 | Resistor (detector input, from the amplifier output) | 698 kΩ 0.1 %, 0.125 W (1.1 mW) | 1 | 1 | `SPK_PRE_x` | L101.2, R126.2, Q113.5–8, JP101.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `DCD_X_x` | R137.2, R138.1, C110.1, U302.4, U302.7 | [x] | [ ] |
| R137 / R237 | Resistor (detector level shift, from VREF_DCD) | 162 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_DCD` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | 2 | `DCD_X_x` | R136.2, R138.1, C110.1, U302.4, U302.7 | [ ] | [ ] |
| R138 / R238 | Resistor (detector level shift, to PGND) | 953 kΩ 0.1 %, 0.125 W | 1 | 1 | `DCD_X_x` | R136.2, R137.2, C110.1, U302.4, U302.7 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | [ ] |
| C110 / C210 | Film capacitor (detector filter, τ = 0.381 s) | 3.3 µF ±5 % PET film, 50 V | 1 | 1 | `DCD_X_x` | R136.2, R137.2, R138.1, U302.4, U302.7 | [x] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | [ ] |
| R304 | Resistor (bias for the detector reference U308) | 1.8 kΩ 1 %, 0.125 W (15 mW) | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `VREF_DCD` | global net (see net index) | [ ] | — |
| U308 | Shunt reference (DC detector, 7.49 V) | TI TLA431A, SOT-23, 1 % | 1 | K | `VREF_DCD` | global net (see net index) | [ ] | — |
|  |  |  | 2 | REF | `VREF_DCD_FB` | R325.2, R326.1 | [ ] | — |
|  |  |  | 3 | A | `PGND` | global net (see net index) | [ ] | — |
| R325 | Resistor (reference divider, top) | 10.0 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_DCD` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `VREF_DCD_FB` | U308.2, R326.1 | [ ] | — |
| R326 | Resistor (reference divider, bottom) | 4.99 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_DCD_FB` | U308.2, R325.2 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| C306 | Capacitor (reference decoupling; TLA431 stable with any capacitor) | 100 nF X7R, 50 V | 1 | 1 | `VREF_DCD` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R301 | Resistor (threshold ladder, top) | 39.2 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_DCD` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `DCD_HI` | R302.1, U302.5, U302.9 | [ ] | — |
| R302 | Resistor (threshold ladder, middle) | 10.2 kΩ 0.1 %, 0.125 W | 1 | 1 | `DCD_HI` | R301.2, U302.5, U302.9 | [ ] | — |
|  |  |  | 2 | 2 | `DCD_LO` | R303.1, U302.6, U302.10 | [ ] | — |
| R303 | Resistor (threshold ladder, bottom) | 105 kΩ 0.1 %, 0.125 W | 1 | 1 | `DCD_LO` | R302.2, U302.6, U302.10 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| U302A | TLV1824 (SOIC-14) comparator 1: L, positive DC | TI TLV1824, quad, open-drain | 5 | IN1+ | `DCD_HI` | R301.2, R302.1, U302.9 | [x] | — |
|  |  |  | 4 | IN1− | `DCD_X_L` | R136.2, R137.2, R138.1, C110.1, U302.7 | [x] | — |
|  |  |  | 2 | OUT1 | `DCF_L_N` | U302.1, R321.2, U305.5, D311.2 | [x] | — |
| U302B | TLV1824 comparator 2: L, negative DC | — | 7 | IN2+ | `DCD_X_L` | R136.2, R137.2, R138.1, C110.1, U302.4 | [x] | — |
|  |  |  | 6 | IN2− | `DCD_LO` | R302.2, R303.1, U302.10 | [x] | — |
|  |  |  | 1 | OUT2 | `DCF_L_N` | U302.2, R321.2, U305.5, D311.2 | [x] | — |
| U302 supply | TLV1824 supply pins (place on the L sheet) | +12 V | 3 | V+ | `+12V` | global net (see net index) | [x] | — |
|  |  |  | 12 | V− | `PGND` | global net (see net index) | [x] | — |
| C305 | Capacitor (U302 decoupling) | 100 nF X7R, 50 V | 1 | 1 | `+12V` | global net (see net index) | [x] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | — |
| U302C | TLV1824 comparator 3: R, positive DC | — | 9 | IN3+ | `DCD_HI` | R301.2, R302.1, U302.5 | — | [ ] |
|  |  |  | 8 | IN3− | `DCD_X_R` | R236.2, R237.2, R238.1, C210.1, U302.11 | — | [ ] |
|  |  |  | 14 | OUT3 | `DCF_R_N` | U302.13, R322.2, U305.8 (L sheet), D312.2 | — | [ ] |
| U302D | TLV1824 comparator 4: R, negative DC | — | 11 | IN4+ | `DCD_X_R` | R236.2, R237.2, R238.1, C210.1, U302.8 | — | [ ] |
|  |  |  | 10 | IN4− | `DCD_LO` | R302.2, R303.1, U302.6 | — | [ ] |
|  |  |  | 13 | OUT4 | `DCF_R_N` | U302.14, R322.2, U305.8 (L sheet), D312.2 | — | [ ] |

## 13. Speaker-protection rail monitor (CR-25, block 3)

Shared by both channels; all parts on the L sheet. U304 makes the 2.49 V reference `VREF_RM`; each rail is divided down (−V\_PA through a divider referred to `VREF_RM`, so its tap stays positive) and compared by comparators 1–2 of U303 (TLV1824 quad since Rev. 0.7). Comparator 3 watches +12 V (divider R327 / R328, tap `V12_SNS`, hysteresis R329) against the same reference; comparator 4 is the short-circuit / bias fail-safe trip (`LIM_RC`, Rev. 0.8; inputs swapped and output inverted by Q307 in Rev. 0.11, which also drives `PSU_OFF_N`). The three open-drain outputs of comparators 1–3 are tied as `RAILS_OK` (high ≈ 10 V only while both rails are above the connect threshold, 27 V nominal, and +12 V is above ≈ 10.9 V; low below ≈ 24 V on a rail or ≈ 10.4 V on +12 V), with hysteresis through R308 / R313 / R329; C319 is the +12 V hold-up capacitor (place it at the +12 V entry of Zone P); it goes to block 4 (timing and latch, not designed yet): put a port on it until then. `RAILS_OK`, `VREF_RM`, `VREF_M`, `VPA_P_SNS`, `VPA_N_SNS`, `V12_SNS` are single nets of the L sheet (net labels).

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U304 | Shunt reference (rail monitor), cathode and REF tied | TI TLA431A, SOT-23, 1 % | 1 | K | `VREF_RM` | U304.2, R305.2, C307.1, R309.1, R311.1, U303.4, U303.8, U303.11 | [ ] | — |
|  |  |  | 2 | REF | `VREF_RM` | U304.1, R305.2, C307.1, R309.1, R311.1, U303.4, U303.8, U303.11 | [ ] | — |
|  |  |  | 3 | A | `PGND` | global net (see net index) | [ ] | — |
| R305 | Resistor (reference bias, ≈ 1.1 mA) | 8.25 kΩ 1 %, 0.125 W (12 mW) | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `VREF_RM` | U304.1, U304.2, C307.1, R309.1, R311.1, U303.4, U303.8, U303.11 | [ ] | — |
| C307 | Capacitor (reference decoupling) | 100 nF X7R, 50 V | 1 | 1 | `VREF_RM` | U304.1, U304.2, R305.2, R309.1, R311.1, U303.4, U303.8, U303.11 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R306 | Resistor (+V\_PA divider, top) | 237 kΩ 0.1 %, 0.125 W (2.8 mW) | 1 | 1 | `+VPA` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `VPA_P_SNS` | R307.1, R308.2, C309.1, U303.5 | [ ] | — |
| R307 | Resistor (+V\_PA divider, bottom) | 24.9 kΩ 0.1 %, 0.125 W | 1 | 1 | `VPA_P_SNS` | R306.2, R308.2, C309.1, U303.5 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R308 | Resistor (+V\_PA hysteresis) | 750 kΩ 0.1 %, 0.125 W | 1 | 1 | `RAILS_OK` | R313.1, R314.2, U303.2, U303.1, U303.14, R329.1, D303.1, D307.1 | [ ] | — |
|  |  |  | 2 | 2 | `VPA_P_SNS` | R306.2, R307.1, C309.1, U303.5 | [ ] | — |
| C309 | Capacitor (+V\_PA tap noise filter) | 10 nF X7R, 50 V | 1 | 1 | `VPA_P_SNS` | R306.2, R307.1, R308.2, U303.5 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R309 | Resistor (−V\_PA divider, from the reference) | 12.7 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_RM` | U304.1, U304.2, R305.2, C307.1, R311.1, U303.4, U303.8, U303.11 | [ ] | — |
|  |  |  | 2 | 2 | `VPA_N_SNS` | R310.1, C310.1, U303.6 | [ ] | — |
| R310 | Resistor (−V\_PA divider, to the rail) | 174 kΩ 0.1 %, 0.125 W (4.8 mW) | 1 | 1 | `VPA_N_SNS` | R309.2, C310.1, U303.6 | [ ] | — |
|  |  |  | 2 | 2 | `-VPA` | global net (see net index) | [ ] | — |
| C310 | Capacitor (−V\_PA tap noise filter) | 10 nF X7R, 50 V | 1 | 1 | `VPA_N_SNS` | R309.2, R310.1, U303.6 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R311 | Resistor (compare level VREF_M, top) | 35.7 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_RM` | U304.1, U304.2, R305.2, C307.1, R309.1, U303.4, U303.8, U303.11 | [ ] | — |
|  |  |  | 2 | 2 | `VREF_M` | R312.1, R313.2, U303.7 | [ ] | — |
| R312 | Resistor (compare level VREF_M, bottom) | 8.87 kΩ 0.1 %, 0.125 W | 1 | 1 | `VREF_M` | R311.2, R313.2, U303.7 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R313 | Resistor (−V\_PA hysteresis) | 348 kΩ 0.1 %, 0.125 W | 1 | 1 | `RAILS_OK` | R308.1, R314.2, U303.2, U303.1, U303.14, R329.1, D303.1, D307.1 | [ ] | — |
|  |  |  | 2 | 2 | `VREF_M` | R311.2, R312.1, U303.7 | [ ] | — |
| R314 | Resistor (RAILS_OK pull-up) | 47.5 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `RAILS_OK` | R308.1, R313.1, U303.2, U303.1, U303.14, R329.1, D303.1, D307.1 | [ ] | — |
| U303A | TLV1824 (SOIC-14) comparator 1: +V\_PA | TI TLV1824, quad, open-drain | 5 | IN1+ | `VPA_P_SNS` | R306.2, R307.1, R308.2, C309.1 | [ ] | — |
|  |  |  | 4 | IN1− | `VREF_RM` | U304.1, U304.2, R305.2, C307.1, R309.1, R311.1, U303.8, U303.11 | [ ] | — |
|  |  |  | 2 | OUT1 | `RAILS_OK` | R308.1, R313.1, R314.2, U303.1, U303.14, R329.1, D303.1, D307.1 | [ ] | — |
| U303B | TLV1824 comparator 2: −V\_PA | — | 7 | IN2+ | `VREF_M` | R311.2, R312.1, R313.2 | [ ] | — |
|  |  |  | 6 | IN2− | `VPA_N_SNS` | R309.2, R310.1, C310.1 | [ ] | — |
|  |  |  | 1 | OUT2 | `RAILS_OK` | R308.1, R313.1, R314.2, U303.2, U303.14, R329.1, D303.1, D307.1 | [ ] | — |
| U303C | TLV1824 comparator 3: +12 V watch (Rev. 0.7) | — | 9 | IN3+ | `V12_SNS` | R327.2, R328.1, R329.2, C318.1 | [ ] | — |
|  |  |  | 8 | IN3− | `VREF_RM` | U304.1, U304.2, R305.2, C307.1, R309.1, R311.1, U303.4, U303.11 | [ ] | — |
|  |  |  | 14 | OUT3 | `RAILS_OK` | R308.1, R313.1, R314.2, U303.2, U303.1, R329.1, D303.1, D307.1 | [ ] | — |
| U303D | TLV1824 comparator 4: short-circuit and bias fail-safe trip (CR-27, CR-31; inputs swapped Rev. 0.11) | — | 11 | IN4+ | `VREF_RM` | U304.1, U304.2, R305.2, C307.1, R309.1, R311.1, U303.4, U303.8 | [ ] | — |
|  |  |  | 10 | IN4− | `LIM_RC` | R330.2, R331.2, C320.1 | [ ] | — |
|  |  |  | 13 | OUT4 | `LIM_TRIP` | R334.2, Q307.1, R335.1 | [ ] | — |
| R330 | Resistor (short-circuit filter, discharge) | 10 kΩ 1 %, 0.125 W | 1 | 1 | `LIM_PT` | U103.6, U103.8, U203.6 (R sheet), U203.8 (R sheet) | [ ] | — |
|  |  |  | 2 | 2 | `LIM_RC` | R331.2, C320.1, U303.10 | [ ] | — |
| R331 | Resistor (short-circuit filter, pull-up) | 220 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `LIM_RC` | R330.2, C320.1, U303.10 | [ ] | — |
| C320 | Film capacitor (short-circuit filter, τ ≈ 21 ms) | 2.2 µF ±5 % PET film, 50 V | 1 | 1 | `LIM_RC` | R330.2, R331.2, U303.10 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| D311 | Diode (short trip → L DC latch) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `LIM_TRIP_N` | D312.1, Q307.3 | [ ] | — |
|  |  |  | 2 | A | `DCF_L_N` | U302.2, U302.1, U305.5, R321.2 | [ ] | — |
| D312 | Diode (short trip → R DC latch) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `LIM_TRIP_N` | D311.1, Q307.3 | [ ] | — |
|  |  |  | 2 | A | `DCF_R_N` | U305.8, R322.2, U302.14, U302.13 | [ ] | — |
| R334 | Resistor (comparator 4 pull-up, Rev. 0.11) | 100 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `LIM_TRIP` | U303.13, Q307.1, R335.1 | [ ] | — |
| Q307 | N-MOSFET (trip → DC latches, inverter; Rev. 0.11) | 2N7002, SOT-23 | 1 | G | `LIM_TRIP` | U303.13, R334.2, R335.1 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `LIM_TRIP_N` | D311.1, D312.1 | [ ] | — |
| R335 | Resistor (trip → shutdown gate; Rev. 0.11) | 10 kΩ 1 %, 0.125 W | 1 | 1 | `LIM_TRIP` | U303.13, R334.2, Q307.1 | [ ] | — |
|  |  |  | 2 | 2 | `PSU_G` | Q306.1, Q305.3 | [ ] | — |
| Q306 | N-MOSFET (main-converter shutdown, open drain; Rev. 0.11) | 2N7002, SOT-23 | 1 | G | `PSU_G` | R335.2, Q305.3 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `PSU_OFF_N` | port to the power-supply connector (PT-3) | [ ] | — |
| Q305 | N-MOSFET (boot blanking of the shutdown; Rev. 0.11) | 2N7002, SOT-23 | 1 | G | `BLANK_RC` | C321.2, R336.1, D315.1 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `PSU_G` | R335.2, Q306.1 | [ ] | — |
| C321 | Capacitor (boot blanking, τ ≈ 0.22 s; Rev. 0.11) | 220 nF X7R, 50 V | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `BLANK_RC` | R336.1, D315.1, Q305.1 | [ ] | — |
| R336 | Resistor (boot blanking; Rev. 0.11) | 1 MΩ 1 %, 0.125 W | 1 | 1 | `BLANK_RC` | C321.2, D315.1, Q305.1 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| D315 | Diode (blanking reset clamp; Rev. 0.11) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `BLANK_RC` | C321.2, R336.1, Q305.1 | [ ] | — |
|  |  |  | 2 | A | `PGND` | global net (see net index) | [ ] | — |
| U303 supply | TLV1824 supply pins | +12 V | 3 | V+ | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 12 | V− | `PGND` | global net (see net index) | [ ] | — |
| C308 | Capacitor (U303 decoupling) | 100 nF X7R, 50 V | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R327 | Resistor (+12 V watch divider, top) | 53.6 kΩ 0.1 %, 0.125 W (2 mW) | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `V12_SNS` | U303.9, R328.1, R329.2, C318.1 | [ ] | — |
| R328 | Resistor (+12 V watch divider, bottom) | 16.2 kΩ 0.1 %, 0.125 W | 1 | 1 | `V12_SNS` | U303.9, R327.2, R329.2, C318.1 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R329 | Resistor (+12 V watch hysteresis) | 953 kΩ 0.1 %, 0.125 W | 1 | 1 | `RAILS_OK` | R308.1, R313.1, R314.2, U303.2, U303.1, U303.14, D303.1, D307.1 | [ ] | — |
|  |  |  | 2 | 2 | `V12_SNS` | U303.9, R327.2, R328.1, C318.1 | [ ] | — |
| C318 | Capacitor (+12 V watch tap noise filter) | 10 nF X7R, 50 V | 1 | 1 | `V12_SNS` | U303.9, R327.2, R328.1, R329.2 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| C319 | Electrolytic capacitor (+12 V hold-up, at the +12 V entry of Zone P) | 220 µF ±20 %, 25 V, 105 °C | 1 | + | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | − | `PGND` | global net (see net index) | [ ] | — |

## 14. Speaker-protection timing and latch (CR-25, block 4)

Shared by both channels; all parts on the L sheet. Inputs: `RAILS_OK` (block 3), `DCF_L_N`, `DCF_R_N` (block 2, open-drain, pulled up here). Outputs: `EN_RLY`, `EN_SW` (to block 1, both channels; `EN_SW` also to block 5), `OK_L`, `OK_R` (also to block 5, §15). U307's Q outputs `FAULT_L` / `FAULT_R` are not used (Rev. 0.6): leave them unconnected. Each CD4093B gate is an inverter: signal on the "a" input, other input on `+12V`. C314 returns to `+12V`, not `PGND`. Q301 holds the `EN_SW` timer (`Z_CLAMP`) low while `LATCH_RST` is high (Rev. 0.7; it held the power-on timer before). Timing nets (`ARM_RC`, `T3_RC`, `T3_CLAMP`, `Z_RC`, `Z_CLAMP`, `Y_RC`) and logic nets are single nets of the L sheet.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U305A | CD4093B (SOIC-14) gate A: arming | TI CD4093B, quad NAND Schmitt | 1 | A (a) | `ARM_RC` | R315.2, C311.1, D301.2 | [ ] | — |
|  |  |  | 2 | B | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 3 | J | `LATCH_RST` | U307.4, U307.10, Q301.1 | [ ] | — |
| U305B | CD4093B gate B: invert DCF_L_N | — | 5 | C (a) | `DCF_L_N` | R321.2, U302.1, U302.2, D311.2 | [ ] | — |
|  |  |  | 6 | D | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | K | `SET_L` | U307.6 | [ ] | — |
| U305C | CD4093B gate C: invert DCF_R_N | — | 8 | E (a) | `DCF_R_N` | R322.2, U302.13, U302.14 (R sheet), D312.2 | [ ] | — |
|  |  |  | 9 | F | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 10 | L | `SET_R` | U307.8 | [ ] | — |
| U305D | CD4093B gate D: power-on timer | — | 12 | G (a) | `T3_RC` | R316.2, C312.1, D302.2, R317.1 | [ ] | — |
|  |  |  | 13 | H | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 11 | M | `CONN_N` | U306.1, D310.1 | [ ] | — |
| U305 supply | CD4093B supply pins | +12 V | 14 | VDD | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 7 | VSS | `PGND` | global net (see net index) | [ ] | — |
| U306A | CD4093B (SOIC-14) gate A: CONN | TI CD4093B, quad NAND Schmitt | 1 | A (a) | `CONN_N` | U305.11, D310.1 | [ ] | — |
|  |  |  | 2 | B | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 3 | J | `CONN` | D306.1 | [ ] | — |
| U306B | CD4093B gate B: relay off-delay | — | 5 | C (a) | `Y_RC` | R320.2, C314.1, D310.2 | [ ] | — |
|  |  |  | 6 | D | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | K | `EN_RLY` | Q116.1, R135.1, Q216.1, R235.1 | [ ] | — |
| U306C | CD4093B gate C: switch on-delay | — | 8 | E (a) | `Z_RC` | R318.2, C313.1, R319.1 | [ ] | — |
|  |  |  | 9 | F | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 10 | L | `SW_DLY_N` | U306.12 | [ ] | — |
| U306D | CD4093B gate D: EN_SW driver | — | 12 | G (a) | `SW_DLY_N` | U306.10 | [ ] | — |
|  |  |  | 13 | H | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 11 | M | `EN_SW` | Q115.1, R134.1, Q215.1, R234.1, Q302.1 | [ ] | — |
| U306 supply | CD4093B supply pins | +12 V | 14 | VDD | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 7 | VSS | `PGND` | global net (see net index) | [ ] | — |
| U307A | CD4013B (SOIC-14) flip-flop 1: L DC-fault latch | TI CD4013B, dual D flip-flop with set/reset | 6 | SET1 | `SET_L` | U305.4 | [ ] | — |
|  |  |  | 4 | RESET1 | `LATCH_RST` | U305.3, U307.10, Q301.1 | [ ] | — |
|  |  |  | 5 | D1 | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | CLOCK1 | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 1 | Q1 | `FAULT_L` | not connected (not used) | [ ] | — |
|  |  |  | 2 | Q̄1 | `OK_L` | D304.1, D308.1, Q303.1, R323.1 | [ ] | — |
| U307B | CD4013B flip-flop 2: R DC-fault latch | — | 8 | SET2 | `SET_R` | U305.10 | [ ] | — |
|  |  |  | 10 | RESET2 | `LATCH_RST` | U305.3, U307.4, Q301.1 | [ ] | — |
|  |  |  | 9 | D2 | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 11 | CLOCK2 | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 13 | Q2 | `FAULT_R` | not connected (not used) | [ ] | — |
|  |  |  | 12 | Q̄2 | `OK_R` | D305.1, D309.1, Q304.1, R324.1 | [ ] | — |
| U307 supply | CD4013B supply pins | +12 V | 14 | VDD | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 7 | VSS | `PGND` | global net (see net index) | [ ] | — |
| Q301 | N-MOSFET (holds the EN_SW timer at zero while arming) | 2N7002, SOT-23: 60 V, 115 mA | 1 | G | `LATCH_RST` | U305.3, U307.4, U307.10 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `Z_CLAMP` | R319.2, D306.2, D307.2, D308.2, D309.2 | [ ] | — |
| R315 | Resistor (arming timer) | 1.00 MΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `ARM_RC` | U305.1, C311.1, D301.2 | [ ] | — |
| C311 | Film capacitor (arming timer) | 3.3 µF ±5 % PET film, 50 V | 1 | 1 | `ARM_RC` | U305.1, R315.2, D301.2 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| D301 | Diode (discharges C311 at power-off) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | A | `ARM_RC` | U305.1, R315.2, C311.1 | [ ] | — |
| R316 | Resistor (power-on timer) | 1.00 MΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `T3_RC` | U305.12, C312.1, D302.2, R317.1 | [ ] | — |
| C312 | Film capacitor (power-on timer) | 3.3 µF ±5 % PET film, 50 V | 1 | 1 | `T3_RC` | U305.12, R316.2, D302.2, R317.1 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| D302 | Diode (discharges C312 at power-off) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | A | `T3_RC` | U305.12, R316.2, C312.1, R317.1 | [ ] | — |
| R317 | Resistor (power-on timer clamp) | 3.3 kΩ 1 %, 0.125 W | 1 | 1 | `T3_RC` | U305.12, R316.2, C312.1, D302.2 | [ ] | — |
|  |  |  | 2 | 2 | `T3_CLAMP` | D303.2, D304.2, D305.2 | [ ] | — |
| D303 | Diode (clamp: rails not OK) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `RAILS_OK` | R308.1, R313.1, R314.2, U303.2, U303.1, U303.14, R329.1, D307.1 | [ ] | — |
|  |  |  | 2 | A | `T3_CLAMP` | R317.2, D304.2, D305.2 | [ ] | — |
| D304 | Diode (clamp: L fault latched) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `OK_L` | U307.2, D308.1, Q303.1, R323.1 | [ ] | — |
|  |  |  | 2 | A | `T3_CLAMP` | R317.2, D303.2, D305.2 | [ ] | — |
| D305 | Diode (clamp: R fault latched) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `OK_R` | U307.12, D309.1, Q304.1, R324.1 | [ ] | — |
|  |  |  | 2 | A | `T3_CLAMP` | R317.2, D303.2, D304.2 | [ ] | — |
| R318 | Resistor (switch on-delay) | 620 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `Z_RC` | U306.8, C313.1, R319.1 | [ ] | — |
| C313 | Capacitor (switch on-delay) | 100 nF ±5 % C0G, 50 V | 1 | 1 | `Z_RC` | U306.8, R318.2, R319.1 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| R319 | Resistor (switch fast-off clamp) | 2.2 kΩ 1 %, 0.125 W | 1 | 1 | `Z_RC` | U306.8, R318.2, C313.1 | [ ] | — |
|  |  |  | 2 | 2 | `Z_CLAMP` | Q301.3, D306.2, D307.2, D308.2, D309.2 | [ ] | — |
| D306 | Diode (clamp: not connected) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `CONN` | U306.3 | [ ] | — |
|  |  |  | 2 | A | `Z_CLAMP` | Q301.3, R319.2, D307.2, D308.2, D309.2 | [ ] | — |
| D307 | Diode (clamp: rails not OK) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `RAILS_OK` | R308.1, R313.1, R314.2, U303.2, U303.1, U303.14, R329.1, D303.1 | [ ] | — |
|  |  |  | 2 | A | `Z_CLAMP` | Q301.3, R319.2, D306.2, D308.2, D309.2 | [ ] | — |
| D308 | Diode (clamp: L fault latched) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `OK_L` | U307.2, D304.1, Q303.1, R323.1 | [ ] | — |
|  |  |  | 2 | A | `Z_CLAMP` | Q301.3, R319.2, D306.2, D307.2, D309.2 | [ ] | — |
| D309 | Diode (clamp: R fault latched) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `OK_R` | U307.12, D305.1, Q304.1, R324.1 | [ ] | — |
|  |  |  | 2 | A | `Z_CLAMP` | Q301.3, R319.2, D306.2, D307.2, D308.2 | [ ] | — |
| R320 | Resistor (relay off-delay) | 383 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `Y_RC` | U306.5, C314.1, D310.2 | [ ] | — |
| C314 | Capacitor (relay off-delay), returned to +12V | 100 nF ±5 % C0G, 50 V | 1 | 1 | `Y_RC` | U306.5, R320.2, D310.2 | [ ] | — |
|  |  |  | 2 | 2 | `+12V` | global net (see net index) | [ ] | — |
| D310 | Diode (holds the relay off-delay node low while connected) | 1N4148, SOD-723: 80 V, 100 mA | 1 | K | `CONN_N` | U305.11, U306.1 | [ ] | — |
|  |  |  | 2 | A | `Y_RC` | U306.5, R320.2, C314.1 | [ ] | — |
| R321 | Resistor (DCF_L_N pull-up) | 100 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `DCF_L_N` | U305.5, U302.1, U302.2, D311.2 | [ ] | — |
| R322 | Resistor (DCF_R_N pull-up) | 100 kΩ 1 %, 0.125 W | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `DCF_R_N` | U305.8, U302.13, U302.14 (R sheet), D312.2 | [ ] | — |
| C315 | Capacitor (U305 decoupling) | 100 nF X7R, 50 V | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| C316 | Capacitor (U306 decoupling) | 100 nF X7R, 50 V | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| C317 | Capacitor (U307 decoupling) | 100 nF X7R, 50 V | 1 | 1 | `+12V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |

## 15. Speaker-protection status lines (CR-25, block 5)

Shared by both channels; all parts on the L sheet. Three open-drain lines to the MCU in Zone D, each held low while its condition is good: `SPK_OFF` (low = speakers connected; gate on `EN_SW`), `SPK_FAULT_L`, `SPK_FAULT_R` (low = no DC fault latched on that channel; gates on `OK_L` / `OK_R`). A high line means disconnected, fault, unpowered protection or a broken line (Spec §8.2). The MCU-side network (pull-ups to +3.3 V, series resistors, filter capacitors) belongs to the MCU stage and is not in this table: put a port on each line until then. `SPK_OFF`, `SPK_FAULT_L`, `SPK_FAULT_R` are single nets of the L sheet.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q302 | N-MOSFET (status: speakers connected) | 2N7002, SOT-23: 60 V, 115 mA (V\_DS ≤ 3.6 V, I\_D ≤ 0.36 mA) | 1 | G | `EN_SW` | U306.11, Q115.1, R134.1, Q215.1, R234.1 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `SPK_OFF` | port to the MCU (Zone D) | [ ] | — |
| Q303 | N-MOSFET (status: L DC fault) | 2N7002, SOT-23: 60 V, 115 mA | 1 | G | `OK_L` | U307.2, D304.1, D308.1, R323.1 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `SPK_FAULT_L` | port to the MCU (Zone D) | [ ] | — |
| R323 | Resistor (gate pull-down, Q303) | 100 kΩ 1 %, any size (1.6 mW) | 1 | 1 | `OK_L` | U307.2, D304.1, D308.1, Q303.1 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |
| Q304 | N-MOSFET (status: R DC fault) | 2N7002, SOT-23: 60 V, 115 mA | 1 | G | `OK_R` | U307.12, D305.1, D309.1, R324.1 | [ ] | — |
|  |  |  | 2 | S | `PGND` | global net (see net index) | [ ] | — |
|  |  |  | 3 | D | `SPK_FAULT_R` | port to the MCU (Zone D) | [ ] | — |
| R324 | Resistor (gate pull-down, Q304) | 100 kΩ 1 %, any size (1.6 mW) | 1 | 1 | `OK_R` | U307.12, D305.1, D309.1, Q304.1 | [ ] | — |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [ ] | — |

## 16. Feedback network

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R127 / R227 | Resistor (Rf), metal film | 1 kΩ 1 %, ≥ 0.6 W | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `FB_x` | Q102B.5, C107.2, R128.1, R131.2 | [x] | [ ] |
| C107 / C207 | Capacitor C0G (Clead, across R127) | 3.3 pF C0G, 100 V | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `FB_x` | Q102B.5, R127.2, R128.1, R131.2 | [x] | [ ] |
| R128 / R228 | Resistor (Ri) | 52.3 Ω 1 % (E96), 0.25 W | 1 | 1 | `FB_x` | Q102B.5, R127.2, C107.2, R131.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |

## 17. DC servo (ESP non-inverting integrator)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R129 / R229 | Resistor (input low-pass) | 2.2 MΩ 1 %, 0.25 W | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SRV_P_x` | C108.1, U301.3 | [x] | [ ] |
| C108 / C208 | Capacitor (input low-pass) | 100 nF film (PET/PP) ±10 %, 50 V, low leakage (REQ-05, REQ-08) | 1 | 1 | `SRV_P_x` | R129.2, U301.3 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| R130 / R230 | Resistor (integrator to ground) | 2.2 MΩ 1 %, 0.25 W | 1 | 1 | `SRV_N_x` | C109.2, U301.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| C109 / C209 | Capacitor (integrator feedback) | 100 nF film (PET/PP) ±10 %, 50 V, low leakage (REQ-05, REQ-08) | 1 | 1 | `SRV_OUT_x` | R131.1, U301.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SRV_N_x` | R130.1, U301.2 | [x] | [ ] |
| R131 / R231 | Resistor (injection into the feedback node) | 10 kΩ 1 %, 0.25 W | 1 | 1 | `SRV_OUT_x` | C109.1, U301.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `FB_x` | Q102B.5, R127.2, C107.2, R128.1 | [x] | [ ] |
| U301A | OPA2141 (SOIC-8) op-amp A (library part A), shared dual | op-amp | 3 | +IN A | `SRV_P_L` | R129.2, C108.1 | [x] | — |
|  |  |  | 2 | −IN A | `SRV_N_L` | R130.1, C109.2 | [x] | — |
|  |  |  | 1 | OUT A | `SRV_OUT_L` | C109.1, R131.1 | [x] | — |
| U301B | OPA2141 supply pins (library part B; place on the L sheet) | ±17 V | 8 | V+ | `+17V` | global net (see net index) | [x] | — |
|  |  |  | 4 | V− | `-17V` | global net (see net index) | [x] | — |
| C301 | Capacitor (U301 V+ decoupling, §2.4) | 100 nF X7R, 50 V | 1 | 1 | `+17V` | global net (see net index) | [x] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | — |
| C302 | Capacitor (U301 V+ decoupling, §2.4) | 10 µF, 35 V (50 V if ceramic) | 1 | + | `+17V` | global net (see net index) | [x] | — |
|  |  |  | 2 | − | `SGND` | global net (see net index) | [x] | — |
| C303 | Capacitor (U301 V− decoupling, §2.4) | 100 nF X7R, 50 V | 1 | 1 | `SGND` | global net (see net index) | [x] | — |
|  |  |  | 2 | 2 | `-17V` | global net (see net index) | [x] | — |
| C304 | Capacitor (U301 V− decoupling, §2.4) | 10 µF, 35 V (50 V if ceramic) | 1 | + | `SGND` | global net (see net index) | [x] | — |
|  |  |  | 2 | − | `-17V` | global net (see net index) | [x] | — |
| U301C | OPA2141 (SOIC-8) op-amp B (library part C), shared dual | op-amp | 5 | +IN B | `SRV_P_R` | R229.2, C208.1 | — | [ ] |
|  |  |  | 6 | −IN B | `SRV_N_R` | R230.1, C209.2 | — | [ ] |
|  |  |  | 7 | OUT B | `SRV_OUT_R` | C209.1, R231.1 | — | [ ] |

## 18. Net index (L sheet; R identical with 2xx and `_R`)

| Net | Pins |
| --- | --- |
| `+VPA` | F301.2, R101.1, Q109.2, Q111.2, R306.1, R141.1, D116.1, C115.1, C117.1 |
| `+VPA_F_L` | R101.2, C101.1, D101.2, R107.1, R113.1, C119.2, C120.2 |
| `SGND` | C101.2, C102.1, R103.2, C103.2, R105.2, R106.1, R114.2, R128.2, C108.2, R130.2, C301.2, C302.2, C303.1, C304.1 |
| `-VPA_F_L` | R102.1, C102.2, D106.1, R110.2, R111.2, R112.2, C121.2, C122.2 |
| `-VPA` | F302.1, R102.2, Q110.2, Q112.2, R310.2, R144.2, D117.2, C116.2, C118.2 |
| `+VPA_IN` | F301.1 (port to the power-supply connector) |
| `-VPA_IN` | F302.2 (port to the power-supply connector) |
| `PA_IN_L` | R103.1, R104.1 |
| `LTP_B_L` | R104.2, C103.1, Q102A.2 |
| `DSU_L` | D101.1, D102.2 |
| `PNP_BASE_L` | D102.1, D103.2, Q101.2, Q106.2, C119.1, C120.1 |
| `PNP_CASC_L` | D103.1, R105.1, Q107.2 |
| `NPN_CASC_L` | R106.2, D104.2, Q105.2, C121.1, C122.1 |
| `DSL1_L` | D104.1, D105.2 |
| `DSL2_L` | D105.1, D106.2 |
| `TAIL_E_L` | R107.2, Q101.1 |
| `TAIL_L` | Q101.3, R108.2, R109.2 |
| `LTP_E1_L` | Q102A.1, R108.1 |
| `VAS_B_L` | Q102A.6, Q103A.6, Q104.2, C104.1 |
| `LTP_E2_L` | Q102B.4, R109.1 |
| `FB_L` | Q102B.5, R127.2, C107.2, R128.1, R131.2 |
| `MIR_L` | Q102B.3, Q103A.2, Q103B.3, Q103B.5 |
| `MIR_E1_L` | Q103A.1, R110.1 |
| `MIR_E2_L` | Q103B.4, R111.1 |
| `VAS_E_L` | Q104.1, R112.1 |
| `VAS_C_L` | Q104.3, Q105.1 |
| `VAS_OUT_L` | Q105.3, R115.2, U101.3, RV102.2, RV102.3, Q110.3, D115.1 |
| `CCS_E_L` | R113.2, Q106.1 |
| `CCS_C_L` | Q106.3, Q107.1 |
| `BIAS_TOP_L` | Q107.3, Q108.2, R116.1, Q109.3, D114.2 |
| `TPC_J_L` | C104.2, R114.1, C105.1 |
| `TPC_Z_L` | C105.2, R115.1 |
| `BIAS_MID_L` | Q108.1, RV101.2, RV101.3, U101.1, R118.1 |
| `BIAS_B_L` | Q108.3, R116.2, R117.1 |
| `BIAS_TRIM_L` | R117.2, RV101.1 |
| `BIAS_REF_L` | U101.2, R118.2, R119.1 |
| `BIAS_RB_L` | R119.2, RV102.1 |
| `DRV_HI_L` | Q109.1, R120.1, R121.1 |
| `DRV_LO_L` | Q110.1, R120.2, R122.1 |
| `GATE_HI_L` | R121.2, Q111.1, D110.1 |
| `GATE_LO_L` | R122.2, Q112.1, D112.1 |
| `SRC_HI_L` | Q111.3, R123.1, R139.1, TP101.1, D111.1 |
| `SRC_LO_L` | Q112.3, R124.1, R142.1, TP102.1, D113.1 |
| `OUT_L` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1, Q117.1, R140.2, C111.2, Q118.1, R143.2, C113.2, D116.2, D117.1 |
| `ZOB_L` | R125.2, C106.1 |
| `PGND` | C106.2, J101.2, Q115.2, R134.2, Q116.2, R135.2, D108.2, R138.2, C110.2, U308.3, R326.2, C306.2, R303.2, U302.12, C305.2, U304.3, C307.2, R307.2, C309.2, C310.2, R312.2, U303.12, C308.2, R328.2, C318.2, C319.2, U305.7, U306.7, U307.5, U307.3, U307.9, U307.11, U307.7, Q301.2, C311.2, C312.2, C313.2, C315.2, C316.2, C317.2, Q302.2, Q303.2, R323.2, Q304.2, R324.2, U103.5, U103.7, C320.2, D109.2, Q307.2, Q306.2, Q305.2, R336.2, D315.2, C115.2, C116.1, C117.2, C118.1 |
| `ZG_HI_L` | D110.2, D111.2 |
| `ZG_LO_L` | D112.2, D113.2 |
| `SPK_PRE_L` | L101.2, R126.2, Q113.5–8, JP101.1, R136.1 |
| `SW_S_L` | Q113.1–3, Q114.1–3, U102.3, R132.2 |
| `SW_G_L` | Q113.4, Q114.4, U102.4, R132.1 |
| `SW_OUT_L` | Q114.5–8, K101.3, D108.1, JP101.2, JP102.1 |
| `K_MID_L` | K101.4, K101.6 |
| `SPK_L` | K101.5, J101.1, JP102.2, D109.1 |
| `SW_LED_A_L` | R133.2, U102.1 |
| `SW_LED_K_L` | U102.2, Q115.3 |
| `K_COIL_L` | K101.8, D107.2, Q116.3 |
| `DCD_X_L` | R136.2, R137.2, R138.1, C110.1, U302.4, U302.7 |
| `DCF_L_N` | U302.2, U302.1, R321.2, U305.5, D311.2 |
| `SRV_P_L` | R129.2, C108.1, U301.3 |
| `SRV_N_L` | R130.1, C109.2, U301.2 |
| `SRV_OUT_L` | C109.1, R131.1, U301.1 |
| `+17V` | U301.8, C301.1, C302.1 |
| `-17V` | U301.4, C303.2, C304.2 |
| `+12V` | R133.1, K101.1, D107.1, R304.1, U302.3, C305.1, R305.1, R314.1, U303.3, C308.1, R327.1, C319.1, U305.2, U305.6, U305.9, U305.13, U305.14, U306.2, U306.6, U306.9, U306.13, U306.14, U307.14, R315.1, D301.1, R316.1, D302.1, R318.1, R320.1, C314.2, R321.1, R322.1, C315.1, C316.1, C317.1, R331.1, R334.1, C321.1 |
| `VREF_DCD` | R304.2, U308.1, R325.1, C306.1, R137.1, R301.1 (and R237.1 on the R sheet) |
| `VREF_DCD_FB` | U308.2, R325.2, R326.1 |
| `DCD_HI` | R301.2, R302.1, U302.5, U302.9 |
| `DCD_LO` | R302.2, R303.1, U302.6, U302.10 |
| `VREF_RM` | U304.1, U304.2, R305.2, C307.1, R309.1, R311.1, U303.4, U303.8, U303.11 |
| `LIM_B_HI_L` | Q117.2, R139.2, R140.1, R141.2, C111.1, C112.2 |
| `LIM_C_HI_L` | Q117.3, C112.1, R145.2, U103.2 |
| `LIM_D_HI_L` | D114.1, R145.1, U103.1 |
| `LIM_B_LO_L` | Q118.2, R142.2, R143.1, R144.1, C113.1, C114.2 |
| `LIM_C_LO_L` | Q118.3, C114.1, R146.1, U103.3 |
| `LIM_D_LO_L` | R146.2, D115.2, U103.4 |
| `LIM_PT` | U103.6, U103.8, R330.1, U203.6, U203.8 (R sheet) |
| `LIM_RC` | R330.2, R331.2, C320.1, U303.10 |
| `LIM_TRIP_N` | D311.1, D312.1, Q307.3 |
| `LIM_TRIP` | U303.13, R334.2, Q307.1, R335.1 |
| `PSU_G` | R335.2, Q306.1, Q305.3 |
| `BLANK_RC` | C321.2, R336.1, D315.1, Q305.1 |
| `PSU_OFF_N` | Q306.3 (port to the power-supply connector, PT-3; to the main converter's shutdown input, HW-PSU-023) |
| `VPA_P_SNS` | R306.2, R307.1, R308.2, C309.1, U303.5 |
| `VPA_N_SNS` | R309.2, R310.1, C310.1, U303.6 |
| `VREF_M` | R311.2, R312.1, R313.2, U303.7 |
| `RAILS_OK` | R308.1, R313.1, R314.2, U303.2, U303.1, U303.14, R329.1, D303.1, D307.1 |
| `V12_SNS` | U303.9, R327.2, R328.1, R329.2, C318.1 |
| `ARM_RC` | U305.1, R315.2, C311.1, D301.2 |
| `LATCH_RST` | U305.3, U307.4, U307.10, Q301.1 |
| `SET_L` | U305.4, U307.6 |
| `DCF_R_N` | U305.8, R322.2, U302.13, U302.14 (R sheet), D312.2 |
| `SET_R` | U305.10, U307.8 |
| `T3_RC` | U305.12, R316.2, C312.1, D302.2, R317.1 |
| `CONN_N` | U305.11, U306.1, D310.1 |
| `CONN` | U306.3, D306.1 |
| `Y_RC` | U306.5, R320.2, C314.1, D310.2 |
| `EN_RLY` | U306.4, Q116.1, R135.1, Q216.1, R235.1 |
| `Z_RC` | U306.8, R318.2, C313.1, R319.1 |
| `SW_DLY_N` | U306.10, U306.12 |
| `EN_SW` | U306.11, Q115.1, R134.1, Q215.1, R234.1, Q302.1 |
| `FAULT_L` | U307.1 (not connected) |
| `OK_L` | U307.2, D304.1, D308.1, Q303.1, R323.1 |
| `FAULT_R` | U307.13 (not connected) |
| `OK_R` | U307.12, D305.1, D309.1, Q304.1, R324.1 |
| `T3_CLAMP` | R317.2, D303.2, D304.2, D305.2 |
| `Z_CLAMP` | Q301.3, R319.2, D306.2, D307.2, D308.2, D309.2 |
| `SPK_OFF` | Q302.3 (port to the MCU, Zone D) |
| `SPK_FAULT_L` | Q303.3 (port to the MCU, Zone D) |
| `SPK_FAULT_R` | Q304.3 (port to the MCU, Zone D) |

Global nets also reached from the R sheet: `+VPA` (Q209.2, Q211.2, R201.1), `-VPA` (Q210.2, Q212.2, R202.2), `SGND`, `PGND`, `+12V`, `VREF_DCD`, `DCD_HI`, `DCD_LO`, `EN_SW` and `EN_RLY` (the same parts with 2xx; U302's comparators 3–4 on the R sheet use pins 8–11, 13, 14).

## 19. Mechanical (no nets)

- One finned heatsink for both channels (≤ 0.40 °C/W, §8.1): Q111, Q112, Q211, Q212 on insulating pads (tabs are drains at ±28 V).
- Q108 / Q208 (BD139, tab = collector) on an insulating pad, clamped to the plastic body of Q111 / Q211 (its own channel's IRFP240).
- Drivers Q109, Q110, Q209, Q210 on the PCB, not on the heatsink (DEC-28).
- Speaker binding posts, rear panel (one red/black pair per channel, 4 mm banana, 19 mm spacing, insulated): wired to J101 / J201 with ≥ 1.5 mm² twisted pairs, red to pin 1 (+), black to pin 2 (−, PGND). Not part of the schematic's nets (Spec §11).
- The VOM1271 drivers U102 / U202 away from the heatsink edge: their output voltage falls with temperature (Calc §13.5).
- The 65 °C thermostat is on the heatsink but wired into the main converter's enable line (§8.1, power-supply stage), not into Stage 4.

## 20. Open points found while making this table (not decided here)

1. **Board partitioning:** closed (Rev. 0.2). Stage 4 is Zone P of the main PCB, which carries every circuit except the power supply (DEC-30, Specifications Rev. 0.5.54 §2.1).
2. **Local ±VPA decoupling at the output stage:** closed (Rev. 0.12): C115 … C118 per channel (§9). Was: no capacitors are specified between `+VPA` / `-VPA` and `PGND` near the drivers and MOSFETs (the simulations used ideal rails; §9.3 only sets ≤ 50 mV p-p ripple at the amplifier). To decide before the layout.
3. **Ratings:** derived in Calculations §14 under derating rules that are still assumptions (no derating requirement yet, Calculations §14.7).
4. **DMMT5401 / DMMT5551 pinout:** taken from the MMDT5401 / MMDT5551 datasheets in `docs/datasheets/`; the DMMT datasheet is still to add (§11).
5. **Speaker terminal J101 / J201:** closed (Rev. 0.2). The speaker-protection switch (§11) sits between `SPK_PRE_x` and the terminal, whose pin 1 is now on `SPK_x`.
6. **`PA_IN_x`:** comes from the front-end output buffer, whose 47 Ω series resistor belongs to the front end (Spec §7.3).
