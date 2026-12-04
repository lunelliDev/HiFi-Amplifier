# Hi-Fi Stereo Amplifier — Application Note Rev. 0.2

**Designing a discrete 2 × 10 W integrated amplifier with Class A bias, analog equalisation and a control-only microcontroller**

| Item | Value |
| --- | --- |
| Document | Hi-Fi Stereo Amplifier — Application Note |
| Revision | 0.2 |
| Date | December 4, 2026 |
| Author | Cristian Camilo Osorio Mesa |
| Status | Summary of the design as it stands. Nothing has been built or measured. |

**Sources.** This note summarises the design documents; it adds no new design decisions and no new figures. Every value comes from:

- Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.82
- Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.821
- Hi-Fi Stereo Amplifier — Hardware Design Calculations Rev. 0.821
- Hi-Fi Stereo Amplifier — Stage 4 Connection Table Rev. 0.13 and Front-End Connection Table Rev. 0.8
- Hi-Fi Stereo Amplifier — Power Budget Rev. 0.3 and Power Tree Rev. 0.4
- Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 and Firmware Specifications Rev. 0.2
- Stage 4 Simulation Reports, Rounds 1–3, and the Front-End Simulation Report, Round 1

Where this note and a source document differ, the source document is right.

**How to read the status words.** *Designed in simulation* means the circuit values are set and checked in ngspice. That is design evidence, not verification. *Specified* means the requirements and parts are chosen but the circuit is not simulated as a whole. *Undesigned* means no circuit exists yet. No part of this product is called "verified" or "implemented" here, because none has been built.

---

## 1. Summary

The product is a 2.0 stereo integrated amplifier for domestic listening. It takes one of four sources (RCA, 3.5 mm jack, Bluetooth, optical S/PDIF), can equalise the signal in the analog domain, and drives one pair of passive 4 Ω or 8 Ω loudspeakers. The power stage gives ≥ 10 W per channel into 8 Ω and ≥ 20 W into 4 Ω. It runs in Class A up to ≈ 3.2 W into 8 Ω, with 450 mA of idle current per channel.

The design follows four rules:

1. **Fidelity before power.** The distortion target is THD+N ≤ 0.005 % at 10 W / 8 Ω for the power stage and ≤ 0.007 % for the whole chain. The whole-system SNR target is ≥ 100 dB(A).
2. **Discrete parts only.** The design uses individual ICs and discrete components. It uses no modules, development boards or open-frame supplies (CR-14, HW-CMP-001).
3. **The microcontroller is a control plane.** The MCU switches relays, reads control positions and draws a *calculated* EQ curve. It never touches audio samples and never sets an EQ parameter.
4. **Protection is hardware only.** No damage-preventing function depends on the firmware (FW-SCOPE-004).

The power amplifier (Stage 4) and all its protections are designed in simulation. The front end up to the EQ (inputs, Stages 1–2, graphic and parametric EQ, mode relays) is designed in simulation too. The output section (pad, volume, output buffer, mute) is partly specified. The digital-audio path, the display and the control electronics are specified or undesigned. The power supply is now a separate project, for which this amplifier is the customer.

---

## 2. The product at a glance

| Parameter | Target | Requirement |
| --- | --- | --- |
| Channels | 2.0, L and R independent at every stage | REQ-01 |
| Rated power | ≥ 10 W RMS/ch into 8 Ω; ≥ 20 W RMS/ch into 4 Ω, both channels driven | REQ-02, REQ-03 |
| Class A region | to ≈ 3.2 W into 8 Ω, idle current 450 mA per channel | REQ-04 |
| Power-stage THD+N | ≤ 0.005 % at 1 kHz, 10 W / 8 Ω; ≤ 0.01 % 20 Hz–20 kHz (80 kHz bandwidth) | REQ-07, HW-DIST-002 |
| Power-stage IMD | SMPTE ≤ 0.01 %, CCIF ≤ 0.005 % | REQ-11 |
| Whole system | SNR ≥ 100 dB(A) in every EQ mode; THD+N ≤ 0.007 %; slew rate ≥ 25 V/µs | REQ-12, HW-SYS-001 … 008 |
| Bandwidth | Stage 4: −3 dB from ≤ 0.1 Hz to > 100 kHz; whole amplifier: low corner ≤ 0.5 Hz | REQ-05 |
| Slew rate, Stage 4 | ≥ 40 V/µs (input filter bypassed) | REQ-06 |
| Output DC offset | ≤ ±5 mV | REQ-08 |
| Input impedance | ≥ 95 kΩ at 1 kHz, ≥ 30 kΩ up to 20 kHz | HW-IN-001 |
| Maximum input | 2 V RMS (RCA, DAC full scale); 1 V RMS (jack) | HW-IN-003 |
| Sources | RCA pair, 3.5 mm stereo jack, Bluetooth, optical S/PDIF | HW-IN-002, §4.3, §4.4 |
| Equalisation | Bypass; 10-band graphic EQ ±12 dB; 5-band parametric EQ ±12 dB, Q 0.5–5; position 4 (auto digital EQ) not implemented | REQ-10, HW-EQ, HW-PEQ |
| Environment | Indoor, 0–35 °C ambient, natural convection, no fan | HW-THM-001, HW-THM-003 |

---

## 3. System architecture

### 3.1 System block diagram

The whole system on one page: the two boards, the four zones of the main PCB, the supply networks and the control lines. Solid arrows carry audio, dashed arrows carry control or status, thick arrows carry power. Section 3.2 shows the audio path in detail.

