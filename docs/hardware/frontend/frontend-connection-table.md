# Hi-Fi Stereo Amplifier — Front-End Connection Table (Stages 1–2, graphic and parametric EQ) Rev. 0.9

**Date:** Nov 26, 2026 · **Author:** Cristian Camilo Osorio Mesa · **Status:** design (Stage 1 and Stage 2 simulated alone, front-end round 1 and `run_stage2_iso.py`; graphic EQ simulated, final round `run_geq_cas.py`; parametric EQ simulated, final values `run_peq_c.py`; not built)

**Source:** Hardware Specifications Rev. 0.742 / 0.8 (K-ANA state, §3.1, §10.3) / 0.801 / 0.802 (connector parts, §3.1, §11) / 0.822 (RCA jack and input ESD diodes, §3.1, §11) §2.4, §3.1, §3.4, §4.2, §4.9, §7.3, §11 (circuit and parts), Hardware Design Calculations Rev. 0.742 / 0.822 (§4 ESD diode) §4, §5.1, §5.5 (values, ratings), simulation netlist `simulations/frontend/frontend.py` (topology); graphic EQ: Hardware Specifications Rev. 0.742 §2.4, §4.4, §11, Calculations Rev. 0.742 §15, netlist `simulations/frontend/run_geq_cas.py`; parametric EQ: Hardware Specifications Rev. 0.781 §2.4, §4.5, §11, Calculations Rev. 0.781 §16, netlist `simulations/frontend/run_peq_c.py`, signal relays, mode routing and K-MUTE: Hardware Specifications Rev. 0.82 §3.1, §4.2, §10.3, §11; datasheets in `docs/datasheets/` (OPA1642, OPA1612, TVSD0402ESXF series, RCJ-22 pinouts; Omron G6K `G6K-T1_Datasheet_EN.pdf`). Companion file: `frontend-connection-table.csv` (one row per pin, Drawn / Checked columns). Drawing-step extracts: `docs/hardware/extractions/frontend-step01…15-*.csv` (06–08, 10: graphic EQ; 11–14: parametric EQ; 15: mode-routing relays and K-MUTE; step 09 removed in Rev. 0.7).

**Change history**

