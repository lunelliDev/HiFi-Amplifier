# Hi-Fi Stereo Amplifier — Stage 4 Simulation Report, Round 2

Nov 8, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. This is Rev. 0.1, the first issue.

## 0. Scope

Round 2 repeats the Stage 4 studies of the *Stage 4 Simulation Report, Round 1* with manufacturer models of the final parts and adds the sweeps asked for in its review. Simulation results are design evidence, not verification; nothing here has been built or measured.

| Item | Round 1 | Round 2 |
| --- | --- | --- |
| Input pair / mirror | BC556A / BC546A | MMDT5401 / MMDT5551 duals (Diodes Inc. models); matched and mismatched |
| VAS, VAS cascode, VAS current source and its cascode | BC546A / BC556A | 2N5551 / 2N5401 (Central Semiconductor models) |
| Tail current source | BC556A | 2N5401 (assumption: not named in Rev. 2.0); cascoded version tested |
| Bias-string diodes | 1N4148 (prototype) | 1N4148W (Diodes Inc.) |
| Drivers | MJE15032/33 | TTC004B/TTA004B (Toshiba) and MJE15032/33 (onsemi; same parameters as round 1) |
| TL431 | Behavioural | TI macromodel (`tl431.mod`), heated with the chassis air |
| Servo op-amp | Behavioural, Aol 100 dB, GBW 30 MHz | Behavioural, set to the OPA134, TL071H or OPA141 data measured from TI's models (§2) |
| Bias network | ×4, sensor on heatsink, R10 470 Ω | ×6, sensor on the MOSFET body, R10 1.5 kΩ, Rb list 3.3–10 kΩ including 6.8 kΩ |
| DC handling in the main runs | DC-coupled (Ri to ground) | ESP servo on (OPA134), so the output sits at ≈ 0.5 mV |
| Input / feedback | Rin 22 kΩ; Rf 2.2 kΩ / Ri 115 Ω or Rf 1 kΩ / Ri 52.3 Ω | Four options (table below) |
| New sweeps | — | Mirror resistor R_M, dual mismatch, tail cascode, Clead fixed at 1 and 10 pF, Miller Cc and Rz, two-pole compensation, supply rejection |

**Baseline.** Every study is a one-factor sweep around: TTC004B/TTA004B drivers, R_E 220 Ω, R_M 470 Ω, Miller Cc 47 pF + Rz 330 Ω, input/feedback option F33, ESP servo with OPA134, matched duals, 450 mA idle trimmed with every part at 25 °C.

**Input and feedback options** (gain ×20 in all; Clead keeps Rf · Clead = 3.3 ns as in round 1; servo injection resistor 10 × Rf):

| Key | Rin | Rf / Ri | Clead | Coupling capacitors Cin / Ci |
| --- | --- | --- | --- | --- |
| F33 | 3.3 kΩ (HW-PA-004) | 3.3 kΩ / 174 Ω | 1.0 pF | 68 µF / 1 500 µF |
| F22 | 22 kΩ | 22 kΩ / 1.15 kΩ | 0.15 pF | 10 µF / 220 µF |
| A33 | 3.3 kΩ | 2.2 kΩ / 115 Ω (round-1 option A) | 1.5 pF | 68 µF / 2 200 µF |
| A22 | 22 kΩ | 2.2 kΩ / 115 Ω (round 1 as run) | 1.5 pF | 10 µF / 2 200 µF |

F33 and F22 set Rin = Rf so the two input bases see the same DC resistance. Round-1 option B (1 kΩ) is not repeated: with Rin = Rf it would force a 1 kΩ input.

**Reproducing.** `simulations/model_check/check_models.py` checks the models against the datasheets (`out/model_check.json`). `simulations/stage4/run_round2.py` runs every study and writes `out/round2/summary.json`; every Stage 4 number in this report comes from that file. The round-1 script still reproduces round 1 exactly with the new model library.

## 1. Summary

