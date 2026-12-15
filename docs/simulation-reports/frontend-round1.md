# Hi-Fi Stereo Amplifier — Front-End Simulation Report, Round 1 (Stages 1–3)

Nov 9, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. This is Rev. 0.1.

**Rev. 0.1:** first issue.

## 0. Scope

This report covers the first simulation round of the front end, **stage by stage**: each stage is simulated alone, with an ideal source standing for the stage before it and a lumped load standing for the stage after it, and checked against its own requirements (as Stage 4 round 1). Nothing here is a decision: the hardware documents keep every value open until the designer decides.

| Block | Circuit simulated | Source | Load |
| --- | --- | --- | --- |
| Stage 1 | Source impedance → input connector (100 kΩ to ground, RF filter 1 kΩ + 220 pF) → [jack: OPA1642 ×2 stage, Rf = Rg = 1 kΩ] → K-ANA and K-SRC contacts (50 mΩ each) → Z-buffer (OPA1642 follower) | 100 Ω (and 1 kΩ) line output | Stage 2 input: 100 MΩ ∥ 10 pF (Assumption) |
| Stage 2 | Preamp follower ×1 (OPA1612) | Ideal (Stage 1 output) | Worst-case load of both EQs and the pad, from the Stage 3 runs: 303 Ω ∥ 100 pF (§3) |
| Stage 3, graphic EQ | 10-band gyrator EQ, Spec §4.4 cell values → K-EQ1 contact → −12 dB pad → volume pot at maximum | Ideal (Stage 2 output) | Output-buffer input: 100 MΩ ∥ 10 pF (Assumption) |
| Stage 3, parametric EQ | 3-band state-variable EQ (topology Spec §4.5; values below) → K-EQ1 contact → pad → volume pot | Ideal (Stage 2 output) | As the graphic EQ |

**Values.** Every value is the Specifications' starting value (§3.1, §4.4, §4.5, §4.7, §7.3), except where the Specifications give none:

| Item | Value used | Why |
| --- | --- | --- |
| Graphic EQ input and feedback resistor (boost/cut stage) | 3 kΩ, 10 kΩ and 47 kΩ, each simulated | Not in the Spec; the three candidates show the trade-off (§4) |
| Jack ×2 stage Rf = Rg | 1 kΩ (4.7 kΩ and 10 kΩ for noise only) | Spec §3.1: "values set in SPICE" |
| Parametric EQ values | Summer 10 kΩ / 10 kΩ; boost/cut pot 10 kΩ linear; band return 13.3 kΩ (±12 dB at the pot ends); SVF input and band-pass feedback 47 kΩ; HP and LP resistors 10 kΩ, 4.99 kΩ to ground; Q: 2.4 kΩ + 500 kΩ rheostat (Q = 0.5 + 47 kΩ / 4R₀, 0.52–5.4); frequency: 100 kΩ linear dual pot + 5.1 / 3.9 / 5.1 kΩ; integrator capacitors 75 / 7.5 / 1.5 nF | Proposed for this round in `simulations/frontend/frontend.py` (the Spec gives the topology only) |
| Volume pot | 50 kΩ, at maximum | Spec §4.7 assumption |

**Not covered in this round.** The relays are only their contact resistance. The pad, volume and output buffer appear only as the EQs' load (they are the stage after Stage 3). The DAC path is not simulated. A preliminary whole-chain run (`run_round1.py`) exists; its results are not used here, except the op-amp model check below.

**Simulator and models.** ngspice-47 with Texas Instruments' models: OPA1642 (`OPA164x.LIB`, Final 1.3) and OPA1612 (`OPA161x.LIB`), with `set ngbehavior=psa`. Model check against the datasheets (one op-amp alone):

| Model | Unity-gain frequency | Slew rate | Voltage noise at 1 kHz |
| --- | --- | --- | --- |
| OPA1642 | 8.5 MHz (datasheet GBW 11 MHz) | 20.1 V/µs (datasheet 20) | 5.03 nV/√Hz (datasheet 5.1) |
| OPA1612 | 58.9 MHz (datasheet GBW 40 MHz) | 19.3 V/µs, G = +1 (datasheet 27, G = −1) | 1.25 nV/√Hz (datasheet 1.1) |

Datasheet limits used for the headroom checks on ±17 V rails: OPA1642 output 0.35 V from the rails (±16.65 V), input common-mode up to V+ − 3.5 V (+13.5 V); OPA1612 output 0.6 V from the rails (±16.4 V), input common-mode ±15 V.

