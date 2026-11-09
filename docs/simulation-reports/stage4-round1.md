# Hi-Fi Stereo Amplifier — Stage 4 Simulation Report, Round 1

Nov 8, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. This is Rev. 0.11.

**Changes in Rev. 0.11:** §8 corrected: the behavioural servo op-amp has a gain-bandwidth of 30 MHz, not 3 MHz (1 mS into 5.3 pF; found in round 2). No result changes: the servo works below 1 Hz.

**Rev. 0.1:** first issue.

## 0. Scope

This report covers the first simulation round of the power amplifier (Stage 4). It uses the decisions already in the hardware documents and the input-stage proposals under review:

| Item | Value | Source |
| --- | --- | --- |
| Rails | ±28 V | Hardware Requirements CR-18 |
| Idle current | 450 mA per channel | REQ-04, DEC-04 |
| Closed-loop gain | ×20 (26 dB) | HW-GAIN-003 |
| Load | 8 Ω (and 4 Ω for one case), Thiele 10 Ω ∥ 1.5 µH, Zobel 10 Ω + 100 nF | Rev. 2.0 (`Amplifier.md` §4) |
| Bias network | BD139 multiplier + TL431 (Rev. 0.3.5), and Rev. 2.0's plain multiplier for comparison | HW-THM-006, DEC-25 |
| Input stage | Tail 2 mA (R2 330 Ω), mirror resistors 470 Ω, emitter degeneration R_E swept, input low-pass 220 Ω + 2.7 nF | Stage 4 review, proposals |
| Feedback network | Option A: Rf 2.2 kΩ / Ri 115 Ω (Clead 1.5 pF); option B: Rf 1 kΩ / Ri 52.3 Ω (Clead 3.3 pF) | Stage 4 review, open |
| Drivers | MJE15032 / MJE15033 | One of the two alternatives |

**Simulator and models.** ngspice-47. The BC546A, BC556A, BD139, MJE15032/33 and 1N4148 parameters come from the Qucs-S prototype `simulations/qucs/AB_Amplifier_Design.sch`. The IRFP240/IRFP9240 models are Vishay's, with their gate-voltage temperature drift corrected (see §6). The TL431 and the servo op-amp are behavioural models. All models are in `simulations/models/`. Round 2 repeats the studies with the final parts' manufacturer models.

**Reproducing.** `simulations/stage4/run_studies.py` runs every study and writes `out/summary.json`; every number in this report comes from that file. See `simulations/README.md`.

## 1. Summary

| Topic | Result | Status | Meaning for the design |
| --- | --- | --- | --- |
| Input-pair degeneration R_E | 0 Ω: phase margin 15°; 220 Ω: 80° | Confirmed | Without R_E (the prototype) the amplifier oscillates at 0.76 MHz under a 10 W tone. R_E of 100–220 Ω is required. |
| Closed-loop response | 26.06 dB; −1 dB at 100 kHz; no peaking | Confirmed | REQ-05's high end is met with the input low-pass in place. |
| THD at 1 kHz, 10 W / 8 Ω | 0.0009–0.0018 % | Meets | REQ-07 (0.005 %) met for R_E 100–220 Ω. |
| THD at 20 kHz, 10 W / 8 Ω | 0.018–0.036 % | **Fails** | HW-DIST-002 (0.01 %) not met; open (§3). |
| Slew rate | +23 / −46 V/µs | **Fails** | The MJE15032's ≈ 300 pF base–collector capacitance limits the rising edge (§4). |
| Noise at the speaker | 10.0 µV(A) with R_E 220 Ω | Meets | Inside the 30 µV(A) budget (HW-SYS-003). |
| Bias, Rev. 2.0 plain multiplier | 450 → 85 mA when hot | **Fails** | Over-compensates about 4×. |
| Bias, Rev. 0.3.5 (×4, sensor on heatsink) | 450 → 760 mA when hot | **Fails** | Misses the junction's rise above the heatsink and the drivers' self-heating. |
| Bias, ×6.2 on MOSFET body, R10 1.5 kΩ | 484 mA (25 °C room), 457 mA (35 °C room) | Proposed | Inside 450 mA ± 10 % (HW-THM-006). |
| Rev. 2.0 servo as written | Latches at −13.5 V; +519 mV at the output | **Error** | Polarity: positive feedback at DC. |
| ESP non-inverting servo | 3.0 mV offset; −3 dB at 0.075 Hz | Option | Best low-frequency phase; ≈ 10 s recovery after a DC step. |
| Coupling capacitors | 4.1 mV offset with Rin = Rf; −3 dB at 1.06 Hz | Option | Works only with Rin ≈ Rf; then Cin ≈ 100 µF. |
| Feedback option A against B | Same margins and THD; B 0.3 µV(A) quieter | Open | No technical winner; the DC-handling choice decides (§7). |

