# Hi-Fi Stereo Amplifier — Hardware Design Calculations Rev. 0.2.1

Oct 30, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. This is the first issue of this document.

## 0. Purpose and conventions

This document holds every derivation behind the numbers in the *Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.4* (what) and *Hardware Specifications Rev. 0.4* (how). Each section gives the formula, its inputs, the result and the requirement it supports, so any value can be re-checked or recomputed when an input changes. Nothing here has been simulated or measured; the results are design estimates to be confirmed by SPICE and on the bench.

Every input is tagged with its source:

| Tag | Meaning |
| --- | --- |
| **REQ** | A decided requirement value |
| **DS** | Read from a datasheet in `docs/datasheets/` (IRFP240, IRFP9240: Vishay; BD139: onsemi BD135/D; TL431: SLKOR, SOT-23) |
| **DS-curve** | Read by eye from a typical-characteristics graph; lower accuracy |
| **Rev. 2.0** | Carried over from the original amplifier specification or the first prototype |
| **Assumption** | An engineering estimate, to be replaced by a measured or selected value |

**Changes in Rev. 0.2.1:** new §10.1 with the mains-input figures (input power and current, inrush, X-capacitor discharge, earth leakage) kept as input data for the power-supply stage, after the protection layer was removed for redesign (CR-22). No other value changed.

**Changes in Rev. 0.2:** §9.4–§9.5 updated for DEC-25: the flat part of the bias network is a TL431, with its values checked against its datasheet (SLKOR TL431, SOT-23); select-on-test table with tolerance spread; industrial temperature grade and no capacitor across the bias network required; the drift of the actual VAS current source is derived; drivers are confirmed on the PCB, with two alternative pairs.

**Changes in Rev. 0.1:** first issue. Collects the calculations behind CR-18 (output power, Class A), CR-19 (gain structure), CR-20 (noise and distortion budget) and CR-21 (thermal design and bias network), plus the earlier slew-rate, power-supply, EQ and RF-filter figures.

## 1. Output power, voltage and current (REQ-02, REQ-03)

For a sine wave into a resistive load R\_L:

V\_RMS = √(P · R\_L)  V\_peak = √2 · V\_RMS  I\_peak = V\_peak / R\_L

| Case | V\_RMS | V\_peak | I\_peak |
| --- | --- | --- | --- |
| 10 W into 8 Ω (REQ-02) | 8.94 V | 12.65 V | 1.58 A |
| 20 W into 4 Ω (REQ-03) | 8.94 V | 12.65 V | 3.16 A |

The 4 Ω figure is twice the 8 Ω figure because the same voltage swing drives twice the current into half the impedance.

**Headroom (CR-18).** With the ±28 V rails (Rev. 2.0), the output can swing ≈ 20 V peak (28 V minus ≈ 8 V of gate-drive, source-resistor and driver drops; Rev. 2.0 design, to be confirmed by simulation, RISK-06):

- Maximum power: 20² / (2 · 8) = 25 W into 8 Ω; 20² / (2 · 4) = 50 W into 4 Ω (5 A peak).
- Headroom above rated power: 20 · log₁₀(20 / 12.65) = **4.0 dB**.

**Loudness reference (used to choose the rated power).** Sound pressure at the listener:

SPL = S + 10 · log₁₀(P / 1 W) − 20 · log₁₀(d / 1 m)

With S = 87 dB/W/m (Assumption: typical bookshelf speaker) and d = 2.5 m (Assumption):

| Power | 1 W | 5 W | 10 W | 25 W |
| --- | --- | --- | --- | --- |
| Peak SPL at the listener | 79 dB | 86 dB | 89 dB | 93 dB |

## 2. Class A region (REQ-04)

In a push-pull output stage both devices conduct while the load current stays below twice the idle current I\_q. The largest sine that stays in Class A therefore has I\_peak = 2 · I\_q:

P\_A = (2 · I\_q)² · R\_L / 2 = **2 · I\_q² · R\_L**

| I\_q | Class A into 8 Ω | Class A into 4 Ω |
| --- | --- | --- |
| 450 mA (REQ-04) | 3.24 W | 1.62 W |
| 750 mA (Rev. 2.0, check) | 9.0 W | 4.5 W |

