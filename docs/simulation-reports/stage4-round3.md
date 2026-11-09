# Hi-Fi Stereo Amplifier — Stage 4 Simulation Report, Round 3

Nov 8, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. This is Rev. 0.1, the first issue.

## 0. Scope

Round 3 finishes the Stage 4 simulations. It answers the items that rounds 1 and 2 left open, so the designer can decide them:

1. **Compensation and input-pair degeneration** (DEC-27): Miller or two-pole compensation, R\_E = 100 or 220 Ω.
2. **The input low-pass filter** (220 Ω + 2.7 nF): every candidate is simulated with the filter **on and off**, driven by the real front-end output buffer, because the stages before Stage 4 and the filter can change the behaviour of the whole chain.
3. **The input resistor and the feedback network** (Rin, Rf, Ri, Clead): swept, with every value written out in full.
4. **The resistor between the driver emitters, R10**: swept from 470 Ω to 3.3 kΩ, showing what each value changes.
5. **Checks of the recommended design**: tolerances, capacitive loads, supply rejection, response and distortion across the band, maximum swing, driver stress, idle current over the operating temperature range, DC offset.

**Nothing in this report is a decision.** Each section ends with *Reasons and recommendation*; the hardware documents stay at Rev. 0.5 until the designer decides. Simulation results are design evidence, not verification; nothing here has been built or measured.

### 0.1 What is fixed and what is swept

| Item | Value in this round | Status |
| --- | --- | --- |
| Drivers | TTC004B / TTA004B | Decided (DEC-28, Rev. 0.5) |
| Current mirror | DMMT5551 (MMDT5551 model), 470 Ω emitter resistors | Decided (CR-23) |
| Tail current source | Simple 2N5401, 2 mA | Decided (CR-23) |
| DC handling | ESP non-inverting servo, op-amp with the OPA141's data | Decided (DEC-29) |
| Input pair, VAS, cascodes, diodes | DMMT5401 (MMDT5401 model); 2N5551 / 2N5401; 1N4148W | As in round 2 |
| Bias network | BD139 on the MOSFET body, R1 4.3 kΩ, TI TL431 model, trimmed to 450 mA | Proposal from round 2 (checked in §10.7) |
| Supply | ±28 V; the input stage, mirror, VAS, current sources and diode strings fed through the Rev. 2.0 RC filter, 22 Ω + 100 µF per rail (HW-PA-001) | Rev. 2.0, now in the model |
| Source | The front end's output buffer: TI OPA1612 model on ±17 V, 47 Ω isolation resistor | New in the model |
| Compensation, R\_E | 8 candidates (§3) | **Swept** |
| Input filter | On / off | **Swept** |
| Rin, Rf, Ri, Clead | 10 combinations (§8) | **Swept**; reference Rin 3.3 kΩ · Rf 3.3 kΩ / Ri 174 Ω · Clead 1 pF while other items are compared |
| R10 | 470 Ω … 3.3 kΩ (§9) | **Swept**; reference 1.5 kΩ while other items are compared |

The candidates of §3–§7 use the reference values (Rin 3.3 kΩ · Rf 3.3 kΩ / Ri 174 Ω · Clead 1 pF, R10 1.5 kΩ, Thiele 10 Ω). The sweeps of §8 and §9 use the recommended compensation. §10 checks the complete recommended design (§11).

**Notation.** Rin: resistor from the Stage 4 input to ground (it sets the input impedance seen by the buffer). Rf: feedback resistor from the output to the inverting input. Ri: resistor from the inverting input to ground. Gain = 1 + Rf / Ri ≈ 20. Clead: capacitor across Rf. R\_E: emitter resistor of each input transistor. RTP: resistor from the junction of the two compensation capacitors to ground (two-pole compensation). R10: resistor between the two driver emitters.

**Reproducing.** `simulations/stage4/run_round3.py` (studies `loop closed square clip thd imd noise fbsweep r10 tol thiele psrr swing driver thermal dc band`); the recommended design is selected with environment variables (`R3_REC=t100_r2k2 R3_FB=1000,1000,52.3,3.3e-12 R3_R10=2200 R3_FILT=1`). Every number in this report comes from `out/round3/summary.json`.

## 1. Summary

| Item | Result | Recommendation (designer decides) |
| --- | --- | --- |
| Compensation and R\_E | Miller fails HW-DIST-002 (20 kHz THD) with both R\_E values, and fails SMPTE IMD with 220 Ω. Two-pole passes everything; with R\_E 100 Ω, RTP 2.2 kΩ it gives 0.0033 % at 20 kHz, 59° of phase margin and 42 V/µs | Two-pole, 100 pF + 100 pF, RTP 2.2 kΩ, Rz 330 Ω, **R\_E 100 Ω** |
| Input filter | Does not change the loop gain. Without it the square wave overshoots 19 % and the bandwidth reaches 900 kHz; with it there is no overshoot, 238 kHz bandwidth, and 1.3 µV(A) more noise | **Keep it** (220 Ω + 2.7 nF) |
| Rin, Rf | Rin changes nothing measurable; lower Rf lowers noise and slightly raises the margins; 22 kΩ costs 7° and 5 µV(A) | **Rin = Rf = 1 kΩ**, Ri 52.3 Ω (or 49.9 Ω), Clead 3.3 pF: changes HW-PA-004 (3.3 kΩ) |
| R10 | Stability, slew rate and 20 kHz THD do not change. Below 1.5 kΩ the idle current after a cold start falls under 405 mA (drivers too hot) | **2.2 kΩ** (≥ 1.5 kΩ acceptable) |
| Thiele resistor | 10 Ω barely damps a capacitive load (±425 mV ringing 100 µs later); 4.7 Ω cuts it 15× | **4.7 Ω** |
| Bias trim | Trimmed after 30 min at idle: 425 mA at a cold start, 442–468 mA from a 0 °C to a 35 °C room | **R1 4.3 kΩ, trim warm** |
| Recommended design, against the requirements | THD 0.00005 % (1 kHz) and 0.0032 % (20 kHz) at 10 W / 8 Ω; SMPTE 0.0004 %; CCIF 0.00001 %; noise 7.9 µV(A); −3 dB 0.07 Hz … 219 kHz; offset ≤ 3.5 mV; 28.4 W / 8 Ω at 1 % THD and 50.2 W / 4 Ω at 0.91 % THD | All Stage 4 limits met; 4 Ω headroom 4.0 dB at 0.91 % THD (§10.5) |

