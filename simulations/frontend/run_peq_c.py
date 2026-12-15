"""5-band parametric EQ, cascade of single-band reciprocal stages (study peq_c; decisions 1-9 of 2026-11-18).

One channel, +/-17 V. Each band stage (signal order Bass -> Lows -> Mid -> High -> Higher), from stage input x to
stage output y (inverting):
  summing amp A0 (OPA1612): RIN x->sj 10k, RF y->sj 10k, RB bp->sj 13.3k  (k = RF/RB = 0.75 -> +/-12 dB)
  gain pot 10k linear between x and y, wiper w (a = 0 cut end at x, 0.5 centre detent, 1 boost end at y)
  state-variable filter (band-pass peak x1 at f0 for any Q):
    Q network: Rd 8.25k from w and from bp to node m; Q pot 100k as a divider m -> q (wiper) -> Rbq 15.8k -> gnd,
               wiper load RLq 26.7k; tq = 0 lowest Q, 1 highest Q
    summer A1 (OPA1642): + = q, R5 10k hp->n1, R4 10k lp->n1, out hp
    integrators A2, A3 (OPA1612): frequency pot 20k as a divider from hp (resp. bp) with Rbf 2.43k at its bottom,
               wiper -> Ri 5.62k -> virtual ground; C1 (A2) / C2 (A3), C1 ~ C2/23 (dynamic-range scaling);
               tf = 0 lowest f0, 1 highest f0
  100 MOhm across each integrator capacitor (operating point; 1 GOhm does not converge in the cascade, op_probe.json;
  ideal effect on curve Q ~0.85 %)
Output re-inverter (OPA1612, 10k/10k) restores polarity; load 3.98k || 100 pF (pad + volume).

Studies (python run_peq_c.py <study> ...; results out/stages/peq_c/summary.json, curves curves_<study>.npz):
  smoke     one flat AC run and one boosted run (netlist sanity)
  range     per band: peak frequency vs frequency pot (11 steps), ends with the pot at x0.9 / x1.1   (HW-PEQ-001)
  gain      per band at tf 0 / 0.5 / 1: full boost and full cut, peak gain, boost+cut mirror error   (002, 007)
  q         per band at tf 0.5: curve Q (f0 / half-gain bandwidth at full boost) at tq 0..1, Q pot x0.9 / x1.1 (006)
  detent    all gains at the detent with mixed f/Q settings; one band at 0.5 +/- 0.025 (detent offset)  (008)
  stack     stacked / opposite bands vs the dB sum of the single-band responses                        (009)
  track     frequency-pot and Q-pot gang mismatch (+2 %, +5 %) vs nominal: f0, Q and response difference (010)
  flat      flat response vs 0 dB, phase at 1 kHz (polarity), input impedance at several settings  (EQ-102/104/105)
  headroom  AC node gains x 2.83 V peak at every op-amp output for running totals up to +12 dB     (HW-GAIN-001)
  noise     output noise, A-weighted: flat, one band +12 dB at Q max, all bands +12 dB              (16.8 uV(A))
  stab      behavioural op-amps (GEQ_OPM-style OPB), 10 mV pulse, 20 ms: flat, all +12 / -12 at Q max and Q min
  thd       full models, 1 kHz, mid band +12 dB, 2.83 V peak in, 5 ms record (slow; 45 min limit, no retry)
Operating point: every run is first tried with a .nodeset taken from the behavioural-op-amp operating point of the
same netlist (behav_seed); then the usual fallbacks. Environment: PEQ_N (parallel runs, default 4); PEQ_AC_TIMEOUT (s per AC run and per fallback attempt, default 90;
noise runs get twice this); PEQ_CLEAK (resistor across each integrator capacitor, default 1e8);
PEQ_OP_HI (model of the 10 SVF summers A1, default OPA1642B = behavioural OPA1642 defined below, because the TI
OPA164x model never converges in the cascade; PEQ_OP_HI=OPA164x selects the TI model, PEQ_OP_HI=OPA161x the OPA1612
stand-in for a cross-check). Every other op-amp is the TI OPA1612 model. OPA1642B models GBW, Aol, voltage noise and
output swing only: no current noise (JFET, negligible here), no slew limit, no distortion, no input common-mode limit
(the headroom study checks the summer + inputs q against +13.5 V instead). The configuration used is written to
summary.json ("config").
PEQ_OUTDIR (folder under out/stages/ and plots/stages/, default peq_c) keeps a cross-check apart.
"""
import json, os, re, subprocess, sys, time
import numpy as np
from multiprocessing import Pool

import frontend as fe
import run_stages as rs

PLOTD = rs.use(os.environ.get("PEQ_OUTDIR", "peq_c"))   # PEQ_OUTDIR: e.g. peq_c_xcheck_opa1612
SUMMARY = os.path.join(fe.OUT, "summary.json")
RETRY_FILE = os.path.join(fe.OUT, "retries.txt")
NPAR = int(os.environ.get("PEQ_N", "4"))
AC_TIMEOUT = int(os.environ.get("PEQ_AC_TIMEOUT", "90"))