The Rev. 2.0 figure (Class A to 9 W at 750 mA) agrees with the formula.

## 3. Slew rate (REQ-06, HW-OPA-001, HW-SYS-008)

The slope of a sine wave is largest at its zero crossing:

SR\_min = 2π · f · V\_peak

| Stage | V\_peak | at 20 kHz | at 100 kHz | Requirement and margin |
| --- | --- | --- | --- | --- |
| Front end, ±17 V rails | 15.5 V (§5.1) | 1.95 V/µs | 9.74 V/µs | HW-OPA-001: ≥ 10 V/µs |
| Stage 4, full ±28 V swing | 20 V | 2.51 V/µs | 12.57 V/µs | REQ-06: 40 V/µs, 3.2× margin |
| Whole system | 20 V | — | 12.57 V/µs | HW-SYS-008: ≥ 25 V/µs (2× the need) |

## 4. Input RF filter (HW-IN-001)

f\_c = 1 / (2π · R · C) = 1 / (2π · 1 kΩ · 220 pF) = **723 kHz** (Rev. 2.0 values), far above the audio band and the 100 kHz bandwidth target.

## 5. Gain structure and signal levels (CR-19, HW-GAIN)

### 5.1 Front-end headroom (HW-GAIN-001)

- Front-end clipping level: V\_clip ≈ V\_rail − 1.5 V = 17 − 1.5 = **15.5 V peak** (≈ 11.0 V RMS). The 1.5 V allowance is an Assumption, conservative against the OPA1612's ≈ 0.6 V swing to the rails into 2 kΩ (DS, TI product page).
- Worst signal: 2 V RMS source (REQ: HW-IN-003) × unity front end × 12 dB EQ boost: 2 · 10^(12/20) = 7.96 V RMS = **11.26 V peak**.
- Margin: 20 · log₁₀(15.5 / 11.26) = **2.8 dB** (requirement ≥ 2.5 dB).

For comparison, the earlier ±15 V rails (13.5 V peak) gave 1.6 dB, and the Rev. 2.0 preamp gain of ×3 limited the source to 13.5 / √2 / 3 / 3.98 = 0.80 V RMS (finding F-03).

### 5.2 Stage 4 gain (HW-GAIN-003)

- 26 dB → G = 10^(26/20) = **19.95 ≈ 20** (Rev. 2.0: 16, 24.08 dB). In a non-inverting feedback stage G = 1 + R\_f / R\_g, so R\_f / R\_g changes from 15 to 19.
- Input for rated power: 8.94 V / 19.95 = **0.448 V RMS**.
- Input at the swing limit (20 V peak = 14.14 V RMS): 14.14 / 19.95 = **0.709 V RMS**.

### 5.3 Pad before the volume control (HW-GAIN-004)

The pad is a divider whose lower leg is in parallel with the volume pot (50 kΩ, Assumption from the 12.5 kΩ worst-case source impedance in Spec §7.3):

R\_sh′ = R\_sh ∥ R\_pot = 1.0 kΩ ∥ 50 kΩ = 980 Ω  ratio = R\_sh′ / (R\_s + R\_sh′)

| Quantity | Formula | Value (R\_s = 3.0 kΩ, R\_sh = 1.0 kΩ) |
| --- | --- | --- |
| Ratio | 980 / (3000 + 980) | 0.246 → **−12.2 dB** |
| Output impedance | R\_s ∥ R\_sh′ | 739 Ω |
| Load on the EQ outputs and Stage 2 | R\_s + R\_sh′ | 3.98 kΩ |
| Peak current at full EQ boost | 11.26 V / 3.98 kΩ | 2.8 mA |

Levels with a 2 V RMS source, flat EQ, volume at maximum:

- Nominal −12 dB: 2 · 0.251 = 0.502 V RMS → × 19.95 = 10.0 V RMS → **12.6 W into 8 Ω**, ≈ 3 dB below the 25 W swing limit.
- With the E24 values (−12.2 dB): 9.83 V RMS → 12.1 W.
- Rated 10 W is reached at a volume setting of 20 · log₁₀(0.448 / 0.502) = **−1.0 dB**.

