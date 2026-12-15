# Hi-Fi Stereo Amplifier — Power Budget Rev. 0.3

Nov 14, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product.

**Change history**

- Rev. 0.3 (Nov 14, 2026): +12 V line restated by HW-PSU-014 (Hardware Requirements Rev. 0.5.555): 12 V ± 5 %, ≥ 150 mA, and it may rise and fall with ±V\_PA. §4 and §6: worst-case +12 V load ≈ 106 mA (12.6 V, coil resistance −10 %; Calculations Rev. 0.5.555 §13.4); PB-2 closed. §5: the status lines are SPK\_OFF, SPK\_FAULT\_L, SPK\_FAULT\_R and are held low in normal operation (Hardware Specifications Rev. 0.5.553 §8.2), so their +3V3 current flows all the time (≤ 1.1 mA, Calculations §13.7).
- Rev. 0.2 (Nov 11, 2026): §4 uses the selected speaker-protection switch parts (Hardware Specifications Rev. 0.5.54 §8.2, Calculations Rev. 0.5.54 §13.4): +12 V ≈ 93 mA, 1.1 W (was ≈ 100 mA, 1.2 W). Stage 4 sits in Zone P of the main PCB (DEC-30). PB-3 closed (Calculations §13.4 corrected); PB-4 partly closed (the Specifications now reference this document).
- Rev. 0.1 (Nov 11, 2026): first issue. Stage 4 only (both channels, DC servo and CR-25 speaker protection), the only stage whose design is confirmed.

Related documents: Hi-Fi Stereo Amplifier — Power Tree Rev. 0.3 (where each supply network comes from and goes to) · Hardware Requirements Rev. 0.5.555 · Hardware Specifications Rev. 0.5.555 · Hardware Design Calculations Rev. 0.5.555

## 0. Purpose and scope

This document adds up the current and power that each **confirmed** stage draws from each supply network, under each operating condition, and checks the totals against the supply requirements (HW-PSU). Its companion, the *Power Tree*, says where each network comes from, which boards it reaches and when it is on.

- **Scope rule:** a stage enters the budget only when its design is confirmed. Rev. 0.1 covers **Stage 4** (both channels: power amplifier per CR-23/CR-24, DC servo, and the CR-25 speaker protection as specified in Hardware Specifications §8.2). The other stages (jack gain stage, Stage 1, Stage 2, graphic and parametric EQ, output buffer, the digital-audio Zone S, Zone D with the MCU, the deferred Bluetooth section) are added as each one is designed. Until then the system totals in Hardware Specifications §9.1 and Hardware Design Calculations §10 stay the reference for sizing the power supply.
- **Nothing here is measured.** Values come from requirements, datasheets, simulation and the Calculations document, tagged as in the Calculations document: **REQ**, **DS**, **SIM**, **Calc §n** (derived there), **Assumption**.
- Currents are averages unless marked *peak*. "Both channels" means L and R driven together with the same signal.

## 1. Supply networks used by Stage 4

| Network | Nets (schematic names) | Voltage | Stage 4 consumers | Source |
| --- | --- | --- | --- | --- |
| Power-amp rails | `+VPA`, `-VPA`; return `PGND` | ±28 V ± 0.5 V | Output stage, drivers, VAS, input stage (through the 22 Ω / 100 µF RC filters) | REQ (HW-PSU-021) |
| Front-end analog rails | `+17V`, `-17V`; return `SGND` | ±17 V ± 2 % | DC servo U301 (OPA2141) only | REQ (HW-PSU-013) |
| Protection auxiliary | `+12V`; return `PGND` (decided Nov 11, 2026) | 12 V ± 5 %, ≥ 150 mA | Speaker protection: relay coils, MOSFET-switch drivers, detector | REQ (HW-PSU-014) |
| Control (MCU) | `+3V3` | 3.3 V | None in Zone P; the three status lines load the MCU-side pull-ups in Zone D | Power Tree §1 |

## 2. Power-amp rails ±V\_PA

### 2.1 Model

