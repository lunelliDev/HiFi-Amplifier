# Hi-Fi Stereo Amplifier — Power Tree Rev. 0.4

Nov 15, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product.

**Change history**

- Rev. 0.4 (Nov 15, 2026): Hardware Requirements Rev. 0.5.557 / 0.5.558. N1: rail fuses F301 / F302 (T 12.5 A) at the Zone P entry, nets `+VPA_IN` / `-VPA_IN` from the connector (CR-30); latched over-current shutdown of the main converter (HW-PSU-022); new shutdown line `PSU_OFF_N` from Zone P to the main converter (CR-31, HW-PSU-023). N3: at power-up it is in regulation ≥ 0.65 s before N1 starts (HW-PSU-024; HW-PSU-014 changed: +12 V may still fall in any order). §1, §2, §3, §4 (new state: continuous current limiting) and PT-2, PT-3 updated.
- Rev. 0.3 (Nov 14, 2026): N3 +12 V restated by HW-PSU-014 (Hardware Requirements Rev. 0.5.555): 12 V ± 5 %, ≥ 150 mA, and it no longer has to stay on while N1 is off; it may rise and fall with ±V\_PA in any order (the speaker protection is safe in either order, Hardware Specifications Rev. 0.5.555 §8.2). §1, §4 and PT-2 updated. Status line SPK\_ON renamed SPK\_OFF (Hardware Specifications Rev. 0.5.553).
- Rev. 0.2 (Nov 11, 2026): board partition DEC-30 (Hardware Requirements Rev. 0.5.54, CR-26): the power supply on its own PCB, every other circuit on one main PCB in zones (A, D, P, S), the Bluetooth RF section deferred. The "power-amplifier board" becomes Zone P of the main PCB. PT-1 closed (±17 V reaches the servo over the main PCB), PT-3 reduced to the connector type, PT-4 and PT-5 closed (Hardware Specifications Rev. 0.5.54). +12 V load ≈ 93 mA with the selected switch parts.
- Rev. 0.1 (Nov 11, 2026): first issue. Four supply networks (power-amp rails, front-end analog rails, protection auxiliary, control 3.3 V); loads of Stage 4 only; the power-amp board takes three supply groups and no 3.3 V (decided Nov 11, 2026).

Related documents: Hi-Fi Stereo Amplifier — Power Budget Rev. 0.3 (how much each load draws) · Hardware Requirements Rev. 0.5.558 (DEC-30, HW-PSU-014, HW-PSU-022 … 024) · Hardware Specifications Rev. 0.5.558 (§2 boards and zones, §8.1 rail fuses, §8.2 speaker protection and bias fail-safe, §9 power supply) · Hardware Design Calculations Rev. 0.5.558

## 0. Purpose and scope

This document shows where every supply network comes from, how it is regulated, which boards and zones it reaches, how it returns, and when it is on. The *Power Budget* gives the currents; this document gives the paths.

- **Boards (DEC-30):** the **power-supply PCB** (in its steel compartment) and the **main PCB**, which carries every other circuit in four zones: Zone A (analog front end), Zone D (control, MCU), Zone P (power amplifier, speaker protection, power-supply entry, star point) and Zone S (digital audio). The Bluetooth RF section is deferred (DEC-11).
- **Sources** follow the power-supply proposal of Hardware Specifications §9 (two isolated converters: a main LLC converter for the power-amp rails, an auxiliary flyback for everything else). The power supply itself is not designed yet, so every source is **PROP**.
- **Loads:** only confirmed stages are listed (Stage 4, with its DC servo and speaker protection). Other loads are added as their stages are designed; the networks they will use are named so the tree does not change shape later.
- **Net names** are the schematic names (Stage 4 Connection Table). Status tags: **CONF** decided, **PROP** proposed in the Specifications but not designed, **TBD** open (listed in §6).
- **Design rule (Nov 11, 2026):** the main PCB is two-layer with components on the top side, so each zone takes as few supply networks as possible, and each network enters next to the parts that use it.

## 1. Supply networks