**Simulation aids** (they change how the simulator solves, not the circuit, unless stated):

| Aid | Where | Effect checked |
| --- | --- | --- |
| Square waves into the EQs with 500 ns edges | Graphic and parametric EQ | Stage 1 delivers 540 ns edges behind the RF filter; with 20 ns edges the gyrator run did not finish in 20 min |
| Square-wave amplitude scaled to keep the output near 5 V peak | Graphic EQ, all sliders boosted (0.95 / 0.33 / 0.075 V for 3 / 10 / 47 kΩ) | Keeps the stability test linear (+36 dB would ask for 60 V) |
| Transient retried with the gear method when the trapezoidal method stalls | 5 runs (marked `"method": "gear"` in `summary.json`) | Same overshoot to 0.001 % on a case that runs both ways |
| Operating-point fallbacks: all nodes start at 0 V, then 1 TΩ, then 1 GΩ from every node to ground | 23 parametric-EQ runs (`retries.txt`) | 1 GΩ changed a converging response by 0.0004 dB |
| 1 GΩ across each integrator capacitor (like capacitor leakage) | Every parametric-EQ run | Changed a converging response by 0.0015 dB; without it many operating points failed or hung |
| Positions skipped when the model does not converge | Parametric-EQ tracking: Q pot 0.32 | One of 41 positions |
| THD and IMD noise floor of the method | All | THD ≈ 0.00009 %, SMPTE IMD ≈ 0.0003–0.0005 %, measured on the ideal source in the same run; results at the floor are given as "< floor" |

**Reproducing.** `simulations/frontend/run_stages.py stage1 geq peq stage2` (Stage 2 needs the EQ summaries for its load) writes `out/stages/<block>/summary.json` and `plots/stages/<block>/`; every number in this report comes from those files. See `simulations/README.md`.

## 1. Summary

| Topic | Result | Status | Meaning for the design |
| --- | --- | --- | --- |
| Stage 1 gain and response | −0.009 dB (RCA), +6.012 dB (jack); flat ±0.004 dB 20 Hz–20 kHz | Meets | HW-GAIN-002 and HW-IN-014 |
| Stage 1 input impedance | 99 kΩ at 1 kHz, 57 kΩ at 10 kHz, 33 kΩ at 20 kHz | **Conflict** | HW-IN-001 asks for ≥ 100 kΩ and for the 220 pF filter, which cannot both hold above ≈ 1 kHz (§2) |
| Stage 1 noise, distortion, stability | 0.72 µV(A); THD and IMD at the method floor; no overshoot | Meets | Inside the 17 µV(A) and 0.002 % allowances |
| OPA1642 positive swing | Follower clips at +13.5 V (input common-mode limit), not 15.5 V | Confirmed | Calc §5.1's 15.5 V front-end clip level does not hold for OPA1642 followers; harmless in Stage 1 (13.7 dB margin) |
| Stage 2 | Gain −0.00001 dB, 0.14 µV(A), THD and IMD at the floor, into 303 Ω ∥ 100 pF | Meets | The OPA1612 drives the worst load (9.3 mA peak) |
| Stage 2 capacitive load | 100 pF: 11 % overshoot; 1 nF and 10 nF: sustained oscillation (5.8 / 1.4 MHz) | **Open** | The load capacitance on the board must stay small, or the output needs an isolating resistor |
| Stage 2 load in each mode | 0.88–1.03 kΩ in bypass, 1.12–1.39 kΩ in the EQ modes (1 kHz, flat) | **Open** | HW-EQ-103 asks for an equal load in every mode; the pad moves from Stage 2 (bypass) to the EQ output |
| Graphic EQ range | ±7.8 / ±10.4 / ±11.8 dB (1 kHz band) for 3 / 10 / 47 kΩ | **Fails** below 47 kΩ | HW-EQ-011 (±12 ± 1 dB): only 47 kΩ is close (8 of 10 bands within 11–13 dB) |
| Graphic EQ end bands | 31.5 Hz band −14 to −25 % off; 16 kHz +9 to +18 %; 8 kHz +7.7 to +9.0 % | **Fails** | f0 within ±5 % (Spec §12) not met at the end bands with the §4.4 cell values |
| Graphic EQ Q | 1.21–1.84 (47 kΩ); 5–7 of 10 bands inside 1.44–2.16 | **Fails** partly | HW-EQ-012 |
| Graphic EQ noise | 3.2 / 10.1 / 46.6 µV(A) flat | **Fails** at 47 kΩ | 17 µV(A) allowance (Spec §4.8, RISK-11) |
| Graphic EQ headroom | All sliders boosted: +14 / +24 / +37 dB; worst adjacent pair (31.5 + 63 Hz) margin 3.5 / −2.1 / −4.7 dB | **Fails** at 10 and 47 kΩ | HW-GAIN-001 (≥ 2.5 dB margin) |
| Graphic EQ L/R tracking | 2 % gang offset: 1.1 / 1.4 / 1.6 dB at full cut | **Fails** | HW-EQ-002 (≤ 1 dB) |
| Graphic EQ stability | All sliders boosted: decaying ringing at 2.3 MHz (3 kΩ) and 0.77 MHz (10 kΩ); none at 47 kΩ | **Open** | Spec §7.4 lists gyrator stability as open |
| Parametric EQ ranges | Low 21–479 Hz, mid 193 Hz–4.4 kHz, high 789 Hz–20.6 kHz | **Fails** partly | HW-PEQ-001: mid top and high bottom short |
| Parametric EQ gain | ±12.1–12.3 dB (low); ±13.3–±19.9 dB for mid and high, depending on frequency | **Fails** | HW-PEQ-002: bands interact through the summing node |
| Parametric EQ Q | Each filter Q 0.52–5.4 as designed; boost-curve Q 1.9–25 | **Open** | HW-PEQ-002 needs a Q definition (filter or curve) |
| Parametric EQ polarity, flat | Flat within 0.008 dB of bypass; inverted (180°) | Meets / **Open** | HW-EQ-102 met; polarity changes between modes |
| Parametric EQ headroom | One band at full boost: margin 1.3–3.0 dB (mid frequency), clips at the mid top and high bottom; all bands boosted at Q min: up to 21 dB over | **Fails** | HW-GAIN-001 |
| Parametric EQ tracking | Gain pot 2 %: 0.94 dB; frequency pot 2 %: 12.5 dB near its top end; Q pot 2 %: 1.6 dB | **Fails** | HW-EQ-002; the linear frequency pot moves f0 very fast at its top end |
| Parametric EQ stability | Flat response +8.9 dB at 9.5 MHz; square wave rings at 9.6 MHz | **Open** | Summing stage margin to check |
| Parametric EQ noise, distortion | 6.1–13.6 µV(A); THD 0.00047 % with a band boosted to 13.5 V peak | Meets | 17 µV(A), 0.002 % |
| Parametric EQ load on Stage 2 | 1.43 kΩ flat, 361 Ω minimum (all boosted) | Confirmed | The boost/cut pots sit between the input and the inverted output |
| Op-amp count, parametric EQ | 20 sections, stereo | Meets | HW-PEQ-005 |

