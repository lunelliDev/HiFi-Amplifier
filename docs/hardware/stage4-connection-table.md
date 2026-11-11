# Hi-Fi Stereo Amplifier — Stage 4 Connection Table Rev. 0.1

**Date:** Nov 10, 2026 · **Author:** Cristian Camilo Osorio Mesa · **Status:** design (simulated, not built)

**Source:** Hardware Specifications Rev. 0.5.53 §8 and §8.1 (circuit values), simulation round 3 netlist (`simulations/stage4/stage4.py`, topology), datasheets in `docs/datasheets/` (pinouts). Companion file: `stage4-connection-table.csv` (one row per pin and channel, with Drawn / Checked columns).

**Change history**

- Rev. 0.1 (Nov 9, 2026; Drawn column Nov 11, 2026): first issue; Stage 4 without the protection additions, for drawing the schematic; ratings from Hardware Design Calculations Rev. 0.5.52 §14; bias coarse setting by trimmer RV102 / RV202 in series with R119 / R219 = 3.3 kΩ (Hardware Specifications Rev. 0.5.52, replaces the select-on-test R119); speaker output J101 / J201 is a 2-pole PCB screw terminal block wired to rear-panel binding posts (Hardware Specifications Rev. 0.5.53, Calculations §14.8).

## 0. How to read this table