### 5.4 Jack gain and DAC pad (HW-IN-014, HW-DAC-003)

- Jack stage ×2 (R\_f = R\_g): 20 · log₁₀(2) = **+6.0 dB**, so a 1 V RMS portable source reaches 2 V RMS.
- DAC pad: 2.1 V RMS full scale (DS, PCM5102A product page) → 2.0 V RMS: ratio 2.0 / 2.1 = 0.952 = **−0.42 dB**. Starting values 100 Ω series / 2.0 kΩ shunt: 2000 / 2100 = 0.952.

## 6. Noise budget (HW-SYS-001 … 003)

- Allowed total noise at the speaker for SNR = 100 dB(A) referred to 10 W / 8 Ω: 8.94 V × 10^(−100/20) = **89.4 µV(A)**.
- Residual allocation (output buffer + Stage 4, HW-SYS-003): 30 µV(A).
- Remainder for the front end, EQ and pad (noise adds as root-sum-of-squares): √(89.4² − 30²) = **84.3 µV(A)** at the speaker.
- Gain from the EQ output to the speaker at maximum volume: pad × Stage 4 = 0.251 × 19.95 = 5.01 (+14 dB).
- Allowed noise at the EQ output: 84.3 / 5.01 = **16.8 µV(A)** (the tightest figure, RISK-11).

Audibility check: noise power into 8 Ω is (89.4 µV)² / 8 Ω = 1.0 × 10⁻⁹ W; with the §1 loudness formula this is 87 − 90 − 8 = **−11 dB SPL** at the listener, below the threshold of hearing.

## 7. Distortion allocation (HW-SYS-004 … 007)

Each whole-system limit is the worst-case linear sum of the power-stage limit and the front-end limit (both distortions assumed to add in phase):

| Measure | Power stage | Front end | Whole system |
| --- | --- | --- | --- |
| THD+N, 1 kHz, 10 W / 8 Ω | 0.005 % | 0.002 % | 0.007 % |
| THD+N, 20 Hz–20 kHz | 0.010 % | 0.002 % | 0.012 % |
| SMPTE IMD | 0.010 % | 0.002 % | 0.012 % |
| CCIF IMD | 0.005 % | 0.002 % | 0.007 % |

## 8. Thermal design (CR-21, HW-THM)

### 8.1 Inputs

| Input | Value | Source |
| --- | --- | --- |
| Rails ±V\_PA = V\_cc | 28 V | Rev. 2.0 |
| Idle current I\_q | 0.45 A per channel | REQ-04 |
| Source resistors R\_S | 0.33 Ω | Rev. 2.0 |
| Output devices | 1 × IRFP240 + 1 × IRFP9240 per channel | Rev. 2.0 |
| Junction-to-case R\_thJC | ≤ 0.83 °C/W (both parts) | DS |
| Case-to-heatsink R\_thCS | 0.24 °C/W bare and greased (DS); **0.5 °C/W with an insulating pad** | DS / Assumption |
| Maximum junction temperature | 150 °C (both parts); design limit 125 °C | DS / REQ (HW-THM-004) |
| Maximum power dissipation | 150 W at T\_C = 25 °C, derating 1.2 W/°C (= 1 / 0.83) | DS |
| Ambient | 35 °C maximum | REQ (HW-THM-001) |
| Normal heatsink limit / cut-off | 55 °C / 65 °C ± 3 °C | REQ (HW-THM-003/005) |

The TO-247 tab is the drain, at ±V\_PA, so an insulating pad is needed on a shared heatsink; this is why R\_thCS is taken as 0.5 °C/W instead of the datasheet's 0.24 °C/W.

### 8.2 Output-stage dissipation model

For a load current i(t) = I\_p · sin(ωt) and output voltage v(t) = I\_p · R\_L · sin(ωt), the device currents in a class AB push-pull stage are:

- while |i| ≤ 2 · I\_q (Class A region): i\_N = I\_q + i/2, i\_P = I\_q − i/2
- beyond that: the conducting device carries |i|, the other carries 0