## 2. Stage 1 — input network, jack stage and Z-buffer

![Stage 1 response](img/frontend-round1/stage1/01_response.png)

| Check | RCA | Jack (×2 stage) | Requirement | Status |
| --- | --- | --- | --- | --- |
| Gain at 1 kHz, 100 Ω source | −0.009 dB | +6.012 dB | ×1 ± 0.1 dB (HW-GAIN-002); +6 ± 0.2 dB (HW-IN-014) | Meets |
| Gain at 1 kHz, 1 kΩ source | −0.086 dB | +5.934 dB | as above | Meets |
| Flatness 20 Hz–20 kHz (100 Ω / 1 kΩ source) | −0.004 / −0.014 dB | −0.004 / −0.014 dB | — | — |
| −3 dB frequency (100 Ω / 1 kΩ source) | 643 / 354 kHz | 651 / 356 kHz | — | — |
| Noise, A-weighted, input shorted | 0.72 µV | 1.68 µV (Rf = Rg 1 kΩ), 2.08 µV (4.7 kΩ), 2.55 µV (10 kΩ) | Share of 17 µV(A) at the EQ output | Meets |
| Noise, input open (nothing plugged in) | 3.55 µV(A) | — | — | — |
| THD, 2.83 V peak (RCA) / 1.41 V peak (jack), 1 kHz and 20 kHz | < 0.0001 % (floor) | < 0.0001 % (floor) | HW-FE-001 (0.002 %, whole front end) | Meets |
| SMPTE IMD | < 0.0005 % (floor) | < 0.0005 % (floor) | HW-FE-002 (0.002 %) | Meets |
| Output swing before 1 % error | +13.5 V / −16.5 V | +13.5 V / −16.4 V | HW-GAIN-001 (≥ 2.5 dB margin) | Meets: 13.7 dB |
| Phase reversal | None | None | — | — |
| Square wave, 10 pF / 100 pF load | 0 % overshoot, 540 ns rise | 0 %, 535 ns | — | Rise set by the RF filter |
| Output offset (model, typical) | 1.0 mV | 3.0 mV | — | Datasheet maximum: 3.5 mV / 10.5 mV |
| Supply rejection, V+ at 1 kHz / 100 kHz / 500 kHz | −77 / −37 / −23 dB | −68 / −28 / −14 dB | — | For the power-supply design |
| Supply rejection, V− at 1 kHz / 100 kHz | −87 / −47 dB | −77 / −37 dB | — | — |

