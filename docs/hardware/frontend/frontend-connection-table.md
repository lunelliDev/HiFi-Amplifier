# Hi-Fi Stereo Amplifier — Front-End Connection Table (Stages 1–2 and graphic EQ) Rev. 0.2

**Date:** Nov 21, 2026 · **Author:** Cristian Camilo Osorio Mesa · **Status:** design (Stage 1 and Stage 2 simulated alone, front-end round 1 and `run_stage2_iso.py`; graphic EQ simulated, final round `run_geq_cas.py`; not built)

**Source:** Hardware Specifications Rev. 0.742 §2.4, §3.1, §3.4, §4.2, §4.9, §7.3, §11 (circuit and parts), Hardware Design Calculations Rev. 0.742 §4, §5.1, §5.5 (values, ratings), simulation netlist `simulations/frontend/frontend.py` (topology); graphic EQ: Hardware Specifications Rev. 0.742 §2.4, §4.4, §11, Calculations Rev. 0.742 §15, netlist `simulations/frontend/run_geq_cas.py`, datasheets in `docs/datasheets/` (OPA1642, OPA1612, PESD5V0G1BL pinouts). Companion file: `frontend-connection-table.csv` (one row per pin, Drawn / Checked columns). Drawing-step extracts: `docs/hardware/extractions/frontend-step01…10-*.csv` (06–10: graphic EQ).

**Change history**

- Rev. 0.1 (Nov 20, 2026): first issue; Stage 1 (RCA and jack input networks, jack ×2 stage, input relays K-ANA / K-SRC, Z-buffer) and Stage 2 (preamp with output isolation network), for drawing the schematic. The table is a guide only: the schematic may use other net names, designators and part letters. Nov 21, 2026 (before the first commit, same revision): graphic EQ added (§7–§9: branch filter and decoupling, the ten cascade stages, slider sensing; Hardware Specifications Rev. 0.741 §4.4); net index, ports and open points extended.
- Rev. 0.2 (Nov 21, 2026): open points closed by the author's decisions (Hardware Specifications Rev. 0.742): RF-filter ratings (R402 / R404 1 kΩ 1 % thin film, C402 / C404 220 pF C0G 50 V ±5 %); one dual OPA1642 for both Z-buffer channels; new Z-buffer bias resistors R409 / R509 10 MΩ; graphic-EQ branch filter (bead ≈ 600 Ω at 100 MHz, 47 µF 35 V electrolytic, polarised pins); graphic-EQ capacitor ratings; slider Bourns PTA6044-2210DPB203 with pins 1 / 2 / 3 per gang; slider-reading offset handled in firmware. Still open: connector and relay pin numbers, the K-ANA swap (§12).

## 0. How to read this table

- **Scope:** front-end Stage 1 (Hardware Specifications §3.1, §7.3; Rev. 0.5.560, CR-33) and Stage 2 (§4.9; Rev. 0.5.565, CR-34). It ends at the DAC level pad (`DAC_OUT_x`, DAC stage undesigned) and at the Stage 2 output (`S2_OUT_x`), which goes to the mode-routing relays (control stage, not yet designed) and the pad. **Graphic EQ (§7–§9):** from the EQ input `GEQ_IN_x` (from the mode-routing relays) through the ten cascade stages to `GEQ_OUT_x` (to the mode-routing relays), with the DC-pilot slider sensing up to the sense nodes `GEQ_SNS0…9` (to the sense multiplexer, control stage) and the +3.0 V reference `VREF_3V0` (REF3030, control stage). The parametric EQ is added when its revision is written.
- **Sheets:** one schematic sheet per channel. Designators: **4xx = left**, **5xx = right**, shared parts **6xx** (connectors, relays, dual op-amps, decoupling). Dual op-amps: section A on the L sheet, section B on the R sheet, supply pins with the decoupling on the L sheet. Relays: pole 1 on the L sheet, pole 2 on the R sheet, coil on the L sheet. Match the part letters to your library. Designators 4xx–6xx are new (Stage 4 uses 1xx–3xx). **Graphic EQ: 7xx = left, 8xx = right, 9xx = shared, band-coded:** the middle digit is the band (0 = 31.5 Hz … 9 = 16 kHz), the last digit the part's job in the stage (R·b1 R\_IN, R·b2 R\_F, R·b3 R\_B, R·b4 / R·b5 / R·b6 MFB R1 / R2 / R3, R·b7 / R·b8 sense; C·b1 C\_F, C·b2 C\_W, C·b3 / C·b4 MFB C1 / C2, C·b5 sense; U9b1 summing OPA1612, U9b2 band-pass OPA1642, RV9b0 slider, C9b1…C9b8 their decoupling; R709 / R799 the pilot resistors, R790 R\_iso). Sliders: gang A on the L sheet, gang B on the R sheet.
- **Zones:** RCA network (§2) in Zone S at the rear panel; jack network and ×2 stage (§3) at the jack (front panel, Zone A, DEC-24); relays, Stage 1, Stage 2 and the graphic EQ in Zone A (Spec §2.1); the sliders on the front panel.
- **Net labels:** channel nets end in `_L` / `_R`; the table shows `NAME_x` and `Ref L / Ref R`. Global nets: `SGND` (signal ground), `+17V`, `-17V` (Zone A front-end rails from the local LDOs, Spec §2.4; the same nets feed the Stage 4 DC servo), `+17V_GEQ`, `-17V_GEQ` (the graphic-EQ branch after its ferrite filter), `VREF_3V0` (+3.0 V sense reference, REF3030, control stage decision 3), `+6V5_RLY` (relay-coil supply from the +6.5 V branch; never an analog rail, Spec §2.4).
- **Pin numbers:** SOIC-8 OPA1642 / OPA1612 standard dual pinout (DS): 1 OUT A, 2 –IN A, 3 +IN A, 4 V–, 5 +IN B, 6 –IN B, 7 OUT B, 8 V+. DFN1006-2 PESD5V0G1BL: 1 K1, 2 K2 (bidirectional, either orientation). Film and ceramic capacitors and resistors: 1 / 2 (no polarity). RCA pair, jack and relays: pin names only (T / S, T / R / S, COM / NC / NO / coil) — the part is not chosen; write the numbers when it is. Sliders (PTA6044, DS schematic): pins 1 / 2 / 3 per gang, written A-1 … A-3 (gang A, L) and B-1 … B-3 (gang B, R). Ferrite beads: 1 / 2. Electrolytic capacitors: + / –.
- **Relay states (as written in Spec Rev. 0.742 §3.1, §3.4):** K-ANA de-energized (NC) = RCA, energized (NO) = jack; K-SRC de-energized (NC) = analog, energized (NO) = DAC. **Pending:** the Rev. 0.8 draft (control stage, decision 1, HW-IN-013 MOD) makes the jack the de-energized input: K601 NC ↔ NO swap when Rev. 0.8 is written.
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
| J601 | RCA input pair, panel mount, gold-plated, insulated from chassis (Spec §3.1, §11; part to verify) | Rear panel; pin numbers per the chosen part | T-L | Tip L | `RCA_IN_L` | D401.1, C401.1 | [ ] | — |
|  |  |  | S-L | Sleeve L | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | T-R | Tip R | `RCA_IN_R` | D501.1, C501.1 | — | [ ] |
|  |  |  | S-R | Sleeve R | `SGND` | global net (see net index) | — | [ ] |
| D401 / D501 | ESD diode, Nexperia PESD5V0G1BL (DFN1006-2, bidirectional) | V_RWM 5 V, I_RM ≤ 100 nA, C_d 11 pF typ / 18 pF max, IEC 61000-4-2 level 4 (HW-IN-016); at the connector, before the capacitor | 1 | K1 | `RCA_IN_x` | J601.T-L, C401.1 | [ ] | [ ] |
|  |  |  | 2 | K2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C401 / C501 | Capacitor, polypropylene film (DC block) | 4.7 µF, ≥ 50 V (HW-IN-015: 0.34 Hz with the 100 kΩ) | 1 | 1 | `RCA_IN_x` | J601.T-L, D401.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `RCA_DC_x` | R401.1, R402.1 | [ ] | [ ] |
| R401 / R501 | Resistor (input resistor) | 100 kΩ 1 % (Calc §4; ≤ 2.83 V peak, negligible power) | 1 | 1 | `RCA_DC_x` | C401.2, R402.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R402 / R502 | Resistor (RF filter, series) | 1 kΩ 1 %, thin film, 0603 (Rev. 2.0 value; ratings Spec Rev. 0.742) | 1 | 1 | `RCA_DC_x` | C401.2, R401.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `RCA_RF_x` | C402.1, K601.NC1 | [ ] | [ ] |
| C402 / C502 | Capacitor C0G (RF filter, shunt) | 220 pF C0G, 50 V, ±5 %, 0603 (f_c 723 kHz ± 6 %; ratings Spec Rev. 0.742) | 1 | 1 | `RCA_RF_x` | R402.2, K601.NC1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |

## 3. Jack input network and ×2 stage (Zone A, front panel)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| J602 | 3.5 mm stereo TRS jack, panel mount, insulated (Spec §3.1, §11; e.g. CUI SJ1-3533NG class, part to verify) | Front panel (DEC-24); built-in switch contacts not used; pin numbers per the chosen part | T | Tip (L) | `JACK_IN_L` | D402.1, C403.1 | [ ] | — |
|  |  |  | S | Sleeve | `SGND` | global net (see net index) | [ ] | — |
|  |  |  | R | Ring (R) | `JACK_IN_R` | D502.1, C503.1 | — | [ ] |
| D402 / D502 | ESD diode, Nexperia PESD5V0G1BL (DFN1006-2, bidirectional) | As D401; on tip (L) and ring (R), at the jack, before the capacitor | 1 | K1 | `JACK_IN_x` | J602.T, C403.1 | [ ] | [ ] |
|  |  |  | 2 | K2 | `SGND` | global net (see net index) | [ ] | [ ] |
| C403 / C503 | Capacitor, polypropylene film (DC block) | 4.7 µF, ≥ 50 V | 1 | 1 | `JACK_IN_x` | J602.T, D402.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `JACK_DC_x` | R403.1, R404.1 | [ ] | [ ] |
| R403 / R503 | Resistor (input resistor) | 100 kΩ 1 % | 1 | 1 | `JACK_DC_x` | C403.2, R404.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| R404 / R504 | Resistor (RF filter, series) | 1 kΩ (as R402) | 1 | 1 | `JACK_DC_x` | C403.2, R403.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `JACK_RF_x` | C404.1, U601.3 | [ ] | [ ] |
| C404 / C504 | Capacitor C0G (RF filter, shunt) | 220 pF C0G (as C402) | 1 | 1 | `JACK_RF_x` | R404.2, U601.3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |
| U601 | Op-amp, dual OPA1642 (SOIC-8), jack ×2 stage: section A = L, section B = R (Spec §3.1, §7.3) | Non-inverting ×2 (+6.0 dB, HW-IN-014); ±17 V | 3 | +IN A | `JACK_RF_L` | R404.2, C404.1 | [ ] | — |
|  |  |  | 2 | –IN A | `JACK_FB_L` | R405.2, R406.1 | [ ] | — |
|  |  |  | 1 | OUT A | `JACK_OUT_L` | R405.1, K601.NO1 | [ ] | — |
|  |  |  | 5 | +IN B | `JACK_RF_R` | R504.2, C504.1 | — | [ ] |
|  |  |  | 6 | –IN B | `JACK_FB_R` | R505.2, R506.1 | — | [ ] |
|  |  |  | 7 | OUT B | `JACK_OUT_R` | R505.1, K601.NO2 | — | [ ] |
|  |  |  | 8 | V+ | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V` | global net (see net index) | [ ] | — |
| R405 / R505 | Resistor (jack stage Rf) | 1 kΩ 0.1 %, thin film (HW-IN-014) | 1 | 1 | `JACK_OUT_x` | U601.1, K601.NO1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `JACK_FB_x` | U601.2, R406.1 | [ ] | [ ] |
| R406 / R506 | Resistor (jack stage Rg) | 1 kΩ 0.1 %, thin film | 1 | 1 | `JACK_FB_x` | U601.2, R405.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | [ ] |

## 4. Input relays K-ANA and K-SRC

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K601 | Relay K-ANA (RCA / jack, HW-IN-013); pole 1 = L, pole 2 = R; coil on the L sheet | DPDT signal relay: gold-clad (preferably bifurcated) contacts for dry circuits, ≤ 100 mΩ, ≥ 80 dB isolation at 10 kHz, 5 V coil ≤ 150 mW, sealed (Spec §3.1); part chosen with the control stage (MCU decision 4); pin numbers per that part | NC1 | NC 1 | `RCA_RF_L` | R402.2, C402.1 | [ ] | — |
|  |  |  | NO1 | NO 1 | `JACK_OUT_L` | U601.1, R405.1 | [ ] | — |
|  |  |  | COM1 | COM 1 | `ANA_L` | K602.NC1 | [ ] | — |
|  |  |  | NC2 | NC 2 | `RCA_RF_R` | R502.2, C502.1 | — | [ ] |
|  |  |  | NO2 | NO 2 | `JACK_OUT_R` | U601.7, R505.1 | — | [ ] |
|  |  |  | COM2 | COM 2 | `ANA_R` | K602.NC2 | — | [ ] |
|  |  |  | C+ | Coil + | `+6V5_RLY` | global net (see net index) | [ ] | — |
|  |  |  | C– | Coil – | `K_ANA_DRV` | port to the relay driver (control stage, MCU decision 4) | [ ] | — |
| K602 | Relay K-SRC (analog / DAC, HW-IN-010); pole 1 = L, pole 2 = R; coil on the L sheet | DPDT signal relay: gold-clad (preferably bifurcated) contacts for dry circuits, ≤ 100 mΩ, ≥ 80 dB isolation at 10 kHz, 5 V coil ≤ 150 mW, sealed (Spec §3.1); part chosen with the control stage (MCU decision 4); pin numbers per that part | NC1 | NC 1 | `ANA_L` | K601.COM1 | [ ] | — |
|  |  |  | NO1 | NO 1 | `DAC_OUT_L` | port to the DAC level pad (DAC stage, undesigned, Spec §3.4) | [ ] | — |
|  |  |  | COM1 | COM 1 | `S1_IN_L` | U602.3, R409.1 | [ ] | — |
|  |  |  | NC2 | NC 2 | `ANA_R` | K601.COM2 | — | [ ] |
|  |  |  | NO2 | NO 2 | `DAC_OUT_R` | port to the DAC level pad (DAC stage, undesigned) | — | [ ] |
|  |  |  | COM2 | COM 2 | `S1_IN_R` | U602.5, R509.1 | — | [ ] |
|  |  |  | C+ | Coil + | `+6V5_RLY` | global net (see net index) | [ ] | — |
|  |  |  | C– | Coil – | `K_SRC_DRV` | port to the relay driver (control stage, MCU decision 4) | [ ] | — |

## 5. Stage 1 Z-buffer

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| U602 | Op-amp, dual OPA1642 (SOIC-8), Stage 1 Z-buffer: section A = L, section B = R (Spec §7.3) | Unity-gain follower; clips at +13.5 V / −16.5 V (Calc §5.1); ±17 V | 3 | +IN A | `S1_IN_L` | K602.COM1, R409.1 | [ ] | — |
|  |  |  | 2 | –IN A | `S1_OUT_L` | U602.1, U603.3 | [ ] | — |
|  |  |  | 1 | OUT A | `S1_OUT_L` | U602.2, U603.3 | [ ] | — |
|  |  |  | 5 | +IN B | `S1_IN_R` | K602.COM2, R509.1 | — | [ ] |
|  |  |  | 6 | –IN B | `S1_OUT_R` | U602.7, U603.5 | — | [ ] |
|  |  |  | 7 | OUT B | `S1_OUT_R` | U602.6, U603.5 | — | [ ] |
|  |  |  | 8 | V+ | `+17V` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V` | global net (see net index) | [ ] | — |
| R409 / R509 | Resistor (Z-buffer input bias) | 10 MΩ 1 %, 0603 (holds the input while K-SRC transfers; Spec §3.1, Rev. 0.742) | 1 | 1 | `S1_IN_x` | K602.COM1, U602.3 | [ ] | [ ] |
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
|  |  |  | 2 | 2 | `S2_OUT_x` | R408.1; port to the mode-routing relays (control stage, MCU decision 4) and the pad | [ ] | [ ] |
| R408 / R508 | Resistor (R_f, feedback from the load side) | 100 Ω 1 %, thin film | 1 | 1 | `S2_OUT_x` | R407.2; port to the mode-routing relays (control stage, MCU decision 4) and the pad | [ ] | [ ] |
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