```mermaid
flowchart LR
  MAINS([Mains]) ==> PSU

  subgraph PSUB[Power-supply PCB — separate project]
    PSU[LLC half-bridge ±28 V<br/>+ auxiliary flyback]
  end

  subgraph MAIN[Main PCB — two layers, parts on top]
    subgraph ZS[Zone S — sources]
      RCA[RCA inputs]
      OPT[Optical<br/>CS8416]
      BT[Bluetooth<br/>deferred, DEC-11]
      MUX[I²S mux<br/>SN74LVC157A]
      DAC[PCM5102A DAC<br/>+ level pad]
    end
    subgraph ZA[Zone A — analog front end, ±17 V]
      JACK[3.5 mm jack<br/>+6 dB stage]
      KIN{K-ANA / K-SRC}
      FE[Stage 1 Z-buffer<br/>Stage 2 preamp]
      EQ[Bypass · 10-band graphic EQ<br/>· 5-band parametric EQ]
      KEQ{K-GIN · K-PIN<br/>K-EQ2 · K-EQ1}
      OUT[−12 dB pad · volume<br/>· output buffer]
      KM{K-MUTE}
    end
    subgraph ZP[Zone P — power amplifier, L and R]
      P4[Stage 4<br/>26 dB, Class A to 3.2 W]
      PROT[Speaker protection<br/>DC · rails · delay · limiter]
    end
    subgraph ZD[Zone D — control, +3V3]
      MCU[MCU<br/>STM32G0C1ME]
      SENSE[2 × CD4097B<br/>25 sense positions]
      DRV[Relay coil drivers]
      DISP[Display<br/>CALCULATED curve]
      SELS[Source and<br/>EQ-mode selectors]
    end
  end

  HS[Heatsink<br/>65 °C thermostat]
  SPK([Loudspeakers])

  RCA --> KIN
  JACK --> KIN
  BT --> MUX
  OPT --> MUX
  MUX --> DAC --> KIN
  KIN --> FE --> EQ --> KEQ --> OUT --> KM --> P4 --> PROT --> SPK

  EQ -. ganged sense sliders / pots .-> SENSE -.-> MCU
  SELS -.-> MCU
  MCU -.-> DRV -.-> KIN
  DRV -.-> KEQ
  DRV -.-> KM
  MCU -. I2S_SEL .-> MUX
  MCU -. XSMT .-> DAC
  MCU -. control / reset .-> OPT
  MCU -. control / reset .-> BT
  MCU -. SPI .-> DISP
  PROT -. SPK_OFF · SPK_FAULT_L/R .-> MCU
  PROT -. PSU_OFF_N, latched .-> PSU
  HS -. enable .-> PSU

  PSU == "N1 ±V_PA ±28 V" ==> P4
  PSU == "±20 V → LDOs → N2 ±17 V" ==> ZA
  PSU == "N3 +12 V" ==> PROT
  PSU == "+6.5 V → LDO → N4 +3V3" ==> ZD
```

The MCU is a control plane only: no audio passes through it, it sets no EQ parameter and no damage-preventing protection depends on it (section 8). The protection in Zone P works on its own and only reports to the MCU; its single output outside the main board is the latched shutdown line `PSU_OFF_N` to the main converter. Zone S has its own local LDOs, fed from the supply (not drawn).

### 3.2 Signal chain

Every source ends up as a line-level analog signal at the same front end. All four sources therefore pass through the same buffer, preamp, EQ section and power amplifier. Each box below exists twice, once for L and once for R, except the shared ICs.

```mermaid
flowchart LR
  RCA[RCA pair] --> KANA{K-ANA}
  JACK[3.5 mm jack<br/>+6 dB stage] --> KANA
  BT[Bluetooth<br/>IS2083BM, deferred] --> MUX[I²S mux<br/>SN74LVC157A]
  OPT[Optical<br/>CS8416] --> MUX
  MUX --> DAC[PCM5102A DAC<br/>+ level pad]
  KANA --> KSRC{K-SRC}
  DAC --> KSRC
  KSRC --> S1[Stage 1<br/>Z-buffer ×1]
  S1 --> S2[Stage 2<br/>preamp ×1]
  S2 --> GEQ[10-band<br/>graphic EQ]
  S2 --> PEQ[5-band<br/>parametric EQ]
  S2 --> BYP[bypass]
  GEQ --> SEL{K-EQ2 / K-EQ1}
  PEQ --> SEL
  BYP --> SEL
  SEL --> PAD[−12 dB pad]
  PAD --> VOL[Volume]
  VOL --> BUF[Output buffer]
  BUF --> MUTE{K-MUTE}
  MUTE --> P4[Stage 4<br/>26 dB]
  P4 --> PROT[Speaker<br/>protection]
  PROT --> SPK[Loudspeakers]
```

The MCU sits outside this chain. It reads the source selector and the EQ-mode selector, then drives the relays, the I²S multiplexer and the DAC soft mute. It also reads the EQ control positions to draw the response curve.

### 3.3 Gain structure

The signal stays at line level through the front end and the EQ, where the noisy stages are. It is attenuated only after the EQ, so the EQ noise falls with the volume.

| Point | Flat EQ | +12 dB boost | Note |
| --- | --- | --- | --- |
| Source (RCA, jack after its +6 dB, DAC after its pad) | 2.0 V RMS | 2.0 V RMS | HW-IN-003 |
| After Stage 1 and Stage 2 (×1 each) | 2.0 V RMS | 2.0 V RMS | HW-GAIN-002 |
| After the EQ | 2.0 V RMS | 7.96 V RMS (11.3 V peak) | The front end clips at ≈ 15.5 V peak: ≈ 2.8 dB margin |
| After the −12 dB pad | 0.50 V RMS | 2.0 V RMS | HW-GAIN-004 |
| Stage 4 output (×19.2 from the buffer) | ≈ 9.6 V RMS, ≈ 11.5 W / 8 Ω | overdriven: turn the volume down ≈ 9 dB | 26 dB, HW-GAIN-003 |

The front end runs from ±17 V. That is the highest practical rail under the ±18 V rating of the op-amps.

### 3.4 Board partition

The design uses two boards (DEC-30). The **power-supply PCB** carries the switching supply in a grounded steel compartment, so the main board carries no mains voltage. The **main PCB** carries everything else. It has two layers, with components on the top side only, and is divided into four zones:

| Zone | Contents |
| --- | --- |
| **A — analog** | Jack and its +6 dB stage, input and mode relays, Stage 1, Stage 2, graphic and parametric EQ (sliders and pots mounted on the board), pad, volume, output buffer, K-MUTE, local ±17 V LDOs |
| **D — control** | MCU, display connector, sense multiplexers, relay coil drivers, LEDs, SWD/UART headers, local 3.3 V |
| **S — digital audio** | RCA inputs, TOSLINK receiver, CS8416, I²S mux, PCM5102A and its pad, local LDOs |
| **P — power amplifier** | Stage 4 L and R, speaker protection, speaker terminal blocks, power-supply connectors and the star point; output devices on the shared heatsink at the board edge |