![Stage 1 input impedance](img/frontend-round1/stage1/02_zin.png)

**Input impedance.** The 100 kΩ resistor and the 220 pF filter capacitor are both on the connector, so Z_in = 100 kΩ ∥ (1 kΩ + 220 pF): 100 kΩ at 20 Hz, 99 kΩ at 1 kHz, 57 kΩ at 10 kHz, 33 kΩ at 20 kHz (jack identical). HW-IN-001 asks for both "Z_in ≥ 100 kΩ" and the 1 kΩ + 220 pF filter; the two hold together only at low frequency. The requirement needs the frequency at which Z_in applies, or a smaller capacitor (data for the decision: 100 pF gives ≈ 79 kΩ at 20 kHz with the filter at ≈ 1.6 MHz).

![Stage 1 transfer](img/frontend-round1/stage1/04_transfer.png)

**Swing.** The follower stops at +13.5 V: the OPA1642's input common-mode range ends at V+ − 3.5 V (datasheet), which matches the model. The negative side reaches −16.5 V. Stage 1 carries 2.83 V peak at most, so the margin is 13.7 dB; the same limit applies to every OPA1642 used as a follower (the gyrators, §4).

**Jack resistors.** Noise rises with Rf = Rg: 1.68 µV(A) at 1 kΩ, 2.08 at 4.7 kΩ, 2.55 at 10 kΩ. At 1 kΩ the OPA1642 drives 2 kΩ (1.4 mA at 2.83 V peak).

![Stage 1 noise](img/frontend-round1/stage1/03_noise.png)

## 3. Stage 2 — preamp follower

**Load.** Stage 2 drives both EQ inputs at all times and, in bypass, the pad (3.98 kΩ with the volume pot). The lowest input impedances found in §4 and §5 are 3.57 kΩ (graphic EQ, 3 kΩ candidate, all cut) and 361 Ω (parametric EQ, all bands boosted, at 474 Hz). Their parallel combination with the pad, 303 Ω, plus 100 pF of wiring (Assumption), is Stage 2's load in every test: 9.3 mA peak at 2.83 V.

| Check | Result | Requirement | Status |
| --- | --- | --- | --- |
| Gain at 1 kHz | −0.00001 dB; flat ±0.000002 dB 20 Hz–20 kHz | ×1 ± 0.1 dB (HW-GAIN-002) | Meets |
| −3 dB frequency, peaking | 42 MHz; +2.5 dB peak above the audio band | — | — |
| Noise, A-weighted | 0.14 µV | Share of 17 µV(A) | Meets |
| THD, 2.83 V peak, 1 kHz and 20 kHz | < 0.0001 % (floor) | HW-FE-001 | Meets |
| SMPTE IMD | < 0.0005 % (floor) | HW-FE-002 | Meets |
| Output swing into 303 Ω (100 Hz sine, 14 V peak) | Linear to ±14.0 V, 46 mA peak; no phase reversal | HW-GAIN-001 (≥ 2.5 dB) | Meets: ≥ 13.9 dB (the sweep stops at 14 V, below the ±15 V input common-mode limit; 16.5 V and 15.4 V sweeps stalled the model) |
| Square wave, 100 pF on the output | 11 % overshoot, 85 ns rise, settles | — | — |
| Square wave, 1 nF / 10 nF on the output | **Sustained oscillation** at 5.8 MHz / 1.4 MHz, ≈ 1.5 V peak-to-peak | — | **Open** |
| Output offset (model, typical) | 0.10 mV | — | Datasheet maximum 0.5 mV |
| Supply rejection V+ at 1 kHz / 100 kHz / 500 kHz | −95 / −55 / −41 dB | — | For the power-supply design |