## 2. How to read the loop-gain plots

**What is plotted.** The loop gain T is what the feedback signal gains going once around the loop: through the amplifier, the feedback network and back to the input. It is measured by inserting a voltage source between the output and the feedback network (both the main feedback and the DC servo take their signal after that source, so the whole loop is opened at every frequency, from 0.01 Hz to 200 MHz).

**What decides stability.** The amplifier oscillates only if, at the frequency where |T| = 1 (0 dB, the *crossover*), the phase of T has reached −180°. Two numbers measure the distance from that point:

- **Phase margin (PM):** 180° plus the phase at crossover. Above ≈ 45° the amplifier is stable with a well-damped step response; 60° is a comfortable value.
- **Gain margin (GM):** how far |T| is below 0 dB where the phase crosses −180°, above crossover.

**What the curves show, from left to right** (Figure 1):

1. **Below ≈ 1 Hz**, the DC servo adds its own integrator: |T| rises toward DC and the phase goes toward −90°. This is what removes the output offset.
2. **From ≈ 1 Hz to a few hundred hertz**, the open-loop gain of the amplifier is flat (88 dB with Miller, 93 dB with two-pole compensation).
3. **Miller compensation** then rolls the gain off at 20 dB per decade with a phase near −90°, down to crossover at 0.6–1.2 MHz.
4. **Two-pole compensation** rolls off at 40 dB per decade between ≈ 3 kHz and ≈ 300 kHz, and its phase dips toward −166° around 30–70 kHz. **This dip is the "narrow phase margin before 100 kHz" visible in the plot.** It is not a stability margin: at those frequencies |T| is still 40–50 dB, far from 0 dB, so the −180° condition cannot be met there. Above ≈ 300 kHz the network returns to a single-pole slope and the phase recovers to ≈ −120°, so at crossover the margin is 47–65°.

**Conditional stability.** If the phase dropped *below* −180° in that region while |T| > 1, the amplifier would be stable only as long as its gain stayed high; a gain drop (clipping) could bring |T| down to 1 there and it would oscillate. In every two-pole candidate the phase stays at −166° or above (it never reaches −180°), so it is **unconditionally stable**. The clipping tests of §6 confirm it: no oscillation and fast recovery.

## 3. Compensation and input-pair degeneration

**Candidates.** Miller: one 47 pF capacitor with Rz 330 Ω between the VAS input and output (Rev. 2.0). Two-pole: the same position, two 100 pF capacitors in series with RTP from their junction to ground (50 pF at high frequency). Each with R\_E = 220 or 100 Ω.

![Loop gain of the candidates, 0.01 Hz to 200 MHz](img/stage4-round3/01_loop_candidates.png)

| Candidate | Crossover | Phase margin | Gain margin | Lowest phase below crossover (where; |T| there) | Loop gain at 20 kHz |
| --- | --- | --- | --- | --- | --- |
| Miller 47 pF, R\_E 220 Ω | 0.62 MHz | 82.3° | 30.9 dB | −97° (crossover) | 30.0 dB |
| Miller 47 pF, R\_E 100 Ω | 1.19 MHz | 75.2° | 25.3 dB | −104° (crossover) | 35.8 dB |
| Two-pole, RTP 1.5 kΩ, R\_E 220 Ω | 0.70 MHz | 46.7° | 30.8 dB | −167° (67 kHz; 36 dB) | 56.9 dB |
| Two-pole, RTP 2.2 kΩ, R\_E 220 Ω | 0.65 MHz | 54.6° | 31.6 dB | −166° (47 kHz; 39 dB) | 54.0 dB |
| Two-pole, RTP 3.3 kΩ, R\_E 220 Ω | 0.62 MHz | 62.1° | 31.5 dB | −166° (32 kHz; 43 dB) | 50.8 dB |
| Two-pole, RTP 1.5 kΩ, R\_E 100 Ω | 1.20 MHz | 52.9° | 25.2 dB | −167° (67 kHz; 42 dB) | 62.6 dB |
| **Two-pole, RTP 2.2 kΩ, R\_E 100 Ω** | **1.16 MHz** | **59.3°** | **25.0 dB** | **−166° (47 kHz; 45 dB)** | **59.8 dB** |
| Two-pole, RTP 3.3 kΩ, R\_E 100 Ω | 1.14 MHz | 64.6° | 25.9 dB | −166° (32 kHz; 49 dB) | 56.6 dB |

All values with the input filter on; with it off they change by less than 1° and 1 dB (§4).

![THD of the candidates, filter on and off](img/stage4-round3/04_thd.png)

| Candidate (filter on) | THD 1 kHz, 10 W / 8 Ω | THD 20 kHz, 10 W / 8 Ω | THD 1 kHz, 20 W / 4 Ω | THD 1 kHz, 1 W / 8 Ω | SMPTE IMD | CCIF IMD (1 kHz product) |
| --- | --- | --- | --- | --- | --- | --- |
| Miller, R\_E 220 Ω | 0.0016 % | **0.0335 %** | 0.0032 % | 0.0001 % | **0.0111 %** | 0.0003 % |
| Miller, R\_E 100 Ω | 0.0009 % | **0.0173 %** | 0.0017 % | 0.0001 % | 0.0057 % | 0.0001 % |
| Two-pole 1.5 kΩ, R\_E 220 Ω | 0.0002 % | 0.0046 % | 0.0002 % | 0.00003 % | 0.0004 % | 0.00005 % |
| Two-pole 2.2 kΩ, R\_E 220 Ω | 0.0002 % | 0.0066 % | 0.0002 % | 0.00003 % | 0.0003 % | 0.00005 % |
| Two-pole 3.3 kΩ, R\_E 220 Ω | 0.0002 % | 0.0095 % | 0.0002 % | 0.00003 % | 0.0003 % | 0.00004 % |
| Two-pole 1.5 kΩ, R\_E 100 Ω | 0.00008 % | 0.0024 % | 0.0001 % | 0.00001 % | 0.0002 % | 0.00003 % |
| **Two-pole 2.2 kΩ, R\_E 100 Ω** | **0.00008 %** | **0.0033 %** | **0.0001 %** | **0.00001 %** | **0.0003 %** | **0.00002 %** |
| Two-pole 3.3 kΩ, R\_E 100 Ω | 0.00008 % | 0.0048 % | 0.0001 % | 0.00001 % | 0.0002 % | 0.00002 % |
| Limit | 0.005 % (REQ-07) | 0.01 % (HW-DIST-002) | 0.01 % (HW-DIST-003) | 0.005 % (HW-DIST-001) | 0.01 % (HW-DIST-004) | 0.005 % (HW-DIST-005) |

