# Hi-Fi Stereo Amplifier — Hardware Specifications Rev. 0.5

Nov 8, 2026 · @Cristian Camilo Osorio Mesa

**Revision scheme:** pre-release issues are numbered 0.x; Rev. 1.0 is reserved for the final product. Older labels in this set are legacy: "Rev. 2.0" is the original amplifier specification (Amplifier.md, superseded), and the earlier issues of these documents were numbered 3.0/3.1 (hardware requirements), 1.0 (hardware specifications), 1.0/1.1 (firmware requirements) and 1.0 (firmware specifications); all are replaced by Rev. 0.1.

## 0. Purpose and status

This document specifies how the hardware meets the *Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.5*: architecture, circuits, component values, interfaces and the power-supply proposal. The requirements document states **what** the product shall do (HW-xxx IDs, decisions DEC-xx, risks RISK-xx); this document states **how**, and every design choice here cites the requirement it serves. Firmware behaviour is in the separate Firmware Requirements and Firmware Specifications documents.

Related documents: Hi-Fi Stereo Amplifier — Hardware Requirements Rev. 0.5 · Hi-Fi Stereo Amplifier — Hardware Design Calculations Rev. 0.2.1 (every derivation behind the values in this document) · Hi-Fi Stereo Amplifier — Firmware Requirements Rev. 0.2 · Hi-Fi Stereo Amplifier — Firmware Specifications Rev. 0.2 · Hi-Fi Stereo Amplifier — Stage 4 Simulation Report, Round 1 Rev. 0.1 and Round 2 Rev. 0.1 (`docs/simulation-reports/`)

Nothing here has been built or measured. Stage 4 (§8) has been simulated in ngspice (rounds 1 and 2); those results are design evidence, not verification. Every other value is a design proposal or a figure carried over from Rev. 2.0 of the original specification.

| Tag | Meaning |
| --- | --- |
| **CONF** | Carried over unchanged from Rev. 2.0 and still valid |
| **MOD** | Rev. 2.0 design changed by this revision |
| **NEW** | New design element in the initial scope |
| **PROP** | Proposed solution, not yet validated |
| **FUT** | Future extension, documented only |
| **OPEN** | Blocked by a decision (DEC-xx) or missing information |

**Changes in Rev. 0.5** (CR-23, Stage 4 input stage, drivers and DC handling from the round-1 and round-2 simulations):

- Input-pair emitter degeneration added: two options, R\_E = 100 Ω or 220 Ω per side, chosen together with the compensation after round 3 (DEC-27).
- Current-mirror emitter resistors: 470 Ω.
- Tail current source of the input pair: simple (single transistor, no cascode).
- Drivers: TTC004B / TTA004B; the MJE15032 / MJE15033 alternative is dropped (DEC-28).
- DC handling: ESP non-inverting DC servo; coupling capacitors rejected; the Rev. 2.0 servo, an inverting integrator, has a polarity error and is not used (DEC-29).
- §0, §7.3, §8, §11 and §12 updated to match. Pending follow-up in Hardware Design Calculations (Rev. 0.2.1, not changed in this issue): §9.1 still names both driver pairs; the value it uses (2 × 0.65 V) is unchanged.

**Changes in Rev. 0.4** (CR-22, protection layer removed for a from-zero redesign):

- Deleted: µPC1237 speaker protector and speaker relay, 4 A rail fuses, 15 V MOSFET gate Zeners, ground-loop-breaker network, protection status inputs to the MCU (thermal switch, speaker relay, heatsink NTC); GPIO budget 48 → 46.
- Mains-input and converter protections replaced by a list of items to design in the power-supply stage (§9.5).
- Kept: the 65 °C thermal cut-off (§8.1) and protective earth; K-MUTE, DAC soft mute and safe-state pull resistors kept, to be reconsidered in the protection redesign (Hardware Requirements §4.13, DEC-26).

**Changes in Rev. 0.3.5** (CR-21 follow-up, DEC-25 resolved):

- Bias network: the temperature-flat part is a TL431 shunt reference with a select-on-test resistor, replacing the series resistor, because the VAS current source (cascoded BJT, diode-referenced) drifts ≈ −0.31 %/°C (§8.1). TL431 values checked against its datasheet; industrial temperature grade required; no capacitor across the bias network.
- Drivers: two alternative pairs, TTC004B/TTA004B or MJE15032/MJE15033, both mounted on the PCB.
- §8, §8.1, §11 and §12 updated to match.

**Changes in Rev. 0.3** (CR-21, thermal design):

- New §8.1: shared heatsink for both channels (≤ 0.40 °C/W), temperatures, MOSFET safe operating area, 65 °C cut-off of the power-amp rails through the main converter's enable input (replaces the Rev. 2.0 80 °C switch and its speaker-relay connection), two-part bias network with a fail-safe trim and select-on-test resistor.
- §8 thermal row, §9.2, §9.5, §11 and §12 updated to match.
- Derivations moved to the new Hardware Design Calculations document.

**Changes in Rev. 0.2.5** (CR-20, audio performance budget):

- New §4.8: noise, distortion and slew-rate budget behind the front-end (HW-FE) and whole-system (HW-SYS) limits.
- §7.4 open items for the EQ noise budget and front-end THD/IMD now point to those limits; §8 distortion row extended.

**Changes in Rev. 0.2** (CR-19, gain structure):

- Stage 4 closed-loop gain raised from 24 dB (×16) to 26 dB (×20); rated 10 W / 8 Ω at ≈ 0.45 V RMS input.
- Maximum source level 2 V RMS (2.83 V peak); Stage 1 and Stage 2 at ×1 (DEC-03 resolved); front-end rails raised from ±15 V to ±17 V, auxiliary converter from ±19 V to ±20 V.
- −12 dB pad between the K-EQ1 common and the volume pot; master volume kept after the EQ.
- +6 dB gain stage on the jack input; DAC pad set so 0 dBFS = 2.0 V RMS.
- §4.7 rewritten as a full level plan; slew-rate, power-budget, monitoring and inventory entries updated.

**Changes in Rev. 0.1** (since the first combined issue, legacy Rev. 3.0):

- Two analog inputs: the existing RCA pair is kept and a 3.5 mm stereo TRS jack is added (DEC-02 resolved). A new relay, K-ANA, selects between them, and the source selector becomes four-position: RCA, Jack, Bluetooth, Optical.
- Bluetooth: the Microchip IS2083BM chip is confirmed, soldered directly on the product PCB. The BM83 module and any other module are excluded (DEC-11 resolved).
- Requirements and specifications are now separate documents.
- Rated output power lowered to 10 W / 8 Ω and 20 W / 4 Ω with the ±28 V rails kept as headroom, Class A idle current fixed at 450 mA per channel (DEC-04 resolved), THD+N and IMD limits added (CR-18). Stage 4 operating point and power budget updated.

## 1. System architecture

Five subsystems: a rear digital-audio board, the front-panel analog zone (Zone A), the front-panel control zone (Zone D), two power-amplifier boards and the switching power supply. Audio flows on solid lines; the MCU's dashed lines only switch relays, mute, configure ICs and read status.

&#91;embedded content: System architecture · four sources, analog front end, control layer, power\]

K-ANA chooses RCA or jack, then K-SRC chooses that analog input or the DAC output. All three EQ paths are fed from Stage 2 permanently, so a mode change is a relay change at their outputs. Both channels exist at every box; each stereo stage is drawn once.

## 2. PCB architecture and analog front-end section

The Z-buffer, preamplifier and both analog EQs sit on one front-panel PCB, in an analog zone (Zone A) laid out in signal-flow order, with the sliders and knobs mounted directly on the board (HW-PCB-001). Control circuitry shares that PCB in a separate zone (Zone D). All digital audio is on a short rear board, and the power amplifiers and power supply stay on their own boards. No layout has been made (PROP).

### 2.1 Board partitioning

| Board / zone | Contents | Reason |
| --- | --- | --- |
| **Front-panel PCB — Zone A (analog)** | 3.5 mm jack, its RF filter and +6 dB gain stage (PROP: front panel, DEC-24), K-ANA and K-SRC relay contacts, Stage 1 Z-buffer, Stage 2 preamp, K-EQ relay contacts, 10-band graphic EQ, 3-band parametric EQ, −12 dB pad, volume pot, output buffer, K-MUTE, local ±17 V post-regulators | CR-01; sliders mount on the board, so EQ networks sit under their controls with no panel wiring |
| **Front-panel PCB — Zone D (control)** | MCU, display connector, sense multiplexers and ADC reference, relay drivers, LEDs, monitoring inputs, SWD/UART headers, local 3.3 V regulator | MCU next to the controls it reads and the display it drives, outside Zone A |
| **Rear digital-audio board** | RCA input pair and RF filters, TOSLINK receiver, CS8416, IS2083BM chip with RF matching and antenna, I²S mux, PCM5102A DAC, output filter and level pad, local LDOs | I²S and clock traces stay on one short board; only line-level analog pairs and slow control lines leave it |
| **Power-amplifier boards ×2** | Stage 4 L and R (Rev. 2.0 circuit; gain and idle current per CR-18/CR-19) and speaker terminals | CONF; high current away from Zone A |
| **Power-supply board** | SMPS (§9) in a grounded steel compartment | EMI containment, mains safety |

Analog pairs leaving the rear board: RCA (L/R) and DAC output (L/R), both as shielded twisted pairs to Zone A. If DEC-24 moves the jack to the rear panel, it joins the RCA pair on the rear board and nothing else changes.

### 2.2 Zone A placement and routing

1. Signal flow runs one way: input relays (K-ANA, K-SRC) → Stage 1 → Stage 2 → EQ split → GEQ and PEQ side by side → K-EQ merge → pad → volume → output buffer → K-MUTE → power-amp connector. No trace doubles back past an earlier stage.
2. Each multi-gang control carries the L and R networks for its band directly beside it; L and R networks mirror about the slider row (HW-PCB-002).
3. Relay contacts sit in Zone A; coils and drivers are fed and returned from Zone D (HW-PCB-003). Coil wiring does not run parallel to audio traces.
4. Each control's sense gang is biased from the 3.0 V reference and routed on dedicated traces with an RC filter at the pot, along the Zone A/D boundary (HW-PCB-004).
5. Inter-board audio uses shielded twisted pair, shield bonded at the receiving end only (HW-PCB-005).
6. Crosstalk target L↔R ≥ 70 dB at 10 kHz, and between unselected and selected inputs ≥ 80 dB at 10 kHz (PROP, DEC-08).