Each device dissipates the average of (supply-to-output voltage) × (its current):

P\_N = ⟨(V\_cc − v) · i\_N⟩  P\_P = ⟨(V\_cc + v) · i\_P⟩  P\_channel = P\_N + P\_P

The drop across R\_S is neglected (0.45² × 0.33 = 0.07 W per resistor at idle). The averages were evaluated numerically over one cycle (2000 points). Results per channel:

| Condition | P\_channel | Per device |
| --- | --- | --- |
| Idle: 2 · V\_cc · I\_q | 25.2 W | 12.6 W |
| 1 W into 8 Ω | 24.2 W | 12.1 W |
| 1.25 W into 8 Ω (music, 1/8 of rated) | 23.9 W | 12.0 W |
| 10 W into 8 Ω | 22.9 W | 11.4 W |
| 2.5 W into 4 Ω (music, 1/8 of rated) | 24.3 W | 12.2 W |
| 20 W into 4 Ω | 38.7 W | 19.3 W |
| Worst case: 4 Ω at 17.4 V peak (≈ 38 W output) | **41.4 W** | 20.7 W |

Into 8 Ω the maximum is at idle: with this much bias, delivering power to the load lowers the stage's own dissipation. Cross-check against the Class B textbook maximum, 2 · V\_cc² / (π² · R\_L) = 19.9 W (8 Ω) and 39.7 W (4 Ω): the 4 Ω worst case above is close to it, as expected once the output leaves the Class A region.

### 8.3 Thermal chain and heatsink size

T\_heatsink = T\_ambient + P\_total · R\_thSA  T\_junction = T\_heatsink + P\_device · (R\_thJC + R\_thCS)

With R\_thJC + R\_thCS = 0.83 + 0.5 = 1.33 °C/W. Sizing at the design point (idle, both channels, P\_total = 50.4 W):

R\_thSA ≤ (55 − 35) / 50.4 = **0.40 °C/W** (one shared heatsink, natural convection)

Two separate heatsinks would each need ≤ 0.80 °C/W, but HW-THM-002 requires one shared heatsink.

### 8.4 Temperatures with R\_thSA = 0.40 °C/W

| Condition | P\_total (both channels) | Heatsink at 35 °C | Heatsink at 25 °C | Hottest junction |
| --- | --- | --- | --- | --- |
| Idle | 50.4 W | 55.2 °C | 45.2 °C | 55.2 + 12.6 × 1.33 = 72 °C |
| 10 W into 8 Ω | 45.8 W | 53.3 °C | 43.3 °C | — |
| Music into 4 Ω | 48.6 W | 54.4 °C | 44.4 °C | — |
| 20 W into 4 Ω, continuous sine | 77.4 W | 66.0 °C: **inside the 62–68 °C trip band** | 56.0 °C | — |
| Worst-case 4 Ω sine | 82.8 W | 68.1 °C: cut-off trips | 58.1 °C | — |
| At the latest trip (65 + 3 = 68 °C), worst device power | — | 68 °C | — | 68 + 20.7 × 1.33 = **95.5 °C** |

- Device power allowed at the latest trip (68 °C heatsink) for a 125 °C junction: (125 − 68) / 1.33 = 42.9 W, against 20.7 W worst case.
- Continuous full-power sine into 4 Ω at 35 °C ambient exceeds 55 °C and reaches the trip band, so REQ-03 and HW-DIST-003 are measured at a 25 °C lab ambient (Hardware Requirements §4.12).
- Cut-off margin: normal maximum 55 °C, earliest trip 65 − 3 = 62 °C, so **7 °C margin** (it was 2 °C with a 60 °C cut-off); a thermostat with ≤ ±3 °C tolerance is still required (RISK-12).

### 8.5 Safe operating area

The datasheet SOA graphs (Fig. 8) show only 10 µs … 10 ms pulse lines at T\_C = 25 °C and no DC line, so continuous linear operation is limited by the thermal rating:

P\_allowed = (150 °C − T\_C) / 0.83 °C/W