The Bluetooth RF section is deferred, because the Bluetooth part may still change (DEC-11). Nothing that depends on the IS2083BM is designed.

### 3.5 Grounding and supply distribution

- Each zone's return (Zone A / signal ground `SGND`, load return `PGND`, Zone D, Zone S) reaches a single star point in Zone P on its own copper path. Load currents never flow through another zone's ground.
- Zone A gets pre-regulated ±20 V and makes ±17 V locally with low-noise LDOs, so no switching ripple reaches the final analog rails. Every op-amp package gets 100 nF plus 10 µF per rail. Each EQ block gets a ferrite-plus-capacitor branch filter.
- Relay coils run from the +6.5 V branch, never from an analog rail. Coil, LED and display return currents stay in the Zone D ground.

---

## 4. Analog front end

### 4.1 Inputs

| Item | RCA pair | 3.5 mm jack |
| --- | --- | --- |
| Connector | Rear panel, insulated; part not selected yet | Switchcraft 35RAPC2BH3, front panel (DEC-24), insulated |
| ESD | Nexperia PESD5V0G1BL per signal pin, at the connector (IEC 61000-4-2 level 4: ±8 kV contact / ±15 kV air) | Same |
| DC blocking | 4.7 µF polypropylene in series; with the 100 kΩ, −3 dB at 0.34 Hz | Same |
| RF filter | 1 kΩ + 220 pF | Same |
| Input impedance | 97.9–98.0 kΩ at 1 kHz, 31.5–32.3 kΩ at 20 kHz | Same |
| Gain | — | +6 dB stage (OPA1642, Rf = Rg = 1 kΩ 0.1 %), so a 1 V RMS jack source arrives at 2 V RMS |

**Source selection.** Two DPDT signal relays choose the source. K-ANA picks RCA or jack, then K-SRC picks that analog input or the DAC output. The de-energised state is analog (jack). All seven signal relays in the front end are **Omron G6K-2F-Y 5 VDC** (DEC-13): gold-alloy bifurcated crossbar contacts, fully sealed, 100 mW coil. Solid-state switches and rotary switches in the audio path were considered and rejected.

**Digital path (undesigned).** The Bluetooth receiver and the CS8416 S/PDIF receiver each produce I²S. An SN74LVC157A multiplexer selects one stream for a single PCM5102A DAC, followed by a level pad so that 0 dBFS = 2.0 V RMS. No ADC is in any implemented path.

### 4.2 Stage 1 (Z-buffer) and Stage 2 (preamp)

- **Stage 1** is an OPA1642 (JFET) follower with a 10 MΩ input bias resistor. The JFET input has negligible bias current, so it suits up to 100 kΩ of source impedance. Simulated: −0.009 dB, 0.72 µV(A).
- **Stage 2** is a separate OPA1612 follower (bipolar, lowest voltage noise, strong output). It drives either the selected EQ or the pad. Its output isolation network (R_iso 47 Ω, R_f 100 Ω, C_f 4.7 nF C0G) keeps it stable into 600 Ω … open circuit in parallel with 0–10 nF. Simulated: phase margin ≥ 67°, overshoot ≤ 15.8 % at 10 nF, gain within ±0.03 dB, noise 0.20 µV(A). A plain follower oscillated at ≥ 1 nF.
- The front end is DC-coupled from Stage 1 to the EQ. The worst-case DC at the Stage 2 output, from datasheet maxima, is ≤ ±5 mV (RCA, DAC) and ≤ ±12 mV (jack) (HW-FE-004).

### 4.3 Mode routing

Four DPDT relays per stereo pair switch both the input and the output of each EQ. The input of the unused EQ is grounded, so Stage 2 drives one load at a time.

| Position | K-GIN | K-PIN | K-EQ2 | K-EQ1 | Path |
| --- | --- | --- | --- | --- | --- |
| 1 Bypass | off | off | off | off | Stage 2 → pad; both EQ inputs grounded |
| 2 Graphic | on | off | off | on | Stage 2 → graphic EQ → pad |
| 3 Parametric | off | on | on | on | Stage 2 → parametric EQ → pad |
| 4 Auto digital (not implemented) | off | off | off | off | Same as bypass, with a "not implemented" notice |

With every relay de-energised the path is bypass, so a dead MCU leaves the amplifier in bypass (HW-MODE-003). It is also muted, because K-MUTE is de-energised.

### 4.4 10-band graphic EQ (designed in simulation)

**Structure.** The EQ is a cascade of ten single-band stages per channel, in signal order from 31.5 Hz to 16 kHz. Each stage is an inverting summing amplifier: R_IN = R_F = 10 kΩ and R_B = 13.3 kΩ, so k = R_F / R_B ≈ 0.75. The slider runs from the stage input (cut end) to the stage output (boost end), and its wiper drives a band-pass filter whose output returns to the summing node. Full boost gives 1 / (1 − k) and full cut gives (1 − k). That is ±12 dB, with an exact boost/cut mirror and a silent centre detent.

**Why a cascade.** Three shared-node structures were simulated first, and each failed at least one of these: boost/cut symmetry, a silent centre, noise (26–50 µV(A)), input impedance (down to 33 Ω), stacking (+22 … +58 dB with all bands boosted) or stability. In the cascade the bands add in dB, and none of those failures occurs. An earlier gyrator proposal was rejected because its band centres moved up to 25 % and two adjacent boosted bands could reach +20 dB.

**Band filter.** A 2nd-order multiple-feedback band-pass, gain −1 at f₀, Q = 1.0, with C1 = C2 = C, R2 = R1, R3 = 2·R1 and f₀ = 1 / (2π·R1·C). Of the Q values simulated (0.75 … 1.8), Q 1.0 gave the smallest interpolation error at ±6 dB. The capacitors are E24 ±2 % (polypropylene from 20 nF up, C0G below). The resistors are E96 0.1 % thin film. Values run from 220 nF / 23.2 kΩ at 31.5 Hz to 470 pF / 21.0 kΩ at 16 kHz.

