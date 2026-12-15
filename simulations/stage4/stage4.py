"""Stage 4 (power amplifier) netlist builder and ngspice runner.

Topology follows simulations/qucs/AB_Amplifier_Design.sch (Qucs-S prototype) with the decisions of the hardware
documents: +/-28 V rails, 450 mA idle, x20 gain. Every option studied in the report is a key of CFG.
"""
import os, re, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.normpath(os.path.join(HERE, "..", "models"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

BASE = dict(
    vcc=28.0,
    re=220.0,            # input-pair emitter degeneration per side (0 = prototype)
    rm=470.0,            # current-mirror emitter resistors (0 = prototype)
    rf=2200.0, ri=115.0, clead=1.5e-12,
    bias="two",          # "two" = BD139 x4 + TL431 (Rev. 0.3.5); "plain" = single multiplier (Rev. 2.0)
    r1=3000.0, r2=1000.0, rb=4700.0,   # two-part network (r2 = 910 + trimmer, set by calibration)
    r1p=10000.0, r2p=650.0,            # plain multiplier (r2p set by calibration)
    rde=470.0,           # resistor between driver emitters (R10)
    coupling="dc",       # "dc" (Ri to ground, loop/THD studies), "caps", "servo_esp", "servo_rev2"
    rin=22000.0, cin=10e-6, ci=2200e-6, rinj=22000.0,
    infilt=True,         # 220 ohm + 2.7 nF input stopper / low-pass
    rsrc=47.0,           # output buffer isolation resistor driving Stage 4
    rl=8.0, thiele=True,
    vos_ltp=0.0, vos_servo=0.0, vin_dc=0.0,
    ths=25.0, tj=25.0, tsense=25.0, tair=25.0, tdrv=25.0,
    loopinj=False,
    devices="proto",     # small-signal transistors: "proto" (BC546A/BC556A, round 1) or "vendor" (round 2)
    drivers="mje",       # "mje" (MJE15032/33) or "ttc" (TTC004B/TTA004B)
    servo_op="behav",    # servo op-amp: "behav" (behavioural, round 1) or a vendor subcircuit name (OPAx134, ...)
    vservo=17.0,         # servo op-amp supply (front-end rails +/-17 V) for vendor op-amp models
    tl431="behav",       # "behav" (behavioural, round 1) or "ti" (TI macromodel tl431.mod)
    tail_cascode=False,  # cascode PNP on the input-pair tail source (base on the albc diode node, like QUC)
    vos_mir=0.0,         # mirror V_BE mismatch (series source in QM1's emitter); MMDT duals are not matched
    rail_ac=None,        # "vcc" or "vee": AC 1 V on that rail (PSRR)
    tglobal=None,        # circuit temperature for parts without an instance temp (TL431 model); None = 25 C
    comp="miller",       # "miller": Cc (C6) + Rz (R17); "tpc": two-pole, C6 split into two caps, junction to ground
    cc=47e-12, rz=330.0, # Miller capacitor and RHP-zero nulling resistor
    tpc_c=100e-12, tpc_r=2200.0,   # two-pole: each of the two series capacitors, junction-to-ground resistor
    mis_vbe=0.0,         # dual-transistor mismatch: V_BE offset of the second half (via emitter area), V
    mis_hfe=0.0,         # dual-transistor mismatch: relative hFE excess of the second half (BF x (1 + mis_hfe))
    rcfilt=False,        # Rev. 2.0 RC filter (22 ohm + 100 uF) feeding the input stage and VAS (HW-PA-001)
    cload=0.0,           # capacitor across the speaker terminals (capacitive-load stability)
    rth=10.0,            # Thiele network resistor across the 1.5 uH coil
    drvprobe=False,      # 0 V sources in the driver collectors (driver current and dissipation)
    buffer=None,         # source driving Stage 4: None = ideal source; "opa1612" = OPA1612 follower (output buffer)
    vfe=17.0,            # front-end rails for the buffer model
    # output current limiter (protection item #4, DEC-26): one small transistor per half senses its source resistor
    # (Ra from the MOSFET source, Rb to the output, Rv from the base to the device's own rail = V-I slope, Cb across
    # Rb) and steals the driver-base drive through a blocking diode. Off by default (rounds 1-3 unchanged).
    climit=False, cl_ra=3300.0, cl_rb=1100.0, cl_rv=82000.0, cl_cb=1e-9,
    # limiter stability options (all off by default; cl_side picks the halves they are fitted to: both/upper/lower)
    cl_rc=0.0,           # resistor in series with each limiter collector diode (0 = none)
    cl_ccb=0.0, cl_rcb=0.0,   # collector-base capacitor on each limiter transistor, optional series resistor (0 = none)
    cl_rbs=0.0,          # base stopper: resistor between the Ra/Rb/Rv/Cb node and the limiter base (0 = none)
    cl_snc=0.0, cl_snr=0.0,   # RC snubber from each injection node (top / ovas) to the output node outs (0 = none)
    cl_side="both",
    cl_led=False,        # optocoupler LED (model OPTOLED) in series with each limiter collector, after the blocking
                         # diode, both halves (layer-2 "limiter acting" detection); the VLN/VLP probes carry its current
    # as-built parts (Hardware Rev. 0.5.559; all off by default, so the netlists of the earlier rounds are unchanged)
    gsclamp=False,       # gate-source clamp per output MOSFET: two anti-series 12 V Zeners (ZDIO, CJO = 0), CR-29
    outclamp=False,      # output clamp diodes outs -> +rail and -rail -> outs (MURS320 generic model: "MURS")
    swr=0.0,             # series resistance between the Thiele network and the speaker terminal (speaker-protection
                         # switch: relay contacts + two MOSFETs); 0 = none; asbuilt uses 0.22 ohm unless swr > 0
    tvs=False,           # bidirectional TVS at the speaker terminal: 200 pF + anti-series 33 V clamp (ZTVS)
    railz=False,         # real rails: ideal source -> bulk (10 mF, ESR 20 mOhm) -> cable (15 mOhm + 1 uH per conductor)
                         # -> local decoupling (1000 uF, ESR 25 mOhm, ESL 20 nH, + 100 nF) on the output-stage rails
    biascap=False,       # 10 uF + 100 nF from the upper reference (alb) to the filtered +rail and from the lower
                         # cascode reference (cb) to the filtered -rail
    asbuilt=False,       # all of the above together (gsclamp, outclamp, tvs, railz, biascap; swr 0.22 ohm)
    cl_led_shunt=0.0,    # resistor in parallel with each limiter LED (R145/R146 of the design; 0 = none, needs cl_led)
    cl_inj=None,         # limiter loop break at the collector (Middlebrook): (half, mode), half "upper"/"lower",
                         # mode "v" (AC 1 V in series, + at the diode side) or "i" (AC 1 A into the collector node)
    vaslim=0,            # VAS current limiter: 0 none; 1 NPN across VAS base / R4 (V_BE); 2 the same + emitter diode
    clprobe=False,       # 0 V sources: limiter collectors (VLN/VLP) and VAS emitter (VVAS)
    lser=0.0, cser=0.0,  # reactive load: inductor or capacitor in series with RL (0 = resistive load)
    vforce=None,         # output held at this DC voltage through RL (None = normal load to ground)
    bias_fault=None,     # bias network fault (bias "two" only): "open_ra" (RA = 1e12), "open_tl" (TL431 removed),
                         # "open_bd" (BD139 removed, collector open), "open_r1" (R1B removed); None = intact
)

# Servo op-amps for the behavioural OPAMP, measured from the TI models by simulations/model_check/check_models.py:
# Vos (model, typical), |Ib|, Aol at 1 Hz, open-loop unity-gain frequency, en at 1 kHz -> rn = en^2 / 4kT (25 C).
# vos_max: datasheet maximum (None = datasheet not in docs/datasheets).
SERVO_OPS = {
    "behav":   dict(vos=0.0, ib=0.0, aol=1e5, gbw=30.0292e6, en=0.0, vos_max=None),
    "OPA134":  dict(vos=0.496e-3, ib=5e-12, aol=10 ** (123.9 / 20), gbw=7.75e6, en=8.38e-9, vos_max=None),
    "TL071H":  dict(vos=-2.384e-3, ib=1e-12, aol=10 ** (131.0 / 20), gbw=6.12e6, en=37.36e-9, vos_max=4e-3),
    "OPA141":  dict(vos=0.996e-3, ib=2e-12, aol=10 ** (125.9 / 20), gbw=9.89e6, en=6.46e-9, vos_max=3.5e-3),
}
KT4 = 4 * 1.380649e-23 * 298.15

# Output buffer of the front end (Hardware Specifications sec. 7.3: OPA1612 follower driving Stage 4 through 47 ohm).
# "opa1612": TI's OPA1612 model on +/-vfe rails (includes its open-loop output impedance, so it shows how the buffer
# reacts to the input filter capacitance); "opa1612_behav": behavioural OPAMP with the model's measured data.
BUFFERS = {
    "opa1612": lambda c: [f"VBP vbp 0 {c['vfe']}", f"VBN vbn 0 {-c['vfe']}", "XBUF bufin vin vbp vbn vin OPA161x"],
    "opa1612_behav": lambda c: [f"XBUF bufin vin vin OPAMP PARAMS: vos=0.098m aol={10 ** (113.0 / 20):.6g} "
                                f"gbw=57.65e6 ib=60n rn={(1.25e-9) ** 2 / KT4:.6g}"],
}


def model_variant(name, new, bf_scale):
    """Copy of a model card from bjt_vendor.lib with BF scaled (hFE mismatch of one half of a dual)."""
    txt = open(os.path.join(MODELS, "bjt_vendor.lib")).read().split("\n")
    i = next(k for k, l in enumerate(txt) if re.match(r"\.model\s+" + name + r"\b", l, re.I))
    blk = [txt[i]]
    for l in txt[i + 1:]:
        if not l.lstrip().startswith("+"):
            break
        blk.append(l.lstrip()[1:])
    card = " ".join(blk)
    card = re.sub(r"(?i)(\.model\s+)" + name, r"\g<1>" + new, card)
    card = re.sub(r"(?i)\bBF\s*=\s*([0-9.eE+-]+)", lambda m: f"BF={float(m.group(1)) * bf_scale:.6g}", card)
    return card


def dual(c, model, T):
    """Instance suffix and extra model card for the second half of a dual (mismatch options)."""
    extra, mname = [], model
    if c["mis_hfe"]:
        mname = model + "_B"
        extra = [model_variant(model, mname, 1 + c["mis_hfe"])]
    area = np.exp(c["mis_vbe"] / (8.617333e-5 * (T + 273.15))) if c["mis_vbe"] else None
    return mname + (f" area={area:.6g}" if area else ""), extra

# Transistor model for each position. Round 2 (designer's assignment): dual transistors only for the input pair
# (MMDT5401) and its active-load mirror (MMDT5551); the VAS, its cascode, its current source and that source's cascode
# are 2N5551/2N5401. The tail source is not named; it is taken as a 2N5401 like the VAS current source, whose diode
# reference it shares (assumption). The MMDT duals carry no matching specification (the DMMT parts do).
DEVICES = {
    "proto": dict(tail="BC556A", ltp="BC556A", mir="BC546A", vas="BC546A", vasc="BC546A", ccs="BC556A", ccsc="BC556A",
                  diode="D1N4148"),
    "vendor": dict(tail="2N5401", ltp="MMDT5401", mir="MMDT5551", vas="2N5551", vasc="2N5551", ccs="2N5401",
                   ccsc="2N5401", diode="1N4148W"),
}
# Round 1 used MJE15032/MJE15033 from transistors.lib; Qmje15032/Qmje15033 are the onsemi files (same parameters).
DRIVERS = {"mje": ("MJE15032", "MJE15033"), "mje_vendor": ("Qmje15032", "Qmje15033"), "ttc": ("TTC004B", "TTA004B")}


def netlist(c, source, analysis):
    """Return the netlist text for configuration c, input source line and analysis/control text."""
    re_ = max(c["re"], 1e-3); rm = max(c["rm"], 1e-3)
    D = DEVICES[c["devices"]]; DN, DP = DRIVERS[c["drivers"]]
    tg = 25 if c["tglobal"] is None else c["tglobal"]
    ac = {"vcc": "", "vee": ""}
    if c["rail_ac"]:
        ac[c["rail_ac"]] = " AC 1"
    # as-built switches (asbuilt turns every one on; swr 0.22 ohm unless a value is given)
    AB = {k: bool(c[k] or c["asbuilt"]) for k in ("gsclamp", "outclamp", "tvs", "railz", "biascap")}
    swr = c["swr"] if c["swr"] > 0 else (0.22 if c["asbuilt"] else 0.0)
    rails = [f"VCC vcc 0 {c['vcc']}{ac['vcc']}", f"VEE vee 0 {-c['vcc']}{ac['vee']}"]
    if AB["railz"]:
        # each rail: ideal source (vsp / vsn) -> bulk at the supply end -> cable -> local decoupling at the output stage
        rails = [f"VCC vsp 0 {c['vcc']}{ac['vcc']}", "RBKP vsp nbkp 0.02", "CBKP nbkp 0 10m", "RCBP nbkp ncbp 0.015",
                 "LCBP ncbp vcc 1u", "RLDP vcc nldp 0.025", "LLDP nldp nldp2 20n", "CLDP nldp2 0 1000u", "CDP vcc 0 100n",
                 f"VEE vsn 0 {-c['vcc']}{ac['vee']}", "RBKN vsn nbkn 0.02", "CBKN nbkn 0 10m", "RCBN nbkn ncbn 0.015",
                 "LCBN ncbn vee 1u", "RLDN vee nldn 0.025", "LLDN nldn nldn2 20n", "CLDN nldn2 0 1000u", "CDN vee 0 100n"]
    buf = []
    if c["buffer"]:
        # the front end's output buffer: the source drives the follower's input (node bufin); its output is vin
        source = re.sub(r"^(\S+) vin ", r"\1 bufin ", source, count=1, flags=re.M)
        buf = BUFFERS[c["buffer"]](c)
    lines = [f"* Stage 4 study", f".include {MODELS}/all.lib",
             f".options temp={tg:g} tnom=25 reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
             *rails,
             # input: buffer (47 ohm) -> optional coupling capacitor -> Rin -> stopper/low-pass -> LTP base
             source, *buf,
             f"Rsrc vin src {c['rsrc']}"]
    if c["coupling"] == "caps":
        lines += [f"Cin src ina {c['cin']}", f"Rin ina 0 {c['rin']}"]
    else:
        lines += ["Vcpl src ina 0", f"Rin ina 0 {c['rin']}"]
    if c["infilt"]:
        lines += ["Rst ina bin 220", "Cst bin 0 2.7n"]
    else:
        lines += ["Rst ina bin 1m"]
    T = c
    # small-signal stages (input stage, mirror, VAS, current sources, diode strings) on the main rails or on the
    # Rev. 2.0 RC-filtered rails (22 ohm + 100 uF per rail, HW-PA-001); drivers and MOSFETs always on the main rails
    P, N = ("vccf", "veef") if c["rcfilt"] else ("vcc", "vee")
    if c["rcfilt"]:
        lines += ["RFP vcc vccf 22", "CFP vccf cfpx 100u", "RCFP cfpx 0 50m",
                  "RFN veef vee 22", "CFN cfnx veef 100u", "RCFN cfnx 0 50m"]
    DCP, DCN = ("dcp", "dcn") if c["drvprobe"] else ("vcc", "vee")
    if c["drvprobe"]:
        lines += ["VIDN vcc dcp 0", "VIDP dcn vee 0"]
    q3m, x3 = dual(c, D["ltp"], T["tair"])      # second half of the input-pair dual
    qm2m, xm2 = dual(c, D["mir"], T["tair"])    # second half of the mirror dual
    lines += x3 + xm2
    if c["comp"] == "miller":
        comp = [f"C6 vas cz {c['cc']:g}", f"R17 cz ovas {max(c['rz'], 1e-3):g}"]
    else:   # two-pole: VAS base - C6 - tpj - C6B - cz - R17 - VAS output, RTP from tpj to ground
        comp = [f"C6 vas tpj {c['tpc_c']:g}", f"RTP tpj 0 {c['tpc_r']:g}", f"C6B tpj cz {c['tpc_c']:g}",
                f"R17 cz ovas {max(c['rz'], 1e-3):g}"]
    lines += [
        # upper diode string: VCC - D1 - D2 - alb - D3 - albc - R3 - 0
        f"D1 {P} d1 {D['diode']} temp={T['tair']}", f"D2 d1 alb {D['diode']} temp={T['tair']}",
        f"D3 alb albc {D['diode']} temp={T['tair']}", "R3 albc 0 10k",
        # tail current source (R2 = 330 ohm) and input pair
        f"R2 {P} et 330",
        *([f"QT tc alb et {D['tail']} temp={T['tair']}", f"QTC tail albc tc {D['ccsc']} temp={T['tair']}"]
          if c["tail_cascode"] else [f"QT tail alb et {D['tail']} temp={T['tair']}"]),
        f"VOS bin bin2 {c['vos_ltp']}",
        f"Q2 vas bin2 e2 {D['ltp']} temp={T['tair']}", f"RE2 e2 tail {re_}",
        f"Q3 mir fb e3 {q3m} temp={T['tair']}", f"RE3 e3 tail {re_}",
        # current mirror
        *([f"QM1 vas mir em1 {D['mir']} temp={T['tair']}", f"RM1 em1 {N} {rm}"] if not c["vos_mir"] else
          [f"QM1 vas mir em1 {D['mir']} temp={T['tair']}", f"VMM em1 em1x {c['vos_mir']}", f"RM1 em1x {N} {rm}"]),
        f"QM2 mir mir em2 {qm2m} temp={T['tair']}", f"RM2 em2 {N} {rm}",
        # lower diode string for the VAS cascode base
        "R7 0 cb 10k", f"D6 cb d5 {D['diode']} temp={T['tair']}", f"D5 d5 d4 {D['diode']} temp={T['tair']}",
        f"D4 d4 {N} {D['diode']} temp={T['tair']}",
        # VAS + cascode, current source + cascode
f"QV vc vas ev {D['vas']} temp={T['tair']}",
        *([f"VVAS ev evp 0", f"R4 evp {N} 68"] if c["clprobe"] else [f"R4 ev {N} 68"]),
        f"QVC ovas cb vc {D['vasc']} temp={T['tair']}",
        f"R5 {P} eu 100", f"QU cu alb eu {D['ccs']} temp={T['tair']}",
        f"QUC top albc cu {D['ccsc']} temp={T['tair']}",
        # compensation (Miller C6 + R17, or two-pole)
        *comp,
    ]
    if c["bias"] == "two":
        bf = c["bias_fault"]
        if bf not in (None, "open_ra", "open_tl", "open_bd", "open_r1"):
            raise ValueError(f"unknown bias_fault {bf!r}")
        lines += ([] if bf == "open_bd" else [f"QB top bb mid BD139 temp={T['tsense']}"])
        lines += ([] if bf == "open_r1" else [f"R1B top bb {c['r1']}"])
        lines += [f"R2B bb mid {c['r2']}"]
        if bf != "open_tl":
            lines += [("XTL mid ovas tref TL431" if c["tl431"] == "behav" else "XTL tref ovas mid TL431_TI")]
        lines += [f"RA mid tref {'1e12' if bf == 'open_ra' else '10k'}", f"RB tref ovas {c['rb']}"]
    else:
        lines += [f"QB top bb ovas BD139 temp={T['tsense']}", f"R1B top bb {c['r1p']}", f"R2B bb ovas {c['r2p']}"]
    lines += [
        # drivers (MJE15032/33), R10, gate stoppers, MOSFETs, source resistors
        f"QDN {DCP} top en {DN} temp={T['tdrv']}", f"RDE en ep {c['rde']}",
        f"QDP {DCN} ovas ep {DP} temp={T['tdrv']}",
        "R11 en gn 220", "R12 ep gp 220",
        "VDN vcc dn 0", f"MN dn gn sn sn IRFP240 temp={T['tj']}", "R13 sn outs 0.33",
        "VDP vee dp 0", f"MP dp gp sp sp IRFP9240 temp={T['tj']}", "R14 sp outs 0.33",
        # Zobel, Thiele, load
        "R15 outs zb 10", "C2 zb 0 100n",
    ]
    if AB["outclamp"]:     # output clamp diodes to the (local) rails
        lines += ["DCLU outs vcc MURS", "DCLL vee outs MURS",
                  ".model MURS D(IS=1e-9 N=1.7 RS=0.05 CJO=25p TT=35n BV=200)"]
    if AB["gsclamp"]:      # gate-source clamp: anti-series Zeners (anodes joined), breakdown 12 V + one forward drop
        lines += ["DZAN mzn gn ZDIO", "DZBN mzn sn ZDIO", "DZAP mzp gp ZDIO", "DZBP mzp sp ZDIO",
                  ".model ZDIO D(IS=1e-14 N=1 BV=12 IBV=0.1 RS=2.5 CJO=0)"]
    if AB["biascap"]:      # bias-string decoupling: upper reference alb (PNP base) and lower cascode reference cb
        lines += [f"CBP1 alb {P} 10u", f"CBP2 alb {P} 100n", f"CBN1 cb {N} 10u", f"CBN2 cb {N} 100n"]
    if c["climit"]:
        def lim_half(up):
            """One limiter half: sense divider, transistor, blocking diode and the optional stability parts."""
            fit = c["cl_side"] in ("both", "upper" if up else "lower")
            S, b, q, k, inj, rail, mos, nd, model = (
                ("N", "bln", "qln", "N", "top", "vcc", "sn", "DLN", D["vas"]) if up else
                ("P", "blp", "qlp", "P", "ovas", "vee", "sp", "DLP", D["ccs"]))
            bq = b                                      # base node of the transistor
            ra_from = mos
            out = []
            inj_mode = c["cl_inj"][1] if c["cl_inj"] and c["cl_inj"][0] == ("upper" if up else "lower") else None
            if fit and c["cl_rbs"]:
                bq = b + "q"; out += [f"RL{S}BS {b} {bq} {c['cl_rbs']:g}"]
            # collector chain: injection node - diode - (series R) - 0 V probe - collector (upper: current flows
            # top -> collector; lower: collector -> ovas)
            col = q + "c"; dn = q + "d"
            rc = fit and c["cl_rc"]
            led = c["cl_led"]
            dl = dn + "l" if led else dn                # node after the optional LED (diode side)
            bn = dl + "r" if rc else dl                 # node on the diode side of the collector probe
            if up:      # current: top -> DLN -> (LED) -> (R) -> probe -> collector
                out += [f"DLN {inj} {dn} {D['diode']} temp={T['tdrv']}"]
                out += [f"DLED{S} {dn} {dl} OPTOLED temp={T['tdrv']}"] if led else []
                out += [f"RLED{S}SH {dn} {dl} {c['cl_led_shunt']:g}"] if led and c["cl_led_shunt"] > 0 else []
                out += [f"RL{S}C {dl} {bn} {c['cl_rc']:g}"] if rc else []
            else:       # current: collector -> probe -> (R) -> (LED) -> DLP -> ovas
                out += [f"DLP {dn} {inj} {D['diode']} temp={T['tdrv']}"]
                out += [f"DLED{S} {dl} {dn} OPTOLED temp={T['tdrv']}"] if led else []
                out += [f"RLED{S}SH {dn} {dl} {c['cl_led_shunt']:g}"] if led and c["cl_led_shunt"] > 0 else []
                out += [f"RL{S}C {bn} {dl} {c['cl_rc']:g}"] if rc else []
            if inj_mode == "v":       # probe turned (diode side -> collector) and carrying the AC test voltage
                out += [f"VL{S} {bn} {col} DC 0 AC 1"]
            elif inj_mode == "i":     # probe turned, second probe to the collector, test current into the junction
                out += [f"VL{S} {bn} {q}x 0", f"VLX{S} {q}x {col} 0", f"ILI{S} 0 {q}x DC 0 AC 1"]
            else:
                out += [f"VLN {bn} {col} 0"] if up else [f"VLP {col} {bn} 0"]
            pf = "L" if up else "LP"                    # element names as before: RLA/RLPA, RLB/RLPB, ...
            out += [f"QL{S} {col} {bq} outs {model} temp={T['tdrv']}",
                    f"R{pf}A {ra_from} {b} {c['cl_ra']:g}", f"R{pf}B {b} outs {c['cl_rb']:g}",
                    f"R{pf}V {rail} {b} {c['cl_rv']:g}", f"C{pf}B {b} outs {c['cl_cb']:g}"]
            if fit and c["cl_ccb"]:
                if c["cl_rcb"]:
                    out += [f"CL{S}CB {col} {q}cb {c['cl_ccb']:g}", f"RL{S}CB {q}cb {bq} {c['cl_rcb']:g}"]
                else:
                    out += [f"CL{S}CB {col} {bq} {c['cl_ccb']:g}"]
            if fit and c["cl_snc"]:
                out += [f"CL{S}SN {inj} {q}sn {c['cl_snc']:g}", f"RL{S}SN {q}sn outs {max(c['cl_snr'], 1e-3):g}"]
            return out
        # upper half: NPN, base divider from the IRFP240 source (sn) to the output, V-I resistor from +V_PA;
        # lower half: PNP, mirror image on the IRFP9240 side
        if c["cl_led"]:
            lines += [".model OPTOLED D(IS=1e-15 N=1.6 RS=1 CJO=20p BV=6 IBV=10u)"]
        lines += lim_half(True) + lim_half(False)
    if c["vaslim"]:
        ve = "evp" if c["clprobe"] else "ev"
        if c["vaslim"] == 1:
            lines += [f"QVL vas {ve} {N} {D['vas']} temp={T['tair']}"]
        else:
            lines += [f"QVL vas {ve} vle {D['vas']} temp={T['tair']}", f"DVL vle {N} {D['diode']} temp={T['tair']}"]
    # speaker path: Thiele network outs -> spkx, then the switch resistance spkx -> spk (the speaker terminal, where
    # the load, the TVS and every probe of the speaker voltage sit); without a switch spkx is spk
    th = "spkx" if swr else "spk"
    if c["thiele"]:
        lines += [f"RTH outs {th} {c['rth']:g}", f"LTH outs {th} 1.5u"]
    else:
        lines += [f"VTH outs {th} 0"]
    if swr:
        lines += [f"RSW spkx spk {swr:g}"]
    if c["vforce"] is not None:        # output held at a DC voltage through RL (limiter characteristic sweeps)
        lines += [f"RL spk vf {c['rl']}", f"VF vf 0 DC {c['vforce']}"]
    elif c["lser"]:
        lines += [f"RL spk zl {c['rl']}", f"LSER zl 0 {c['lser']}"]
    elif c["cser"]:
        lines += [f"RL spk zl {c['rl']}", f"CSER zl 0 {c['cser']} IC=0"]
    else:
        lines += [f"RL spk 0 {c['rl']}"]
    lines += [f"CLOAD spk 0 {c['cload']}"] if c["cload"] else []
    if AB["tvs"]:
        lines += ["CTVS spk 0 200p", "DTVA mtv spk ZTVS", "DTVB mtv 0 ZTVS",
                  ".model ZTVS D(IS=1e-14 N=1 BV=33 IBV=1e-3 RS=0.5 CJO=0)"]
    # feedback network (optionally broken by a series voltage source for loop-gain measurement)
    if c["loopinj"]:
        lines += ["VINJ fbtop outs DC 0 AC 1"]
    else:
        lines += ["VINJ fbtop outs DC 0"]
    lines += [f"RF fbtop fb {c['rf']}", f"CL fbtop fb {c['clead']}"]
    if c["coupling"] == "caps":
        lines += [f"RI fb rib {c['ri']}", f"CI rib 0 {c['ci']}"]
    else:
        lines += [f"RI fb 0 {c['ri']}"]
    def servo_amp(inp, inn):
        if c["servo_op"] == "behav":
            return [f"XSV {inp} {inn} sv OPAMP PARAMS: vos={c['vos_servo']}"]
        if c["servo_op"] in SERVO_OPS:      # behavioural op-amp with a vendor part's measured data
            o = SERVO_OPS[c["servo_op"]]
            rn = max(o["en"] ** 2 / KT4, 1e-3)
            return [f"XSV {inp} {inn} sv OPAMP PARAMS: vos={o['vos'] + c['vos_servo']} aol={o['aol']:.6g} "
                    f"gbw={o['gbw']:.6g} ib={o['ib']} rn={rn:.6g}"]
        # full vendor model (pins IN+ IN- VCC VEE OUT); does not converge inside the amplifier (kept for later work)
        return [f"VSVP svvp 0 {c['vservo']}", f"VSVN svvn 0 {-c['vservo']}", f"VSVOS {inp} svip {c['vos_servo']}",
                f"XSV svip {inn} svvp svvn sv {c['servo_op']}"]
    # The servo senses the output at fbtop, after the loop-break source VINJ (0 V in normal runs), so a loop-gain
    # measurement opens the servo's loop together with the main feedback loop (round 3 onward; same results otherwise).
    if c["coupling"] == "servo_esp":
        # ESP non-inverting integrator, injected at the feedback node
        lines += ["RS5 fbtop svp 2.2Meg", "CS3 svp 0 100n", "RS6 svn 0 2.2Meg", "CS2 sv svn 100n",
                  *servo_amp("svp", "svn"), f"RINJ sv fb {c['rinj']}"]
    elif c["coupling"] == "servo_rev2":
        # Rev. 2.0 text: inverting integrator (1 Meg, 1 uF) injected at the inverting input
        lines += ["RS fbtop svn 1Meg", "CS sv svn 1u",
                  *servo_amp("0", "svn"), f"RINJ sv fb {c['rinj']}"]
    lines += [analysis, ".end"]
    return "\n".join(lines)


def run(text, tag):
    path = os.path.join(OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    # PSpice compatibility (needed by the TI op-amp models; checked to leave the round-1 results unchanged)
    with open(os.path.join(OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    res = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=OUT, timeout=3600)
    log = res.stdout + res.stderr
    with open(os.path.join(OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/{tag}.log")
    return log


def wrdata(fname, ncols):
    """Read an ngspice wrdata file (pairs of x/y columns; complex values as re im)."""
    d = np.loadtxt(os.path.join(OUT, fname))
    return d


def cfg(**kw):
    c = dict(BASE); c.update(kw); return c


# ---------------------------------------------------------------- operating point / calibration
def idle_current(c, tag):
    an = "\n".join([".control", "op", "print i(VDN) i(VDP) v(outs) v(top,ovas) v(en,ep) v(vcc,et) v(vcc,eu)",
                    ".endc"])
    log = run(netlist(c, "VIN vin 0 DC {}".format(c["vin_dc"]), an), tag)
    vals = dict(re.findall(r"(\S+) = (\S+)", log))
    return {k: float(v) for k, v in vals.items()}


def calibrate(c, tag, target=0.45):
    """Find the trimmer/ratio resistor that gives the target idle current at the given temperatures."""
    if c["bias"] == "two":
        name, lo, hi, key = "R2B", 600.0, 1500.0, "r2"
    else:
        name, lo, hi, key = "R2B", 300.0, 1500.0, "r2p"
    an = "\n".join([".control", f"dc {name} {lo} {hi} 1", "wrdata " + tag + "_cal.txt i(VDN)", ".endc"])
    run(netlist(c, "VIN vin 0 DC 0", an), tag)
    d = wrdata(tag + "_cal.txt", 2)
    r, i = d[:, 0], np.abs(d[:, 1])
    # idle current falls as R2 rises (multiplication 1+R1/R2 falls); use the conducting region only
    ok = i > 0.05
    r, i = r[ok], i[ok]
    if not (i.min() <= target <= i.max()):
        raise ValueError(f"{tag}: {target} A not reachable ({i.min():.3f}..{i.max():.3f} A)")
    order = np.argsort(i)
    val = float(np.interp(target, i[order], r[order]))
    c2 = dict(c); c2[key] = val
    return c2


RB_E24 = [7500, 6200, 5600, 5100, 4700, 4300, 3900, 3600, 3300]
# round 2: extended upward for n ~ 6 (round-1 report sec. 6), and 6.8 k (an E24 value missing from the round-1 list)
RB_E24_EXT = [10000, 9100, 8200, 7500, 6800, 6200, 5600, 5100, 4700, 4300, 3900, 3600, 3300]


def calibrate_two(c, tag, target=0.45, rb_list=None):
    """Select-on-test: choose the E24 Rb that puts R2 (910 + 0..200 ohm trimmer) nearest mid-travel."""
    best = None
    for rb in (rb_list or RB_E24):
        try:
            c2 = calibrate(dict(c, rb=float(rb)), f"{tag}_rb{rb}", target)
        except ValueError:
            continue
        score = abs(c2["r2"] - 1010.0)
        if best is None or score < best[0]:
            best = (score, c2)
    if best is None:
        raise ValueError(f"{tag}: no Rb gives {target} A")
    return best[1]