- **Output stage:** the Class AB model of Calculations §8.2 (V\_cc = 28 V, I\_q = 0.45 A per channel, 2000 points per cycle). The average current from each rail is the average of that rail's device current, ⟨i\_N⟩ from +V\_PA and ⟨i\_P⟩ from −V\_PA, and the power taken from the rails is V\_cc · (⟨i\_N⟩ + ⟨i\_P⟩). Check: this equals output power + dissipation in every case below, and the dissipations equal those of Calculations §8.2.
- **Small-signal stages and drivers:** per channel and per rail ≈ 11 mA through the RC filter (VAS 6.5 mA + tail 2.0 mA + bias strings ≈ 2.5 mA, Calc §12.7, SIM 0.24 V across 22 Ω) + 4.0 mA driver standing current (R10 = 2.2 kΩ, Calc §12.9) = **≈ 15 mA**, i.e. 15 mA × 56 V = **0.84 W per channel**. These currents flow from rail to rail and do not depend on the signal (the MOSFET gate current is ≈ 0.4 mA at 20 kHz, Calc §12.9, neglected).

### 2.2 Average currents and power, both channels

| Condition | Output, per channel | Current per rail | Power from ±V\_PA | Dissipated in Stage 4 | Source of the condition |
| --- | --- | --- | --- | --- | --- |
| Idle | 0 | **0.93 A** | **52.1 W** | 52.1 W | REQ-04 (Class A idle) |
| 1 W into 8 Ω | 1 W | 0.93 A | 52.1 W | 50.1 W | Still Class A |
| 10 W into 8 Ω (rated) | 10 W | 1.20 A | 67.5 W | 47.5 W | REQ-02 |
| 20 W into 4 Ω (rated) | 20 W | **2.13 A** | **119.1 W** | 79.1 W | REQ-03 |
| Worst-case dissipation, 4 Ω at 17.4 V peak | 37.8 W | 2.86 A | 160.1 W | **84.5 W** | Calc §8.2 |
| Continuous sine at the clipping limit, 8 Ω (21.3 V peak) | 28.4 W | 1.82 A | 102.1 W | 45.3 W | SIM (Round 3, 1 % THD) |
| Continuous sine at the clipping limit, 4 Ω (20.0 V peak) | 50.0 W | **3.26 A** | **182.9 W** | 82.9 W | SIM (Round 3, 0.91 % THD) |

Each row: per-channel rail current from the model × 2 + 2 × 15 mA; power = model × 2 + 2 × 0.84 W. Music averages ≈ 1/8 of rated power (Calc §8.2), so in normal listening the rails deliver close to the idle figures: the Class A bias, not the music, sets the everyday consumption.

### 2.3 Peak currents

- Into 4 Ω at the clipping limit: 20.0 V / 4 Ω = 5.0 A per channel, **10 A per rail** with both channels at their peak together (Calc §10, HW-PSU-001: ≥ 10 ms with ≤ 1 V droop).
- Into 8 Ω: 21.3 V / 8 Ω = 2.7 A per channel, 5.3 A per rail.
- Power-up: the four 100 µF RC-filter capacitors charge through 22 Ω (41 mJ pulse per resistor without soft start, Calc §14.5); the bulk capacitance on the rails belongs to the power-supply stage.

### 2.4 Comparison with the system sizing

Hardware Specifications §9.1 and Calculations §10 count ±V\_PA as 113 W (Class B average at 20 W into 4 Ω) + 50.4 W idle on top = **163 W**, deliberately conservative. The model gives **119 W** at rated power, so the conservative figure has 44 W of margin there. A continuous sine at the clipping limit into 4 Ω takes **183 W**, more than 163 W but inside the ≈ 220 W rating of HW-PSU-001 with ≈ 10 W for the other rails (follow-up PB-1).

## 3. Front-end rails ±17 V (DC servo)

| Consumer | Per rail, typical | Per rail, maximum | Source |
| --- | --- | --- | --- |
| U301 OPA2141, quiescent (2 amplifiers) | 3.6 mA | 4.6 mA | DS (opa141: I\_Q 1.8 mA typ, 2.3 mA max per amplifier) |
| Servo output current into its 10 kΩ (to the feedback node, ≈ 0 V) | ≈ 0 | ≤ 2.7 mA (both outputs at the same ±13.5 V limit: 2 × 1.35 mA from one rail, only while a fault is being corrected at the edge of the range) | Calc §12.8 |
| **Total** | **3.6 mA** | **7.3 mA** | |