**Op-amps and stability.** The summing amplifiers use OPA1612 and the band-pass filters use OPA1642, because the JFET's low current noise matters in the 44 kΩ network: 12.4 µV(A) against 19.7 µV(A) with OPA1612. That makes 40 op-amp sections for both channels. A 10 pF C0G capacitor across each 10 kΩ feedback resistor raises the worst phase margin from −5.6° to 59.9°.

**Controls.** Each band has a dual-gang 20 kΩ linear slider with a centre detent (Bourns PTA6044) for L and R audio. Beside it sits a single-gang 10 kΩ sense slider (PTA6043), and one custom knob cap joins the two levers, so the MCU reads the position without touching the audio gangs.

| Simulated quantity | Result | Requirement |
| --- | --- | --- |
| Flat response | 0.16 dB | ±0.5 dB (HW-EQ-102) |
| Single band, full travel | +11.71 … +12.11 / −11.92 … −12.33 dB | ±12 dB ± 1 dB (HW-EQ-011) |
| Band-centre error | ≤ 1.37 % | ±5 % (HW-EQ-017) |
| Boost/cut mirror | 0.33–0.44 dB | ±1 dB (HW-EQ-018) |
| Headroom inside the HW-GAIN-001 clause | ≥ 2.73 dB at every op-amp output | ≥ 2.5 dB |
| Input impedance | ≥ 2.90 kΩ | ≥ 600 Ω (HW-EQ-104) |
| Noise, flat / one band +12 dB | 12.43 / 13.80 µV(A) | 16.8 µV(A) at the EQ output |
| Phase margin | ≥ 60.2° | — |
| Q change, ±3 vs ±12 dB | −26 … −32 % | ±20 % (HW-EQ-012): **known non-compliance** |
| Adjacent pair between centres | ≤ 0.67 dB at ±3 dB; ≤ 1.13 dB at ±6 dB | ±1 dB (HW-EQ-016): **met at ±3 dB only** |

The two non-compliances are recorded design decisions, not open problems. They come from the stage form that gives the exact mirror and the silent centre.

### 4.5 5-band parametric EQ (designed in simulation)

**Bands.** Bass 20–200 Hz, Lows 60–600 Hz, Mid 200 Hz–2 kHz, High 600 Hz–6 kHz, Higher 2–20 kHz. Each band has gain ±12 dB with a 0 dB detent, Q 0.5–5, and a frequency control that reaches both ends of its range.

**Structure.** A state-variable filter (a summer and two integrators) per band and channel sets f₀ with a tracking resistor pair and sets Q with one damping network, without moving f₀. Its band-pass peak gain stays at ×1 for any Q. The five bands are cascaded with the same reciprocal summing-stage form as the graphic EQ, which gives an exact dB sum, an exact mirror and a silent centre. A re-inverter at the end makes the EQ non-inverting overall, so the polarity does not change between modes.

**Controls.** Per band: a Bourns PTD905 5-gang pot for frequency (4 audio gangs + 1 sense), and PTD903 3-gang pots for Q and gain. That makes 15 controls, with 40 audio gangs and 15 sense gangs. The PTD905 is a factory-order part, and its tracking guarantee is weaker than HW-PEQ-010 needs, so sourcing is open (DEC-14, RISK-05). Fallbacks are documented: VCA/OTA tuning from one control voltage, or stepped switches with matched resistor ladders.

**Op-amps.** OPA1612 for the stage summers and the re-inverter; OPA1642 for the SVF summers and the integrators. That makes 42 sections for both channels.

| Simulated quantity | Result | Requirement |
| --- | --- | --- |
| Ranges | 17.1–219 Hz, 51.9–664 Hz, 171–2186 Hz, 518–6615 Hz, 1.70–21.6 kHz | HW-PEQ-001 |
| Gain at full travel | +11.93 … +12.15 / −12.13 … −12.39 dB | ±12 dB ± 1 dB |
| Q on the ±12 dB curve | 0.50 … 4.97 | 0.5–5 |
| Mirror / detent | 0.21–0.29 dB / ≤ 0.14 dB | ±1 dB / ±0.5 dB |
| Stacking against the dB sum | 0.13 dB (two bands), 0.51 dB (five) | ±1 dB |
| Headroom | ≥ 2.67 dB at every op-amp output | ≥ 2.5 dB |
| Noise, flat | 15.27 µV(A) (one band +12 dB at maximum Q: 18.30) | 16.8 µV(A) at the EQ output |
| Phase margin | stage summers ≥ 84.7°, re-inverter 63.7° | — |

The noise budget was held by changing the design, not the target: the integrators moved to OPA1642 and the Q network impedance was halved, which brought the flat noise from 22.0 down to 15.3 µV(A).

### 4.6 Output section (partly specified)

After the EQ merge comes a −12 dB pad (starting values 3.0 kΩ / 1.0 kΩ), the master volume, a unity-gain OPA1612 output buffer, and K-MUTE in front of Stage 4. Requirements are written for all of them. The circuits are the next decisions of the front-end work:

- Volume: logarithmic taper, L/R tracking ≤ 1 dB to −40 dB, ≥ 70 dB attenuation at minimum (HW-VOL-001).
- Mute: series + shunt (the buffer input is disconnected and grounded), muted whenever the relay is de-energised; depth ≥ 90 dB at 1 kHz (HW-MUTE-001).
- Transitions: every mute, unmute and mode change within 10 mV peak at the speaker terminals (HW-MUTE-002). A DC change from any mode, source or control movement ≤ 10 mV (HW-FE-005). Without a DC block the worst case is ≈ 0.8 V, so DC handling is the next decision.
- Output buffer: stable into Stage 4's 1 kΩ input plus up to 1 m of cable and 0–10 nF, Zout ≤ 50 Ω (HW-FE-006).

### 4.7 Noise and distortion budget

100 dB(A) below 10 W / 8 Ω (8.94 V RMS) allows 89 µV(A) at the speaker. With the volume at maximum, the gain from the EQ output to the speaker is ×5 (−12 dB pad + 26 dB Stage 4).

