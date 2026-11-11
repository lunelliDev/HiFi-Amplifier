# Hi-Fi Stereo Amplifier — Power Tree Rev. 0.1

Nov 11, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product.

**Change history**

- Rev. 0.1 (Nov 11, 2026): first issue. Four supply networks (power-amp rails, front-end analog rails, protection auxiliary, control 3.3 V); loads of Stage 4 only; the power-amp board takes three supply groups and no 3.3 V (decided Nov 11, 2026).

Related documents: Hi-Fi Stereo Amplifier — Power Budget Rev. 0.1 (how much each load draws) · Hardware Requirements Rev. 0.5.51 · Hardware Specifications Rev. 0.5.53 (§2.4 power distribution, §8.2 speaker protection, §9 power supply) · Hardware Design Calculations Rev. 0.5.53

## 0. Purpose and scope

This document shows where every supply network comes from, how it is regulated, which boards it reaches, how it returns, and when it is on. The *Power Budget* gives the currents; this document gives the paths.

- **Sources** follow the power-supply proposal of Hardware Specifications §9 (two isolated converters: a main LLC converter for the power-amp rails, an auxiliary flyback for everything else). The power supply itself is not designed yet, so every source is **PROP**.
- **Loads:** only confirmed stages are listed (Rev. 0.1: Stage 4, with its DC servo and speaker protection). Other loads are added as their stages are designed; the networks they will use are named so the tree does not change shape later.
- **Net names** are the schematic names (Stage 4 Connection Table). Status tags: **CONF** decided, **PROP** proposed in the Specifications but not designed, **TBD** open (listed in §6).
- **Design rule (Nov 11, 2026):** the boards are two-layer with components on the top side, so every board takes as few supply networks as possible, and each network enters a board next to the parts that use it.

## 1. Supply networks

| # | Network | Nets | Voltage | Made by | Return | On | Requirements | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N1 | Power-amp rails | `+VPA`, `-VPA` | ±28 V ± 0.5 V, regulated | Main LLC converter (Spec §9.2 item 3); enabled through the 65 °C heatsink thermostat (HW-THM-005) | `PGND` | Only when the main converter runs: after the auxiliary rails, thermostat closed | HW-PSU-001, -010, -020, -021 | PROP |
| N2 | Front-end analog rails | `+17V`, `-17V` | ±17 V ± 2 %, ≤ 10 µV RMS | Auxiliary flyback ±20 V → low-noise LDOs (TPS7A4701 / TPS7A3301 candidates) on the front-panel PCB, Zone A (Spec §2.4, §9.2 item 5) | `SGND` | With the auxiliary converter | HW-PSU-011, -013 | PROP |
| N3 | Protection auxiliary | `+12V` | 12 V regulated, ≥ 100 mA | Auxiliary converter side; exact source TBD (PT-2) | `PGND` (CONF, Nov 11, 2026) | With the auxiliary converter; **stays on while N1 is off** | HW-PSU-014 | PROP |
| N4 | Control (MCU) | `+3V3` | 3.3 V | Auxiliary flyback +6.5 V → local LDO in Zone D (Spec §2.4) | Zone D ground (net name set with Zone D) | With the auxiliary converter; first network up, so the MCU forces safe outputs before anything else starts (FW-BOOT) | — (to add with Zone D) | PROP |

**Why N4 is 3.3 V and not 5 V.** The proposed MCU (STM32G071RBT6) runs from 1.7–3.6 V (DS, to verify when the MCU is confirmed), and every logic part already chosen around it runs at 3.3 V (CS8416, SN74LVC157A, CD74HC4051, display; Spec §11). No 5 V network is needed for the MCU. The 5 V signal-relay coils of the front end are fed from the +6.5 V branch (Spec §2.4); how is settled with Zone D.

## 2. Tree

The tree is read top-down: each level feeds the one below it.

- **Mains:** IEC inlet, fuse, surge suppression, EMI filter, inrush limiter (Spec §9.5, designed in the power-supply stage).
  - **Main converter (LLC half-bridge)**, enable input wired through the 65 °C thermostat on the heatsink.
    - **N1 ±V\_PA** → power-amplifier board:
      - Stage 4 L and R output stages and drivers (unfiltered rails).
      - Stage 4 L and R small-signal stages, each through its own 22 Ω / 100 µF RC filter (`+VPA_F_x`, `-VPA_F_x`).
      - Speaker-protection rail monitor (dividers only, sense current ≪ 1 mA).
  - **Auxiliary converter (quasi-resonant flyback)**, starts before the main converter.
    - **±20 V** → front-panel PCB, Zone A → LDOs → **N2 ±17 V**:
      - Front-end stages (not budgeted yet).
      - Power-amplifier board: DC servo U301 (OPA2141), via a route still TBD (PT-1).
    - **N3 +12 V** (source TBD, PT-2) → power-amplifier board:
      - Speaker protection: relay coils K101 / K201, photovoltaic MOSFET-switch drivers, detector.
    - **+6.5 V** → front-panel PCB, Zone D → LDO → **N4 +3V3**:
      - MCU and control logic (not budgeted yet).
      - Pull-ups of the speaker-protection status lines SPK\_ON, SPK\_FAULT\_L, SPK\_FAULT\_R.
    - **+6.5 V** → rear digital board → local 3.3 V / 3.8 V LDOs (not budgeted yet).