- Worst instantaneous point into 4 Ω: at v = V\_cc / 2 = 14 V, i = 14 / 4 = 3.5 A, P = 14 × 3.5 = **49 W** at V\_DS = 14 V.
- Case temperature at the latest trip (68 °C heatsink) with the worst average device power: T\_C ≈ 68 + 20.7 × 0.5 = 78 °C.
- Treating the 49 W peak as DC (conservative; a 20 Hz half-cycle lasts 25 ms): T\_J ≈ 78 + 49 × 0.83 = **119 °C** < 125 °C. This is the tightest junction figure in the design; the real value is lower because the peak lasts a fraction of the thermal time constant (Fig. 11).
- The worst point is at low V\_DS (14 V), where vertical MOSFETs are least exposed to linear-mode hot-spotting.

## 9. Bias network (CR-21, HW-THM-006)

### 9.1 Required bias voltage

The bias network sits between the two driver bases and sets both gates:

V\_bias = V\_GS,N + |V\_GS,P| + 2 · I\_q · R\_S + 2 · V\_BE,driver

| Term | Value | Source |
| --- | --- | --- |
| V\_GS,N at 0.45 A (IRFP240) | ≈ 4.7 V | DS-curve (Fig. 3, 25 °C) |
| \|V\_GS,P\| at 0.45 A (IRFP9240) | ≈ 4.3 V | DS-curve (Fig. 3, near the bottom of the graph) |
| 2 · I\_q · R\_S | 2 × 0.45 × 0.33 = 0.30 V | Rev. 2.0 / REQ |
| 2 · V\_BE,driver (TTC004B / TTA004B or MJE15032 / MJE15033 as emitter followers) | 2 × 0.65 = 1.3 V | Assumption (Rev. 2.0 topology) |
| **V\_bias, typical** | **10.6 V** | — |

Spread: V\_GS(th) is 2.0 … 4.0 V for both parts (DS), so each V\_GS can sit ≈ ±1 V from typical, and V\_bias must be adjustable over ≈ **8.6 … 12.6 V**.

### 9.2 Temperature coefficients

| Element | Coefficient | Source |
| --- | --- | --- |
| IRFP240 V\_GS at 0.45 A | ≈ −5 mV/°C | DS-curve (Fig. 3, 25 °C vs 150 °C; the curves cross near 7–8 A) |
| IRFP9240 \|V\_GS\| at 0.45 A | ≈ −3 mV/°C | DS-curve (Fig. 3; lowest plotted current ≈ 0.6 A) |
| MOSFET pair, total | **≈ −8 mV/°C** | Sum |
| BD139 V\_BE at 10 mA | (0.41 − 0.65) V / 125 °C = **−1.9 ≈ −2.0 mV/°C** | DS-curve (Fig. 4: 0.65 V at 25 °C, 0.41 V at 150 °C) |

The drivers sit on the PCB, not on the heatsink (confirmed for both driver pairs), so their V\_BE drift follows the slower air temperature inside the chassis and their own heating, and is not compensated; it is checked in the heat run.

### 9.3 Plain multiplier (why the first prototype misbehaved)

A single multiplier making the whole V\_bias: n = V\_bias / V\_BE = 10.6 / 0.65 = **16.3**.

- Its drift on the heatsink: 16.3 × (−2.0) = **−32.6 mV/°C**, four times the MOSFETs' −8 mV/°C.
- From 25 °C to 55 °C (Δ = 30 °C): the multiplier drops 0.98 V, the MOSFETs need 0.24 V less: **0.74 V excess**.
- Idle-current sensitivity: k = ΔI\_q / ΔV\_bias ≈ 0.5 A/V (Assumption: per device 1 / (1/g\_m + R\_S) with g\_m ≈ 1.5 S, and ΔV\_bias shared between the two gates). The excess removes ≈ 0.74 × 0.5 = **0.37 A** of the 0.45 A idle current.
- The trimmer covers the whole ±2 V spread at ×16, so each ohm moves the bias a lot, and changing the trimmer also changes the thermal compensation.

### 9.4 Two-part network

V\_bias = V\_T + V\_flat, with V\_T made by the BD139 multiplier on the heatsink and V\_flat by a temperature-flat element in series, carrying the whole VAS current I\_VAS = **6.5 mA** (Rev. 2.0, first prototype).