| Topic | Result | Status | Meaning for the design |
| --- | --- | --- | --- |
| Models | Every BJT, op-amp and the TI TL431 checked against its datasheet | Confirmed | MJE15032 model slightly pessimistic; TL431 model has no dynamics and 100× too low Z_KA (§2) |
| 20 kHz THD, Miller compensation | 0.016–0.069 % across every Miller variant | **Fails** | HW-DIST-002 (0.01 %) not met by any Cc, Rz, R_E, R_M, Clead, driver or feedback choice |
| 20 kHz THD, two-pole compensation | 0.0066 % (RTP 2.2 kΩ), 0.0032 % (RTP 1 kΩ) | **Meets** | Only fix found; RTP 2.2 kΩ keeps a 55° phase margin |
| 1 kHz THD | 0.0016 % Miller, 0.00016 % two-pole | Meets | REQ-07 (0.005 %) met by all |
| Phase margin | 82° baseline; 55° two-pole RTP 2.2 kΩ; 65° MJE + R_E 100 Ω | Confirmed | Two-pole phase stays above −166° below crossover: not conditionally stable |
| Slew rate, square wave | TTC +32/−47 V/µs; MJE +21/−44 V/µs with 18 % overshoot | Confirmed | TTC004B/TTA004B preferred |
| Noise | 10.3 µV(A) baseline; 8.0 with R_E 100 Ω; 16.9 with R_M 0 | Meets | Inside 30 µV(A); R_M 470 Ω is quietest of the valid values |
| Mirror resistor R_M | 0–470 Ω: no stability or THD change; 1 kΩ saturates the mirror | Confirmed | 470 Ω; ≤ ≈ 500 Ω with this VAS |
| Dual mismatch (2 mV, 10 %) | No effect on loop, THD or noise; +3 to +15 mV offset with capacitors | Confirmed | Matters only for capacitor coupling |
| Tail cascode | No change in rejection, noise, loop or THD | Not needed | Drop it |
| −V_PA rejection | −30 dB at 20 kHz, −17 dB at 100 kHz | **Open** | The small-signal supply RC filter (HW-PA-001) is not in the model yet (§7) |
| Idle current, ×6 on MOSFET body, R10 1.5 kΩ | TTC 457/426 mA, MJE 484/457 mA (25/35 °C room) | Meets | HW-THM-006 (405–495 mA) met with vendor models; Rev. 0.3.5 design gives 662–771 mA |
| Output offset, capacitor coupling | 7.2–163 mV | **Fails** | REQ-08 (±5 mV) failed by every capacitor variant, even with Rin = Rf |
| Output offset, ESP servo | 0.5 mV (OPA134), ≤ 4.0 mV at TL071H maximum Vos | Meets | Servo required |

## 2. Models

**Library.** Manufacturer models are in `simulations/models/`, included from `all.lib`. The MMDT and Toshiba files wrap each transistor in a subcircuit; their parameters are copied unchanged into plain models (`bjt_vendor.lib`) so each transistor can have its own temperature. TI's op-amp models need ngspice's PSpice compatibility mode, which is now set for every run.

**Transistors** (simulated at the datasheet test conditions):

| Model | hFE (limits) | fT (limit) | Cob at 10 V (limit) | Verdict |
| --- | --- | --- | --- | --- |
| MMDT5551 | 107 / 108 / 37 at 1 / 10 / 50 mA (≥ 80, 100–300, ≥ 30) | 175 MHz (100–300) | 2.2 pF (≤ 6) | ✓ |
| MMDT5401 | 123 / 126 / 127 (≥ 50, 60–240, ≥ 50) | 159 MHz (100–300) | 3.7 pF (≤ 6) | ✓ |
| 2N5551 | 156 / 168 / 119 (≥ 80, 80–250, ≥ 30) | 266 MHz (≥ 100) | 3.7 pF (≤ 6) | ✓ |
| 2N5401 | 134 / 182 / 173 (≥ 30, 60–240, ≥ 50) | 217 MHz (100–400) | 3.1 pF (≤ 6) | ✓ |
| TTC004B | 181 / 159 at 1 / 100 mA (≥ 80, 140–280) | 100 MHz (100 typ) | 12.0 pF (12 typ) | ✓ |
| TTA004B | 257 / 257 (≥ 80, 140–280) | 99 MHz (100 typ) | 17.0 pF (17 typ) | ✓ |
| MJE15032 | 67 / 62 at 0.5 / 1 A (≥ 70, ≥ 50) | 29.6 MHz (≥ 30) | 92.5 pF | Slightly pessimistic |
| MJE15033 | 89 / 68 (≥ 70, ≥ 50) | 30.1 MHz (≥ 30) | 92.5 pF | ✓ |
| BD139 | 189 / 178 / 141 at 5 / 150 / 500 mA (≥ 25, 40–250, ≥ 25) | — (no transit time in the model) | 15.0 pF | ✓ for DC use |