With the filter off every figure is the same within a few per cent (Figure 4).

**Methods.**
- **THD:** 9 cycles (3 discarded), 4 096 points per cycle, harmonics 2–10, as rounds 1 and 2. Oscillation check: the largest non-harmonic component above 100 kHz is ≤ 2 × 10⁻⁸ of the fundamental in every run.
- **Convergence fallback:** with the TI buffer model in the circuit, 36 of the 64 runs needed the relaxed-tolerance retry (abstol 1e-10, chgtol 1e-14, itl4 1000). One (two-pole 1.5 kΩ, R\_E 100 Ω, filter on, 20 kHz) also needed gear integration. These runs are marked in the data.
- **SMPTE IMD:** 60 Hz + 7.02 kHz (117 × 60 Hz, so every product falls on an FFT bin), 4:1, 12.6 V peak sum into 8 Ω. IMD = RMS of the sidebands f2 ± n·f1 (n = 1…4) relative to f2.
- **CCIF IMD:** 19 + 20 kHz, 1:1, 12.6 V peak sum. The 1 kHz difference product is taken relative to one tone, twice the IEC figure that uses the sum of both tones, so it is conservative.
- **IMD resolution:** at least 512 time points per cycle of the highest tone; coarser steps leave an interpolation-error floor near 0.01 %.

**Reasons and recommendation.**

- **Distortion at 20 kHz is set by the loop gain at 20 kHz.** The output stage produces mostly third harmonic, and the feedback divides it by |T|. Miller compensation gives 30–36 dB at 20 kHz: not enough for 0.01 %, with either R\_E. Two-pole compensation gives 51–63 dB, which is why every two-pole candidate passes. The same applies to SMPTE IMD, whose 7 kHz tone sees the loop gain at 7 kHz.
- **R\_E 100 Ω against 220 Ω.** Less degeneration doubles the input stage's transconductance. That halves the distortion and lowers the noise (§7), at the cost of a higher crossover (1.16 against 0.65 MHz) and 6 dB less gain margin (25 against 31 dB), still ample.
- **RTP** trades margin for distortion. 1.5 kΩ leaves only 53°. 3.3 kΩ gives 65° but its rising edge slows to 40 V/µs (§5). 2.2 kΩ is the middle: 59°, 25 dB, 0.0033 %.
- **Recommendation: two-pole compensation, 100 pF + 100 pF (C0G), RTP 2.2 kΩ, Rz 330 Ω, with R\_E = 100 Ω.**

## 4. The input filter and the buffer that drives it