### 2.3 Grounding (extends the Rev. 2.0 star ground, CONF)

- Zone A has a continuous ground plane; Zone D its own plane region; they join at one bridge at the zone boundary, and no digital trace crosses elsewhere. On the rear board the DAC's analog and digital grounds meet under the DAC per its datasheet layout guidance.
- The front-panel PCB returns to the Rev. 2.0 star point on a dedicated conductor; power-amp load returns and SMPS returns use separate conductors.
- Both analog input connectors' grounds (RCA sleeve, jack sleeve) go to Zone A / rear-board signal ground, not to chassis. Chassis bonds to protective earth at the mains inlet; signal ground meets chassis at one point; the network at that point is designed in the power-supply stage with the safety review (DEC-01, DEC-26).
- Relay coil, LED and display return currents flow in Zone D ground only.

### 2.4 Power distribution

- Zone A receives pre-regulated ±20 V from the SMPS auxiliary converter and makes ±17 V locally with low-noise LDOs (3 V of LDO headroom; ±17 V is the highest practical rail under the ±18 V op-amp rating, HW-PSU-013), so no SMPS ripple crosses the board on the final analog rails.
- Every op-amp package gets 100 nF plus 10 µF per rail; each EQ block gets a ferrite-plus-capacitor branch filter.
- Zone D and the rear board each receive +6.5 V and make 3.3 V locally (a separate LDO for the DAC analog supply, another for the IS2083BM BAT\_IN at 3.8 V); relay coils run from the +6.5 V branch, never from an analog rail.

### 2.5 Shielding

- SMPS in a grounded steel compartment, magnetics oriented and spaced away from Zone A (distance DEC-08).
- Optional grounded shield can over Stage 1/Stage 2 if prototype noise measurements need it.
- Speaker and rail wiring twisted and routed along the chassis floor, away from the front-panel PCB.
- The Bluetooth antenna sits behind a non-metallic window, clear of the steel chassis and of Zone A, with the keep-out from Microchip's IS2083 reference design (DEC-07).

## 3. Input circuits and source selection

Four sources reach one analog front end. Two relays choose them: K-ANA picks the RCA pair or the 3.5 mm jack, then K-SRC picks that analog input or the DAC output. Bluetooth and optical streams share one DAC through an I²S multiplexer. The MCU reads a four-position source selector and drives the relays, the multiplexer and the DAC mute; it never carries audio.

### 3.1 Analog inputs (RCA kept, jack added)

| Item | RCA input (CONF) | 3.5 mm stereo jack (NEW) |
| --- | --- | --- |
| Requirement | HW-IN-001 | HW-IN-004 |
| Connector | RCA pair, rear panel, gold-plated, insulated from chassis | 3.5 mm TRS, panel mount, insulated; tip = L, ring = R, sleeve = ground |
| Location | Rear digital-audio board | Front panel, Zone A (PROP, DEC-24) |
| Input impedance | R\_in = 100 kΩ to signal ground per channel (Rev. 2.0) | Same, 100 kΩ per channel |
| RF filter | 1 kΩ series + 220 pF C0G shunt, f\_c ≈ 723 kHz (Rev. 2.0) | Same network, placed at the jack |
| Typical sources | CD player, external DAC, streamer | Phone, laptop, portable player |
| Level | 2 V RMS (2.83 V peak) maximum (HW-IN-003) | 1 V RMS maximum; +6 dB local gain brings it to the 2 V RMS line level (HW-IN-014) |

The jack's built-in switch contacts (if the chosen part has them) are not used: input selection is always by the panel selector, with no automatic jack detection (not required).

**Jack gain stage (HW-IN-014):** one dual OPA1642 next to the jack, one non-inverting ×2 section per channel (Rf = Rg, 0.1 % resistors, values set in SPICE), after the RF filter and the 100 kΩ input resistor, driving the jack throw of K-ANA. Phones and laptops typically deliver 0.5–1 V RMS at full volume (typical figures, not measured here), so a 1 V RMS source arrives at the same 2 V RMS level as an RCA source. A source above 1 V RMS on the jack loses EQ headroom; the jack is specified for 1 V RMS maximum.

**K-ANA relay (HW-IN-013):** DPDT signal relay, both channels; de-energized = RCA, energized = jack. Its common contacts feed the "analog" throw of K-SRC. The unselected connector is left open (its own 100 kΩ keeps it defined). Relay type as K-SRC (§10.3).

### 3.2 Bluetooth receiver chip — Microchip IS2083BM (NEW, confirmed)

The IS2083BM is a single Bluetooth audio chip soldered directly on the rear board, with discrete RF matching and a PCB antenna. It is **not** the BM83 module (which is built around it) and no module or carrier board is used, per the product owner's decision (DEC-11 resolved).

| Item | Specification |
| --- | --- |
| Function | Bluetooth Classic audio sink, receive only; no microphone or call features |
| Bluetooth | v5.0 dual-mode (BR/EDR + LE) |
| Profiles (HW-BT-001) | A2DP 1.3 sink, AVRCP 1.6 target used; HFP/HSP present in the chip but left disabled in its configuration |
| Codecs (HW-BT-002) | SBC and AAC (LDAC exists only on the IS2083BM-2L2 variant, which lacks analog output; not required here) |
| Audio interface (HW-BT-003) | One I²S port configured as host (clock master), 44.1/48 kHz, 16/24-bit, to the I²S mux; the chip's internal analog DAC outputs are left unconnected |
| Control (HW-BT-004) | UART with hardware flow control in host mode, driven by the MCU's command set; reset line and a status GPIO to the MCU |
| Supplies | BAT\_IN 3.2–4.2 V (3.8 V typical) from a dedicated LDO; VDD\_IO 3.0–3.6 V from 3.3 V; ADAP\_IN (charger input) unused |
| Memory | 2 MB flash inside the package (no external flash to fit) |
| Package | 82-ball VFBGA, 5.5 × 5.5 × 0.9 mm |
| RF (HW-BT-005) | RF port with series capacitors and π matching network, values from Microchip's IS2083 reference design; 50 Ω trace to a PCB or chip antenna behind a non-metallic window (DEC-07) |
| Supporting parts | Crystal, decoupling and any external passives exactly as the IS2083 reference design and data sheet list them (to be copied, not invented) |
| Configuration | Profiles, I²S mode, device name and UART settings are set with Microchip's configuration tool and written to the chip's flash through test pads (DEC-10) |

**PCB consequences:** the fine-pitch BGA sets the rear board's technology. Check the ball pitch in the package drawing; it will likely need a 4-layer board with via-in-pad or microvias under the chip, professional assembly and X-ray inspection (RISK-09). Using a bare chip instead of a pre-certified module also makes the product responsible for its own radio type-approval (RISK-03).

### 3.3 Optical S/PDIF input (NEW)

| Item | Specification |
| --- | --- |
| Optical receiver (HW-SPDIF-001) | TOSLINK-compatible receiver, 3.3 V supply, rated for 192 kHz S/PDIF bit rates (part per §11) |
| Decoder (HW-SPDIF-002) | Cirrus Logic CS8416: 32–192 kHz, I²S output as clock master, compressed-stream detection, error flags, 3.3 V |
| Formats (HW-SPDIF-003) | IEC 60958 two-channel LPCM, 32–192 kHz, 16–24 bit |
| Non-PCM (HW-SPDIF-004) | Dolby Digital/DTS flagged by the decoder; DAC muted, user told to set the TV to PCM |
| Control (HW-SPDIF-005) | I²C software mode, interrupt line to the MCU (DEC-12) |

### 3.4 D/A conversion and source switching