The MMDT datasheets have no matching specification (the DMMT parts carry it). "Mismatched" in this report means the second half of each dual has V_BE 2 mV lower (emitter area 1.081) and hFE 10 % higher (assumed values).

**Op-amps** (TI models; follower or open-loop benches; SR measured at G = +1, 20–80 %):

| Model | Vos | Ib | Iq | Open-loop unity gain | e_n at 1 kHz | Datasheet (typ) |
| --- | --- | --- | --- | --- | --- | --- |
| OPA1612 | 0.10 mV | 60 nA | 3.60 mA | 57.7 MHz | 1.25 nV/√Hz | 60 nA, 3.6 mA, GBW 40 MHz, 1.1 nV/√Hz |
| OPA141 | 1.00 mV | 2 pA | 1.80 mA | 9.9 MHz | 6.46 nV/√Hz | 2 pA, 1.8 mA, 10 MHz, 6.5 nV/√Hz |
| TL071H | −2.38 mV | 1 pA | 0.94 mA | 6.1 MHz | 37.4 nV/√Hz | 1 pA, 0.96 mA, 5.25 MHz, 37 nV/√Hz |
| OPA134 | 0.50 mV | 5 pA | 4.00 mA | 7.8 MHz | 8.4 nV/√Hz | Datasheet not in `docs/datasheets/` |

Inside the power amplifier the TI op-amp models stop ngspice from finding the operating point, so the servo uses the behavioural op-amp set to each part's measured Vos, Ib, Aol and GBW, plus a resistor whose thermal noise equals its 1 kHz voltage noise. The round-1 report (Rev. 0.1) gives the behavioural op-amp's GBW as 3 MHz; the circuit actually had 30 MHz. No round-1 result depends on it.

**TL431** (TI 1992 macromodel against the TLA431 datasheet, the current TI part):

| Parameter | Model | TLA431 typ / max | Comment |
| --- | --- | --- | --- |
| Vref | 2.494 V | 2.495 V (2.470–2.520) | ✓ |
| Reference input current | 2.08 µA | 2 / 4 µA | ✓ |
| ΔVref / ΔV_KA | −1.41 mV/V | −1.4 / −2.7 mV/V | ✓ (behavioural model: ≈ 0) |
| Vref drift 0–70 °C | 3.6 mV | 5 / 13 mV | ✓ |
| Dynamic impedance | 0.002 Ω | 0.2 / 0.5 Ω | 100× too low |
| Minimum cathode current | 3 µA | 0.15 / 0.2 mA | Too low; harmless at the ≈ 6 mA used |
| Frequency response | None | — | Stability cannot be simulated; the TLA431 datasheet states it is stable with any capacitive load |

## 3. Loop stability and compensation

**Method.** As round 1 (voltage injection between the output and Rf). With the servo on, its own loop (output → servo → inverting input) is not broken by the injection source, so below about 3 kHz the measured curve includes it. Margins are read from the crossover down; the phase below 3 kHz is not used.

![Loop gain: drivers, R_E, R_M, tail cascode, input/feedback](img/stage4-round2/01_loop_main.png)

| Variant | Unity gain | Phase margin | Gain margin | Loop gain at 20 kHz |
| --- | --- | --- | --- | --- |
| Baseline (TTC, R_E 220 Ω) | 0.62 MHz | 82° | 31 dB | 30.0 dB |
| TTC, R_E 100 Ω | 1.19 MHz | 75° | 25 dB | 35.8 dB |
| MJE, R_E 220 Ω | 0.62 MHz | 78° | 24 dB | 29.9 dB |
| MJE, R_E 100 Ω | 1.20 MHz | 65° | 17 dB | 35.7 dB |
| R_M 0 / 100 / 220 Ω | 0.62 MHz | 83–84° | 32–33 dB | 30.0 dB |
| Mismatched duals | 0.62 MHz | 82° | 31 dB | 30.0 dB |
| Tail cascode | 0.62 MHz | 82° | 31 dB | 30.0 dB |
| F22 / A33 / A22 | 0.61–0.62 MHz | 80–83° | 27–32 dB | 29.9–30.0 dB |