- **Scope:** Stage 4 only, as designed in simulation rounds 1–3 (CR-23, CR-24). The protection additions (CR-25 speaker protection and the items still under review) are **not** included; they are added step by step after the schematic.
- **Sheets:** both channels on one board, one schematic sheet per channel. Designators: **1xx = left**, **2xx = right**; shared parts **3xx** (the OPA2141 dual: unit A on the L sheet, unit B on the R sheet, supply pins and decoupling on the L sheet).
- **Net labels:** channel nets end in `_L` / `_R`; the table shows `NAME_x` and `Ref L / Ref R`. Global nets: `+VPA`, `-VPA` (±28 V main rails), `+17V`, `-17V` (front-end rails, for the servo), `SGND` (signal ground), `PGND` (load return: Zobel, speaker −). SGND and PGND meet only at the star point (§2.3: load returns on separate conductors).
- **Pin numbers** are the package pins from the datasheets: TO-92 2N5551/2N5401 1 E, 2 B, 3 C; TO-225 BD139 1 E, 2 C, 3 B; TO-126N TTC004B/TTA004B 1 E, 2 C, 3 B; TO-247 IRFP240/IRFP9240 1 G, 2 D, 3 S; SOT-23 TLA431 1 K, 2 REF, 3 A; SOT-363 duals 1 E1, 2 B1, 6 C1 / 4 E2, 5 B2, 3 C2; SOIC-8 OPA2141 standard dual pinout; SOD-123 1N4148W 1 K, 2 A; polarised capacitors 1 +, 2 −. Check each against your Altium library symbol and footprint.
- **Ratings** (power, voltage, tolerance, TC) come from Hardware Design Calculations Rev. 0.5.53 §14, where each one is checked against its stress and traced to a requirement. Hardware Specifications §11 still lists the earlier ratings; it is brought in line in a later revision.
- **Connects to** lists the other pins of the same net on the L sheet (the R sheet is the same with 2xx).
- **L / R columns** (the CSV's *Drawn* column): ticked when that pin is drawn on the L or R sheet; "—" when the pin does not exist on that sheet. The CSV's *Checked* column is for the review of the drawn sheet.

## 1. Supply: RC filter for the small-signal stages

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R101 / R201 | Resistor | 22 Ω 5 %, 0.25 W + 41 mJ power-up pulse unless soft start ≥ 20 ms (Calc §14.5) | 1 | 1 | `+VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `+VPA_F_x` | C101.1, D101.2, R107.1, R113.1 | [x] | [ ] |
| C101 / C201 | Electrolytic capacitor | 100 µF ±20 %, 50 V, 105 °C | 1 | + | `+VPA_F_x` | R101.2, D101.2, R107.1, R113.1 | [x] | [ ] |
|  |  |  | 2 | − | `SGND` | global net (see net index) | [x] | [ ] |
| R102 / R202 | Resistor | 22 Ω 5 %, 0.25 W + 41 mJ power-up pulse unless soft start ≥ 20 ms (Calc §14.5) | 1 | 1 | `-VPA_F_x` | C102.2, D106.1, R110.2, R111.2, R112.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA` | global net (see net index) | [x] | [ ] |
| C102 / C202 | Electrolytic capacitor | 100 µF ±20 %, 50 V, 105 °C | 1 | + | `SGND` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | − | `-VPA_F_x` | R102.1, D106.1, R110.2, R111.2, R112.2 | [x] | [ ] |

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
| D101 / D201 | 1N4148W (SOD-123) | upper string, 1st | 2 | A | `+VPA_F_x` | R101.2, C101.1, R107.1, R113.1 | [x] | [ ] |
|  |  |  | 1 | K | `DSU_x` | D102.2 | [x] | [ ] |
| D102 / D202 | 1N4148W (SOD-123) | upper string, 2nd | 2 | A | `DSU_x` | D101.1 | [x] | [ ] |
|  |  |  | 1 | K | `PNP_BASE_x` | D103.2, Q101.2, Q106.2 | [x] | [ ] |
| D103 / D203 | 1N4148W (SOD-123) | upper string, 3rd | 2 | A | `PNP_BASE_x` | D102.1, Q101.2, Q106.2 | [x] | [ ] |
|  |  |  | 1 | K | `PNP_CASC_x` | R105.1, Q107.2 | [x] | [ ] |
| R105 / R205 | Resistor (upper string) | 10 kΩ 1 %, 0.25 W (71 mW) | 1 | 1 | `PNP_CASC_x` | D103.1, Q107.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| R106 / R206 | Resistor (lower string) | 10 kΩ 1 %, 0.25 W (71 mW) | 1 | 1 | `SGND` | global net (see net index) | [x] | [ ] |
|  |  |  | 2 | 2 | `NPN_CASC_x` | D104.2, Q105.2 | [x] | [ ] |
| D104 / D204 | 1N4148W (SOD-123) | lower string, 1st | 2 | A | `NPN_CASC_x` | R106.2, Q105.2 | [x] | [ ] |
|  |  |  | 1 | K | `DSL1_x` | D105.2 | [x] | [ ] |
| D105 / D205 | 1N4148W (SOD-123) | lower string, 2nd | 2 | A | `DSL1_x` | D104.1 | [x] | [ ] |
|  |  |  | 1 | K | `DSL2_x` | D106.2 | [x] | [ ] |
| D106 / D206 | 1N4148W (SOD-123) | lower string, 3rd | 2 | A | `DSL2_x` | D105.1 | [x] | [ ] |
|  |  |  | 1 | K | `-VPA_F_x` | R102.1, C102.2, R110.2, R111.2, R112.2 | [x] | [ ] |

## 4. Differential input stage (tail source, input pair, current mirror)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R107 / R207 | Resistor (tail source emitter) | 330 Ω 1 %, 0.25 W (REQ-06) | 1 | 1 | `+VPA_F_x` | R101.2, C101.1, D101.2, R113.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `TAIL_E_x` | Q101.1 | [x] | [ ] |
| Q101 / Q201 | 2N5401 (TO-92), tail current source 2 mA | PNP | 1 | E | `TAIL_E_x` | R107.2 | [x] | [ ] |
|  |  |  | 2 | B | `PNP_BASE_x` | D102.1, D103.2, Q106.2 | [x] | [ ] |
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
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R111.2, R112.2 | [x] | [ ] |
| R111 / R211 | Resistor (mirror emitter) | 470 Ω 0.1 %, ≤ 25 ppm/°C (matching) | 1 | 1 | `MIR_E2_x` | Q103B.4 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R110.2, R112.2 | [x] | [ ] |

## 5. VAS (voltage amplifier, cascode, current-source load)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q104 / Q204 | 2N5551 (TO-92), VAS | NPN | 1 | E | `VAS_E_x` | R112.1 | [x] | [ ] |
|  |  |  | 2 | B | `VAS_B_x` | Q102A.6, Q103A.6, C104.1 | [x] | [ ] |
|  |  |  | 3 | C | `VAS_C_x` | Q105.1 | [x] | [ ] |
| R112 / R212 | Resistor (VAS emitter) | 68 Ω 1 %, 0.25 W | 1 | 1 | `VAS_E_x` | Q104.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `-VPA_F_x` | R102.1, C102.2, D106.1, R110.2, R111.2 | [x] | [ ] |
| Q105 / Q205 | 2N5551 (TO-92), VAS cascode | NPN | 1 | E | `VAS_C_x` | Q104.3 | [x] | [ ] |
|  |  |  | 2 | B | `NPN_CASC_x` | R106.2, D104.2 | [x] | [ ] |
|  |  |  | 3 | C | `VAS_OUT_x` | R115.2, U101.3, RV102.2, RV102.3, Q110.3 | [x] | [ ] |
| R113 / R213 | Resistor (current source emitter) | 100 Ω 1 %, 0.25 W | 1 | 1 | `+VPA_F_x` | R101.2, C101.1, D101.2, R107.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `CCS_E_x` | Q106.1 | [x] | [ ] |
| Q106 / Q206 | 2N5401 (TO-92), VAS current source 6.5 mA | PNP | 1 | E | `CCS_E_x` | R113.2 | [x] | [ ] |
|  |  |  | 2 | B | `PNP_BASE_x` | D102.1, D103.2, Q101.2 | [x] | [ ] |
|  |  |  | 3 | C | `CCS_C_x` | Q107.1 | [x] | [ ] |
| Q107 / Q207 | 2N5401 (TO-92), current-source cascode | PNP | 1 | E | `CCS_C_x` | Q106.3 | [x] | [ ] |
|  |  |  | 2 | B | `PNP_CASC_x` | D103.1, R105.1 | [x] | [ ] |
|  |  |  | 3 | C | `BIAS_TOP_x` | Q108.2, R116.1, Q109.3 | [x] | [ ] |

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
|  |  |  | 2 | 2 | `VAS_OUT_x` | Q105.3, U101.3, RV102.2, RV102.3, Q110.3 | [x] | [ ] |

## 7. Bias network (BD139 multiplier + TLA431)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q108 / Q208 | BD139 (TO-225), clamped to the body of Q111; tab = collector, insulating pad | NPN | 1 | E | `BIAS_MID_x` | RV101.2, RV101.3, U101.1, R118.1 | [x] | [ ] |
|  |  |  | 2 | C | `BIAS_TOP_x` | Q107.3, R116.1, Q109.3 | [x] | [ ] |
|  |  |  | 3 | B | `BIAS_B_x` | R116.2, R117.1 | [x] | [ ] |
| R116 / R216 | Resistor (R1, base–collector) | 4.3 kΩ 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_TOP_x` | Q107.3, Q108.2, Q109.3 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_B_x` | Q108.3, R117.1 | [x] | [ ] |
| R117 / R217 | Resistor (R2 fixed part, base–emitter) | 910 Ω 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_B_x` | Q108.3, R116.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_TRIM_x` | RV101.1 | [x] | [ ] |
| RV101 / RV201 | Trimmer 25-turn as rheostat (wiper tied to pin 3: fail-safe) | 200 Ω | 1 | end | `BIAS_TRIM_x` | R117.2 | [x] | [ ] |
|  |  |  | 2 | wiper | `BIAS_MID_x` | Q108.1, RV101.3, U101.1, R118.1 | [x] | [ ] |
|  |  |  | 3 | end | `BIAS_MID_x` | Q108.1, RV101.2, U101.1, R118.1 | [x] | [ ] |
| U101 / U201 | TLA431 (SOT-23 DBZ), I grade | shunt reference | 1 | CATHODE | `BIAS_MID_x` | Q108.1, RV101.2, RV101.3, R118.1 | [x] | [ ] |
|  |  |  | 2 | REF | `BIAS_REF_x` | R118.2, R119.1 | [x] | [ ] |
|  |  |  | 3 | ANODE | `VAS_OUT_x` | Q105.3, R115.2, RV102.2, RV102.3, Q110.3 | [x] | [ ] |
| R118 / R218 | Resistor (Ra, cathode–REF) | 10 kΩ 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_MID_x` | Q108.1, RV101.2, RV101.3, U101.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_REF_x` | U101.2, R119.1 | [x] | [ ] |
| R119 / R219 | Resistor (Rb fixed part, REF–coarse trimmer) | 3.3 kΩ 1 %, ≤ 50 ppm/°C, 0.25 W | 1 | 1 | `BIAS_REF_x` | U101.2, R118.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `BIAS_RB_x` | RV102.1 | [x] | [ ] |
| RV102 / RV202 | Trimmer 25-turn as rheostat, Rb coarse setting (wiper tied to pin 3: fail-safe) | 10 kΩ cermet, ≤ 100 ppm/°C | 1 | end | `BIAS_RB_x` | R119.2 | [x] | [ ] |
|  |  |  | 2 | wiper | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.3, Q110.3 | [x] | [ ] |
|  |  |  | 3 | end | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.2, Q110.3 | [x] | [ ] |

## 8. Drivers and gate stoppers

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q109 / Q209 | TTC004B (TO-126N), on the PCB | NPN driver | 1 | E | `DRV_HI_x` | R120.1, R121.1 | [x] | [ ] |
|  |  |  | 2 | C | `+VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | B | `BIAS_TOP_x` | Q107.3, Q108.2, R116.1 | [x] | [ ] |
| Q110 / Q210 | TTA004B (TO-126N), on the PCB | PNP driver | 1 | E | `DRV_LO_x` | R120.2, R122.1 | [x] | [ ] |
|  |  |  | 2 | C | `-VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | B | `VAS_OUT_x` | Q105.3, R115.2, U101.3, RV102.2, RV102.3 | [x] | [ ] |
| R120 / R220 | Resistor (R10, between driver emitters) | 2.2 kΩ 1 %, 0.25 W (35 mW) | 1 | 1 | `DRV_HI_x` | Q109.1, R121.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `DRV_LO_x` | Q110.1, R122.1 | [x] | [ ] |
| R121 / R221 | Resistor (gate stopper, upper) | 220 Ω 1 %, 0.25 W | 1 | 1 | `DRV_HI_x` | Q109.1, R120.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `GATE_HI_x` | Q111.1 | [x] | [ ] |
| R122 / R222 | Resistor (gate stopper, lower) | 220 Ω 1 %, 0.25 W | 1 | 1 | `DRV_LO_x` | Q110.1, R120.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `GATE_LO_x` | Q112.1 | [x] | [ ] |

## 9. Output MOSFETs and source resistors

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q111 / Q211 | IRFP240 (TO-247) on the shared heatsink; tab = drain, insulating pad | N-MOSFET | 1 | G | `GATE_HI_x` | R121.2 | [x] | [ ] |
|  |  |  | 2 | D | `+VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | S | `SRC_HI_x` | R123.1 | [x] | [ ] |
| Q112 / Q212 | IRFP9240 (TO-247) on the shared heatsink; tab = drain, insulating pad | P-MOSFET | 1 | G | `GATE_LO_x` | R122.2 | [x] | [ ] |
|  |  |  | 2 | D | `-VPA` | global net (see net index) | [x] | [ ] |
|  |  |  | 3 | S | `SRC_LO_x` | R124.1 | [x] | [ ] |
| R123 / R223 | Resistor (source, upper) | 0.33 Ω 1 %, 5 W non-inductive (HW-THM-006) | 1 | 1 | `SRC_HI_x` | Q111.3 | [x] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1 | [x] | [ ] |
| R124 / R224 | Resistor (source, lower) | 0.33 Ω 1 %, 5 W non-inductive (HW-THM-006) | 1 | 1 | `SRC_LO_x` | Q112.3 | [x] | [ ] |
|  |  |  | 2 | 2 | `OUT_x` | R123.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1 | [x] | [ ] |

## 10. Output networks and speaker terminal

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R125 / R225 | Resistor (Zobel) | 10 Ω 5 %, 2 W | 1 | 1 | `OUT_x` | R123.2, R124.2, L101.1, R126.1, R127.1, C107.1, R129.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `ZOB_x` | C106.1 | [x] | [ ] |
| C106 / C206 | Film capacitor (Zobel) | 100 nF polypropylene film, 100 V, dV/dt ≥ 20 V/µs | 1 | 1 | `ZOB_x` | R125.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `PGND` | global net (see net index) | [x] | [ ] |
| L101 / L201 | Inductor (Thiele) | 1.5 µH | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, R126.1, R127.1, C107.1, R129.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SPK_PRE_x` | R126.2, J101.1 | [x] | [ ] |
| R126 / R226 | Resistor (Thiele, across L101) | 4.7 Ω 5 %, 5 W non-inductive | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R127.1, C107.1, R129.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SPK_PRE_x` | L101.2, J101.1 | [x] | [ ] |
| J101 / J201 | PCB screw terminal block, 2-pole, to the rear-panel binding posts | 5.0 / 5.08 mm pitch, ≥ 10 A, ≥ 36 V (Calc §14.8) | 1 | + | `SPK_PRE_x` | L101.2, R126.2 | [ ] | [ ] |
|  |  |  | 2 | − | `PGND` | global net (see net index) | [ ] | [ ] |

## 11. Feedback network

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R127 / R227 | Resistor (Rf), metal film | 1 kΩ 1 %, ≥ 0.6 W | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, C107.1, R129.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `FB_x` | Q102B.5, C107.2, R128.1, R131.2 | [x] | [ ] |
| C107 / C207 | Capacitor C0G (Clead, across R127) | 3.3 pF C0G, 100 V | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, R129.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `FB_x` | Q102B.5, R127.2, R128.1, R131.2 | [x] | [ ] |
| R128 / R228 | Resistor (Ri) | 52.3 Ω 1 % (E96), 0.25 W | 1 | 1 | `FB_x` | Q102B.5, R127.2, C107.2, R131.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |

## 12. DC servo (ESP non-inverting integrator)

| Ref (L / R) | Part | Value / rating | Pin | Pin name | Net (L / R) | Connects to (L) | L | R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R129 / R229 | Resistor (input low-pass) | 2.2 MΩ 1 %, 0.25 W | 1 | 1 | `OUT_x` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SRV_P_x` | C108.1, U301.3 | [x] | [ ] |
| C108 / C208 | Capacitor (input low-pass) | 100 nF film (PET/PP) ±10 %, 50 V, low leakage (REQ-05, REQ-08) | 1 | 1 | `SRV_P_x` | R129.2, U301.3 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| R130 / R230 | Resistor (integrator to ground) | 2.2 MΩ 1 %, 0.25 W | 1 | 1 | `SRV_N_x` | C109.2, U301.2 | [x] | [ ] |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | [ ] |
| C109 / C209 | Capacitor (integrator feedback) | 100 nF film (PET/PP) ±10 %, 50 V, low leakage (REQ-05, REQ-08) | 1 | 1 | `SRV_OUT_x` | R131.1, U301.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `SRV_N_x` | R130.1, U301.2 | [x] | [ ] |
| R131 / R231 | Resistor (injection into the feedback node) | 10 kΩ 1 %, 0.25 W | 1 | 1 | `SRV_OUT_x` | C109.1, U301.1 | [x] | [ ] |
|  |  |  | 2 | 2 | `FB_x` | Q102B.5, R127.2, C107.2, R128.1 | [x] | [ ] |
| U301A | OPA2141 (SOIC-8) unit A, shared dual | op-amp | 3 | +IN A | `SRV_P_L` | R129.2, C108.1 | [x] | — |
|  |  |  | 2 | −IN A | `SRV_N_L` | R130.1, C109.2 | [x] | — |
|  |  |  | 1 | OUT A | `SRV_OUT_L` | C109.1, R131.1 | [x] | — |
| U301C | OPA2141 supply pins (place on the L sheet) | ±17 V | 8 | V+ | `+17V` | global net (see net index) | [x] | — |
|  |  |  | 4 | V− | `-17V` | global net (see net index) | [x] | — |
| C301 | Capacitor (U301 V+ decoupling, §2.4) | 100 nF X7R, 50 V | 1 | 1 | `+17V` | global net (see net index) | [x] | — |
|  |  |  | 2 | 2 | `SGND` | global net (see net index) | [x] | — |
| C302 | Capacitor (U301 V+ decoupling, §2.4) | 10 µF, 35 V (50 V if ceramic) | 1 | + | `+17V` | global net (see net index) | [x] | — |
|  |  |  | 2 | − | `SGND` | global net (see net index) | [x] | — |
| C303 | Capacitor (U301 V− decoupling, §2.4) | 100 nF X7R, 50 V | 1 | 1 | `SGND` | global net (see net index) | [x] | — |
|  |  |  | 2 | 2 | `-17V` | global net (see net index) | [x] | — |
| C304 | Capacitor (U301 V− decoupling, §2.4) | 10 µF, 35 V (50 V if ceramic) | 1 | + | `SGND` | global net (see net index) | [x] | — |
|  |  |  | 2 | − | `-17V` | global net (see net index) | [x] | — |
| U301B | OPA2141 (SOIC-8) unit B, shared dual | op-amp | 5 | +IN B | `SRV_P_R` | R229.2, C208.1 | — | [ ] |
|  |  |  | 6 | −IN B | `SRV_N_R` | R230.1, C209.2 | — | [ ] |
|  |  |  | 7 | OUT B | `SRV_OUT_R` | C209.1, R231.1 | — | [ ] |

## 13. Net index (L sheet; R identical with 2xx and `_R`)

| Net | Pins |
| --- | --- |
| `+VPA` | R101.1, Q109.2, Q111.2 |
| `+VPA_F_L` | R101.2, C101.1, D101.2, R107.1, R113.1 |
| `SGND` | C101.2, C102.1, R103.2, C103.2, R105.2, R106.1, R114.2, R128.2, C108.2, R130.2, C301.2, C302.2, C303.1, C304.1 |
| `-VPA_F_L` | R102.1, C102.2, D106.1, R110.2, R111.2, R112.2 |
| `-VPA` | R102.2, Q110.2, Q112.2 |
| `PA_IN_L` | R103.1, R104.1 |
| `LTP_B_L` | R104.2, C103.1, Q102A.2 |
| `DSU_L` | D101.1, D102.2 |
| `PNP_BASE_L` | D102.1, D103.2, Q101.2, Q106.2 |
| `PNP_CASC_L` | D103.1, R105.1, Q107.2 |
| `NPN_CASC_L` | R106.2, D104.2, Q105.2 |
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
| `VAS_OUT_L` | Q105.3, R115.2, U101.3, RV102.2, RV102.3, Q110.3 |
| `CCS_E_L` | R113.2, Q106.1 |
| `CCS_C_L` | Q106.3, Q107.1 |
| `BIAS_TOP_L` | Q107.3, Q108.2, R116.1, Q109.3 |
| `TPC_J_L` | C104.2, R114.1, C105.1 |
| `TPC_Z_L` | C105.2, R115.1 |
| `BIAS_MID_L` | Q108.1, RV101.2, RV101.3, U101.1, R118.1 |
| `BIAS_B_L` | Q108.3, R116.2, R117.1 |
| `BIAS_TRIM_L` | R117.2, RV101.1 |
| `BIAS_REF_L` | U101.2, R118.2, R119.1 |
| `BIAS_RB_L` | R119.2, RV102.1 |
| `DRV_HI_L` | Q109.1, R120.1, R121.1 |
| `DRV_LO_L` | Q110.1, R120.2, R122.1 |
| `GATE_HI_L` | R121.2, Q111.1 |
| `GATE_LO_L` | R122.2, Q112.1 |
| `SRC_HI_L` | Q111.3, R123.1 |
| `SRC_LO_L` | Q112.3, R124.1 |
| `OUT_L` | R123.2, R124.2, R125.1, L101.1, R126.1, R127.1, C107.1, R129.1 |
| `ZOB_L` | R125.2, C106.1 |
| `PGND` | C106.2, J101.2 |
| `SPK_PRE_L` | L101.2, R126.2, J101.1 |
| `SRV_P_L` | R129.2, C108.1, U301.3 |
| `SRV_N_L` | R130.1, C109.2, U301.2 |
| `SRV_OUT_L` | C109.1, R131.1, U301.1 |
| `+17V` | U301.8, C301.1, C302.1 |
| `-17V` | U301.4, C303.2, C304.2 |

Global nets also reached from the R sheet: `+VPA` (Q209.2, Q211.2, R201.1), `-VPA` (Q210.2, Q212.2, R202.2), `SGND` and `PGND` (the same parts with 2xx).

## 14. Mechanical (no nets)

- One finned heatsink for both channels (≤ 0.40 °C/W, §8.1): Q111, Q112, Q211, Q212 on insulating pads (tabs are drains at ±28 V).
- Q108 / Q208 (BD139, tab = collector) on an insulating pad, clamped to the plastic body of Q111 / Q211 (its own channel's IRFP240).
- Drivers Q109, Q110, Q209, Q210 on the PCB, not on the heatsink (DEC-28).
- Speaker binding posts, rear panel (one red/black pair per channel, 4 mm banana, 19 mm spacing, insulated): wired to J101 / J201 with ≥ 1.5 mm² twisted pairs, red to pin 1 (+), black to pin 2 (−, PGND). Not part of the schematic's nets (Spec §11).
- The 65 °C thermostat is on the heatsink but wired into the main converter's enable line (§8.1, power-supply stage), not into Stage 4.

## 15. Open points found while making this table (not decided here)

1. **Board partitioning:** Specifications §2.1 still lists "Power-amplifier boards ×2" (CONF, carried from Rev. 2.0). Decided Nov 9, 2026: both channels on one board (also required by the shared heatsink of §8.1); §2.1 is updated in the next hardware revision. Whether the rest of the system shares this board is decided in the next stages.
2. **Local ±VPA decoupling at the output stage:** no capacitors are specified between `+VPA` / `-VPA` and `PGND` near the drivers and MOSFETs (the simulations used ideal rails; §9.3 only sets ≤ 50 mV p-p ripple at the amplifier). To decide before the layout.
3. **Ratings:** derived in Calculations §14 under derating rules that are still assumptions (no derating requirement yet, Calculations §14.7).
4. **DMMT5401 / DMMT5551 pinout:** taken from the MMDT5401 / MMDT5551 datasheets in `docs/datasheets/`; the DMMT datasheet is still to add (§11).
5. **Speaker terminal J101 / J201** (PCB terminal block, decided Nov 10, 2026): pin 1 is on `SPK_PRE_x` for now; the CR-25 speaker-protection switch is inserted between `SPK_PRE_x` and the terminal in the protection step (net `SPK_x` then).
6. **`PA_IN_x`:** comes from the front-end output buffer, whose 47 Ω series resistor belongs to the front end (Spec §7.3).