## 2. Loop stability and input-pair degeneration

**Method.** The loop was broken by a voltage source between the output node and Rf (Middlebrook voltage injection; the output impedance is far below Rf, so the method is valid). Loop gain T = −V(out) / V(Rf side), swept 10 Hz–200 MHz for R_E = 0, 100, 220 and 330 Ω with both feedback options.

![Loop gain and phase for four values of R_E](img/stage4-round1/01_loop_gain.png)

| R_E | Unity-gain frequency | Phase margin | Gain margin | Loop gain at 20 kHz |
| --- | --- | --- | --- | --- |
| 0 Ω (prototype) | 4.10 MHz | **15°** | 4.0 dB | 49 dB |
| 100 Ω | 1.20 MHz | 71° | 19.7 dB | 36 dB |
| 220 Ω | 0.62 MHz | 80° | 25.5 dB | 30 dB |
| 330 Ω | 0.43 MHz | 83° | 28.7 dB | 27 dB |

Feedback option B gives the same values (19.7° at R_E = 0, otherwise within 0.5°): the loop sees only the ratio Rf/Ri.

**Reasons and decisions.**

- **Why degeneration is added.** Without it the input pair's transconductance is 38 mS, so the loop still has gain at frequencies where the drivers and MOSFETs add phase shift. 15–20° of margin is not stable in practice: in the 10 W transient run with R_E = 0 and option A, the amplifier broke into a 12 mV oscillation at 0.76 MHz.
- **Why 220 Ω was proposed.** It puts the unity-gain frequency at 0.62 MHz (hand estimate 0.69 MHz) with 80° of margin, so tolerances and layout cannot push the loop toward oscillation.
- **The cost.** Loop gain at 20 kHz falls from 49 dB to 30 dB, which leaves less feedback to correct distortion at high frequencies (§3). R_E = 100 Ω keeps 71° of margin and 36 dB at 20 kHz, and is the compromise if the 20 kHz distortion has no other fix.

## 3. Closed-loop response and distortion

![Closed-loop gain into 8 Ω](img/stage4-round1/02_closed_loop.png)

**Closed-loop response.** 26.06 dB at 1 kHz, −0.04 dB at 20 kHz, −1.0 dB at 100 kHz, −3 dB at 190–200 kHz, no peaking for any variant. REQ-05's "> 100 kHz" is met.

**Why the input low-pass is added.** The amplifier can slew a full 20 V peak only up to SR / (2π · 20 V) ≈ 340 kHz. A first-order filter at about 268 kHz in front of it means no input can demand more than the amplifier can deliver, so it never slews and never produces transient intermodulation. The 220 Ω part also stops the input transistor from oscillating at radio frequencies.

**Distortion method.** Transient runs of 9 cycles (3 discarded), resampled to 4 096 points per cycle, harmonics 2–10 by FFT, solver tolerance reltol 1e-6. Each run was checked for content above 100 kHz to catch oscillation; the R_E = 0 runs are excluded because they oscillated.

![THD against R_E](img/stage4-round1/04_thd.png)

| Case (option A) | R_E 100 Ω | R_E 150 Ω | R_E 220 Ω | Limit |
| --- | --- | --- | --- | --- |
| 1 kHz, 10 W / 8 Ω | 0.0009 % | 0.0013 % | 0.0018 % | 0.005 % (REQ-07) ✓ |
| 20 kHz, 10 W / 8 Ω | 0.0184 % | 0.0256 % | 0.0357 % | 0.01 % (HW-DIST-002) ✗ |
| 1 kHz, 20 W / 4 Ω | — | — | 0.0034 % | 0.01 % (HW-DIST-003) ✓ |
| 1 kHz, 1 W / 8 Ω | — | — | 0.0002 % | 0.005 % (HW-DIST-001) ✓ |