**Load in each mode (HW-EQ-103).** With the controls flat, at 1 kHz, Stage 2 sees 877 / 968 / 1029 Ω in bypass (graphic-EQ candidate 3 / 10 / 47 kΩ) and 1125 / 1280 / 1388 Ω in the graphic or parametric mode, because the pad hangs on Stage 2 only in bypass. HW-EQ-103 ("load the preamp equally in every mode") is therefore not met as written; the difference does not change Stage 2's gain (−0.00001 dB into 303 Ω). Most of the load is the parametric EQ (1.43 kΩ flat).

![Stage 2 response](img/frontend-round1/stage2/01_response.png)

![Stage 2 square wave](img/frontend-round1/stage2/04_square.png)

**Capacitive load.** The OPA1612 follower overshoots 11 % with 100 pF and oscillates with 1 nF or more (in the model). On the board Stage 2 feeds the EQs on the same panel PCB (Spec §2.1), so its load capacitance is the traces and relay wiring; the value is not known yet. A small series resistor at the output, inside or outside the feedback, is the usual remedy; it is a round-2 item.

**Output current.** The model delivers 46 mA into 303 Ω at 14 V peak; the datasheet gives ±40 mA output drive. At the 2.83 V peak maximum input the worst case is 9.3 mA.

## 4. Stage 3 — graphic EQ

The Spec gives the cells (§4.4) but not the boost/cut stage's input and feedback resistor, which sets the range. Sweeping it on the 1 kHz band:

| R_in = R_fb | 3 kΩ | 4.7 kΩ | 6.8 kΩ | 10 kΩ | 15 kΩ | 22 kΩ | 33 kΩ | 47 kΩ | 68 kΩ | 100 kΩ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Boost / cut (dB) | ±7.8 | ±9.0 | ±9.7 | ±10.4 | ±11.0 | ±11.3 | ±11.6 | ±11.8 | ±11.9 | ±12.0 |

The range approaches ±12 dB only from ≈ 47 kΩ: the 10 kΩ slider and the gyrator's series resistance limit it. Three candidates were then simulated in full.

![Graphic EQ bands](img/frontend-round1/geq/01_bands.png)

**Each band at full boost** (cut is symmetric within 0.06 dB). f0 error against the nominal band, gain, Q measured 3 dB inside the peak:

| Band | 3 kΩ: error, gain, Q | 10 kΩ | 47 kΩ |
| --- | --- | --- | --- |
| 31.5 Hz | −13.5 %, 9.16 dB, 1.49 | −20.0 %, 12.36 dB, 1.38 | −24.9 %, 13.66 dB, 1.21 |
| 63 Hz | −1.5 %, 8.62, 1.32 | −4.3 %, 11.63, 1.43 | −6.1 %, 13.18, 1.45 |
| 125 Hz | +0.5 %, 8.14, 1.44 | −1.0 %, 10.89, 1.59 | −2.0 %, 12.33, 1.64 |
| 250 Hz | −2.4 %, 7.94, 1.56 | −2.9 %, 10.61, 1.75 | −3.3 %, 12.04, 1.82 |
| 500 Hz | −0.5 %, 8.03, 1.47 | −1.1 %, 10.75, 1.67 | −1.4 %, 12.21, 1.75 |
| 1 kHz | −1.5 %, 7.82, 1.56 | −1.9 %, 10.41, 1.77 | −2.1 %, 11.79, 1.84 |
| 2 kHz | +3.5 %, 7.90, 1.35 | +3.1 %, 10.50, 1.53 | +2.8 %, 11.88, 1.60 |
| 4 kHz | +3.1 %, 7.68, 1.38 | +2.9 %, 10.14, 1.55 | +2.7 %, 11.42, 1.62 |
| 8 kHz | +7.7 %, 7.80, 1.24 | +8.7 %, 10.30, 1.37 | +9.0 %, 11.60, 1.42 |
| 16 kHz | +9.1 %, 8.08, 1.29 | +14.3 %, 10.79, 1.30 | +17.9 %, 12.17, 1.26 |
| **Bands meeting** f0 ±5 % / gain 11–13 dB / Q 1.44–2.16 | 7 / 0 / 5 | 7 / 2 / 6 | 6 / 8 / 7 |

The end bands move outward as the resistor grows: the 31.5 Hz band falls to 24 Hz and the 16 kHz band rises to 19 kHz at 47 kΩ. The §4.4 cell values were calculated for an ideal gyrator alone; the slider and the boost/cut network load them.

![Graphic EQ slider law](img/frontend-round1/geq/02_slider_law.png)