| Contribution | Allowance at the speaker | At its own output | Simulated |
| --- | --- | --- | --- |
| Output buffer + Stage 4 | ≤ 30 µV(A) | — | 7.9 µV(A) |
| Front end + EQ + pad | ≤ 84 µV(A) | ≤ 17 µV(A) at the EQ output | graphic 12.4, parametric 15.3 µV(A), flat |
| Total (RMS sum) | ≤ 89 µV(A) | — | — |

Each whole-system distortion limit is the power-stage limit plus a 0.002 % front-end allowance, added as if they were in phase (for example 0.005 % + 0.002 % = 0.007 % THD+N at 1 kHz).

---

## 5. Power amplifier (Stage 4)

### 5.1 Topology

Stage 4 keeps the classic Lin topology of the original specification: a differential input pair with a current-mirror load, a cascoded voltage-amplifier stage (VAS), emitter-follower drivers, and power-MOSFET source followers (IRFP240 / IRFP9240) on ±28 V rails. The values were set in three ngspice rounds with manufacturer models.

| Block | Design |
| --- | --- |
| Input | Rin 1 kΩ, then an input filter of 220 Ω + 2.7 nF C0G (≈ 222 kHz, outside the loop); DC-coupled |
| Input pair | DMMT5401 matched dual, R_E = 100 Ω per side, 2 mA tail (2N5401 current source) |
| Active load | DMMT5551 current mirror, 470 Ω emitter resistors |
| VAS | 2N5551 + 68 Ω with a 2N5551 cascode; 2N5401 current source (6.5 mA) with a cascode |
| Compensation | Two-pole: 100 pF + 100 pF, RTP 2.2 kΩ to ground, Rz 330 Ω (replaces a single 47 pF Miller capacitor) |
| Feedback | Rf 1 kΩ ∥ 3.3 pF, Ri 52.3 Ω: gain 20.12 (26.07 dB) |
| DC servo | Non-inverting servo: 2.2 MΩ / 100 nF low-pass → OPA2141 integrator → 10 kΩ into the feedback node; output offset = the op-amp's Vos, ≤ 3.5 mV |
| Bias | BD139 multiplier on the MOSFET body (×5.4) in series with a TLA431 shunt reference; coarse and fine trimmers, both fail-safe |
| Drivers | TTC004B / TTA004B on the PCB, R10 = 2.2 kΩ between their emitters (≈ 4 mA standing current) |
| Output stage | IRFP240 / IRFP9240, 220 Ω gate stoppers, 0.33 Ω / 5 W source resistors |
| Output networks | Zobel 10 Ω + 100 nF; Thiele 1.5 µH ∥ 4.7 Ω |
| Supply | ±28 V; small-signal stages through a 22 Ω + 100 µF RC filter per rail |

### 5.2 Simulated performance

| Quantity | Simulated (round 3) | Requirement |
| --- | --- | --- |
| THD, 10 W / 8 Ω, 1 kHz | 0.00005 % | ≤ 0.005 % |
| THD, 10 W / 8 Ω, 20 kHz | 0.0032 % | ≤ 0.01 % |
| THD, 20 W / 4 Ω, 1 kHz | 0.00007 % | ≤ 0.01 % |
| SMPTE / CCIF IMD | 0.0004 % / 0.00001 % | ≤ 0.01 % / ≤ 0.005 % |
| Noise (buffer + Stage 4) | 7.9 µV(A) | ≤ 30 µV(A) |
| Slew rate | +43 / −59 V/µs (filter bypassed); +36 / −39 V/µs with it | ≥ 40 V/µs bypassed |
| −3 dB bandwidth | 0.0725 Hz … 219 kHz (8 Ω), 182 kHz (4 Ω), no peaking | ≤ 0.1 Hz … > 100 kHz |
| Loop stability | phase margin 59.7°, gain margin 27.0 dB, crossover 1.15 MHz; 58.4–60.6° over tolerances, loads and temperature | — |
| Clipping | 1 % THD at 21.3 V peak / 28.4 W into 8 Ω; 0.91 % at 20.0 V peak / 50.2 W into 4 Ω (≈ 4 dB above rated) | headroom target ≈ 4 dB |
| Output offset | ≤ 3.5 mV (servo op-amp Vos, datasheet maximum) | ≤ ±5 mV |

These runs use ideal ±28 V rails, resistive, open and purely capacitive loads, and no layout parasitics. The bench tests remain (§10.5).

![Loop gain of the compensation candidates, 0.01 Hz to 200 MHz](../simulation-reports/img/stage4-round3/01_loop_candidates.png)

![THD of the candidates, input filter on and off](../simulation-reports/img/stage4-round3/04_thd.png)

![Square wave, input filter on and off](../simulation-reports/img/stage4-round3/05_square.png)

### 5.3 What the simulation rounds changed

| Topic | Finding | Choice |
| --- | --- | --- |
| Compensation | No Miller setting met the 20 kHz THD limit, and R_E 220 Ω with Miller failed SMPTE IMD | Two-pole, R_E 100 Ω (DEC-27) |
| Input filter | It does not change the loop gain. Without it a square wave overshoots 19 % and the bandwidth reaches 900 kHz | Kept, for 1.3 µV(A) of extra noise |
| Rin, Rf | Lower Rf lowers noise and slightly raises the margins | Rin = Rf = 1 kΩ, so both input bases see the same DC resistance |
| Drivers | The MJE15032/33 pair's ≈ 90 pF base–collector capacitance slowed the edge and overshot 18 % | TTC004B / TTA004B (DEC-28) |
| DC handling | Coupling capacitors gave 7–163 mV of offset; the original servo was positive feedback at DC (a polarity error) | Non-inverting servo (DEC-29) |
| R10 | Stability and THD do not depend on it, but below 1.5 kΩ the hot drivers pull the cold-start idle current under 405 mA | 2.2 kΩ |
| Thiele resistor | 10 Ω barely damped a capacitive load (±425 mV ringing 100 µs later) | 4.7 Ω (±28 mV) |

### 5.4 Thermal design and bias

**Heat.** Idle is the hottest steady condition into 8 Ω: 25.2 W per channel, 50.4 W for both. Rated 20 W into 4 Ω dissipates 38.7 W per channel.