Option B gives the same 1 kHz result (0.0018 % at R_E 220 Ω).

**Open finding: 20 kHz distortion is above HW-DIST-002.** It is almost all third harmonic and falls in proportion to the loop gain, which points at the output stage (MOSFET transconductance changing through the Class AB region above 3.2 W) together with the MJE drivers' high capacitance. Candidate fixes for round 2: TTC004B drivers (10 pF), R_E 100 Ω, two-pole compensation to raise loop gain at 20 kHz without losing margin, or relaxing HW-DIST-002 at 20 kHz.

## 4. Slew rate and the driver choice

| ![Square-wave response](img/stage4-round1/03_slew.png) | ![Driver capacitance and rising edge](img/stage4-round1/10_driver_slew.png) |
| --- | --- |

| Variant | Rising | Falling |
| --- | --- | --- |
| MJE drivers, R_E 0 Ω, input low-pass off | 22.8 V/µs | 45.9 V/µs |
| MJE drivers, R_E 220 Ω, input low-pass off | 22.8 V/µs | 45.7 V/µs |
| MJE drivers, R_E 220 Ω, input low-pass on | 21.4 V/µs | 26.5 V/µs |
| Driver base–collector capacitance 15 pF, low-pass off | 34.7 V/µs | 45.2 V/µs |
| Driver base–collector capacitance 15 pF, low-pass on | 23.2 V/µs | 25.3 V/µs |

**Reasons and decisions.**

- **Why the edges are asymmetric.** The falling edge is set by the tail current and the Miller capacitor: 2 mA / 47 pF ≈ 43 V/µs (simulated 46 V/µs). The rising edge has to charge the driver's base–collector capacitance from the VAS current source's fixed 6.5 mA. The MJE15032 has about 300 pF there: 6.5 mA / ≈ 285 pF ≈ 23 V/µs.
- **Driver choice.** This is why Rev. 2.0 chose the TTC004B/TTA004B (Cob 10 pF). With a 15 pF driver the rising edge reaches 35 V/µs; the remaining limit is the 6.5 mA current source. Keeping the MJE pair as an alternative costs half the positive slew rate. Round 2 uses the real TTC004B model.
- **Requirement wording.** With the input low-pass on, a square wave measures 21–27 V/µs whatever the driver, because the filter turns the edge into a linear response instead of slewing. HW-SYS-008 (≥ 25 V/µs with a square wave) conflicts with the filter and should be reworded, for example as "no slew limiting at full swing up to 100 kHz".

## 5. Noise