![Loop gain: Miller C/R sweep and two-pole](img/stage4-round2/01_loop_comp.png)

| Compensation | Unity gain | Phase margin | Gain margin | Loop gain at 20 kHz |
| --- | --- | --- | --- | --- |
| Miller Cc 22 / 33 / 47 / 68 / 100 pF (Rz 330 Ω) | 1.29 / 0.88 / 0.62 / 0.43 / 0.29 MHz | 71 / 78 / 82 / 85 / 88° | 20 / 26 / 31 / 36 / 38 dB | 36.6 / 33.1 / 30.0 / 26.8 / 23.5 dB |
| Miller Rz 0 / 100 / 330 / 680 Ω (Cc 47 pF) | 0.62 MHz | 79 / 80 / 82 / 86° | 23 / 26 / 31 / 28 dB | 30.0 dB |
| Two-pole, RTP 1 / 2.2 / 4.7 / 10 kΩ | 0.78 / 0.65 / 0.60 / 0.59 MHz | 38 / 55 / 67 / 75° | 30 / 31 / 32 / 32 dB | 59.5 / 54.0 / 47.9 / 41.7 dB |

Two-pole network: VAS input – 100 pF – junction – 100 pF – Rz 330 Ω – VAS output, with RTP from the junction to ground (50 pF at high frequency, like the 47 pF Miller capacitor).

![Loop gain: lead capacitor](img/stage4-round2/01_loop_clead.png)

| Clead | F33 (Rf 3.3 kΩ) | F22 (Rf 22 kΩ) | A33 (Rf 2.2 kΩ) |
| --- | --- | --- | --- |
| Rf · Clead = 3.3 ns | 1.0 pF: 82°, 31 dB | 0.15 pF: 80°, 27 dB | 1.5 pF: 83°, 32 dB |
| 1 pF | (same as above) | 84°, 33 dB | 82°, 31 dB |
| 10 pF | 89°, 31 dB | 124°, **18 dB**, unity gain 1.04 MHz | 86°, 33 dB |

**Reasons and decisions.**

- **Two-pole compensation is unconditionally stable here.** Between 3 kHz and crossover its phase stays at −166° or above (it never crosses −180°), so the extra loop gain does not make the amplifier conditionally stable. RTP 1 kΩ leaves only 38° and is rejected; RTP 2.2 kΩ (55°) and 4.7 kΩ (67°) are usable.
- **MJE drivers with R_E 100 Ω** have the smallest Miller margins (65°, 17 dB): their larger capacitance adds phase at the higher crossover.
- **Clead** hardly matters at about 1 pF. 10 pF adds phase margin where there is already plenty; with Rf 22 kΩ it pushes the crossover to 1 MHz and cuts the gain margin to 18 dB.
- **Rz** (RHP-zero nulling) adds 3–4° and 8 dB of gain margin over Rz = 0; keep 330 Ω.

**Closed-loop response.** 25.93 dB at 1 kHz (F33), −0.04 dB at 20 kHz, −3 dB at 191 kHz, no peaking in any variant. Two-pole RTP 2.2 kΩ: −3 dB at 289 kHz. Cc 100 pF: 159 kHz. F22 with Clead 10 pF: 166 kHz. The low corner is 0.072 Hz (servo).

![Closed-loop response](img/stage4-round2/02_closed_loop.png)

## 4. Distortion

**Method.** As round 1 (9 cycles, 3 discarded, 4 096 points per cycle, harmonics 2–10, reltol 1e-6), plus an oscillation check: the RMS of every non-harmonic component above 100 kHz is at most 8 × 10⁻⁸ of the fundamental in all 86 runs. Eight 20 W / 4 Ω runs hit ngspice's "timestep too small" and were re-run with relaxed tolerances (abstol 1e-10, chgtol 1e-14, itl4 1000); they are marked in the data. THD here is H2–H10, which at 20 kHz includes more harmonics than the 80 kHz bandwidth of HW-DIST-002, so it is the stricter figure.