Power: 3.6 mA × 34 V = **0.12 W** typical; maximum 4.6 mA × 34 V + 2.7 mA × 17 V ≈ 0.20 W.

## 4. Protection auxiliary +12 V

The switch parts are selected (Spec §8.2, Rev. 0.5.54); the detector, timing and status blocks are not designed yet, so their current stays an estimate. Figures from Calculations §13.4 and §13.5.

| Consumer | Speakers connected | Speakers disconnected | Source |
| --- | --- | --- | --- |
| Relay coils K101 / K201, 2 × G2RL-2-DC12 | 66.7 mA | 0 | DS (33.3 mA, 400 mW each) |
| Photovoltaic-driver LEDs U102 / U202, through 1 kΩ | 21 mA | 0 | Calc §13.5 (10.5 mA each) |
| Enable pull-downs, 4 × 100 kΩ | 0.5 mA | 0 | Calc §13.4 |
| Detector (comparators, reference, dividers, latch) | ≈ 5 mA | ≈ 5 mA | Calc §13.4 (Assumption) |
| **Total** | **≈ 93 mA, 1.1 W** | **≈ 5 mA, 0.06 W** | |

Worst case, +12 V at 12.6 V and the coil resistance at its −10 % tolerance (DS): ≈ **106 mA, 1.34 W** (Calc §13.4), against HW-PSU-014's ≥ 150 mA (≈ 40 % margin).

## 5. Control +3V3 (MCU side)

The status lines SPK\_OFF, SPK\_FAULT\_L and SPK\_FAULT\_R are open-drain outputs of the protection, pulled up to 3.3 V on the MCU side (Spec §8.2). Each line draws current only while it is held low, and in normal operation (speakers connected, no fault) all three are low: 0.36 mA per line, **≤ 1.1 mA** for the three (Calc §13.7), ≈ 4 mW. This load belongs to the +3V3 network of Zone D.

## 6. Summary, Stage 4, both channels

| Network | Idle / music | Rated power | Worst continuous | Peak |
| --- | --- | --- | --- | --- |
| ±V\_PA | 0.93 A per rail, 52 W | 2.13 A per rail, 119 W (20 W into 4 Ω) | 3.26 A per rail, 183 W (clipping, 4 Ω) | 10 A per rail |
| ±17 V | 3.6 mA per rail, 0.12 W | same | 7.3 mA on one rail, 0.20 W | — |
| +12 V | 93 mA, 1.1 W (connected) | same | ≈ 106 mA (12.6 V, coil −10 %) | Coil inrush: none (DC coils) |
| +3V3 | ≤ 1.1 mA (all three lines low, normal operation) | same | same | — |
| **Total from the supply outputs** | **≈ 53 W** | **≈ 120 W** | **≈ 184 W** | — |

**Share of the mains input** (converter efficiency, Assumptions as in Calc §10.1: 0.85 at light load, 0.90 at rated load): idle ≈ 53 / 0.85 = **≈ 63 W**; rated ≈ 120 / 0.90 = **≈ 134 W**.

**Heat:** Stage 4 dissipates 52 W at idle, nearly all of it in the output MOSFETs on the shared heatsink (sized for 50.4 W, Calc §8.3).

## 7. Follow-ups

- **PB-1:** a continuous sine at the clipping limit into 4 Ω (183 W from ±V\_PA) exceeds the 163 W counted in Spec §9.1. HW-PSU-001 sizes the supply at *rated* power; decide in the power-supply stage whether this test condition must be sustained or may be limited by the converter's over-current protection.
- **PB-2:** closed (Rev. 0.3). HW-PSU-014 now asks for ≥ 150 mA on +12 V (Hardware Requirements Rev. 0.5.555); the worst case is ≈ 106 mA.
- **PB-3:** closed in Calculations Rev. 0.5.54 (§13.4 now states the detector's ≈ 5 mA while disconnected).
- **PB-4:** the Hardware Specifications reference this document since Rev. 0.5.54 (§0, §2.4); Calculations §10 still to reference it.
- **PB-5:** add each remaining stage when its design is confirmed.