## 3. Power-amplifier board

**Supply groups: three** (CONF, Nov 11, 2026): N1, N2 and N3. N4 does not enter the board: the protection's status lines are open-drain and their pull-ups sit on the MCU side (Spec §8.2).

| Net | From | Stage 4 load (Power Budget §6) | Return on the board | Entry |
| --- | --- | --- | --- | --- |
| `+VPA` | Main converter | 0.93 A idle, 2.13 A at rated power, 10 A peak | `PGND` | Power connector (TBD, PT-3) |
| `-VPA` | Main converter | same as `+VPA` | `PGND` | Power connector |
| `PGND` | Star point, own conductor (Spec §9.4) | Load return: Zobel, speaker −, +12 V return | — | Power connector |
| `+17V`, `-17V` | Zone A LDOs (route TBD, PT-1) | 3.6 mA per rail typical, 7.3 mA maximum | `SGND` | Small-signal connector (TBD, PT-1) |
| `SGND` | Star point, own conductor | Servo, input network, small-signal stages | — | With `±17V` and the audio input |
| `+12V` | Auxiliary converter (TBD, PT-2) | 100 mA with speakers connected, 5 mA disconnected | `PGND` | At the speaker-protection cluster (TBD, PT-3) |

**Layout intent:** `±VPA` and `PGND` enter beside the output devices on the heatsink edge; the speaker-protection parts (relays, MOSFET switches, detector) form one cluster at the board edge between the speaker terminal blocks J101 and J201, and `+12V` enters there, so it never crosses the amplifier circuits.

## 4. Operating states

| State | N1 ±V\_PA | N2 ±17 V | N3 +12 V | N4 +3V3 | Speakers |
| --- | --- | --- | --- | --- | --- |
| Mains off | Off | Off | Off | Off | Disconnected (normally-open switch, HW-PROT-006) |
| Start-up, auxiliary converter only | Off | On | On | On | Disconnected; the MCU boots, the protection waits for the rails |
| Main converter starts | Rising | On | On | On | Connected 3 s after both rails reach ≥ 27 V (HW-PROT-001) |
| Normal | On | On | On | On | Connected |
| Thermal cut-off (heatsink ≥ 65 °C) | Off | On | On | On | Disconnected below 24 V; reconnected through the 3 s delay when the rails return (HW-PROT-003) |
| DC fault | On | On | On | On | Disconnected and latched until a power cycle (HW-PROT-002, -004) |
| Mains loss | Falling | Falling | Falling | Falling | Disconnected at 24 V, or by the normally-open switch when +12 V goes |

The order of the auxiliary networks relative to each other is set in the power-supply stage; the only firm rule so far is auxiliary before main (Spec §9.5).

## 5. Grounds and returns

| Return | Carries | Joins the star point |
| --- | --- | --- |
| `PGND` | ±V\_PA load currents, Zobel, speaker −, +12 V return (relay coils, driver LEDs, detector) | On its own conductor from the power-amplifier board (Spec §2.3, §9.4) |
| `SGND` | Stage 4 small-signal and servo returns, ±17 V return | On its own conductor |
| Zone D ground | +3V3 loads, relay coils, LEDs, display (Spec §2.3) | Through the front-panel PCB's dedicated conductor |

Each converter's secondary 0 V reaches the star point on its own conductor (Spec §9.4).

## 6. Open items

- **PT-1:** how ±17 V reaches the servo on the power-amplifier board: a cable from the Zone A LDO outputs (one regulated source, longer path), or a small local LDO pair from ±20 V on the power-amplifier board (needs ±20 V on that board instead). Decide with the inter-board wiring.
- **PT-2:** the source of +12 V: a separate output of the auxiliary flyback, or a regulator from +20 V. It must stay on while the main converter is off (HW-PSU-014). Decide in the power-supply stage.
- **PT-3:** the power-amplifier board's power connector(s): one connector carrying `+VPA`, `PGND`, `-VPA` and `+12V`, or `+12V` on its own 2-pin connector at the protection cluster. Open question from speaker-protection block 1.
- **PT-4:** Hardware Specifications §1 still says "two power-amplifier boards"; §2.1 (Rev. 0.5.53) has one board. Correct §1 at the next Specifications revision.
- **PT-5:** Hardware Specifications §9.1 and §2.4 should reference this document at their next revision.
- **PT-6:** add the loads of N2, N4 and the rear-board rails as their stages are designed.