**Thermal part.** Multiplication needed to match the MOSFETs: n\_T = 8 / 2.0 = **4**, so V\_T = 4 × 0.65 = **2.6 V**.

- Divider current I\_d ≈ 10 % of I\_VAS = 0.65 mA (Assumption, keeps the BD139 current well defined).
- R2 (base–emitter) = V\_BE / I\_d = 0.65 / 0.65 mA = 1.0 kΩ; R1 (base–collector) = (n − 1) · R2 = 3.0 kΩ.
- Trim: R2 = 910 Ω fixed + 200 Ω rheostat, range 910 … 1110 Ω.

| R2 | n = 1 + R1/R2 | V\_T | Drift |
| --- | --- | --- | --- |
| 910 Ω (trimmer at 0) | 4.30 | 2.79 V | −8.6 mV/°C |
| 1000 Ω (mid) | 4.00 | 2.60 V | −8.0 mV/°C |
| 1110 Ω (trimmer at max) | 3.70 | 2.41 V | −7.4 mV/°C |

- Trim span: 2.79 − 2.41 = 0.39 V → ≈ 0.19 A total (≈ ±97 mA) at k = 0.5 A/V → ≈ **8 mA per turn** on a 25-turn trimmer.
- Fail-safe: with the wiper tied to one end, a lost wiper contact makes R2 = 1110 Ω (maximum), so n and V\_bias go to their minimum.

**Flat part (TL431, DEC-25).** A TL431 shunt reference in series under the multiplier holds

V\_flat = [V\_ref + (ΔV\_ref/ΔV\_KA) · (V\_flat − V\_ref)] · (1 + R\_a / R\_b) + I\_ref · R\_a

TL431 data (DS: SLKOR TL431, SOT-23, Ta = 25 °C):

| Parameter | Typ | Limits | Effect here |
| --- | --- | --- | --- |
| V\_ref | 2.50 V | 2.45 … 2.55 V (2 % rank; 1 % and 0.5 % ranks exist) | ±2 % on V\_flat (±0.16 V at 7.8 V), absorbed by the select-on-test R\_b |
| ΔV\_ref / ΔV\_KA (V\_KA = V\_ref … 10 V) | −1.0 mV/V | −2.7 mV/V max | Static: −17 mV typ (−45 mV max) at 7.8 V, absorbed by R\_b |
| I\_ref | 1.5 µA | 4 µA max | Static: +15 mV typ (+40 mV max) through R\_a = 10 kΩ |
| Minimum cathode current | 0.45 mA | 1.0 mA max | Met: ≈ 6 mA flows |
| Dynamic impedance Z\_KA (1 … 100 mA, f ≤ 1 kHz) | 0.15 Ω | 0.5 Ω max | A 1 mA change moves V\_flat by 0.15 … 0.5 mV |
| ΔV\_ref over 0 … 70 °C | 4.5 mV | 17 mV max | See §9.5 |
| Cathode voltage | — | 37 V absolute maximum | V\_KA ≈ 7.8 V |
| Power dissipation | — | 350 mW | ≈ 7.8 V × 6 mA = 47 mW |
| Operating temperature | — | **0 … 70 °C** | Too narrow for this location: see below |

With R\_a = 10 kΩ fixed and R\_b select-on-test (E24), typical values:

| R\_b | 7.5 k | 6.2 k | 5.6 k | 5.1 k | **4.7 k** | 4.3 k | 3.9 k | 3.6 k | 3.3 k |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V\_flat (typ) | 5.84 V | 6.54 V | 6.97 V | 7.40 V | **7.82 V** | 8.31 V | 8.90 V | 9.43 V | 10.06 V |
| V\_bias with V\_T = 2.6 V | 8.44 V | 9.14 V | 9.57 V | 10.00 V | **10.42 V** | 10.91 V | 11.50 V | 12.03 V | 12.66 V |
| V\_flat spread (V\_ref ±2 %, worst line regulation) | 5.71 … 5.96 | 6.39 … 6.68 | 6.81 … 7.12 | 7.23 … 7.56 | 7.63 … 7.99 | 8.11 … 8.50 | 8.69 … 9.10 | 9.20 … 9.65 | 9.81 … 10.29 |
| R\_a/R\_b divider current | 0.33 mA | 0.40 mA | 0.45 mA | 0.49 mA | 0.53 mA | 0.58 mA | 0.64 mA | 0.69 mA | 0.76 mA |