![THD of every variant](img/stage4-round2/04_thd.png)

| Variant | 1 kHz, 10 W / 8 Ω | 20 kHz, 10 W / 8 Ω | 1 kHz, 20 W / 4 Ω | 1 kHz, 1 W / 8 Ω |
| --- | --- | --- | --- | --- |
| Baseline (TTC, R_E 220 Ω) | 0.0016 % | **0.0335 %** | 0.0032 % | 0.0001 % |
| TTC, R_E 100 Ω | 0.0009 % | **0.0173 %** | 0.0017 % | 0.0001 % |
| MJE, R_E 220 / 100 Ω | 0.0017 / 0.0009 % | **0.0354 / 0.0182 %** | 0.0034 / 0.0017 % | 0.0001 % |
| Mismatched duals | 0.0016 % | 0.0335 % | 0.0032 % | 0.0001 % |
| Miller Cc 22 / 33 / 68 / 100 pF | 0.0008 / 0.0012 / 0.0024 / 0.0035 % | **0.016 / 0.024 / 0.048 / 0.069 %** | — | — |
| R_M, Rz, Clead, tail cascode, F22 / A33 / A22 | 0.0016–0.0017 % | 0.033–0.035 % | — | — |
| Two-pole RTP 1 kΩ | 0.00016 % | 0.0032 % ✓ | 0.0002 % | 0.00003 % |
| **Two-pole RTP 2.2 kΩ** | **0.00016 %** | **0.0066 %** ✓ | **0.0002 %** | **0.00003 %** |
| Two-pole RTP 4.7 / 10 kΩ | 0.00014 / 0.00012 % | 0.013 / 0.023 % | 0.0002 % | 0.00003 % |
| Limit | 0.005 % (REQ-07) | 0.01 % (HW-DIST-002) | 0.01 % (HW-DIST-003) | 0.005 % (HW-DIST-001) |

![20 kHz THD against loop gain at 20 kHz](img/stage4-round2/09_thd_vs_loopgain.png)

**Reasons and decisions.**

- **The 20 kHz distortion is set by the loop gain at 20 kHz**, as round 1 suspected: it is mostly third harmonic (H3 ≈ 3 × H2), and every variant, Miller or two-pole, falls on one line in the figure above. Nothing that leaves the loop gain unchanged (mirror resistors, matching, tail cascode, Clead, Rz, feedback impedance) moves it.
- **No Miller setting reaches 0.01 %.** The best, Cc 22 pF or R_E 100 Ω, give about 36 dB at 20 kHz and 0.016–0.017 %, already with lower margins and, for Cc 22 pF, 16 % square-wave overshoot without the input low-pass.
- **Two-pole compensation reaches it** by raising the loop gain at 20 kHz to 48–60 dB. RTP 2.2 kΩ gives 0.0066 % with a 55° margin; 4.7 kΩ (0.013 %) misses.
- **TTC and MJE drivers** give the same distortion (within 6 %); the drivers do not decide it.

## 5. Square wave and slew rate

These runs are DC-coupled, as in round 1: with the servo on, ngspice solves the operating point at the pulse's −0.7 V start value, and the saturated servo shifts the square wave by about 1.5 V. The servo plays no part on a microsecond edge.

![Square-wave response](img/stage4-round2/03_slew.png)

| Variant | Input low-pass off | Input low-pass on |
| --- | --- | --- |
| TTC drivers | +32 / −47 V/µs, 2 % overshoot | +23 / −25 V/µs, 0 % |
| MJE drivers | +21 / −44 V/µs, **18 %** overshoot | +20 / −28 V/µs, 0 % |
| Miller Cc 22 / 33 pF | +64 / −104, +46 / −70 V/µs; 16 / 8 % | +32 / −37, +27 / −30 V/µs; 0 % |
| Miller Cc 68 / 100 pF | +23 / −29, +16 / −19 V/µs | +19 / −21, +15 / −16 V/µs |
| Two-pole RTP 2.2 kΩ | +42 / −60 V/µs, **23 %** | +31 / −32 V/µs, **0 %** |
| Two-pole RTP 4.7 kΩ | +37 / −49 V/µs, 22 % | +27 / −28 V/µs, 2 % |
| Clead 10 pF (F33 / F22 / A33) | +32 / −47 to −45 V/µs | +22 / −23, +18 / −18, +23 / −24 V/µs |