| # | Network | Nets | Voltage | Made by | Return | On | Requirements | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| N1 | Power-amp rails | `+VPA`, `-VPA` | ±28 V ± 0.5 V, regulated | Main LLC converter (Spec §9.2 item 3); enabled through the 65 °C heatsink thermostat (HW-THM-005); latched shutdown on over-current (HW-PSU-022) and on `PSU_OFF_N` from Zone P (HW-PSU-023); fused at the Zone P entry (F301 / F302, T 12.5 A) | `PGND` | Only when the main converter runs: ≥ 0.65 s after N3 is in regulation (HW-PSU-024), thermostat closed, not shut down | HW-PSU-001, -010, -020 … -024 | PROP |
| N2 | Front-end analog rails | `+17V`, `-17V` | ±17 V ± 2 %, ≤ 10 µV RMS | Auxiliary flyback ±20 V → low-noise LDOs (TPS7A4701 / TPS7A3301 candidates) in Zone A (Spec §2.4, §9.2 item 5) | `SGND` | With the auxiliary converter | HW-PSU-011, -013 | PROP |
| N3 | Protection auxiliary | `+12V` | 12 V ± 5 %, ≥ 150 mA | Auxiliary converter side; exact source TBD (PT-2) | `PGND` (CONF, Nov 11, 2026) | With the auxiliary converter; in regulation ≥ 0.65 s before N1 starts (HW-PSU-024); may fall with N1, in any order (HW-PSU-014) | HW-PSU-014, HW-PSU-024 | PROP |
| N4 | Control (MCU) | `+3V3` | 3.3 V | Auxiliary flyback +6.5 V → local LDO in Zone D (Spec §2.4) | Zone D ground (net name set with Zone D) | With the auxiliary converter; first network up, so the MCU forces safe outputs before anything else starts (FW-BOOT) | — (to add with Zone D) | PROP |

**Why N4 is 3.3 V and not 5 V.** The proposed MCU (STM32G071RBT6) runs from 1.7–3.6 V (DS, to verify when the MCU is confirmed), and every logic part already chosen around it runs at 3.3 V (CS8416, SN74LVC157A, CD74HC4051, display; Spec §11). No 5 V network is needed for the MCU. The 5 V signal-relay coils of the front end are fed from the +6.5 V branch (Spec §2.4); how is settled with Zone D.

## 2. Tree

The tree is read top-down: each level feeds the one below it.

- **Mains:** IEC inlet, fuse, surge suppression, EMI filter, inrush limiter (Spec §9.5, designed in the power-supply stage), all on the power-supply PCB.
  - **Main converter (LLC half-bridge)**, power-supply PCB; enable input wired through the 65 °C thermostat on the heatsink; latched shutdown input `PSU_OFF_N`, driven from Zone P by the Stage 4 protection (continuous current limiting: output short or bias fault, HW-PSU-023); starts ≥ 0.65 s after N3 (HW-PSU-024).
    - **N1 ±V\_PA** → cable (`+VPA_IN` / `-VPA_IN`) → main PCB, Zone P → rail fuses F301 / F302 (T 12.5 A, shared by both channels) → `+VPA` / `-VPA`:
      - Stage 4 L and R output stages and drivers (unfiltered rails).
      - Stage 4 L and R small-signal stages, each through its own 22 Ω / 100 µF RC filter (`+VPA_F_x`, `-VPA_F_x`).
      - Speaker-protection rail monitor (dividers only, sense current ≪ 1 mA).
  - **Auxiliary converter (quasi-resonant flyback)**, power-supply PCB; starts before the main converter.
    - **±20 V** → cable → main PCB, Zone A → LDOs → **N2 ±17 V**:
      - Front-end stages (not budgeted yet).
      - Zone P: DC servo U301 (OPA2141), over the main PCB.
    - **N3 +12 V** (source TBD, PT-2) → cable → main PCB, Zone P:
      - Speaker protection: relay coils K101 / K201, photovoltaic MOSFET-switch drivers U102 / U202, detector.
    - **+6.5 V** → cable → main PCB:
      - Zone D → LDO → **N4 +3V3**: MCU and control logic (not budgeted yet); pull-ups of the speaker-protection status lines SPK\_OFF, SPK\_FAULT\_L, SPK\_FAULT\_R.
      - Zone S → local 3.3 V LDOs, one of them for the DAC analog supply (not budgeted yet).
      - Bluetooth RF section: supply set with the part (deferred, DEC-11).

## 3. Main PCB, Zone P

**Supply groups: three** (CONF, Nov 11, 2026): N1, N2 and N3. N4 does not enter Zone P: the protection's status lines are open-drain and their pull-ups sit in Zone D (Spec §8.2).

| Net | From | Stage 4 load (Power Budget §6) | Return | Entry |
| --- | --- | --- | --- | --- |
| `+VPA` | Main converter, by cable as `+VPA_IN`, then fuse F301 (T 12.5 A) at the Zone P entry | 0.93 A idle, 2.13 A at rated power, 10 A peak | `PGND` | Power-supply connector in Zone P (type TBD, PT-3) |
| `-VPA` | Main converter, by cable as `-VPA_IN`, then fuse F302 (T 12.5 A) | same as `+VPA` | `PGND` | Power-supply connector |
| `PGND` | Star point (Spec §2.3) | Load return: Zobel, speaker −, +12 V return | — | At the star point, beside the power-supply connector |
| `+17V`, `-17V` | Zone A LDOs, over the main PCB | 3.6 mA per rail typical, 7.3 mA maximum | `SGND` | Traces from Zone A |
| `SGND` | Star point | Servo, input network, small-signal stages | — | Its own copper path to the star point |
| `+12V` | Auxiliary converter (source TBD, PT-2), by cable | ≈ 93 mA with speakers connected, ≈ 5 mA disconnected | `PGND` | Power-supply connector, beside the speaker-protection cluster |
| `PSU_OFF_N` (signal, not a supply) | Zone P → main converter, by cable: Q306 open drain, pull-up on the power-supply side (HW-PSU-023) | ≤ 5 mA sunk while low | `PGND` | Power-supply connector, one pin |