**Heatsink.** One shared extrusion carries the four MOSFETs, each channel's BD139 sensor (clamped to one of its own MOSFETs) and the 65 °C thermostat between the channels. To keep the heatsink ≤ 55 °C at idle in a 35 °C room it must reach ≤ 0.40 °C/W. The choice is a **Fischer SK 651 cut to 100 mm**, fins vertical: ≈ 0.39 °C/W read from the maker's curve. That margin (≈ 2–3 %) is inside the reading error, so the prototype heat run decides. The fallback is the same profile cut to 150 mm (≈ 0.34 °C/W).

**Bias network.** A plain V_BE multiplier on the heatsink settled at 600–770 mA hot in simulation, because it did not follow the junction's rise or the drivers' warm-up. The design splits the bias voltage into two parts:

- A BD139 multiplier on the MOSFET body (n ≈ 5.4) for thermal tracking.
- A TLA431 shunt reference for the temperature-flat part. A resistor would not do, because the VAS current source drifts ≈ −0.31 %/°C (DEC-25).

Simulated idle current: 425 mA at a cold start and 442–468 mA from a 0 °C to a 35 °C room (target 450 mA ± 10 %).

**Trim.** The amplifier is trimmed warm, after 30 minutes at idle, with no speaker connected. Test vias across both source resistors read **297 mV = 450 mA** (267–327 mV = 405–495 mA). Both trimmers are rheostats with their wipers tied to one end, so a lost wiper lowers the bias.

![Idle current over the operating range, trimmed cold and warm](../simulation-reports/img/stage4-round3/13_thermal.png)

---

## 6. Protection (hardware only)

Every Stage 4 protection item is specified. The MCU only reads the status. The whole set is reviewed again with the other stages under DEC-26.

### 6.1 Speaker protection (CR-25)

| Block | Function | Key figures |
| --- | --- | --- |
| 1. Switch (per channel) | Hybrid: a DPDT relay (Omron G2RL-2-DC12, both contacts in series) in series with a MOSFET switch (2 × CSD19531Q5A source to source, VOM1271 photovoltaic driver). The MOSFETs make and break the current, so the relay always switches dry and a DC fault is broken without an arc. Normally open: unpowered means disconnected | MOSFETs off in < 1 ms (≈ 0.4 ms), relay opens 27–71 ms later; built-in options relay-only or MOSFET-only via links |
| 2. DC detector | Per channel: level-shifted single-pole low-pass (τ 0.381 s) and a ±1.5 V window comparator (TLV1824), thresholds from their own 7.49 V reference (TLA431A) so +12 V changes do not move them | Trip 1.39–1.60 V; ±28 V fault ≤ 23.6 ms (≤ 25 ms required); full-swing 20 Hz half-wave 35 % below the trip (worst case) |
| 3. Rail monitor | Both ±V_PA: connect at 27 V, disconnect ≈ 24 V by hysteresis; a third comparator watches +12 V (10.4 V off / 10.9 V on, 220 µF hold-up) | Connect 26.39–27.61 V worst case (known limitation, §10.2) |
| 4. Timing and latch | CD4093B ×2 + CD4013B on +12 V: power-on delay, DC-latch arming, switch order | Delay 3 s nominal (1.7–5.3 s); speakers connect 1.74–5.40 s after the rails are OK; DC faults latch until a power cycle |
| 5. Status lines | Three 2N7002 open-drain lines to the MCU: `SPK_OFF`, `SPK_FAULT_L`, `SPK_FAULT_R`; high = disconnected / fault | Fail-safe reading; no protection depends on the MCU |

### 6.2 Output short circuit (CR-27)

**Layer 1: V-I limiter.** Each output MOSFET has a V-I limiter: 2N5551 / 2N5401, Ra 3.3 kΩ, Rb 1.1 kΩ, Rv 82 kΩ. It keeps the device in its safe operating area at any drive level. The first simulations showed that the limiter oscillated at ≈ 0.6 MHz in a short. A 220 pF collector–base capacitor on each limiter transistor removes that limit cycle without changing the DC limit curve or the amplifier's phase margin. The limiter does not act on rated program, nor up to clipping into 4 Ω, 3.2 Ω or 4 Ω at ±45°.

**Layer 2: latched disconnect.** An LTV-827S optocoupler LED sits in each limiter collector. The phototransistors are wired together into an RC filter (τ ≈ 21 ms) and comparator 4 of the rail-monitor TLV1824. Continuous limiting trips after ≈ 37 ms (≤ 45 ms), sets both DC latches and disconnects the speakers about 40 ms after the short starts. The disconnect stays latched until a power cycle. A brief touch of the wires (< ≈ 35 ms) is carried by the limiter alone.

### 6.3 Bias fail-safe (CR-31)

Some single faults open the bias string: an open reference, sensor or resistor. Such a fault drives the output to ≈ +20 V DC, and the lower MOSFET then dissipates 144–174 W in its current limit. The DC detector disconnects the speaker, but the current keeps flowing. The same layer-2 trip therefore also pulls the open-drain line `PSU_OFF_N`, and the main converter shuts ±V_PA down within ≤ 50 ms, latched. The rails are off ≤ ≈ 95 ms after continuous limiting starts.

A boot blanking circuit (0.26–0.65 s) prevents a false shutdown while the filter charges at power-up. ±V_PA starts ≥ 0.65 s after +12 V (HW-PSU-024), so the blanking is over before the rails exist. The brief junction excursion during the trip (≈ 175–185 °C) is accepted.

### 6.4 Other Stage 4 protections

