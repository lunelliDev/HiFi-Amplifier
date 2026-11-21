"""10-band graphic EQ as a CASCADE of single-band reciprocal stages (decision 5a candidate, provisional values).

Why: the shared-node structures S1 / S2 / S3 (run_geq_c.py) fail HW-EQ-012 / 016, Zin, noise and stacking
(2026-11-18). The parametric EQ cascade (run_peq_c.py) showed exact mirror, silent centre and dB-sum stacking.
Here the same stage form is used with one MFB band-pass per stage (user, 2026-11-20: simulate the cascade).

Stage i (one channel, +/-17 V, TI OPA1612 model for every op-amp, out/stages/geq_cas):
  A{i} inverting summing amp: RIN 10k (stage input x -> sj), RF 10k (stage output y -> sj), RB 13.333k (band-pass
       output b -> sj); optional CF across RF (env GEQ_A0_CF, default 0)
  slider 22k linear between x (a = 0, cut end) and y (a = 1, boost end), wiper w drives the band-pass
  B{i} MFB band-pass, gain -1 at f0: R1 22k (w -> m), R2 = R1/(2Q^2-1) (m -> 0), C1 = C2 = 2Q/(2 pi f0 R3), R3 44k
  y = -(x + (RF/RB) b): centre (a = 0.5) w = (x+y)/2 = 0 -> silent; boost 1/(1-k), cut (1-k), k = 0.75 (12.04 dB).
Ten inverting stages -> non-inverting overall (no re-inverter). The last stage drives 3.98k || 100 pF through
RISO 47 ohm outside the loop (same output treatment as the parametric-EQ re-inverter, user decision 2026-11-20).
Band-pass Q sweep: 1.2, 1.41, 1.6, 1.8 (decision 5b).

Studies (python run_geq_cas.py [study ...], default all; results out/stages/geq_cas/summary.json):
  flat     all sliders centred: max deviation 20 Hz-20 kHz, phase at 1 kHz (polarity)
  single   every band alone at a = 1 and a = 0 (each Q): gain at the extremum, its frequency vs nominal
           (HW-EQ-017 +/-5 %), peak gain (HW-EQ-011 12 +/- 1 dB), mirror error max|boost + cut| (HW-EQ-018 1 dB)
  sym      bands 31.5 Hz / 1 kHz / 16 kHz: slider position for +/-12, +/-6, +/-3 dB at f0 (bisection); at each,
           the half-gain bandwidth (f1, f2 where the response is half the setting in dB): octaves and
           Q = f0/(f2 - f1); change of Q between the +/-3 and +/-12 dB settings (HW-EQ-012 +/-20 %)
  interp   pairs 31.5+63, 1k+2k, 8k+16k at the same slider position (a = 1, 0, and the +/-6, +/-3 dB positions
           of the 1 kHz band): response between the two centres vs the setting (= mean of the two single-band
           gains at their centres at that position) (HW-EQ-016 +/-1 dB)
  big      all ten at full boost / full cut, five (250 Hz-4 kHz) at full boost: max / min 20 Hz-20 kHz
  zin      input impedance 20 Hz-20 kHz: flat, all-ten boost, all-ten cut (each Q) (>= 600 ohm, HW-EQ-104)
  noise    output noise 20 Hz-20 kHz, A-weighted / unweighted: flat, 1 kHz band full boost, all-ten boost (each Q)
  loop     Middlebrook double-injection loop gain at every op-amp output (20): flat, all-ten boost, all-ten cut,
           Q 1.41, with CF across each RF of 0 and 22 pF: PM, GM, unity-gain frequency
  tran     behavioural op-amps (Aol 3.16e6, GBW 40 MHz), 10 mV / 100 us pulse, 20 ms, max step 10 us:
           all-ten boost and five boost (each Q): envelope per window, growth, decays below 1 mV
Env: GEQ_CAS_N parallel (8), GEQ_CAS_TIMEOUT s per AC run (120), GEQ_A0_CF (0).
"""
import json, os, re, subprocess, sys, time
import numpy as np
from multiprocessing import Pool

import frontend as fe
import run_stages as rs