**Slider law (1 kHz band).** Gain at 0 / 0.1 / 0.2 / 0.3 / 0.4 of travel: 3 kΩ −7.8 / −4.0 / −2.4 / −1.4 / −0.6 dB; 47 kΩ −11.8 / −6.4 / −3.9 / −2.3 / −1.1 dB (symmetric for boost). Half the range sits in the last 10 % of travel at each end, so the middle of the slider does little.

**Flat EQ against bypass (HW-EQ-102).** Within 0.0012 dB from 20 Hz to 20 kHz for every candidate: meets. Above the audio band the 3 kΩ candidate peaks +1.45 dB; the −3 dB point is 5.8 MHz (10 kΩ) and 1.1 MHz (47 kΩ).

**Combinations and headroom** at the 2.83 V peak maximum input (HW-GAIN-001: ≥ 2.5 dB below the op-amp limits). The worst op-amp is always the summing amplifier's output:

| Setting | 3 kΩ: max gain, margin | 10 kΩ | 47 kΩ |
| --- | --- | --- | --- |
| Flat | 0 dB, 15.3 dB | 0 dB, 15.3 dB | 0 dB, 15.3 dB |
| 1 kHz band at full boost | +7.8 dB, 7.5 dB | +10.4 dB, 4.9 dB | +11.8 dB, 3.5 dB |
| Worst adjacent pair (31.5 + 63 Hz) at full boost | +11.7 dB, 3.5 dB | +17.3 dB, −2.1 dB | +19.9 dB, −4.7 dB |
| Pair 8 + 16 kHz | +10.7 dB, 4.6 dB | +15.1 dB, 0.2 dB | +17.6 dB, −2.3 dB |
| All sliders at full boost | +14.4 dB, 0.8 dB | +23.7 dB, −8.4 dB | +36.5 dB, −21.2 dB |
| All sliders at full cut | −14.4 dB | −23.7 dB | −36.6 dB |

Spec §4.7 already notes that adjacent boosted bands can use up the margin. The gyrators never limit: their outputs stay small.

**L/R tracking (HW-EQ-002, ≤ 1 dB).** The two gangs of one slider offset by 2 % (5 %) of travel, worst difference 20 Hz–20 kHz on the 1 kHz band: 3 kΩ 1.13 (2.37) dB, 10 kΩ 1.42 (3.01) dB, 47 kΩ 1.58 (3.34) dB, always at the full-cut end where the law is steepest. The requirement needs a gang-tracking tolerance from the slider's datasheet to be checked properly; with 2 % it fails.

![Graphic EQ noise](img/frontend-round1/geq/03_noise.png)

| Check | 3 kΩ | 10 kΩ | 47 kΩ | Requirement |
| --- | --- | --- | --- | --- |
| Noise at the EQ output, flat, A-weighted | 3.20 µV | 10.11 µV | 46.60 µV | ≤ 17 µV(A) for the front end (Spec §4.8) |
| Noise, all sliders boosted | 15.2 µV | 86.2 µV | 1390 µV | — |
| Input impedance, minimum 20 Hz–20 kHz (flat / all cut) | 5.18 / 3.57 kΩ | 12.2 / 10.5 kΩ | 49.2 / 47.5 kΩ | Stage 2's load |
| Square wave, flat: overshoot | 0.98 % | 0.49 % | 0 % | — |
| Square wave, all boosted: ringing | 2.3 MHz, decaying over ≈ 6 µs | 0.77 MHz, 2 cycles | none | — |
| Output offset (models) | 0.63 mV | 1.86 mV | 8.36 mV | — |
| Supply rejection V+ at 1 kHz / 100 kHz / 500 kHz | −78 / −38 / −24 dB | −68 / −28 / −15 dB | −55 / −15 / −2 dB | For the power-supply design |
| THD, flat, 2.83 V peak, 1 kHz and 20 kHz | < 0.0001 % (floor) | < 0.0001 % (floor) | < 0.0001 % (floor) | HW-FE-001 (0.002 %) |
| THD, 1 kHz band at full boost (output 6.9 / 9.4 / 11.0 V peak) | 0.00011 % | 0.00012 % | 0.00013 % | HW-FE-001 |
| SMPTE IMD, flat | < 0.0003 % (floor) | < 0.0003 % (floor) | < 0.0003 % (floor) | HW-FE-002 |

![Graphic EQ square wave](img/frontend-round1/geq/04_square.png)

**Ringing.** With every slider boosted the 3 kΩ and 10 kΩ candidates ring well above the audio band (2.3 MHz and 0.77 MHz) and the ringing decays: the circuit is stable in the model but with little margin in that setting. The stability of gyrators with layout parasitics is already open in Spec §7.4.