| Item | Design | Requirement |
| --- | --- | --- |
| Gate–source clamp | Two EVVOSEMI SMBJ5349B 12 V Zeners back to back per MOSFET: V_GS within ±16 V even in an unlimited short (≈ 26 V simulated without them) | HW-PROT-010 |
| Rail fuses | F301 / F302, T 12.5 A, shared, at the Zone P entry: backup to the converter's latched over-current shutdown | CR-30 |
| Speaker-terminal ESD | SZ1SMB30CAT3G bidirectional TVS at each terminal block (IEC 61000-4-2 level 4, powered or not) | HW-PROT-009 |
| RF immunity | IEC 61000-4-6 3 V and IEC 61000-4-3 3 V/m with ≤ 89 µV of demodulated audio; no added parts (Thiele, Zobel, TVS and loop bandwidth suffice). Simulated: ≤ 0.001 mV below 100 MHz, ≈ 35 µV at GSM 900 / LTE 700 (indicative); 1.8–2.4 GHz left to the EMC test | HW-PROT-012 |
| Thermal cut-off | 65 °C ± 3 °C normally-closed thermostat in the main converter's enable line: ±V_PA off, automatic restart through the soft start; the speakers follow the rail monitor | HW-THM-005 |
| Servo input | The 2.2 MΩ input resistor limits the clamp-diode current to ≈ 5 µA with the output at a rail; no added parts | CR-23 |

---

## 7. Power-supply interface

The power supply (LLC half-bridge for ±V_PA, auxiliary flyback for the rest, low-noise LDO post-regulation) became a separate project on November 26, 2026. The amplifier is its customer. The amplifier's requirements on it are:

| Network | Voltage | Use | Notes |
| --- | --- | --- | --- |
| N1 ±V_PA | ±28 V ± 0.5 V, regulated | Stage 4 | 10 A peaks per rail for ≥ 10 ms with ≤ 1 V droop; ripple ≤ 50 mV p-p; thermostat in the enable line; latched shutdown on over-current and on `PSU_OFF_N`; starts ≥ 0.65 s after N3 |
| N2 ±17 V | ±17 V ± 2 %, ≤ 10 µV RMS | Front end, Stage 4 DC servo | Made from ±20 V by LDOs in Zone A |
| N3 +12 V | 12 V ± 5 %, ≥ 150 mA | Speaker protection | ≈ 93 mA in use, ≈ 106 mA worst case; may fall with ±V_PA in any order |
| N4 +3V3 | 3.3 V | MCU and control logic | From +6.5 V by a local LDO; first network up |

Stage 4 draws ≈ 53 W at idle and ≈ 120 W at rated power from the supply outputs (both channels). That is ≈ 63 W and ≈ 134 W from the mains at the assumed efficiencies. No switching component may fall below 20 kHz at any load, light-load burst modes included.

---

## 8. Control platform and firmware

### 8.1 Microcontroller and I/O

**MCU.** ST **STM32G0C1ME** (Cortex-M0+, 64 MHz, 512 KB flash, 144 KB RAM, LQFP80, 74 GPIO), chosen in hardware Rev. 0.8. The pin count sets the package: 55 lines plus 2 optional, 61 with the 10 % spare. The firmware documents (Rev. 0.2) still name the earlier STM32G071RBT6. They are updated at their next revision.

**Safe defaults.** Every output has a hardware default that holds while the MCU is unpowered or in reset: relays de-energised (jack, analog, EQ inputs grounded, bypass, **muted**), I²S mux pulled to Bluetooth, DAC soft mute active, IS2083BM and CS8416 held in reset, backlight off. A failed MCU therefore gives silence, never an unmuted transient.

**Sense acquisition.** The 25 control positions (10 graphic sense sliders + 15 parametric sense gangs) are each RC-filtered (≤ 100 Hz) before two CD4097B dual 8:1 multiplexers. They are converted by the 12-bit ADC with 8× oversampling, ≈ 1.1 ms per scan. The sense tracks and the ADC's VREF+ share one filtered 3.3 V node, so the reading is ratiometric and needs no external reference and no per-unit calibration.

### 8.2 Firmware design

- **Scope:** control only. It never processes audio (FW-SCOPE-002), never sets EQ parameters, and implements no damage-preventing protection (FW-SCOPE-004).
- **Scheduling:** a single-threaded super-loop without an RTOS: 1 ms tick, cooperative tasks, no task longer than 5 ms, independent watchdog (500 ms) fed at the end of the loop.
- **Layers:** `bsp` (the only code that touches registers) → drivers (relays, selectors, ADC sense, ST7789 display, CS8416, Bluetooth) → application (state machine, input, EQ mode, monitor, UI, curve model, configuration store, diagnostics).
- **State machine:** seven states: INIT, NORMAL (positions 1–3), NORMAL (position 4), INPUT TRANSITION, EQ TRANSITION, FAULT, LATCHED. The outputs for every state come from two constant tables (source routing and mode routing) plus a mute sequence.
- **Every change follows one sequence:** mute → wait → switch relays / multiplexer → settle → unmute. Digital sources unmute only after Bluetooth streaming or CS8416 lock with PCM data. A new change restarts the sequence.
- **Boot:** the firmware forces safe outputs first and brings peripherals up one at a time. A failed Bluetooth part, CS8416 or display degrades the product, but never blocks the analog path.
- **Display:** the control positions go through calibration tables into a fixed-point sum of peaking filters at 64 log-spaced points, redrawn incrementally at ≤ 10 Hz over SPI. The plot is labelled **CALCULATED**; the word "measured" never appears (FW-DISPLAY-002). Position 4 shows a "not implemented" notice.
- **Persistent data:** only display settings and a 32-entry fault log, in two alternating flash pages with CRC-32. EQ and selector positions are never stored, because the physical controls are the truth.

No firmware code exists yet. The toolchain is planned (arm-none-eabi-gcc, STM32CubeG0 LL drivers, CMake/Ninja, host unit tests, cppcheck), and the build commands in the specifications are typical forms to check.

---

## 9. Design method

**Document chain.** Requirements state *what* (HW-xxx / FW-xxx, each with a verification method: test, measurement, analysis or inspection). Specifications state *how*, citing the requirement each choice serves. Calculations hold every derivation, with each input tagged as a requirement, a datasheet value or an assumption. Connection tables guide the schematic pin by pin. Every change gets a new 0.x revision with a change history. Rev. 1.0 is reserved for the final product.

**Decisions one at a time.** Each stage is designed by explaining the topology and each part's job, proposing values with reasons, and letting the designer decide. Open questions are recorded as DEC-xx items, not guessed. Known non-compliances and accepted limitations are written down where they apply, not hidden.