Ten identical stages per channel in signal order; stage b takes `GEQ_Y(b−1)_x` (stage 0: `GEQ_IN_x`) and gives `GEQ_Yb_x`. Summing amplifier: R\_IN from the stage input, R\_F and C\_F from its output, R\_B from the band-pass output into `GEQ_SJb_x`. Slider track from the stage input (end 1, cut) to the stage output (end 3, boost); the wiper `GEQ_Wb_x` drives the MFB band-pass through C\_W. MFB: R1 from `GEQ_WCb_x` to `GEQ_Mb_x`, R2 to SGND, C1 to the output `GEQ_Bb_x`, C2 to –IN `GEQ_Nb_x`, R3 from the output to –IN. Ten inverting stages: non-inverting overall. Stage 0 also takes the DC pilot (R709 from `VREF_3V0`), stage 9 its cancellation (R799) and R\_iso (R790) to `GEQ_OUT_x`. Values (Calculations §15.2):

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
|  |  |  | 2 | –IN A | `GEQ_SJ0_L` | R701.2, R702.2, C701.2, R703.2, R709.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y0_L` | R702.1, C701.1, RV900.A-3, R711.1, RV910.A-1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ0_R` | R801.2, R802.2, C801.2, R803.2, R809.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y0_R` | R802.1, C801.1, RV900.B-3, R811.1, RV910.B-1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R701 / R801 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_IN_x` | RV900.A-1; port from the mode-routing relays (graphic-EQ input; grounded when the EQ is not selected, HW-MODE-002; control stage, MCU decision 4) | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R702.2, C701.2, R703.2, R709.2 | [ ] | [ ] |
| R702 / R802 | Resistor (R_F, feedback) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y0_x` | U901.1, C701.1, RV900.A-3, R711.1, RV910.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, C701.2, R703.2, R709.2 | [ ] | [ ] |
| C701 / C801 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y0_x` | U901.1, R702.1, RV900.A-3, R711.1, RV910.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, R702.2, R703.2, R709.2 | [ ] | [ ] |
| R703 / R803 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B0_x` | C703.2, R706.1, U902.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, R702.2, C701.2, R709.2 | [ ] | [ ] |
| RV900 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 31.5 Hz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_IN_L` | R701.1; port from the mode-routing relays (graphic-EQ input; grounded when the EQ is not selected, HW-MODE-002; control stage, MCU decision 4) | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W0_L` | C702.1, R707.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y0_L` | U901.1, R702.1, C701.1, R711.1, RV910.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_IN_R` | R801.1; port from the mode-routing relays (graphic-EQ input; grounded when the EQ is not selected, HW-MODE-002; control stage, MCU decision 4) | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W0_R` | C802.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y0_R` | U901.7, R802.1, C801.1, R811.1, RV910.B-1 | — | [ ] |
| C702 / C802 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W0_x` | RV900.A-2, R707.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC0_x` | R704.1 | [ ] | [ ] |
| R704 / R804 | Resistor (MFB R1, input) | 23.2 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC0_x` | C702.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M0_x` | R705.1, C703.1, C704.1 | [ ] | [ ] |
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
| R709 / R809 | Resistor (DC pilot, into the first summing node) | 60.4 kΩ 0.1 %, thin film (sets −0.497 V at the stage-0 output; Spec §4.4, Calc §15.3) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ0_x` | U901.2, R701.2, R702.2, C701.2, R703.2 | [ ] | [ ] |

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
|  |  |  | A-2 | Gang A wiper | `GEQ_W1_L` | C712.1, R717.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y1_L` | U911.1, R712.1, C711.1, R721.1, RV920.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y0_R` | U901.7, R802.1, C801.1, RV900.B-3, R811.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W1_R` | C812.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y1_R` | U911.7, R812.1, C811.1, R821.1, RV920.B-1 | — | [ ] |
| C712 / C812 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W1_x` | RV910.A-2, R717.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC1_x` | R714.1 | [ ] | [ ] |
| R714 / R814 | Resistor (MFB R1, input) | 23.2 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC1_x` | C712.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M1_x` | R715.1, C713.1, C714.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W2_L` | C722.1, R727.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y2_L` | U921.1, R722.1, C721.1, R731.1, RV930.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y1_R` | U911.7, R812.1, C811.1, RV910.B-3, R821.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W2_R` | C822.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y2_R` | U921.7, R822.1, C821.1, R831.1, RV930.B-1 | — | [ ] |
| C722 / C822 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W2_x` | RV920.A-2, R727.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC2_x` | R724.1 | [ ] | [ ] |
| R724 / R824 | Resistor (MFB R1, input) | 22.6 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC2_x` | C722.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M2_x` | R725.1, C723.1, C724.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W3_L` | C732.1, R737.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y3_L` | U931.1, R732.1, C731.1, R741.1, RV940.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y2_R` | U921.7, R822.1, C821.1, RV920.B-3, R831.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W3_R` | C832.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y3_R` | U931.7, R832.1, C831.1, R841.1, RV940.B-1 | — | [ ] |
| C732 / C832 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W3_x` | RV930.A-2, R737.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC3_x` | R734.1 | [ ] | [ ] |
| R734 / R834 | Resistor (MFB R1, input) | 21.0 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC3_x` | C732.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M3_x` | R735.1, C733.1, C734.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W4_L` | C742.1, R747.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y4_L` | U941.1, R742.1, C741.1, R751.1, RV950.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y3_R` | U931.7, R832.1, C831.1, RV930.B-3, R841.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W4_R` | C842.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y4_R` | U941.7, R842.1, C841.1, R851.1, RV950.B-1 | — | [ ] |
| C742 / C842 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W4_x` | RV940.A-2, R747.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC4_x` | R744.1 | [ ] | [ ] |
| R744 / R844 | Resistor (MFB R1, input) | 21.0 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC4_x` | C742.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M4_x` | R745.1, C743.1, C744.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W5_L` | C752.1, R757.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y5_L` | U951.1, R752.1, C751.1, R761.1, RV960.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y4_R` | U941.7, R842.1, C841.1, RV940.B-3, R851.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W5_R` | C852.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y5_R` | U951.7, R852.1, C851.1, R861.1, RV960.B-1 | — | [ ] |
| C752 / C852 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W5_x` | RV950.A-2, R757.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC5_x` | R754.1 | [ ] | [ ] |
| R754 / R854 | Resistor (MFB R1, input) | 21.0 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC5_x` | C752.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M5_x` | R755.1, C753.1, C754.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W6_L` | C762.1, R767.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y6_L` | U961.1, R762.1, C761.1, R771.1, RV970.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y5_R` | U951.7, R852.1, C851.1, RV950.B-3, R861.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W6_R` | C862.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y6_R` | U961.7, R862.1, C861.1, R871.1, RV970.B-1 | — | [ ] |
| C762 / C862 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W6_x` | RV960.A-2, R767.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC6_x` | R764.1 | [ ] | [ ] |
| R764 / R864 | Resistor (MFB R1, input) | 22.1 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC6_x` | C762.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M6_x` | R765.1, C763.1, C764.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W7_L` | C772.1, R777.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y7_L` | U971.1, R772.1, C771.1, R781.1, RV980.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y6_R` | U961.7, R862.1, C861.1, RV960.B-3, R871.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W7_R` | C872.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y7_R` | U971.7, R872.1, C871.1, R881.1, RV980.B-1 | — | [ ] |
| C772 / C872 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W7_x` | RV970.A-2, R777.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC7_x` | R774.1 | [ ] | [ ] |
| R774 / R874 | Resistor (MFB R1, input) | 22.1 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC7_x` | C772.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M7_x` | R775.1, C773.1, C774.1 | [ ] | [ ] |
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
|  |  |  | A-2 | Gang A wiper | `GEQ_W8_L` | C782.1, R787.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y8_L` | U981.1, R782.1, C781.1, R791.1, RV990.A-1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y7_R` | U971.7, R872.1, C871.1, RV970.B-3, R881.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W8_R` | C882.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y8_R` | U981.7, R882.1, C881.1, R891.1, RV990.B-1 | — | [ ] |
| C782 / C882 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W8_x` | RV980.A-2, R787.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC8_x` | R784.1 | [ ] | [ ] |
| R784 / R884 | Resistor (MFB R1, input) | 22.1 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC8_x` | C782.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M8_x` | R785.1, C783.1, C784.1 | [ ] | [ ] |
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
|  |  |  | 2 | –IN A | `GEQ_SJ9_L` | R791.2, R792.2, C791.2, R793.2, R799.2 | [ ] | — |
|  |  |  | 1 | OUT A | `GEQ_Y9_L` | R792.1, C791.1, RV990.A-3, R790.1 | [ ] | — |
|  |  |  | 5 | +IN B | `SGND` | global net (see net index) | — | [ ] |
|  |  |  | 6 | –IN B | `GEQ_SJ9_R` | R891.2, R892.2, C891.2, R893.2, R899.2 | — | [ ] |
|  |  |  | 7 | OUT B | `GEQ_Y9_R` | R892.1, C891.1, RV990.B-3, R890.1 | — | [ ] |
|  |  |  | 8 | V+ | `+17V_GEQ` | global net (see net index) | [ ] | — |
|  |  |  | 4 | V– | `-17V_GEQ` | global net (see net index) | [ ] | — |
| R791 / R891 | Resistor (R_IN, stage input) | 10 kΩ 0.1 %, thin film (Spec §4.4, Rev. 0.741) | 1 | 1 | `GEQ_Y8_x` | U981.1, R782.1, C781.1, RV980.A-3, RV990.A-1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R792.2, C791.2, R793.2, R799.2 | [ ] | [ ] |
| R792 / R892 | Resistor (R_F, feedback (from the op-amp output, before R_iso)) | 10 kΩ 0.1 %, thin film (Rev. 0.741) | 1 | 1 | `GEQ_Y9_x` | U991.1, C791.1, RV990.A-3, R790.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, C791.2, R793.2, R799.2 | [ ] | [ ] |
| C791 / C891 | Capacitor C0G (C_F across R_F, stability) | 10 pF C0G, 50 V, ±5 % (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_Y9_x` | U991.1, R792.1, RV990.A-3, R790.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, R792.2, R793.2, R799.2 | [ ] | [ ] |
| R793 / R893 | Resistor (R_B, band-pass into the summing node) | 13.3 kΩ 0.1 %, thin film (k = 0.752, ±12.1 dB; Rev. 0.741) | 1 | 1 | `GEQ_B9_x` | C793.2, R796.1, U992.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, R792.2, C791.2, R799.2 | [ ] | [ ] |
| RV990 | Slider pot Bourns PTA6044-2210DPB203, dual gang, 16 kHz band: gang A = L, gang B = R (Spec §4.4, §11, Rev. 0.742) | 20 kΩ linear (±20 %), centre detent, 60 mm, 3 dB tracking (DS); pins 1 / 2 (wiper) / 3 per gang (DS schematic); mount with the pin-3 end at the top (boost up) | A-1 | Gang A pin 1 (cut end) | `GEQ_Y8_L` | U981.1, R782.1, C781.1, RV980.A-3, R791.1 | [ ] | — |
|  |  |  | A-2 | Gang A wiper | `GEQ_W9_L` | C792.1, R797.1 | [ ] | — |
|  |  |  | A-3 | Gang A pin 3 (boost end, top) | `GEQ_Y9_L` | U991.1, R792.1, C791.1, R790.1 | [ ] | — |
|  |  |  | B-1 | Gang B pin 1 (cut end) | `GEQ_Y8_R` | U981.7, R882.1, C881.1, RV980.B-3, R891.1 | — | [ ] |
|  |  |  | B-2 | Gang B wiper | `GEQ_W9_R` | C892.1 | — | [ ] |
|  |  |  | B-3 | Gang B pin 3 (boost end, top) | `GEQ_Y9_R` | U991.7, R892.1, C891.1, R890.1 | — | [ ] |
| C792 / C892 | Capacitor, film (C_W, wiper DC block) | 10 µF polyester (PET) film, 63 V (Spec §4.4, Rev. 0.742) | 1 | 1 | `GEQ_W9_x` | RV990.A-2, R797.1 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_WC9_x` | R794.1 | [ ] | [ ] |
| R794 / R894 | Resistor (MFB R1, input) | 21.0 kΩ 0.1 %, thin film (Calc §15.2) | 1 | 1 | `GEQ_WC9_x` | C792.2 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_M9_x` | R795.1, C793.1, C794.1 | [ ] | [ ] |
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
| R799 / R899 | Resistor (DC pilot cancel, into the last summing node) | 60.4 kΩ 0.1 %, thin film (cancels the stage-9 input DC; matched to R709 / R809) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_SJ9_x` | U991.2, R791.2, R792.2, C791.2, R793.2 | [ ] | [ ] |
| R790 / R890 | Resistor (R_iso, output isolation, outside the loop) | 47 Ω 1 %, thin film, ≥ 0.1 W (negligible dissipation) | 1 | 1 | `GEQ_Y9_x` | U991.1, R792.1, C791.1, RV990.A-3 | [ ] | [ ] |
|  |  |  | 2 | 2 | `GEQ_OUT_x` | port to the mode-routing relays (graphic-EQ output; control stage, MCU decision 4) | [ ] | [ ] |

## 9. Graphic EQ — slider sensing (DC pilot, L sheet only, Spec §4.4)

Each left-channel wiper is read through 1 MΩ into a sense node pulled to `VREF_3V0` by 1 MΩ, with 1 µF to SGND (1.25–1.75 V, 0.32 Hz); the sense nodes `GEQ_SNS0…9` go to the CD74HC4051 multiplexers of the control stage (decision 3). The right-channel wipers are not read.

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R707 | Resistor (sense, from the 31.5 Hz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W0_L` | RV900.A-2, C702.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS0` | R708.2, C705.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R708 | Resistor (sense pull-up to the +3.0 V reference, 31.5 Hz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS0` | R707.2, C705.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C705 | Capacitor X7R (sense filter, 31.5 Hz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS0` | R707.2, R708.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R717 | Resistor (sense, from the 63 Hz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W1_L` | RV910.A-2, C712.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS1` | R718.2, C715.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R718 | Resistor (sense pull-up to the +3.0 V reference, 63 Hz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS1` | R717.2, C715.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C715 | Capacitor X7R (sense filter, 63 Hz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS1` | R717.2, R718.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R727 | Resistor (sense, from the 125 Hz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W2_L` | RV920.A-2, C722.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS2` | R728.2, C725.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R728 | Resistor (sense pull-up to the +3.0 V reference, 125 Hz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS2` | R727.2, C725.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C725 | Capacitor X7R (sense filter, 125 Hz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS2` | R727.2, R728.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R737 | Resistor (sense, from the 250 Hz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W3_L` | RV930.A-2, C732.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS3` | R738.2, C735.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R738 | Resistor (sense pull-up to the +3.0 V reference, 250 Hz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS3` | R737.2, C735.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C735 | Capacitor X7R (sense filter, 250 Hz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS3` | R737.2, R738.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R747 | Resistor (sense, from the 500 Hz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W4_L` | RV940.A-2, C742.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS4` | R748.2, C745.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R748 | Resistor (sense pull-up to the +3.0 V reference, 500 Hz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS4` | R747.2, C745.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C745 | Capacitor X7R (sense filter, 500 Hz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS4` | R747.2, R748.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R757 | Resistor (sense, from the 1 kHz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W5_L` | RV950.A-2, C752.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS5` | R758.2, C755.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R758 | Resistor (sense pull-up to the +3.0 V reference, 1 kHz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS5` | R757.2, C755.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C755 | Capacitor X7R (sense filter, 1 kHz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS5` | R757.2, R758.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R767 | Resistor (sense, from the 2 kHz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W6_L` | RV960.A-2, C762.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS6` | R768.2, C765.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R768 | Resistor (sense pull-up to the +3.0 V reference, 2 kHz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS6` | R767.2, C765.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C765 | Capacitor X7R (sense filter, 2 kHz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS6` | R767.2, R768.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R777 | Resistor (sense, from the 4 kHz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W7_L` | RV970.A-2, C772.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS7` | R778.2, C775.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R778 | Resistor (sense pull-up to the +3.0 V reference, 4 kHz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS7` | R777.2, C775.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C775 | Capacitor X7R (sense filter, 4 kHz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS7` | R777.2, R778.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R787 | Resistor (sense, from the 8 kHz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W8_L` | RV980.A-2, C782.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS8` | R788.2, C785.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R788 | Resistor (sense pull-up to the +3.0 V reference, 8 kHz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS8` | R787.2, C785.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C785 | Capacitor X7R (sense filter, 8 kHz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS8` | R787.2, R788.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |
| R797 | Resistor (sense, from the 16 kHz L wiper) | 1 MΩ 1 % (Spec §4.4, §11) | 1 | 1 | `GEQ_W9_L` | RV990.A-2, C792.1 | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS9` | R798.2, C795.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| R798 | Resistor (sense pull-up to the +3.0 V reference, 16 kHz) | 1 MΩ 1 % (level shift: 1.25–1.75 V) | 1 | 1 | `VREF_3V0` | global net (see net index) | [ ] | — |
|  |  |  | 2 | 2 | `GEQ_SNS9` | R797.2, C795.1; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
| C795 | Capacitor X7R (sense filter, 16 kHz) | 1 µF X7R (τ 0.5 s, 0.32 Hz; voltage rating not set, ≤ 1.75 V) | 1 | 1 | `GEQ_SNS9` | R797.2, R798.2; port to the sense multiplexer (control stage, decision 3) | [ ] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [ ] | — |

## 10. Net index (L sheet; R identical with 5xx / 8xx and `_R`, shared parts as listed)

| Net | Pins |
| --- | --- |
| `RCA_IN_L` | J601.T-L, D401.1, C401.1 |
| `SGND` | J601.S-L, D401.2, R401.2, C402.2, J602.S, D402.2, R403.2, C404.2, R406.2, C601.2, C602.2, C603.2, C604.2, C605.2, C606.2, C607.2, C608.2, C609.2, C610.2, C611.2, C612.2, R409.2, C900.–, C909.+, C901.2, C902.2, C903.2, C904.2, C905.2, C906.2, C907.2, C908.2, C911.2, C912.2, C913.2, C914.2, C915.2, C916.2, C917.2, C918.2, C921.2, C922.2, C923.2, C924.2, C925.2, C926.2, C927.2, C928.2, C931.2, C932.2, C933.2, C934.2, C935.2, C936.2, C937.2, C938.2, C941.2, C942.2, C943.2, C944.2, C945.2, C946.2, C947.2, C948.2, C951.2, C952.2, C953.2, C954.2, C955.2, C956.2, C957.2, C958.2, C961.2, C962.2, C963.2, C964.2, C965.2, C966.2, C967.2, C968.2, C971.2, C972.2, C973.2, C974.2, C975.2, C976.2, C977.2, C978.2, C981.2, C982.2, C983.2, C984.2, C985.2, C986.2, C987.2, C988.2, C991.2, C992.2, C993.2, C994.2, C995.2, C996.2, C997.2, C998.2, U901.3, R705.2, U902.3, U911.3, R715.2, U912.3, U921.3, R725.2, U922.3, U931.3, R735.2, U932.3, U941.3, R745.2, U942.3, U951.3, R755.2, U952.3, U961.3, R765.2, U962.3, U971.3, R775.2, U972.3, U981.3, R785.2, U982.3, U991.3, R795.2, U992.3, C705.2, C715.2, C725.2, C735.2, C745.2, C755.2, C765.2, C775.2, C785.2, C795.2 |
| `RCA_DC_L` | C401.2, R401.1, R402.1 |
| `RCA_RF_L` | R402.2, C402.1, K601.NC1 |
| `JACK_IN_L` | J602.T, D402.1, C403.1 |
| `JACK_DC_L` | C403.2, R403.1, R404.1 |
| `JACK_RF_L` | R404.2, C404.1, U601.3 |
| `JACK_FB_L` | U601.2, R405.2, R406.1 |
| `JACK_OUT_L` | U601.1, R405.1, K601.NO1 |
| `+17V` | U601.8, U602.8, U603.8, C601.1, C602.1, C605.1, C606.1, C609.1, C610.1, FB901.1 |
| `-17V` | U601.4, U602.4, U603.4, C603.1, C604.1, C607.1, C608.1, C611.1, C612.1, FB902.1 |
| `ANA_L` | K601.COM1, K602.NC1 |
| `+6V5_RLY` | K601.C+, K602.C+ (relay-coil supply from the +6.5 V branch (Spec §2.4), via the control stage) |
| `K_ANA_DRV` | K601.C– (port to the relay driver (control stage, MCU decision 4)) |
| `DAC_OUT_L` | K602.NO1 (port to the DAC level pad (DAC stage, undesigned, Spec §3.4)) |
| `S1_IN_L` | K602.COM1, U602.3, R409.1 |
| `K_SRC_DRV` | K602.C– (port to the relay driver (control stage, MCU decision 4)) |
| `S1_OUT_L` | U602.2, U602.1, U603.3 |
| `S2_FB_L` | U603.2, R408.2, C405.2 |
| `S2_OA_L` | U603.1, R407.1, C405.1 |
| `S2_OUT_L` | R407.2, R408.1 (port to the mode-routing relays (control stage, MCU decision 4) and the pad) |
| `+17V_GEQ` | FB901.2, C900.+, C901.1, C902.1, C905.1, C906.1, C911.1, C912.1, C915.1, C916.1, C921.1, C922.1, C925.1, C926.1, C931.1, C932.1, C935.1, C936.1, C941.1, C942.1, C945.1, C946.1, C951.1, C952.1, C955.1, C956.1, C961.1, C962.1, C965.1, C966.1, C971.1, C972.1, C975.1, C976.1, C981.1, C982.1, C985.1, C986.1, C991.1, C992.1, C995.1, C996.1, U901.8, U902.8, U911.8, U912.8, U921.8, U922.8, U931.8, U932.8, U941.8, U942.8, U951.8, U952.8, U961.8, U962.8, U971.8, U972.8, U981.8, U982.8, U991.8, U992.8 (graphic-EQ branch after the ferrite filter, Spec §2.4) |
| `-17V_GEQ` | FB902.2, C909.–, C903.1, C904.1, C907.1, C908.1, C913.1, C914.1, C917.1, C918.1, C923.1, C924.1, C927.1, C928.1, C933.1, C934.1, C937.1, C938.1, C943.1, C944.1, C947.1, C948.1, C953.1, C954.1, C957.1, C958.1, C963.1, C964.1, C967.1, C968.1, C973.1, C974.1, C977.1, C978.1, C983.1, C984.1, C987.1, C988.1, C993.1, C994.1, C997.1, C998.1, U901.4, U902.4, U911.4, U912.4, U921.4, U922.4, U931.4, U932.4, U941.4, U942.4, U951.4, U952.4, U961.4, U962.4, U971.4, U972.4, U981.4, U982.4, U991.4, U992.4 (graphic-EQ branch after the ferrite filter, Spec §2.4) |
| `GEQ_SJ0_L` | U901.2, R701.2, R702.2, C701.2, R703.2, R709.2 |
| `GEQ_Y0_L` | U901.1, R702.1, C701.1, RV900.A-3, R711.1, RV910.A-1 |
| `GEQ_IN_L` | R701.1, RV900.A-1 (port from the mode-routing relays (graphic-EQ input; grounded when the EQ is not selected, HW-MODE-002; control stage, MCU decision 4)) |
| `GEQ_B0_L` | R703.1, C703.2, R706.1, U902.1 |
| `GEQ_W0_L` | RV900.A-2, C702.1, R707.1 |
| `GEQ_WC0_L` | C702.2, R704.1 |
| `GEQ_M0_L` | R704.2, R705.1, C703.1, C704.1 |
| `GEQ_N0_L` | C704.2, R706.2, U902.2 |
| `VREF_3V0` | R709.1, R799.1, R708.1, R718.1, R728.1, R738.1, R748.1, R758.1, R768.1, R778.1, R788.1, R798.1 (+3.0 V sense reference, REF3030, control stage decision 3) |
| `GEQ_SJ1_L` | U911.2, R711.2, R712.2, C711.2, R713.2 |
| `GEQ_Y1_L` | U911.1, R712.1, C711.1, RV910.A-3, R721.1, RV920.A-1 |
| `GEQ_B1_L` | R713.1, C713.2, R716.1, U912.1 |
| `GEQ_W1_L` | RV910.A-2, C712.1, R717.1 |
| `GEQ_WC1_L` | C712.2, R714.1 |
| `GEQ_M1_L` | R714.2, R715.1, C713.1, C714.1 |
| `GEQ_N1_L` | C714.2, R716.2, U912.2 |
| `GEQ_SJ2_L` | U921.2, R721.2, R722.2, C721.2, R723.2 |
| `GEQ_Y2_L` | U921.1, R722.1, C721.1, RV920.A-3, R731.1, RV930.A-1 |
| `GEQ_B2_L` | R723.1, C723.2, R726.1, U922.1 |
| `GEQ_W2_L` | RV920.A-2, C722.1, R727.1 |
| `GEQ_WC2_L` | C722.2, R724.1 |
| `GEQ_M2_L` | R724.2, R725.1, C723.1, C724.1 |
| `GEQ_N2_L` | C724.2, R726.2, U922.2 |
| `GEQ_SJ3_L` | U931.2, R731.2, R732.2, C731.2, R733.2 |
| `GEQ_Y3_L` | U931.1, R732.1, C731.1, RV930.A-3, R741.1, RV940.A-1 |
| `GEQ_B3_L` | R733.1, C733.2, R736.1, U932.1 |
| `GEQ_W3_L` | RV930.A-2, C732.1, R737.1 |
| `GEQ_WC3_L` | C732.2, R734.1 |
| `GEQ_M3_L` | R734.2, R735.1, C733.1, C734.1 |
| `GEQ_N3_L` | C734.2, R736.2, U932.2 |
| `GEQ_SJ4_L` | U941.2, R741.2, R742.2, C741.2, R743.2 |
| `GEQ_Y4_L` | U941.1, R742.1, C741.1, RV940.A-3, R751.1, RV950.A-1 |
| `GEQ_B4_L` | R743.1, C743.2, R746.1, U942.1 |
| `GEQ_W4_L` | RV940.A-2, C742.1, R747.1 |
| `GEQ_WC4_L` | C742.2, R744.1 |
| `GEQ_M4_L` | R744.2, R745.1, C743.1, C744.1 |
| `GEQ_N4_L` | C744.2, R746.2, U942.2 |
| `GEQ_SJ5_L` | U951.2, R751.2, R752.2, C751.2, R753.2 |
| `GEQ_Y5_L` | U951.1, R752.1, C751.1, RV950.A-3, R761.1, RV960.A-1 |
| `GEQ_B5_L` | R753.1, C753.2, R756.1, U952.1 |
| `GEQ_W5_L` | RV950.A-2, C752.1, R757.1 |
| `GEQ_WC5_L` | C752.2, R754.1 |
| `GEQ_M5_L` | R754.2, R755.1, C753.1, C754.1 |
| `GEQ_N5_L` | C754.2, R756.2, U952.2 |
| `GEQ_SJ6_L` | U961.2, R761.2, R762.2, C761.2, R763.2 |
| `GEQ_Y6_L` | U961.1, R762.1, C761.1, RV960.A-3, R771.1, RV970.A-1 |
| `GEQ_B6_L` | R763.1, C763.2, R766.1, U962.1 |
| `GEQ_W6_L` | RV960.A-2, C762.1, R767.1 |
| `GEQ_WC6_L` | C762.2, R764.1 |
| `GEQ_M6_L` | R764.2, R765.1, C763.1, C764.1 |
| `GEQ_N6_L` | C764.2, R766.2, U962.2 |
| `GEQ_SJ7_L` | U971.2, R771.2, R772.2, C771.2, R773.2 |
| `GEQ_Y7_L` | U971.1, R772.1, C771.1, RV970.A-3, R781.1, RV980.A-1 |
| `GEQ_B7_L` | R773.1, C773.2, R776.1, U972.1 |
| `GEQ_W7_L` | RV970.A-2, C772.1, R777.1 |
| `GEQ_WC7_L` | C772.2, R774.1 |
| `GEQ_M7_L` | R774.2, R775.1, C773.1, C774.1 |
| `GEQ_N7_L` | C774.2, R776.2, U972.2 |
| `GEQ_SJ8_L` | U981.2, R781.2, R782.2, C781.2, R783.2 |
| `GEQ_Y8_L` | U981.1, R782.1, C781.1, RV980.A-3, R791.1, RV990.A-1 |
| `GEQ_B8_L` | R783.1, C783.2, R786.1, U982.1 |
| `GEQ_W8_L` | RV980.A-2, C782.1, R787.1 |
| `GEQ_WC8_L` | C782.2, R784.1 |
| `GEQ_M8_L` | R784.2, R785.1, C783.1, C784.1 |
| `GEQ_N8_L` | C784.2, R786.2, U982.2 |
| `GEQ_SJ9_L` | U991.2, R791.2, R792.2, C791.2, R793.2, R799.2 |
| `GEQ_Y9_L` | U991.1, R792.1, C791.1, RV990.A-3, R790.1 |
| `GEQ_B9_L` | R793.1, C793.2, R796.1, U992.1 |
| `GEQ_W9_L` | RV990.A-2, C792.1, R797.1 |
| `GEQ_WC9_L` | C792.2, R794.1 |
| `GEQ_M9_L` | R794.2, R795.1, C793.1, C794.1 |
| `GEQ_N9_L` | C794.2, R796.2, U992.2 |
| `GEQ_OUT_L` | R790.2 (port to the mode-routing relays (graphic-EQ output; control stage, MCU decision 4)) |
| `GEQ_SNS0` | R707.2, R708.2, C705.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS1` | R717.2, R718.2, C715.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS2` | R727.2, R728.2, C725.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS3` | R737.2, R738.2, C735.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS4` | R747.2, R748.2, C745.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS5` | R757.2, R758.2, C755.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS6` | R767.2, R768.2, C765.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS7` | R777.2, R778.2, C775.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS8` | R787.2, R788.2, C785.1 (port to the sense multiplexer (control stage, decision 3)) |
| `GEQ_SNS9` | R797.2, R798.2, C795.1 (port to the sense multiplexer (control stage, decision 3)) |

## 11. Ports to stages not yet designed

| Net | Goes to | Decided in |
| --- | --- | --- |
| `DAC_OUT_L` / `DAC_OUT_R` | DAC level pad after the PCM5102A (starting values 100 Ω / 2.0 kΩ, Spec §3.4) | DAC stage (undesigned) |
| `S2_OUT_L` / `S2_OUT_R` | Mode-routing relays: graphic-EQ input (`GEQ_IN_x`), parametric-EQ input or (bypass) the pad; only one load at a time (HW-MODE-002, HW-EQ-104 ≥ 600 Ω) | Control stage, MCU decision 4 (relay arrangement) |
| `K_ANA_DRV`, `K_SRC_DRV` | Low-side relay drivers with flyback diodes (ULN2003A class or MOSFET + diode, Spec §10.3) | Control stage, MCU decision 4 |
| `+6V5_RLY` | +6.5 V branch for relay coils (Spec §2.4) | Control stage / power tree |
| `+17V`, `-17V` | Zone A low-noise LDOs (TPS7A4701 / TPS7A3301 class, Spec §11) | Power-supply stage |
| `GEQ_IN_L` / `GEQ_IN_R` | Graphic-EQ input from the mode-routing relays (from `S2_OUT_x`; grounded when the graphic EQ is not selected, HW-MODE-002) | Control stage, MCU decision 4 |
| `GEQ_OUT_L` / `GEQ_OUT_R` | Graphic-EQ output (after R\_iso 47 Ω) to the mode-routing relays and on to the pad | Control stage, MCU decision 4 |
| `GEQ_SNS0` … `GEQ_SNS9` | CD74HC4051 sense multiplexer inputs, then the MCU ADC (graphic-EQ slider positions, HW-EQ-014) | Control stage, decision 3 (RC values by its settling simulation) |
| `VREF_3V0` | REF3030 +3.0 V reference: DC pilot (R709, R799, R809, R899) and sense pull-ups (R7b8), also VREF+ of the ADC | Control stage, decision 3 |
| `+17V_GEQ`, `-17V_GEQ` | Made here from `+17V` / `-17V` by FB901 / FB902 and C900 / C909 | This table (§7); bead and capacitor values open |

## 12. Open points and their resolution

| # | Point | Status | Resolution |
| --- | --- | --- | --- |
| 1 | K-ANA de-energized state | Decided, not yet written | Control-stage decision 1 (Nov 20): the jack is the de-energized input (HW-IN-013 MOD, Rev. 0.8 draft). The table follows Spec Rev. 0.742 §3.1 (RCA) until Rev. 0.8 is written; then swap K601 NC ↔ NO. |
| 2 | RF-filter parts | Closed (Rev. 0.2) | 1 kΩ 1 % thin film 0603; 220 pF C0G 50 V ±5 % 0603 (Spec Rev. 0.742 §3.1). |
| 3 | Stage 1 Z-buffer package | Closed (Rev. 0.2) | One dual OPA1642 for both channels, U602 (Spec Rev. 0.742 §7.3). |
| 4 | Connector and relay pin numbers | **Open** | RCA pair, jack and signal relays not chosen; the author adds their datasheets later (relays also with control-stage decision 4). Pin names until then. |
| 5 | Z-buffer input during relay changes | Closed (Rev. 0.2) | R409 / R509 10 MΩ 1 % from `S1_IN_x` to SGND (Spec Rev. 0.742 §3.1; Z\_in 97.9 kΩ at 1 kHz, Calc §4). |
| 6 | Graphic-EQ branch filter | Closed (Rev. 0.2) | FB901 / FB902 ≈ 600 Ω at 100 MHz, ≥ 1 A, R\_DC ≤ 0.1 Ω; C900 / C909 47 µF 35 V low-ESR electrolytic (Spec Rev. 0.742 §2.4, Calc §15.5). |
| 7 | Graphic-EQ capacitor ratings | Closed (Rev. 0.2) | C1 / C2 polypropylene 63 V or C0G 50 V ±2 %; C\_W 10 µF polyester 63 V; C\_F 10 pF C0G 50 V ±5 % (Spec Rev. 0.742 §4.4). The sense capacitors C7b5 (1 µF X7R, ≤ 1.75 V) still have no voltage rating in the Specifications. |
| 8 | Slider part and pins | Closed (Rev. 0.2) | Bourns PTA6044-2210DPB203; pins 1 / 2 / 3 per gang (DS schematic); mounted with the pin-3 end at the top (boost up). Check the physical pin positions against the DS dual-gang drawing when drawing the footprint. |
| 9 | Slider-reading offset | Closed (Rev. 0.2) | Per-unit calibration in firmware (Spec Rev. 0.742 §4.4); no part changes. |
| 10 | Graphic-EQ package sharing | Closed (Rev. 0.2) | As specified (Spec §4.4): one dual OPA1612 and one dual OPA1642 per band, shared by L and R; place each band's L and R parts near their packages. |