PLOTD = rs.use(os.environ.get("GEQ_CAS_TAG", "geq_cas"))   # GEQ_CAS_TAG: other output folder
SUMMARY = os.path.join(fe.OUT, "summary.json")
RETRY_FILE = os.path.join(fe.OUT, "retries.txt")
NPAR = int(os.environ.get("GEQ_CAS_N", "8"))
TIMEOUT = int(os.environ.get("GEQ_CAS_TIMEOUT", "120"))
A0_CF = float(os.environ.get("GEQ_A0_CF", "10e-12"))   # summing-amp CF (user decision 2026-11-20: 10 pF)
# DC-pilot slider sensing (user 2026-11-20, to simulate): GEQ_PILOT = DC (V) at the first stage output (0 = off).
# +3.0 V reference -> R_PI into the first summing node (y0 = -PILOT); the same into the last summing node nulls the
# output DC; every wiper reaches its band-pass through CW (GEQ_PILOT_CW, F) so no DC flows in the wiper contact; each
# wiper is read through 1 MOhm to a sense node pulled to +3.0 V by 1 MOhm, with 1 uF to ground (level shift, RC 0.32 Hz)
PILOT = float(os.environ.get("GEQ_PILOT", "0"))
PILOT_CW = float(os.environ.get("GEQ_PILOT_CW", "4.7e-6"))
PILOT_VREF = 3.0
LOOP_CFS = [float(x) for x in os.environ.get("GEQ_LOOP_CFS", "0,22e-12").split(",")]   # CF values of the loop study
OPM = "OPA161x"
BP_OP = os.environ.get("GEQ_BP_OP", "OPA1642B")   # MFB band-pass op-amps (user decision 2026-11-20: OPA1642, noise)
# behavioural OPA1642 on +/-17 V, the same subcircuit as run_peq_c.py (OPA1642B_SUB): GBW 11 MHz, Aol 2e6, e_n 5.1 nV/rtHz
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
OPB_SUB = ".subckt OPB inp inn vp vn out\nX1 inp inn out OPAMP PARAMS: aol=3.16e6 gbw=40e6\n.ends OPB"
F0 = [31.5, 63, 125, 250, 500, 1e3, 2e3, 4e3, 8e3, 16e3]
NAMES = ["31.5", "63", "125", "250", "500", "1k", "2k", "4k", "8k", "16k"]
QS = [float(x) for x in os.environ.get("GEQ_CAS_QS", "1.2,1.41,1.6,1.8").split(",")]
Q0 = float(os.environ.get("GEQ_CAS_Q0", "1.41"))   # Q of the loop study
R1, R3, RSL, RB, RIN, RF = 22e3, 44e3, 22e3, 13.333e3, 10e3, 10e3
# GEQ_VALUES=e24: proposed part values (graphic-EQ decision 8, Calculations Rev. 0.725 §15.2): per band C (E24) and
# R1 = R2, R3 (E96); RB 13.3k; pilot resistors 60.4k. Default "formula": R1 22k, R3 44k, C from Q and f0 (as before).
VALUES = os.environ.get("GEQ_VALUES", "formula")
E24SET = [(220e-9, 23.2e3, 46.4e3), (110e-9, 23.2e3, 46.4e3), (56e-9, 22.6e3, 45.3e3), (30e-9, 21.0e3, 42.2e3),
          (15e-9, 21.0e3, 42.2e3), (7.5e-9, 21.0e3, 42.2e3), (3.6e-9, 22.1e3, 44.2e3), (1.8e-9, 22.1e3, 44.2e3),
          (910e-12, 22.1e3, 44.2e3), (470e-12, 21.0e3, 42.2e3)]
RSL = float(os.environ.get("GEQ_SLIDER", "22e3"))   # slider track (user decision 7b: 20 kOhm)
if VALUES == "e24":
    RB = 13.3e3
RISO = 47.0
SYM_BANDS = [0, 5, 9]
PAIRS = [(0, 1), (5, 6), (8, 9)]
FIVE = [3, 4, 5, 6, 7]
TARGETS = [12, 6, 3, -3, -6, -12]


def r(v):
    return f"{max(v, 1e-3):.6g}"


def san(s):
    return str(s).replace(".", "p").replace("-", "m").replace("+", "_")


# ------------------------------------------------------------------------------------------------ netlist
def stage_lines(i, x, y, q, a, op, cf):
    bop = "OPB" if op == "OPB" else BP_OP
    f0 = F0[i]
    if VALUES == "e24":
        C, r1, r3 = E24SET[i]
        r2 = r1                                   # Q = 1: R2 = R1, R3 = 2 R1
    else:
        C = 2 * q / (2 * np.pi * f0 * R3)
        r1, r3, r2 = R1, R3, R1 / (2 * q * q - 1)
    R2 = r2
    L = [f"RIN{i} {x} sj{i} {RIN:.6g}", f"RF{i} {y} sj{i} {RF:.6g}", f"RB{i} b{i} sj{i} {RB:.6g}",
         f"XA{i} 0 sj{i} vp vn {y} {op}",
         f"RPA{i} {x} w{i} {r(RSL * a)}", f"RPB{i} w{i} {y} {r(RSL * (1 - a))}",
         f"R1_{i} {'wc' if PILOT > 0 else 'w'}{i} m{i} {r1:.6g}", f"R2_{i} m{i} 0 {R2:.6g}",
         f"C1_{i} m{i} b{i} {C:.6g}", f"C2_{i} m{i} n{i} {C:.6g}", f"R3_{i} b{i} n{i} {r3:.6g}",
         f"XB{i} 0 n{i} vp vn b{i} {bop}"]
    if cf > 0:
        L.append(f"CF{i} {y} sj{i} {cf:.6g}")
    if PILOT > 0:
        L += [f"CW{i} w{i} wc{i} {PILOT_CW:.6g}", f"RST{i} w{i} sns{i} 1Meg", f"RSU{i} vref sns{i} 1Meg",
              f"CST{i} sns{i} 0 1u"]
    return L