**Simulation stage by stage.** Each stage is simulated alone, with an ideal source and a lumped load, one round at a time, and reviewed before the next round. ngspice 47 with manufacturer models (each checked against its datasheet; the IRFP240/9240 models need a gate-threshold temperature-coefficient correction) and parametrised Python netlist builders. Every reported number comes from the run's summary file.

**ngspice lessons.**

- Never put a literal 0 Ω resistor in a netlist.
- Node names must not collide with existing ones.
- In subcircuits, use B sources with min/max.
- Check every THD run for oscillation before trusting it.
- TI op-amp models need `ngbehavior=psa` and do not converge inside the power amplifier, so a behavioural op-amp is used there.
- Parametric-EQ integrators need a high-value leak resistor only so that the simulator can find the operating point. The board has none.

---

## 10. Status, limitations and next steps

### 10.1 Stage status

| Stage | Status |
| --- | --- |
| RCA and jack inputs, Stage 1, Stage 2 | Designed in simulation |
| Input and mode relays | Specified (G6K-2F-Y); coil drivers with the control stage |
| 10-band graphic EQ | Designed in simulation, part values decided |
| 5-band parametric EQ | Designed in simulation; pot sourcing open (DEC-14) |
| Pad, volume, output buffer, K-MUTE | Requirements written; circuits next |
| Stage 4 power amplifier | Designed in simulation (rounds 1–3) |
| Stage 4 protection | Specified, simulated where needed; schematic capture in progress |
| Sense network and multiplexers | Specified; settling simulation pending |
| MCU / control | In design (part chosen; coil drivers and pin map next) |
| Bluetooth, optical, DAC | Undesigned (Bluetooth part may change) |
| Display | Undesigned (DEC-16) |
| Power supply | Separate project, requirements Rev. 0.1 |
| Firmware | Requirements and specifications Rev. 0.2; no code |

### 10.2 Known non-compliances and accepted limitations

- **Graphic EQ constant Q (HW-EQ-012):** Q changes by −26 … −32 % between ±3 and ±12 dB settings, against ±20 %.
- **Graphic EQ interpolation (HW-EQ-016):** within ±1 dB at ±3 dB settings only; 1.13 dB at ±6 dB.
- **Rail-monitor connect threshold:** with the TLA431A (1 %; the 0.5 % B grade cannot be obtained), the worst case is 26.39–27.61 V. That is wider than the 1.0 V window between HW-PROT-001's 26.5 V and the rails' 27.5 V low end. A unit whose rails sit at 27.5 V might never connect. Rails at 28.2 ± 0.3 V would remove the problem; that is a power-supply follow-up.
- **Loss of one rail** may leave enough output DC to latch a DC fault, so the amplifier waits for a power cycle instead of reconnecting by itself (not simulated).
- **A +12 V dip into ≈ 3–8.2 V** that recovers can latch a false DC fault until a power cycle. In both of these cases the speakers are already disconnected.
- **Heatsink margin** of ≈ 2–3 %, inside the reading error of the maker's curve: the heat run decides.

### 10.3 Open decisions (selection)

DEC-01 (mains range, region, safety standard), DEC-06 (position-4 behaviour), DEC-11 (Bluetooth part, reopened), DEC-12 (CS8416 software or hardware mode), DEC-14 (multi-gang pot sourcing), DEC-16 (display panel), DEC-20 (PSU monitoring by the MCU), DEC-22 (K-MUTE default), DEC-26 (protection set reviewed across all stages).

### 10.4 Main risks

| Risk | Why it matters |
| --- | --- |
| RISK-01 SMPS noise or EMI | Core fidelity goal; legal sale |
| RISK-05 multi-gang control availability and tracking | Blocks the parametric EQ and the display model |
| RISK-09 fine-pitch BGA (IS2083BM) assembly | Prototype yield |
| RISK-11 SNR ≥ 100 dB(A) with ≈ 80 EQ op-amp sections | Only 17 µV(A) allowed at the EQ output; met in simulation with little margin |
| RISK-12 thermal margin | 7 °C between the 55 °C heatsink limit and the earliest 65 °C trip |

### 10.5 Next steps

1. Finish the front-end output section: DC handling, pad, volume, output buffer, K-MUTE.
2. Control stage: relay coil drivers (×7) and their 5 V coil supply, pin map, sense settling simulation.
3. Schematic capture of the remaining Stage 4 protection blocks, then PCB layout of the two-layer main board.
4. Stage 4 bench test at ±28 V and 450 mA idle: stability with layout parasitics (square wave into 8 Ω, 8 Ω ∥ 2.2 µF, open load), 4 Ω swing on the real rails, THD+N and IMD, offset and servo corner, heat run (heatsink temperature, idle drift after the warm trim, cut-off trip and restart), protection timings.
5. Front-end bench checks: EQ ranges, noise and tracking with the real pots; relay crosstalk and switching transients.
6. Digital-input bring-up: CS8416 + PCM5102A first, then the Bluetooth part on a board built to the vendor's reference layout.
7. Power supply (separate project): LLC and flyback design, noise experiment with an LDO-post-regulated preamp channel, pre-compliance EMI scan.

---

## 11. References

Project documents (by title): Hardware Requirements Rev. 0.82 · Hardware Specifications Rev. 0.821 · Hardware Design Calculations Rev. 0.821 · Stage 4 Connection Table Rev. 0.13 · Front-End Connection Table Rev. 0.8 · Power Budget Rev. 0.3 · Power Tree Rev. 0.4 · Firmware Requirements Rev. 0.2 · Firmware Specifications Rev. 0.2 · Stage 4 Simulation Reports, Rounds 1–3 · Front-End Simulation Report, Round 1 · Power Supply Requirements Rev. 0.1 (separate project). Component datasheets are listed in the Hardware Specifications §11.

## Change history

| Revision | Date | Change |
| --- | --- | --- |
| 0.2 | 2026-12-04 | New §3.1 system block diagram (boards, zones, supply networks, control and status lines); former §3.1–3.4 renumbered §3.2–3.5. No design content changed |
| 0.1 | 2026-11-26 | First issue: summary of the design at Hardware Requirements Rev. 0.82, Specifications and Calculations Rev. 0.821, Firmware Rev. 0.2 |