**Reasons and decisions.**

- **TTC004B/TTA004B is the better driver pair.** With the MJE pair the rising edge is a third slower (21 against 32 V/µs) and overshoots 18 %; their 92 pF base–collector capacitance (TTC 12 pF) loads the VAS current source.
- **Two-pole compensation overshoots on an unfiltered square wave** (22–23 %), a known trait. The input low-pass the design already uses removes it (0 % at RTP 2.2 kΩ), and the filtered edge is faster than with Miller (+31 / −32 against +23 / −25 V/µs).
- The falling edge follows 2 mA / Cc (Cc 100 pF: 19 V/µs against 20 predicted).

## 6. Noise

![Output noise](img/stage4-round2/05_noise.png)

| Variant | A-weighted | Unweighted | Input-referred at 1 kHz |
| --- | --- | --- | --- |
| Baseline | 10.3 µV(A) | 13.1 µV | 4.64 nV/√Hz |
| R_E 100 Ω | 8.0 µV(A) | 10.2 µV | 3.61 nV/√Hz |
| R_M 0 / 100 / 220 / 470 Ω | 16.9 / 12.6 / 11.2 / 10.3 µV(A) | 21.3 / 15.9 / 14.2 / 13.1 µV | 7.57 / 5.66 / 5.04 / 4.64 nV/√Hz |
| F22 / A33 / A22 | 14.4 / 10.2 / 10.2 µV(A) | 18.2 / 12.9 / 12.9 µV | 6.41 / 4.53 / 4.53 nV/√Hz |
| Two-pole (any RTP), tail cascode, servo TL071H or OPA141, capacitor coupling | 10.3–10.4 µV(A) | 13.0–13.1 µV | 4.62–4.65 nV/√Hz |

All variants are inside the 30 µV(A) allowance for the output buffer and Stage 4 (HW-SYS-003). The mirror resistors matter: without them the mirror's own current noise reaches the VAS undiluted and the noise rises from 10.3 to 16.9 µV(A). F22's 22 kΩ / 1.15 kΩ network adds its thermal noise (14.4 µV(A)).

## 7. Supply rejection and the tail cascode

![Supply rejection](img/stage4-round2/06_psrr.png)

| Rail → speaker | 100 Hz | 1 kHz | 10 kHz | 20 kHz | 100 kHz |
| --- | --- | --- | --- | --- | --- |
| +V_PA, plain tail | −62.9 dB | −62.9 dB | −63.0 dB | −63.3 dB | −58.7 dB |
| +V_PA, cascoded tail | −62.6 dB | −62.6 dB | −62.7 dB | −62.9 dB | −58.7 dB |
| −V_PA, plain tail | −75.3 dB | −56.2 dB | −36.3 dB | −30.2 dB | −16.6 dB |
| −V_PA, cascoded tail | −75.3 dB | −56.2 dB | −36.2 dB | −30.2 dB | −16.5 dB |

**Reasons and decisions.**

- **The tail cascode changes nothing measurable** (within 0.4 dB here; loop, THD and noise also unchanged). The +V_PA path is already set elsewhere, and the −V_PA path runs through the mirror, VAS and Miller capacitor, which are referenced to −V_PA. It is dropped.
- **−V_PA rejection falls 20 dB per decade** to −30 dB at 20 kHz: ripple on −V_PA couples through the compensation capacitor. With a switching supply this matters. These runs do **not** include the 22 Ω + 100 µF RC filter on the small-signal stages kept from Rev. 2.0 (HW-PA-001), which alone adds about 49 dB at 20 kHz (first order, corner 72 Hz; hand estimate). Round 3 adds it to the model before any conclusion.