**The trade-off.** The range and Q need a large boost/cut resistor (47 kΩ); the noise, the headroom with several bands boosted and the stability margin need a small one (3 kΩ). No candidate meets every requirement with the §4.4 cells; the cells and the slider value would have to change together (round 2).

## 5. Stage 3 — parametric EQ

![Parametric EQ ranges](img/frontend-round1/peq/01_ranges.png)

**Frequency and gain ranges** (one band at full boost, the others flat; Q pot in the middle). Cut mirrors boost within 0.04 dB.

| Band | Required | Frequency pot at 0 / 0.5 / 1: measured f0 (calculated) | Gain at 0 / 0.5 / 1 | Status |
| --- | --- | --- | --- | --- |
| Low | 20–400 Hz | 20.9 (20.2) / 41.3 (38.5) / 479 (416) Hz | +12.14 / +12.30 / +11.74 dB | Meets |
| Mid | 200 Hz–5 kHz | 193 (204) / 422 (394) / 4398 (5441) Hz | +13.81 / +14.00 / +17.85 dB | **Fails**: top 4.4 kHz; gain up to +17.9 dB |
| High | 1–20 kHz | 789 (1010) / 1668 (1926) / 20590 (20805) Hz | +19.87 / +13.29 / +12.25 dB | **Fails**: bottom 789 Hz; gain up to +19.9 dB |

Each filter alone sits on its calculated frequency (within 0.3 %, measured in the Q study below); the measured curve moves because the bands share the summing node. A flat band's filter still receives the difference between the input and the output whenever another band changes the output, so a boosted band near another band's frequency is pushed further. HW-PEQ-002 (±12 dB) is met only by the low band.

![Parametric EQ Q](img/frontend-round1/peq/02_q.png)

**Q** (full boost, frequency pot in the middle):

| Band | Q pot | Filter Q (calculated) | Boost-curve Q, 3 dB inside the peak | Curve gain |
| --- | --- | --- | --- | --- |
| Low | 0 / 0.5 / 1 | 0.52 / 0.55 / 5.37 (0.52 / 0.55 / 5.40) | 1.89 / 1.97 / 20.3 | +12.30 / +12.30 / +12.22 dB |
| Mid | 0 / 0.5 / 1 | 0.52 / 0.55 / 5.39 | 2.11 / 2.22 / 25.0 | +14.01 / +14.00 / +13.90 dB |
| High | 0 / 0.5 / 1 | 0.52 / 0.55 / 5.43 | 1.98 / 2.08 / 22.1 | +13.31 / +13.29 / +13.02 dB |

The filters meet HW-PEQ-002's 0.5–5 exactly; the audible boost curve is 4–5 times narrower than the filter Q. Which one HW-PEQ-002 means is open. The Q pot is a 500 kΩ linear rheostat, so Q stays near 0.5 for most of the travel and rises steeply at the end.

**Flat against bypass (HW-EQ-102).** Within 0.008 dB for every frequency and Q position: meets. The parametric EQ inverts the signal (180° at 1 kHz), the graphic EQ and bypass do not, so the absolute polarity changes with the mode.

**Headroom** at the 2.83 V peak maximum input. The summing amplifier's output limit (16.4 V) gives 15.3 dB minus the gain, so from the peak gains above: low band at full boost 3.0 dB, high band (middle) 2.0 dB, mid band (middle) 1.3 dB, mid band at its top end −2.6 dB, high band at its bottom end −4.6 dB. HW-GAIN-001 (≥ 2.5 dB) is met only by the low band. With several bands boosted (AC sweep, 40 points per decade, which can miss the narrowest peaks):

| Setting | Max gain | Worst op-amp, peak | Margin |
| --- | --- | --- | --- |
| All boosted, frequency pots at 0, Q min | +18.7 dB | Low-band SVF input amp, 46 V | −8.9 dB |
| All boosted, frequency pots at 0.5, Q min | +18.9 dB | Low-band SVF input amp, 47 V | −9.1 dB |
| All boosted, frequency pots at 1, Q min | +30.5 dB | Low-band SVF input amp, 181 V | −20.7 dB |
| All boosted, Q max (any frequency) | +10.7 to +12.0 dB | Summing amp | 3.2–4.5 dB |
| Low at its top + mid at its bottom (overlap), boosted | +9.6 dB | Mid-band SVF input amp, 12.5 V | 2.5 dB |
| All cut, Q min | −18.8 to −30.5 dB | SVF input amp, 5.4 V | 9.8 dB |