- The set covers the 8.6 … 12.6 V spread; 4.7 kΩ suits a typical pair. R\_b is chosen once per MOSFET pair, on the assembled board, so the TL431's own tolerance is absorbed together with the MOSFETs'.
- Cathode current: the whole 6.5 mA flows through the network in series, so I\_K = 6.5 mA − divider current ≈ **5.7 … 6.2 mA**, above the 1.0 mA maximum of the minimum-current specification.
- Fail-safe: an open R\_b leaves REF pulled to the cathode through R\_a, so the TL431 regulates at ≈ 2.5 V and the bias falls. An open R\_a or TL431 raises the bias, as an open element in any bias network does.
- **Temperature grade:** the datasheet part is rated 0 … 70 °C. The TL431 sits on the PCB near the drivers, in chassis air of up to ≈ 55 °C (35 °C ambient + ≈ 20 °C internal rise, Assumption), and self-heats by ≈ 47 mW × ≈ 300 °C/W ≈ +14 °C in SOT-23 (Assumption: typical SOT-23 thermal resistance; not given in this datasheet). That reaches ≈ 69 °C, at the edge of the rating, so an **industrial-grade (−40 … +85 °C) TL431** is required.
- **Stability:** this datasheet has no stability-versus-load-capacitance chart, so the design fits **no capacitor across the bias network**. A capacitor may be added only after checking it against a maker's datasheet that includes that chart.

### 9.5 Why not a resistor: VAS current-source drift (DEC-25)

A resistor in place of the TL431 would make V\_flat = I\_VAS · R\_flat, so any drift of I\_VAS with the air temperature inside the chassis would move the bias:

ΔV\_flat = V\_flat · α · ΔT\_air  ΔI\_q ≈ k · ΔV\_flat

The VAS current source is a BJT with a cascode, its base referenced to two diodes (Rev. 2.0, first prototype). The voltage across its emitter resistor and its drift are:

V\_RE = 2 · V\_D − V\_BE ≈ 0.65 V  dV\_RE/dT = 2 · (−2 mV/°C) − (−2 mV/°C) = −2 mV/°C

α = −2 mV/°C / 650 mV = **−0.31 %/°C** (the cascode improves the output impedance, not the drift)

- With a resistor (V\_flat = 7.8 V, ΔT\_air = 20 °C, Assumption): ΔV\_flat = 7.8 × (−0.0031) × 20 = −0.48 V → ΔI\_q ≈ −0.24 A, half the idle current. Not acceptable.
- A resistor would need α ≤ 0.05 %/°C (ΔI\_q ≈ 39 mA, 8.7 %), which only an LED- or Zener-referenced source approaches.
- With the TL431, V\_flat does not depend on I\_VAS: its dynamic impedance is 0.15 Ω typ, 0.5 Ω max (DS), so a 1 mA change moves V\_flat by 0.15 … 0.5 mV instead of 1.2 V through a 1.2 kΩ resistor.
- The TL431's own drift (DS: ΔV\_ref = 4.5 mV typ, 17 mV max over 0 … 70 °C), scaled by 1 + R\_a/R\_b = 3.13 at 7.8 V: 0.20 mV/°C typ, 0.76 mV/°C max. Over the 20 °C chassis rise: 4 … 15 mV → ΔI\_q ≈ **2 … 8 mA**, well inside ±45 mA. The I\_ref drift adds at most 1.2 µA × 10 kΩ = 12 mV over the same range.

### 9.6 Set-up value

Idle current read across one source resistor: V = I\_q · R\_S = 0.45 × 0.33 = **149 mV** (±10 %: 134 … 163 mV).

## 10. Power-supply budget (HW-PSU-001, Spec §9.1)