- **DAC (HW-DAC-001):** TI PCM5102A, hardware mode, internal PLL from BCK (no MCLK), 2.1 V RMS ground-centred output, XSMT soft-mute pin, 3.3 V.
- **I²S mux (HW-DAC-002):** SN74LVC157A, 2:1 on BCK, LRCK and DATA; select from the MCU.
- **Level pad (HW-DAC-003):** resistive divider after the DAC, −0.4 dB, so 0 dBFS (2.1 V RMS from the PCM5102A) arrives at K-SRC as 2.0 V RMS, the RCA maximum. Starting values 100 Ω series / 2.0 kΩ shunt (2.1 kΩ load, above the DAC's minimum load; check against the datasheet).
- **K-SRC (HW-IN-010):** DPDT relay; de-energized = analog (from K-ANA), energized = DAC output.
- **Source selector (HW-IN-011):** four-position rotary switch, one-hot to four MCU GPIOs with pull-ups.
- **Muting (HW-IN-012):** DAC XSMT and K-MUTE active before any relay or mux change.

| Selector position | K-ANA | K-SRC | I²S mux |
| --- | --- | --- | --- |
| 1 RCA | off | off | don't care |
| 2 Jack | on | off | don't care |
| 3 Bluetooth | don't care (off) | on | BT |
| 4 Optical | don't care (off) | on | S/PDIF |

With every relay de-energized (MCU off or in reset) the routing is RCA → bypass, and K-MUTE mutes.

Sources: [IS2083 data sheet (Microchip, via Farnell)](https://www.farnell.com/datasheets/3622828.pdf) · [CS8416 (Cirrus Logic)](https://cirrus.com/products/cs8416) · [PCM5102A (TI)](https://www.ti.com/product/PCM5102A)

## 4. Equalization implementation

Each EQ setting is made once on a shared multi-gang control and applied to separate L and R analog filter networks (HW-EQ-001/002). Both EQ blocks are fed permanently from Stage 2; two relays pick which output reaches the volume control. Firmware selects the path and reads control positions for the display, but never shapes the sound.

### 4.1 Shared versus independent elements

| Element | Shared | Independent L and R |
| --- | --- | --- |
| User controls | One multi-gang control per parameter (2 audio gangs + 1 sense gang; 4 + 1 for parametric frequency) | — |
| EQ parameters | Set by the shared control | — |
| Filter networks, summing amps | — | One network per channel |
| Mode relays | One coil per relay | DPDT contacts switch each channel |
| Digital decoding, DAC | One IC each | Two channels inside each IC, never summed |
| MCU, display | One each | — |

### 4.2 Mode routing (HW-MODE-001 … 004)

| Selector position | K-EQ1 | K-EQ2 | Path |
| --- | --- | --- | --- |
| 1 Bypass | off | off | Stage 2 → pad → volume |
| 2 Graphic | on | off | Stage 2 → GEQ → pad → volume |
| 3 Parametric | on | on | Stage 2 → PEQ → pad → volume |
| 4 Auto digital (not implemented) | off | off | Same as bypass |

Relay de-energized state = bypass, so a dead MCU leaves the path in bypass (HW-MODE-003). The rejected alternative (DEC-13) was a multi-pole rotary switch in the audio path.

### 4.3 Mode 1 — Bypass

Active stages: input RF filter, input relays, Stage 1 (×1), Stage 2 (×1), K-EQ1 contacts, −12 dB pad, volume pot, output buffer, K-MUTE, Stage 4. No EQ op-amp is in the path (HW-EQ-101). Bypass gain equals flat-EQ gain within ±0.5 dB (HW-EQ-102): both EQs are designed for unity gain at 0 dB settings. The EQ blocks stay connected to Stage 2 in every mode, so Stage 2 sees the same load and the volume pot is always driven from the K-EQ1 common (HW-EQ-103).

### 4.4 Mode 2 — 10-band graphic EQ

- Bands (HW-EQ-010): 31.5, 63, 125, 250, 500 Hz, 1, 2, 4, 8, 16 kHz.
- Range ±12 dB, centre detent (HW-EQ-011); Q ≈ 1.8 at full boost/cut, proportional-Q (HW-EQ-012).
- Topology (HW-EQ-013): series-resonant gyrator cells (L\_eq = R1·R2·C1) on the slider wipers in a non-inverting boost/cut network; one network per channel.
- Controls (HW-EQ-014): 10 × 3-gang 10 kΩ linear sliders.
- Parts (HW-EQ-015): polypropylene or C0G ±2 % capacitors; 0.1 % thin-film resistors where they set frequency.

Starting-point cell values (R1 = 1 kΩ, R2 = 47 kΩ, E12 capacitors, ideal gyrator; to be confirmed by SPICE and bench, since slider and summing resistances shift the effective Q):

| Band | Cs | C1 | L\_eq | Calculated f0 | Cell Q |
| --- | --- | --- | --- | --- | --- |
| 31.5 Hz | 2.7 µF | 220 nF | 10.3 H | 30.1 Hz | 1.96 |
| 63 Hz | 1.5 µF | 82 nF | 3.85 H | 66.2 Hz | 1.60 |
| 125 Hz | 680 nF | 47 nF | 2.21 H | 129.9 Hz | 1.80 |
| 250 Hz | 330 nF | 27 nF | 1.27 H | 245.9 Hz | 1.96 |
| 500 Hz | 180 nF | 12 nF | 0.564 H | 499.5 Hz | 1.77 |
| 1 kHz | 82 nF | 6.8 nF | 0.320 H | 983 Hz | 1.97 |
| 2 kHz | 47 nF | 2.7 nF | 0.127 H | 2061 Hz | 1.64 |
| 4 kHz | 22 nF | 1.5 nF | 0.0705 H | 4041 Hz | 1.79 |
| 8 kHz | 12 nF | 680 pF | 0.0320 H | 8127 Hz | 1.63 |
| 16 kHz | 5.6 nF | 390 pF | 0.0183 H | 15.7 kHz | 1.81 |

E12 rounding gives centre-frequency errors up to ≈ 5 %; E24 values reduce them (DEC-15). Op-amps: 10 gyrators + 1 summing amp per channel = 22 sections (11 dual packages).

### 4.5 Mode 3 — 3-band parametric EQ

- Bands (HW-PEQ-001): Low 20–400 Hz, Mid 200 Hz–5 kHz, High 1–20 kHz.
- Per band (HW-PEQ-002): gain ±12 dB, f0 over its range, Q 0.5–5.
- Topology (HW-PEQ-003): one state-variable filter (summer + two integrators) per band per channel; band-pass output to a boost/cut pot around an inverting summing stage per channel.
- Adjustment (HW-PEQ-004): f0 by a tracking resistor pair in the integrators, Q by the damping resistor, gain by the boost/cut pot.
- 3 bands, 9 physical controls (frequency, Q, gain per band). Gangs: frequency 4 audio + 1 sense; Q and gain 2 + 1 each — 24 audio gangs and 9 sense gangs in total.
- Op-amps (HW-PEQ-005): 3 per SVF × 3 bands × 2 channels + 2 summing = 20 sections (10 dual packages).
- If the 5-gang control cannot be sourced (DEC-14, RISK-05): (a) tune both channels from one control voltage through matched VCA/OTA cells (one gang, but distortion must meet the system target); (b) stepped frequency switches with matched resistor ladders (exact L/R matching; a resistor-coded sense pole for the MCU).

### 4.6 Mode 4 — Automatic digital EQ (FUT, documentation only)

Not implemented: no algorithm, coefficients, control loop or DSP hardware is in the initial scope.

- **Role:** a future process that measures the acoustic response with a microphone and computes correction filters.
- **Position in the path:** a DSP between the I²S mux and the DAC (digital sources need no ADC); for the analog inputs, an ADC after Stage 2 feeding that DSP.
- **Future interfaces:** I²S in/out on the DSP; SPI or I²C from the MCU; microphone preamp + ADC; coefficient storage; a route from the DAC output back into the analog path for analog sources.
- **Dependencies:** DSP choice, ADC/DAC sample-rate plan, MCU bus capacity, firmware states for measuring/correcting/failed, a measured-response display mode.
- **Selecting is not operating:** position 4 only produces a selector reading.
- **Current behaviour (DEC-06):** bypass relays, display shows "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE", flat trace, distinct LED pattern; no correction applied.
- **Low-cost reservation:** route the I²S lines between mux and DAC through 0 Ω links or test points so a later board revision can insert a DSP. No ADC, DSP or microphone is fitted (CR-09).

### 4.7 Gain staging (HW-GAIN-001 … 005, CR-19)

The signal stays at line level (2 V RMS) through the front end and the EQ, where the noisy stages are, and is attenuated only after the EQ, so EQ noise falls with the volume. Only the unity-gain output buffer and Stage 4 follow the volume control.

- **Front-end limit:** ±17 V rails; with ≈ 1.5 V allowed for op-amp output swing (OPA1612 swings within 0.6 V of the rails into 2 kΩ), the front end clips at ≈ 15.5 V peak (≈ 11.0 V RMS).
- **Sources:** RCA 2 V RMS (2.83 V peak); jack 1 V RMS × 2 (+6 dB, §3.1) = 2 V RMS; DAC 0 dBFS through its pad = 2.0 V RMS. All three arrive at Stage 1 at the same 2 V RMS maximum.
- **Stage 1 and Stage 2:** ×1 (HW-GAIN-002); Stage 2 becomes a follower (Rf = 0 Ω, or the gain network removed).
- **Pad (HW-GAIN-004):** −12 dB divider at the K-EQ1 common, before the volume pot: 3.0 kΩ series, 1.0 kΩ shunt (in parallel with the volume pot, taken as 50 kΩ from the 12.5 kΩ worst-case source impedance in §7.3): ratio 0.246, −12.2 dB, 0.74 kΩ output impedance, 4.0 kΩ load on the EQ outputs and Stage 2 (2.8 mA peak at full boost). Starting values; final values in SPICE.
- **Stage 4:** ×20, 26 dB (HW-GAIN-003): rated 10 W / 8 Ω at ≈ 0.45 V RMS input; ±28 V swing limit (≈ 20 V peak, ≈ 25 W / 8 Ω) at ≈ 0.71 V RMS.

| Point | Flat EQ | +12 dB EQ boost | Limit / note |
| --- | --- | --- | --- |
| Source (RCA, jack after +6 dB, DAC) | 2.0 V RMS | 2.0 V RMS | HW-IN-003 |
| After Stage 1 and Stage 2 (×1) | 2.0 V RMS | 2.0 V RMS | — |
| After EQ | 2.0 V RMS (2.83 V peak) | 7.96 V RMS (11.3 V peak) | 15.5 V peak: margin ≈ 2.8 dB at full boost (HW-GAIN-001) |
| After −12 dB pad | 0.50 V RMS | 2.0 V RMS | — |
| Volume at maximum → output buffer (×1) | 0.50 V RMS | 2.0 V RMS | — |
| Stage 4 output (×20) | ≈ 10.0 V RMS ≈ 14.2 V peak: ≈ 12.6 W / 8 Ω, ≈ 3 dB below clipping | Overdriven: turn the volume down ≈ 9 dB | Rated 10 W at volume ≈ −1 dB |

The volume control cannot protect the EQ from clipping, because the EQ comes first; that is handled by the level plan above. Adjacent graphic bands boosted together can exceed +12 dB and use up the 2.8 dB margin; this is checked in the gain-staging SPICE (Hardware Requirements §6.3, experiment 1).

### 4.8 Noise, distortion and slew-rate budget (HW-FE, HW-SYS, CR-20)

The whole-system limits are split between the parts of the chain so each stage can be designed and tested on its own. All figures are allocations, not predictions; the SPICE noise analysis (experiment 1) and the bench confirm them.

**Noise (A-weighted, at the speaker terminals, volume at maximum, RCA input shorted).** 100 dB(A) below 8.94 V RMS allows 89 µV(A) in total. With the volume at maximum, the gain from the EQ output to the speaker is −12 dB (pad) + 26 dB (Stage 4) = +14 dB, ×5.

| Contribution | Allowance at the speaker | Referred to its own output | Requirement |
| --- | --- | --- | --- |
| Output buffer + Stage 4 (residual) | ≤ 30 µV(A) | — | HW-SYS-003 |
| Front end + EQ + pad (Stage 1 to the volume pot) | ≤ 84 µV(A) | ≤ 17 µV(A) at the EQ output | HW-SYS-001/002 |
| **Total** (RMS sum) | **≤ 89 µV(A)**, SNR ≥ 100 dB(A) | — | HW-SYS-001/002 |

The EQ's 17 µV(A) is the tightest figure in the budget (RISK-11): it covers Stage 1, Stage 2, the active EQ (up to 22 op-amp sections for the graphic EQ) and the pad's thermal noise. It favours low resistor values in the EQ networks and the OPA1612 wherever the source impedance is low (§7.3).

**Distortion (worst-case sum, power stage + front end).**

| Measure | Power stage (§8) | Front end | Whole system |
| --- | --- | --- | --- |
| THD+N, 1 kHz, 10 W / 8 Ω | ≤ 0.005 % (REQ-07) | ≤ 0.002 % (HW-FE-001) | ≤ 0.007 % (HW-SYS-004) |
| THD+N, 20 Hz–20 kHz, 10 W / 8 Ω, 80 kHz BW | ≤ 0.01 % (HW-DIST-002) | ≤ 0.002 % | ≤ 0.012 % (HW-SYS-005) |
| SMPTE IMD | ≤ 0.01 % (HW-DIST-004) | ≤ 0.002 % (HW-FE-002) | ≤ 0.012 % (HW-SYS-006) |
| CCIF IMD | ≤ 0.005 % (HW-DIST-005) | 0.002 % allowance | ≤ 0.007 % (HW-SYS-007) |

**Slew rate.** Stage 4 alone ≥ 40 V/µs (REQ-06); every front-end op-amp ≥ 10 V/µs (HW-OPA-001, 9.7 V/µs needed at 15.5 V peak, 100 kHz); whole system ≥ 25 V/µs at the speaker (HW-SYS-008). In the whole chain the limit is Stage 4 and the overall bandwidth, not the front end: the front end runs at ≤ 2.8 V peak for rated power, and the input RF filter (723 kHz) and the pad/volume network (≤ 0.74 kΩ source) are far faster than the need.

**Digital sources.** The PCM5102A adds its own noise and distortion on the Bluetooth and optical paths; these are not inside the HW-SYS limits, which are verified on the RCA input. The DAC's datasheet figures are to be checked and recorded at the digital-input bring-up (experiment 6).

## 5. Frequency-response display

A 320 × 240 SPI colour TFT shows a Bode-style magnitude plot (dB versus log frequency) that the MCU **calculates** from the sensed positions of the EQ controls; it is never a measurement, and it says so on screen. Redraws happen only when a control moves, at most 10 times per second, so the display bus is quiet almost all the time.

### 5.1 Display hardware

- **Panel (HW-DISP-001):** 2.4–2.8 in, 320 × 240 IPS TFT, ST7789V-class controller on glass, 4-wire write-only SPI, bare panel with FPC on a board connector in Zone D (no breakout board).
- **Backlight (HW-DISP-002):** LED string with a constant-current driver; fixed, or PWM-dimmed at ≥ 25 kHz with an RC-filtered drive to keep products out of the audio band (DEC-16).
- **SPI (HW-DISP-003):** clock ≤ 10 MHz with series damping resistors at the MCU, chosen for low EMI rather than frame rate.
- Rejected: e-paper (≥ 1 s refresh cannot follow a slider) and any graphics processor (not needed at this redraw rate). Alternative: 256 × 64 greyscale OLED (SSD1322 class), no backlight but burn-in risk from static grid lines.

### 5.2 Plot content

- Axes (HW-DISP-010): 20 Hz–20 kHz log with decade grid; ±15 dB linear, grid every 3 dB.
- Label (HW-DISP-011): "CALCULATED" beside the curve always; "measured" never appears in the initial scope.
- Status line (HW-DISP-012): source (RCA / Jack / Bluetooth + link state / Optical + lock and sample rate), EQ mode, fault icon.
- Per mode (HW-DISP-013): flat 0 dB "BYPASS"; graphic curve plus 10 band markers; parametric curve plus a marker at each f0; position 4 shows "AUTO EQ — NOT IMPLEMENTED · BYPASS ACTIVE" with a flat line.

### 5.3 How settings are obtained

- Each control's sense gang is a divider across a 3.0 V reference that is also the MCU ADC reference, so readings are ratiometric (HW-DISP-020).
- 19 sense outputs (10 graphic + 9 parametric) reach the ADC through three 8:1 analog multiplexers with an RC filter of ≤ 100 Hz each (HW-DISP-021).
- Per-control calibration tables in MCU flash convert ADC codes to band gain (dB), f0 (Hz) and Q, capturing pot taper and network behaviour; generated from SPICE of the final networks and confirmed on the bench (HW-DISP-022).

### 5.4 Calculated-response model and its limits

- Each band modelled as a second-order peaking section; the curve is the dB sum of the bands at ≥ 64 log-spaced points.
- Ignored: band interaction, component tolerances, gang mismatch, and everything outside the EQ (preamp, volume, power amp, loudspeaker, room). Accuracy target ±1 dB against SPICE of the nominal network at each band centre (DEC-17).
- Changing EQ component values requires regenerating the tables.

### 5.5 Update behaviour (HW-DISP-030)

Controls are scanned every 20 ms; a change beyond a hysteresis band (≈ 0.25 dB equivalent) triggers a redraw; redraws are limited to 10 per second; with no change there is no SPI traffic apart from status updates.

### 5.6 Future digital EQ representation (FUT)

A future DSP EQ could be drawn by evaluating its active coefficients with the same code, labelled "DIGITAL EQ — CALCULATED". A measured acoustic response would need the future microphone path and a different line style labelled "MEASURED". Neither is implemented.

## 6. ADC, DAC and digital audio routing

The initial design has no audio ADC and no DSP (HW-ADC-001/002). Both analog inputs stay analog from connector to loudspeaker; the only conversion is one D/A step for the Bluetooth and optical streams, before K-SRC (HW-DAC-010). The MCU's internal ADC reads control positions and monitoring voltages only.

### 6.1 Implemented paths

| Source | Conversions | Chain |
| --- | --- | --- |
| RCA | None | RCA → RF filter → K-ANA (off) → K-SRC (off) → front end |
| 3.5 mm jack | None | Jack → RF filter → K-ANA (on) → K-SRC (off) → front end |
| Bluetooth | One D/A | IS2083BM I²S (host) → SN74LVC157A → PCM5102A → pad → K-SRC (on) |
| Optical | Optical-to-electrical, one D/A | TOSLINK → CS8416 (I²S host) → SN74LVC157A → PCM5102A → pad → K-SRC (on) |

### 6.2 Digital audio interfaces

| Interface | Signals | Direction | Purpose |
| --- | --- | --- | --- |
| I²S-BT | BCK, LRCK, DATA, 3.3 V CMOS | IS2083BM → mux | Bluetooth audio |
| I²S-OPT | BCK, LRCK, DATA, 3.3 V CMOS | CS8416 → mux | Optical audio |
| I²S-DAC | BCK, LRCK, DATA | mux → PCM5102A | Selected stream; future DSP insertion point (0 Ω links) |
| DAC-AOUT | Line level, ground-centred L/R | PCM5102A → pad → K-SRC | Analog result |

The I²S lines are kept short on the rear board; only the 3.3 V select and mute lines from the MCU cross to it.

### 6.3 Future digital-processing path (FUT, not fitted)

| Element | Future function |
| --- | --- |
| DSP (SigmaDSP-class audio processor) | Automatic EQ filters, inserted at I²S-DAC |
| Stereo audio ADC after Stage 2 | Digitize RCA or jack input for the DSP |
| Microphone preamp + ADC | Acoustic measurement |
| Return path DAC → analog front end for analog sources | Not designed |

Automatic EQ, measured-response display, room correction and any digital processing of the analog inputs are unimplemented; selector position 4 enables none of them.

## 7. Operational amplifiers

The front end needs only 1.95 V/µs for full-swing 20 kHz, and 9.7 V/µs to honour 100 kHz bandwidth at full swing on ±17 V rails; both recommended op-amps exceed 20 V/µs. The real selection drivers are noise at each stage's source impedance and bias current at high impedances. Hence a JFET-input part where impedances are high (input buffer, gyrators, integrators) and a low-noise bipolar part where they are low (preamp, summing, output buffer). TL072 is removed from the audio path.

### 7.1 Slew-rate derivation

SR ≥ 2π · f · V\_peak

| Stage group | V\_peak | f | Minimum SR |
| --- | --- | --- | --- |
| Front end (±17 V) | 15.5 V | 20 kHz | 1.95 V/µs |
| Front end (±17 V) | 15.5 V | 100 kHz | 9.74 V/µs |
| Stage 4 (full ±28 V swing) | 20 V | 20 kHz | 2.51 V/µs |
| Stage 4 (full ±28 V swing) | 20 V | 100 kHz | 12.6 V/µs (REQ-06 specifies 40 V/µs, ≈ 3.2× margin) |

Hence HW-OPA-001: SR ≥ 10 V/µs for every front-end op-amp.

### 7.2 Candidate devices (datasheet typical values)

| Part | Input | SR | GBW | e\_n at 1 kHz | THD+N at 1 kHz | I\_B | Supply | Use |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [OPA1642](https://www.ti.com/product/de-de/OPA1642) | JFET | 20 V/µs | 11 MHz | 5.1 nV/√Hz | 0.00005 % | 20 pA max | ±2.25 to ±18 V | High-Z stages |
| [OPA1612](https://www.ti.com/product/OPA1612-Q1) | Bipolar | 27 V/µs | 40 MHz | 1.1 nV/√Hz | 0.000015 % | 250 nA max | ±2.25 to ±18 V | Low-Z stages; swing within 0.6 V of rails into 2 kΩ |
| OPA2134 | JFET | 20 V/µs | 8 MHz | 8 nV/√Hz | 0.00008 % | ≈ 5 pA | ±2.5 to ±18 V | CONF Rev. 2.0 Stage 1; acceptable |
| NE5532 | Bipolar | 9 V/µs | 10 MHz | 5 nV/√Hz | — | ≈ 200 nA | ±5 to ±15 V | Below HW-OPA-001 margin |
| TL072 | JFET | 13 V/µs | 3 MHz | ≈ 18 nV/√Hz | ≈ 0.003 % | ≈ 30 pA | ±18 V | DC servo only |

OPA1642 and OPA1612 figures are from TI product pages; their datasheet test conditions (typically G = +1, 3 V RMS, 2 kΩ, 80 kHz bandwidth) must be checked before relying on them. OPA2134, NE5532 and TL072 figures are from memory and **unverified**. IMD is not stated on the product pages and is **OPEN** until measured in circuit.

### 7.3 Stage assignment

| Stage | Source impedance | Part | Reason |
| --- | --- | --- | --- |
| Jack gain stage (×2) | Up to 100 kΩ | OPA1642 | JFET: same reason as Stage 1 |
| Stage 1 Z-buffer | Up to 100 kΩ | OPA1642 (or OPA2134) | JFET: bias current × 100 kΩ negligible |
| Stage 2 preamp | Low (follower at ×1) | OPA1612 | Lowest voltage noise |
| GEQ gyrators (20) | Up to 47 kΩ | OPA1642 | Bipolar bias current would cause offsets and noisy pots |
| GEQ/PEQ summing | ≈ 10 kΩ | OPA1612 | Low noise, high loop gain |
| PEQ SVFs (18) | 1–100 kΩ | OPA1642 | Low bias current across the tuning range |
| Output buffer | ≤ 12.5 kΩ (volume pot) | OPA1612 | Drives Stage 4's 3.3 kΩ and cable via 47 Ω |
| DC servo (Stage 4, §8) | 2.2 MΩ | OPA134 / TL071 (CONF) | Outside the forward path; the output offset equals the op-amp's own Vos (simulation round 2: OPA134, TL071H and OPA141 all within REQ-08) |

### 7.4 Open evaluation items

| Parameter | Status |
| --- | --- |
| Output swing and current into each load (incl. volume pot at minimum) | Verify by simulation |
| Common-mode range and JFET phase-reversal margin near the negative rail | OPEN |
| Stability of gyrators and SVFs with layout parasitics | OPEN — SPICE + bench |
| System noise budget for 40 EQ sections | Target set: ≤ 17 µV(A) at the EQ output (§4.8, HW-SYS-002); verify by SPICE noise analysis |
| Front-end THD/IMD target | Target set: ≤ 0.002 % (HW-FE-001/002) |
| Channel matching | Dual packages per stage (HW-OPA-003); pot tracking dominates |

## 8. Power amplifier (Stage 4)

Stage 4 keeps the circuit specified in Rev. 2.0 §4 (CONF): Lin topology with DMMT5401/5551 LTP and cascode VAS, drivers (TTC004B/TTA004B on the PCB, MOD: DEC-28), IRFP240/IRFP9240 output, Miller compensation with RHP-zero nulling (Cc = 47 pF, Rz = 330 Ω, Clead = 1 pF; OPEN, DEC-27), DC servo (MOD: ESP non-inverting, DEC-29), closed-loop gain 16 (24.08 dB) in Rev. 2.0, Zobel and Thiele networks and 0.33 Ω/5 W source resistors. The Rev. 2.0 protection parts (gate Zeners, speaker-protection IC and relay, 80 °C switch, rail fuses) were removed in Rev. 0.4 (CR-22); Stage 4's protections are redesigned from zero (Hardware Requirements §4.13), apart from the 65 °C cut-off of §8.1. The topology, parts and ±28 V rails are kept; CR-18 lowers the rated power and sets the idle current to 450 mA per channel, and CR-19 raises the closed-loop gain to 26 dB (×20; feedback ratio Rf/Rg from 15 to 19). Simulation rounds 1 and 2 (`docs/simulation-reports/`) re-checked the circuit at the new idle current and gain and set the input stage, the drivers and the DC handling below (CR-23). Still open before schematic capture: the compensation and the choice between the two R\_E options (DEC-27; with the Rev. 2.0 Miller values no tested setting meets HW-DIST-002 at 20 kHz, two-pole compensation does), and the bias network (§8.1; round 1 found the ×4 heatsink-sensor design settles at 600–770 mA when hot).

| Change | Specification | Req. |
| --- | --- | --- |
| Supply | Rails from the SMPS (§9); Rev. 2.0's 22 Ω + 100 µF front-end RC filter kept | HW-PA-001 |
| Thermal | Shared heatsink for both channels; 65 °C normally-closed thermostat in the main converter's enable line switches off ±V\_PA (§8.1). MCU status and speaker behaviour on a trip are part of the protection redesign (DEC-26) | HW-PA-003, HW-THM-001 … 006, DEC-26 |
| Bias | Two-part bias network: BD139 multiplier on the heatsink (×4, thermal tracking) in series with a TL431 shunt reference (temperature-flat, select-on-test); fail-safe trimmer (§8.1) | HW-THM-006, DEC-25 |
| Input stage (MOD, CR-23) | Input pair (DMMT5401) with emitter degeneration R\_E per side: **two options, 100 Ω or 220 Ω**, chosen with the compensation after simulation round 3 (DEC-27). Without degeneration (the prototype) the loop has 15° of phase margin and oscillates. Active-load current mirror (DMMT5551) with **470 Ω emitter resistors**: lowest noise of the values that fit (10.3 µV(A) against 16.9 µV(A) without them), no stability or distortion cost; larger values are not usable with this VAS (≈ 1 kΩ saturates the mirror). Tail current source: **simple**, one transistor without a cascode; a cascode gave no measurable gain in supply rejection, noise, stability or distortion. | REQ-07, HW-DIST-001 … 003, HW-SYS-003, DEC-27 |
| Drivers (MOD, CR-23) | **TTC004B / TTA004B**, mounted on the PCB (not on the heatsink). MJE15032 / MJE15033 dropped: their ≈ 90 pF base–collector capacitance slows the rising edge (21 against 32 V/µs) with 18 % square-wave overshoot, and gives the smallest margins with R\_E 100 Ω | HW-THM-006, REQ-06, DEC-28 |
| Input | Stage 4 input impedance 3.3 kΩ loads the output buffer | HW-PA-004 |
| DC handling (MOD, CR-23) | **ESP non-inverting DC servo** (Elliott, sound-au.com DC-servo article): output → 2.2 MΩ / 100 nF low-pass → op-amp integrator (2.2 MΩ, 100 nF) → injection resistor (10 × Rf) into the feedback node. Output offset = the servo op-amp's own Vos (OPA134 0.5 mV, TL071H ≤ 4.0 mV at its datasheet maximum); −3 dB at 0.075 Hz. Coupling capacitors rejected: 7–163 mV of output offset in every simulated variant, outside REQ-08 even with the input resistor equal to Rf. The Rev. 2.0 servo (inverting integrator into the inverting input) is positive feedback at DC and latches; not used | REQ-08, REQ-05 (F-04), DEC-29 |
| Gain | 26 dB (×20); rated 10 W / 8 Ω at ≈ 0.45 V RMS input, swing limit at ≈ 0.71 V RMS | HW-GAIN-003 |
| Operating point | ±V\_PA = ±28 V (Rev. 2.0, kept); rated output 12.6 V peak for 10 W / 8 Ω (1.6 A) and 20 W / 4 Ω (3.2 A); maximum swing ≈ 20 V peak, ≈ 4 dB of headroom above rated power; Iq = 450 mA per channel gives Class A to ≈ 3.2 W / 8 Ω and ≈ 25 W idle dissipation per channel | REQ-02 … REQ-04, DEC-04 |
| Distortion | THD+N and IMD limits and test conditions of Hardware Requirements §4.9, measured at the speaker terminals; Stage 4's share of the whole-system budget (§4.8) | REQ-07, REQ-11, HW-DIST-001 … 005, HW-SYS-003 |

Open findings carried from the requirements review: the DC servo makes the low corner non-zero (F-04, restate REQ-05; the ESP servo gives −3 dB at 0.075 Hz in simulation round 2); F-05 (4 Ω headroom) and F-06 (idle current) are closed by CR-18 and DEC-04.

### 8.1 Thermal design and bias network (HW-THM, CR-21)

All derivations, inputs and assumptions are in Hardware Design Calculations §8 (thermal) and §9 (bias network). Datasheets used: IRFP240 and IRFP9240 (Vishay), BD139 (onsemi), in `docs/datasheets/`.

**Heat sources.** With 450 mA idle on ±28 V, idle is the hottest steady condition into 8 Ω:

| Condition (per channel) | Stage 4 dissipation | Per MOSFET |
| --- | --- | --- |
| Idle | 25.2 W | 12.6 W |
| 10 W into 8 Ω, continuous sine | 22.9 W | 11.4 W |
| 20 W into 4 Ω, continuous sine | 38.7 W | 19.3 W |
| Worst case: 4 Ω sine at ≈ 38 W output (inside the headroom) | 41.4 W | 20.7 W |

**Heatsink.** One finned extrusion carries both channels' MOSFETs, each channel's BD139 sensing transistor (next to its own MOSFET pair) and the cut-off thermostat (HW-THM-002). Design point: idle, both channels, 50.4 W, at 35 °C ambient and ≤ 55 °C heatsink (HW-THM-003):

- Required heatsink-to-ambient thermal resistance: **≤ 0.40 °C/W**, natural convection, fins vertical; chosen with margin on the manufacturer's curve (RISK-12).
- Mounting: TO-247 tabs are the drains (at ±V\_PA), so each MOSFET and each BD139 sits on an insulating pad; ≈ 0.5 °C/W case-to-heatsink is assumed (the datasheet's 0.24 °C/W applies only to a bare, greased tab).

| Case | Heatsink (35 °C ambient) | Heatsink (25 °C ambient) | Hottest MOSFET junction |
| --- | --- | --- | --- |
| Idle | 55 °C | 45 °C | 72 °C |
| 10 W into 8 Ω continuous | 53 °C | 43 °C | — |
| Music into 4 Ω (≈ 1/8 of full power) | 54 °C | 44 °C | — |
| 20 W into 4 Ω continuous sine | 66 °C: inside the 62–68 °C trip band | 56 °C | — |
| At the latest trip, worst device power | 68 °C | — | 96 °C average; ≤ 119 °C at the worst instantaneous point (limit 125 °C, HW-THM-004) |

Continuous full-power sine into 4 Ω is a test-bench condition, not music; the power and distortion tests into 4 Ω are run at a 25 °C lab ambient (Hardware Requirements §4.12).

**Safe operating area.** The datasheets give only pulse lines (10 µs to 10 ms at a 25 °C case) and no DC line, so continuous operation is limited by the thermal rating: P ≤ (150 °C − T\_case) / 0.83 °C/W. The worst instantaneous point is 49 W at V\_DS = 14 V, I\_D = 3.5 A (4 Ω, 14 V output), inside that limit and at low V\_DS.

**Thermal cut-off (HW-THM-005).** A normally-closed bimetal thermostat, 65 °C ± 3 °C, screwed to the heatsink between the two channels, in series with the enable/brown-in input of the main (LLC) converter controller. Above 65 °C it opens, the controller stops, and ±V\_PA falls for both channels: the MOSFETs lose their supply, so the 50 W idle heat stops too. When the heatsink has cooled by the thermostat's reset differential (typically 10–15 °C, part-dependent), the contact closes and the rails restart through the normal soft start. Only the logic-level enable line passes through the thermostat, so a small part suffices. The auxiliary converter keeps running, so the MCU and front end stay powered. Speaker behaviour and any status signal to the MCU on a trip are part of the protection redesign (DEC-26).

**Bias network (HW-THM-006).** The bias voltage between the two gates is split in two parts with separate jobs:

```
 VAS current source (6.5 mA, top driver base)
        │
        ├── R1 = 3.0 kΩ ──┐                      BD139 on the heatsink: thermal tracking, fine trim
     BD139 C           BD139 B
        │                 │
     BD139 E ── R2 = 910 Ω + 200 Ω trimmer (rheostat, wiper tied to one end)
        │
        ├────────┬─────── TL431 cathode
        │     Ra = 10 kΩ                         TL431 on the PCB: temperature-flat, coarse setting
        │       REF
        │     Rb = select-on-test (3.3 … 7.5 kΩ)
        │        │
        └────────┴─────── TL431 anode
        │
 VAS output (bottom driver base)
```

V\_bias ≈ 10.6 V (typical) = V\_T (BD139 multiplier, ≈ 2.6 V, ≈ −8 mV/°C: tracks the MOSFETs) + V\_flat (TL431, ≈ 7.8 V, temperature-flat, set once per MOSFET pair).

| Part | Values (VAS current 6.5 mA) | Function |
| --- | --- | --- |
| BD139 multiplier, on the heatsink next to its channel's MOSFETs | R1 (base–collector) = 3.0 kΩ; R2 (base–emitter) = 910 Ω fixed + 200 Ω 25-turn trimmer wired as a rheostat; divider current ≈ 0.65 mA | Multiplication ×3.70 … ×4.30, V\_T = 2.41 … 2.80 V, −7.4 … −8.6 mV/°C: matches the MOSFET pair's ≈ −8 mV/°C |
| TL431 shunt reference, industrial grade (−40 … +85 °C), on the PCB, in series under the multiplier | Ra (cathode–REF) = 10 kΩ; Rb (REF–anode) select-on-test, E24: 7.5, 6.2, 5.6, 5.1, 4.7, 4.3, 3.9, 3.6, 3.3 kΩ (V\_flat = 5.84 … 10.06 V typ); ≈ 6 mA cathode current, ≈ 47 mW | Covers the MOSFETs' gate-threshold spread (bias 8.6 … 12.6 V needed) and the TL431's own ±2 % tolerance; 4.7 kΩ (7.82 V) is the typical value |
| Capacitor across the bias network | **None.** The TL431 datasheet in `docs/datasheets/` gives no stability chart; a capacitor may be added only after checking it against a datasheet that does | — |

- **Why a TL431, not a resistor (DEC-25 resolved):** the VAS current source (BJT with cascode, base referenced to two diodes) sets I = (2·V\_D − V\_BE) / R\_E, which drifts ≈ −0.31 %/°C. Through a 1.2 kΩ resistor that would remove ≈ 240 mA of idle current over a 20 °C rise inside the chassis. The TL431 holds V\_flat ≈ 2.50 V × (1 + Ra/Rb) independently of the current through it (0.15 Ω typ dynamic impedance), so neither the source's drift nor signal-related current changes reach the bias; its own drift moves the idle current by only 2 … 8 mA over a 20 °C chassis rise (Calculations §9.5).
- **Trim:** the trimmer only fine-tunes: ≈ 0.39 V over its whole travel, ≈ ±95 mA of idle current, ≈ 8 mA per turn. The coarse setting is the choice of Rb.
- **Fail-safe:** the trimmer sits in R2 as a rheostat with its wiper tied to one end; if the wiper loses contact, R2 goes to its maximum and the bias goes **down**. Rb is the select-on-test part because an open Rb also lowers the bias (the TL431 falls to 2.5 V). An open Ra or TL431 raises the bias, as an open element in any bias network does; these are fixed parts.
- **Thermal compensation stays fixed:** anywhere in the trimmer's range the tracking stays between −7.4 and −8.6 mV/°C; a plain multiplier making the whole 10.6 V would drift about −33 mV/°C, four times too much, and lose most of the idle current as the heatsink warms.
- **Drivers on the PCB:** their V\_BE is not tracked by the heatsink. Their own heating from the standing current between their emitters lowers their V\_BE slightly and raises the idle current a little; this is checked in the heat run, not compensated.

**Bias set-up procedure (first power-up of each channel).**

1. Trimmer at maximum resistance (minimum bias); power-amp rails from a current-limited bench supply or through series resistors.
2. Measure V\_GS of the MOSFET pair at 450 mA (or the bias voltage needed) and fit Rb from the E24 set.
3. Set 450 mA with the trimmer: 149 mV across one 0.33 Ω source resistor.
4. Heat run to equilibrium on the shared heatsink with both channels idling; re-measure: 405–495 mA (HW-THM-006).

## 9. Power supply — low-noise switching proposal

The linear toroidal supply is replaced by two isolated converters: a **resonant LLC half-bridge** for the power-amplifier rails and a small **auxiliary flyback** for the analog and digital rails, followed by LC filtering and ultra-low-noise linear post-regulators. This is a proposal only: nothing has been built, simulated or validated, and an offline SMPS needs qualified mains-safety review (DEC-01).

### 9.1 Rails and power budget (estimates)

| Rail | Load | Voltage | Current (estimate) | Power |
| --- | --- | --- | --- | --- |
| ±V\_PA | Stage 4, both channels | ±28 V nominal (see §9.6) | 2.0 A average per rail at rated 20 W into 4 Ω, both channels; 10 A peak per rail at full swing | ≈ 113 W + idle |
| — idle | Class A bias | — | 0.45 A per channel (DEC-04) | ≈ 50 W |
| ±20 V → ±17 V | Front-end op-amps, servos, jack gain stage | LDO | ≤ 150 mA per rail | ≈ 6 W |
| +6.5 V → 3.3 / 3.8 V | MCU, display, IS2083BM, CS8416, DAC, relays, LEDs | LDOs | ≤ 0.6 A | ≈ 4 W |
| **Total** |  |  |  | **≈ 175 W** at rated power (idle counted on top, conservative) |

Rating per HW-PSU-001: ≥ 1.25 × total (≈ 220 W); ±V\_PA delivers 10 A peaks per rail for ≥ 10 ms with ≤ 1 V droop, so transients use the full headroom.

### 9.2 Topology

1. **Input:** IEC inlet, then the input protection and EMI filter listed in §9.5 (to be designed in the power-supply stage).
2. **PFC (conditional, DEC-19):** CCM boost PFC only if the input power and target region bring IEC 61000-3-2 harmonic limits into force (> 75 W equipment).
3. **Main converter:** LLC half-bridge, ZVS, minimum switching frequency ≥ 100 kHz at all loads, centre-tapped secondary with soft-recovery or synchronous rectification. Candidate controller: TI UCC25640x family (datasheet check required). Its enable/brown-in input is wired through the 65 °C heatsink thermostat (§8.1, HW-THM-005).
4. **Auxiliary converter:** small quasi-resonant flyback producing ±20 V and +6.5 V; starts before the main converter.
5. **Post-regulation:** ±17 V by low-noise LDOs on the front-panel PCB (TPS7A4701 / TPS7A3301 candidates); 3.3 V and 3.8 V by low-noise LDOs on each digital board; a separate LDO for the DAC analog supply.

Why LLC: soft switching means low dV/dt and di/dt, so less conducted and radiated EMI than a hard-switched converter at this power, typically with > 90 % efficiency. Why a separate auxiliary converter: bass-transient loading of the main rails does not modulate the analog rails, and control rails come up first.

### 9.3 Noise, ripple and EMI

- ±V\_PA: damped second-stage LC filter, then bulk capacitance sized from HW-PSU-001; ripple ≤ 50 mV p-p at the amplifier board (HW-PSU-010).
- ±17 V: ≤ 10 µV RMS, 10 Hz–100 kHz, at the front-panel PCB (HW-PSU-011).
- No switching component below 20 kHz at any load, including light-load burst modes (HW-PSU-012).
- Common-mode chokes on secondary outputs, RC snubbers on rectifiers, steel compartment, Y-capacitor return kept inside the compartment.
- Pre-compliance conducted and radiated scans on the first prototype (CISPR 32 as working reference, pending DEC-01).

### 9.4 Grounding and returns

Each converter's secondary 0 V joins the star point on its own conductor; ±V\_PA return never shares a conductor with the front-end return. Primary currents stay on the primary side; only the transformer and Y capacitors bridge the isolation barrier. Protective earth bonds to chassis at the inlet (Class I).

### 9.5 Thermal, protection, safety, sequencing

- Efficiency ≥ 90 % at 50 % load (target): ≈ 20 W of loss at full load, convection-cooled, no fan (DEC-21 resolved).
- **Protections to design in the power-supply stage** (CR-22; values depend on DEC-01 and DEC-19). Check points carried from the protection review:
  - Mains fuse: time-lag (T), high breaking capacity (H), rated ≥ 1.5 × the maximum input RMS current at minimum mains after temperature derating (≈ 0.9–3.2 A RMS input depending on mains and PFC, Hardware Design Calculations §10).
  - Surge suppression: a thermally protected MOV after the fuse, line to neutral, rated for the mains range.
  - EMI filter: X-capacitor discharge after unplugging (IEC 62368-1); earth leakage ≤ 3.5 mA for Class I.
  - Inrush limiting (e.g. NTC with bypass relay): peak current and absorbed energy within the limiter's rating; relay contacts rated for the input current; relay closes after the bulk capacitor is charged, re-opens on mains loss (hot restart), and the limiter survives a relay that fails to close.
  - Converter protections: over-current, over-voltage, over-temperature, brown-in/out and output short circuit for the main and auxiliary converters.
- Safety: reinforced isolation in transformer and opto feedback; creepage and clearance per IEC 62368-1 (working reference, DEC-01; RISK-02).
- Sequencing in hardware: auxiliary rails → main rails (soft start); when the speakers may connect is part of the protection redesign (DEC-26). The 65 °C heatsink thermostat holds the main converter off while open and lets it restart through the same sequence (§8.1). The MCU only monitors (DEC-20).

### 9.6 Power-amplifier rail regulation study

Regulating the power-amp rails is feasible and almost free, because an LLC converter regulates its output by design. Variable (tracking) rails are feasible but not justified.

| Effect | Fixed regulated rails (recommended) | Unregulated linear (Rev. 2.0) | Tracking rails, Class G/H (rejected) |
| --- | --- | --- | --- |
| Output power | Same on peaks and continuous; independent of mains | Higher on short peaks, lower when sagging | Full power on peaks |
| Peak current | Bulk capacitors + converter OCP; must cover 10 A per rail | Transformer and capacitors | Tracking-converter bandwidth |
| Dynamic headroom | None beyond set rail; set ≈ 1–2 V higher | ≈ 1–2 dB from sag | High |
| Transient response | Loop bandwidth plus bulk capacitors | Capacitor bank only | Demanding; artefact risk |
| Efficiency / dissipation | Predictable | Rectifier and transformer losses | Lowest |
| Complexity | Low | Low | High |

Recommendation: fixed regulated ±V\_PA at the Rev. 2.0 value of ±28 V, which gives ≈ 20 V peak swing, ≈ 4 dB of headroom above the rated 10 W / 20 W. Confirm the 4 Ω swing by Stage 4 simulation and bench (RISK-06); raise the rail slightly only if that headroom is not reached, after re-checking device voltage ratings, SOA and Class A dissipation. Regulating the rails keeps supply voltage constant; it does not limit or compress the audio output (the dynamic limiter remains postponed).

## 10. Control platform and hardware interfaces

One STM32G0-series microcontroller in Zone D coordinates source selection, EQ routing, display, monitoring and diagnostics. It is control-only and never carries or processes audio (HW-MCU-001). Every damage-preventing protection stays in hardware and works with the MCU absent.

### 10.1 Microcontroller

**Proposed:** ST STM32G071RBT6 (Cortex-M0+, 64 MHz, 128 KB flash, 36 KB RAM, LQFP64); pin-compatible STM32G0B1RET6 (512 KB / 144 KB) as fallback. Figures from recollection of ST documentation, to be confirmed against the datasheets.

| Criterion | Need | Fit |
| --- | --- | --- |
| GPIO | 46 (§10.6) | ≈ 59 I/O in LQFP64, ≈ 13 spare |
| Peripherals | SPI, I²C, 2 × UART, 12-bit ADC, timers, IWDG | Present |
| Processing | 13 peaking bands × 64 points ≤ 10 times/s, fixed point (no FPU) | Adequate (firmware resource estimate) |
| Display | SPI write ≤ 10 MHz, no frame buffer | Adequate |
| Debug | SWD + UART console | STM32CubeIDE, OpenOCD, ST-LINK |
| Power | < 20 mA | Negligible |
| Availability | Mainstream family | Check ST longevity programme (RISK-08) |

Configuration storage uses MCU flash with wear-levelled emulation; no external EEPROM (HW-MCU-003).

### 10.2 Monitored signals

| Signal | Need | Hardware |
| --- | --- | --- |
| Source selector (RCA, Jack, BT, Optical) | Essential | 4 GPIO, one-hot, pull-ups |
| EQ mode selector | Essential | 4 GPIO, one-hot, pull-ups |
| 19 EQ sense gangs | Essential for the display | Ratiometric dividers → RC → 3 × 8:1 mux → ADC |
| ±17 V, 3.3 V rails | Essential | Dividers → ADC |
| ±V\_PA | Optional (DEC-20) | High-ratio dividers or power-good comparator |
| PSU power-good | Optional (DEC-20) | Opto → GPIO |
| IS2083BM status, CS8416 lock/error | Essential | UART events; I²C + interrupt |
| Jack-insertion detect, mains, current, humidity, microphones | Not needed | Not fitted |

### 10.3 Controlled hardware

| Device | Drive | Default with MCU off or in reset |
| --- | --- | --- |
| K-ANA (RCA / jack) | GPIO → low-side driver (ULN2003A-class or MOSFET + flyback diode) | De-energized = RCA |
| K-SRC (analog / DAC) | Same | De-energized = analog |
| K-EQ1 (bypass / EQ) | Same | De-energized = bypass |
| K-EQ2 (graphic / parametric) | Same | De-energized = graphic |
| K-MUTE (shorts output-buffer input to ground via a resistor) | Same | De-energized = **muted** (DEC-22) |
| I²S mux select | GPIO | Pull-down = BT |
| DAC XSMT | GPIO | Pull-down = muted |
| IS2083BM reset, CS8416 reset | GPIO, open-drain | Held in reset by pull-down |
| Backlight | Timer PWM ≥ 25 kHz → constant-current driver | Off |
| LEDs (power, fault, BT link, EQ mode) | GPIO | Off |
| Main SMPS enable | Optional (DEC-20) | Enabled by hardware sequencing |

Relays: small-signal DPDT, gold-clad contacts, 5 V coil; five in total. With the MCU dead the amplifier is silent (K-MUTE), so firmware failure cannot produce unmuted transients.

### 10.4 Communication interfaces

| ID | Interface | Endpoints | Purpose |
| --- | --- | --- | --- |
| IF-01 | UART + RTS/CTS, 3.3 V | MCU ↔ IS2083BM | Bluetooth control and events |
| IF-02 | I²C, 3.3 V | MCU → CS8416 | Decoder configuration and status |
| IF-03 | GPIO interrupt | CS8416 → MCU | Lock/error change |
| IF-04 | I²S ×2 + mux | IS2083BM, CS8416 → mux → DAC | Audio (MCU not involved) |
| IF-05 | SPI, write-only | MCU → TFT | Display |
| IF-06 | ADC + analog muxes | Sense gangs, rails, NTCs → MCU | Control and monitoring |
| IF-07 | GPIO | Selectors, relays, mutes, LEDs, status | Discrete control |
| IF-08 | SWD | Probe ↔ MCU | Programming and debug |
| IF-09 | Debug UART | MCU ↔ USB-UART adapter | Diagnostics |
| IF-10 | Microchip programming interface | PC tool ↔ IS2083BM | Chip configuration (DEC-10) |

Signal-level detail is in the Firmware Specifications. No user-facing USB, Wi-Fi, network or app interface.

### 10.5 Power and I/O elements

| Element | Qty | Location / rail |
| --- | --- | --- |
| RCA input pair | 1 pair | Rear board |
| 3.5 mm stereo jack | 1 | Front panel, Zone A (DEC-24) |
| TOSLINK receptacle | 1 | Rear board, 3.3 V |
| Bluetooth antenna | 1 | Rear board, behind non-metallic window |
| Source selector, 4-position | 1 | MCU GPIO |
| EQ mode selector, 4-position | 1 | MCU GPIO |
| Graphic EQ sliders, 3-gang | 10 | Zone A + sense |
| Parametric controls (5-gang f, 3-gang Q and gain) | 9 | Zone A + sense |
| Volume pot, dual log | 1 | Zone A |
| TFT display | 1 | 3.3 V |
| LEDs | 4 | 3.3 V |
| Buttons | None (service button optional, DEC-23) | — |
| Speaker terminals | 2 pairs | Power-amp boards |
| Mains inlet, fuse, switch | 1 | Primary |

### 10.6 GPIO budget

| Function | Pins |
| --- | --- |
| Source selector (4) + mode selector (4) | 8 |
| Relay drives (K-ANA, K-SRC, K-EQ1, K-EQ2, K-MUTE) | 5 |
| I²S mux select, DAC XSMT | 2 |
| IS2083BM UART (4) + reset + status | 6 |
| CS8416 I²C (2) + interrupt + reset | 4 |
| Display SPI (SCK, MOSI, CS, D/C, RST) + backlight PWM | 6 |
| Analog mux address (3) + ADC inputs (3) | 6 |
| LEDs | 4 |
| PSU power-good (optional, DEC-20) | 1 |
| SWD + console UART | 4 |
| **Total** | **46** |

### 10.7 Component-level compliance (CR-14)

| Function | Implementation | Complies |
| --- | --- | --- |
| Bluetooth | IS2083BM chip + discrete RF match + PCB antenna; no BM83 or other module | Yes (DEC-11 resolved) |
| S/PDIF | TOSLINK receiver + CS8416 | Yes |
| DAC | PCM5102A | Yes |
| Control | Bare STM32G071 (no Nucleo or dev board) | Yes |
| Display | Bare TFT glass with FPC | Yes (a breakout board would not) |
| SMPS | Controller ICs + discrete magnetics and power devices | Yes (no open-frame module) |
| EQ, buffers | Op-amp ICs and passives | Yes |

## 11. Component recommendation list

New and changed parts only; Rev. 2.0 Stage 4 parts are carried over. "Checked" means the key figures were read from the manufacturer's page or datasheet for this revision; "to verify" means a known candidate whose figures must be confirmed against its current datasheet.

| Function | Part (manufacturer) | Selection criteria | Datasheet check | Alternatives |
| --- | --- | --- | --- | --- |
| MCU | STM32G071RBT6 (ST) | 46 GPIO, SPI/I²C/2 × UART/ADC, SWD, long-term supply | To verify | STM32G0B1RET6 (pin-compatible, more memory) |
| Bluetooth chip | **IS2083BM (Microchip) — confirmed** | A2DP sink, SBC + AAC, I²S host, UART host control, bare chip (82-ball VFBGA) | [Checked](https://www.farnell.com/datasheets/3622828.pdf) | None needed |
| S/PDIF decoder | CS8416 (Cirrus Logic) | 32–192 kHz, I²S out, I²C/SPI or hardware mode, 3.3 V, active | [Checked](https://cirrus.com/products/cs8416) | TI DIX9211, AKM AK4113 (availability to verify) |
| Optical receiver | TOSLINK receiver, 3.3 V, ≥ 15 Mb/s (e.g., Everlight PLR135, Toshiba TORX series) | Supply, data rate for 192 kHz, panel mount | To verify | — |
| RCA input | Panel-mount gold-plated RCA pair, insulated from chassis | Insulation, retention | To verify | — |
| 3.5 mm jack | Panel-mount 3.5 mm stereo TRS, insulated body (e.g., CUI SJ1-3533NG or Switchcraft 35RAPC4BHN2 class) | Insulated sleeve, panel nut, life cycles | To verify | — |
| I²S mux | SN74LVC157A (TI) | 4 × 2:1, 3.3 V, low skew | To verify | 74LVC2G157 ×3 |
| DAC | PCM5102A (TI) | No MCLK needed, 2.1 V RMS ground-centred out, hardware mode, XSMT | [Product page](https://www.ti.com/product/PCM5102A), to verify | PCM5122 (I²C control) |
| Op-amp, high-Z | OPA1642 (TI) | JFET, 20 V/µs, 5.1 nV/√Hz, 20 pA max, ±18 V | [Checked](https://www.ti.com/product/de-de/OPA1642) | OPA2134 (CONF) |
| Op-amp, low-Z | OPA1612 (TI) | Bipolar, 27 V/µs, 1.1 nV/√Hz, ±18 V | [Checked](https://www.ti.com/product/OPA1612-Q1) | LME49720 / LM4562 (to verify) |
| DC servo op-amp | OPA134 / TL071 | Low bias current, CONF | CONF from Rev. 2.0 | — |
| Analog mux (sense) | CD74HC4051 (TI) ×3 | 8:1, 3.3 V | To verify | 74HC4067 (16:1) |
| ADC reference 3.0 V | REF3030 (TI) | Low drift | To verify | — |
| ±17 V post-regulators | TPS7A4701 / TPS7A3301 (TI) | Ultra-low-noise LDOs | To verify | LT3045 / LT3094 (ADI) |
| 3.3 V / 3.8 V LDOs | TPS7A20 (TI) or similar | Low noise for DAC and IS2083BM supplies | To verify | — |
| LLC controller | UCC256404 family (TI) | LLC with integrated HV gate driver | To verify | NCP1399 (onsemi), L6599A (ST) |
| Auxiliary flyback | Integrated QR flyback controller (UCC28881 class) | ≤ 15 W, multiple outputs | To verify | — |
| Display | 2.4–2.8 in 320 × 240 IPS TFT, ST7789V on glass, FPC | SPI, no breakout board | Per panel datasheet (DEC-16) | 256 × 64 OLED, SSD1322 |
| Signal relays ×5 | Small-signal DPDT, gold-clad contacts, 5 V coil (Omron G6K or Panasonic TQ class) | Low contact resistance and thermal EMF at signal level | To verify | Analog switches rejected (distortion at ±13.5 V swings) |
| Relay drivers | ULN2003A (TI) or discrete MOSFET + diode | 5 channels, flyback protection | To verify | — |
| EQ sliders | 10 kΩ linear, 3-gang, centre detent, 45–60 mm | Gang tracking, 3-gang availability | To verify; sourcing risk (RISK-05) | — |
| Parametric controls | 5-gang (f), 3-gang (Q, gain) rotary pots | Tracking, gang count | To verify; sourcing risk (RISK-05) | §4.5 alternatives |
| EQ capacitors | Polypropylene film (WIMA FKP/MKP class) or C0G ±2 % | Low dielectric absorption | To verify | — |
| Output MOSFETs | IRFP240 / IRFP9240 (Vishay), CONF from Rev. 2.0 | R\_thJC ≤ 0.83 °C/W, T\_J ≤ 150 °C, 150 W at T\_C = 25 °C | Checked (`docs/datasheets/`) | — |
| Bias sensing transistor | BD139 (onsemi), CONF from Rev. 2.0, now on the heatsink | V\_BE ≈ 0.65 V at 10 mA, ≈ −2.0 mV/°C (datasheet Fig. 4) | Checked (`docs/datasheets/`) | — |
| Heatsink | One finned extrusion for both channels, ≤ 0.40 °C/W natural convection | Thermal resistance from the maker's curve, with margin; mounting for 4 TO-247 + 2 TO-225 + thermostat | To select | — |
| Thermal cut-off | Normally-closed bimetal thermostat, 65 °C ± 3 °C, auto-reset, screw-mount (KSD-301 class) | Tolerance ≤ ±3 °C, reset differential, logic-level contact rating | To verify | — |
| Insulating pads | Silicone or polyimide pads for TO-247 and TO-225 | ≈ 0.5 °C/W case-to-heatsink with mounting torque per datasheet | To verify | Mica + thermal grease |
| Bias trimmer | 200 Ω, 25-turn cermet, wired as a rheostat | Fail-safe wiring (§8.1) | To verify | — |
| Bias flat reference | TL431, **industrial grade (−40 … +85 °C)**, one per channel, with Ra = 10 kΩ and select-on-test Rb | V\_ref 2.50 V ± 2 % (or better rank), Z\_KA 0.15 Ω typ, I\_KA(min) ≤ 1 mA, 37 V max | Checked against SLKOR TL431 SOT-23 (`docs/datasheets/`); that part is rated only 0 … 70 °C, so choose an industrial-grade equivalent | Any maker's industrial-grade TL431 |
| Drivers | TTC004B / TTA004B (Toshiba), on the PCB (DEC-28) | hFE 140–280 at 0.1 A, Cob 12 pF (TTC) / 17 pF (TTA) typ, fT 100 MHz typ | Checked (`docs/datasheets/`); SOA at the standing current to verify | MJE15032 / MJE15033 dropped (slower rising edge, overshoot; Stage 4 round-2 report §5) |

Rev. 2.0 parts kept: DMMT5401, DMMT5551, 2N5551, 2N5401, BD139, TTC004B, TTA004B, IRFP240, IRFP9240. The MJE15032 / MJE15033 alternative driver pair (Rev. 0.3.5) is dropped (DEC-28). Superseded: KBPC2504, LM7815/LM7915 and the toroidal transformer (replaced by the SMPS and LDOs).

## 12. Incomplete and undesigned stages inventory

No stage is fully designed. Stage 4 is the most complete (all values exist) but has no simulation or measurement evidence. Rev. 2.0 had no dedicated "incomplete stages" section; its incomplete items were Stage 5 ("Definición Base") and the postponed limiter. Status: **Partial** = values exist, unverified; **Proposal** = architecture chosen, no circuit; **Undesigned** = no circuit.

| Stage | 1. Status | 2. Required changes | 3. Added parts | 4. Depends on | 5. Interfaces | 6. Unresolved | 7. Completion criteria | 8. Scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RCA input + RF filter | Partial (Rev. 2.0) | None | K-ANA relay | — | RCA → K-ANA | — | Zin ≥ 100 kΩ measured; RF f\_c within 10 % | Initial |
| 3.5 mm jack input + RF filter + gain stage | Undesigned | New | Jack, RF filter, 100 kΩ, dual OPA1642 (×2) | DEC-24 | Jack → K-ANA | Panel position | Same as RCA; gain +6 dB ± 0.2 dB; jack-to-RCA crosstalk ≥ 80 dB at 10 kHz | Initial |
| Input relays K-ANA, K-SRC | Undesigned | New | 2 relays, drivers | MCU | Inputs → Stage 1 | — | All four sources routed per §3.4 | Initial |
| Stage 1 Z-buffer | Partial | Op-amp OPA1642/OPA2134; TL072 dropped | — | §7 | K-SRC → Stage 2 | — | 0 dB ± 0.1 dB; noise budget met | Initial |
| Stage 2 preamp | Partial | Gain ×1 (CR-19, DEC-03 resolved); ±17 V rails | — | — | Stage 1 → EQ section | — | No clipping at 2 V RMS + 12 dB, ≥ 2.5 dB margin | Initial |
| Mode routing (K-EQ1/2, K-MUTE) | Undesigned | New | 3 relays, drivers | MCU | Stage 2 → EQs → volume | DEC-13, DEC-22 | Correct path in all 16 input × mode cases; click below TBD mV | Initial |
| 10-band graphic EQ | Proposal (values §4.4) | Replaces 5-band Stage 3 | 11 dual op-amps, 3-gang sliders | Slider sourcing, DEC-15 | Stage 2 → K-EQ2 | DEC-15, RISK-05 | f0 within ±5 %, ±12 dB ± 1 dB, L/R tracking ≤ 1 dB | Initial |
| 3-band parametric EQ | Proposal (topology) | New | 10 dual op-amps, multi-gang pots | DEC-14 | Stage 2 → K-EQ2 | DEC-14 | HW-PEQ-001/002 ranges met in SPICE and bench | Initial |
| Sense network + muxes | Undesigned | New | 3 × CD74HC4051, REF3030, RC filters | Pot sense gangs | Sense → MCU | — | Each control monotonic, noise ≤ 1 % of travel | Initial |
| Pad + volume + output buffer | Partial | −12 dB pad added (CR-19); op-amp OPA1612 | Pad resistors | — | K-EQ1 → Stage 4 | — | Pad −12 dB ± 0.5 dB; Zout < 50 Ω; L/R tracking | Initial |
| Bluetooth (IS2083BM chip) | Undesigned (part chosen) | New | Chip, RF match, antenna, crystal, LDO | DEC-07, DEC-10 | I²S, UART | Radio approval route | Pairs; SBC + AAC 1 h without dropout at 5 m | Initial |
| Optical + CS8416 | Undesigned | New | TOSLINK, CS8416 | DEC-12 | I²S, I²C | — | Locks 32–192 kHz; mutes on non-PCM | Initial |
| I²S mux + DAC + pad | Undesigned | New | SN74LVC157A, PCM5102A | — | I²S → K-SRC | — | 0 dBFS = 2.0 V RMS ± 0.5 dB at K-SRC | Initial |
| Control (MCU) | Undesigned | New | STM32G071, drivers, headers | All interfaces | §10.4 | DEC-20, DEC-22, DEC-23 | Firmware test plan passed | Initial |
| Display | Undesigned | New | TFT, backlight driver | DEC-16 | SPI | DEC-16, DEC-17 | Curve within ±1 dB of SPICE at band centres | Initial |
| Stage 4 power amp | Partial (simulated, rounds 1–2; no measurement) | Iq 450 mA (CR-18), gain 26 dB (CR-19), two-part bias network (BD139 + TL431) and shared heatsink (CR-21), interfaces; input-pair degeneration (two options), 470 Ω mirror resistors, simple tail source, TTC004B/TTA004B drivers, ESP DC servo (CR-23) | Bias network parts (TL431, trimmer, select-on-test Rb), insulating pads, degeneration and mirror resistors, servo network | SMPS, DEC-26 | Buffer → speakers | F-04; compensation and R\_E (DEC-27); bias network (§8.1) | REQ-02 … REQ-08, REQ-11 and HW-DIST-001 … 005 measured; idle current 450 mA ± 10 % cold to hot (HW-THM-006) | Initial |
| Stage 5 power supply | Linear superseded; SMPS proposal | Full design | LLC, flyback, filters, LDOs | DEC-01, DEC-19 | All rails | DEC-01, DEC-19, DEC-20 | §9.3 targets met; EMI pre-scan; safety review | Initial |
| Mechanical / thermal | Proposal (thermal budget §8.1) | New | Shared heatsink ≤ 0.40 °C/W, 65 °C thermostat, chassis, antenna window | DEC-07, DEC-24 | Heatsink → main converter enable | Heatsink part, jack position | Heatsink ≤ 55 °C at idle, 35 °C ambient; cut-off trips at 65 °C ± 3 °C and restarts (HW-THM-003/005) | Initial |
| Protection layer (speaker protection, over-current, DC, ESD) | Undesigned (removed in Rev. 0.4, CR-22) | Design from zero | — | DEC-26 | Stage 4 output, Zone D, PSU | All | Protection requirements written and verified | Initial |
| Dynamic limiter | Postponed | — | — | — | — | — | — | Future |
| Automatic digital EQ | Documentation only | — | DSP, ADC, microphone path | §4.6 | I²S insertion point | All | — | Future |