**Why it is tested.** The input filter (220 Ω in series, 2.7 nF to ground at the input transistor's base) sits between the front end and Stage 4. It could interact with the stages before it: the output buffer drives it through 47 Ω, and the buffer's own stability depends on its load. The source in every run of this round is therefore the front end's output buffer (TI OPA1612 model, its open-loop output impedance included), not an ideal generator.

![Loop gain of Stage 4 with the filter on and off](img/stage4-round3/02_loop_filter.png)

![Response through the buffer, filter on and off](img/stage4-round3/03_closed_filter.png)

| Candidate | Filter | Stage 4 PM / GM | −3 dB (buffer input → speaker) | Peaking | Buffer output: peak (−3 dB) |
| --- | --- | --- | --- | --- | --- |
| Miller, R\_E 220 Ω | on | 82.3° / 30.9 dB | 188 kHz | none | +0.42 dB (44 MHz) |
| Miller, R\_E 220 Ω | off | 82.2° / 30.9 dB | 412 kHz | none | +0.34 dB (> 50 MHz) |
| Two-pole 2.2 kΩ, R\_E 100 Ω | on | 59.3° / 25.0 dB | 237 kHz | none | +0.42 dB (44 MHz) |
| Two-pole 2.2 kΩ, R\_E 100 Ω | off | 59.0° / 25.1 dB | 903 kHz | +0.13 dB | +0.39 dB (48 MHz) |

**Reasons and recommendation.**

- **The filter is outside the feedback loop**, in front of the input, so it cannot change Stage 4's loop gain: the curves of Figure 2 lie on top of each other. Its effect is on what reaches the loop.
- **The buffer is stable with and without the filter.** Its 47 Ω resistor and the filter's 220 Ω isolate it from the 2.7 nF, so it sees a resistive load; its response stays flat to beyond 1 MHz, with at most 0.4 dB of peaking around 10–20 MHz and its −3 dB point at 44–50 MHz. Its step overshoot is 2.6–2.8 % in every case.
- **What the filter does for Stage 4.**
  - Without it, a square wave makes the two-pole amplifier overshoot 19 % (§5), and the closed-loop bandwidth reaches 900 kHz with a small peak.
  - With it, the edges entering Stage 4 are never faster than the amplifier can follow: no overshoot, 237 kHz bandwidth, flat.
  - It also blocks radio frequencies before the input transistor.
- **Its cost** is the 220 Ω resistor's thermal noise, 1.3 µV(A) at the speaker (§7), and a 3 µs clipping recovery instead of 1 µs (§6).
- **Recommendation: keep the filter** (220 Ω + 2.7 nF C0G). The decision matters more for two-pole compensation than for Miller, because two-pole compensation is faster and overshoots without it.

## 5. Slew rate and square-wave response

**Method.** ±0.7 V at the buffer input (±14 V at the output, 8 Ω), 20 ns edges. The slew rate is the largest slope of the amplifier output; the overshoot is measured at the speaker terminal, as a percentage of the step. The servo is disconnected (DC coupling) because it plays no part in a microsecond edge.

![Square wave, filter on and off](img/stage4-round3/05_square.png)

| Candidate | Filter off: rise / fall, overshoot | Filter on: rise / fall, overshoot |
| --- | --- | --- |
| Miller, R\_E 220 Ω | +32 / −50 V/µs, 0 % | +23 / −25 V/µs, 0 % |
| Miller, R\_E 100 Ω | +32 / −51 V/µs, 0 % | +28 / −33 V/µs, 0 % |
| Two-pole 1.5 kΩ, R\_E 220 Ω | +44 / −67 V/µs, 20 % | +34 / −34 V/µs, 0 % |
| Two-pole 2.2 kΩ, R\_E 220 Ω | +42 / −60 V/µs, 20 % | +31 / −32 V/µs, 0 % |
| Two-pole 3.3 kΩ, R\_E 220 Ω | +39 / −53 V/µs, 20 % | +29 / −29 V/µs, 0 % |
| Two-pole 1.5 kΩ, R\_E 100 Ω | +44 / −68 V/µs, 20 % | +37 / −42 V/µs, 0 % |
| **Two-pole 2.2 kΩ, R\_E 100 Ω** | **+42 / −61 V/µs, 20 %** | **+35 / −39 V/µs, 0 %** |
| Two-pole 3.3 kΩ, R\_E 100 Ω | +40 / −54 V/µs, 19 % | +33 / −37 V/µs, 0 % |

**Reasons and recommendation.**

- **What sets each edge.** The falling edge is set by the input-pair tail current charging the compensation capacitance. The rising edge is set by the VAS current source charging the drivers and MOSFET gates.
- **Why two-pole is faster.** Its network takes part of the charging current through RTP, so it slews faster than Miller (+42 against +32 V/µs). It also overshoots when the input step is faster than the loop: the 20 % seen with the filter off.
- **REQ-06 (≥ 40 V/µs)** is a property of the amplifier, so it is met with the filter bypassed by every two-pole option except RTP 3.3 kΩ, R\_E 220 Ω. With the filter in place, the edge is the filter's (a 268 kHz first-order low-pass on a 28 V step allows at most ≈ 47 V/µs) and the amplifier never slews. HW-SYS-008 (≥ 25 V/µs for the whole system) is met with the filter by all two-pole options. **REQ-06 should state that it is measured with the input filter bypassed.**

## 6. Clipping and recovery

**Method.** A sine at twice the clipping level (44 V peak demanded, 8 Ω) for 5 cycles, then a 2 V peak sine starting at a zero crossing. The output is compared with the same run without the overdrive; recovery is the time until the difference stays below 20 mV. This shows sticking, slow recovery, or an oscillation started by clipping (the risk with conditionally stable loops, §2).

![Clipping and recovery at 10 kHz](img/stage4-round3/06_clipping.png)

| Candidate | 1 kHz: recovery | 10 kHz, filter on: recovery | 10 kHz, filter off: recovery |
| --- | --- | --- | --- |
| Miller, R\_E 220 Ω | 0 µs | 3.7 µs | 1.3 µs |
| Miller, R\_E 100 Ω | 0 µs | 3.5 µs | 1.0 µs |
| Two-pole 1.5 / 2.2 / 3.3 kΩ, R\_E 220 Ω | 0 µs | 3.2 / 3.2 / 1.8 µs | 1.8 / 1.5 / 2.0 µs |
| Two-pole 1.5 / 2.2 / 3.3 kΩ, R\_E 100 Ω | 0 µs | 3.2 / 3.2 / 3.0 µs | 0.5 / 1.3 / 2.0 µs |

**Reasons and recommendation.** Every candidate leaves clipping cleanly: 0 µs at 1 kHz and at most 3.7 µs at 10 kHz, with no sticking and no DC shift. During clipping, the content above 300 kHz is harmonics of the clipped waveform; the largest component that is *not* a harmonic is ≤ 5 × 10⁻⁶ of the fundamental, so no candidate oscillates. That confirms in the time domain that two-pole compensation is not conditionally stable here. With the filter on, recovery is about 2 µs slower because the filter delays the input step; this is inaudible.

## 7. Noise

**Method.** `.noise` analysis at the speaker terminal, buffer input shorted, so the result is the output buffer plus Stage 4: the quantity HW-SYS-003 limits to 30 µV(A). Integrated 20 Hz–20 kHz, unweighted and A-weighted.

![Output noise spectra](img/stage4-round3/07_noise.png)

| Candidate | Filter on | Filter off |
| --- | --- | --- |
| Miller, R\_E 220 Ω | 10.7 µV(A) | 9.7 µV(A) |
| Miller, R\_E 100 Ω | 8.5 µV(A) | 7.2 µV(A) |
| Two-pole (any RTP), R\_E 220 Ω | 10.7 µV(A) | 9.7 µV(A) |
| Two-pole (any RTP), R\_E 100 Ω | 8.5 µV(A) | 7.2 µV(A) |

**Reasons and recommendation.**

- **R\_E sets the noise.** The input transistors' emitter resistors are in series with the signal and add their thermal noise. 100 Ω gives 2.2 µV(A) less than 220 Ω.
- **The compensation does not matter for noise**: it acts at high frequencies, not on the input noise.
- **The filter's 220 Ω adds 1.3 µV(A)** for the same reason.
- **Every case is far inside the 30 µV(A) budget.** The recommended design is 7.9 µV(A) (§10.4).

## 8. Input and feedback network

**What is swept.** Rin (input resistor to ground) and the feedback divider Rf / Ri, keeping the gain at 1 + Rf/Ri ≈ 20 with Ri from the E96 series, Clead such that Rf × Clead = 3.3 ns (as round 1), and the servo's injection resistor at 10 × Rf. Two compensation-independent rules guide the choice (designer's criteria): **Rin = Rf**, so both input transistors see the same DC resistance, and **both low**, to keep their thermal noise down.