def netlist(q, a, analysis, source="VIN vs 0 DC 0 AC 1", behav=False, cf=None, brk=None):
    """a: 10 slider positions. brk = (op name e.g. 'XA3', 'v'|'i'): loop break at that op-amp output."""
    cf = A0_CF if cf is None else cf
    op = "OPB" if behav else OPM
    nodes = ["in"] + [f"s{i}" for i in range(10)]
    L = [f"* geq cascade Q={q} a={[round(x, 4) for x in a]} cf={cf}", f".include {fe.MODELS}/all.lib"]
    if behav:
        L.append(OPB_SUB)
    if BP_OP == "OPA1642B" and not behav:
        L.append(OPA1642B_SUB)
    L += [".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
          "VP vp 0 17", "VN vn 0 -17", source, "RS vs in 1m"]
    body = []
    for i in range(10):
        body += stage_lines(i, nodes[i], nodes[i + 1], q, a[i], op, cf)
    body += [f"RISO s9 out {RISO:.6g}", "RL out 0 3.98k", "CL out 0 100p"]
    if PILOT > 0:
        rpi = 60.4e3 if VALUES == "e24" else RF * PILOT_VREF / PILOT   # y0 = -PILOT (e24: E96 60.4k, -0.497 V)
        body += [f"VREFP vref 0 DC {PILOT_VREF}", f"RPI0 vref sj0 {rpi:.6g}", f"RPN9 vref sj9 {rpi:.6g}"]
    if brk:
        name, inj = brk
        for k, l in enumerate(body):
            tok = l.split()
            if tok[0] == name:
                node = tok[5]
                tok[5] = node + "_oa"
                body[k] = " ".join(tok)
                break
        else:
            raise ValueError(name)
        body.append(f"VINJ {node} {node}_oa DC 0" + (" AC 1" if inj == "v" else ""))
        if inj == "i":
            body.append(f"IINJ 0 {node} DC 0 AC 1")
        analysis = analysis.replace("BRKNODE", node)
    return "\n".join(L + body + [".control", analysis, ".endc", ".end"])


def flat():
    return [0.5] * 10


def setpos(idx, v):
    a = [0.5] * 10
    for i in idx:
        a[i] = v
    return a


# ------------------------------------------------------------------------------------------------ runner
def sim(text, tag, timeout):
    path = os.path.join(fe.OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    res = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=fe.OUT, timeout=timeout)
    log = res.stdout + res.stderr
    with open(os.path.join(fe.OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see {fe.OUT}/{tag}.log")
    return log


def behav_seed(text, tag):
    t = text.replace(f" {OPM}\n", " OPB\n")
    t = re.sub(r"(\.include [^\n]*\n)", lambda m: m.group(1) + OPB_SUB + "\n", t, count=1)
    t = re.sub(r"\.control\n.*?\.endc", ".control\nop\nprint all\n.endc", t, flags=re.S)
    log = sim(t, tag + "_seed", 60)
    vals = []
    for name, v in re.findall(r"^\s*([^\s=#]+)\s*=\s*([-+0-9.eE]+)\s*$", log, re.M):
        name = re.sub(r"^v\((.*)\)$", r"\1", name)
        if "#" not in name and "." not in name and name not in ("vp", "vn", "vs", "in"):
            vals.append(f"v({name})={float(v):.6g}")
    if not vals:
        raise RuntimeError("no seed")
    return ".nodeset " + " ".join(vals)


def run(text, tag, timeout=None):
    timeout = timeout or TIMEOUT
    tries = [("default", lambda: text)]
    if ".subckt OPB" not in text:
        tries.append(("behav_seed", lambda: text.replace("\n.control", "\n" + behav_seed(text, tag) + "\n.control", 1)))
    tries += [("nodeset", lambda: text.replace("\n.control", "\n.nodeset all=0\n.control", 1)),
              ("rshunt", lambda: text.replace(".options reltol=1e-5", ".options rshunt=1e12 reltol=1e-5", 1))]
    for k, (name, mk) in enumerate(tries):
        try:
            log = sim(mk(), tag, timeout)
            if k:
                with open(RETRY_FILE, "a") as f:
                    f.write(f"{tag} {name}\n")
            return log
        except (RuntimeError, subprocess.TimeoutExpired):
            if k == len(tries) - 1:
                raise


def load(tag):
    return np.atleast_2d(np.loadtxt(os.path.join(fe.OUT, tag + ".txt")))


def ac_curve(q, a, tag, f1=10, f2=200e3):
    run(netlist(q, a, f"ac dec 100 {f1} {f2}\nwrdata {tag}.txt v(out)"), tag)
    d = load(tag)
    return d[:, 0], d[:, 1] + 1j * d[:, 2]


def gain_at(q, a, f0, tag):
    run(netlist(q, a, f"ac lin 1 {f0} {f0}\nwrdata {tag}.txt v(out)"), tag)
    d = load(tag)
    return float(20 * np.log10(abs(complex(d[0, 1], d[0, 2]))))


def db(z):
    return 20 * np.log10(np.maximum(np.abs(z), 1e-30))


def gi(f, g, x):
    return float(np.interp(np.log10(x), np.log10(f), g))


def extremum(f, g, f0, sign):
    idx = np.where((f >= f0 / 2) & (f <= 2 * f0))[0]
    k = int(np.argmax(sign * g[idx]))
    kk = idx[k]
    if 0 < kk < len(f) - 1:
        x = np.log10(f[kk - 1:kk + 2]); y = g[kk - 1:kk + 2]
        c = np.polyfit(x - x[1], y, 2)
        fp = 10 ** (x[1] - c[1] / (2 * c[0]))
    else:
        fp = f[kk]
    return float(fp), float(g[kk]), bool(k in (0, len(idx) - 1))


def half_band(f, g, sign, thr):
    """(f1, f2) where sign*g crosses thr around the extremum; None if it reaches the sweep edge."""
    y = sign * g
    k = int(np.argmax(y))
    if y[k] < thr:
        return None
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
    return float(f1), float(f2)


def guarded(fn, *a):
    try:
        return fn(*a)
    except subprocess.TimeoutExpired:
        return dict(did_not_finish="timeout")
    except Exception as e:
        return dict(did_not_finish=f"{type(e).__name__}: {e}")


def pmap(fn, jobs):
    with Pool(min(NPAR, len(jobs))) as p:
        return list(p.map(fn, jobs))


def load_summary():
    return json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}


def save_summary(key, value):
    S = load_summary()
    S[key] = value
    S["config"] = dict(op=OPM + " (TI OPA1612)", rin_rf_ohm=RIN, rb_ohm=RB, slider_ohm=RSL, mfb_r1_r3=[R1, R3],
                       a0_cf_f=A0_CF, bp_op=BP_OP, pilot_v=PILOT, pilot_cw_f=PILOT_CW, values=VALUES, slider_ohm_set=RSL, rb_set=RB, last_stage_riso_ohm=RISO, load="3.98k || 100 pF", qs=QS)
    if os.path.exists(RETRY_FILE):
        S["retries"] = sorted(set(open(RETRY_FILE).read().split("\n")) - {""})
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)


