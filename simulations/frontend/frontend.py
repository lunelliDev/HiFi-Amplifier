"""Front end of the Hi-Fi Stereo Amplifier (Stages 1-3): parametrised ngspice netlists for one channel.

Signal path (Hardware Specifications sec. 3.1, 4, 7.3): source -> input connector (100 kOhm to ground, RF filter
1 kOhm + 220 pF) -> [jack only: x2 gain stage] -> Stage 1 Z-buffer (OPA1642 follower) -> Stage 2 preamp (OPA1612
follower, x1) -> Stage 3: bypass, 10-band graphic EQ or 3-band parametric EQ (both EQs always connected to Stage 2)
-> K-EQ1 common ("eqo") -> -12 dB pad -> volume pot -> output buffer (OPA1612) -> 47 ohm -> Stage 4 input (1 kOhm,
220 ohm + 2.7 nF). Every option is a cfg(...) key; BASE holds the Specifications' starting values.
The two channels are identical and never summed (HW-EQ-001), so one channel is simulated.
"""
import json, os, re, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.abspath(os.path.join(HERE, "..", "models"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

GEQ_F = [31.5, 63, 125, 250, 500, 1e3, 2e3, 4e3, 8e3, 16e3]               # HW-EQ-010
PEQ_BANDS = [("low", 20.0, 400.0), ("mid", 200.0, 5e3), ("high", 1e3, 20e3)]  # HW-PEQ-001

BASE = dict(
    vrail=17.0,                      # front-end rails (HW-PSU-013)
    input="rca",                     # "rca" or "jack"
    rsrc=100.0,                      # source output impedance (Assumption: typical line output)
    rzin=100e3, rrf=1e3, crf=220e-12,  # input resistor and RF filter (HW-IN-001, Spec 3.1)
    jack_r=1000.0,                   # jack x2 stage: Rf = Rg (Spec 3.1: "values set in SPICE")
    contact=0.05,                    # relay contact resistance (K-ANA, K-SRC, K-EQ1, K-EQ2)
    op_jack="OPA164x", op_s1="OPA164x", op_s2="OPA161x", op_gyr="OPA164x", op_sum="OPA161x",
    op_svf="OPA164x", op_buf="OPA161x",
    mode="bypass",                   # "bypass", "geq" or "peq" (Spec 4.2)
    # graphic EQ (Spec 4.4): non-inverting boost/cut stage, sliders between its + and - nodes, gyrator cells
    geq_r=3000.0,                    # input resistor = feedback resistor (sets the +/-12 dB range; found in round 1)
    geq_slider=10e3,                 # 3-gang 10 kOhm linear sliders (HW-EQ-014)
    geq_pos=[0.5] * 10,              # slider positions: 0 = full cut, 0.5 = centre detent, 1 = full boost
    geq_r1=1e3, geq_r2=47e3,
    geq_cs=[2.7e-6, 1.5e-6, 680e-9, 330e-9, 180e-9, 82e-9, 47e-9, 22e-9, 12e-9, 5.6e-9],
    geq_c1=[220e-9, 82e-9, 47e-9, 27e-9, 12e-9, 6.8e-9, 2.7e-9, 1.5e-9, 680e-12, 390e-12],
    # parametric EQ (Spec 4.5, values proposed in round 1): inverting unity summer; per band a boost/cut pot from
    # the summer input to its output whose wiper drives a state-variable filter (summer + 2 integrators); the
    # band-pass output (peak gain -1 at any Q) returns to the summing node through peq_rb.
    peq_r=10e3,                      # summer input and feedback resistors
    peq_rb=13.3e3,                   # band return: k = peq_r / peq_rb = 0.752 -> +/-12 dB at the pot ends
    peq_gpot=10e3,                   # boost/cut pot (linear)
    peq_gain=[0.5] * 3,              # 0 = full cut, 0.5 = flat, 1 = full boost
    peq_rx=47e3,                     # SVF + node: input and band-pass feedback resistors (equal: peak gain -1)
    peq_rh=10e3, peq_rm=4.99e3,      # SVF - node: HP and LP resistors (equal), to ground R/2 (Q min 0.5)
    peq_rqmin=2.4e3, peq_qpot=500e3, # Q rheostat from the + node to ground: Q = 0.5 + Rx / (4 R0)
    peq_q=[0.5] * 3,                 # 0 = widest (Q ~0.5), 1 = narrowest (Q ~5)
    peq_fpot=100e3,                  # integrator tracking pots (linear, dual gang per channel)
    peq_rs=[5.1e3, 3.9e3, 5.1e3],    # series resistor per band (sets the top frequency)
    peq_c=[75e-9, 7.5e-9, 1.5e-9],   # integrator capacitors per band
    peq_f=[0.5] * 3,                 # 0 = lowest frequency, 1 = highest
    # after the EQ (Spec 4.7, 7.3)
    pad_rs=3000.0, pad_rsh=1000.0,   # -12 dB pad (HW-GAIN-004)
    vol_pot=50e3, vol=1.0,           # volume pot (Assumption 50 kOhm, Spec 4.7), 1 = maximum
    buf_r=47.0, pa_rin=1000.0, pa_filter=True, cable_c=0.0,
    with_geq=True, with_peq=True,    # leave a block out (convergence checks only; the real EQs are always connected)
    peq_rdc=0.0,                     # optional DC resistor across each integrator capacitor (0 = none)
)


def cfg(**kw):
    c = dict(BASE)
    for k, v in kw.items():
        if k not in c:
            raise KeyError(k)
        c[k] = v
    return c


def r(v):
    """Never a literal 0 ohm resistor (ngspice transient fails): floor at 1 milliohm."""
    return f"{max(v, 1e-3):.6g}"


def pot(name, a, w, b, total, pos):
    """Potentiometer: pos 0 = wiper at a, 1 = wiper at b."""
    return [f"R{name}A {a} {w} {r(pos * total)}", f"R{name}B {w} {b} {r((1 - pos) * total)}"]


def op(name, inp, inn, out, model):
    return f"X{name} {inp} {inn} vp vn {out} {model}"


def peq_range(c, i):
    """Integrator resistance and f0 = 1 / (2 pi R C) for band i at its position."""
    R = c["peq_rs"][i] + (1 - c["peq_f"][i]) * c["peq_fpot"]
    return R, 1 / (2 * np.pi * R * c["peq_c"][i])


def peq_qval(c, i):
    R0 = c["peq_rqmin"] + (1 - c["peq_q"][i]) * c["peq_qpot"]
    return 0.5 + c["peq_rx"] / (4 * R0)


def header(c, source, title="Front end (Stages 1-3) study"):
    return [f"* {title}", f".include {MODELS}/all.lib",
            ".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
            f"VP vp 0 {c['vrail']}", f"VN vn 0 {-c['vrail']}", source]


def input_lines(c, out="s1in"):
    """Source impedance, input connector (100 kOhm to ground, RF filter), [jack x2 stage], K-ANA contact -> out."""
    L = [f"RSRC vs conn {r(c['rsrc'])}",
         f"RZIN conn 0 {c['rzin']:.6g}", f"RRF conn rfo {r(c['rrf'])}", f"CRF rfo 0 {c['crf']:.6g}"]
    if c["input"] == "jack":
        L += [op("JACK", "rfo", "jfb", "jout", c["op_jack"]),
              f"RJF jout jfb {r(c['jack_r'])}", f"RJG jfb 0 {r(c['jack_r'])}",
              f"RKANA jout {out} {r(c['contact'])}"]
    else:
        L += [f"RKANA rfo {out} {r(c['contact'])}"]
    return L


def stage1_lines(c, inp="s1in", out="s1out"):
    """K-SRC contact and Stage 1 Z-buffer (OPA1642 follower)."""
    return [f"RKSRC {inp} s1p {r(c['contact'])}", op("S1", "s1p", out, out, c["op_s1"])]


def stage2_lines(c, inp="s1out", out="s2out"):
    """Stage 2 preamp, follower x1 (OPA1612)."""
    return [op("S2", inp, out, out, c["op_s2"])]


def geq_lines(c, inp="s2out", out="geq"):
    """10-band graphic EQ (Spec 4.4)."""
    L = [f"RGIN {inp} gp {r(c['geq_r'])}", op("GSUM", "gp", "gn", out, c["op_sum"]),
         f"RGFB {out} gn {r(c['geq_r'])}"]
    for i in range(10):
        L += pot(f"G{i}", "gp", f"gw{i}", "gn", c["geq_slider"], c["geq_pos"][i])
        L += [f"CGS{i} gw{i} gt{i} {c['geq_cs'][i]:.6g}",
              f"CG1{i} gt{i} gg{i} {c['geq_c1'][i]:.6g}", f"RG2{i} gg{i} 0 {r(c['geq_r2'])}",
              op(f"GYR{i}", f"gg{i}", f"go{i}", f"go{i}", c["op_gyr"]),
              f"RG1{i} go{i} gt{i} {r(c['geq_r1'])}"]
    return L


def peq_lines(c, inp="s2out", out="peq"):
    """3-band parametric EQ (Spec 4.5, topology proposed in round 1)."""
    L = [f"RPIN {inp} pn {r(c['peq_r'])}", f"RPF {out} pn {r(c['peq_r'])}",
         op("PSUM", "0", "pn", out, c["op_sum"])]
    for i in range(3):
        b = f"pb{i}"
        Rint, _ = peq_range(c, i)
        R0 = c["peq_rqmin"] + (1 - c["peq_q"][i]) * c["peq_qpot"]
        # boost/cut pot: wiper at the input end = full cut (0), at the output end = full boost (1)
        L += pot(f"PG{i}", inp, f"{b}w", out, c["peq_gpot"], c["peq_gain"][i])
        L += [f"R{b}X1 {b}w {b}sp {r(c['peq_rx'])}", f"R{b}X2 {b}bp {b}sp {r(c['peq_rx'])}",
              f"R{b}Q {b}sp 0 {r(R0)}",
              f"R{b}H {b}hp {b}sn {r(c['peq_rh'])}", f"R{b}L {b}lp {b}sn {r(c['peq_rh'])}",
              f"R{b}M {b}sn 0 {r(c['peq_rm'])}",
              op(f"{b}A1", f"{b}sp", f"{b}sn", f"{b}hp", c["op_svf"]),
              f"R{b}I1 {b}hp {b}i1 {r(Rint)}", f"C{b}I1 {b}i1 {b}bp {c['peq_c'][i]:.6g}",
              op(f"{b}A2", "0", f"{b}i1", f"{b}bp", c["op_svf"]),
              f"R{b}I2 {b}bp {b}i2 {r(Rint)}", f"C{b}I2 {b}i2 {b}lp {c['peq_c'][i]:.6g}",
              op(f"{b}A3", "0", f"{b}i2", f"{b}lp", c["op_svf"]),
              f"R{b}B {b}bp pn {r(c['peq_rb'])}"]
        if c["peq_rdc"]:
            L += [f"R{b}D1 {b}i1 {b}bp {c['peq_rdc']:.6g}", f"R{b}D2 {b}i2 {b}lp {c['peq_rdc']:.6g}"]
    return L


def post_lines(c, src):
    """K-EQ1 contact from the selected output, -12 dB pad, volume pot, output buffer, Stage 4 input."""
    L = [f"RKEQ {src} eqo {r(c['contact'])}",
         f"RPADS eqo pado {r(c['pad_rs'])}", f"RPADSH pado 0 {r(c['pad_rsh'])}"]
    L += pot("VOL", "0", "volw", "pado", c["vol_pot"], c["vol"])
    L += [op("BUF", "volw", "ob", "ob", c["op_buf"]), f"RBUF ob pa {r(c['buf_r'])}",
          f"RPAIN pa 0 {r(c['pa_rin'])}"]
    if c["pa_filter"]:
        L += ["RPAF pa paf 220", "CPAF paf 0 2.7n"]
    if c["cable_c"]:
        L += [f"CCABLE pa 0 {c['cable_c']:.6g}"]
    return L


def netlist(c, source, analysis):
    """Whole front end. source: a voltage source line driving node 'vs' (e.g. 'VSRC vs 0 AC 1');
    analysis: .control block."""
    L = header(c, source) + input_lines(c) + stage1_lines(c) + stage2_lines(c)
    if c["with_geq"]:
        L += geq_lines(c)
    if c["with_peq"]:
        L += peq_lines(c)
    # mode relays K-EQ1 / K-EQ2: the selected output reaches the K-EQ1 common "eqo"
    L += post_lines(c, {"bypass": "s2out", "geq": "geq", "peq": "peq"}[c["mode"]])
    if c["with_geq"] and c["with_peq"]:
        # 21 op-amp macromodels in one netlist: the operating point does not converge from scratch, so it starts
        # from the two EQs' own operating points (each converges alone)
        L += [".nodeset " + " ".join(f"v({n})={v:.9g}" for n, v in nodeset(c).items())]
    L += [analysis, ".end"]
    return "\n".join(L)


_NS = {}


def op_nodes(c, tag):
    log = run(netlist(c, "VSRC vs 0 DC 0", ".control\nop\nprint all\n.endc"), tag)
    vals = {}
    for name, v in re.findall(r"^\s*([^\s=#]+)\s*=\s*([-+0-9.eE]+)\s*$", log, re.M):
        name = re.sub(r"^v\((.*)\)$", r"\1", name)
        if "#" not in name and name not in ("vp", "vn"):
            vals[name] = float(v)
    return vals


def nodeset(c):
    """Starting guess for the full front end: the merged operating points of the graphic-EQ-only and
    parametric-EQ-only netlists with the controls flat (the source at 0 V)."""
    # the controls are set flat for the guess: at DC every node sits near 0 V whatever the control positions, and
    # the flat netlists converge where some end positions do not
    flat = {k: BASE[k] for k in ("geq_pos", "peq_gain", "peq_q", "peq_f", "mode", "rsrc")}
    c0 = dict(c, **flat)
    key = json.dumps(c0, sort_keys=True, default=str)
    if key not in _NS:
        tag = f"ns_{os.getpid()}"
        a = op_nodes(dict(c0, with_peq=False), tag + "_g")
        b = op_nodes(dict(c0, with_geq=False), tag + "_p")
        _NS[key] = {**a, **b}
    return _NS[key]


def run(text, tag, timeout=7200):
    path = os.path.join(OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    with open(os.path.join(OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")          # TI op-amp models need PSpice compatibility
    res = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=OUT, timeout=timeout)
    log = res.stdout + res.stderr
    with open(os.path.join(OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/{tag}.log")
    return log


def wrdata(fname):
    return np.loadtxt(os.path.join(OUT, fname))


def ac(c, tag, nodes, f1=1.0, f2=1e6, ppd=100):
    """AC response from the source (1 V) to each node; returns f and {node: complex array}."""
    vec = " ".join(f"v({n})" for n in nodes)
    an = f".control\nac dec {ppd} {f1} {f2}\nwrdata {tag}.txt {vec}\n.endc"
    run(netlist(c, "VSRC vs 0 DC 0 AC 1", an), tag)
    d = wrdata(tag + ".txt")
    f = d[:, 0]
    return f, {n: d[:, 3 * k + 1] + 1j * d[:, 3 * k + 2] for k, n in enumerate(nodes)}