- Rev. 0.1 (Nov 20, 2026): first issue; Stage 1 (RCA and jack input networks, jack ×2 stage, input relays K-ANA / K-SRC, Z-buffer) and Stage 2 (preamp with output isolation network), for drawing the schematic. The table is a guide only: the schematic may use other net names, designators and part letters. Nov 21, 2026 (before the first commit, same revision): graphic EQ added (§7–§9: branch filter and decoupling, the ten cascade stages, slider sensing; Hardware Specifications Rev. 0.741 §4.4); net index, ports and open points extended.
- Rev. 0.2 (Nov 21, 2026): open points closed by the author's decisions (Hardware Specifications Rev. 0.742): RF-filter ratings (R402 / R404 1 kΩ 1 % thin film, C402 / C404 220 pF C0G 50 V ±5 %); one dual OPA1642 for both Z-buffer channels; new Z-buffer bias resistors R409 / R509 10 MΩ; graphic-EQ branch filter (bead ≈ 600 Ω at 100 MHz, 47 µF 35 V electrolytic, polarised pins); graphic-EQ capacitor ratings; slider Bourns PTA6044-2210DPB203 with pins 1 / 2 / 3 per gang; slider-reading offset handled in firmware. Still open: connector and relay pin numbers, the K-ANA swap (§12).
- Rev. 0.3 (Nov 21, 2026): parametric EQ added (§10–§12: branch filter and decoupling, the five cascade stages with their state-variable filters and controls, the re-inverter; Hardware Specifications Rev. 0.78 §4.5); net index, ports and open points renumbered and extended (§13–§15); open points 12–14 closed by the author's decisions (Hardware Specifications Rev. 0.781: branch filter and capacitor ratings as the graphic EQ, resistor tolerances, no integrator leak resistor); item 11 (PTD90 pins) open until the datasheet is added.
- Rev. 0.4 (Nov 21, 2026): K-ANA de-energized = jack (Hardware Requirements / Specifications Rev. 0.8, HW-IN-013, HW-MCU-005): K601 NC ↔ NO swapped on both poles (open point 1 closed).
- Rev. 0.5 (Nov 21, 2026): pin numbers from the datasheets (Hardware Specifications Rev. 0.801): RCA jacks Kycon KLPX-0848A-2 (two single jacks J401 / J501 replace the pair J601: 1 sleeve, 2 centre), 3.5 mm jack Switchcraft 35RAPC2BH3 (1 sleeve, 2 ring, 5 tip), Bourns PTD903 / PTD905 (sections R1 … R5, R1 nearest the panel; pins 1 CCW, 2 wiper, 3 CW). Open points 4 (connectors) and 11 closed; relay pins stay open.
- Rev. 0.6 (Nov 21, 2026): the RCA part is no longer selected (Hardware Specifications Rev. 0.802): the KLPX-0848A-2 stays as a candidate (its pins are kept, marked to confirm); the final RCA may be a panel-mount type with a nut. Open point 4 reopened for the RCA.
- Rev. 0.7 (Nov 21, 2026): graphic-EQ slider sensing changed (Hardware Specifications Rev. 0.81): the DC pilot (R709 / R799 / R809 / R899), the wiper capacitors C·b2 and the sense networks R7b7 / R7b8 / C7b5 are removed; each band gets a single-gang sense slider RV9b1 (Bourns PTA6043-2010DPB103) ganged with its audio slider under one knob cap; the REF3030 net `VREF_3V0` is replaced by the filtered 3.3 V `+3V3_SNS` (graphic and parametric sense tracks, VREF+). Drawing step 09 removed (the sense sliders are in steps 06–08).
- Rev. 0.8 (Nov 22, 2026): signal relays chosen (Hardware Specifications Rev. 0.82, CR-40, DEC-13): **Omron G6K-2F-Y 5 VDC** for every signal relay. K601 / K602 get its pin numbers (DS top view: coil 1 + / 8 –, pole 1 NC 2 / COM 3 / NO 4, pole 2 NC 7 / COM 6 / NO 5; open point 4 closed for the relays); the coil supply net `+6V5_RLY` becomes `+5V_RLY` (the G6K takes only its rated 5 V; supply made at control-stage decision 4). New §13: the mode-routing relays K603 K-GIN, K604 K-PIN, K605 K-EQ2, K606 K-EQ1 (Spec §4.2) and K607 K-MUTE (series + shunt, Spec §10.3); `S2_OUT_x`, `GEQ_IN_x`, `GEQ_OUT_x`, `PEQ_IN_x`, `PEQ_OUT_x` become internal nets, new nets `EQSEL_x` and ports `PAD_IN_x`, `VOL_W_x`, `BUF_IN_x`, `K_GIN_DRV` … `K_MUTE_DRV`. Net index, ports and open points renumbered §14–§16; new open point 15. New drawing step 15; steps 01–04, 06, 08, 11, 13 updated (relay pins in their connections).
- Rev. 0.9 (Nov 26, 2026): RCA jack and input ESD diodes chosen (Hardware Specifications Rev. 0.822, author's decision): the RCA pair is one dual jack, **Same Sky RCJ-2232** (X1 white = L, X2 red = R), designator **J601** (shared, both sleeves on pin 1; replaces the single jacks J401 / J501 of the KLPX candidate): pin 3 `RCA_IN_L`, pin 2 `RCA_IN_R`, pin 1 `SGND`. D401 / D501 / D402 / D502 become **Tai-Tech TVSD0402ESXF050-100P** (0402; pins I/O_1 / I/O_2, either orientation), as the Nexperia PESD5V0G1BL is out of stock. Open point 4 closed for the RCA (two checks on a sample remain). Drawing steps 01 and 02 updated.

## 0. How to read this table

- **Scope:** front-end Stage 1 (Hardware Specifications §3.1, §7.3; Rev. 0.5.560, CR-33) and Stage 2 (§4.9; Rev. 0.5.565, CR-34). It ends at the DAC level pad (`DAC_OUT_x`, DAC stage undesigned) and at the Stage 2 output (`S2_OUT_x`), which goes to the mode-routing relays (§13) and, in bypass, the pad. **Graphic EQ (§7–§9):** from the EQ input `GEQ_IN_x` (from K-GIN, §13) through the ten cascade stages to `GEQ_OUT_x` (to K-EQ2, §13), with one single-gang sense slider per band, ganged with the audio slider under one knob cap and read on its own (`GEQ_SNS0…9` to the sense RC filters and multiplexers, control stage; Rev. 0.7). **Parametric EQ (§10–§12):** from `PEQ_IN_x` (from K-PIN, §13) through the five cascade stages and the re-inverter to `PEQ_OUT_x` (to K-EQ2, §13), with the 15 sense gangs to the ports `PEQ_SNS_G0…4`, `PEQ_SNS_Q0…4`, `PEQ_SNS_F0…4` (control stage). **Mode routing and K-MUTE (§13, Rev. 0.8):** the relays K-GIN, K-PIN, K-EQ2, K-EQ1 and K-MUTE; the table stops at the ports to the pad (`PAD_IN_x`), the volume wiper (`VOL_W_x`) and the output buffer (`BUF_IN_x`), not yet designed.
- **Sheets:** one schematic sheet per channel. Designators: **4xx = left**, **5xx = right**, shared parts **6xx** (connectors, relays, dual op-amps, decoupling). Dual op-amps: section A on the L sheet, section B on the R sheet, supply pins with the decoupling on the L sheet. Relays: pole 1 on the L sheet, pole 2 on the R sheet, coil on the L sheet. Match the part letters to your library. Designators 4xx–6xx are new (Stage 4 uses 1xx–3xx). **Graphic EQ: 7xx = left, 8xx = right, 9xx = shared, band-coded:** the middle digit is the band (0 = 31.5 Hz … 9 = 16 kHz), the last digit the part's job in the stage (R·b1 R\_IN, R·b2 R\_F, R·b3 R\_B, R·b4 / R·b5 / R·b6 MFB R1 / R2 / R3, C·b1 C\_F, C·b3 / C·b4 MFB C1 / C2; U9b1 summing OPA1612, U9b2 band-pass OPA1642, RV9b0 audio slider, RV9b1 sense slider, C9b1…C9b8 their decoupling; R790 R\_iso; numbers ·b2, ·b7, ·b8, ·b5 and R709 / R799 were the DC-pilot parts, removed in Rev. 0.7). Sliders: gang A on the L sheet, gang B on the R sheet. **Parametric EQ: 1bnn = left, 2bnn = right, 3bnn = shared, band-coded:** b = band (0 Bass … 4 Higher; 5 = re-inverter; 9 = branch filter), nn the part's job (R·b01 R\_IN, R·b02 R\_F, R·b03 R\_B, R·b04 / R·b05 R\_d, R·b06 R\_bq, R·b07 R\_Lq, R·b08 R5, R·b09 R4, R·b10 / R·b12 R\_bf, R·b11 / R·b13 R\_i; C·b01 C\_F, C·b02 C1, C·b03 C2; U3b01 A0 OPA1612, U3b02 A1, U3b03 A2, U3b04 A3 OPA1642; RV3b01 gain, RV3b02 Q, RV3b03 frequency pot; C3b01 … C3b16 their decoupling). Pots: the L-channel sections and the sense section on the L sheet, the R-channel sections on the R sheet.
- **Zones:** RCA network (§2) in Zone S at the rear panel; jack network and ×2 stage (§3) at the jack (front panel, Zone A, DEC-24); relays, Stage 1, Stage 2 and both EQs in Zone A (Spec §2.1); the sliders and the parametric-EQ pots on the front panel.
- **Net labels:** channel nets end in `_L` / `_R`; the table shows `NAME_x` and `Ref L / Ref R`. Global nets: `SGND` (signal ground), `+17V`, `-17V` (Zone A front-end rails from the local LDOs, Spec §2.4; the same nets feed the Stage 4 DC servo), `+17V_GEQ`, `-17V_GEQ`, `+17V_PEQ`, `-17V_PEQ` (the graphic- and parametric-EQ branches after their ferrite filters), `+3V3_SNS` (filtered 3.3 V for the sense tracks and the ADC's VREF+, control stage decision 7; was the REF3030 net `VREF_3V0` up to Rev. 0.6), `+5V_RLY` (5 V relay-coil supply, made from the +6.5 V branch at control-stage decision 4; never an analog rail, Spec §2.4; was `+6V5_RLY` up to Rev. 0.7).
- **Pin numbers:** SOIC-8 OPA1642 / OPA1612 standard dual pinout (DS): 1 OUT A, 2 –IN A, 3 +IN A, 4 V–, 5 +IN B, 6 –IN B, 7 OUT B, 8 V+. 0402 Tai-Tech TVSD0402ESXF050-100P (Rev. 0.9; was the Nexperia PESD5V0G1BL): 1 I/O_1, 2 I/O_2 (bidirectional, either orientation). Film and ceramic capacitors and resistors: 1 / 2 (no polarity). RCA: one dual jack, Same Sky RCJ-2232 (Rev. 0.9, DS): 1 both sleeves, 2 X2 centre (R, red), 3 X1 centre (L, white); which of the two stacked jacks is X1 is not in the drawing (confirm on a sample); 3.5 mm jack Switchcraft 35RAPC2BH3: 1 sleeve, 2 ring, 5 tip (DS). Relays Omron G6K-2F-Y (DS top view, Rev. 0.8): 1 coil +, 8 coil – (polarized), pole 1 NC 2 / COM 3 / NO 4, pole 2 NC 7 / COM 6 / NO 5; references written `K601.3` etc. Sliders (PTA6044, DS schematic): pins 1 / 2 / 3 per gang, written A-1 … A-3 (gang A, L) and B-1 … B-3 (gang B, R). Rotary pots PTD903 / PTD905 (DS): written R1-1 … R5-3, section R1 nearest the mounting surface, pins 1 CCW end, 2 wiper, 3 CW end (the 1–2 voltage rises clockwise). Ferrite beads: 1 / 2. Electrolytic capacitors: + / –.
- **Relay states (Spec Rev. 0.8 §3.1, §3.4, §10.3):** K-ANA de-energized (NC) = **jack**, energized (NO) = RCA (HW-IN-013 MOD, Rev. 0.8; swapped in Rev. 0.4 of this table); K-SRC de-energized (NC) = analog, energized (NO) = DAC. Mode routing and K-MUTE (Spec Rev. 0.82 §4.2, §10.3; §13): K-GIN / K-PIN de-energized = EQ input grounded, energized = `S2_OUT_x`; K-EQ2 de-energized = graphic output, energized = parametric; K-EQ1 de-energized = bypass (`S2_OUT_x`), energized = `EQSEL_x`; K-MUTE de-energized = buffer input grounded (muted), energized = volume wiper.
- **Ratings** come from Hardware Specifications §3.1, §4.9, §11 and Calculations §4, §5.5. Where the Specifications set no tolerance or voltage rating (RF-filter 1 kΩ and 220 pF), the table says so; they are set in a later revision.
- **Connects to** lists the other pins of the same net on the L sheet (the R sheet is the same with 5xx; for shared parts, section B / pole 2 pins list the R-sheet pins).
- **L / R columns** (the CSV's *Drawn* column): tick when that pin is drawn on the L or R sheet; "—" when the pin does not exist on that sheet. The CSV's *Checked* column is for the review of the drawn sheet.

## 1. Supplies and decoupling (Zone A, ±17 V)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C601 | Capacitor X7R (decoupling, U601 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4, §4.9) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C602 | Capacitor X7R (bulk, U601 +17V) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C603 | Capacitor X7R (decoupling, U601 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4, §4.9) | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C604 | Capacitor X7R (bulk, U601 -17V) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C605 | Capacitor X7R (decoupling, U602 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4, §4.9) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C606 | Capacitor X7R (bulk, U602 +17V) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C607 | Capacitor X7R (decoupling, U602 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4, §4.9) | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C608 | Capacitor X7R (bulk, U602 -17V) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C609 | Capacitor X7R (decoupling, U603 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4, §4.9) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C610 | Capacitor X7R (bulk, U603 +17V) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C611 | Capacitor X7R (decoupling, U603 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4, §4.9) | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C612 | Capacitor X7R (bulk, U603 -17V) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |

## 2. RCA input network (Zone S)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| J601 | Dual RCA jack, Same Sky RCJ-2232 (X1 white = L, X2 red = R), right angle, PCB mount, stacked, mounting tab for the rear panel (Spec §3.1, §11, Rev. 0.822) | Rear panel, Zone S, insulated from chassis (tab screwed to the panel, metal barrel clear of the panel hole); DS: pin 1 both sleeves (common), 2 X2 centre, 3 X1 centre; which jack (top A / bottom B) is X1: confirm on a sample | 3 | X1 centre (L) | `RCA_IN_L` | D401.1, C401.1 | [ ] | — |
|  |  |  | 1 | Sleeves (common) | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | X2 centre (R) | `RCA_IN_R` | D501.1, C501.1 | — | [ ] |
| D401 / D501 | ESD diode, Tai-Tech TVSD0402ESXF050-100P (0402, bidirectional) | V_RWM 5 V, I_R ≤ 80 nA, C 10 pF typ (no max in the DS; ≤ 18 pF assumed, Calc §4), V_CL ≤ 12 V at 8 kV contact, IEC 61000-4-2 level 4, ±30 kV (HW-IN-016); at the connector, before the capacitor | 1 | I/O_1 | `RCA_IN_x` | J601.3 / J601.2, C401.1 | [ ] | [ ] |
|  |  |  | 2 | I/O_2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C401 / C501 | Capacitor, polypropylene film (DC block) | 4.7 µF, ≥ 50 V (HW-IN-015: 0.34 Hz with the 100 kΩ) | 1 | 1 | `RCA_IN_x` | J601.3 / J601.2, D401.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `RCA_DC_x` | R401.1, R402.1 | [ ] | [ ] |
| R401 / R501 | Resistor (input resistor) | 100 kΩ 1 % (Calc §4; ≤ 2.83 V peak, negligible power) | 1 | 1 | `RCA_DC_x` | C401.2, R402.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R402 / R502 | Resistor (RF filter, series) | 1 kΩ 1 %, thin film, 0603 (Rev. 2.0 value; ratings Spec Rev. 0.742) | 1 | 1 | `RCA_DC_x` | C401.2, R401.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `RCA_RF_x` | C402.1, K601.4 | [ ] | [ ] |
| C402 / C502 | Capacitor C0G (RF filter, shunt) | 220 pF C0G, 50 V, ±5 %, 0603 (f_c 723 kHz ± 6 %; ratings Spec Rev. 0.742) | 1 | 1 | `RCA_RF_x` | R402.2, K601.4 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |

## 3. Jack input network and ×2 stage (Zone A, front panel)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| J602 | 3.5 mm stereo jack, Switchcraft 35RAPC2BH3 (horizontal, no switch contacts), M6 × 0.5 threaded bushing with knurled nut (Spec §3.1, §11, Rev. 0.801) | Front panel (DEC-24) with a nylon insulating shoulder-washer kit (bushing insulated from the chassis); DS: pin 1 sleeve, 2 ring, 5 tip | 5 | Tip (L) | `JACK_IN_L` | D402.1, C403.1 | [ ] | — |
|  |  |  | 1 | Sleeve | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | Ring (R) | `JACK_IN_R` | D502.1, C503.1 | — | [ ] |
| D402 / D502 | ESD diode, Tai-Tech TVSD0402ESXF050-100P (0402, bidirectional) | As D401; on tip (L) and ring (R), at the jack, before the capacitor | 1 | I/O_1 | `JACK_IN_x` | J602.5, C403.1 | [ ] | [ ] |
|  |  |  | 2 | I/O_2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C403 / C503 | Capacitor, polypropylene film (DC block) | 4.7 µF, ≥ 50 V | 1 | 1 | `JACK_IN_x` | J602.5, D402.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `JACK_DC_x` | R403.1, R404.1 | [ ] | [ ] |
| R403 / R503 | Resistor (input resistor) | 100 kΩ 1 % | 1 | 1 | `JACK_DC_x` | C403.2, R404.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R404 / R504 | Resistor (RF filter, series) | 1 kΩ (as R402) | 1 | 1 | `JACK_DC_x` | C403.2, R403.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `JACK_RF_x` | C404.1, U601.3 | [ ] | [ ] |
| C404 / C504 | Capacitor C0G (RF filter, shunt) | 220 pF C0G (as C402) | 1 | 1 | `JACK_RF_x` | R404.2, U601.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U601 | Op-amp, dual OPA1642 (SOIC-8), jack ×2 stage: section A = L, section B = R (Spec §3.1, §7.3) | Non-inverting ×2 (+6.0 dB, HW-IN-014); ±17 V | 3 | +IN A | `JACK_RF_L` | R404.2, C404.1 | [ ] | — |
|  |  |  | 2 | –IN A | `JACK_FB_L` | R405.2, R406.1 | [ ] | — |
|  |  |  | 1 | OUT A | `JACK_OUT_L` | R405.1, K601.2 | [ ] | — |
|  |  |  | 5 | +IN B | `JACK_RF_R` | R504.2, C504.1 | — | [ ] |
|  |  |  | 6 | –IN B | `JACK_FB_R` | R505.2, R506.1 | — | [ ] |
|  |  |  | 7 | OUT B | `JACK_OUT_R` | R505.1, K601.7 | — | [ ] |
|  |  |  | 8 | V+ | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V` | global net (see net index) | [ ] | — |
| R405 / R505 | Resistor (jack stage Rf) | 1 kΩ 0.1 %, thin film (HW-IN-014) | 1 | 1 | `JACK_OUT_x` | U601.1, K601.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `JACK_FB_x` | U601.2, R406.1 | [ ] | [ ] |
| R406 / R506 | Resistor (jack stage Rg) | 1 kΩ 0.1 %, thin film | 1 | 1 | `JACK_FB_x` | U601.2, R405.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |

## 4. Input relays K-ANA and K-SRC

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K601 | Relay K-ANA (RCA / jack, HW-IN-013); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `JACK_OUT_L` | U601.1, R405.1 | [ ] | — |
|  |  |  | 4 | NO 1 | `RCA_RF_L` | R402.2, C402.1 | [ ] | — |
|  |  |  | 3 | COM 1 | `ANA_L` | K602.2 | [ ] | — |
|  |  |  | 7 | NC 2 | `JACK_OUT_R` | U601.7, R505.1 | — | [ ] |
|  |  |  | 5 | NO 2 | `RCA_RF_R` | R502.2, C502.1 | — | [ ] |
|  |  |  | 6 | COM 2 | `ANA_R` | K602.7 | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_ANA_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |
| K602 | Relay K-SRC (analog / DAC, HW-IN-010); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `ANA_L` | K601.3 | [ ] | — |
|  |  |  | 4 | NO 1 | `DAC_OUT_L` | port to the DAC level pad (DAC stage, undesigned, Spec §3.4) | [ ] | — |
|  |  |  | 3 | COM 1 | `S1_IN_L` | U602.3, R409.1 | [ ] | — |
|  |  |  | 7 | NC 2 | `ANA_R` | K601.6 | — | [ ] |
|  |  |  | 5 | NO 2 | `DAC_OUT_R` | port to the DAC level pad (DAC stage, undesigned, Spec §3.4) | — | [ ] |
|  |  |  | 6 | COM 2 | `S1_IN_R` | U602.5, R509.1 | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_SRC_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |

## 5. Stage 1 Z-buffer

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U602 | Op-amp, dual OPA1642 (SOIC-8), Stage 1 Z-buffer: section A = L, section B = R (Spec §7.3) | Unity-gain follower; clips at +13.5 V / −16.5 V (Calc §5.1); ±17 V | 3 | +IN A | `S1_IN_L` | K602.3, R409.1 | [ ] | — |
|  |  |  | 2 | –IN A | `S1_OUT_L` | U602.1, U603.3 | [ ] | — |
|  |  |  | 1 | OUT A | `S1_OUT_L` | U602.2, U603.3 | [ ] | — |
|  |  |  | 5 | +IN B | `S1_IN_R` | K602.6, R509.1 | — | [ ] |
|  |  |  | 6 | –IN B | `S1_OUT_R` | U602.7, U603.5 | — | [ ] |
|  |  |  | 7 | OUT B | `S1_OUT_R` | U602.6, U603.5 | — | [ ] |
|  |  |  | 8 | V+ | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V` | global net (see net index) | [ ] | — |
| R409 / R509 | Resistor (Z-buffer input bias) | 10 MΩ 1 %, 0603 (holds the input while K-SRC transfers; Spec §3.1, Rev. 0.742) | 1 | 1 | `S1_IN_x` | K602.3, U602.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |

## 6. Stage 2 preamp

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U603 | Op-amp, dual OPA1612 (SOIC-8), Stage 2 preamp: section A = L, section B = R (Spec §4.9) | Follower ×1 with output isolation network; ±17 V | 3 | +IN A | `S1_OUT_L` | U602.2, U602.1 | [ ] | — |
|  |  |  | 2 | –IN A | `S2_FB_L` | R408.2, C405.2 | [ ] | — |
|  |  |  | 1 | OUT A | `S2_OA_L` | R407.1, C405.1 | [ ] | — |
|  |  |  | 5 | +IN B | `S1_OUT_R` | U602.6, U602.7 | — | [ ] |
|  |  |  | 6 | –IN B | `S2_FB_R` | R508.2, C505.2 | — | [ ] |
|  |  |  | 7 | OUT B | `S2_OA_R` | R507.1, C505.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V` | global net (see net index) | [ ] | — |
| R407 / R507 | Resistor (R_iso) | 47 Ω 1 %, thin film, ≥ 0.1 W (15.7 mW worst case, Calc §5.5) | 1 | 1 | `S2_OA_x` | U603.1, C405.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `S2_OUT_x` | R408.1, K603.4, K604.4, K606.2 | [ ] | [ ] |
| R408 / R508 | Resistor (R_f, feedback from the load side) | 100 Ω 1 %, thin film | 1 | 1 | `S2_OUT_x` | R407.2, K603.4, K604.4, K606.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `S2_FB_x` | U603.2, C405.2 | [ ] | [ ] |
| C405 / C505 | Capacitor C0G (C_f, HF feedback ahead of R_iso) | 4.7 nF C0G, 50 V, 5 % | 1 | 1 | `S2_OA_x` | U603.1, R407.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `S2_FB_x` | U603.2, R408.2 | [ ] | [ ] |

## 7. Graphic EQ — supplies and decoupling (Zone A, ±17 V)

Spec §2.4: every op-amp package gets 100 nF plus 10 µF per rail, and each EQ block a ferrite-plus-capacitor branch filter. The 20 graphic-EQ packages (U9b1, U9b2) are fed from `+17V_GEQ` / `-17V_GEQ` after FB901 / FB902. Their supply pins and decoupling are on the L sheet.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FB901 | Ferrite bead (graphic-EQ branch filter, +17 V) | ≈ 600 Ω at 100 MHz, ≥ 1 A, R_DC ≤ 0.1 Ω, 0805 / 1206 (Spec §2.4, Rev. 0.742; load 108 mA typ / 136 mA max quiescent, Calc §15.5) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `+17V_GEQ` | global net (see net index) | [ ] | — |
| C900 | Capacitor, aluminium electrolytic, polarised (graphic-EQ branch filter, +17V_GEQ bulk) | 47 µF 35 V low-ESR (Spec §2.4, Rev. 0.742); + to +17V_GEQ | + | + | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | – | – | `SGND` | global net (see net index) | [ ] | — |
| FB902 | Ferrite bead (graphic-EQ branch filter, −17 V) | As FB901 | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `-17V_GEQ` | global net (see net index) | [ ] | — |
| C909 | Capacitor, aluminium electrolytic, polarised (graphic-EQ branch filter, -17V_GEQ bulk) | 47 µF 35 V low-ESR (as C900); + to SGND, – to -17V_GEQ | + | + | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | – | – | `-17V_GEQ` | global net (see net index) | [ ] | — |
| C901 | Capacitor X7R (decoupling, U901 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C902 | Capacitor X7R (bulk, U901 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C903 | Capacitor X7R (decoupling, U901 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C904 | Capacitor X7R (bulk, U901 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C905 | Capacitor X7R (decoupling, U902 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C906 | Capacitor X7R (bulk, U902 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C907 | Capacitor X7R (decoupling, U902 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C908 | Capacitor X7R (bulk, U902 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C911 | Capacitor X7R (decoupling, U911 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C912 | Capacitor X7R (bulk, U911 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C913 | Capacitor X7R (decoupling, U911 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C914 | Capacitor X7R (bulk, U911 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C915 | Capacitor X7R (decoupling, U912 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C916 | Capacitor X7R (bulk, U912 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C917 | Capacitor X7R (decoupling, U912 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C918 | Capacitor X7R (bulk, U912 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C921 | Capacitor X7R (decoupling, U921 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C922 | Capacitor X7R (bulk, U921 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C923 | Capacitor X7R (decoupling, U921 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C924 | Capacitor X7R (bulk, U921 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C925 | Capacitor X7R (decoupling, U922 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C926 | Capacitor X7R (bulk, U922 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C927 | Capacitor X7R (decoupling, U922 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C928 | Capacitor X7R (bulk, U922 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C931 | Capacitor X7R (decoupling, U931 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C932 | Capacitor X7R (bulk, U931 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C933 | Capacitor X7R (decoupling, U931 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C934 | Capacitor X7R (bulk, U931 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C935 | Capacitor X7R (decoupling, U932 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C936 | Capacitor X7R (bulk, U932 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C937 | Capacitor X7R (decoupling, U932 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C938 | Capacitor X7R (bulk, U932 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C941 | Capacitor X7R (decoupling, U941 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C942 | Capacitor X7R (bulk, U941 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C943 | Capacitor X7R (decoupling, U941 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C944 | Capacitor X7R (bulk, U941 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C945 | Capacitor X7R (decoupling, U942 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C946 | Capacitor X7R (bulk, U942 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C947 | Capacitor X7R (decoupling, U942 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C948 | Capacitor X7R (bulk, U942 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C951 | Capacitor X7R (decoupling, U951 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C952 | Capacitor X7R (bulk, U951 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C953 | Capacitor X7R (decoupling, U951 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C954 | Capacitor X7R (bulk, U951 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C955 | Capacitor X7R (decoupling, U952 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C956 | Capacitor X7R (bulk, U952 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C957 | Capacitor X7R (decoupling, U952 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C958 | Capacitor X7R (bulk, U952 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C961 | Capacitor X7R (decoupling, U961 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C962 | Capacitor X7R (bulk, U961 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C963 | Capacitor X7R (decoupling, U961 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C964 | Capacitor X7R (bulk, U961 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C965 | Capacitor X7R (decoupling, U962 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C966 | Capacitor X7R (bulk, U962 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C967 | Capacitor X7R (decoupling, U962 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C968 | Capacitor X7R (bulk, U962 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C971 | Capacitor X7R (decoupling, U971 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C972 | Capacitor X7R (bulk, U971 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C973 | Capacitor X7R (decoupling, U971 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C974 | Capacitor X7R (bulk, U971 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C975 | Capacitor X7R (decoupling, U972 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C976 | Capacitor X7R (bulk, U972 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C977 | Capacitor X7R (decoupling, U972 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C978 | Capacitor X7R (bulk, U972 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C981 | Capacitor X7R (decoupling, U981 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C982 | Capacitor X7R (bulk, U981 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C983 | Capacitor X7R (decoupling, U981 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C984 | Capacitor X7R (bulk, U981 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C985 | Capacitor X7R (decoupling, U982 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C986 | Capacitor X7R (bulk, U982 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C987 | Capacitor X7R (decoupling, U982 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C988 | Capacitor X7R (bulk, U982 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C991 | Capacitor X7R (decoupling, U991 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C992 | Capacitor X7R (bulk, U991 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C993 | Capacitor X7R (decoupling, U991 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C994 | Capacitor X7R (bulk, U991 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C995 | Capacitor X7R (decoupling, U992 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C996 | Capacitor X7R (bulk, U992 +17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C997 | Capacitor X7R (decoupling, U992 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C998 | Capacitor X7R (bulk, U992 -17V_GEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |

## 8. Graphic EQ — cascade stages (31.5 Hz → 16 kHz, Spec §4.4)

Ten identical stages per channel in signal order; stage b takes `GEQ_Y(b−1)_x` (stage 0: `GEQ_IN_x`) and gives `GEQ_Yb_x`. Summing amplifier: R\_IN from the stage input, R\_F and C\_F from its output, R\_B from the band-pass output into `GEQ_SJb_x`. Slider track from the stage input (end 1, cut) to the stage output (end 3, boost); the wiper `GEQ_Wb_x` drives the MFB band-pass directly (C\_W and the DC pilot removed in Rev. 0.7 of this table, Spec Rev. 0.81). MFB: R1 from `GEQ_Wb_x` to `GEQ_Mb_x`, R2 to SGND, C1 to the output `GEQ_Bb_x`, C2 to –IN `GEQ_Nb_x`, R3 from the output to –IN. Ten inverting stages: non-inverting overall. Stage 9 drives `GEQ_OUT_x` through R\_iso (R790). Each band's sense slider RV9b1 (single gang, under the same knob cap as RV9b0) is a divider from SGND to `+3V3_SNS`, wiper to the sense port `GEQ_SNSb` (L sheet); it has no connection to the audio. Values (Calculations §15.2):

| Stage (band) | C1 = C2 | R1 = R2 | R3 | f₀ nominal (error) | Designators L / R / shared |
| --- | --- | --- | --- | --- | --- |
| 0 (31.5 Hz) | 220 nF film | 23.2 kΩ | 46.4 kΩ | 31.18 Hz (−1.0 %) | R701…R706, C701…C704 / R801…R806, C801…C804 / U901, U902, RV900 |
| 1 (63 Hz) | 110 nF film | 23.2 kΩ | 46.4 kΩ | 62.36 Hz (−1.0 %) | R711…R716, C711…C714 / R811…R816, C811…C814 / U911, U912, RV910 |
| 2 (125 Hz) | 56 nF film | 22.6 kΩ | 45.3 kΩ | 125.6 Hz (+0.5 %) | R721…R726, C721…C724 / R821…R826, C821…C824 / U921, U922, RV920 |
| 3 (250 Hz) | 30 nF film | 21.0 kΩ | 42.2 kΩ | 252.0 Hz (+0.8 %) | R731…R736, C731…C734 / R831…R836, C831…C834 / U931, U932, RV930 |
| 4 (500 Hz) | 15 nF C0G | 21.0 kΩ | 42.2 kΩ | 504.1 Hz (+0.8 %) | R741…R746, C741…C744 / R841…R846, C841…C844 / U941, U942, RV940 |
| 5 (1 kHz) | 7.5 nF C0G | 21.0 kΩ | 42.2 kΩ | 1008 Hz (+0.8 %) | R751…R756, C751…C754 / R851…R856, C851…C854 / U951, U952, RV950 |
| 6 (2 kHz) | 3.6 nF C0G | 22.1 kΩ | 44.2 kΩ | 2000 Hz (0.0 %) | R761…R766, C761…C764 / R861…R866, C861…C864 / U961, U962, RV960 |
| 7 (4 kHz) | 1.8 nF C0G | 22.1 kΩ | 44.2 kΩ | 4001 Hz (0.0 %) | R771…R776, C771…C774 / R871…R876, C871…C874 / U971, U972, RV970 |
| 8 (8 kHz) | 910 pF C0G | 22.1 kΩ | 44.2 kΩ | 7914 Hz (−1.1 %) | R781…R786, C781…C784 / R881…R886, C881…C884 / U981, U982, RV980 |
| 9 (16 kHz) | 470 pF C0G | 21.0 kΩ | 42.2 kΩ | 16.09 kHz (+0.5 %) | R791…R796, C791…C794 / R891…R896, C891…C894 / U991, U992, RV990 |

### 8.0 Stage 0 — 31.5 Hz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U901 | Op-amp, dual OPA1612 (SOIC-8), stage 0 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ0_L` | R701.2, R702.2, C701.2, R703.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y0_L` | R702.1, C701.1, RV900.A-3, R711.1, RV910.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ0_R` | R801.2, R802.2, C801.2, R803.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y0_R` | R802.1, C801.1, RV900.B-3, R811.1, RV910.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R701 / R801 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_IN_x` | RV900.A-1, K603.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R702.2, C701.2, R703.2 | [ ] | [ ] |
| R702 / R802 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y0_x` | U901.1, C701.1, RV900.A-3, R711.1, RV910.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, C701.2, R703.2 | [ ] | [ ] |
| C701 / C801 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y0_x` | U901.1, R702.1, RV900.A-3, R711.1, RV910.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, R702.2, R703.2 | [ ] | [ ] |
| R703 / R803 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B0_x` | C703.2, R706.1, U902.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, R702.2, C701.2 | [ ] | [ ] |
| RV900 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 31.5 Hz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_IN_L` | R701.1, K603.3 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W0_L` | R704.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y0_L` | U901.1, R702.1, C701.1, R711.1, RV910.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_IN_R` | R801.1, K603.6 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W0_R` | R804.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y0_R` | U901.7, R802.1, C801.1, R811.1, RV910.B-1 | — | [ ] |
| R704 / R804 | Resistor (MFB R1, input from the slider wiper) | 23.2 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W0_x` | RV900.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M0_x` | R705.1, C703.1, C704.1 | [ ] | [ ] |
| RV901 | Sense slider Bourns PTA6043-2010DPB103, single gang, 31.5 Hz band (L sheet), ganged with RV900 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS0` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R705 / R805 | Resistor (MFB R2, to ground) | 23.2 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M0_x` | R704.2, C703.1, C704.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C703 / C803 | Capacitor, polypropylene film (MFB C1, to the band-pass output) | 220 nF polypropylene film 63 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M0_x` | R704.2, R705.1, C704.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B0_x` | R703.1, R706.1, U902.1 | [ ] | [ ] |
| C704 / C804 | Capacitor, polypropylene film (MFB C2, to –IN) | 220 nF polypropylene film 63 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M0_x` | R704.2, R705.1, C703.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N0_x` | R706.2, U902.2 | [ ] | [ ] |
| R706 / R806 | Resistor (MFB R3, feedback) | 46.4 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B0_x` | R703.1, C703.2, U902.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N0_x` | C704.2, U902.2 | [ ] | [ ] |
| U902 | Op-amp, dual OPA1642 (SOIC-8), stage 0 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 31.18 Hz (nominal −1.0 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N0_L` | C704.2, R706.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B0_L` | R703.1, C703.2, R706.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N0_R` | C804.2, R806.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B0_R` | R803.1, C803.2, R806.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.1 Stage 1 — 63 Hz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U911 | Op-amp, dual OPA1612 (SOIC-8), stage 1 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ1_L` | R711.2, R712.2, C711.2, R713.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y1_L` | R712.1, C711.1, RV910.A-3, R721.1, RV920.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ1_R` | R811.2, R812.2, C811.2, R813.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y1_R` | R812.1, C811.1, RV910.B-3, R821.1, RV920.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R711 / R811 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y0_x` | U901.1, R702.1, C701.1, RV900.A-3, RV910.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ1_x` | U911.2, R712.2, C711.2, R713.2 | [ ] | [ ] |
| R712 / R812 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y1_x` | U911.1, C711.1, RV910.A-3, R721.1, RV920.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ1_x` | U911.2, R711.2, C711.2, R713.2 | [ ] | [ ] |
| C711 / C811 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y1_x` | U911.1, R712.1, RV910.A-3, R721.1, RV920.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ1_x` | U911.2, R711.2, R712.2, R713.2 | [ ] | [ ] |
| R713 / R813 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B1_x` | C713.2, R716.1, U912.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ1_x` | U911.2, R711.2, R712.2, C711.2 | [ ] | [ ] |
| RV910 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 63 Hz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y0_L` | U901.1, R702.1, C701.1, RV900.A-3, R711.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W1_L` | R714.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y1_L` | U911.1, R712.1, C711.1, R721.1, RV920.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y0_R` | U901.7, R802.1, C801.1, RV900.B-3, R811.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W1_R` | R814.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y1_R` | U911.7, R812.1, C811.1, R821.1, RV920.B-1 | — | [ ] |
| R714 / R814 | Resistor (MFB R1, input from the slider wiper) | 23.2 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W1_x` | RV910.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M1_x` | R715.1, C713.1, C714.1 | [ ] | [ ] |
| RV911 | Sense slider Bourns PTA6043-2010DPB103, single gang, 63 Hz band (L sheet), ganged with RV910 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS1` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R715 / R815 | Resistor (MFB R2, to ground) | 23.2 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M1_x` | R714.2, C713.1, C714.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C713 / C813 | Capacitor, polypropylene film (MFB C1, to the band-pass output) | 110 nF polypropylene film 63 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M1_x` | R714.2, R715.1, C714.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B1_x` | R713.1, R716.1, U912.1 | [ ] | [ ] |
| C714 / C814 | Capacitor, polypropylene film (MFB C2, to –IN) | 110 nF polypropylene film 63 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M1_x` | R714.2, R715.1, C713.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N1_x` | R716.2, U912.2 | [ ] | [ ] |
| R716 / R816 | Resistor (MFB R3, feedback) | 46.4 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B1_x` | R713.1, C713.2, U912.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N1_x` | C714.2, U912.2 | [ ] | [ ] |
| U912 | Op-amp, dual OPA1642 (SOIC-8), stage 1 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 62.36 Hz (nominal −1.0 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N1_L` | C714.2, R716.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B1_L` | R713.1, C713.2, R716.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N1_R` | C814.2, R816.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B1_R` | R813.1, C813.2, R816.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.2 Stage 2 — 125 Hz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U921 | Op-amp, dual OPA1612 (SOIC-8), stage 2 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ2_L` | R721.2, R722.2, C721.2, R723.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y2_L` | R722.1, C721.1, RV920.A-3, R731.1, RV930.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ2_R` | R821.2, R822.2, C821.2, R823.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y2_R` | R822.1, C821.1, RV920.B-3, R831.1, RV930.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R721 / R821 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y1_x` | U911.1, R712.1, C711.1, RV910.A-3, RV920.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ2_x` | U921.2, R722.2, C721.2, R723.2 | [ ] | [ ] |
| R722 / R822 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y2_x` | U921.1, C721.1, RV920.A-3, R731.1, RV930.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ2_x` | U921.2, R721.2, C721.2, R723.2 | [ ] | [ ] |
| C721 / C821 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y2_x` | U921.1, R722.1, RV920.A-3, R731.1, RV930.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ2_x` | U921.2, R721.2, R722.2, R723.2 | [ ] | [ ] |
| R723 / R823 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B2_x` | C723.2, R726.1, U922.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ2_x` | U921.2, R721.2, R722.2, C721.2 | [ ] | [ ] |
| RV920 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 125 Hz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y1_L` | U911.1, R712.1, C711.1, RV910.A-3, R721.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W2_L` | R724.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y2_L` | U921.1, R722.1, C721.1, R731.1, RV930.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y1_R` | U911.7, R812.1, C811.1, RV910.B-3, R821.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W2_R` | R824.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y2_R` | U921.7, R822.1, C821.1, R831.1, RV930.B-1 | — | [ ] |
| R724 / R824 | Resistor (MFB R1, input from the slider wiper) | 22.6 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W2_x` | RV920.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M2_x` | R725.1, C723.1, C724.1 | [ ] | [ ] |
| RV921 | Sense slider Bourns PTA6043-2010DPB103, single gang, 125 Hz band (L sheet), ganged with RV920 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS2` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R725 / R825 | Resistor (MFB R2, to ground) | 22.6 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M2_x` | R724.2, C723.1, C724.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C723 / C823 | Capacitor, polypropylene film (MFB C1, to the band-pass output) | 56 nF polypropylene film 63 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M2_x` | R724.2, R725.1, C724.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B2_x` | R723.1, R726.1, U922.1 | [ ] | [ ] |
| C724 / C824 | Capacitor, polypropylene film (MFB C2, to –IN) | 56 nF polypropylene film 63 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M2_x` | R724.2, R725.1, C723.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N2_x` | R726.2, U922.2 | [ ] | [ ] |
| R726 / R826 | Resistor (MFB R3, feedback) | 45.3 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B2_x` | R723.1, C723.2, U922.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N2_x` | C724.2, U922.2 | [ ] | [ ] |
| U922 | Op-amp, dual OPA1642 (SOIC-8), stage 2 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 125.6 Hz (nominal +0.5 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N2_L` | C724.2, R726.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B2_L` | R723.1, C723.2, R726.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N2_R` | C824.2, R826.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B2_R` | R823.1, C823.2, R826.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.3 Stage 3 — 250 Hz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U931 | Op-amp, dual OPA1612 (SOIC-8), stage 3 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ3_L` | R731.2, R732.2, C731.2, R733.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y3_L` | R732.1, C731.1, RV930.A-3, R741.1, RV940.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ3_R` | R831.2, R832.2, C831.2, R833.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y3_R` | R832.1, C831.1, RV930.B-3, R841.1, RV940.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R731 / R831 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y2_x` | U921.1, R722.1, C721.1, RV920.A-3, RV930.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ3_x` | U931.2, R732.2, C731.2, R733.2 | [ ] | [ ] |
| R732 / R832 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y3_x` | U931.1, C731.1, RV930.A-3, R741.1, RV940.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ3_x` | U931.2, R731.2, C731.2, R733.2 | [ ] | [ ] |
| C731 / C831 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y3_x` | U931.1, R732.1, RV930.A-3, R741.1, RV940.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ3_x` | U931.2, R731.2, R732.2, R733.2 | [ ] | [ ] |
| R733 / R833 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B3_x` | C733.2, R736.1, U932.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ3_x` | U931.2, R731.2, R732.2, C731.2 | [ ] | [ ] |
| RV930 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 250 Hz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y2_L` | U921.1, R722.1, C721.1, RV920.A-3, R731.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W3_L` | R734.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y3_L` | U931.1, R732.1, C731.1, R741.1, RV940.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y2_R` | U921.7, R822.1, C821.1, RV920.B-3, R831.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W3_R` | R834.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y3_R` | U931.7, R832.1, C831.1, R841.1, RV940.B-1 | — | [ ] |
| R734 / R834 | Resistor (MFB R1, input from the slider wiper) | 21.0 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W3_x` | RV930.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M3_x` | R735.1, C733.1, C734.1 | [ ] | [ ] |
| RV931 | Sense slider Bourns PTA6043-2010DPB103, single gang, 250 Hz band (L sheet), ganged with RV930 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS3` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R735 / R835 | Resistor (MFB R2, to ground) | 21.0 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M3_x` | R734.2, C733.1, C734.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C733 / C833 | Capacitor, polypropylene film (MFB C1, to the band-pass output) | 30 nF polypropylene film 63 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M3_x` | R734.2, R735.1, C734.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B3_x` | R733.1, R736.1, U932.1 | [ ] | [ ] |
| C734 / C834 | Capacitor, polypropylene film (MFB C2, to –IN) | 30 nF polypropylene film 63 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M3_x` | R734.2, R735.1, C733.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N3_x` | R736.2, U932.2 | [ ] | [ ] |
| R736 / R836 | Resistor (MFB R3, feedback) | 42.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B3_x` | R733.1, C733.2, U932.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N3_x` | C734.2, U932.2 | [ ] | [ ] |
| U932 | Op-amp, dual OPA1642 (SOIC-8), stage 3 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 252.0 Hz (nominal +0.8 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N3_L` | C734.2, R736.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B3_L` | R733.1, C733.2, R736.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N3_R` | C834.2, R836.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B3_R` | R833.1, C833.2, R836.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.4 Stage 4 — 500 Hz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U941 | Op-amp, dual OPA1612 (SOIC-8), stage 4 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ4_L` | R741.2, R742.2, C741.2, R743.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y4_L` | R742.1, C741.1, RV940.A-3, R751.1, RV950.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ4_R` | R841.2, R842.2, C841.2, R843.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y4_R` | R842.1, C841.1, RV940.B-3, R851.1, RV950.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R741 / R841 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y3_x` | U931.1, R732.1, C731.1, RV930.A-3, RV940.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ4_x` | U941.2, R742.2, C741.2, R743.2 | [ ] | [ ] |
| R742 / R842 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y4_x` | U941.1, C741.1, RV940.A-3, R751.1, RV950.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ4_x` | U941.2, R741.2, C741.2, R743.2 | [ ] | [ ] |
| C741 / C841 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y4_x` | U941.1, R742.1, RV940.A-3, R751.1, RV950.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ4_x` | U941.2, R741.2, R742.2, R743.2 | [ ] | [ ] |
| R743 / R843 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B4_x` | C743.2, R746.1, U942.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ4_x` | U941.2, R741.2, R742.2, C741.2 | [ ] | [ ] |
| RV940 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 500 Hz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y3_L` | U931.1, R732.1, C731.1, RV930.A-3, R741.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W4_L` | R744.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y4_L` | U941.1, R742.1, C741.1, R751.1, RV950.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y3_R` | U931.7, R832.1, C831.1, RV930.B-3, R841.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W4_R` | R844.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y4_R` | U941.7, R842.1, C841.1, R851.1, RV950.B-1 | — | [ ] |
| R744 / R844 | Resistor (MFB R1, input from the slider wiper) | 21.0 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W4_x` | RV940.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M4_x` | R745.1, C743.1, C744.1 | [ ] | [ ] |
| RV941 | Sense slider Bourns PTA6043-2010DPB103, single gang, 500 Hz band (L sheet), ganged with RV940 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS4` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R745 / R845 | Resistor (MFB R2, to ground) | 21.0 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M4_x` | R744.2, C743.1, C744.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C743 / C843 | Capacitor, C0G (MFB C1, to the band-pass output) | 15 nF C0G 50 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M4_x` | R744.2, R745.1, C744.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B4_x` | R743.1, R746.1, U942.1 | [ ] | [ ] |
| C744 / C844 | Capacitor, C0G (MFB C2, to –IN) | 15 nF C0G 50 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M4_x` | R744.2, R745.1, C743.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N4_x` | R746.2, U942.2 | [ ] | [ ] |
| R746 / R846 | Resistor (MFB R3, feedback) | 42.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B4_x` | R743.1, C743.2, U942.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N4_x` | C744.2, U942.2 | [ ] | [ ] |
| U942 | Op-amp, dual OPA1642 (SOIC-8), stage 4 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 504.1 Hz (nominal +0.8 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N4_L` | C744.2, R746.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B4_L` | R743.1, C743.2, R746.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N4_R` | C844.2, R846.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B4_R` | R843.1, C843.2, R846.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.5 Stage 5 — 1 kHz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U951 | Op-amp, dual OPA1612 (SOIC-8), stage 5 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ5_L` | R751.2, R752.2, C751.2, R753.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y5_L` | R752.1, C751.1, RV950.A-3, R761.1, RV960.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ5_R` | R851.2, R852.2, C851.2, R853.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y5_R` | R852.1, C851.1, RV950.B-3, R861.1, RV960.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R751 / R851 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y4_x` | U941.1, R742.1, C741.1, RV940.A-3, RV950.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ5_x` | U951.2, R752.2, C751.2, R753.2 | [ ] | [ ] |
| R752 / R852 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y5_x` | U951.1, C751.1, RV950.A-3, R761.1, RV960.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ5_x` | U951.2, R751.2, C751.2, R753.2 | [ ] | [ ] |
| C751 / C851 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y5_x` | U951.1, R752.1, RV950.A-3, R761.1, RV960.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ5_x` | U951.2, R751.2, R752.2, R753.2 | [ ] | [ ] |
| R753 / R853 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B5_x` | C753.2, R756.1, U952.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ5_x` | U951.2, R751.2, R752.2, C751.2 | [ ] | [ ] |
| RV950 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 1 kHz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y4_L` | U941.1, R742.1, C741.1, RV940.A-3, R751.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W5_L` | R754.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y5_L` | U951.1, R752.1, C751.1, R761.1, RV960.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y4_R` | U941.7, R842.1, C841.1, RV940.B-3, R851.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W5_R` | R854.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y5_R` | U951.7, R852.1, C851.1, R861.1, RV960.B-1 | — | [ ] |
| R754 / R854 | Resistor (MFB R1, input from the slider wiper) | 21.0 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W5_x` | RV950.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M5_x` | R755.1, C753.1, C754.1 | [ ] | [ ] |
| RV951 | Sense slider Bourns PTA6043-2010DPB103, single gang, 1 kHz band (L sheet), ganged with RV950 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS5` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R755 / R855 | Resistor (MFB R2, to ground) | 21.0 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M5_x` | R754.2, C753.1, C754.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C753 / C853 | Capacitor, C0G (MFB C1, to the band-pass output) | 7.5 nF C0G 50 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M5_x` | R754.2, R755.1, C754.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B5_x` | R753.1, R756.1, U952.1 | [ ] | [ ] |
| C754 / C854 | Capacitor, C0G (MFB C2, to –IN) | 7.5 nF C0G 50 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M5_x` | R754.2, R755.1, C753.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N5_x` | R756.2, U952.2 | [ ] | [ ] |
| R756 / R856 | Resistor (MFB R3, feedback) | 42.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B5_x` | R753.1, C753.2, U952.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N5_x` | C754.2, U952.2 | [ ] | [ ] |
| U952 | Op-amp, dual OPA1642 (SOIC-8), stage 5 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 1008 Hz (nominal +0.8 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N5_L` | C754.2, R756.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B5_L` | R753.1, C753.2, R756.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N5_R` | C854.2, R856.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B5_R` | R853.1, C853.2, R856.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.6 Stage 6 — 2 kHz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U961 | Op-amp, dual OPA1612 (SOIC-8), stage 6 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ6_L` | R761.2, R762.2, C761.2, R763.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y6_L` | R762.1, C761.1, RV960.A-3, R771.1, RV970.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ6_R` | R861.2, R862.2, C861.2, R863.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y6_R` | R862.1, C861.1, RV960.B-3, R871.1, RV970.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R761 / R861 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y5_x` | U951.1, R752.1, C751.1, RV950.A-3, RV960.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ6_x` | U961.2, R762.2, C761.2, R763.2 | [ ] | [ ] |
| R762 / R862 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y6_x` | U961.1, C761.1, RV960.A-3, R771.1, RV970.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ6_x` | U961.2, R761.2, C761.2, R763.2 | [ ] | [ ] |
| C761 / C861 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y6_x` | U961.1, R762.1, RV960.A-3, R771.1, RV970.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ6_x` | U961.2, R761.2, R762.2, R763.2 | [ ] | [ ] |
| R763 / R863 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B6_x` | C763.2, R766.1, U962.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ6_x` | U961.2, R761.2, R762.2, C761.2 | [ ] | [ ] |
| RV960 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 2 kHz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y5_L` | U951.1, R752.1, C751.1, RV950.A-3, R761.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W6_L` | R764.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y6_L` | U961.1, R762.1, C761.1, R771.1, RV970.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y5_R` | U951.7, R852.1, C851.1, RV950.B-3, R861.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W6_R` | R864.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y6_R` | U961.7, R862.1, C861.1, R871.1, RV970.B-1 | — | [ ] |
| R764 / R864 | Resistor (MFB R1, input from the slider wiper) | 22.1 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W6_x` | RV960.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M6_x` | R765.1, C763.1, C764.1 | [ ] | [ ] |
| RV961 | Sense slider Bourns PTA6043-2010DPB103, single gang, 2 kHz band (L sheet), ganged with RV960 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS6` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R765 / R865 | Resistor (MFB R2, to ground) | 22.1 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M6_x` | R764.2, C763.1, C764.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C763 / C863 | Capacitor, C0G (MFB C1, to the band-pass output) | 3.6 nF C0G 50 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M6_x` | R764.2, R765.1, C764.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B6_x` | R763.1, R766.1, U962.1 | [ ] | [ ] |
| C764 / C864 | Capacitor, C0G (MFB C2, to –IN) | 3.6 nF C0G 50 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M6_x` | R764.2, R765.1, C763.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N6_x` | R766.2, U962.2 | [ ] | [ ] |
| R766 / R866 | Resistor (MFB R3, feedback) | 44.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B6_x` | R763.1, C763.2, U962.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N6_x` | C764.2, U962.2 | [ ] | [ ] |
| U962 | Op-amp, dual OPA1642 (SOIC-8), stage 6 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 2000 Hz (nominal 0.0 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N6_L` | C764.2, R766.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B6_L` | R763.1, C763.2, R766.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N6_R` | C864.2, R866.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B6_R` | R863.1, C863.2, R866.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.7 Stage 7 — 4 kHz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U971 | Op-amp, dual OPA1612 (SOIC-8), stage 7 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ7_L` | R771.2, R772.2, C771.2, R773.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y7_L` | R772.1, C771.1, RV970.A-3, R781.1, RV980.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ7_R` | R871.2, R872.2, C871.2, R873.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y7_R` | R872.1, C871.1, RV970.B-3, R881.1, RV980.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R771 / R871 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y6_x` | U961.1, R762.1, C761.1, RV960.A-3, RV970.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ7_x` | U971.2, R772.2, C771.2, R773.2 | [ ] | [ ] |
| R772 / R872 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y7_x` | U971.1, C771.1, RV970.A-3, R781.1, RV980.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ7_x` | U971.2, R771.2, C771.2, R773.2 | [ ] | [ ] |
| C771 / C871 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y7_x` | U971.1, R772.1, RV970.A-3, R781.1, RV980.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ7_x` | U971.2, R771.2, R772.2, R773.2 | [ ] | [ ] |
| R773 / R873 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B7_x` | C773.2, R776.1, U972.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ7_x` | U971.2, R771.2, R772.2, C771.2 | [ ] | [ ] |
| RV970 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 4 kHz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y6_L` | U961.1, R762.1, C761.1, RV960.A-3, R771.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W7_L` | R774.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y7_L` | U971.1, R772.1, C771.1, R781.1, RV980.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y6_R` | U961.7, R862.1, C861.1, RV960.B-3, R871.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W7_R` | R874.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y7_R` | U971.7, R872.1, C871.1, R881.1, RV980.B-1 | — | [ ] |
| R774 / R874 | Resistor (MFB R1, input from the slider wiper) | 22.1 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W7_x` | RV970.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M7_x` | R775.1, C773.1, C774.1 | [ ] | [ ] |
| RV971 | Sense slider Bourns PTA6043-2010DPB103, single gang, 4 kHz band (L sheet), ganged with RV970 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS7` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R775 / R875 | Resistor (MFB R2, to ground) | 22.1 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M7_x` | R774.2, C773.1, C774.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C773 / C873 | Capacitor, C0G (MFB C1, to the band-pass output) | 1.8 nF C0G 50 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M7_x` | R774.2, R775.1, C774.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B7_x` | R773.1, R776.1, U972.1 | [ ] | [ ] |
| C774 / C874 | Capacitor, C0G (MFB C2, to –IN) | 1.8 nF C0G 50 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M7_x` | R774.2, R775.1, C773.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N7_x` | R776.2, U972.2 | [ ] | [ ] |
| R776 / R876 | Resistor (MFB R3, feedback) | 44.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B7_x` | R773.1, C773.2, U972.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N7_x` | C774.2, U972.2 | [ ] | [ ] |
| U972 | Op-amp, dual OPA1642 (SOIC-8), stage 7 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 4001 Hz (nominal 0.0 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N7_L` | C774.2, R776.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B7_L` | R773.1, C773.2, R776.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N7_R` | C874.2, R876.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B7_R` | R873.1, C873.2, R876.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.8 Stage 8 — 8 kHz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U981 | Op-amp, dual OPA1612 (SOIC-8), stage 8 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ8_L` | R781.2, R782.2, C781.2, R783.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y8_L` | R782.1, C781.1, RV980.A-3, R791.1, RV990.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ8_R` | R881.2, R882.2, C881.2, R883.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y8_R` | R882.1, C881.1, RV980.B-3, R891.1, RV990.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R781 / R881 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y7_x` | U971.1, R772.1, C771.1, RV970.A-3, RV980.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ8_x` | U981.2, R782.2, C781.2, R783.2 | [ ] | [ ] |
| R782 / R882 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y8_x` | U981.1, C781.1, RV980.A-3, R791.1, RV990.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ8_x` | U981.2, R781.2, C781.2, R783.2 | [ ] | [ ] |
| C781 / C881 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y8_x` | U981.1, R782.1, RV980.A-3, R791.1, RV990.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ8_x` | U981.2, R781.2, R782.2, R783.2 | [ ] | [ ] |
| R783 / R883 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B8_x` | C783.2, R786.1, U982.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ8_x` | U981.2, R781.2, R782.2, C781.2 | [ ] | [ ] |
| RV980 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 8 kHz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y7_L` | U971.1, R772.1, C771.1, RV970.A-3, R781.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W8_L` | R784.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y8_L` | U981.1, R782.1, C781.1, R791.1, RV990.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y7_R` | U971.7, R872.1, C871.1, RV970.B-3, R881.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W8_R` | R884.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y8_R` | U981.7, R882.1, C881.1, R891.1, RV990.B-1 | — | [ ] |
| R784 / R884 | Resistor (MFB R1, input from the slider wiper) | 22.1 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W8_x` | RV980.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M8_x` | R785.1, C783.1, C784.1 | [ ] | [ ] |
| RV981 | Sense slider Bourns PTA6043-2010DPB103, single gang, 8 kHz band (L sheet), ganged with RV980 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS8` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R785 / R885 | Resistor (MFB R2, to ground) | 22.1 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M8_x` | R784.2, C783.1, C784.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C783 / C883 | Capacitor, C0G (MFB C1, to the band-pass output) | 910 pF C0G 50 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M8_x` | R784.2, R785.1, C784.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B8_x` | R783.1, R786.1, U982.1 | [ ] | [ ] |
| C784 / C884 | Capacitor, C0G (MFB C2, to –IN) | 910 pF C0G 50 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M8_x` | R784.2, R785.1, C783.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N8_x` | R786.2, U982.2 | [ ] | [ ] |
| R786 / R886 | Resistor (MFB R3, feedback) | 44.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B8_x` | R783.1, C783.2, U982.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N8_x` | C784.2, U982.2 | [ ] | [ ] |
| U982 | Op-amp, dual OPA1642 (SOIC-8), stage 8 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 7914 Hz (nominal −1.1 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N8_L` | C784.2, R786.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B8_L` | R783.1, C783.2, R786.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N8_R` | C884.2, R886.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B8_R` | R883.1, C883.2, R886.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |

### 8.9 Stage 9 — 16 kHz

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U991 | Op-amp, dual OPA1612 (SOIC-8), stage 9 summing amplifier: section A = L, section B = R (Spec §4.4, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · b); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_SJ9_L` | R791.2, R792.2, C791.2, R793.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y9_L` | R792.1, C791.1, RV990.A-3, R790.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ9_R` | R891.2, R892.2, C891.2, R893.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y9_R` | R892.1, C891.1, RV990.B-3, R890.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R791 / R891 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y8_x` | U981.1, R782.1, C781.1, RV980.A-3, RV990.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R792.2, C791.2, R793.2 | [ ] | [ ] |
| R792 / R892 | Resistor (R_F, feedback (from the op-amp output, before R_iso)) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y9_x` | U991.1, C791.1, RV990.A-3, R790.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, C791.2, R793.2 | [ ] | [ ] |
| C791 / C891 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y9_x` | U991.1, R792.1, RV990.A-3, R790.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, R792.2, R793.2 | [ ] | [ ] |
| R793 / R893 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B9_x` | C793.2, R796.1, U992.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, R792.2, C791.2 | [ ] | [ ] |
| RV990 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 16 kHz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y8_L` | U981.1, R782.1, C781.1, RV980.A-3, R791.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W9_L` | R794.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y9_L` | U991.1, R792.1, C791.1, R790.1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y8_R` | U981.7, R882.1, C881.1, RV980.B-3, R891.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W9_R` | R894.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y9_R` | U991.7, R892.1, C891.1, R890.1 | — | [ ] |
| R794 / R894 | Resistor (MFB R1, input from the slider wiper) | 21.0 kΩ 0.1 %, thin film (Calc §15.2; wiper direct, no C_W since Rev. 0.81) | 1 | 1 | `GEQ_W9_x` | RV990.A-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M9_x` | R795.1, C793.1, C794.1 | [ ] | [ ] |
| RV991 | Sense slider Bourns PTA6043-2010DPB103, single gang, 16 kHz band (L sheet), ganged with RV990 under one knob cap (Spec §4.4, Rev. 0.81) | 10 kΩ linear, no detent, 60 mm, 10 mm DP metal lever; pins 1 / 2 (wiper) / 3 (DS schematic); mounted like RV9{b}0, pin-3 end at the top (reading rises with boost); a divider on +3V3_SNS, no connection to the audio | 1 | 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 (wiper) | `GEQ_SNS9` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 3 | 3 | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R795 / R895 | Resistor (MFB R2, to ground) | 21.0 kΩ 0.1 %, thin film (R2 = R1, Q = 1) | 1 | 1 | `GEQ_M9_x` | R794.2, C793.1, C794.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C793 / C893 | Capacitor, C0G (MFB C1, to the band-pass output) | 470 pF C0G 50 V ±2 % (E24, HW-EQ-015, DEC-15; rating Spec Rev. 0.742) | 1 | 1 | `GEQ_M9_x` | R794.2, R795.1, C794.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_B9_x` | R793.1, R796.1, U992.1 | [ ] | [ ] |
| C794 / C894 | Capacitor, C0G (MFB C2, to –IN) | 470 pF C0G 50 V ±2 % (C2 = C1) | 1 | 1 | `GEQ_M9_x` | R794.2, R795.1, C793.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N9_x` | R796.2, U992.2 | [ ] | [ ] |
| R796 / R896 | Resistor (MFB R3, feedback) | 42.2 kΩ 0.1 %, thin film (R3 = 2 · R1) | 1 | 1 | `GEQ_B9_x` | R793.1, C793.2, U992.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_N9_x` | C794.2, U992.2 | [ ] | [ ] |
| U992 | Op-amp, dual OPA1642 (SOIC-8), stage 9 MFB band-pass: section A = L, section B = R (Spec §4.4, §7.3) | Gain −1 at f₀ = 16.09 kHz (nominal +0.5 %), Q 1.0; ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `GEQ_N9_L` | C794.2, R796.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_B9_L` | R793.1, C793.2, R796.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_N9_R` | C894.2, R896.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_B9_R` | R893.1, C893.2, R896.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R790 / R890 | Resistor (R_iso, output isolation, outside the loop) | 47 Ω 1 %, thin film, ≥ 0.1 W (negligible dissipation) | 1 | 1 | `GEQ_Y9_x` | U991.1, R792.1, C791.1, RV990.A-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_OUT_x` | K605.2 | [ ] | [ ] |

## 9. Graphic EQ — slider sensing (Rev. 0.7)

The DC-pilot sensing of Rev. 0.1 … 0.6 (pilot resistors R709 / R799 / R809 / R899, wiper capacitors C·b2, the sense networks R7b7 / R7b8 / C7b5) is removed (Hardware Specifications Rev. 0.81): nothing of the control stage connects to the audio gangs. The positions are read from the sense sliders RV9b1, listed with their band in §8.


## 10. Parametric EQ — supplies and decoupling (Zone A, ±17 V)

Spec §2.4 rule as §7: the 21 parametric-EQ packages (U3b01 … U3b04 per band, U3501) are fed from `+17V_PEQ` / `-17V_PEQ` after FB3901 / FB3902, with 100 nF + 10 µF per rail at each package. Supply pins and decoupling on the L sheet.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FB3901 | Ferrite bead (parametric-EQ branch filter, +17 V) | ≈ 600 Ω at 100 MHz, ≥ 1 A, R_DC ≤ 0.1 Ω, 0805 / 1206, as FB901 (Spec §2.4, Rev. 0.781; load 97 mA typ / 123 mA max quiescent, Calc §16.8) | 1 | 1 | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `+17V_PEQ` | global net (see net index) | [ ] | — |
| C3900 | Capacitor, aluminium electrolytic, polarised (parametric-EQ branch filter, +17V_PEQ bulk) | 47 µF 35 V low-ESR, as C900 (Spec §2.4, Rev. 0.781); + to +17V_PEQ | + | + | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | – | – | `SGND` | global net (see net index) | [ ] | — |
| FB3902 | Ferrite bead (parametric-EQ branch filter, −17 V) | As FB3901 | 1 | 1 | `-17V` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `-17V_PEQ` | global net (see net index) | [ ] | — |
| C3909 | Capacitor, aluminium electrolytic, polarised (parametric-EQ branch filter, -17V_PEQ bulk) | 47 µF 35 V low-ESR (as C3900); + to SGND, – to -17V_PEQ | + | + | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | – | – | `-17V_PEQ` | global net (see net index) | [ ] | — |
| C3001 | Capacitor X7R (decoupling, U3001 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3002 | Capacitor X7R (bulk, U3001 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3003 | Capacitor X7R (decoupling, U3001 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3004 | Capacitor X7R (bulk, U3001 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3005 | Capacitor X7R (decoupling, U3002 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3006 | Capacitor X7R (bulk, U3002 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3007 | Capacitor X7R (decoupling, U3002 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3008 | Capacitor X7R (bulk, U3002 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3009 | Capacitor X7R (decoupling, U3003 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3010 | Capacitor X7R (bulk, U3003 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3011 | Capacitor X7R (decoupling, U3003 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3012 | Capacitor X7R (bulk, U3003 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3013 | Capacitor X7R (decoupling, U3004 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3014 | Capacitor X7R (bulk, U3004 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3015 | Capacitor X7R (decoupling, U3004 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3016 | Capacitor X7R (bulk, U3004 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3101 | Capacitor X7R (decoupling, U3101 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3102 | Capacitor X7R (bulk, U3101 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3103 | Capacitor X7R (decoupling, U3101 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3104 | Capacitor X7R (bulk, U3101 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3105 | Capacitor X7R (decoupling, U3102 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3106 | Capacitor X7R (bulk, U3102 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3107 | Capacitor X7R (decoupling, U3102 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3108 | Capacitor X7R (bulk, U3102 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3109 | Capacitor X7R (decoupling, U3103 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3110 | Capacitor X7R (bulk, U3103 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3111 | Capacitor X7R (decoupling, U3103 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3112 | Capacitor X7R (bulk, U3103 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3113 | Capacitor X7R (decoupling, U3104 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3114 | Capacitor X7R (bulk, U3104 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3115 | Capacitor X7R (decoupling, U3104 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3116 | Capacitor X7R (bulk, U3104 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3201 | Capacitor X7R (decoupling, U3201 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3202 | Capacitor X7R (bulk, U3201 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3203 | Capacitor X7R (decoupling, U3201 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3204 | Capacitor X7R (bulk, U3201 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3205 | Capacitor X7R (decoupling, U3202 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3206 | Capacitor X7R (bulk, U3202 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3207 | Capacitor X7R (decoupling, U3202 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3208 | Capacitor X7R (bulk, U3202 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3209 | Capacitor X7R (decoupling, U3203 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3210 | Capacitor X7R (bulk, U3203 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3211 | Capacitor X7R (decoupling, U3203 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3212 | Capacitor X7R (bulk, U3203 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3213 | Capacitor X7R (decoupling, U3204 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3214 | Capacitor X7R (bulk, U3204 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3215 | Capacitor X7R (decoupling, U3204 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3216 | Capacitor X7R (bulk, U3204 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3301 | Capacitor X7R (decoupling, U3301 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3302 | Capacitor X7R (bulk, U3301 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3303 | Capacitor X7R (decoupling, U3301 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3304 | Capacitor X7R (bulk, U3301 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3305 | Capacitor X7R (decoupling, U3302 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3306 | Capacitor X7R (bulk, U3302 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3307 | Capacitor X7R (decoupling, U3302 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3308 | Capacitor X7R (bulk, U3302 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3309 | Capacitor X7R (decoupling, U3303 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3310 | Capacitor X7R (bulk, U3303 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3311 | Capacitor X7R (decoupling, U3303 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3312 | Capacitor X7R (bulk, U3303 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3313 | Capacitor X7R (decoupling, U3304 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3314 | Capacitor X7R (bulk, U3304 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3315 | Capacitor X7R (decoupling, U3304 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3316 | Capacitor X7R (bulk, U3304 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3401 | Capacitor X7R (decoupling, U3401 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3402 | Capacitor X7R (bulk, U3401 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3403 | Capacitor X7R (decoupling, U3401 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3404 | Capacitor X7R (bulk, U3401 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3405 | Capacitor X7R (decoupling, U3402 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3406 | Capacitor X7R (bulk, U3402 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3407 | Capacitor X7R (decoupling, U3402 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3408 | Capacitor X7R (bulk, U3402 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3409 | Capacitor X7R (decoupling, U3403 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3410 | Capacitor X7R (bulk, U3403 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3411 | Capacitor X7R (decoupling, U3403 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3412 | Capacitor X7R (bulk, U3403 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3413 | Capacitor X7R (decoupling, U3404 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3414 | Capacitor X7R (bulk, U3404 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3415 | Capacitor X7R (decoupling, U3404 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3416 | Capacitor X7R (bulk, U3404 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3501 | Capacitor X7R (decoupling, U3501 pin 8) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3502 | Capacitor X7R (bulk, U3501 +17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3503 | Capacitor X7R (decoupling, U3501 pin 4) | 100 nF X7R, 50 V, 0603, at the supply pin (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| C3504 | Capacitor X7R (bulk, U3501 -17V_PEQ) | 10 µF X7R, 50 V, 1206, at the package (Spec §2.4) | 1 | 1 | `-17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |

## 11. Parametric EQ — cascade stages (Bass → Higher, Spec §4.5)

Five stages per channel in signal order; stage b takes `PEQ_Y(b−1)_x` (stage 0: `PEQ_IN_x`) and gives `PEQ_Yb_x`. Summing amplifier A0 as the graphic EQ (R\_IN, R\_F + C\_F, R\_B from the band-pass `PEQ_BPb_x` into `PEQ_SJb_x`); gain pot from the stage input (CCW, cut) to the stage output (CW, boost), wiper `PEQ_Wb_x`. State-variable filter (Calculations §16.2): R\_d from the wiper and R\_d from the band-pass to the damping node `PEQ_Mb_x`; Q pot from there (CCW) to R\_bq (CW), its wiper `PEQ_Qb_x` (with R\_Lq) drives the + input of the SVF summer A1, whose output is `PEQ_HPb_x` (R5 back to –IN, R4 from `PEQ_LPb_x`); each frequency-pot gang is a divider from `PEQ_HPb_x` (resp. `PEQ_BPb_x`) at its CW end to R\_bf at its CCW end, the wiper feeding integrator A2 (resp. A3) through R\_i; A2 gives `PEQ_BPb_x` (C1), A3 gives `PEQ_LPb_x` (C2). Each control's sense gang is a divider from SGND (CCW) to `VREF_3V0` (CW), wiper to a sense port `PEQ_SNS_Gb` / `PEQ_SNS_Qb` / `PEQ_SNS_Fb` (L sheet). Values (Spec §4.5):

| Stage (band) | Range | C2 / C1 | Designators L / R / shared |
| --- | --- | --- | --- |
| 0 (Bass) | 20–200 Hz | 620 nF / 27 nF | R1001…R1013, C1001…C1003 / R2001…R2013, C2001…C2003 / U3001…U3004, RV3001 (gain), RV3002 (Q), RV3003 (frequency) |
| 1 (Lows) | 60–600 Hz | 200 nF / 9.1 nF | R1101…R1113, C1101…C1103 / R2101…R2113, C2101…C2103 / U3101…U3104, RV3101 (gain), RV3102 (Q), RV3103 (frequency) |
| 2 (Mid) | 200 Hz–2 kHz | 62 nF / 2.7 nF | R1201…R1213, C1201…C1203 / R2201…R2213, C2201…C2203 / U3201…U3204, RV3201 (gain), RV3202 (Q), RV3203 (frequency) |
| 3 (High) | 600 Hz–6 kHz | 20 nF / 910 pF | R1301…R1313, C1301…C1303 / R2301…R2313, C2301…C2303 / U3301…U3304, RV3301 (gain), RV3302 (Q), RV3303 (frequency) |
| 4 (Higher) | 2–20 kHz | 6.2 nF / 270 pF | R1401…R1413, C1401…C1403 / R2401…R2413, C2401…C2403 / U3401…U3404, RV3401 (gain), RV3402 (Q), RV3403 (frequency) |

### 11.0 Stage 0 — Bass (20–200 Hz)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U3001 | Op-amp, dual OPA1612 (SOIC-8), stage 0 summing amplifier A0: section A = L, section B = R (Spec §4.5, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · bp); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_SJ0_L` | R1001.2, R1002.2, C1001.2, R1003.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_Y0_L` | R1002.1, C1001.1, RV3001.R1-3, R1101.1, RV3101.R1-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_SJ0_R` | R2001.2, R2002.2, C2001.2, R2003.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_Y0_R` | R2002.1, C2001.1, RV3001.R2-3, R2101.1, RV3101.R2-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1001 / R2001 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.5) | 1 | 1 | `PEQ_IN_x` | RV3001.R1-1, K604.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ0_x` | U3001.2, R1002.2, C1001.2, R1003.2 | [ ] | [ ] |
| R1002 / R2002 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_Y0_x` | U3001.1, C1001.1, RV3001.R1-3, R1101.1, RV3101.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ0_x` | U3001.2, R1001.2, C1001.2, R1003.2 | [ ] | [ ] |
| C1001 / C2001 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_Y0_x` | U3001.1, R1002.1, RV3001.R1-3, R1101.1, RV3101.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ0_x` | U3001.2, R1001.2, R1002.2, R1003.2 | [ ] | [ ] |
| R1003 / R2003 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752) | 1 | 1 | `PEQ_BP0_x` | R1005.1, RV3003.R2-3, C1002.2, U3003.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ0_x` | U3001.2, R1001.2, R1002.2, C1001.2 | [ ] | [ ] |
| RV3001 | Gain pot Bourns PTD903, 3-gang, Bass: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 10 kΩ ±10 % (pin style 1), straight linear curve B0 (order code to confirm with Bourns), centre detent; clockwise = boost; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end (cut) | `PEQ_IN_L` | R1001.1, K604.3 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_W0_L` | R1004.1 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end (boost) | `PEQ_Y0_L` | U3001.1, R1002.1, C1001.1, R1101.1, RV3101.R1-1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end (cut) | `PEQ_IN_R` | R2001.1, K604.6 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_W0_R` | R2004.1 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end (boost) | `PEQ_Y0_R` | U3001.7, R2002.1, C2001.1, R2101.1, RV3101.R2-1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_G0` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1004 / R2004 | Resistor (R_d, gain-pot wiper → damping node) | 4.12 kΩ 0.1 %, thin film (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_W0_x` | RV3001.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M0_x` | R1005.2, RV3002.R1-1 | [ ] | [ ] |
| R1005 / R2005 | Resistor (R_d, band-pass → damping node) | 4.12 kΩ 0.1 %, thin film (with R·04 sets the ×1 band-pass peak, Calc §16.4) | 1 | 1 | `PEQ_BP0_x` | R1003.1, RV3003.R2-3, C1002.2, U3003.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M0_x` | R1004.2, RV3002.R1-1 | [ ] | [ ] |
| RV3002 | Q pot Bourns PTD903, 3-gang, Bass: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 50 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher Q; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end | `PEQ_M0_L` | R1004.2, R1005.2 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_Q0_L` | R1007.1, U3002.3 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end | `PEQ_QB0_L` | R1006.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_M0_R` | R2004.2, R2005.2 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_Q0_R` | R2007.1, U3002.5 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_QB0_R` | R2006.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_Q0` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1006 / R2006 | Resistor (R_bq, Q-pot bottom) | 7.87 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_QB0_x` | RV3002.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1007 / R2007 | Resistor (R_Lq, Q-pot wiper load) | 13.3 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_Q0_x` | RV3002.R1-2, U3002.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U3002 | Op-amp, dual OPA1642 (SOIC-8), stage 0 SVF summer A1: section A = L, section B = R (Spec §4.5) | hp = 2 · q − lp (R5 = R4); + input from the Q network | 3 | +IN A | `PEQ_Q0_L` | RV3002.R1-2, R1007.1 | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N10_L` | R1008.2, R1009.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_HP0_L` | R1008.1, RV3003.R1-3 | [ ] | — |
|  |  |  | 5 | +IN B | `PEQ_Q0_R` | RV3002.R2-2, R2007.1 | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N10_R` | R2008.2, R2009.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_HP0_R` | R2008.1, RV3003.R3-3 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1008 / R2008 | Resistor (R5, SVF summer feedback from hp) | 10 kΩ 0.1 %, thin film (R4 = R5, ratio sets f₀; Spec Rev. 0.781) | 1 | 1 | `PEQ_HP0_x` | U3002.1, RV3003.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N10_x` | U3002.2, R1009.2 | [ ] | [ ] |
| R1009 / R2009 | Resistor (R4, SVF summer input from lp) | 10 kΩ 0.1 %, thin film (as R·08) | 1 | 1 | `PEQ_LP0_x` | C1003.2, U3004.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N10_x` | U3002.2, R1008.2 | [ ] | [ ] |
| RV3003 | Frequency pot Bourns PTD905, 5-gang, Bass: sections R1, R2 = L (integrators 1, 2), R3, R4 = R, R5 = sense (Spec §4.5, §11) | 20 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher f₀; factory-order part (DEC-14); pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 5-section footprint from Bourns | R1-3 | Section R1 CW end | `PEQ_HP0_L` | U3002.1, R1008.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_FA0_L` | R1011.1 | [ ] | — |
|  |  |  | R1-1 | Section R1 CCW end | `PEQ_FB0_L` | R1010.1 | [ ] | — |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_BP0_L` | R1003.1, R1005.1, C1002.2, U3003.1 | [ ] | — |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_FC0_L` | R1013.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_FD0_L` | R1012.1 | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `PEQ_HP0_R` | U3002.7, R2008.1 | — | [ ] |
|  |  |  | R3-2 | Section R3 wiper | `PEQ_FA0_R` | R2011.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `PEQ_FB0_R` | R2010.1 | — | [ ] |
|  |  |  | R4-3 | Section R4 CW end | `PEQ_BP0_R` | R2003.1, R2005.1, C2002.2, U3003.7 | — | [ ] |
|  |  |  | R4-2 | Section R4 wiper | `PEQ_FC0_R` | R2013.1 | — | [ ] |
|  |  |  | R4-1 | Section R4 CCW end | `PEQ_FD0_R` | R2012.1 | — | [ ] |
|  |  |  | R5-1 | Section R5 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R5-2 | Section R5 wiper (sense) | `PEQ_SNS_F0` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R5-3 | Section R5 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1010 / R2010 | Resistor (R_bf, frequency-pot bottom, integrator 1) | 2.43 kΩ 0.1 %, thin film (sets f₀, HW-EQ-015) | 1 | 1 | `PEQ_FB0_x` | RV3003.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1011 / R2011 | Resistor (R_i, integrator 1 input, law shaping) | 5.62 kΩ 0.1 %, thin film (sets f₀) | 1 | 1 | `PEQ_FA0_x` | RV3003.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N20_x` | C1002.1, U3003.2 | [ ] | [ ] |
| C1002 / C2002 | Capacitor, polypropylene film (C1, integrator 1) | 27 nF polypropylene film 63 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N20_x` | R1011.2, U3003.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_BP0_x` | R1003.1, R1005.1, RV3003.R2-3, U3003.1 | [ ] | [ ] |
| U3003 | Op-amp, dual OPA1642 (SOIC-8), stage 0 integrator A2 (→ bp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | bp = −hp / (s · R_eq · C1) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N20_L` | R1011.2, C1002.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_BP0_L` | R1003.1, R1005.1, RV3003.R2-3, C1002.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N20_R` | R2011.2, C2002.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_BP0_R` | R2003.1, R2005.1, RV3003.R4-3, C2002.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1012 / R2012 | Resistor (R_bf, frequency-pot bottom, integrator 2) | 2.43 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FD0_x` | RV3003.R2-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1013 / R2013 | Resistor (R_i, integrator 2 input) | 5.62 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FC0_x` | RV3003.R2-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N30_x` | C1003.1, U3004.2 | [ ] | [ ] |
| C1003 / C2003 | Capacitor, polypropylene film (C2, integrator 2) | 620 nF polypropylene film 63 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N30_x` | R1013.2, U3004.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_LP0_x` | R1009.1, U3004.1 | [ ] | [ ] |
| U3004 | Op-amp, dual OPA1642 (SOIC-8), stage 0 integrator A3 (→ lp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | lp = −bp / (s · R_eq · C2) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N30_L` | R1013.2, C1003.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_LP0_L` | R1009.1, C1003.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N30_R` | R2013.2, C2003.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_LP0_R` | R2009.1, C2003.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |

### 11.1 Stage 1 — Lows (60–600 Hz)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U3101 | Op-amp, dual OPA1612 (SOIC-8), stage 1 summing amplifier A0: section A = L, section B = R (Spec §4.5, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · bp); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_SJ1_L` | R1101.2, R1102.2, C1101.2, R1103.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_Y1_L` | R1102.1, C1101.1, RV3101.R1-3, R1201.1, RV3201.R1-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_SJ1_R` | R2101.2, R2102.2, C2101.2, R2103.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_Y1_R` | R2102.1, C2101.1, RV3101.R2-3, R2201.1, RV3201.R2-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1101 / R2101 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.5) | 1 | 1 | `PEQ_Y0_x` | U3001.1, R1002.1, C1001.1, RV3001.R1-3, RV3101.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ1_x` | U3101.2, R1102.2, C1101.2, R1103.2 | [ ] | [ ] |
| R1102 / R2102 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_Y1_x` | U3101.1, C1101.1, RV3101.R1-3, R1201.1, RV3201.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ1_x` | U3101.2, R1101.2, C1101.2, R1103.2 | [ ] | [ ] |
| C1101 / C2101 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_Y1_x` | U3101.1, R1102.1, RV3101.R1-3, R1201.1, RV3201.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ1_x` | U3101.2, R1101.2, R1102.2, R1103.2 | [ ] | [ ] |
| R1103 / R2103 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752) | 1 | 1 | `PEQ_BP1_x` | R1105.1, RV3103.R2-3, C1102.2, U3103.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ1_x` | U3101.2, R1101.2, R1102.2, C1101.2 | [ ] | [ ] |
| RV3101 | Gain pot Bourns PTD903, 3-gang, Lows: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 10 kΩ ±10 % (pin style 1), straight linear curve B0 (order code to confirm with Bourns), centre detent; clockwise = boost; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end (cut) | `PEQ_Y0_L` | U3001.1, R1002.1, C1001.1, RV3001.R1-3, R1101.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_W1_L` | R1104.1 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end (boost) | `PEQ_Y1_L` | U3101.1, R1102.1, C1101.1, R1201.1, RV3201.R1-1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end (cut) | `PEQ_Y0_R` | U3001.7, R2002.1, C2001.1, RV3001.R2-3, R2101.1 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_W1_R` | R2104.1 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end (boost) | `PEQ_Y1_R` | U3101.7, R2102.1, C2101.1, R2201.1, RV3201.R2-1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_G1` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1104 / R2104 | Resistor (R_d, gain-pot wiper → damping node) | 4.12 kΩ 0.1 %, thin film (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_W1_x` | RV3101.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M1_x` | R1105.2, RV3102.R1-1 | [ ] | [ ] |
| R1105 / R2105 | Resistor (R_d, band-pass → damping node) | 4.12 kΩ 0.1 %, thin film (with R·04 sets the ×1 band-pass peak, Calc §16.4) | 1 | 1 | `PEQ_BP1_x` | R1103.1, RV3103.R2-3, C1102.2, U3103.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M1_x` | R1104.2, RV3102.R1-1 | [ ] | [ ] |
| RV3102 | Q pot Bourns PTD903, 3-gang, Lows: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 50 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher Q; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end | `PEQ_M1_L` | R1104.2, R1105.2 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_Q1_L` | R1107.1, U3102.3 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end | `PEQ_QB1_L` | R1106.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_M1_R` | R2104.2, R2105.2 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_Q1_R` | R2107.1, U3102.5 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_QB1_R` | R2106.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_Q1` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1106 / R2106 | Resistor (R_bq, Q-pot bottom) | 7.87 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_QB1_x` | RV3102.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1107 / R2107 | Resistor (R_Lq, Q-pot wiper load) | 13.3 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_Q1_x` | RV3102.R1-2, U3102.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U3102 | Op-amp, dual OPA1642 (SOIC-8), stage 1 SVF summer A1: section A = L, section B = R (Spec §4.5) | hp = 2 · q − lp (R5 = R4); + input from the Q network | 3 | +IN A | `PEQ_Q1_L` | RV3102.R1-2, R1107.1 | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N11_L` | R1108.2, R1109.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_HP1_L` | R1108.1, RV3103.R1-3 | [ ] | — |
|  |  |  | 5 | +IN B | `PEQ_Q1_R` | RV3102.R2-2, R2107.1 | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N11_R` | R2108.2, R2109.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_HP1_R` | R2108.1, RV3103.R3-3 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1108 / R2108 | Resistor (R5, SVF summer feedback from hp) | 10 kΩ 0.1 %, thin film (R4 = R5, ratio sets f₀; Spec Rev. 0.781) | 1 | 1 | `PEQ_HP1_x` | U3102.1, RV3103.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N11_x` | U3102.2, R1109.2 | [ ] | [ ] |
| R1109 / R2109 | Resistor (R4, SVF summer input from lp) | 10 kΩ 0.1 %, thin film (as R·08) | 1 | 1 | `PEQ_LP1_x` | C1103.2, U3104.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N11_x` | U3102.2, R1108.2 | [ ] | [ ] |
| RV3103 | Frequency pot Bourns PTD905, 5-gang, Lows: sections R1, R2 = L (integrators 1, 2), R3, R4 = R, R5 = sense (Spec §4.5, §11) | 20 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher f₀; factory-order part (DEC-14); pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 5-section footprint from Bourns | R1-3 | Section R1 CW end | `PEQ_HP1_L` | U3102.1, R1108.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_FA1_L` | R1111.1 | [ ] | — |
|  |  |  | R1-1 | Section R1 CCW end | `PEQ_FB1_L` | R1110.1 | [ ] | — |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_BP1_L` | R1103.1, R1105.1, C1102.2, U3103.1 | [ ] | — |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_FC1_L` | R1113.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_FD1_L` | R1112.1 | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `PEQ_HP1_R` | U3102.7, R2108.1 | — | [ ] |
|  |  |  | R3-2 | Section R3 wiper | `PEQ_FA1_R` | R2111.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `PEQ_FB1_R` | R2110.1 | — | [ ] |
|  |  |  | R4-3 | Section R4 CW end | `PEQ_BP1_R` | R2103.1, R2105.1, C2102.2, U3103.7 | — | [ ] |
|  |  |  | R4-2 | Section R4 wiper | `PEQ_FC1_R` | R2113.1 | — | [ ] |
|  |  |  | R4-1 | Section R4 CCW end | `PEQ_FD1_R` | R2112.1 | — | [ ] |
|  |  |  | R5-1 | Section R5 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R5-2 | Section R5 wiper (sense) | `PEQ_SNS_F1` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R5-3 | Section R5 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1110 / R2110 | Resistor (R_bf, frequency-pot bottom, integrator 1) | 2.43 kΩ 0.1 %, thin film (sets f₀, HW-EQ-015) | 1 | 1 | `PEQ_FB1_x` | RV3103.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1111 / R2111 | Resistor (R_i, integrator 1 input, law shaping) | 5.62 kΩ 0.1 %, thin film (sets f₀) | 1 | 1 | `PEQ_FA1_x` | RV3103.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N21_x` | C1102.1, U3103.2 | [ ] | [ ] |
| C1102 / C2102 | Capacitor, C0G (C1, integrator 1) | 9.1 nF C0G 50 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N21_x` | R1111.2, U3103.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_BP1_x` | R1103.1, R1105.1, RV3103.R2-3, U3103.1 | [ ] | [ ] |
| U3103 | Op-amp, dual OPA1642 (SOIC-8), stage 1 integrator A2 (→ bp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | bp = −hp / (s · R_eq · C1) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N21_L` | R1111.2, C1102.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_BP1_L` | R1103.1, R1105.1, RV3103.R2-3, C1102.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N21_R` | R2111.2, C2102.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_BP1_R` | R2103.1, R2105.1, RV3103.R4-3, C2102.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1112 / R2112 | Resistor (R_bf, frequency-pot bottom, integrator 2) | 2.43 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FD1_x` | RV3103.R2-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1113 / R2113 | Resistor (R_i, integrator 2 input) | 5.62 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FC1_x` | RV3103.R2-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N31_x` | C1103.1, U3104.2 | [ ] | [ ] |
| C1103 / C2103 | Capacitor, polypropylene film (C2, integrator 2) | 200 nF polypropylene film 63 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N31_x` | R1113.2, U3104.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_LP1_x` | R1109.1, U3104.1 | [ ] | [ ] |
| U3104 | Op-amp, dual OPA1642 (SOIC-8), stage 1 integrator A3 (→ lp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | lp = −bp / (s · R_eq · C2) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N31_L` | R1113.2, C1103.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_LP1_L` | R1109.1, C1103.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N31_R` | R2113.2, C2103.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_LP1_R` | R2109.1, C2103.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |

### 11.2 Stage 2 — Mid (200 Hz–2 kHz)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U3201 | Op-amp, dual OPA1612 (SOIC-8), stage 2 summing amplifier A0: section A = L, section B = R (Spec §4.5, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · bp); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_SJ2_L` | R1201.2, R1202.2, C1201.2, R1203.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_Y2_L` | R1202.1, C1201.1, RV3201.R1-3, R1301.1, RV3301.R1-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_SJ2_R` | R2201.2, R2202.2, C2201.2, R2203.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_Y2_R` | R2202.1, C2201.1, RV3201.R2-3, R2301.1, RV3301.R2-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1201 / R2201 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.5) | 1 | 1 | `PEQ_Y1_x` | U3101.1, R1102.1, C1101.1, RV3101.R1-3, RV3201.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ2_x` | U3201.2, R1202.2, C1201.2, R1203.2 | [ ] | [ ] |
| R1202 / R2202 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_Y2_x` | U3201.1, C1201.1, RV3201.R1-3, R1301.1, RV3301.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ2_x` | U3201.2, R1201.2, C1201.2, R1203.2 | [ ] | [ ] |
| C1201 / C2201 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_Y2_x` | U3201.1, R1202.1, RV3201.R1-3, R1301.1, RV3301.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ2_x` | U3201.2, R1201.2, R1202.2, R1203.2 | [ ] | [ ] |
| R1203 / R2203 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752) | 1 | 1 | `PEQ_BP2_x` | R1205.1, RV3203.R2-3, C1202.2, U3203.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ2_x` | U3201.2, R1201.2, R1202.2, C1201.2 | [ ] | [ ] |
| RV3201 | Gain pot Bourns PTD903, 3-gang, Mid: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 10 kΩ ±10 % (pin style 1), straight linear curve B0 (order code to confirm with Bourns), centre detent; clockwise = boost; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end (cut) | `PEQ_Y1_L` | U3101.1, R1102.1, C1101.1, RV3101.R1-3, R1201.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_W2_L` | R1204.1 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end (boost) | `PEQ_Y2_L` | U3201.1, R1202.1, C1201.1, R1301.1, RV3301.R1-1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end (cut) | `PEQ_Y1_R` | U3101.7, R2102.1, C2101.1, RV3101.R2-3, R2201.1 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_W2_R` | R2204.1 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end (boost) | `PEQ_Y2_R` | U3201.7, R2202.1, C2201.1, R2301.1, RV3301.R2-1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_G2` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1204 / R2204 | Resistor (R_d, gain-pot wiper → damping node) | 4.12 kΩ 0.1 %, thin film (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_W2_x` | RV3201.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M2_x` | R1205.2, RV3202.R1-1 | [ ] | [ ] |
| R1205 / R2205 | Resistor (R_d, band-pass → damping node) | 4.12 kΩ 0.1 %, thin film (with R·04 sets the ×1 band-pass peak, Calc §16.4) | 1 | 1 | `PEQ_BP2_x` | R1203.1, RV3203.R2-3, C1202.2, U3203.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M2_x` | R1204.2, RV3202.R1-1 | [ ] | [ ] |
| RV3202 | Q pot Bourns PTD903, 3-gang, Mid: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 50 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher Q; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end | `PEQ_M2_L` | R1204.2, R1205.2 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_Q2_L` | R1207.1, U3202.3 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end | `PEQ_QB2_L` | R1206.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_M2_R` | R2204.2, R2205.2 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_Q2_R` | R2207.1, U3202.5 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_QB2_R` | R2206.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_Q2` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1206 / R2206 | Resistor (R_bq, Q-pot bottom) | 7.87 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_QB2_x` | RV3202.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1207 / R2207 | Resistor (R_Lq, Q-pot wiper load) | 13.3 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_Q2_x` | RV3202.R1-2, U3202.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U3202 | Op-amp, dual OPA1642 (SOIC-8), stage 2 SVF summer A1: section A = L, section B = R (Spec §4.5) | hp = 2 · q − lp (R5 = R4); + input from the Q network | 3 | +IN A | `PEQ_Q2_L` | RV3202.R1-2, R1207.1 | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N12_L` | R1208.2, R1209.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_HP2_L` | R1208.1, RV3203.R1-3 | [ ] | — |
|  |  |  | 5 | +IN B | `PEQ_Q2_R` | RV3202.R2-2, R2207.1 | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N12_R` | R2208.2, R2209.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_HP2_R` | R2208.1, RV3203.R3-3 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1208 / R2208 | Resistor (R5, SVF summer feedback from hp) | 10 kΩ 0.1 %, thin film (R4 = R5, ratio sets f₀; Spec Rev. 0.781) | 1 | 1 | `PEQ_HP2_x` | U3202.1, RV3203.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N12_x` | U3202.2, R1209.2 | [ ] | [ ] |
| R1209 / R2209 | Resistor (R4, SVF summer input from lp) | 10 kΩ 0.1 %, thin film (as R·08) | 1 | 1 | `PEQ_LP2_x` | C1203.2, U3204.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N12_x` | U3202.2, R1208.2 | [ ] | [ ] |
| RV3203 | Frequency pot Bourns PTD905, 5-gang, Mid: sections R1, R2 = L (integrators 1, 2), R3, R4 = R, R5 = sense (Spec §4.5, §11) | 20 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher f₀; factory-order part (DEC-14); pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 5-section footprint from Bourns | R1-3 | Section R1 CW end | `PEQ_HP2_L` | U3202.1, R1208.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_FA2_L` | R1211.1 | [ ] | — |
|  |  |  | R1-1 | Section R1 CCW end | `PEQ_FB2_L` | R1210.1 | [ ] | — |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_BP2_L` | R1203.1, R1205.1, C1202.2, U3203.1 | [ ] | — |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_FC2_L` | R1213.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_FD2_L` | R1212.1 | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `PEQ_HP2_R` | U3202.7, R2208.1 | — | [ ] |
|  |  |  | R3-2 | Section R3 wiper | `PEQ_FA2_R` | R2211.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `PEQ_FB2_R` | R2210.1 | — | [ ] |
|  |  |  | R4-3 | Section R4 CW end | `PEQ_BP2_R` | R2203.1, R2205.1, C2202.2, U3203.7 | — | [ ] |
|  |  |  | R4-2 | Section R4 wiper | `PEQ_FC2_R` | R2213.1 | — | [ ] |
|  |  |  | R4-1 | Section R4 CCW end | `PEQ_FD2_R` | R2212.1 | — | [ ] |
|  |  |  | R5-1 | Section R5 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R5-2 | Section R5 wiper (sense) | `PEQ_SNS_F2` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R5-3 | Section R5 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1210 / R2210 | Resistor (R_bf, frequency-pot bottom, integrator 1) | 2.43 kΩ 0.1 %, thin film (sets f₀, HW-EQ-015) | 1 | 1 | `PEQ_FB2_x` | RV3203.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1211 / R2211 | Resistor (R_i, integrator 1 input, law shaping) | 5.62 kΩ 0.1 %, thin film (sets f₀) | 1 | 1 | `PEQ_FA2_x` | RV3203.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N22_x` | C1202.1, U3203.2 | [ ] | [ ] |
| C1202 / C2202 | Capacitor, C0G (C1, integrator 1) | 2.7 nF C0G 50 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N22_x` | R1211.2, U3203.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_BP2_x` | R1203.1, R1205.1, RV3203.R2-3, U3203.1 | [ ] | [ ] |
| U3203 | Op-amp, dual OPA1642 (SOIC-8), stage 2 integrator A2 (→ bp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | bp = −hp / (s · R_eq · C1) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N22_L` | R1211.2, C1202.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_BP2_L` | R1203.1, R1205.1, RV3203.R2-3, C1202.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N22_R` | R2211.2, C2202.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_BP2_R` | R2203.1, R2205.1, RV3203.R4-3, C2202.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1212 / R2212 | Resistor (R_bf, frequency-pot bottom, integrator 2) | 2.43 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FD2_x` | RV3203.R2-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1213 / R2213 | Resistor (R_i, integrator 2 input) | 5.62 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FC2_x` | RV3203.R2-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N32_x` | C1203.1, U3204.2 | [ ] | [ ] |
| C1203 / C2203 | Capacitor, polypropylene film (C2, integrator 2) | 62 nF polypropylene film 63 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N32_x` | R1213.2, U3204.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_LP2_x` | R1209.1, U3204.1 | [ ] | [ ] |
| U3204 | Op-amp, dual OPA1642 (SOIC-8), stage 2 integrator A3 (→ lp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | lp = −bp / (s · R_eq · C2) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N32_L` | R1213.2, C1203.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_LP2_L` | R1209.1, C1203.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N32_R` | R2213.2, C2203.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_LP2_R` | R2209.1, C2203.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |

### 11.3 Stage 3 — High (600 Hz–6 kHz)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U3301 | Op-amp, dual OPA1612 (SOIC-8), stage 3 summing amplifier A0: section A = L, section B = R (Spec §4.5, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · bp); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_SJ3_L` | R1301.2, R1302.2, C1301.2, R1303.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_Y3_L` | R1302.1, C1301.1, RV3301.R1-3, R1401.1, RV3401.R1-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_SJ3_R` | R2301.2, R2302.2, C2301.2, R2303.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_Y3_R` | R2302.1, C2301.1, RV3301.R2-3, R2401.1, RV3401.R2-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1301 / R2301 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.5) | 1 | 1 | `PEQ_Y2_x` | U3201.1, R1202.1, C1201.1, RV3201.R1-3, RV3301.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ3_x` | U3301.2, R1302.2, C1301.2, R1303.2 | [ ] | [ ] |
| R1302 / R2302 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_Y3_x` | U3301.1, C1301.1, RV3301.R1-3, R1401.1, RV3401.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ3_x` | U3301.2, R1301.2, C1301.2, R1303.2 | [ ] | [ ] |
| C1301 / C2301 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_Y3_x` | U3301.1, R1302.1, RV3301.R1-3, R1401.1, RV3401.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ3_x` | U3301.2, R1301.2, R1302.2, R1303.2 | [ ] | [ ] |
| R1303 / R2303 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752) | 1 | 1 | `PEQ_BP3_x` | R1305.1, RV3303.R2-3, C1302.2, U3303.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ3_x` | U3301.2, R1301.2, R1302.2, C1301.2 | [ ] | [ ] |
| RV3301 | Gain pot Bourns PTD903, 3-gang, High: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 10 kΩ ±10 % (pin style 1), straight linear curve B0 (order code to confirm with Bourns), centre detent; clockwise = boost; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end (cut) | `PEQ_Y2_L` | U3201.1, R1202.1, C1201.1, RV3201.R1-3, R1301.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_W3_L` | R1304.1 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end (boost) | `PEQ_Y3_L` | U3301.1, R1302.1, C1301.1, R1401.1, RV3401.R1-1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end (cut) | `PEQ_Y2_R` | U3201.7, R2202.1, C2201.1, RV3201.R2-3, R2301.1 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_W3_R` | R2304.1 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end (boost) | `PEQ_Y3_R` | U3301.7, R2302.1, C2301.1, R2401.1, RV3401.R2-1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_G3` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1304 / R2304 | Resistor (R_d, gain-pot wiper → damping node) | 4.12 kΩ 0.1 %, thin film (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_W3_x` | RV3301.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M3_x` | R1305.2, RV3302.R1-1 | [ ] | [ ] |
| R1305 / R2305 | Resistor (R_d, band-pass → damping node) | 4.12 kΩ 0.1 %, thin film (with R·04 sets the ×1 band-pass peak, Calc §16.4) | 1 | 1 | `PEQ_BP3_x` | R1303.1, RV3303.R2-3, C1302.2, U3303.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M3_x` | R1304.2, RV3302.R1-1 | [ ] | [ ] |
| RV3302 | Q pot Bourns PTD903, 3-gang, High: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 50 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher Q; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end | `PEQ_M3_L` | R1304.2, R1305.2 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_Q3_L` | R1307.1, U3302.3 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end | `PEQ_QB3_L` | R1306.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_M3_R` | R2304.2, R2305.2 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_Q3_R` | R2307.1, U3302.5 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_QB3_R` | R2306.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_Q3` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1306 / R2306 | Resistor (R_bq, Q-pot bottom) | 7.87 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_QB3_x` | RV3302.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1307 / R2307 | Resistor (R_Lq, Q-pot wiper load) | 13.3 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_Q3_x` | RV3302.R1-2, U3302.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U3302 | Op-amp, dual OPA1642 (SOIC-8), stage 3 SVF summer A1: section A = L, section B = R (Spec §4.5) | hp = 2 · q − lp (R5 = R4); + input from the Q network | 3 | +IN A | `PEQ_Q3_L` | RV3302.R1-2, R1307.1 | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N13_L` | R1308.2, R1309.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_HP3_L` | R1308.1, RV3303.R1-3 | [ ] | — |
|  |  |  | 5 | +IN B | `PEQ_Q3_R` | RV3302.R2-2, R2307.1 | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N13_R` | R2308.2, R2309.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_HP3_R` | R2308.1, RV3303.R3-3 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1308 / R2308 | Resistor (R5, SVF summer feedback from hp) | 10 kΩ 0.1 %, thin film (R4 = R5, ratio sets f₀; Spec Rev. 0.781) | 1 | 1 | `PEQ_HP3_x` | U3302.1, RV3303.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N13_x` | U3302.2, R1309.2 | [ ] | [ ] |
| R1309 / R2309 | Resistor (R4, SVF summer input from lp) | 10 kΩ 0.1 %, thin film (as R·08) | 1 | 1 | `PEQ_LP3_x` | C1303.2, U3304.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N13_x` | U3302.2, R1308.2 | [ ] | [ ] |
| RV3303 | Frequency pot Bourns PTD905, 5-gang, High: sections R1, R2 = L (integrators 1, 2), R3, R4 = R, R5 = sense (Spec §4.5, §11) | 20 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher f₀; factory-order part (DEC-14); pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 5-section footprint from Bourns | R1-3 | Section R1 CW end | `PEQ_HP3_L` | U3302.1, R1308.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_FA3_L` | R1311.1 | [ ] | — |
|  |  |  | R1-1 | Section R1 CCW end | `PEQ_FB3_L` | R1310.1 | [ ] | — |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_BP3_L` | R1303.1, R1305.1, C1302.2, U3303.1 | [ ] | — |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_FC3_L` | R1313.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_FD3_L` | R1312.1 | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `PEQ_HP3_R` | U3302.7, R2308.1 | — | [ ] |
|  |  |  | R3-2 | Section R3 wiper | `PEQ_FA3_R` | R2311.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `PEQ_FB3_R` | R2310.1 | — | [ ] |
|  |  |  | R4-3 | Section R4 CW end | `PEQ_BP3_R` | R2303.1, R2305.1, C2302.2, U3303.7 | — | [ ] |
|  |  |  | R4-2 | Section R4 wiper | `PEQ_FC3_R` | R2313.1 | — | [ ] |
|  |  |  | R4-1 | Section R4 CCW end | `PEQ_FD3_R` | R2312.1 | — | [ ] |
|  |  |  | R5-1 | Section R5 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R5-2 | Section R5 wiper (sense) | `PEQ_SNS_F3` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R5-3 | Section R5 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1310 / R2310 | Resistor (R_bf, frequency-pot bottom, integrator 1) | 2.43 kΩ 0.1 %, thin film (sets f₀, HW-EQ-015) | 1 | 1 | `PEQ_FB3_x` | RV3303.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1311 / R2311 | Resistor (R_i, integrator 1 input, law shaping) | 5.62 kΩ 0.1 %, thin film (sets f₀) | 1 | 1 | `PEQ_FA3_x` | RV3303.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N23_x` | C1302.1, U3303.2 | [ ] | [ ] |
| C1302 / C2302 | Capacitor, C0G (C1, integrator 1) | 910 pF C0G 50 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N23_x` | R1311.2, U3303.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_BP3_x` | R1303.1, R1305.1, RV3303.R2-3, U3303.1 | [ ] | [ ] |
| U3303 | Op-amp, dual OPA1642 (SOIC-8), stage 3 integrator A2 (→ bp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | bp = −hp / (s · R_eq · C1) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N23_L` | R1311.2, C1302.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_BP3_L` | R1303.1, R1305.1, RV3303.R2-3, C1302.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N23_R` | R2311.2, C2302.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_BP3_R` | R2303.1, R2305.1, RV3303.R4-3, C2302.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1312 / R2312 | Resistor (R_bf, frequency-pot bottom, integrator 2) | 2.43 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FD3_x` | RV3303.R2-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1313 / R2313 | Resistor (R_i, integrator 2 input) | 5.62 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FC3_x` | RV3303.R2-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N33_x` | C1303.1, U3304.2 | [ ] | [ ] |
| C1303 / C2303 | Capacitor, polypropylene film (C2, integrator 2) | 20 nF polypropylene film 63 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N33_x` | R1313.2, U3304.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_LP3_x` | R1309.1, U3304.1 | [ ] | [ ] |
| U3304 | Op-amp, dual OPA1642 (SOIC-8), stage 3 integrator A3 (→ lp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | lp = −bp / (s · R_eq · C2) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N33_L` | R1313.2, C1303.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_LP3_L` | R1309.1, C1303.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N33_R` | R2313.2, C2303.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_LP3_R` | R2309.1, C2303.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |

### 11.4 Stage 4 — Higher (2–20 kHz)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U3401 | Op-amp, dual OPA1612 (SOIC-8), stage 4 summing amplifier A0: section A = L, section B = R (Spec §4.5, §7.3) | Inverting summing amplifier, y = −(x + 0.752 · bp); ±17 V via the branch filter | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_SJ4_L` | R1401.2, R1402.2, C1401.2, R1403.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_Y4_L` | R1402.1, C1401.1, RV3401.R1-3, R1501.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_SJ4_R` | R2401.2, R2402.2, C2401.2, R2403.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_Y4_R` | R2402.1, C2401.1, RV3401.R2-3, R2501.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1401 / R2401 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.5) | 1 | 1 | `PEQ_Y3_x` | U3301.1, R1302.1, C1301.1, RV3301.R1-3, RV3401.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ4_x` | U3401.2, R1402.2, C1401.2, R1403.2 | [ ] | [ ] |
| R1402 / R2402 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_Y4_x` | U3401.1, C1401.1, RV3401.R1-3, R1501.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ4_x` | U3401.2, R1401.2, C1401.2, R1403.2 | [ ] | [ ] |
| C1401 / C2401 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_Y4_x` | U3401.1, R1402.1, RV3401.R1-3, R1501.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ4_x` | U3401.2, R1401.2, R1402.2, R1403.2 | [ ] | [ ] |
| R1403 / R2403 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752) | 1 | 1 | `PEQ_BP4_x` | R1405.1, RV3403.R2-3, C1402.2, U3403.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJ4_x` | U3401.2, R1401.2, R1402.2, C1401.2 | [ ] | [ ] |
| RV3401 | Gain pot Bourns PTD903, 3-gang, Higher: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 10 kΩ ±10 % (pin style 1), straight linear curve B0 (order code to confirm with Bourns), centre detent; clockwise = boost; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end (cut) | `PEQ_Y3_L` | U3301.1, R1302.1, C1301.1, RV3301.R1-3, R1401.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_W4_L` | R1404.1 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end (boost) | `PEQ_Y4_L` | U3401.1, R1402.1, C1401.1, R1501.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end (cut) | `PEQ_Y3_R` | U3301.7, R2302.1, C2301.1, RV3301.R2-3, R2401.1 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_W4_R` | R2404.1 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end (boost) | `PEQ_Y4_R` | U3401.7, R2402.1, C2401.1, R2501.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_G4` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1404 / R2404 | Resistor (R_d, gain-pot wiper → damping node) | 4.12 kΩ 0.1 %, thin film (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_W4_x` | RV3401.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M4_x` | R1405.2, RV3402.R1-1 | [ ] | [ ] |
| R1405 / R2405 | Resistor (R_d, band-pass → damping node) | 4.12 kΩ 0.1 %, thin film (with R·04 sets the ×1 band-pass peak, Calc §16.4) | 1 | 1 | `PEQ_BP4_x` | R1403.1, RV3403.R2-3, C1402.2, U3403.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_M4_x` | R1404.2, RV3402.R1-1 | [ ] | [ ] |
| RV3402 | Q pot Bourns PTD903, 3-gang, Higher: section R1 = L, R2 = R, R3 = sense (Spec §4.5, §11) | 50 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher Q; pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 3-section footprint from Bourns | R1-1 | Section R1 CCW end | `PEQ_M4_L` | R1404.2, R1405.2 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_Q4_L` | R1407.1, U3402.3 | [ ] | — |
|  |  |  | R1-3 | Section R1 CW end | `PEQ_QB4_L` | R1406.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_M4_R` | R2404.2, R2405.2 | — | [ ] |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_Q4_R` | R2407.1, U3402.5 | — | [ ] |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_QB4_R` | R2406.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R3-2 | Section R3 wiper (sense) | `PEQ_SNS_Q4` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1406 / R2406 | Resistor (R_bq, Q-pot bottom) | 7.87 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_QB4_x` | RV3402.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1407 / R2407 | Resistor (R_Lq, Q-pot wiper load) | 13.3 kΩ 1 % (Q law only; Spec Rev. 0.781) | 1 | 1 | `PEQ_Q4_x` | RV3402.R1-2, U3402.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U3402 | Op-amp, dual OPA1642 (SOIC-8), stage 4 SVF summer A1: section A = L, section B = R (Spec §4.5) | hp = 2 · q − lp (R5 = R4); + input from the Q network | 3 | +IN A | `PEQ_Q4_L` | RV3402.R1-2, R1407.1 | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N14_L` | R1408.2, R1409.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_HP4_L` | R1408.1, RV3403.R1-3 | [ ] | — |
|  |  |  | 5 | +IN B | `PEQ_Q4_R` | RV3402.R2-2, R2407.1 | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N14_R` | R2408.2, R2409.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_HP4_R` | R2408.1, RV3403.R3-3 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1408 / R2408 | Resistor (R5, SVF summer feedback from hp) | 10 kΩ 0.1 %, thin film (R4 = R5, ratio sets f₀; Spec Rev. 0.781) | 1 | 1 | `PEQ_HP4_x` | U3402.1, RV3403.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N14_x` | U3402.2, R1409.2 | [ ] | [ ] |
| R1409 / R2409 | Resistor (R4, SVF summer input from lp) | 10 kΩ 0.1 %, thin film (as R·08) | 1 | 1 | `PEQ_LP4_x` | C1403.2, U3404.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N14_x` | U3402.2, R1408.2 | [ ] | [ ] |
| RV3403 | Frequency pot Bourns PTD905, 5-gang, Higher: sections R1, R2 = L (integrators 1, 2), R3, R4 = R, R5 = sense (Spec §4.5, §11) | 20 kΩ ±10 % (pin style 1), straight linear curve B0 (code to confirm with Bourns); clockwise = higher f₀; factory-order part (DEC-14); pins 1 (CCW) / 2 (wiper) / 3 (CW) per section (DS); 5-section footprint from Bourns | R1-3 | Section R1 CW end | `PEQ_HP4_L` | U3402.1, R1408.1 | [ ] | — |
|  |  |  | R1-2 | Section R1 wiper | `PEQ_FA4_L` | R1411.1 | [ ] | — |
|  |  |  | R1-1 | Section R1 CCW end | `PEQ_FB4_L` | R1410.1 | [ ] | — |
|  |  |  | R2-3 | Section R2 CW end | `PEQ_BP4_L` | R1403.1, R1405.1, C1402.2, U3403.1 | [ ] | — |
|  |  |  | R2-2 | Section R2 wiper | `PEQ_FC4_L` | R1413.1 | [ ] | — |
|  |  |  | R2-1 | Section R2 CCW end | `PEQ_FD4_L` | R1412.1 | [ ] | — |
|  |  |  | R3-3 | Section R3 CW end | `PEQ_HP4_R` | U3402.7, R2408.1 | — | [ ] |
|  |  |  | R3-2 | Section R3 wiper | `PEQ_FA4_R` | R2411.1 | — | [ ] |
|  |  |  | R3-1 | Section R3 CCW end | `PEQ_FB4_R` | R2410.1 | — | [ ] |
|  |  |  | R4-3 | Section R4 CW end | `PEQ_BP4_R` | R2403.1, R2405.1, C2402.2, U3403.7 | — | [ ] |
|  |  |  | R4-2 | Section R4 wiper | `PEQ_FC4_R` | R2413.1 | — | [ ] |
|  |  |  | R4-1 | Section R4 CCW end | `PEQ_FD4_R` | R2412.1 | — | [ ] |
|  |  |  | R5-1 | Section R5 CCW end | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R5-2 | Section R5 wiper (sense) | `PEQ_SNS_F4` | port to the sense RC filter and multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | R5-3 | Section R5 CW end | `+3V3_SNS` | global net (see net index) | [ ] | — |
| R1410 / R2410 | Resistor (R_bf, frequency-pot bottom, integrator 1) | 2.43 kΩ 0.1 %, thin film (sets f₀, HW-EQ-015) | 1 | 1 | `PEQ_FB4_x` | RV3403.R1-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1411 / R2411 | Resistor (R_i, integrator 1 input, law shaping) | 5.62 kΩ 0.1 %, thin film (sets f₀) | 1 | 1 | `PEQ_FA4_x` | RV3403.R1-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N24_x` | C1402.1, U3403.2 | [ ] | [ ] |
| C1402 / C2402 | Capacitor, C0G (C1, integrator 1) | 270 pF C0G 50 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N24_x` | R1411.2, U3403.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_BP4_x` | R1403.1, R1405.1, RV3403.R2-3, U3403.1 | [ ] | [ ] |
| U3403 | Op-amp, dual OPA1642 (SOIC-8), stage 4 integrator A2 (→ bp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | bp = −hp / (s · R_eq · C1) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N24_L` | R1411.2, C1402.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_BP4_L` | R1403.1, R1405.1, RV3403.R2-3, C1402.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N24_R` | R2411.2, C2402.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_BP4_R` | R2403.1, R2405.1, RV3403.R4-3, C2402.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1412 / R2412 | Resistor (R_bf, frequency-pot bottom, integrator 2) | 2.43 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FD4_x` | RV3403.R2-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R1413 / R2413 | Resistor (R_i, integrator 2 input) | 5.62 kΩ 0.1 %, thin film | 1 | 1 | `PEQ_FC4_x` | RV3403.R2-2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_N34_x` | C1403.1, U3404.2 | [ ] | [ ] |
| C1403 / C2403 | Capacitor, C0G (C2, integrator 2) | 6.2 nF C0G 50 V ±2 % (E24, DEC-15; Spec Rev. 0.781); no leak resistor | 1 | 1 | `PEQ_N34_x` | R1413.2, U3404.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_LP4_x` | R1409.1, U3404.1 | [ ] | [ ] |
| U3404 | Op-amp, dual OPA1642 (SOIC-8), stage 4 integrator A3 (→ lp): section A = L, section B = R (Spec §4.5, Rev. 0.78) | lp = −bp / (s · R_eq · C2) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_N34_L` | R1413.2, C1403.1 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_LP4_L` | R1409.1, C1403.2 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_N34_R` | R2413.2, C2403.1 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_LP4_R` | R2409.1, C2403.2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |

## 12. Parametric EQ — re-inverter and output (Spec §4.5)

Five inverting stages invert the signal; the re-inverter (10 kΩ / 10 kΩ, 22 pF across R\_FO, R\_iso 47 Ω outside the loop) restores it (HW-EQ-105) and drives `PEQ_OUT_x` to the mode-routing relays.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U3501 | Op-amp, dual OPA1612 (SOIC-8), re-inverter: section A = L, section B = R (Spec §4.5) | Inverting ×1, restores the polarity (HW-EQ-105) | 3 | +IN A | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 2 | –IN A | `PEQ_SJO_L` | R1501.2, R1502.2, C1501.2 | [ ] | — |
|  |  |  | 1 | OUT A | `PEQ_RO_L` | R1502.1, C1501.1, R1503.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `PEQ_SJO_R` | R2501.2, R2502.2, C2501.2 | — | [ ] |
|  |  |  | 7 | OUT B | `PEQ_RO_R` | R2502.1, C2501.1, R2503.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_PEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_PEQ` | global net (see net index) | [ ] | — |
| R1501 / R2501 | Resistor (R_IO, re-inverter input) | 10 kΩ 0.1 %, thin film (as R_IN; Spec Rev. 0.781) | 1 | 1 | `PEQ_Y4_x` | U3401.1, R1402.1, C1401.1, RV3401.R1-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJO_x` | U3501.2, R1502.2, C1501.2 | [ ] | [ ] |
| R1502 / R2502 | Resistor (R_FO, re-inverter feedback) | 10 kΩ 0.1 %, thin film (matched to R_IO) | 1 | 1 | `PEQ_RO_x` | U3501.1, C1501.1, R1503.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJO_x` | U3501.2, R1501.2, C1501.2 | [ ] | [ ] |
| C1501 / C2501 | Capacitor C0G (C_FO across R_FO, stability) | 22 pF C0G, 50 V, ±5 % (Spec §4.5, Rev. 0.781) | 1 | 1 | `PEQ_RO_x` | U3501.1, R1502.1, R1503.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_SJO_x` | U3501.2, R1501.2, R1502.2 | [ ] | [ ] |
| R1503 / R2503 | Resistor (R_iso, output isolation, outside the loop) | 47 Ω 1 %, thin film, ≥ 0.1 W (negligible dissipation) | 1 | 1 | `PEQ_RO_x` | U3501.1, R1502.1, C1501.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `PEQ_OUT_x` | K605.4 | [ ] | [ ] |

## 13. Mode-routing relays and K-MUTE (Spec Rev. 0.82 §4.2, §10.3)

Five DPDT signal relays, the same part as K601 / K602 (Omron G6K-2F-Y 5 VDC), one pole per channel, coils on the L sheet, each coil on its own drive line. De-energized (NC) = the safe state of HW-MCU-005: both EQ inputs grounded, graphic output selected, bypass, muted. K603 (K-GIN) and K604 (K-PIN) feed each EQ input from `S2_OUT_x` or ground it; K605 (K-EQ2) picks the EQ output onto `EQSEL_x`; K606 (K-EQ1) feeds the pad from `S2_OUT_x` (bypass) or `EQSEL_x`. K607 (K-MUTE) is a series + shunt changeover at the output-buffer input: energized = volume wiper, de-energized = buffer input grounded (HW-MUTE-001). `PAD_IN_x`, `VOL_W_x` and `BUF_IN_x` are ports to stages not yet designed: output-section decisions 3 (DC handling), 4 (pad), 5 (volume), 6 (buffer) and 7 (K-MUTE) may add parts between these relays and those stages (open point 15).

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K603 | Relay K-GIN (graphic-EQ input: Stage 2 / ground, Spec §4.2); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 4 | NO 1 | `S2_OUT_L` | R407.2, R408.1, K604.4, K606.2 | [ ] | — |
|  |  |  | 3 | COM 1 | `GEQ_IN_L` | R701.1, RV900.A-1 | [ ] | — |
|  |  |  | 7 | NC 2 | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 5 | NO 2 | `S2_OUT_R` | R507.2, R508.1, K604.5, K606.7 | — | [ ] |
|  |  |  | 6 | COM 2 | `GEQ_IN_R` | R801.1, RV900.B-1 | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_GIN_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |
| K604 | Relay K-PIN (parametric-EQ input: Stage 2 / ground, Spec §4.2); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 4 | NO 1 | `S2_OUT_L` | R407.2, R408.1, K603.4, K606.2 | [ ] | — |
|  |  |  | 3 | COM 1 | `PEQ_IN_L` | R1001.1, RV3001.R1-1 | [ ] | — |
|  |  |  | 7 | NC 2 | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 5 | NO 2 | `S2_OUT_R` | R507.2, R508.1, K603.5, K606.7 | — | [ ] |
|  |  |  | 6 | COM 2 | `PEQ_IN_R` | R2001.1, RV3001.R2-1 | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_PIN_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |
| K605 | Relay K-EQ2 (graphic / parametric output, Spec §4.2); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `GEQ_OUT_L` | R790.2 | [ ] | — |
|  |  |  | 4 | NO 1 | `PEQ_OUT_L` | R1503.2 | [ ] | — |
|  |  |  | 3 | COM 1 | `EQSEL_L` | K606.4 | [ ] | — |
|  |  |  | 7 | NC 2 | `GEQ_OUT_R` | R890.2 | — | [ ] |
|  |  |  | 5 | NO 2 | `PEQ_OUT_R` | R2503.2 | — | [ ] |
|  |  |  | 6 | COM 2 | `EQSEL_R` | K606.5 | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_EQ2_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |
| K606 | Relay K-EQ1 (bypass / EQ, Spec §4.2); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `S2_OUT_L` | R407.2, R408.1, K603.4, K604.4 | [ ] | — |
|  |  |  | 4 | NO 1 | `EQSEL_L` | K605.3 | [ ] | — |
|  |  |  | 3 | COM 1 | `PAD_IN_L` | port to the −12 dB pad input (undesigned; output-section decisions 3 DC handling and 4 pad) | [ ] | — |
|  |  |  | 7 | NC 2 | `S2_OUT_R` | R507.2, R508.1, K603.5, K604.5 | — | [ ] |
|  |  |  | 5 | NO 2 | `EQSEL_R` | K605.6 | — | [ ] |
|  |  |  | 6 | COM 2 | `PAD_IN_R` | port to the −12 dB pad input (undesigned; output-section decisions 3 DC handling and 4 pad) | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_EQ1_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |
| K607 | Relay K-MUTE (series + shunt at the output-buffer input, HW-MUTE-001, Spec §10.3; de-energized = muted); pole 1 = L, pole 2 = R; coil on the L sheet | Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1, §11): DPDT, Au-alloy bifurcated crossbar contacts, fully sealed; coil 5 V, 21.1 mA (237 Ω, ≈ 100 mW), polarized: pin 1 +, pin 8 –; outside-L SMD 10 × 6.5 × 5.2 mm; pins per the DS top view | 2 | NC 1 | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | 4 | NO 1 | `VOL_W_L` | port from the volume-pot wiper (undesigned; output-section decision 5) | [ ] | — |
|  |  |  | 3 | COM 1 | `BUF_IN_L` | port to the output-buffer input (undesigned; output-section decision 6) | [ ] | — |
|  |  |  | 7 | NC 2 | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 5 | NO 2 | `VOL_W_R` | port from the volume-pot wiper (undesigned; output-section decision 5) | — | [ ] |
|  |  |  | 6 | COM 2 | `BUF_IN_R` | port to the output-buffer input (undesigned; output-section decision 6) | — | [ ] |
|  |  |  | 1 | Coil + | `+5V_RLY` | global net (see net index) | [ ] | — |
|  |  |  | 8 | Coil – | `K_MUTE_DRV` | port to the coil driver (low-side, flyback diode; control stage, decision 4) | [ ] | — |

## 14. Net index (L sheet; R identical with 5xx / 8xx / 2xxx and `_R`, shared parts as listed)

| Net | Pins |
| --- | --- |
| `RCA_IN_L` | J601.3, D401.1, C401.1 (R: `RCA_IN_R` J601.2, D501.1, C501.1) |
| `SGND` | J601.1, D401.2, R401.2, C402.2, J602.1, D402.2, R403.2, C404.2, R406.2, C601.2, C602.2, C603.2, C604.2, C605.2, C606.2, C607.2, C608.2, C609.2, C610.2, C611.2, C612.2, R409.2, C900.–, C909.+, C901.2, C902.2, C903.2, C904.2, C905.2, C906.2, C907.2, C908.2, C911.2, C912.2, C913.2, C914.2, C915.2, C916.2, C917.2, C918.2, C921.2, C922.2, C923.2, C924.2, C925.2, C926.2, C927.2, C928.2, C931.2, C932.2, C933.2, C934.2, C935.2, C936.2, C937.2, C938.2, C941.2, C942.2, C943.2, C944.2, C945.2, C946.2, C947.2, C948.2, C951.2, C952.2, C953.2, C954.2, C955.2, C956.2, C957.2, C958.2, C961.2, C962.2, C963.2, C964.2, C965.2, C966.2, C967.2, C968.2, C971.2, C972.2, C973.2, C974.2, C975.2, C976.2, C977.2, C978.2, C981.2, C982.2, C983.2, C984.2, C985.2, C986.2, C987.2, C988.2, C991.2, C992.2, C993.2, C994.2, C995.2, C996.2, C997.2, C998.2, U901.3, RV901.1, R705.2, U902.3, U911.3, RV911.1, R715.2, U912.3, U921.3, RV921.1, R725.2, U922.3, U931.3, RV931.1, R735.2, U932.3, U941.3, RV941.1, R745.2, U942.3, U951.3, RV951.1, R755.2, U952.3, U961.3, RV961.1, R765.2, U962.3, U971.3, RV971.1, R775.2, U972.3, U981.3, RV981.1, R785.2, U982.3, U991.3, RV991.1, R795.2, U992.3, C3900.–, C3909.+, C3001.2, C3002.2, C3003.2, C3004.2, C3005.2, C3006.2, C3007.2, C3008.2, C3009.2, C3010.2, C3011.2, C3012.2, C3013.2, C3014.2, C3015.2, C3016.2, C3101.2, C3102.2, C3103.2, C3104.2, C3105.2, C3106.2, C3107.2, C3108.2, C3109.2, C3110.2, C3111.2, C3112.2, C3113.2, C3114.2, C3115.2, C3116.2, C3201.2, C3202.2, C3203.2, C3204.2, C3205.2, C3206.2, C3207.2, C3208.2, C3209.2, C3210.2, C3211.2, C3212.2, C3213.2, C3214.2, C3215.2, C3216.2, C3301.2, C3302.2, C3303.2, C3304.2, C3305.2, C3306.2, C3307.2, C3308.2, C3309.2, C3310.2, C3311.2, C3312.2, C3313.2, C3314.2, C3315.2, C3316.2, C3401.2, C3402.2, C3403.2, C3404.2, C3405.2, C3406.2, C3407.2, C3408.2, C3409.2, C3410.2, C3411.2, C3412.2, C3413.2, C3414.2, C3415.2, C3416.2, C3501.2, C3502.2, C3503.2, C3504.2, U3001.3, RV3001.R3-1, RV3002.R3-1, R1006.2, R1007.2, RV3003.R5-1, R1010.2, U3003.3, R1012.2, U3004.3, U3101.3, RV3101.R3-1, RV3102.R3-1, R1106.2, R1107.2, RV3103.R5-1, R1110.2, U3103.3, R1112.2, U3104.3, U3201.3, RV3201.R3-1, RV3202.R3-1, R1206.2, R1207.2, RV3203.R5-1, R1210.2, U3203.3, R1212.2, U3204.3, U3301.3, RV3301.R3-1, RV3302.R3-1, R1306.2, R1307.2, RV3303.R5-1, R1310.2, U3303.3, R1312.2, U3304.3, U3401.3, RV3401.R3-1, RV3402.R3-1, R1406.2, R1407.2, RV3403.R5-1, R1410.2, U3403.3, R1412.2, U3404.3, U3501.3, K603.2, K604.2, K607.2 |
| `RCA_DC_L` | C401.2, R401.1, R402.1 |
| `RCA_RF_L` | R402.2, C402.1, K601.4 |
| `JACK_IN_L` | J602.5, D402.1, C403.1 |
| `JACK_DC_L` | C403.2, R403.1, R404.1 |
| `JACK_RF_L` | R404.2, C404.1, U601.3 |
| `JACK_FB_L` | U601.2, R405.2, R406.1 |
| `JACK_OUT_L` | U601.1, R405.1, K601.2 |
| `+17V` | U601.8, U602.8, U603.8, C601.1, C602.1, C605.1, C606.1, C609.1, C610.1, FB901.1, FB3901.1 |
| `-17V` | U601.4, U602.4, U603.4, C603.1, C604.1, C607.1, C608.1, C611.1, C612.1, FB902.1, FB3902.1 |
| `ANA_L` | K601.3, K602.2 |
| `+5V_RLY` | K601.1, K602.1, K603.1, K604.1, K605.1, K606.1, K607.1 (5 V relay-coil supply from the +6.5 V branch, control-stage decision 4) |
| `K_ANA_DRV` | K601.8 (port to the coil driver (control stage, decision 4)) |
| `DAC_OUT_L` | K602.4 (port to the DAC level pad (DAC stage, undesigned, Spec §3.4)) |
| `S1_IN_L` | K602.3, U602.3, R409.1 |
| `K_SRC_DRV` | K602.8 (port to the coil driver (control stage, decision 4)) |
| `S1_OUT_L` | U602.2, U602.1, U603.3 |
| `S2_FB_L` | U603.2, R408.2, C405.2 |
| `S2_OA_L` | U603.1, R407.1, C405.1 |
| `S2_OUT_L` | R407.2, R408.1, K603.4, K604.4, K606.2 |
| `+17V_GEQ` | FB901.2, C900.+, C901.1, C902.1, C905.1, C906.1, C911.1, C912.1, C915.1, C916.1, C921.1, C922.1, C925.1, C926.1, C931.1, C932.1, C935.1, C936.1, C941.1, C942.1, C945.1, C946.1, C951.1, C952.1, C955.1, C956.1, C961.1, C962.1, C965.1, C966.1, C971.1, C972.1, C975.1, C976.1, C981.1, C982.1, C985.1, C986.1, C991.1, C992.1, C995.1, C996.1, U901.8, U902.8, U911.8, U912.8, U921.8, U922.8, U931.8, U932.8, U941.8, U942.8, U951.8, U952.8, U961.8, U962.8, U971.8, U972.8, U981.8, U982.8, U991.8, U992.8 (graphic-EQ branch after the ferrite filter, Spec §2.4) |
| `-17V_GEQ` | FB902.2, C909.–, C903.1, C904.1, C907.1, C908.1, C913.1, C914.1, C917.1, C918.1, C923.1, C924.1, C927.1, C928.1, C933.1, C934.1, C937.1, C938.1, C943.1, C944.1, C947.1, C948.1, C953.1, C954.1, C957.1, C958.1, C963.1, C964.1, C967.1, C968.1, C973.1, C974.1, C977.1, C978.1, C983.1, C984.1, C987.1, C988.1, C993.1, C994.1, C997.1, C998.1, U901.4, U902.4, U911.4, U912.4, U921.4, U922.4, U931.4, U932.4, U941.4, U942.4, U951.4, U952.4, U961.4, U962.4, U971.4, U972.4, U981.4, U982.4, U991.4, U992.4 (graphic-EQ branch after the ferrite filter, Spec §2.4) |
| `GEQ_SJ0_L` | U901.2, R701.2, R702.2, C701.2, R703.2 |
| `GEQ_Y0_L` | U901.1, R702.1, C701.1, RV900.A-3, R711.1, RV910.A-1 |
| `GEQ_IN_L` | R701.1, RV900.A-1, K603.3 |
| `GEQ_B0_L` | R703.1, C703.2, R706.1, U902.1 |
| `GEQ_W0_L` | RV900.A-2, R704.1 |
| `GEQ_M0_L` | R704.2, R705.1, C703.1, C704.1 |
| `GEQ_SNS0` | RV901.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `+3V3_SNS` | RV901.3, RV911.3, RV921.3, RV931.3, RV941.3, RV951.3, RV961.3, RV971.3, RV981.3, RV991.3, RV3001.R3-3, RV3002.R3-3, RV3003.R5-3, RV3101.R3-3, RV3102.R3-3, RV3103.R5-3, RV3201.R3-3, RV3202.R3-3, RV3203.R5-3, RV3301.R3-3, RV3302.R3-3, RV3303.R5-3, RV3401.R3-3, RV3402.R3-3, RV3403.R5-3 (filtered 3.3 V for the sense tracks and VREF+, control stage decision 7) |
| `GEQ_N0_L` | C704.2, R706.2, U902.2 |
| `GEQ_SJ1_L` | U911.2, R711.2, R712.2, C711.2, R713.2 |
| `GEQ_Y1_L` | U911.1, R712.1, C711.1, RV910.A-3, R721.1, RV920.A-1 |
| `GEQ_B1_L` | R713.1, C713.2, R716.1, U912.1 |
| `GEQ_W1_L` | RV910.A-2, R714.1 |
| `GEQ_M1_L` | R714.2, R715.1, C713.1, C714.1 |
| `GEQ_SNS1` | RV911.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N1_L` | C714.2, R716.2, U912.2 |
| `GEQ_SJ2_L` | U921.2, R721.2, R722.2, C721.2, R723.2 |
| `GEQ_Y2_L` | U921.1, R722.1, C721.1, RV920.A-3, R731.1, RV930.A-1 |
| `GEQ_B2_L` | R723.1, C723.2, R726.1, U922.1 |
| `GEQ_W2_L` | RV920.A-2, R724.1 |
| `GEQ_M2_L` | R724.2, R725.1, C723.1, C724.1 |
| `GEQ_SNS2` | RV921.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N2_L` | C724.2, R726.2, U922.2 |
| `GEQ_SJ3_L` | U931.2, R731.2, R732.2, C731.2, R733.2 |
| `GEQ_Y3_L` | U931.1, R732.1, C731.1, RV930.A-3, R741.1, RV940.A-1 |
| `GEQ_B3_L` | R733.1, C733.2, R736.1, U932.1 |
| `GEQ_W3_L` | RV930.A-2, R734.1 |
| `GEQ_M3_L` | R734.2, R735.1, C733.1, C734.1 |
| `GEQ_SNS3` | RV931.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N3_L` | C734.2, R736.2, U932.2 |
| `GEQ_SJ4_L` | U941.2, R741.2, R742.2, C741.2, R743.2 |
| `GEQ_Y4_L` | U941.1, R742.1, C741.1, RV940.A-3, R751.1, RV950.A-1 |
| `GEQ_B4_L` | R743.1, C743.2, R746.1, U942.1 |
| `GEQ_W4_L` | RV940.A-2, R744.1 |
| `GEQ_M4_L` | R744.2, R745.1, C743.1, C744.1 |
| `GEQ_SNS4` | RV941.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N4_L` | C744.2, R746.2, U942.2 |
| `GEQ_SJ5_L` | U951.2, R751.2, R752.2, C751.2, R753.2 |
| `GEQ_Y5_L` | U951.1, R752.1, C751.1, RV950.A-3, R761.1, RV960.A-1 |
| `GEQ_B5_L` | R753.1, C753.2, R756.1, U952.1 |
| `GEQ_W5_L` | RV950.A-2, R754.1 |
| `GEQ_M5_L` | R754.2, R755.1, C753.1, C754.1 |
| `GEQ_SNS5` | RV951.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N5_L` | C754.2, R756.2, U952.2 |
| `GEQ_SJ6_L` | U961.2, R761.2, R762.2, C761.2, R763.2 |
| `GEQ_Y6_L` | U961.1, R762.1, C761.1, RV960.A-3, R771.1, RV970.A-1 |
| `GEQ_B6_L` | R763.1, C763.2, R766.1, U962.1 |
| `GEQ_W6_L` | RV960.A-2, R764.1 |
| `GEQ_M6_L` | R764.2, R765.1, C763.1, C764.1 |
| `GEQ_SNS6` | RV961.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N6_L` | C764.2, R766.2, U962.2 |
| `GEQ_SJ7_L` | U971.2, R771.2, R772.2, C771.2, R773.2 |
| `GEQ_Y7_L` | U971.1, R772.1, C771.1, RV970.A-3, R781.1, RV980.A-1 |
| `GEQ_B7_L` | R773.1, C773.2, R776.1, U972.1 |
| `GEQ_W7_L` | RV970.A-2, R774.1 |
| `GEQ_M7_L` | R774.2, R775.1, C773.1, C774.1 |
| `GEQ_SNS7` | RV971.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N7_L` | C774.2, R776.2, U972.2 |
| `GEQ_SJ8_L` | U981.2, R781.2, R782.2, C781.2, R783.2 |
| `GEQ_Y8_L` | U981.1, R782.1, C781.1, RV980.A-3, R791.1, RV990.A-1 |
| `GEQ_B8_L` | R783.1, C783.2, R786.1, U982.1 |
| `GEQ_W8_L` | RV980.A-2, R784.1 |
| `GEQ_M8_L` | R784.2, R785.1, C783.1, C784.1 |
| `GEQ_SNS8` | RV981.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N8_L` | C784.2, R786.2, U982.2 |
| `GEQ_SJ9_L` | U991.2, R791.2, R792.2, C791.2, R793.2 |
| `GEQ_Y9_L` | U991.1, R792.1, C791.1, RV990.A-3, R790.1 |
| `GEQ_B9_L` | R793.1, C793.2, R796.1, U992.1 |
| `GEQ_W9_L` | RV990.A-2, R794.1 |
| `GEQ_M9_L` | R794.2, R795.1, C793.1, C794.1 |
| `GEQ_SNS9` | RV991.2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `GEQ_N9_L` | C794.2, R796.2, U992.2 |
| `GEQ_OUT_L` | R790.2, K605.2 |
| `+17V_PEQ` | FB3901.2, C3900.+, C3001.1, C3002.1, C3005.1, C3006.1, C3009.1, C3010.1, C3013.1, C3014.1, C3101.1, C3102.1, C3105.1, C3106.1, C3109.1, C3110.1, C3113.1, C3114.1, C3201.1, C3202.1, C3205.1, C3206.1, C3209.1, C3210.1, C3213.1, C3214.1, C3301.1, C3302.1, C3305.1, C3306.1, C3309.1, C3310.1, C3313.1, C3314.1, C3401.1, C3402.1, C3405.1, C3406.1, C3409.1, C3410.1, C3413.1, C3414.1, C3501.1, C3502.1, U3001.8, U3002.8, U3003.8, U3004.8, U3101.8, U3102.8, U3103.8, U3104.8, U3201.8, U3202.8, U3203.8, U3204.8, U3301.8, U3302.8, U3303.8, U3304.8, U3401.8, U3402.8, U3403.8, U3404.8, U3501.8 |
| `-17V_PEQ` | FB3902.2, C3909.–, C3003.1, C3004.1, C3007.1, C3008.1, C3011.1, C3012.1, C3015.1, C3016.1, C3103.1, C3104.1, C3107.1, C3108.1, C3111.1, C3112.1, C3115.1, C3116.1, C3203.1, C3204.1, C3207.1, C3208.1, C3211.1, C3212.1, C3215.1, C3216.1, C3303.1, C3304.1, C3307.1, C3308.1, C3311.1, C3312.1, C3315.1, C3316.1, C3403.1, C3404.1, C3407.1, C3408.1, C3411.1, C3412.1, C3415.1, C3416.1, C3503.1, C3504.1, U3001.4, U3002.4, U3003.4, U3004.4, U3101.4, U3102.4, U3103.4, U3104.4, U3201.4, U3202.4, U3203.4, U3204.4, U3301.4, U3302.4, U3303.4, U3304.4, U3401.4, U3402.4, U3403.4, U3404.4, U3501.4 |
| `PEQ_SJ0_L` | U3001.2, R1001.2, R1002.2, C1001.2, R1003.2 |
| `PEQ_Y0_L` | U3001.1, R1002.1, C1001.1, RV3001.R1-3, R1101.1, RV3101.R1-1 |
| `PEQ_IN_L` | R1001.1, RV3001.R1-1, K604.3 |
| `PEQ_BP0_L` | R1003.1, R1005.1, RV3003.R2-3, C1002.2, U3003.1 |
| `PEQ_W0_L` | RV3001.R1-2, R1004.1 |
| `PEQ_SNS_G0` | RV3001.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_M0_L` | R1004.2, R1005.2, RV3002.R1-1 |
| `PEQ_Q0_L` | RV3002.R1-2, R1007.1, U3002.3 |
| `PEQ_QB0_L` | RV3002.R1-3, R1006.1 |
| `PEQ_SNS_Q0` | RV3002.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N10_L` | U3002.2, R1008.2, R1009.2 |
| `PEQ_HP0_L` | U3002.1, R1008.1, RV3003.R1-3 |
| `PEQ_LP0_L` | R1009.1, C1003.2, U3004.1 |
| `PEQ_FA0_L` | RV3003.R1-2, R1011.1 |
| `PEQ_FB0_L` | RV3003.R1-1, R1010.1 |
| `PEQ_FC0_L` | RV3003.R2-2, R1013.1 |
| `PEQ_FD0_L` | RV3003.R2-1, R1012.1 |
| `PEQ_SNS_F0` | RV3003.R5-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N20_L` | R1011.2, C1002.1, U3003.2 |
| `PEQ_N30_L` | R1013.2, C1003.1, U3004.2 |
| `PEQ_SJ1_L` | U3101.2, R1101.2, R1102.2, C1101.2, R1103.2 |
| `PEQ_Y1_L` | U3101.1, R1102.1, C1101.1, RV3101.R1-3, R1201.1, RV3201.R1-1 |
| `PEQ_BP1_L` | R1103.1, R1105.1, RV3103.R2-3, C1102.2, U3103.1 |
| `PEQ_W1_L` | RV3101.R1-2, R1104.1 |
| `PEQ_SNS_G1` | RV3101.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_M1_L` | R1104.2, R1105.2, RV3102.R1-1 |
| `PEQ_Q1_L` | RV3102.R1-2, R1107.1, U3102.3 |
| `PEQ_QB1_L` | RV3102.R1-3, R1106.1 |
| `PEQ_SNS_Q1` | RV3102.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N11_L` | U3102.2, R1108.2, R1109.2 |
| `PEQ_HP1_L` | U3102.1, R1108.1, RV3103.R1-3 |
| `PEQ_LP1_L` | R1109.1, C1103.2, U3104.1 |
| `PEQ_FA1_L` | RV3103.R1-2, R1111.1 |
| `PEQ_FB1_L` | RV3103.R1-1, R1110.1 |
| `PEQ_FC1_L` | RV3103.R2-2, R1113.1 |
| `PEQ_FD1_L` | RV3103.R2-1, R1112.1 |
| `PEQ_SNS_F1` | RV3103.R5-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N21_L` | R1111.2, C1102.1, U3103.2 |
| `PEQ_N31_L` | R1113.2, C1103.1, U3104.2 |
| `PEQ_SJ2_L` | U3201.2, R1201.2, R1202.2, C1201.2, R1203.2 |
| `PEQ_Y2_L` | U3201.1, R1202.1, C1201.1, RV3201.R1-3, R1301.1, RV3301.R1-1 |
| `PEQ_BP2_L` | R1203.1, R1205.1, RV3203.R2-3, C1202.2, U3203.1 |
| `PEQ_W2_L` | RV3201.R1-2, R1204.1 |
| `PEQ_SNS_G2` | RV3201.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_M2_L` | R1204.2, R1205.2, RV3202.R1-1 |
| `PEQ_Q2_L` | RV3202.R1-2, R1207.1, U3202.3 |
| `PEQ_QB2_L` | RV3202.R1-3, R1206.1 |
| `PEQ_SNS_Q2` | RV3202.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N12_L` | U3202.2, R1208.2, R1209.2 |
| `PEQ_HP2_L` | U3202.1, R1208.1, RV3203.R1-3 |
| `PEQ_LP2_L` | R1209.1, C1203.2, U3204.1 |
| `PEQ_FA2_L` | RV3203.R1-2, R1211.1 |
| `PEQ_FB2_L` | RV3203.R1-1, R1210.1 |
| `PEQ_FC2_L` | RV3203.R2-2, R1213.1 |
| `PEQ_FD2_L` | RV3203.R2-1, R1212.1 |
| `PEQ_SNS_F2` | RV3203.R5-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N22_L` | R1211.2, C1202.1, U3203.2 |
| `PEQ_N32_L` | R1213.2, C1203.1, U3204.2 |
| `PEQ_SJ3_L` | U3301.2, R1301.2, R1302.2, C1301.2, R1303.2 |
| `PEQ_Y3_L` | U3301.1, R1302.1, C1301.1, RV3301.R1-3, R1401.1, RV3401.R1-1 |
| `PEQ_BP3_L` | R1303.1, R1305.1, RV3303.R2-3, C1302.2, U3303.1 |
| `PEQ_W3_L` | RV3301.R1-2, R1304.1 |
| `PEQ_SNS_G3` | RV3301.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_M3_L` | R1304.2, R1305.2, RV3302.R1-1 |
| `PEQ_Q3_L` | RV3302.R1-2, R1307.1, U3302.3 |
| `PEQ_QB3_L` | RV3302.R1-3, R1306.1 |
| `PEQ_SNS_Q3` | RV3302.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N13_L` | U3302.2, R1308.2, R1309.2 |
| `PEQ_HP3_L` | U3302.1, R1308.1, RV3303.R1-3 |
| `PEQ_LP3_L` | R1309.1, C1303.2, U3304.1 |
| `PEQ_FA3_L` | RV3303.R1-2, R1311.1 |
| `PEQ_FB3_L` | RV3303.R1-1, R1310.1 |
| `PEQ_FC3_L` | RV3303.R2-2, R1313.1 |
| `PEQ_FD3_L` | RV3303.R2-1, R1312.1 |
| `PEQ_SNS_F3` | RV3303.R5-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N23_L` | R1311.2, C1302.1, U3303.2 |
| `PEQ_N33_L` | R1313.2, C1303.1, U3304.2 |
| `PEQ_SJ4_L` | U3401.2, R1401.2, R1402.2, C1401.2, R1403.2 |
| `PEQ_Y4_L` | U3401.1, R1402.1, C1401.1, RV3401.R1-3, R1501.1 |
| `PEQ_BP4_L` | R1403.1, R1405.1, RV3403.R2-3, C1402.2, U3403.1 |
| `PEQ_W4_L` | RV3401.R1-2, R1404.1 |
| `PEQ_SNS_G4` | RV3401.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_M4_L` | R1404.2, R1405.2, RV3402.R1-1 |
| `PEQ_Q4_L` | RV3402.R1-2, R1407.1, U3402.3 |
| `PEQ_QB4_L` | RV3402.R1-3, R1406.1 |
| `PEQ_SNS_Q4` | RV3402.R3-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N14_L` | U3402.2, R1408.2, R1409.2 |
| `PEQ_HP4_L` | U3402.1, R1408.1, RV3403.R1-3 |
| `PEQ_LP4_L` | R1409.1, C1403.2, U3404.1 |
| `PEQ_FA4_L` | RV3403.R1-2, R1411.1 |
| `PEQ_FB4_L` | RV3403.R1-1, R1410.1 |
| `PEQ_FC4_L` | RV3403.R2-2, R1413.1 |
| `PEQ_FD4_L` | RV3403.R2-1, R1412.1 |
| `PEQ_SNS_F4` | RV3403.R5-2 (port to the sense RC filter and multiplexer (control stage, decision 3)) |
| `PEQ_N24_L` | R1411.2, C1402.1, U3403.2 |
| `PEQ_N34_L` | R1413.2, C1403.1, U3404.2 |
| `PEQ_SJO_L` | U3501.2, R1501.2, R1502.2, C1501.2 |
| `PEQ_RO_L` | U3501.1, R1502.1, C1501.1, R1503.1 |
| `PEQ_OUT_L` | R1503.2, K605.4 |
| `EQSEL_L` | K605.3, K606.4 |
| `PAD_IN_L` | K606.3 (port to the −12 dB pad (undesigned)) |
| `VOL_W_L` | K607.4 (port from the volume-pot wiper (undesigned)) |
| `BUF_IN_L` | K607.3 (port to the output-buffer input (undesigned)) |
| `K_GIN_DRV` | K603.8 (port to the coil driver (control stage, decision 4)) |
| `K_PIN_DRV` | K604.8 (port to the coil driver (control stage, decision 4)) |
| `K_EQ2_DRV` | K605.8 (port to the coil driver (control stage, decision 4)) |
| `K_EQ1_DRV` | K606.8 (port to the coil driver (control stage, decision 4)) |
| `K_MUTE_DRV` | K607.8 (port to the coil driver (control stage, decision 4)) |

## 15. Ports to stages not yet designed

| Net | Goes to | Decided in |
| --- | --- | --- |
| `DAC_OUT_L` / `DAC_OUT_R` | DAC level pad after the PCM5102A (starting values 100 Ω / 2.0 kΩ, Spec §3.4) | DAC stage (undesigned) |
| `K_ANA_DRV`, `K_SRC_DRV`, `K_GIN_DRV`, `K_PIN_DRV`, `K_EQ2_DRV`, `K_EQ1_DRV`, `K_MUTE_DRV` | Seven low-side coil drivers with flyback diodes (transistor or MOSFET + diode, or a ULN2003A-class array; ≥ 21.1 mA per G6K coil; Spec Rev. 0.82 §10.3, §11) | Control stage, decision 4 |
| `PAD_IN_L` / `PAD_IN_R` | −12 dB pad input, from K-EQ1's common (pad undesigned; DC handling may add parts here) | Output section, decisions 3 (DC handling) and 4 (pad) |
| `VOL_W_L` / `VOL_W_R` | Volume-pot wiper, to K-MUTE's NO contact (HW-VOL-001) | Output section, decision 5 (volume) |
| `BUF_IN_L` / `BUF_IN_R` | Output-buffer input, from K-MUTE's common (HW-FE-006) | Output section, decisions 6 (buffer) and 7 (K-MUTE) |
| `+5V_RLY` | 5 V relay-coil supply for the seven G6K coils (rated voltage only, DS), made from the +6.5 V branch (Spec §2.4, §11): regulator or series resistor | Control stage, decision 4 / power tree |
| `+17V`, `-17V` | Zone A low-noise LDOs (TPS7A4701 / TPS7A3301 class, Spec §11) | Power-supply stage |
| `GEQ_SNS0` … `GEQ_SNS9` | Graphic-EQ sense-slider wipers to one RC filter each and the sense multiplexers (2 × CD4097B), then the MCU ADC (HW-EQ-014) | Control stage, decision 3 (RC values by its settling simulation) |
| `+3V3_SNS` | Filtered 3.3 V (no external reference since Rev. 0.81): the CW ends of the 10 graphic-EQ sense sliders and the 15 parametric-EQ sense gangs, also VREF+ of the ADC | Control stage, decision 7 (filter values) |
| `+17V_GEQ`, `-17V_GEQ` | Made here from `+17V` / `-17V` by FB901 / FB902 and C900 / C909 | This table (§7) |
| `PEQ_SNS_G0…4`, `PEQ_SNS_Q0…4`, `PEQ_SNS_F0…4` | 15 sense gangs (gain, Q, frequency per band) to one RC filter each and the sense multiplexers, then the MCU ADC (HW-PEQ-004, HW-DISP-020) | Control stage, decision 3 (RC values by its settling simulation; 25 sense inputs in total) |
| `+17V_PEQ`, `-17V_PEQ` | Made here from `+17V` / `-17V` by FB3901 / FB3902 and C3900 / C3909 | This table (§10) |

## 16. Open points and their resolution

| # | Point | Status | Resolution |
| --- | --- | --- | --- |
| 1 | K-ANA de-energized state | Closed (Rev. 0.4) | Jack = de-energized (Hardware Requirements / Specifications Rev. 0.8, HW-IN-013, HW-MCU-005): K601 NC1 / NC2 = jack, NO1 / NO2 = RCA. |
| 2 | RF-filter parts | Closed (Rev. 0.2) | 1 kΩ 1 % thin film 0603; 220 pF C0G 50 V ±5 % 0603 (Spec Rev. 0.742 §3.1). |
| 3 | Stage 1 Z-buffer package | Closed (Rev. 0.2) | One dual OPA1642 for both channels, U602 (Spec Rev. 0.742 §7.3). |
| 4 | Connector and relay pin numbers | Closed (jack Rev. 0.5, relays Rev. 0.8, RCA Rev. 0.9) | Jack: Switchcraft 35RAPC2BH3, 1 sleeve / 2 ring / 5 tip (J602, Spec Rev. 0.801). Relays: Omron G6K-2F-Y 5 VDC (Spec Rev. 0.82 §3.1), DS top view: coil 1 + / 8 –, pole 1 NC 2 / COM 3 / NO 4, pole 2 NC 7 / COM 6 / NO 5. RCA: dual jack Same Sky RCJ-2232 (J601, Spec Rev. 0.822), 1 both sleeves / 2 X2 centre (R) / 3 X1 centre (L); still to confirm on a sample: which stacked jack is X1, and that the mounting tab and locating legs are plastic (not tied to the barrel). |
| 5 | Z-buffer input during relay changes | Closed (Rev. 0.2) | R409 / R509 10 MΩ 1 % from `S1_IN_x` to SGND (Spec Rev. 0.742 §3.1; Z\_in 97.9 kΩ at 1 kHz, Calc §4). |
| 6 | Graphic-EQ branch filter | Closed (Rev. 0.2) | FB901 / FB902 ≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω; C900 / C909 47 µF 35 V low-ESR electrolytic (Spec Rev. 0.742 §2.4, Calc §15.5). |
| 7 | Graphic-EQ capacitor ratings | Closed (Rev. 0.2) | C1 / C2 polypropylene 63 V or C0G 50 V ±2 %; C\_F 10 pF C0G 50 V ±5 % (Spec Rev. 0.742 §4.4). C\_W and the sense capacitors C7b5 removed in Rev. 0.7. |
| 8 | Slider part and pins | Closed (Rev. 0.2) | Bourns PTA6044-2210DPB203; pins 1 / 2 / 3 per gang (DS schematic); mounted with the pin-3 end at the top (boost up). Sense slider (Rev. 0.7): PTA6043-2010DPB103, pins 1 / 2 / 3, ganged by one knob cap (custom part, panel design). Check the physical pin positions against the DS drawings when drawing the footprints. |
| 9 | Slider-reading offset | Superseded (Rev. 0.7) | The DC pilot and its per-unit calibration are removed; the sense sliders are read directly (Spec Rev. 0.81 §4.4). |
| 10 | Graphic-EQ package sharing | Closed (Rev. 0.2) | As specified (Spec §4.4): one dual OPA1612 and one dual OPA1642 per band, shared by L and R; place each band's L and R parts near their packages. |
| 11 | PTD903 / PTD905 pin numbers and section order | Closed (Rev. 0.5) | PTD90 datasheet: pins 1 CCW / 2 wiper / 3 CW per section (the 1–2 voltage rises clockwise), sections R1 … R5 from the mounting surface. The datasheet draws only 1-, 2-, 4-, 6- and 8-section bodies: the PTD903 / PTD905 footprints and the B0 order code come from Bourns with the factory order (Spec Rev. 0.801 §4.5). |
| 12 | Parametric-EQ branch filter and capacitor ratings | Closed (Rev. 0.3) | As the graphic EQ (Spec Rev. 0.781 §2.4, §4.5): FB3901 / FB3902 bead ≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω; C3900 / C3909 47 µF 35 V low-ESR; C1 / C2 polypropylene 63 V or C0G 50 V ±2 %; C\_F, C\_FO C0G 50 V ±5 %. |
| 13 | Tolerance of R\_d, R\_bq, R\_Lq, R4, R5 | Closed (Rev. 0.3) | R\_d pair, R4, R5 (and the re-inverter R\_IO = R\_FO) 0.1 % thin film; R\_bq, R\_Lq 1 % (Spec Rev. 0.781 §4.5; Calc §16.4). |
| 14 | Integrator leak resistor | Closed (Rev. 0.3) | Not fitted, no footprint: the filter's loop sets the integrators' DC (Spec Rev. 0.781 §4.5, Calc §16.2). Worst-case output DC ≈ 44 mV at the Stage 4 input, inside HW-PA-005. |
| 15 | Parts between the output-section relays and the pad, volume and buffer | **Open** | `PAD_IN_x`, `VOL_W_x`, `BUF_IN_x` are ports (§13): the output-section decisions 3 (DC handling, HW-FE-005), 4 (pad), 5 (volume), 6 (buffer) and 7 (K-MUTE details) may add parts (DC-blocking capacitors, resistors) between K-EQ1 / K-MUTE and those stages; the table is extended when they are decided. |