# ------------------------------------------------------------------------------------------------ studies
def study_flat():
    def go():
        f, h = ac_curve(Q0, flat(), "flat")
        g = db(h)
        m = (f >= 20) & (f <= 2e4)
        ph = float(np.degrees(np.angle(h[np.argmin(abs(f - 1e3))])))
        return dict(max_dev_db=float(np.max(np.abs(g[m]))), phase_1k_deg=ph, pass_=bool(np.max(np.abs(g[m])) <= 0.5))
    save_summary("flat", guarded(go))


def single_job(args):
    q, i = args
    def go():
        res = {}
        fb, hb = ac_curve(q, setpos([i], 1.0), f"single_q{san(q)}_{i}_boost")
        fc, hc = ac_curve(q, setpos([i], 0.0), f"single_q{san(q)}_{i}_cut")
        gb, gc = db(hb), db(hc)
        for nm, f, g, s in (("boost", fb, gb, 1), ("cut", fc, gc, -1)):
            fp, gp, edge = extremum(f, g, F0[i], s)
            res[nm] = dict(peak_db=round(gp, 4), peak_hz=round(fp, 3), f_err_pct=round((fp / F0[i] - 1) * 100, 3),
                           edge=edge)
        m = (fb >= 20) & (fb <= 2e4)
        res["mirror_err_db"] = round(float(np.max(np.abs(gb[m] + gc[m]))), 4)
        res["pass_011"] = bool(11 <= res["boost"]["peak_db"] <= 13 and -13 <= res["cut"]["peak_db"] <= -11)
        res["pass_017"] = bool(abs(res["boost"]["f_err_pct"]) <= 5 and abs(res["cut"]["f_err_pct"]) <= 5)
        res["pass_018"] = bool(res["mirror_err_db"] <= 1)
        return res
    return f"q{q}_{NAMES[i]}", guarded(go)


def study_single():
    save_summary("single", dict(pmap(single_job, [(q, i) for q in QS for i in range(10)])))


def bisect(q, i, target):
    lo, hi = (0.5, 1.0) if target > 0 else (0.0, 0.5)
    tag = f"bis_q{san(q)}_{i}_{san(target)}"
    gend = gain_at(q, setpos([i], hi if target > 0 else lo), F0[i], tag)
    if (target > 0 and gend < target) or (target < 0 and gend > target):
        return (hi if target > 0 else lo), gend, True
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        g = gain_at(q, setpos([i], mid), F0[i], tag)
        if abs(g - target) <= 0.02:
            return mid, g, False
        if g < target:          # gain rises with a on both halves (0 -> -12 dB, 0.5 -> 0 dB, 1 -> +12 dB)
            lo = mid
        else:
            hi = mid
    return mid, g, False