**Method.** `.noise` analysis at the speaker terminal with the input driven from 47 Ω (the output buffer's isolation resistor), integrated over 20 Hz–20 kHz, unweighted and A-weighted.

![Output noise density](img/stage4-round1/05_noise.png)

| Variant | Unweighted | A-weighted | Input-referred at 1 kHz |
| --- | --- | --- | --- |
| Option A, R_E 0 Ω | 7.6 µV | 6.0 µV(A) | 2.68 nV/√Hz |
| Option A, R_E 220 Ω | 12.6 µV | 10.0 µV(A) | 4.45 nV/√Hz |
| Option B, R_E 0 Ω | 7.0 µV | 5.6 µV(A) | 2.48 nV/√Hz |
| Option B, R_E 220 Ω | 12.3 µV | 9.7 µV(A) | 4.33 nV/√Hz |

**Reasons and decisions.** Degeneration raises Stage 4's noise from 6 to 10 µV(A); both are far inside the 30 µV(A) allowed for the output buffer plus Stage 4, so noise does not decide R_E. Option B is only 0.3 µV(A) quieter than option A, because the input pair, not the feedback network, dominates.

## 6. Idle-current stability and the TL431 network

**Model correction.** The stock ngspice VDMOS models of the IRFP240/IRFP9240 make the gate voltage at 450 mA *rise* with temperature (+0.8 / +0.5 mV/°C); the datasheet curves (Fig. 3) show it falling. The parameter `vtotc` was set to −5.8 mV/K and +3.5 mV/K, which gives a net −5.0 mV/°C (IRFP240) and |Vgs| −3.0 mV/°C (IRFP9240) at 450 mA.

**Method.** Each bias scheme was trimmed to 450 mA with every part at 25 °C, then warmed:

| Part | Temperature model |
| --- | --- |
| MOSFET junction | Heatsink + 16.8 °C (12.6 W idle through 0.83 + 0.5 °C/W) |
| BD139 sensor | Heatsink temperature, or MOSFET body = heatsink + 6.3 °C |
| Chassis air (TL431, current sources, input stage) | 25 °C + half the heatsink rise |
| Drivers | Chassis air + 37 °C (R10 470 Ω, 0.46 W) or + 12 °C (R10 1.5 kΩ, 0.14 W) |

The two-part network was set up as in the set-up procedure: Rb picked from the E24 list so the trimmer sits nearest mid-travel.

| ![Idle current against heatsink temperature](img/stage4-round1/06_thermal_bias.png) | ![Choosing the thermal multiplication](img/stage4-round1/09_thermal_ratio.png) |
| --- | --- |

| Bias scheme (450 mA cold) | Heatsink 45 °C (25 °C room) | Heatsink 55 °C (35 °C room) |
| --- | --- | --- |
| Rev. 2.0: plain ×15.7 on MOSFET body, R10 470 Ω | 202 mA | 85 mA |
| ×4 + TL431, sensor on heatsink, R10 470 Ω (Rev. 0.3.5) | 760 mA | 773 mA |
| ×4 + TL431, sensor on heatsink, R10 1.5 kΩ | 644 mA | 661 mA |
| ×4 + TL431, sensor on MOSFET body, R10 1.5 kΩ | 602 mA | 618 mA |
| **×6.2 + TL431, sensor on MOSFET body, R10 1.5 kΩ** | **484 mA** | **457 mA** |

**Reasons and decisions.**

- **Rev. 2.0's plain multiplier** collapses from 450 to 85 mA in a 35 °C room: it compensates the whole 9.9 V bias, about four times what the MOSFETs need.
- **The Rev. 0.3.5 design (×4, sensor on the heatsink) is wrong.** It tracks the heatsink well (the curves are nearly flat), but it cannot see the junction's +16.8 °C rise above the heatsink or the drivers' self-heating, so the current settles at 600–770 mA.
- **Proposal.** BD139 back on the MOSFET body (the Rev. 2.0 position), multiplication n ≈ 6 (R1 ≈ 5.1 kΩ, TL431 Rb ≈ 7.5 kΩ, V_flat ≈ 5.8 V), and R10 raised to 1.5 kΩ. Result: 484 mA warm in a 25 °C room, 457 mA in a 35 °C room, inside 450 mA ± 10 %. The Rb select-on-test list must extend upward (8.2, 9.1, 10 kΩ) to leave the trimmer room at n ≈ 6.
- **TL431 confirmed.** The behavioural TL431 regulated 5.85 / 7.41 / 10.08 V for Rb = 7.5 / 5.1 / 3.3 kΩ, matching the datasheet formula. The simulated bias the output stage needs is 9.86 V (datasheet estimate: 10.6 V); with option A and ×4 the set-up procedure chose Rb = 5.1 kΩ with the trimmer at about 147 Ω of 200 Ω.
- **R10 = 1.5 kΩ.** It cuts each driver's standing dissipation from 0.46 W to 0.14 W and removes about 115 mA of drift. The simulated standing current at 470 Ω is 18.7 mA, matching the prototype (18.9 mA), not the "≈ 12 mA" in Rev. 2.0.

## 7. DC handling: coupling capacitors or a DC servo

**Method.** The options follow Rod Elliott's DC servo article (https://sound-au.com/articles/dc-servo.htm): its recommended non-inverting integrator (2.2 MΩ / 100 nF, ≈ 0.72 Hz) injected at the feedback node, with the injection resistor at 10 × Rf so the servo output stays within about ±5 V, and the coupling-capacitor alternative the article treats as equally valid. The input pair was given a 2 mV offset and the servo op-amp 3 mV, typical of real parts. Feedback option A.

| ![Low-frequency gain and phase](img/stage4-round1/07_servo_lf.png) | ![Output after a 20 mV DC step](img/stage4-round1/08_servo_step.png) |
| --- | --- |

| Option | Output offset | −3 dB | Gain at 1 Hz | Phase at 20 Hz | Recovery after a DC step |
| --- | --- | --- | --- | --- | --- |
| Capacitors, Rin 22 kΩ + Cin 10 µF, Ci 2 200 µF | **91.0 mV** ✗ | 1.06 Hz | −3.27 dB | 3.8° | ≈ 1 s |
| Capacitors, Rin 2.2 kΩ + Cin 100 µF, Ci 2 200 µF | 4.1 mV ✓ | 1.06 Hz | −3.21 dB | 3.7° | ≈ 1 s |
| ESP non-inverting servo, injection 22 kΩ | 3.0 mV ✓ | 0.075 Hz | −0.02 dB | 0.2° | ≈ 10 s |
| Rev. 2.0 servo as written (inverting integrator, 66.7 kΩ) | **518.7 mV** ✗ | — | — | — | Latched |

**Reasons and decisions.**

- **Rev. 2.0's servo has a polarity error.** `Amplifier.md` §4 describes an inverting integrator injected into the amplifier's inverting input. That is positive feedback at DC: the integrator latches at −13.5 V and the output sits at +519 mV. If a servo is used, it must be non-inverting, as the article states.
- **Capacitors need Rin ≈ Rf.** With capacitors the DC gain is 1, so the input pair's base current (≈ 5.7 µA) flowing through Rin appears at the output. Rin = 22 kΩ gives 91 mV, failing REQ-08 (±5 mV); Rin = 2.2 kΩ = Rf gives 4.1 mV. That forces Cin ≈ 100 µF for a 0.7 Hz corner, a non-polar electrolytic, acceptable per the article because only millivolts of AC appear across it. This is also why the v2 prototype used a 3.3 kΩ input resistor, equal to its Rf.
- **The servo wins on low-frequency phase and offset** (0.2° against 3.7° at 20 Hz; 3 mV) but needs about 10 s to settle after a DC disturbance, against about 1 s for the capacitors. The article recommends a muting relay for this, which links to the protection redesign (DEC-26).
- **Neither option removes a DC step at the input.** Both pass about 400 mV at the output for a 20 mV step. The front end still needs its own DC budget (the volume-pot finding from the Stage 4 review).
- **Feedback option and DC handling are linked.** With capacitors, option A needs Ci = 2 200 µF and option B 4 700 µF; with the servo, A needs a 22 kΩ injection resistor and B 10 kΩ.

## 8. Model limits and round 2

**What these results rest on.**

- Prototype device models (BC546A/BC556A, BD139, MJE15032/33) from the Qucs-S schematic, with Rb = 10 Ω added to the BC546A/BC556A so noise includes a base resistance.
- Vishay VDMOS models with the temperature drift corrected to the datasheet curves.
- Behavioural TL431 (2.50 V, ≈ 0.3 Ω dynamic impedance) and servo op-amp (100 dB, GBW 30 MHz, ±13.5 V output).
- Fixed temperatures per part, not a thermal network.
- A perfectly matched input pair except for the offset added on purpose; the 470 Ω mirror resistors were included in every run but not compared with 0 Ω.

**Round 2, with the final parts' models.**

1. Replace BC556A/BC546A with DMMT5401/DMMT5551, and model the cascodes as 2N5551/2N5401.
2. Run both driver pairs with real models (TTC004B/TTA004B and MJE15032/33) for slew rate and 20 kHz distortion.
3. Use vendor TL431 and TL071/OPA134 models; check the TL431's stability in the bias network.
4. Repeat the stability, distortion and thermal sweeps at R_E = 100 and 220 Ω; try two-pole compensation if 20 kHz distortion still fails.
5. Settle the bias network at n ≈ 6 with the extended Rb list and re-check the TL431's operating window.