OP_LO = "OPA161x"        # OPA1612
OP_HI = os.environ.get("PEQ_OP_HI", "OPA1642B")  # SVF summer A1 on the Q network (OPA1642 in the design)
OP_INT = os.environ.get("PEQ_OP_INT", "OPA1642B")   # SVF integrators A2/A3 (user decision 2026-11-20: OPA1642, noise)
WBUF = os.environ.get("PEQ_WBUF", "none")   # gain-pot wiper buffer (follower XA4) model: none / OPA161x / OPA1642B
GTAPER = os.environ.get("PEQ_GTAPER", "lin")   # gain-pot taper: lin / log / revlog (log: 15 % of the track at 50 %
#                                               rotation, two-segment model - Assumption, PTD90 taper curve not in docs)
REINV_CF = float(os.environ.get("PEQ_REINV_CF", "22e-12"))   # re-inverter CF across RFO (user decision 2026-11-20: 22 pF)
A0_CF = float(os.environ.get("PEQ_A0_CF", "10e-12"))   # CF across RF of each stage summing amp A0 (user decision 2026-11-20: 10 pF)
REINV_RISO = float(os.environ.get("PEQ_REINV_RISO", "47"))   # re-inverter output isolation R, outside the loop (47 ohm)
# Behavioural OPA1642 on +/-17 V (datasheet SBOS894 typical): GBW 11 MHz, Aol 126 dB (2.0e6), e_n 5.1 nV/rtHz
# (thermal noise of rn = e_n^2 / 4kT = 1.57 kOhm at 300 K), Vos 0 (offset studied separately, Stage 2 decision 5),
# output swing +/-16.6 V (Calc 5.1, OPA1642 gain stage on +/-17 V). Same structure as OPAMP in behavioural.lib,
# whose clamps are fixed at +/-13.5 V. Supply pins only for pin compatibility (no supply current modelled).
OPA1642B_SUB = """.subckt OPA1642B inp inn vp vn out
Rn inp inp2 1.57k
Ein mid 0 inp2 inn 1
Rin inp2 inn 1e12
Gamp 0 n1 mid 0 1e-3
Dhi n1 clh Dclamp42
Vhi clh 0 17
Dlo cll n1 Dclamp42
Vlo cll 0 -17
.model Dclamp42 D(Is=1e-12 N=0.1)
R1 n1 0 2.0e9
C1 n1 0 {1e-3/(6.283185307*11e6)}
Bout outi 0 V=min(max(V(n1),-16.6),16.6)
Rout outi out 50
.ends OPA1642B"""
OPA1642_CM_MAX = 13.5    # V, OPA1642 input common-mode upper limit (V+ - 3.5 V) on +/-17 V
OPB_SUB = ".subckt OPB inp inn vp vn out\nX1 inp inn out OPAMP PARAMS: aol=3.16e6 gbw=40e6\n.ends OPB"

BANDS = [  # name, range lo, hi (Hz), C2, C1
    ("Bass", 20, 200, 620e-9, 27e-9),
    ("Lows", 60, 600, 200e-9, 9.1e-9),
    ("Mid", 200, 2000, 62e-9, 2.7e-9),
    ("High", 600, 6000, 20e-9, 910e-12),
    ("Higher", 2000, 20000, 6.2e-9, 270e-12),
]
# Q network scaled x0.2 (user decision 2026-11-20, noise): Q pot 100k -> 20k, Rd 8.25k -> 1.65k, Rbq 15.8k -> 3.16k,
# RLq 26.7k -> 5.36k (E96 of 5.34k). PEQ_QNET_OLD=1 restores the round-1 values (100k / 8.25k / 15.8k / 26.7k).
_QOLD = os.environ.get("PEQ_QNET_OLD", "") == "1"
_QS = os.environ.get("PEQ_QSCALE", "")   # e.g. 0.5: Q network = round-1 values x 0.5 (exploration; overrides the x0.2 set)
# Rev. 2026-11-20 (gain law): user chose x0.5 instead: Q pot 50k, Rd 4.12k, Rbq 7.87k, RLq 13.3k (E96 of x0.5)
V = dict(Rin=10e3, Rf=10e3, RB=13.3e3, Pg=10e3, Rd=8.25e3 if _QOLD else 4.12e3, Pq=100e3 if _QOLD else 50e3,
         Rbq=15.8e3 if _QOLD else 7.87e3, RLq=26.7e3 if _QOLD else 13.3e3,
         R5=10e3, R4=10e3, Pf=20e3, Rbf=2.43e3, Ri=5.62e3, Cleak=float(os.environ.get("PEQ_CLEAK", "1e8")))
if _QS:
    V.update(Rd=8.25e3 * float(_QS), Pq=100e3 * float(_QS), Rbq=15.8e3 * float(_QS), RLq=26.7e3 * float(_QS))
RAIL_SWING = 15.5        # V peak, OPA1612 on +/-17 V (Stage 2 notes)
VIN_PK = 2.83            # V peak, HW-IN-003 maximum
OPNODES = ["y", "hp", "bp", "lp"]


def san(s):
    return str(s).replace(".", "p").replace("-", "m").replace("+", "_")


def r(v):
    return f"{max(v, 1e-3):.6g}"


def flat():
    return [dict(a=0.5, tf=0.5, tq=0.5) for _ in BANDS]


def setting(per):
    """per: {band index: dict(a=, tf=, tq=, pf=, pq=, pf2=)} merged into a flat setting."""
    s = flat()
    for i, d in per.items():
        s[i] = dict(s[i], **d)
    return s


# ----------------------------------------------------------------------------------------------- netlist
def taper(a):
    """fraction of the gain-pot track from the stage-input end at rotation a (0 ... 1)."""
    if GTAPER == "log":
        return 0.3 * a if a <= 0.5 else 0.15 + 1.7 * (a - 0.5)
    if GTAPER == "revlog":
        return 1.7 * a if a <= 0.5 else 0.85 + 0.3 * (a - 0.5)
    return a