- Average current per rail at rated 20 W into 4 Ω, both channels: each rail delivers one half-wave per channel, whose average is I\_peak / π, so I\_avg = 2 · I\_peak / π = 2 × 3.16 / π = **2.01 A**; power from both rails 2.01 × 56 V = **113 W**.
- Idle: 2 channels × 0.45 A × 56 V = **50.4 W** (counted on top, conservative).
- Front end ≈ 6 W, digital and control ≈ 4 W (Assumptions, Spec §9.1).
- Total ≈ 113 + 50 + 10 = **173 ≈ 175 W**; rating ≥ 1.25 × total = **216 ≈ 220 W**.
- Peak current per rail at full ±28 V swing into 4 Ω: 2 channels × 20 V / 4 Ω = **10 A**.
- Converter loss at 90 % efficiency: 175 / 0.9 − 175 ≈ **20 W**.

### 10.1 Mains input (data for the power-supply stage)

These figures support the mains-input protections to be designed with the power supply (Hardware Specifications §9.5). They depend on the mains range (DEC-01) and on PFC (DEC-19), which are still open.

- Input power: 175 W / 0.90 = **194 W** at rated output; idle (50.4 W + ≈ 10 W) / 0.85 (Assumption: lower light-load efficiency) = **71 W**. The IEC 61000-3-2 harmonic limits apply above 75 W, so they apply at full power but not at idle.
- Input RMS current I = P\_in / (V\_mains · PF), with PF ≈ 0.95 with PFC and ≈ 0.6 without (Assumptions: typical values):

| Mains | With PFC | Without PFC |
| --- | --- | --- |
| 230 V | 0.89 A | 1.41 A |
| 120 V | 1.71 A | 2.70 A |
| 100 V (universal, low end) | 2.05 A | 3.24 A |

- Inrush (bulk capacitor charged from the mains peak at +10 %): I\_peak = V\_peak / R\_limit, energy E = ½ · C · V\_peak².

| Mains | Bulk capacitor (Assumption) | Peak, wiring only (≈ 0.5 Ω) | Peak with limiter | Energy in the limiter |
| --- | --- | --- | --- | --- |
| 230 V (V\_peak = 358 V) | 220 µF | ≈ 716 A | 10 Ω → 36 A | 14 J |
| 120 V (V\_peak = 187 V) | 470 µF | ≈ 373 A | 5 Ω → 37 A | 8 J |

- Inrush I²t with the limiter: I\_peak² · R · C / 2 = 36² × 10 Ω × 220 µF / 2 ≈ **1.4 A²s** (230 V); 37² × 5 Ω × 470 µF / 2 ≈ **1.6 A²s** (120 V).
- X-capacitor discharge (1 µF total, Assumption) from 264 V × √2 to 60 V in 1 s: R = t / (C · ln(373 / 60)) ≈ **540 kΩ**, dissipating ≈ 0.13 W at 264 V. The limit (voltage and time) must be confirmed in IEC 62368-1.
- Earth leakage of the Y capacitors: I = 2π · f · C · V = 2π × 60 Hz × 4.7 nF × 264 V ≈ **0.47 mA**, below the 3.5 mA Class I limit.

## 11. Graphic EQ gyrator cells (HW-EQ-010 … 013, Spec §4.4)

Each band is a series-resonant cell made from a capacitor C\_s and a gyrator-simulated inductor:

L\_eq = R1 · R2 · C1  f₀ = 1 / (2π · √(L\_eq · C\_s))  Q\_cell = √(L\_eq / C\_s) / R1

with R1 = 1 kΩ and R2 = 47 kΩ (Spec §4.4). Worked example, 1 kHz band (C\_s = 82 nF, C1 = 6.8 nF):

- L\_eq = 1 kΩ × 47 kΩ × 6.8 nF = 0.320 H
- f₀ = 1 / (2π · √(0.320 × 82 × 10⁻⁹)) = **983 Hz**
- Q\_cell = √(0.320 / 82 × 10⁻⁹) / 1 kΩ = **1.97**

The same formulas give the other nine rows of the Spec §4.4 table. The slider and summing resistances shift the effective Q, so the table values are starting points for SPICE.