## 8. Idle current and the bias network

**Method.** As round 1 (450 mA trimmed cold, then the heatsink, MOSFET body, junctions, chassis air and drivers warmed together). The TI TL431 model now runs at the chassis-air temperature, so its own drift is included.

![Idle current against heatsink temperature](img/stage4-round2/07_thermal.png)

| Bias scheme | Rb, trimmer | Heatsink 45 °C (25 °C room) | Heatsink 55 °C (35 °C room) |
| --- | --- | --- | --- |
| TTC, ×6.0 on MOSFET body, R10 1.5 kΩ | 6.8 kΩ, 115 Ω of 200 | 457 mA ✓ | 426 mA ✓ |
| MJE, ×6.2 on MOSFET body, R10 1.5 kΩ | 7.5 kΩ, 72 Ω | 484 mA ✓ | 457 mA ✓ |
| TTC, Rev. 0.3.5 (×4 on heatsink, R10 470 Ω) | 5.1 kΩ | 665 mA ✗ | 662 mA ✗ |
| MJE, Rev. 0.3.5 | 5.1 kΩ | 760 mA ✗ | 771 mA ✗ |

Multiplication sweep (sensor on the MOSFET body, R10 1.5 kΩ):

| R1 | TTC: n, Rb, trimmer, 45 / 55 °C | MJE: n, Rb, trimmer, 45 / 55 °C |
| --- | --- | --- |
| 4.3 kΩ | 5.44, 6.2 kΩ, 58 Ω: 483 / 460 mA | 5.10, 6.2 kΩ, 140 Ω: 535 / 526 mA |
| 5.1 kΩ | 5.98, 6.8 kΩ, 115 Ω: 457 / 426 mA | 6.19, 7.5 kΩ, 72 Ω: 484 / 457 mA |
| 5.6 kΩ | 6.51, 7.5 kΩ, 107 Ω: 433 / 393 mA | 6.63, 8.2 kΩ, 85 Ω: 464 / 429 mA |
| 6.2 kΩ | 6.94, 8.2 kΩ, 134 Ω: 413 / 367 mA | 7.09, 9.1 kΩ, 109 Ω: 442 / 401 mA |
| 6.8 kΩ | 7.80, 10 kΩ, 90 Ω: 376 / 318 mA | 7.46, 10 kΩ, 143 Ω: 425 / 378 mA |

**Reasons and decisions.**

- **Round 1's proposal holds with the vendor models.** R1 5.1 kΩ (n ≈ 6), BD139 on the MOSFET body and R10 1.5 kΩ stay inside 450 mA ± 10 % with both driver pairs; for TTC, R1 4.3 kΩ (n ≈ 5.4) is centred slightly better (483 / 460 mA).
- **6.8 kΩ was missing from the Rb list.** Round 1's list skipped this E24 value; without it the TTC pair at n ≈ 6 put the trimmer at 14 Ω of its 200 Ω travel. The list is now 3.3–10 kΩ with every E24 value.

## 9. DC handling: coupling capacitors or servo

**Method.** As round 1, with the four input options, matched and mismatched duals, and the servo op-amp at its model offset and at its datasheet maximum.

| Option | F33 | F22 | A33 | A22 |
| --- | --- | --- | --- | --- |
| Capacitors, matched | **7.2 mV** | **10.0 mV** | **15.6 mV** | **161 mV** |
| Capacitors, mismatched | **10.4 mV** | **24.9 mV** | **18.1 mV** | **163 mV** |
| Servo OPA134 (model Vos 0.50 mV) | 0.50 mV | 0.50 mV | 0.50 mV | 0.50 mV |
| Servo TL071H, model / datasheet maximum | −2.38 / 4.00 mV | same | same | same |
| Servo OPA141, model / datasheet maximum | 1.00 / 3.50 mV | same | same | same |
| Limit (REQ-08) | ±5 mV | | | |

Capacitor coupling, F33, against R_M: matched 7.7 / 7.3 / 7.3 / 7.2 mV and mismatched −8.5 / 7.4 / 9.4 / 10.4 mV for R_M 0 / 100 / 220 / 470 Ω.

![Low-frequency response](img/stage4-round2/08_dc_lf.png)