def stage_lines(i, x, y, st, behav):
    b = BANDS[i]
    C2, C1 = b[3], b[4]
    a, tf, tq = st["a"], st["tf"], st["tq"]
    a = taper(a)
    pf = V["Pf"] * st.get("pf", 1.0)          # gang 1 (integrator 1)
    pf2 = V["Pf"] * st.get("pf2", st.get("pf", 1.0))   # gang 2 (integrator 2)
    pq = V["Pq"] * st.get("pq", 1.0)
    oplo = "OPB" if behav else OP_LO
    ophi = "OPB" if behav else OP_HI
    opint = "OPB" if behav else OP_INT
    s = f"_{i}"
    return [
        f"* stage {i} {b[0]} a={a} tf={tf} tq={tq} pf={st.get('pf', 1)} pf2={st.get('pf2', st.get('pf', 1))} pq={st.get('pq', 1)}",
        f"RIN{s} {x} sj{s} {r(V['Rin'])}", f"RF{s} {y} sj{s} {r(V['Rf'])}", f"RB{s} bp{s} sj{s} {r(V['RB'])}",
        f"XA0{s} 0 sj{s} vp vn {y} {oplo}",
    ] + ([f"CF{s} {y} sj{s} {A0_CF:.6g}"] if A0_CF > 0 else []) + [
        f"RGA{s} {x} w{s} {r(V['Pg'] * a)}", f"RGB{s} w{s} {y} {r(V['Pg'] * (1 - a))}",
        f"RD1{s} {'w' if WBUF == 'none' else 'wb'}{s} m{s} {r(V['Rd'])}", f"RD2{s} bp{s} m{s} {r(V['Rd'])}",
        f"RQA{s} m{s} q{s} {r(pq * tq)}", f"RQB{s} q{s} qb{s} {r(pq * (1 - tq))}",
        f"RBQ{s} qb{s} 0 {r(V['Rbq'])}", f"RLQ{s} q{s} 0 {r(V['RLq'])}",
        f"XA1{s} q{s} n1{s} vp vn hp{s} {ophi}",
        f"R5{s} hp{s} n1{s} {r(V['R5'])}", f"R4{s} lp{s} n1{s} {r(V['R4'])}",
        f"RFA{s} hp{s} fa{s} {r(pf * (1 - tf))}", f"RFB{s} fa{s} fb{s} {r(pf * tf)}", f"RBF1{s} fb{s} 0 {r(V['Rbf'])}",
        f"RI1{s} fa{s} n2{s} {r(V['Ri'])}", f"C1{s} n2{s} bp{s} {C1:.6g}", f"RL1{s} n2{s} bp{s} {r(V['Cleak'])}",
        f"XA2{s} 0 n2{s} vp vn bp{s} {opint}",
        f"RFC{s} bp{s} fc{s} {r(pf2 * (1 - tf))}", f"RFD{s} fc{s} fd{s} {r(pf2 * tf)}", f"RBF2{s} fd{s} 0 {r(V['Rbf'])}",
        f"RI2{s} fc{s} n3{s} {r(V['Ri'])}", f"C2{s} n3{s} lp{s} {C2:.6g}", f"RL2{s} n3{s} lp{s} {r(V['Cleak'])}",
        f"XA3{s} 0 n3{s} vp vn lp{s} {opint}",
    ] + ([] if WBUF == "none" else [f"XA4{s} w{s} wb{s} vp vn wb{s} {'OPB' if behav else WBUF}"])


def netlist(sett, analysis, source="VIN vs 0 DC 0 AC 1", behav=False):
    L = [f"* peq_c cascade, settings {json.dumps(sett)}", f".include {fe.MODELS}/all.lib"]
    if behav:
        L.append(OPB_SUB)
    if "OPA1642B" in (OP_HI, OP_INT, WBUF):
        L.append(OPA1642B_SUB)
    L += [".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
          "VP vp 0 17", "VN vn 0 -17", source, "RS vs in 1m"]
    nodes = ["in"] + [f"y_{i}" for i in range(len(BANDS))]
    for i in range(len(BANDS)):
        L += stage_lines(i, nodes[i], nodes[i + 1], sett[i], behav)
    last = nodes[-1]
    # re-inverter: op-amp output reo -> RFO (and CFO) back to sjo; RISO from reo to the output node "out" (load side).
    # Without RISO (PEQ_REINV_RISO=0) the op-amp drives "out" directly (round-1 netlist when PEQ_REINV_CF=0 too).
    ro = "reo" if REINV_RISO > 0 else "out"
    L += [f"RIO {last} sjo 10k", f"RFO {ro} sjo 10k", f"XAO 0 sjo vp vn {ro} {'OPB' if behav else OP_LO}",
          "RLOAD out 0 3.98k", "CLOAD out 0 100p"]
    if REINV_CF > 0:
        L += [f"CFO {ro} sjo {REINV_CF:.6g}"]
    if REINV_RISO > 0:
        L += [f"RISO reo out {REINV_RISO:.6g}"]
    return "\n".join(L + [".control", analysis, ".endc", ".end"])


def opnodes():
    n = []
    for i in range(len(BANDS)):
        n += [f"y_{i}", f"hp_{i}", f"bp_{i}", f"lp_{i}"]
    return n + ["out"]