**Layout intent:** the power-supply connectors and the star point sit together at the Zone P edge; the output devices sit on the heatsink at the board edge; the speaker-protection parts (relays, MOSFET switches, drivers, detector) form one cluster between the speaker terminal blocks J101 and J201, next to the power-supply connector, so `+12V` stays a short trace and never crosses the amplifier circuits. The VOM1271 drivers stay away from the heatsink edge (their output voltage falls with temperature, Calculations §13.5).

## 4. Operating states

| State | N1 ±V\_PA | N2 ±17 V | N3 +12 V | N4 +3V3 | Speakers |
| --- | --- | --- | --- | --- | --- |
| Mains off | Off | Off | Off | Off | Disconnected (normally-open switch, HW-PROT-006) |
| Start-up, auxiliary converter only | Off | On | On | On | Disconnected; the MCU boots, the protection waits for the rails |
| Main converter starts (≥ 0.65 s after N3, HW-PSU-024) | Rising | On | On | On | Connected 3 s after both rails reach ≥ 27 V (HW-PROT-001) |
| Normal | On | On | On | On | Connected |
| Thermal cut-off (heatsink ≥ 65 °C) | Off | On | On, or off if the power-supply stage switches +12 V with N1 (either is safe, HW-PSU-014; at the restart N3 again comes ≥ 0.65 s first, HW-PSU-024) | On | Disconnected below 24 V; reconnected through the 3 s delay when the rails return (HW-PROT-003) |
| DC fault | On | On | On | On | Disconnected and latched until a power cycle (HW-PROT-002, -004) |
| Continuous current limiting (output short or bias fault, CR-27 / CR-31) | Off, latched until a power cycle (`PSU_OFF_N`, HW-PROT-011, HW-PSU-023) | On | On (off if switched with N1, PT-2) | On | Disconnected and latched (both DC latches set, HW-PROT-008) |
| Mains loss | Falling | Falling | Falling | Falling | Disconnected at 24 V, or by the normally-open switch when +12 V goes |

The order of the auxiliary networks relative to each other is set in the power-supply stage; the firm rules so far are auxiliary before main, and N3 in regulation ≥ 0.65 s before N1 starts (HW-PSU-024, Spec §9.5).

## 5. Grounds and returns

The star point is on the main PCB in Zone P, beside the power-supply connectors (Spec §2.3, DEC-30).

| Return | Carries | Joins the star point |
| --- | --- | --- |
| `PGND` | ±V\_PA load currents, Zobel, speaker −, +12 V return (relay coils, driver LEDs, detector, TVS) | Directly: it lives in Zone P |
| `SGND` | Stage 4 small-signal and servo returns, ±17 V return, Zone A | On its own copper path |
| Zone D ground | +3V3 loads, relay coils, LEDs, display (Spec §2.3) | On its own copper path |
| Zone S ground | Digital-audio parts, DAC | On its own copper path |

Each converter's secondary 0 V reaches the star point on its own cable conductor (Spec §9.4).

## 6. Open items

- **PT-1:** closed (Rev. 0.2). ±17 V reaches the servo from the Zone A LDOs over the main PCB.
- **PT-2:** the source of +12 V: a separate output of the auxiliary flyback, a regulator from +20 V, or the same converter as ±V\_PA (since Rev. 0.3 +12 V need not outlive the rails). Since Rev. 0.4 it must be in regulation ≥ 0.65 s before ±V\_PA starts (HW-PSU-024), so a shared converter needs a delayed start of its ±V\_PA output; and after a `PSU_OFF_N` trip the speaker-protection status lines would then read "protection unpowered" instead of both faults. It must hold 12 V ± 5 % with ≥ 150 mA (HW-PSU-014); a raw flyback winding is unlikely to, a 7812-class regulator is. Decide in the power-supply stage.
- **PT-3:** the type of the power-supply connectors on the main PCB: screw terminal blocks, or PC-style power connectors (Molex Mini-Fit class; ±V\_PA needs 10 A peaks, 3.3 A continuous per rail, so probably two pins per rail), plus one signal pin for `PSU_OFF_N` (referred to `PGND`). Their place is fixed: Zone P, beside the star point. Decide in the power-supply stage.
- **PT-4:** closed (Rev. 0.2). Hardware Specifications §1 rewritten in Rev. 0.5.54.
- **PT-5:** closed (Rev. 0.2). Hardware Specifications §0 and §2.4 reference this document since Rev. 0.5.54.
- **PT-6:** add the loads of N2, N4, Zone S and the Bluetooth section as their stages are designed.