| | −3 dB | Gain at 1 Hz | Phase at 20 Hz | Output after a 20 mV input step |
| --- | --- | --- | --- | --- |
| Capacitors (F33 or F22) | 1.06 Hz | −3.1 / −3.3 dB | 3.7–3.8° | ≈ 392–400 mV peak |
| ESP servo (F33 or F22) | 0.075 Hz | −0.02 dB | 0.2° | ≈ 395–403 mV peak |

**Reasons and decisions.**

- **Capacitor coupling fails REQ-08 in every variant**, even with Rin = Rf and matched duals. With capacitors the DC gain is 1, so every input-stage imbalance reaches the output: by hand estimate, the 220 Ω input stopper adds about 1.7 mV (≈ 7.9 µA base current × 220 Ω: it unbalances the two input resistances), and the VAS base current (≈ 6.5 mA / hFE 168 ≈ 39 µA, taken from one side of the mirror) adds several more.
- **With the servo, the output offset is the servo op-amp's own offset**, independent of the input option, the matching and R_M. All three op-amps meet ±5 mV even at their datasheet maximum (TL071H 4.0 mV, OPA141 3.5 mV); the OPA134 maximum is unknown until its datasheet is added.
- **The servo is required** unless the input stage is changed (for example a buffered VAS to cut its base current). The rest of the round-1 conclusions stand: the servo has the better low-frequency phase, and neither option removes a DC step at the input.

## 10. Proposed decisions

These are recommendations from this round for the hardware documents; none is applied yet.

| Item | Proposal | Evidence |
| --- | --- | --- |
| Compensation | Two-pole: 100 pF + 100 pF, RTP 2.2 kΩ, Rz 330 Ω | Only option meeting HW-DIST-002; 55° margin; filtered square wave 0 % overshoot (§3–5) |
| Input-pair degeneration R_E | 220 Ω (100 Ω if margin allows with two-pole; not yet simulated together) | §3, §4, §6 |
| Mirror resistors R_M | 470 Ω (≤ ≈ 500 Ω with this VAS) | Lowest noise; no stability or THD cost (§3, §6) |
| Tail current source | Plain 2N5401, no cascode | No measurable benefit (§7) |
| Input / feedback | F33: Rin = Rf = 3.3 kΩ, Ri 174 Ω, Clead ≈ 1 pF | HW-PA-004; lowest-noise valid option with Rin = Rf (§6) |
| Drivers | TTC004B/TTA004B | Faster rising edge, no overshoot, better margins (§3, §5) |
| Bias network | BD139 on the MOSFET body, R1 4.3–5.1 kΩ (n ≈ 5.4–6), R10 1.5 kΩ, Rb 3.3–10 kΩ E24 | §8 |
| DC handling | ESP non-inverting servo; OPA134, TL071H or OPA141 all meet REQ-08 | §9 |
| Shunt reference | TLA431 (stable with any capacitive load) in place of the generic TL431 | §2 |

## 11. Model limits and round 3

**What these results rest on.**

- Manufacturer models checked against their datasheets (§2); the MJE15032 model is slightly pessimistic, the BD139 model has no transit time, and the TL431 model has no dynamics and too low a dynamic impedance.
- Assumed dual mismatch (2 mV, 10 %); the DMMT datasheet gives the real matching.
- Behavioural servo op-amp parametrised from the TI models; the TI models themselves do not converge inside the amplifier.
- Fixed temperatures per part, not a thermal network; the 2N5401 tail source is an assumption.
- THD as H2–H10 of a noiseless simulation, not THD+N; IMD (HW-DIST-004/005) not simulated.

**Round 3.**

1. Add the small-signal supply RC filter (22 Ω + 100 µF, HW-PA-001) and repeat the −V_PA rejection.
2. Two-pole compensation with R_E 100 Ω and with the MJE drivers; clipping recovery with two-pole compensation.
3. SMPTE and CCIF IMD (HW-DIST-004/005) with the chosen compensation.
4. Repeat the dual mismatch with DMMT datasheet limits.
5. A TLA431 model, if TI provides one with dynamics, to check the bias network with a decoupling capacitor.