# ----------------------------------------------------------------------------------------------- runner
def sim(text, tag, timeout):
    path = os.path.join(fe.OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    res = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=fe.OUT, timeout=timeout)
    log = res.stdout + res.stderr
    with open(os.path.join(fe.OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/stages/peq_c/{tag}.log")


def behav_seed(text, tag):
    """Operating point of the same netlist with the behavioural op-amp (converges where the TI models do not),
    returned as a .nodeset line for the top-level nodes: a starting guess only, the result still uses the TI models."""
    t = text.replace(f" {OP_LO}\n", " OPB\n").replace(f" {OP_HI}\n", " OPB\n").replace(f" {OP_INT}\n", " OPB\n")
    t = re.sub(r"(\.include [^\n]*\n)", lambda m: m.group(1) + OPB_SUB + "\n", t, count=1)
    t = re.sub(r"\.control\n.*?\.endc", ".control\nop\nprint all\n.endc", t, flags=re.S)
    t = re.sub(r"VIN vs 0 [^\n]*", "VIN vs 0 DC 0", t, count=1)
    stag = tag + "_seed"
    sim(t, stag, 60)
    log = open(os.path.join(fe.OUT, stag + ".log")).read()
    vals = []
    for name, v in re.findall(r"^\s*([^\s=#]+)\s*=\s*([-+0-9.eE]+)\s*$", log, re.M):
        name = re.sub(r"^v\((.*)\)$", r"\1", name)
        if "#" not in name and "." not in name and name not in ("vp", "vn", "vs", "in"):
            vals.append(f"v({name})={float(v):.6g}")
    if not vals:
        raise RuntimeError(f"no behavioural operating point for {tag}")
    return ".nodeset " + " ".join(vals)


def run(text, tag, timeout=None):
    timeout = timeout or AC_TIMEOUT
    try:
        if ".subckt OPB" in text:          # already behavioural (stab study): no seed needed
            raise RuntimeError("behavioural netlist")
        ns = behav_seed(text, tag)
        seeded = [("behav_seed", text.replace("\n.control", "\n" + ns + "\n.control", 1))]
    except (RuntimeError, subprocess.TimeoutExpired):
        seeded = []
    tries = seeded + [("default", text),
             ("nodeset", text.replace("\n.control", "\n.nodeset all=0\n.control", 1)),
             ("rshunt", text.replace(".options reltol=1e-5", ".options rshunt=1e12 reltol=1e-5", 1)),
             ("rshunt1g", text.replace(".options reltol=1e-5", ".options rshunt=1e9 reltol=1e-5", 1))]
    for k, (name, t) in enumerate(tries):
        try:
            sim(t, tag, timeout)
            if name != "behav_seed" and (k or seeded):
                with open(RETRY_FILE, "a") as f:
                    f.write(f"{tag} {name}\n")
            return
        except (RuntimeError, subprocess.TimeoutExpired):
            if k == len(tries) - 1:
                raise


def ac(sett, tag, nodes=("out",), f1=5, f2=200e3, ppd=100):
    an = f"ac dec {ppd} {f1} {f2}\nwrdata {tag}.txt " + " ".join(f"v({n})" for n in nodes)
    run(netlist(sett, an), tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    d = np.atleast_2d(d)
    f = d[:, 0]
    out = {n: d[:, 3 * k + 1] + 1j * d[:, 3 * k + 2] for k, n in enumerate(nodes)}
    return f, out


def db(z):
    return 20 * np.log10(np.maximum(np.abs(z), 1e-30))


def peak(f, g, sign=1):
    k = int(np.argmax(sign * g))
    if 0 < k < len(f) - 1:
        x = np.log10(f[k - 1:k + 2]); y = g[k - 1:k + 2]
        c = np.polyfit(x - x[1], y, 2)
        if c[0] != 0:
            xv = -c[1] / (2 * c[0])
            return float(10 ** (x[1] + xv)), float(np.polyval(c, xv))
    return float(f[k]), float(g[k])


def curve_q(f, g):
    """f0 / bandwidth between the half-gain points (gain in dB), boost or cut."""
    sign = 1 if g[np.argmax(np.abs(g))] > 0 else -1
    y = sign * g
    k = int(np.argmax(y)); thr = y[k] / 2
    i = k
    while i > 0 and y[i] >= thr:
        i -= 1
    j = k
    while j < len(y) - 1 and y[j] >= thr:
        j += 1
    if i == 0 or j == len(y) - 1:
        return None
    f1 = 10 ** np.interp(thr, [y[i], y[i + 1]], np.log10([f[i], f[i + 1]]))
    f2 = 10 ** np.interp(thr, [y[j], y[j - 1]], np.log10([f[j], f[j - 1]]))
    fp, _ = peak(f, g, sign)
    return float(fp / (f2 - f1))


def load_summary():
    return json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}


def save_summary(key, value):
    S = load_summary()
    S[key] = value
    S["config"] = dict(op_svf_summer=OP_HI, op_other="OPA161x (TI OPA1612)", cleak_ohm=V["Cleak"],
                       reinv_cf_f=REINV_CF, reinv_riso_ohm=REINV_RISO, a0_cf_f=A0_CF,
                       op_integrators=OP_INT, wiper_buffer=WBUF, gain_taper=GTAPER, q_network=dict(Pq=V["Pq"], Rd=V["Rd"], Rbq=V["Rbq"], RLq=V["RLq"]))
    if os.path.exists(RETRY_FILE):
        S["retries"] = sorted(set(open(RETRY_FILE).read().split("\n")) - {""})
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)


def save_curves(study, curves):
    np.savez(os.path.join(fe.OUT, f"curves_{study}.npz"), **curves)


def pmap(fn, jobs, n=None):
    n = n or NPAR
    with Pool(min(n, len(jobs))) as p:
        return list(p.imap(fn, jobs))


def band_win(i):
    lo, hi = BANDS[i][1], BANDS[i][2]
    return max(lo / 6, 2), min(hi * 6, 200e3)


# ----------------------------------------------------------------------------------------------- studies
def study_smoke():
    f, o = ac(flat(), "smoke_flat")
    g = db(o["out"]); m = (f >= 20) & (f <= 2e4)
    f2, o2 = ac(setting({2: dict(a=1.0)}), "smoke_mid_boost")
    fp, gp = peak(f2, db(o2["out"]))
    res = dict(flat_max_dev_db=round(float(np.max(np.abs(g[m]))), 4), mid_boost_peak_hz=round(fp, 2),
               mid_boost_peak_db=round(gp, 3))
    print(res)
    save_summary("smoke", res)


def range_job(args):
    i, tf, pf = args
    f1, f2 = band_win(i)
    tag = f"range_{i}_{san(tf)}_{san(pf)}"
    f, o = ac(setting({i: dict(a=1.0, tf=tf, pf=pf)}), tag, f1=f1, f2=f2, ppd=200)
    return i, tf, pf, peak(f, db(o["out"]))[0]


def study_range():
    jobs = [(i, tf, 1.0) for i in range(5) for tf in np.round(np.linspace(0, 1, 11), 2)]
    jobs += [(i, tf, pf) for i in range(5) for tf in (0.0, 1.0) for pf in (0.9, 1.1)]
    res = pmap(range_job, jobs)
    summ = {}
    for i in range(5):
        name, lo, hi = BANDS[i][:3]
        law = {str(tf): round(fp, 2) for (j, tf, pf, fp) in res if j == i and pf == 1.0}
        ends = {f"pf{pf}": [round(fp, 2) for (j, tf, p, fp) in sorted(res) if j == i and p == pf] for pf in (0.9, 1.1)}
        flo, fhi = law["0.0"], law["1.0"]
        worst_lo = max([flo] + [e[0] for e in ends.values()])
        worst_hi = min([fhi] + [e[1] for e in ends.values()])
        geo = np.sqrt(flo * fhi)
        summ[name] = dict(target=[lo, hi], nominal=[flo, fhi], ratio=round(fhi / flo, 2), law_hz=law,
                          tol_ends_hz=ends, worst_low_end=worst_lo, worst_high_end=worst_hi,
                          covers=bool(worst_lo <= lo and worst_hi >= hi),
                          mid_rotation_vs_geomean_pct=round(100 * (law["0.5"] / geo - 1), 1))
        print(name, summ[name])
    save_summary("range", summ)


def gain_job(args):
    i, tf = args
    f1, f2 = band_win(i)
    out = {}
    for a, nm in ((1.0, "boost"), (0.0, "cut")):
        tag = f"gain_{i}_{san(tf)}_{nm}"
        f, o = ac(setting({i: dict(a=a, tf=tf)}), tag, f1=10, f2=100e3, ppd=100)
        out[nm] = db(o["out"])
    return i, tf, f, out


def study_gain():
    res = pmap(gain_job, [(i, tf) for i in range(5) for tf in (0.0, 0.5, 1.0)])
    summ, curves = {}, {}
    for i, tf, f, out in res:
        m = (f >= 20) & (f <= 2e4)
        fpb, gb = peak(f, out["boost"], 1)
        fpc, gc = peak(f, out["cut"], -1)
        mir = float(np.max(np.abs(out["boost"][m] + out["cut"][m])))
        key = f"{BANDS[i][0]}_tf{tf}"
        summ[key] = dict(boost_db=round(gb, 3), boost_hz=round(fpb, 2), cut_db=round(gc, 3), cut_hz=round(fpc, 2),
                         mirror_err_db=round(mir, 4), pass_gain=bool(11 <= gb <= 13 and -13 <= gc <= -11),
                         pass_mirror=bool(mir <= 1.0))
        curves[san(key) + "_boost"] = np.vstack([f, out["boost"]])
        curves[san(key) + "_cut"] = np.vstack([f, out["cut"]])
        print(key, summ[key])
    save_summary("gain", summ)
    save_curves("gain", curves)


def q_job(args):
    i, tq, pq = args
    f1, f2 = band_win(i)
    tag = f"q_{i}_{san(tq)}_{san(pq)}"
    f, o = ac(setting({i: dict(a=1.0, tf=0.5, tq=tq, pq=pq)}), tag, f1=f1 / 4, f2=min(f2 * 4, 200e3), ppd=200)
    g = db(o["out"])
    return i, tq, pq, curve_q(f, g), f, g


def study_q():
    jobs = [(i, tq, 1.0) for i in range(5) for tq in (0.0, 0.25, 0.5, 0.75, 1.0)]
    jobs += [(i, tq, pq) for i in range(5) for tq in (0.0, 1.0) for pq in (0.9, 1.1)]
    res = pmap(q_job, jobs)
    summ, curves = {}, {}
    for i in range(5):
        name = BANDS[i][0]
        law = {str(tq): (round(q, 3) if q else None) for (j, tq, pq, q, f, g) in res if j == i and pq == 1.0}
        tol = {f"pq{pq}": [(round(q, 3) if q else None) for (j, tq, p, q, f, g) in sorted(res, key=lambda x: (x[0], x[1], x[2])) if j == i and p == pq]
               for pq in (0.9, 1.1)}
        lo, hi = law["0.0"], law["1.0"]
        summ[name] = dict(curve_q_law=law, tol_ends=tol,
                          pass_ends=bool(lo is not None and hi is not None and 0.45 <= lo <= 0.55 and 4.5 <= hi <= 5.5))
        print(name, summ[name])
    for (j, tq, pq, q, f, g) in res:
        if pq == 1.0:
            curves[san(f"{BANDS[j][0]}_tq{tq}")] = np.vstack([f, g])
    save_summary("q", summ)
    save_curves("q", curves)


def det_job(args):
    name, sett = args
    f, o = ac(sett, f"detent_{name}", f1=10, f2=100e3)
    g = db(o["out"]); m = (f >= 20) & (f <= 2e4)
    return name, float(np.max(np.abs(g[m]))), f, g


def study_detent():
    rng = np.random.default_rng(1)
    jobs = []
    for k in range(6):
        s = [dict(a=0.5, tf=float(rng.uniform()), tq=float(rng.uniform())) for _ in BANDS]
        jobs.append((f"mixed{k}", s))
    for k in (0.0, 1.0):
        jobs.append((f"all_tf{k}_tq{k}", [dict(a=0.5, tf=k, tq=k) for _ in BANDS]))
    for i in range(5):
        for off in (-0.025, 0.025):
            jobs.append((f"{BANDS[i][0]}_off{off}", setting({i: dict(a=0.5 + off, tf=0.5, tq=1.0)})))
    res = pmap(det_job, jobs)
    summ, curves = {}, {}
    for name, dev, f, g in res:
        summ[name] = dict(max_dev_db=round(dev, 4), pass_=bool(dev <= 0.5))
        curves[san(name)] = np.vstack([f, g])
        print(name, summ[name])
    save_summary("detent", summ)
    save_curves("detent", curves)


def glaw_job(args):
    a, tq = args
    tf = tf_for(2, 1000)
    tag = f"glaw_a{san(a)}_tq{san(tq)}"
    f, o = ac(setting({2: dict(a=a, tf=tf, tq=tq)}), tag, f1=100, f2=10e3, ppd=200)
    g = db(o["out"])
    k = int(np.argmax(np.abs(g)))
    return a, tq, float(g[k]), float(f[k])


def study_glaw():
    """Gain law of the Mid band at 1 kHz: response extremum vs gain-pot position a (0 ... 1), Q pot 0 / 0.5 / 1."""
    jobs = [(a, tq) for tq in (0.0, 0.5, 1.0) for a in np.round(np.linspace(0, 1, 17), 4)]
    res = pmap(glaw_job, jobs)
    out = {}
    for a, tq, gdb, fk in res:
        out.setdefault(f"tq{tq}", {})[str(a)] = dict(gain_db=round(gdb, 4), at_hz=round(fk, 1))
    save_summary("glaw", out)


def tf_for(i, f_target):
    """frequency-pot position giving f_target, from the range study (interpolated in log f)."""
    # always the main round's range law (out/stages/peq_c), whatever PEQ_OUTDIR is
    law = json.load(open(os.path.join(rs.ROOT_OUT, "peq_c", "summary.json")))["range"][BANDS[i][0]]["law_hz"]
    keys = sorted(law, key=float)
    t = np.array([float(k) for k in keys]); fr = np.array([law[k] for k in keys])
    return float(np.clip(np.interp(np.log10(f_target), np.log10(fr), t), 0, 1))


def stack_job(args):
    name, parts = args
    # parts: list of (band, a, f_target, tq)
    per = {i: dict(a=a, tf=tf_for(i, ft), tq=tq) for (i, a, ft, tq) in parts}
    f, o = ac(setting(per), f"stack_{name}", f1=10, f2=100e3)
    gsum = np.zeros_like(f)
    for k, (i, a, ft, tq) in enumerate(parts):
        f1_, o1 = ac(setting({i: per[i]}), f"stack_{name}_single{k}", f1=10, f2=100e3)
        gsum += db(o1["out"])
    g = db(o["out"]); m = (f >= 20) & (f <= 2e4)
    return name, float(np.max(np.abs(g[m] - gsum[m]))), float(np.max(g[m])), f, g, gsum


def study_stack():
    cases = [("lows_mid_both_+12_400Hz", [(1, 1.0, 400, 0.5), (2, 1.0, 400, 0.5)]),
             ("lows_+12_mid_-12_400Hz", [(1, 1.0, 400, 0.5), (2, 0.0, 400, 0.5)]),
             ("bass_+12_100_mid_-12_1k", [(0, 1.0, 100, 0.5), (2, 0.0, 1000, 0.5)]),
             ("high_higher_+12_3k_qmax", [(3, 1.0, 3000, 1.0), (4, 1.0, 3000, 1.0)]),
             ("all_five_+12_spread", [(0, 1.0, 60, 0.5), (1, 1.0, 250, 0.5), (2, 1.0, 1000, 0.5), (3, 1.0, 4000, 0.5), (4, 1.0, 15000, 0.5)]),
             ("all_five_alternating", [(0, 1.0, 60, 0.0), (1, 0.0, 250, 1.0), (2, 1.0, 1000, 0.5), (3, 0.0, 4000, 1.0), (4, 1.0, 15000, 0.0)])]
    res = pmap(stack_job, cases)
    summ, curves = {}, {}
    for name, err, gmax, f, g, gs in res:
        summ[name] = dict(max_err_vs_db_sum=round(err, 4), max_gain_db=round(gmax, 3), pass_=bool(err <= 1.0))
        curves[san(name)] = np.vstack([f, g, gs])
        print(name, summ[name])
    save_summary("stack", summ)
    save_curves("stack", curves)


def track_job(args):
    i, kind, mis = args
    base = dict(a=1.0, tf=0.5, tq=0.5)
    alt = dict(base)
    if kind == "freq_both_gangs":
        alt["pf"] = 1 + mis
    elif kind == "freq_one_gang":
        alt["pf2"] = 1 + mis
    elif kind == "q":
        alt["pq"] = 1 + mis
    f1, f2 = band_win(i)
    fa, oa = ac(setting({i: base}), f"track_{i}_{kind}_{san(mis)}_nom", f1=f1, f2=f2, ppd=200)
    fb, ob = ac(setting({i: alt}), f"track_{i}_{kind}_{san(mis)}_mis", f1=f1, f2=f2, ppd=200)
    ga, gb = db(oa["out"]), db(ob["out"])
    return i, kind, mis, peak(fa, ga)[0], peak(fb, gb)[0], curve_q(fa, ga), curve_q(fb, gb), float(np.max(np.abs(ga - gb)))


def study_track():
    jobs = [(i, kind, mis) for i in (0, 2, 4) for kind in ("freq_both_gangs", "freq_one_gang", "q") for mis in (0.02, 0.05)]
    res = pmap(track_job, jobs)
    summ = {}
    for i, kind, mis, fa, fb, qa, qb, dmax in res:
        key = f"{BANDS[i][0]}_{kind}_{int(mis * 100)}pct"
        summ[key] = dict(f0_err_pct=round(100 * (fb / fa - 1), 3),
                         q_err_pct=(round(100 * (qb / qa - 1), 3) if qa and qb else None),
                         max_response_diff_db=round(dmax, 4))
        print(key, summ[key])
    save_summary("track", summ)


def flat_job(args):
    name, sett = args
    tag = f"flat_{name}"
    an = f"ac dec 100 10 100k\nwrdata {tag}.txt v(out) v(in) i(VIN)"
    run(netlist(sett, an), tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    f = d[:, 0]
    vout = d[:, 1] + 1j * d[:, 2]
    vin = d[:, 4] + 1j * d[:, 5]
    iin = d[:, 7] + 1j * d[:, 8]
    z = np.abs(vin / iin)
    m = (f >= 20) & (f <= 2e4)
    k1 = int(np.argmin(np.abs(f - 1e3)))
    return name, dict(max_dev_db=round(float(np.max(np.abs(db(vout[m])))), 4),
                      phase_1k_deg=round(float(np.degrees(np.angle(vout[k1]))), 3),
                      zin_min_ohm=round(float(np.min(z[m])), 1), zin_min_at_hz=round(float(f[m][np.argmin(z[m])]), 1))


def study_flat():
    cases = [("flat", flat()),
             ("all_boost_qmin", [dict(a=1.0, tf=0.5, tq=0.0) for _ in BANDS]),
             ("all_boost_qmax", [dict(a=1.0, tf=0.5, tq=1.0) for _ in BANDS]),
             ("all_cut_qmin", [dict(a=0.0, tf=0.5, tq=0.0) for _ in BANDS]),
             ("all_cut_qmax", [dict(a=0.0, tf=0.5, tq=1.0) for _ in BANDS]),
             ("bass_boost_low", setting({0: dict(a=1.0, tf=0.0, tq=0.0)}))]
    res = dict(pmap(flat_job, cases))
    res["flat"]["pass_102_flat_0p5db"] = bool(res["flat"]["max_dev_db"] <= 0.5)
    res["flat"]["pass_105_polarity"] = bool(abs(res["flat"]["phase_1k_deg"]) < 5)
    res["zin_pass_104_600ohm"] = bool(min(v["zin_min_ohm"] for k, v in res.items() if isinstance(v, dict)) >= 600)
    for k, v in res.items():
        print(k, v)
    save_summary("flat", res)


def head_job(args):
    name, sett = args
    qn = [f"q_{i}" for i in range(len(BANDS))]
    f, o = ac(sett, f"head_{name}", nodes=opnodes() + qn, f1=20, f2=20e3, ppd=50)
    qw = {n: float(np.max(np.abs(o.pop(n)))) * VIN_PK for n in qn}
    worst = {n: float(np.max(np.abs(o[n]))) * VIN_PK for n in o}
    nmax = max(worst, key=worst.get)
    qmax = max(qw, key=qw.get)
    return name, dict(max_node=nmax, max_v_peak=round(worst[nmax], 3),
                      margin_db=round(20 * np.log10(RAIL_SWING / worst[nmax]), 3),
                      svf_summer_in_node=qmax, svf_summer_in_v_peak=round(qw[qmax], 3),
                      svf_summer_in_margin_db=round(20 * np.log10(OPA1642_CM_MAX / qw[qmax]), 3),
                      out_v_peak=round(worst["out"], 3), pass_2p5db=bool(20 * np.log10(RAIL_SWING / worst[nmax]) >= 2.5))


def study_headroom():
    s = load_summary()
    cases = [("mid_+12_qmin", setting({2: dict(a=1.0, tf=0.5, tq=0.0)})),
             ("mid_+12_qmax", setting({2: dict(a=1.0, tf=0.5, tq=1.0)})),
             ("bass_+12_qmin_low", setting({0: dict(a=1.0, tf=0.0, tq=0.0)})),
             ("higher_+12_qmin_high", setting({4: dict(a=1.0, tf=1.0, tq=0.0)})),
             # running total exactly +12 then cut back: Lows +12 at 400 Hz, Mid -12 at 400 Hz
             ("lows_+12_mid_-12_400Hz", setting({1: dict(a=1.0, tf=tf_for(1, 400), tq=0.5),
                                                   2: dict(a=0.0, tf=tf_for(2, 400), tq=0.5)})),
             # running total within +12: Lows +6 and Mid +6 at 400 Hz (gain-pot position for +6 dB from the ideal law)
             ("lows_+6_mid_+6_400Hz", setting({1: dict(a=0.85, tf=tf_for(1, 400), tq=0.5),
                                                 2: dict(a=0.85, tf=tf_for(2, 400), tq=0.5)})),
             ("all_cut_qmin", [dict(a=0.0, tf=0.5, tq=0.0) for _ in BANDS])]
    res = dict(pmap(head_job, cases))
    for k, v in res.items():
        print(k, v)
    save_summary("headroom", res)


def noise_job(args):
    name, sett = args
    tag = f"noise_{name}"
    an = f"noise v(out) VIN dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum"
    run(netlist(sett, an), tag, timeout=2 * AC_TIMEOUT)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    f, n = d[:, 0], d[:, 1]
    return name, dict(a_weighted_uv=round(rs.band_rms(f, n) * 1e6, 4), unweighted_uv=round(rs.band_rms(f, n, False) * 1e6, 4),
                      density_1k_nv=round(float(np.interp(1e3, f, n)) * 1e9, 3)), (f, n)


def study_noise():
    cases = [("flat", flat()),
             ("mid_+12_qmax", setting({2: dict(a=1.0, tf=0.5, tq=1.0)})),
             ("mid_+12_qmin", setting({2: dict(a=1.0, tf=0.5, tq=0.0)})),
             ("all_+12_qmin", [dict(a=1.0, tf=0.5, tq=0.0) for _ in BANDS]),
             ("all_-12_qmin", [dict(a=0.0, tf=0.5, tq=0.0) for _ in BANDS])]
    res = pmap(noise_job, cases, n=min(NPAR, 5))
    summ, curves = {}, {}
    for name, d, (f, n) in res:
        d["budget_uv"] = 16.8
        d["pass_"] = bool(d["a_weighted_uv"] <= 16.8)
        summ[name] = d
        curves[name] = np.vstack([f, n])
        print(name, d)
    save_summary("noise", summ)
    save_curves("noise", curves)


def stab_job(args):
    name, sett = args
    tag = f"stab_{name}"
    an = f"tran 1u 20m 0 10u\nwrdata {tag}.txt v(out)"
    text = netlist(sett, an, source="VIN vs 0 PULSE(0 10m 1m 1u 1u 100u 1)", behav=True)
    run(text, tag, timeout=600)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    t, v = d[:, 0], d[:, 1] * 1e3
    t_end = float(t[-1]) * 1e3
    post = t >= 1.2e-3
    q2 = (t >= (1.2 + (t_end - 1.2) / 4) * 1e-3) & (t < (1.2 + (t_end - 1.2) / 2) * 1e-3)
    q4 = t >= (t_end - (t_end - 1.2) / 4) * 1e-3
    # steady value after the pulse is 0 (AC-coupled response); growth > 1 = growing
    growth = float(np.max(np.abs(v[q4])) / max(np.max(np.abs(v[q2])), 1e-12))
    above = np.where(post & (np.abs(v) >= 0.1))[0]
    last = float(t[above[-1]] * 1e3) if len(above) else 1.2
    return name, dict(max_mv_after_pulse=round(float(np.max(np.abs(v[post]))), 4), growth_last_vs_second_quarter=round(growth, 4),
                      last_above_0p1mv_ms=round(last, 3), clipped=bool(np.max(np.abs(v)) > 12000)), (t, v)


def study_stab():
    cases = [("flat", flat()),
             ("all_+12_qmax", [dict(a=1.0, tf=0.5, tq=1.0) for _ in BANDS]),
             ("all_+12_qmin", [dict(a=1.0, tf=0.5, tq=0.0) for _ in BANDS]),
             ("all_-12_qmax", [dict(a=0.0, tf=0.5, tq=1.0) for _ in BANDS]),
             ("all_+12_qmax_low_f", [dict(a=1.0, tf=0.0, tq=1.0) for _ in BANDS]),
             ("all_+12_qmax_high_f", [dict(a=1.0, tf=1.0, tq=1.0) for _ in BANDS])]
    res = pmap(stab_job, cases)
    summ, curves = {}, {}
    for name, d, (t, v) in res:
        summ[name] = d
        curves[name] = np.vstack([t, v])
        print(name, d)
    save_summary("stab_behav", summ)
    save_curves("stab", curves)


def study_thd():
    """Full models, mid band +12 dB at 1 kHz (Q mid), 0.707 V peak in (-> 2.83 V out) and 2.83 V in (-> 11.3 V out).
    25 periods (settling), max step 1 us, only v(out) saved, fourier of the last period with fourgridsize 1024;
    harmonics 2-9 kept, steady-state check = peak of the last period / peak of the one before. Both runs in parallel.
    Timeout env PEQ_THD_TIMEOUT (s, default 2700)."""
    from multiprocessing import Pool
    tf = tf_for(2, 1000)
    with Pool(2) as p:
        res = p.map(thd_job, [(vin, tf) for vin in (0.707, 2.83)])
    save_summary("thd", dict(res))


def thd_job(args):
    vin, tf = args
    tag = f"thd_{san(vin)}"
    an = (f"set fourgridsize=1024\nsave v(out)\ntran 1u 25m 0 1u\nfourier 1k v(out)\nwrdata {tag}.txt v(out)")
    text = netlist(setting({2: dict(a=1.0, tf=tf, tq=0.5)}), an, source=f"VIN vs 0 SIN(0 {vin} 1k)")
    seeded = True
    try:
        text = text.replace("\n.control", "\n" + behav_seed(text, tag) + "\n.control", 1)
    except (RuntimeError, subprocess.TimeoutExpired):
        seeded = False
    t0 = time.monotonic()
    tmo = int(os.environ.get("PEQ_THD_TIMEOUT", "2700"))
    try:
        sim(text, tag, tmo)
    except subprocess.TimeoutExpired:
        return str(vin), dict(did_not_finish=f"timeout after {tmo} s", seeded=seeded)
    except RuntimeError as e:
        return str(vin), dict(did_not_finish=str(e), seeded=seeded)
    log = open(os.path.join(fe.OUT, tag + ".log")).read()
    mm = re.search(r"THD:\s*([0-9.eE+-]+)\s*%", log)
    harm = [float(x) for x in re.findall(r"^\s*[2-9]\s+[0-9.eE+-]+\s+([0-9.eE+-]+)", log, re.M)][:8]
    d = np.atleast_2d(np.loadtxt(os.path.join(fe.OUT, tag + ".txt")))
    t, y = d[:, 0], d[:, 1]
    last = np.abs(y[t > 24e-3]).max(); prev = np.abs(y[(t > 23e-3) & (t <= 24e-3)]).max()
    r = dict(thd_pct=(float(mm.group(1)) if mm else None), harmonics_2_9_v=harm, out_peak_v=round(float(last), 4),
             settle_ratio_last_prev=round(float(last / prev), 6), wall_s=round(time.monotonic() - t0, 1),
             seeded=seeded, limit_pct=0.002)
    print(vin, r, flush=True)
    return str(vin), r


if __name__ == "__main__":
    spi = os.path.join(fe.OUT, ".spiceinit")
    with open(spi, "w") as f:
        f.write("set ngbehavior=psa\n")
    funcs = {"smoke": study_smoke, "range": study_range, "gain": study_gain, "q": study_q, "detent": study_detent,
             "stack": study_stack, "track": study_track, "flat": study_flat, "headroom": study_headroom,
             "noise": study_noise, "stab": study_stab, "thd": study_thd, "glaw": study_glaw}
    for st in sys.argv[1:]:
        t0 = time.monotonic()
        funcs[st]()
        print(f"[{st}] done in {time.monotonic() - t0:.0f} s")