**L/R tracking (HW-EQ-002, ≤ 1 dB)**, mid band, two gangs offset by 2 % (5 %) of travel:

| Control | 2 % offset | 5 % offset | Worst position |
| --- | --- | --- | --- |
| Gain pot | 0.94 dB | 2.21 dB | Full cut |
| Frequency pot | 12.5 dB | 23.5 dB | Near the top (0.82–0.95) |
| Q pot | 1.63 dB | 9.79 dB | Near maximum Q (0.95) |

The frequency pot is linear in the integrators and f0 ∝ 1/R, so f0 runs from 1.6 kHz to 4.5 kHz over the last 10 % of travel; a small gang offset then shifts one channel's peak far from the other's. The Q pot behaves the same way near maximum Q.

![Parametric EQ noise](img/frontend-round1/peq/03_noise.png)

| Check | Result | Requirement | Status |
| --- | --- | --- | --- |
| Noise at the EQ output, A-weighted | Flat 6.12 µV; mid band boosted 6.84 µV; all boosted 11.8 µV (Q max 13.6 µV) | ≤ 17 µV(A) | Meets |
| Input impedance (Stage 2's load) | 1.43 kΩ flat; 361 Ω at 474 Hz all boosted; 1.37 kΩ all cut | — | Heaviest load on Stage 2 |
| −3 dB frequency, peaking (flat) | Beyond 10 MHz; +8.9 dB at 9.5 MHz | — | **Open** |
| Square wave, flat / all boosted at Q max | 2.2 % / 0.5 % overshoot; ringing at 9.6 MHz in both | — | **Open** |
| Output offset | −1.48 mV | — | — |
| Supply rejection V+ at 1 kHz / 100 kHz / 500 kHz | −90 / −33 / −19 dB | — | For the power-supply design |
| THD, flat, 2.83 V peak, 1 kHz and 20 kHz | < 0.0001 % (floor) | HW-FE-001 | Meets |
| THD, mid band at full boost at its f0 (394 Hz), 13.5 V peak out | 0.00047 % | HW-FE-001 (0.002 %) | Meets |
| SMPTE IMD, flat | < 0.0003 % (floor) | HW-FE-002 | Meets |
| Op-amp sections, stereo | 20 | ≤ 20 (HW-PEQ-005) | Meets |

![Parametric EQ square wave](img/frontend-round1/peq/04_square.png)

**Stability.** The flat response rises 8.9 dB at 9.5 MHz and the square wave rings at the same frequency: the summing stage (OPA1612, with the three boost/cut pots and band returns on its inverting node) has a small phase margin. It does not show in the audio band (flat within 0.07 dB to 1 MHz), but layout capacitance would reduce the margin further.

## 6. Model limits and round 2

**Limits of this round.**

- Each stage is driven by an ideal source and loaded by a lumped load; the interaction between stages (Stage 2's output impedance against the EQ inputs, the EQ outputs against the pad) is not in these results.
- Pot gangs are modelled as ideal resistors with an offset in travel; real tracking tolerances come from the part chosen (DEC-14, DEC-15).
- The OPA1642 model fails to find an operating point at many parametric-EQ settings; the aids in §0 were needed, and one of 41 tracking positions is missing.
- THD and IMD below ≈ 0.0001 % (THD) and 0.0003–0.0005 % (IMD) cannot be resolved by this method; every result at the floor meets the 0.002 % allowances with margin.
- No layout parasitics; the stability findings (§4, §5) are from the models alone.

**Decisions for the designer before round 2** (data only; nothing has been changed in the hardware documents):

1. HW-IN-001: state the frequency for Z_in ≥ 100 kΩ, or reduce the 220 pF filter capacitor (§2).
2. Jack Rf = Rg value (§2).
3. Calc §5.1 front-end clip level: 15.5 V does not hold for OPA1642 followers (+13.5 V) (§2).
4. HW-EQ-103: whether "equal load in every mode" must include the pad (§3).
5. Graphic EQ: the boost/cut resistor and the §4.4 cell values (range, end-band f0, Q, noise and headroom pull in opposite directions); slider law and tracking tolerance (§4).
6. Parametric EQ: band interaction (gain and f0 shift), mid-band top and high-band bottom ranges, Q definition for HW-PEQ-002, frequency- and Q-pot tapers, headroom with a boosted band, polarity, and the summing stage's stability margin (§5).
7. Stage 2: its load if the parametric EQ's input impedance stays near 361 Ω, and its stability with capacitive load (oscillates from 1 nF) (§3).