def sym_job(args):
    q, i, target = args
    def go():
        pos, g, end = bisect(q, i, target)
        f, h = ac_curve(q, setpos([i], pos), f"sym_q{san(q)}_{i}_{san(target)}")
        gg = db(h)
        s = 1 if target > 0 else -1
        fp, gp, _ = extremum(f, gg, F0[i], s)
        hb = half_band(f, gg, s, abs(gp) / 2)
        out = dict(pos=round(pos, 5), reached_db=round(g, 4), at_end=end, extremum_db=round(gp, 4))
        if hb:
            f1, f2 = hb
            out.update(f1_hz=round(f1, 3), f2_hz=round(f2, 3), width_oct=round(float(np.log2(f2 / f1)), 4),
                       q_half_gain=round(float(fp / (f2 - f1)), 4))
        return out
    return (q, i, target), guarded(go)


def study_sym():
    res = pmap(sym_job, [(q, i, t) for q in QS for i in SYM_BANDS for t in TARGETS])
    out = {}
    for (q, i, t), v in res:
        out.setdefault(f"q{q}", {}).setdefault(NAMES[i], {})[str(t)] = v
    for qk, bands in out.items():
        for b, d in bands.items():
            chg = {}
            for side, (s3, s12) in (("boost", ("3", "12")), ("cut", ("-3", "-12"))):
                a, c = d.get(s3, {}), d.get(s12, {})
                if "q_half_gain" in a and "q_half_gain" in c:
                    chg[side] = dict(q_change_pct=round((a["q_half_gain"] / c["q_half_gain"] - 1) * 100, 3),
                                     width_change_pct=round((a["width_oct"] / c["width_oct"] - 1) * 100, 3))
            d["change_3_vs_12"] = chg
            d["pass_012"] = bool(chg and all(abs(v["q_change_pct"]) <= 20 for v in chg.values()))
    save_summary("sym", out)


def pos_for(q, target):
    S = load_summary().get("sym", {})
    try:
        return S[f"q{q}"]["1k"][str(target)]["pos"]
    except KeyError:
        return None


def interp_job(args):
    q, (i, j), label, pos = args
    def go():
        f, h = ac_curve(q, setpos([i, j], pos), f"pair_q{san(q)}_{i}{j}_{label}")
        g = db(h)
        gi_ = gain_at(q, setpos([i], pos), F0[i], f"pairs1_q{san(q)}_{i}_{label}")
        gj_ = gain_at(q, setpos([j], pos), F0[j], f"pairs1_q{san(q)}_{j}_{label}")
        setting = 0.5 * (gi_ + gj_)
        m = (f >= F0[i]) & (f <= F0[j])
        dev = g[m] - setting
        return dict(pos=round(pos, 5), setting_db=round(setting, 4), single_i_db=round(gi_, 4), single_j_db=round(gj_, 4),
                    pair_at_i_db=round(gi(f, g, F0[i]), 4), pair_at_j_db=round(gi(f, g, F0[j]), 4),
                    between_max_dev_db=round(float(dev.max()), 4), between_min_dev_db=round(float(dev.min()), 4),
                    pass_016=bool(np.max(np.abs(dev)) <= 1))
    return f"q{q}_{NAMES[i]}+{NAMES[j]}_{label}", guarded(go)


def study_interp():
    jobs = []
    for q in QS:
        labels = [("boost", 1.0), ("cut", 0.0)]
        for t in (6, -6, 3, -3):
            p = pos_for(q, t)
            if p is not None:
                labels.append((f"{'p' if t > 0 else 'm'}{abs(t)}", p))
        for pr in PAIRS:
            for lab, p in labels:
                jobs.append((q, pr, lab, p))
    save_summary("interp", dict(pmap(interp_job, jobs)))


def big_job(args):
    q, name, a = args
    def go():
        f, h = ac_curve(q, a, f"big_q{san(q)}_{name}")
        g = db(h)
        m = (f >= 20) & (f <= 2e4)
        return dict(max_db=round(float(g[m].max()), 4), min_db=round(float(g[m].min()), 4),
                    max_at_hz=round(float(f[m][np.argmax(g[m])]), 2), max_10_200k_db=round(float(g.max()), 4))
    return f"q{q}_{name}", guarded(go)


def study_big():
    jobs = [(q, n, a) for q in QS for n, a in (("all_boost", setpos(range(10), 1.0)), ("all_cut", setpos(range(10), 0.0)),
                                              ("five_boost_250_4k", setpos(FIVE, 1.0)))]
    save_summary("big", dict(pmap(big_job, jobs)))


def zin_job(args):
    q, name, a = args
    def go():
        tag = f"zin_q{san(q)}_{name}"
        run(netlist(q, a, f"ac dec 50 10 100k\nwrdata {tag}.txt v(in) i(vin)"), tag)
        d = load(tag)
        f = d[:, 0]; v = d[:, 1] + 1j * d[:, 2]; i = d[:, 4] + 1j * d[:, 5]
        z = np.abs(v / -i)
        m = (f >= 20) & (f <= 2e4)
        k = int(np.argmin(z[m]))
        return dict(min_ohm=round(float(z[m][k]), 1), at_hz=round(float(f[m][k]), 1), z_1k_ohm=round(gi(f, z, 1e3), 1),
                    pass_=bool(z[m][k] >= 600))
    return f"q{q}_{name}", guarded(go)