![Input and feedback sweep](img/stage4-round3/08_input_feedback.png)

| Rin | Rf / Ri | Clead | PM / GM | Noise | THD 1 kHz / 20 kHz | −3 dB filter on / off | Gain, buffer input → speaker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **1 kΩ** | **1 kΩ / 52.3 Ω** | **3.3 pF** | **60.2° / 26.6 dB** | **7.89 µV(A)** | **0.00008 / 0.0032 %** | **238 / 893 kHz** | **25.72 dB** |
| 2.2 kΩ | 2.2 kΩ / 115 Ω | 1.5 pF | 59.8° / 25.8 dB | 8.25 µV(A) | 0.00008 / 0.0033 % | 238 / 893 kHz | 25.94 dB |
| 3.3 kΩ | 3.3 kΩ / 174 Ω | 1 pF | 59.3° / 25.0 dB | 8.49 µV(A) | 0.00008 / 0.0033 % | 238 / 893 kHz | 25.93 dB |
| 22 kΩ | 22 kΩ / 1.15 kΩ | 0.15 pF | 52.5° / 20.1 dB | 12.99 µV(A) | 0.00008 / 0.0035 % | 238 / 1002 kHz | 26.10 dB |
| 3.3 kΩ | 1 kΩ / 52.3 Ω | 3.3 pF | 60.2° / 26.6 dB | 7.92 µV(A) | 0.00008 / 0.0034 % | 238 / 893 kHz | 25.99 dB |
| 3.3 kΩ | 2.2 kΩ / 115 Ω | 1.5 pF | 59.8° / 25.8 dB | 8.26 µV(A) | 0.00008 / 0.0034 % | 238 / 893 kHz | — |
| 3.3 kΩ | 22 kΩ / 1.15 kΩ | 0.15 pF | 52.5° / 20.1 dB | 12.98 µV(A) | 0.00008 / 0.0034 % | 238 / 1002 kHz | — |
| 22 kΩ | 1 / 2.2 / 3.3 kΩ (as above) | — | same as with Rin 3.3 kΩ | 7.94 / 8.27 / 8.50 µV(A) | 0.0034 % at 20 kHz | 238 / 893 kHz | — |