def study_zin():
    jobs = [(q, n, a) for q in QS for n, a in (("flat", flat()), ("all_boost", setpos(range(10), 1.0)),
                                              ("all_cut", setpos(range(10), 0.0)))]
    save_summary("zin", dict(pmap(zin_job, jobs)))


def noise_job(args):
    q, name, a = args
    def go():
        tag = f"noise_q{san(q)}_{name}"
        run(netlist(q, a, f"noise v(out) VIN dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum"),
            tag, timeout=2 * TIMEOUT)
        d = load(tag)
        f, n = d[:, 0], d[:, 1]
        return dict(a_uv=round(rs.band_rms(f, n) * 1e6, 4), unw_uv=round(rs.band_rms(f, n, False) * 1e6, 4),
                    d1k_nv=round(float(np.interp(1e3, f, n)) * 1e9, 3), budget_uv=16.8,
                    pass_=bool(rs.band_rms(f, n) * 1e6 <= 16.8))
    return f"q{q}_{name}", guarded(go)


def study_noise():
    jobs = [(q, n, a) for q in QS for n, a in (("flat", flat()), ("1k_boost", setpos([5], 1.0)),
                                              ("all_boost", setpos(range(10), 1.0)))]
    save_summary("noise", dict(pmap(noise_job, jobs)))


def margins(f, T):
    ph = np.degrees(np.unwrap(np.angle(T)))
    ph = ph - 360 * np.round(ph[0] / 360)            # start within +/-180 deg
    dB = 20 * np.log10(np.abs(T))
    lf = np.log10(f)
    out = dict(fu_hz=None, pm_deg=None, gm_db=None, gm_hz=None, unity_crossings=0, t_1khz_db=gi(f, dB, 1e3))
    cross = np.where(np.sign(dB[:-1]) * np.sign(dB[1:]) < 0)[0]
    out["unity_crossings"] = int(len(cross))
    if len(cross):
        k = cross[-1]
        t = dB[k] / (dB[k] - dB[k + 1])
        out.update(fu_hz=float(10 ** (lf[k] + t * (lf[k + 1] - lf[k]))), pm_deg=float(180 + ph[k] + t * (ph[k + 1] - ph[k])))
    below = np.where(ph <= -180)[0]
    if len(below) and below[0] > 0:
        k = below[0]
        t = (-180 - ph[k - 1]) / (ph[k] - ph[k - 1])
        out.update(gm_db=float(-(dB[k - 1] + t * (dB[k] - dB[k - 1]))), gm_hz=float(10 ** (lf[k - 1] + t * (lf[k] - lf[k - 1]))))
    return out


def loop_job(args):
    name, a, opname, cf = args
    def go():
        tags = {}
        for inj in ("v", "i"):
            tag = f"loop_{name}_cf{san(cf * 1e12)}p_{opname}_{inj}"
            run(netlist(Q0, a, f"ac dec 50 1 1e9\nwrdata {tag}.txt v(BRKNODE_oa) v(BRKNODE) i(vinj)",
                        source="VIN vs 0 DC 0", cf=cf, brk=(opname, inj)), tag)
            tags[inj] = tag
        dv, di = load(tags["v"]), load(tags["i"])
        f = dv[:, 0]
        oa = dv[:, 1] + 1j * dv[:, 2]; x = dv[:, 4] + 1j * dv[:, 5]; iv = di[:, 7] + 1j * di[:, 8]
        Tv = -oa / x
        Ti = iv / (1 - iv)
        return margins(f, (Tv * Ti - 1) / (Tv + Ti + 2))
    return f"{name}_cf{san(cf * 1e12)}p_{opname}", guarded(go)


def study_loop():
    ops = [f"XA{i}" for i in range(10)] + [f"XB{i}" for i in range(10)]
    jobs = [(n, a, op, cf) for n, a in (("flat", flat()), ("all_boost", setpos(range(10), 1.0)),
                                        ("all_cut", setpos(range(10), 0.0)))
            for op in ops for cf in LOOP_CFS]
    res = dict(pmap(loop_job, jobs))
    worst = {}
    for cf in LOOP_CFS:
        for grp in ("XA", "XB"):
            ks = [k for k in res if f"_cf{san(cf * 1e12)}p_{grp}" in k]
            ok = [(res[k]["pm_deg"], k) for k in ks if res[k].get("pm_deg") is not None]
            worst[f"cf{san(cf * 1e12)}p_{grp}"] = dict(min_pm_deg=round(min(ok)[0], 3) if ok else None,
                                                     at=min(ok)[1] if ok else None,
                                                     n_failed=sum(1 for k in ks if res[k].get("pm_deg") is None))
    save_summary("loop", dict(runs=res, worst=worst, q=Q0))


def tran_job(args):
    q, name, a = args
    def go():
        tag = f"tran_q{san(q)}_{name}"
        t0 = time.monotonic()
        run(netlist(q, a, f"tran 10u 20m 0 10u\nwrdata {tag}.txt v(out)",
                    source="VIN vs 0 PULSE(0 0.01 1m 1u 1u 100u 1)", behav=True), tag, timeout=900)
        d = load(tag)
        t, y = d[:, 0], np.abs(d[:, 1])
        env = {}
        for lo, hi in ((1.1e-3, 5e-3), (5e-3, 10e-3), (10e-3, 15e-3), (15e-3, 20e-3)):
            m = (t >= lo) & (t < hi)
            env[f"{lo * 1e3:g}-{hi * 1e3:g} ms"] = round(float(y[m].max()) * 1e3, 4)
        above = t[(y > 1e-3) & (t > 1.1e-3)]
        v = list(env.values())
        return dict(envelope_peak_mv=env, growth_last_vs_second=round(v[3] / v[1], 4) if v[1] else None,
                    last_above_1mv_ms=round(float(above.max()) * 1e3, 3) if len(above) else None,
                    clipped=bool(y.max() > 15), wall_s=round(time.monotonic() - t0, 1))
    return f"q{q}_{name}", guarded(go)


def study_tran():
    jobs = [(q, n, a) for q in QS for n, a in (("all_boost", setpos(range(10), 1.0)), ("five_boost", setpos(FIVE, 1.0)))]
    save_summary("tran_behav", dict(pmap(tran_job, jobs)))


def _opvals(log, names):
    out = {}
    for n in names:
        m = re.search(rf"^\s*v\({re.escape(n)}\)\s*=\s*([-+0-9.eE]+)", log, re.M | re.I)
        out[n] = float(m.group(1)) if m else None
    return out


def pilot_dc_job(args):
    i, a, others = args
    def go():
        pos = [others] * 10
        pos[i] = a
        tag = f"pdc_{i}_{san(a)}_{san(others)}"
        log = run(netlist(Q0, pos, f"op\nprint v(sns{i}) v(w{i}) v(out) v(s{i}) v(s{i - 1 if i else 0})",
                          source="VIN vs 0 DC 0"), tag)
        v = _opvals(log, [f"sns{i}", f"w{i}", "out"])
        return dict(sns_v=v[f"sns{i}"], wiper_v=v[f"w{i}"], out_dc_mv=None if v["out"] is None else v["out"] * 1e3)
    return (i, a, others), guarded(go)


def pilot_tran_job(args):
    name, a, src, stop = args
    def go():
        tag = f"ptr_{name}"
        t0 = time.monotonic()
        text = netlist(Q0, a, f"tran 0.5m {stop} 0 0.5m\nwrdata {tag}.txt v(sns0) v(sns5) v(out)", source=src, behav=True)
        if name.startswith("powerup"):      # pilot reference switched on at 0.1 s (0 -> 3 V in 1 ms)
            text = text.replace(f"VREFP vref 0 DC {PILOT_VREF}", f"VREFP vref 0 PULSE(0 {PILOT_VREF} 0.1 1m 1m 100 200)")
        run(text, tag, timeout=1800)
        d = load(tag)
        t = d[:, 0]
        res = dict(wall_s=round(time.monotonic() - t0, 1))
        last = t > (t[-1] - 1.0)
        for k, n in ((1, "sns0"), (3, "sns5")):
            y = d[:, k]
            res[f"{n}_final_v"] = round(float(np.mean(y[last])), 5)
            res[f"{n}_ripple_pp_mv_last1s"] = round(float((y[last].max() - y[last].min()) * 1e3), 4)
        yo = d[:, 5]
        res["out_peak_abs_v"] = round(float(np.abs(yo).max()), 4)
        res["out_mean_last1s_mv"] = round(float(np.mean(yo[last]) * 1e3), 4)
        return res
    return name, guarded(go)