In every case the output offset is 1.0 mV (the servo op-amp's offset), with the servo output between −0.3 and +1.2 V.

**Reasons and recommendation.**

- **Rin hardly matters to the amplifier.** It sits behind the buffer's 47 Ω, which shunts its noise, and with the servo removing DC the base-current offset it would cause is cancelled anyway. 3.3 kΩ and 22 kΩ give the same results.
- **Rf (with Ri) sets the network's noise** and slightly affects the margins: lower values are quieter (7.9 µV(A) at 1 kΩ against 13 µV(A) at 22 kΩ). The 22 kΩ network also costs 7° of phase margin, because its larger impedance with the input transistor's capacitance adds phase.
- **Recommendation: Rin = Rf = 1 kΩ, Ri = 52.3 Ω, Clead = 3.3 pF**, servo injection resistor 10 kΩ. It is the quietest and has the best margins, and meets both criteria. It has side effects to accept:
  - **It changes HW-PA-004** ("drive Stage 4's 3.3 kΩ input").
  - **The buffer works a little harder:** 2.7 mA peak at full level instead of 0.85 mA. That is about 5 % of the OPA1612's ±55 mA short-circuit current, and the OPA1612 datasheet characterises loads down to 600 Ω.
  - **The 47 Ω isolation resistor and Rin form a divider:** 1 kΩ / 1.047 kΩ = −0.40 dB, against −0.12 dB with 3.3 kΩ. The measured gain from the buffer input is 25.72 dB instead of 26.07 dB. If exactly 26 dB is wanted, Ri = 49.9 Ω (E96) gives 21.04 inside Stage 4 and 26.06 dB overall.
  - **The feedback resistor dissipates more:** about 0.07 W at 10 W and ≈ 0.2 W near clipping; use a ≥ 0.6 W metal-film part.

## 9. The driver-emitter resistor R10

**What R10 does.** The two drivers are emitter followers, one for each MOSFET gate. R10 connects their emitters, so a constant current flows through both drivers: the bias voltage minus the two gate voltages, ≈ 8.8 V here, divided by R10. That standing current keeps the drivers conducting, so they can charge and discharge the MOSFET gates in both directions. It also heats them, and the drivers are mounted on the PCB, not on the heatsink, so their temperature affects the bias.

![R10 sweep](img/stage4-round3/09_r10.png)

| R10 | Driver current | Dissipation each | Self-heating | PM / GM | Slew (filter off) | THD 1 kHz / 20 kHz (8 Ω) / 20 kHz (4 Ω) | CCIF | Idle current, trimmed warm: cold start; 0 / 35 °C room |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 470 Ω | 18.7 mA | 0.44 W | 36 °C | 59.5° / 25.9 dB | +42 / −61 V/µs | 0.00027 / 0.0032 / 0.0084 % | 0.00014 % | **344 mA** ✗; 469 / 441 mA |
| 680 Ω | 12.9 mA | 0.30 W | 25 °C | 59.5° / 25.9 dB | +42 / −61 V/µs | 0.00018 / 0.0033 / 0.0084 % | 0.00008 % | **376 mA** ✗; 470 / 441 mA |
| 1 kΩ | 8.8 mA | 0.21 W | 17 °C | 59.4° / 25.0 dB | +42 / −61 V/µs | 0.00012 / 0.0033 / 0.0084 % | 0.00005 % | **399 mA** ✗; 470 / 441 mA |
| 1.5 kΩ | 5.9 mA | 0.14 W | 11 °C | 59.3° / 25.0 dB | +42 / −61 V/µs | 0.00008 / 0.0033 / 0.0084 % | 0.00002 % | 416 mA ✓; 469 / 441 mA |
| **2.2 kΩ** | **4.0 mA** | **0.09 W** | **8 °C** | **59.2° / 25.1 dB** | **+43 / −59 V/µs** | **0.00006 / 0.0034 / 0.0085 %** | **0.00001 %** | **425 mA ✓; 467 / 442 mA** |
| 3.3 kΩ | 2.7 mA | 0.06 W | 5 °C | 59.0° / 25.2 dB | +43 / −60 V/µs | 0.00004 / 0.0034 / 0.0085 % | 0.00001 % | 432 mA ✓; 465 / 443 mA |

HW-THM-006 allows 405–495 mA. Self-heating is the dissipation times the TTC004B's ≈ 83 °C/W in free air (datasheet: 1.5 W at 25 °C). With the warm trim (§10.7), every value holds 441–470 mA once warm; only the cold start separates them.

**Reasons and recommendation.**

- **What does not change:** stability, slew rate and distortion at 20 kHz. The MOSFET gates need only a little current, ≈ 0.4 mA extra at 20 kHz into 4 Ω (§10.6), which even 2.7 mA of standing current covers several times over.
- **What changes is heat.**
  - At 470 Ω (the Rev. 2.0 value) each driver dissipates 0.44 W and runs 36 °C above the air.
  - From a cold start the drivers are cool and their base–emitter voltages high. When everything has then warmed up and been trimmed, the cold-start idle current is 344 mA: 24 % low.
  - The higher R10, the smaller this warm-up error.
- **1 kHz distortion and CCIF fall slightly with higher R10.** They stay far inside the limits either way.
- **Recommendation: R10 = 2.2 kΩ.** It is the first value with comfortable cold-start margin (425 mA against the 405 mA limit) while keeping 4 mA of standing current, ten times the gate current needed. 1.5 kΩ is acceptable (416 mA). Values below 1.5 kΩ are not.

## 10. Checks of the recommended design

Design checked in this section: two-pole 100 pF + 100 pF, RTP 2.2 kΩ, Rz 330 Ω, R\_E 100 Ω; input filter on; Rin = Rf = 1 kΩ, Ri 52.3 Ω, Clead 3.3 pF; R10 2.2 kΩ; Thiele 1.5 µH ∥ 4.7 Ω (§10.2); bias R1 4.3 kΩ trimmed warm.

### 10.1 Tolerances, temperature and load

| Variation | Crossover | Phase margin | Gain margin |
| --- | --- | --- | --- |
| Nominal | 1.15 MHz | 59.7° | 27.0 dB |
| Two-pole capacitors −5 % / +5 % | 1.21 / 1.10 MHz | 58.7° / 60.6° | 25.8 / 28.1 dB |
| Rz −5 % / +5 % | 1.15 MHz | 59.3° / 60.0° | 27.2 / 27.6 dB |
| RTP −5 % / +5 % | 1.15 MHz | 58.9° / 60.4° | 27.0 / 26.9 dB |
| Clead 0 / 2.2 pF | 1.15 MHz | 58.4° / 59.2° | 24.4 / 26.1 dB |
| 35 °C room (equilibrium) | 1.12 MHz | 58.7° | 26.0 dB |
| 4 Ω / open load | 1.13 / 1.18 MHz | 59.5° / 60.5° | 27.3 / 27.0 dB |
| Mismatched duals (2 mV, 10 %) | 1.15 MHz | 59.6° | 27.0 dB |
| Input filter off | 1.15 MHz | 59.3° | 26.1 dB |
| Ideal source instead of the buffer | 1.15 MHz | 59.7° | 27.0 dB |

The lowest phase below crossover stays at −166° (≈ 47 kHz, where |T| is still 45 dB) in every case.

### 10.2 Capacitive loads and the Thiele network

The Thiele network (a 1.5 µH coil with a resistor across it, between the amplifier and the speaker terminal) isolates the feedback loop from capacitive loads such as long cables or crossovers. With a load capacitor, the coil and the capacitor form a resonant circuit outside the loop; only the parallel resistor damps it.

![Capacitive loads, Thiele 10 / 4.7 / 2.2 Ω](img/stage4-round3/10_thiele.png)

| Load | 1.5 µH ∥ 10 Ω: PM, overshoot, ringing 100–150 µs later | ∥ 4.7 Ω | ∥ 2.2 Ω |
| --- | --- | --- | --- |
| 8 Ω | 60°, 0 %, 0 | 60°, 0 %, 0 | 59°, 0 %, 0 |
| 8 Ω ∥ 470 nF | 61°, 43 %, 0 | 59°, 31 %, 0 | 56°, 17 %, 0 |
| 8 Ω ∥ 2.2 µF | 61°, 72 %, 21 mV | 60°, 63 %, 1.6 mV | 57°, 48 %, 0 |
| Open ∥ 2.2 µF | 61°, 86 %, **425 mV** | 60°, 74 %, 28 mV | 57°, 56 %, 0.1 mV |
| THD 20 kHz, 10 W / 8 Ω | 0.0033 % | 0.0032 % | 0.0032 % |

**Reasons and recommendation.**

- **This is passive ringing, not instability.** The resonance (≈ 88 kHz with 2.2 µF) is outside the loop: the margins hardly move and it always decays.
- **10 Ω (Rev. 2.0) damps it poorly.** The resonance's Q ≈ 12 with an open load, so a capacitive load keeps ringing for hundreds of microseconds.
- **4.7 Ω cuts that 15×** with no cost in margin or distortion.
- **2.2 Ω damps almost completely** but costs 4° with 470 nF.
- **Recommendation: Thiele resistor 4.7 Ω / 5 W.**

### 10.3 Supply rejection

![Supply rejection](img/stage4-round3/11_psrr.png)

| Rail → speaker | 100 Hz | 1 kHz | 10 kHz | 20 kHz | 100 kHz |
| --- | --- | --- | --- | --- | --- |
| +V\_PA, RC filter off | −66.1 dB | −66.1 dB | −66.1 dB | −66.0 dB | −66.1 dB |
| +V\_PA, RC filter on | −70.7 dB | −89.0 dB | −101.4 dB | −94.8 dB | −73.8 dB |
| −V\_PA, RC filter off | −74.0 dB | −55.3 dB | −35.4 dB | −29.4 dB | −15.7 dB |
| −V\_PA, RC filter on | −78.5 dB | −78.0 dB | −77.4 dB | −76.1 dB | −69.2 dB |

Without the Rev. 2.0 RC filter, ripple on −V\_PA reaches the output through the VAS and the compensation, which are referenced to that rail: only −29 dB at 20 kHz, poor with a switching supply. The 22 Ω + 100 µF filter (corner 72 Hz) brings it to −76 dB. **Keep the filter**, feeding the input stage, mirror, VAS, current sources and diode strings; the drivers and MOSFETs stay on the main rails.

### 10.4 Response and distortion across the band

![Closed-loop response](img/stage4-round3/14_band.png)

| Load | Gain at 1 kHz | −3 dB low | −3 dB high | At 20 Hz | At 20 kHz | At 100 kHz | Peaking |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 8 Ω | 25.72 dB | 0.0725 Hz | 219 kHz | 0.00 dB | −0.04 dB | −0.84 dB | none |
| 4 Ω | 25.72 dB | 0.0725 Hz | 182 kHz | 0.00 dB | −0.05 dB | −1.17 dB | none |
| Open | 25.72 dB | 0.0725 Hz | 289 kHz | 0.00 dB | −0.03 dB | −0.60 dB | none |

| Measure | Result | Limit |
| --- | --- | --- |
| THD, 10 W / 8 Ω: 20 Hz / 100 Hz / 1 kHz / 10 kHz / 20 kHz | 0.0017 % / 0.00008 % / 0.00005 % / 0.0008 % / 0.0032 % | 0.01 % (HW-DIST-002); 0.005 % at 1 kHz (REQ-07) |
| THD, 20 W / 4 Ω: 1 kHz / 20 kHz | 0.00007 % / 0.0082 % | 0.01 % at 1 kHz (HW-DIST-003) |
| THD, 1 W / 8 Ω, 1 kHz | 0.00001 % | 0.005 % (HW-DIST-001) |
| SMPTE IMD | 0.0004 % | 0.01 % (HW-DIST-004) |
| CCIF IMD (1 kHz product) / 18 + 21 kHz products | 0.00001 % / 0.0003 % | 0.005 % (HW-DIST-005) |
| Noise (buffer + Stage 4) | 7.9 µV(A), 10.0 µV unweighted | 30 µV(A) (HW-SYS-003) |
| Square wave, filter on / off | +36 / −39 V/µs, 0 % / +43 / −59 V/µs, 19 % | REQ-06: 40 V/µs (filter bypassed) |
| Loop | Crossover 1.15 MHz, PM 59.7°, GM 27.0 dB | — |

The 20 Hz figure is an upper bound: the 9-cycle window (450 ms) is short against the servo's settling, and any remaining drift leaks into the harmonic bins. **REQ-05** ("−3 dB from 0 Hz to > 100 kHz") cannot be met literally with a servo; it should read "−3 dB ≤ 0.1 Hz to > 100 kHz" (F-04).

### 10.5 Maximum swing (RISK-06)

![Clipping onset](img/stage4-round3/12_swing.png)

| Load | 0.1 % THD | Highest level simulated | Headroom above rated power |
| --- | --- | --- | --- |
| 8 Ω | 20.5 V peak, 26.2 W | 1 % THD at 21.3 V peak, 28.4 W | 4.5 dB above 10 W (1 % THD) |
| 4 Ω | 19.3 V peak, 46.5 W | 20.0 V peak, 50.2 W, at 0.91 % THD | ≈ 4.0 dB above 20 W (0.91 % THD) |

The 4 Ω sweep ended just below 1 % THD (0.91 % at 20.0 V peak): its highest requested level lost 0.4 dB in the input divider of §8. The 1 % point is therefore slightly above 50 W, about 4.0 dB above the rated 20 W, essentially on the ≈ 4 dB target. The 4 Ω figure is secondary for this product; it is reported as simulated. These runs use ideal ±28 V rails: supply sag on the real converter will lower both figures somewhat (bench, Hardware Specifications §9.6).

### 10.6 Driver stress (R10 2.2 kΩ)

| Condition | Peak collector current NPN / PNP | Dissipation NPN / PNP |
| --- | --- | --- |
| Idle | 3.99 / 3.99 mA | 0.094 / 0.094 W |
| 10 W / 8 Ω, 1 kHz | 4.00 / 4.00 mA | 0.094 / 0.095 W |
| 10 W / 8 Ω, 20 kHz | 4.21 / 4.15 mA | 0.094 / 0.095 W |
| 20 W / 4 Ω, 1 kHz | 4.00 / 4.01 mA | 0.094 / 0.095 W |
| 20 W / 4 Ω, 20 kHz | 4.36 / 4.27 mA | 0.094 / 0.095 W |
| 45 W / 4 Ω (19 V peak), 1 kHz | 4.02 / 4.01 mA | 0.094 / 0.095 W |

The drivers carry their standing current plus only the MOSFET gate-charge current (at most +0.4 mA at 20 kHz into 4 Ω). 0.094 W is 6 % of the TTC004B's 1.5 W free-air rating.

### 10.7 Idle current over the operating range, and how to trim it

**Method.** Room temperatures 0, 15, 25 and 35 °C (HW-THM-001), each at idle equilibrium: heatsink = room + 20 °C, MOSFET body = heatsink + 6.3 °C, MOSFET junction = heatsink + 16.8 °C, chassis air = room + 10 °C, drivers = chassis air + 0.094 W × 83 °C/W. The TL431 model runs at the chassis-air temperature.

Two set-up procedures are compared:

- **Trimmed cold:** 450 mA at the first power-up, every part at 25 °C. This is the Rev. 0.5 procedure.
- **Trimmed warm:** 450 mA after 30 min at idle in a 25 °C room. This matches the requirements' own test condition, "after 30 min at idle", Hardware Requirements §4.9.

![Idle current, trimmed cold and warm](img/stage4-round3/13_thermal.png)

| R1 (multiplication n) | Trimmed cold: 0 / 15 / 25 / 35 °C room | Trimmed warm: cold start; 0 / 15 / 25 / 35 °C room |
| --- | --- | --- |
| **4.3 kΩ (n 5.35)** | 492 / 481 / 472 / 462 mA | **425 mA; 468 / 458 / 450 / 442 mA** |
| 4.7 kΩ (n 5.97) | 493 / 481 / 472 / 462 mA | 454 mA; 496 / 469 / 450 / 431 mA |
| 5.1 kΩ (n 5.95) | 493 / 465 / 446 / 428 mA | 454 mA; 497 / 469 / 450 / 431 mA |
| 5.6 kΩ (n 6.54) | 492 / 450 / 422 / 395 mA | 482 mA; 525 / 480 / 450 / 421 mA |

**Reasons and recommendation.**

- **What n has to do.** The BD139 multiplier, clamped to a MOSFET body, has to follow how the MOSFETs' and the drivers' turn-on voltages change with temperature. Too little multiplication and the idle current rises when cold; too much and it falls when hot.
- **R1 = 4.3 kΩ (n ≈ 5.4) gives the flattest curve**: 442–468 mA over 0–35 °C when trimmed warm, and 425 mA at a cold start.
- **With R10 = 2.2 kΩ the cold trim would also stay inside 405–495 mA** (462–492 mA), but with only 3 mA of margin in a 0 °C room. The warm trim centres the operating range on 450 mA.
- **Recommendation: R1 = 4.3 kΩ; final trim after 30 min at idle** in a room near 25 °C (149 mV across one 0.33 Ω source resistor). The bench heat run confirms n.

### 10.8 DC offset and servo range

| Servo op-amp (behavioural, vendor data) | Matched duals: output offset (servo output) | Mismatched duals (2 mV, 10 %) |
| --- | --- | --- |
| OPA141, typical / datasheet maximum Vos | 1.0 / 3.5 mV (0.86 / 0.84 V) | 1.0 / 3.5 mV (1.19 / 1.16 V) |
| OPA134, typical (no datasheet: maximum unknown) | 0.5 mV (0.87 V) | 0.5 mV (1.19 V) |
| TL071H, typical / datasheet maximum Vos | −2.4 / 4.0 mV (0.90 / 0.83 V) | −2.4 / 4.0 mV (1.22 / 1.16 V) |

| DC at the Stage 4 input | 20 mV | 50 mV | 65 mV | 80 mV |
| --- | --- | --- | --- | --- |
| Output offset | 1.0 mV | 1.0 mV | 1.0 mV | 289 mV |
| Servo output | 4.7 V | 10.5 V | 13.4 V (limit) | 13.4 V |

**Reasons and recommendation.**

- **The output offset is the servo op-amp's own offset.** It doesn't depend on the input network, the matching of the duals or R10.
- **All three op-amps meet REQ-08 (±5 mV)** at their datasheet maximum. The OPA2141 (dual OPA141, one package for both channels) has a datasheet-verified maximum of 3.5 mV.
- **The servo can cancel up to about 65 mV of DC** arriving from the front end, with the behavioural model's ±13.5 V output limit. The front end must stay below that.
- **Recommendation: OPA2141.**

## 11. Recommended Stage 4 design (for decision)

| Block | Recommended values | Changes from Rev. 0.5 documents |
| --- | --- | --- |
| Input | Rin 1 kΩ; filter 220 Ω + 2.7 nF C0G | Rin was 3.3 kΩ (HW-PA-004); filter newly specified |
| Input pair | DMMT5401, R\_E 100 Ω per side, tail 2 mA (2N5401) | R\_E chosen (DEC-27) |
| Active load | DMMT5551 mirror, 470 Ω | — |
| VAS | 2N5551 + 68 Ω, 2N5551 cascode; 2N5401 current source (100 Ω, 6.5 mA) + 2N5401 cascode | Part assignment to write |
| Compensation | Two-pole: 100 pF + 100 pF C0G, RTP 2.2 kΩ, Rz 330 Ω | Replaces Miller 47 pF (DEC-27) |
| Feedback | Rf 1 kΩ (≥ 0.6 W) ∥ Clead 3.3 pF, Ri 52.3 Ω (26.07 dB; 49.9 Ω for 26.0 dB overall) | New values |
| DC servo | ESP: 2.2 MΩ / 100 nF → OPA2141 integrator (2.2 MΩ, 100 nF) → 10 kΩ | Injection 10 × Rf; op-amp chosen |
| Bias | BD139 on the MOSFET body, R1 4.3 kΩ, R2 910 Ω + 200 Ω trimmer, TL431-class reference (TLA431) with Ra 10 kΩ, Rb select-on-test; trimmed warm | Rewrites Spec §8.1 |
| Drivers | TTC004B / TTA004B, R10 2.2 kΩ | R10 was not chosen |
| Output networks | Zobel 10 Ω + 100 nF; Thiele 1.5 µH ∥ 4.7 Ω | Thiele resistor was 10 Ω |
| Supply | 22 Ω + 100 µF RC filter per rail for the small-signal stages | Scope stated |

Requirement wording to review with these choices: REQ-05 (−3 dB ≤ 0.1 Hz), REQ-06 (measured with the input filter bypassed), HW-PA-004 (Rin), and a new front-end limit (DC at the Stage 4 input < ≈ 65 mV).

## 12. Model limits and what remains for the bench

**What these results rest on.**

- Manufacturer models checked against their datasheets (round 2, §2). The TL431 model has no dynamics; the servo op-amp is behavioural with vendor data, because the TI servo models don't converge inside the amplifier.
- The buffer is TI's OPA1612 model. It is essentially linear, so the buffer's own distortion comes from its datasheet, not from these runs.
- Assumed dual mismatch (2 mV, 10 %); the DMMT datasheet would give the real limits.
- Fixed temperatures per part, not a thermal network.
- Ideal ±28 V rails without ripple or sag.
- Resistive, open and purely capacitive loads only.
- No layout parasitics.

**Not simulated, for the bench (Hardware Requirements §6.3, experiment 3) or later work:**

- Stability with the real layout: square wave into 8 Ω, 8 Ω ∥ 2.2 µF and an open load.
- THD+N and IMD measured at the speaker terminals.
- Maximum swing on the real rails.
- The heat run confirming n and the warm trim.
- Turn-on and turn-off transients and the servo's settling at power-up, which tie in with muting and speaker protection (DEC-26).
- Behaviour into a real loudspeaker impedance.