def study_pilot():
    """DC-pilot sensing: (1) operating point of every sense node vs its slider (others centred), independence of the
    other sliders (all at 0 / all at 1), output DC; (2) behavioural transients: bass ripple on the sense node with
    20 Hz 2.83 V peak in (band 0 full boost / 0.75; band 5 full boost), 6 s; power-up of the pilot reference
    (0 -> 3 V in 1 ms at 0.1 s, no input), 3 s."""
    if PILOT <= 0:
        raise SystemExit("set GEQ_PILOT (e.g. 0.5)")
    jobs = [(i, a, 0.5) for i in range(10) for a in (0.0, 0.25, 0.5, 0.75, 1.0)]
    jobs += [(i, 0.5, o) for i in (0, 5, 9) for o in (0.0, 1.0)]
    dc = dict(pmap(pilot_dc_job, jobs))
    lin = {}
    for i in range(10):
        pts = [(a, dc[(i, a, 0.5)].get("sns_v")) for a in (0.0, 0.25, 0.5, 0.75, 1.0)]
        if all(v is not None for _, v in pts):
            aa = np.array([p[0] for p in pts]); vv = np.array([p[1] for p in pts])
            c = np.polyfit(aa, vv, 1)
            lin[NAMES[i]] = dict(sns_v_at_a=[round(v, 5) for v in vv], span_v=round(float(vv[-1] - vv[0]), 5),
                                 max_nonlin_pct_of_span=round(float(np.max(np.abs(vv - np.polyval(c, aa))) / abs(vv[-1] - vv[0]) * 100), 4),
                                 out_dc_mv_at_a=[None if dc[(i, a, 0.5)].get("out_dc_mv") is None else round(dc[(i, a, 0.5)]["out_dc_mv"], 4)
                                                 for a in (0.0, 0.25, 0.5, 0.75, 1.0)])
    indep = {f"{NAMES[i]}_others{o}": dict(sns_v=dc[(i, 0.5, o)].get("sns_v"),
                                          shift_mv_vs_centred=None if dc[(i, 0.5, o)].get("sns_v") is None or dc[(i, 0.5, 0.5)].get("sns_v") is None
                                          else round((dc[(i, 0.5, o)]["sns_v"] - dc[(i, 0.5, 0.5)]["sns_v"]) * 1e3, 4))
             for i in (0, 5, 9) for o in (0.0, 1.0)}
    tr_jobs = [("bass20_band0_full", setpos([0], 1.0), "VIN vs 0 SIN(0 2.83 20)", "6"),
               ("bass20_band0_075", setpos([0], 0.75), "VIN vs 0 SIN(0 2.83 20)", "6"),
               ("bass20_band5_full", setpos([5], 1.0), "VIN vs 0 SIN(0 2.83 20)", "6"),
               ("powerup_flat", flat(), "VIN vs 0 DC 0", "3")]
    tr = dict(pmap(pilot_tran_job, tr_jobs))
    save_summary("pilot", dict(pilot_v=PILOT, cw_f=PILOT_CW, linearity=lin, independence=indep, transients=tr,
                               dc_raw={f"{NAMES[k[0]]}_a{k[1]}_o{k[2]}": v for k, v in dc.items()}))


def headroom_job(args):
    name, a = args
    def go():
        tag = f"hr_{name}"
        nodes = [f"s{i}" for i in range(10)] + [f"b{i}" for i in range(10)] + ["out"]
        run(netlist(Q0, a, f"ac dec 50 10 50k\nwrdata {tag}.txt " + " ".join(f"v({n})" for n in nodes)), tag)
        d = load(tag)
        f = d[:, 0]
        m = (f >= 20) & (f <= 2e4)
        pk = {n: float(np.max(np.abs(d[m, 3 * k + 1] + 1j * d[m, 3 * k + 2]))) * 2.83 for k, n in enumerate(nodes)}
        # pilot DC on the stage outputs (|0.5 V| on s0 ... s8 when the pilot is on), none on b (band-pass blocks DC)
        dc = {n: (PILOT if (PILOT > 0 and n.startswith("s") and n != "s9") else 0.0) for n in nodes}
        lim = {n: (16.4 if n.startswith("s") or n == "out" else 16.65) for n in nodes}   # OPA1612 / OPA1642 swing
        marg = {n: 20 * np.log10(lim[n] / (pk[n] + dc[n])) for n in nodes}
        k = min(marg, key=marg.get)
        return dict(worst_node=k, worst_peak_v=round(pk[k] + dc[k], 4), min_margin_db=round(marg[k], 3),
                    out_peak_v=round(pk["out"], 4), pass_2p5db=bool(marg[k] >= 2.5))
    return name, guarded(go)


def study_headroom():
    """Node-level headroom (HW-GAIN-001 graphic-EQ clause): 2.83 V peak in, every summing-amp output s_i and band-pass
    output b_i, 20 Hz-20 kHz, plus the pilot DC; settings with a running total <= +12 dB: each band alone at full
    boost, adjacent pairs at the +6 dB position, all ten at the +3 dB position (positions from the sym study of the
    1 kHz band), and (outside the clause, for reference) all ten at full boost."""
    S = load_summary().get("sym", {}).get(f"q{Q0}", {}).get("1k", {})
    p6 = S.get("6", {}).get("pos", 0.8438)
    p3 = S.get("3", {}).get("pos", 0.6992)
    jobs = [(f"band{NAMES[i]}_full", setpos([i], 1.0)) for i in range(10)]
    jobs += [(f"pair{NAMES[i]}+{NAMES[i + 1]}_p6", setpos([i, i + 1], p6)) for i in range(9)]
    jobs += [("all_p3", setpos(range(10), p3)), ("all_full_outside_clause", setpos(range(10), 1.0))]
    res = dict(pmap(headroom_job, jobs))
    worst = min((v for k, v in res.items() if "outside" not in k and "min_margin_db" in v), key=lambda v: v["min_margin_db"], default=None)
    save_summary("headroom", dict(cases=res, worst_inside_clause=worst, pos_p6=p6, pos_p3=p3, pilot_v=PILOT))


STUDIES = dict(flat=study_flat, single=study_single, sym=study_sym, interp=study_interp, big=study_big,
               zin=study_zin, noise=study_noise, loop=study_loop, tran=study_tran, pilot=study_pilot, headroom=study_headroom)

if __name__ == "__main__":
    with open(os.path.join(fe.OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    for st in (sys.argv[1:] or list(STUDIES)):
        t0 = time.monotonic()
        STUDIES[st]()
        print(f"[{st}] done in {time.monotonic() - t0:.0f} s", flush=True)
