"""10-band graphic EQ, summing structures S1 / S2 and band-filter Q (study geq_c, provisional values).

Structures (one channel, +/-17 V, all op-amps the OPA1612 model, out/stages/geq_c):
  S2 "reciprocal"     : slider endA = in, endB = vo, RB = 13.333k   (12 op-amps)
  S1 "feed-forward"   : slider endA = in, endB = xi (= -in), RB = 3.333k (13 op-amps)
  S3 "centre-referenced reciprocal": as S2, plus X3 making xm = -(in + vo)/2; each band input is
                        R1a = 2 R1 from the wiper and R1b = 2 R1 + 5.5k from xm (5.5k = the slider's own
                        source resistance at the centre, so a centred band is balanced) (band sees (w - (in+vo)/2)/2),
                        RB = 4.1667k (13 op-amps). Run with GEQ_STRUCTS=S3 GEQ_TAG=geq_s3 (own out/plots folder).
Environment: GEQ_STRUCTS (default "S2,S1"), GEQ_TAG (default "geq_c"). S2 and S3 get the Q sweep, S1 Q 1.41 only.
  GEQ_OPM=BEHAV      every op-amp becomes the behavioural OPAMP (models/behavioural.lib) with the OPA1612's
                     datasheet Aol 130 dB and GBW 40 MHz (single pole: shows audio-band instability, not HF ringing)
  GEQ_TRAN_STOP / GEQ_TRAN_TMAX  transient length and maximum step (default 50m / 2u)
  GEQ_TRAN_KEY       summary key of the transient study (default "tran")
  GEQ_TRAN_TIMEOUT   seconds per transient run (default 900); GEQ_TRAN_NORETRY=1 runs each transient once
                     (no operating-point fallbacks) and records a run that times out or fails as "did not finish"
Each band: MFB band-pass, R1 = 22k, R3 = 44k, C = 2Q/(2 pi f0 R3), R2 = R1/(2Q^2-1), gain 1 at f0.

Studies (python run_geq_c.py <study>):
  band    one band alone (AC): peak frequency and gain
  check   flat response and single bands at both slider ends (31.5 Hz, 1 kHz, 16 kHz)
  sym     slider positions for +/-12, +/-6, +/-3 dB at f0 (bisection), symmetry, half-setting bandwidth
  interp  adjacent pairs at full boost/cut (every Q) and +/-6 dB (Q 1.41); all-ten and five-band boost/cut
  stab    AC maximum gain of the all-boost cases
  tran    transient 10 mV / 100 us pulse, 50 ms, boost cases
  zin     input impedance (S2, Q 1.41)
  noise   output noise (S2, Q 1.41), with and without the band outputs
  plots   the four figures

Results: out/stages/geq_c/summary.json; raw curves in out/stages/geq_c/curves_<study>.npz.
"""
import json, os, re, subprocess, sys
import numpy as np
from multiprocessing import Pool

import frontend as fe
import run_stages as rs

PLOTD = rs.use(os.environ.get("GEQ_TAG", "geq_c"))   # sets fe.OUT = out/stages/<tag>, returns plots/stages/<tag>
SUMMARY = os.path.join(fe.OUT, "summary.json")
RETRY_FILE = os.path.join(fe.OUT, "retries.txt")

OPM = fe.cfg()["op_s2"]              # "OPA161x" (TI OPA1612 model)
BEHAV = os.environ.get("GEQ_OPM", "") == "BEHAV"
if BEHAV:
    OPM = "OPB"
OPB_SUB = (".subckt OPB inp inn vp vn out\nX1 inp inn out OPAMP PARAMS: aol=3.16e6 gbw=40e6\n.ends OPB")
TRAN_STOP = os.environ.get("GEQ_TRAN_STOP", "50m")
TRAN_TMAX = os.environ.get("GEQ_TRAN_TMAX", "2u")
TRAN_KEY = os.environ.get("GEQ_TRAN_KEY", "tran")
TRAN_TIMEOUT = int(os.environ.get("GEQ_TRAN_TIMEOUT", "900"))
TRAN_NORETRY = os.environ.get("GEQ_TRAN_NORETRY", "") == "1"
F0 = [31.5, 63, 125, 250, 500, 1e3, 2e3, 4e3, 8e3, 16e3]
NAMES = ["31.5", "63", "125", "250", "500", "1k", "2k", "4k", "8k", "16k"]
QS = [1.2, 1.3, 1.41, 1.5, 1.6, 1.8]
Q0 = 1.41
R1, R3 = 22e3, 44e3
RB = {"S2": 13.333e3, "S1": 3.333e3, "S3": 4.1667e3}
STRUCTS = os.environ.get("GEQ_STRUCTS", "S2,S1").split(",")
ZN = "S3" if "S3" in STRUCTS else "S2"   # structure used by the zin and noise studies


def qs_for(struct):
    return QS if struct in ("S2", "S3") else [Q0]
SENS = [0, 5, 9]                     # bands of study 2 (31.5 Hz, 1 kHz, 16 kHz)
PAIR_BANDS = [0, 1, 5, 6, 8, 9]      # bands needed by the interpolation pairs
PAIRS = [(0, 1), (5, 6), (8, 9)]     # (31.5, 63), (1k, 2k), (8k, 16k)
FIVE = [3, 4, 5, 6, 7]               # 250 Hz - 4 kHz
TARGETS = [12, 6, 3, -3, -6, -12]
TOL_DB = 0.05
SINGLE_BANDS = sorted(set(PAIR_BANDS))


def san(s):
    return str(s).replace(".", "p").replace("-", "m").replace("+", "_")


def r(v):
    return f"{max(v, 1e-3):.6g}"


# ----------------------------------------------------------------------------------------- netlists
def band_lines(i, q, rb, split=False):
    f0 = F0[i]
    C = 2 * q / (2 * np.pi * f0 * R3)
    R2 = R1 / (2 * q * q - 1)
    inp = ([f"R1_{i} w{i} m{i} {2 * R1:.6g}", f"R1b_{i} xm m{i} {2 * R1 + 22e3 / 4:.6g}"] if split
           else [f"R1_{i} w{i} m{i} {R1:.6g}"])
    L = inp + [f"R2_{i} m{i} 0 {R2:.6g}",
         f"C1_{i} m{i} b{i} {C:.6g}", f"C2_{i} m{i} n{i} {C:.6g}", f"R3_{i} b{i} n{i} {R3:.6g}",
         f"XB{i} 0 n{i} vp vn b{i} {OPM}"]
    if rb is not None:
        L.append(f"RB{i} b{i} sj {rb:.6g}")
    return L


def netlist(struct, q, a, analysis, rb_on=True, source="VIN vs 0 DC 0 AC 1"):
    """Whole channel. struct 'S1'/'S2'; a: 10 slider positions (0 = endA end, 1 = endB end)."""
    endB = "xi" if struct == "S1" else "vo"
    L = [f"* geq_c {struct} Q={q} a={[round(x, 4) for x in a]}",
         f".include {fe.MODELS}/all.lib"] + ([OPB_SUB] if BEHAV else []) + [
         ".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
         "VP vp 0 17", "VN vn 0 -17", source, "RS vs in 1m",
         "RIN in sj 10k", "RF vo sj 10k", f"X0 0 sj vp vn vo {OPM}",
         "RI1 vo sj1 10k", "RF1 out sj1 10k", f"X1 0 sj1 vp vn out {OPM}",
         "RL out 0 3.98k", "CL out 0 100p"]
    if struct == "S1":
        L += ["RI2 in sj2 10k", "RF2 xi sj2 10k", f"X2 0 sj2 vp vn xi {OPM}"]
    if struct == "S3":
        L += ["RM1 in sjm 20k", "RM2 vo sjm 20k", "RFM xm sjm 10k", f"X3 0 sjm vp vn xm {OPM}"]
    for i in range(10):
        L += [f"RPA{i} in w{i} {r(22e3 * a[i])}", f"RPB{i} w{i} {endB} {r(22e3 * (1 - a[i]))}"]
        L += band_lines(i, q, RB[struct] if rb_on else None, split=(struct == "S3"))
    return "\n".join(L + [".control", analysis, ".endc", ".end"])


def flat():
    return [0.5] * 10


def boost(idx=range(10)):
    a = [0.5] * 10
    for i in idx:
        a[i] = 1.0
    return a


def cut(idx=range(10)):
    a = [0.5] * 10
    for i in idx:
        a[i] = 0.0
    return a


def one(i, v):
    a = [0.5] * 10
    a[i] = v
    return a


# ----------------------------------------------------------------------------------------- ngspice runner
def sim(text, tag, timeout=45):
    path = os.path.join(fe.OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    res = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=fe.OUT, timeout=timeout)
    log = res.stdout + res.stderr
    with open(os.path.join(fe.OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/stages/geq_c/{tag}.log")


def run(text, tag, timeout=45):
    """Fallbacks as run_stages.run_robust (nodeset, 1 TOhm, 1 GOhm). The .spiceinit is written once in main,
    not here (parallel runs would race on it). Retries are appended to retries.txt (workers cannot share lists)."""
    tries = [("default", text),
             ("nodeset", text.replace("\n.control", "\n.nodeset all=0\n.control", 1)),
             ("rshunt", text.replace(".options reltol=1e-5", ".options rshunt=1e12 reltol=1e-5", 1)),
             ("rshunt1g", text.replace(".options reltol=1e-5", ".options rshunt=1e9 reltol=1e-5", 1))]
    for k, (name, t) in enumerate(tries):
        try:
            sim(t, tag, timeout)
            if k:
                with open(RETRY_FILE, "a") as f:
                    f.write(f"{tag} {name}\n")
            return
        except (RuntimeError, subprocess.TimeoutExpired):
            if k == len(tries) - 1:
                raise


def ac_curve(struct, q, a, tag, node="out", rb_on=True):
    run(netlist(struct, q, a, f"ac dec 100 10 200k\nwrdata {tag}.txt v({node})", rb_on=rb_on), tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    return d[:, 0], d[:, 1] + 1j * d[:, 2]


def gain_at(struct, q, a, f0, tag):
    run(netlist(struct, q, a, f"ac lin 1 {f0} {f0}\nwrdata {tag}.txt v(out)"), tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    return complex(d[1], d[2])


def db(z):
    return 20 * np.log10(np.abs(z))


def interp_db(f, g, fq):
    return float(np.interp(np.log10(fq), np.log10(f), g))


def extremum(f, g, f0, sign):
    """Peak (sign +1) or notch (sign -1) in f0/2 .. 2 f0, refined by a parabola in log f. edge = at window border."""
    idx = np.where((f >= f0 / 2) & (f <= 2 * f0))[0]
    k = int(np.argmax(sign * g[idx]))
    kk = idx[k]
    edge = k in (0, len(idx) - 1)
    if 0 < kk < len(f) - 1:
        x = np.log10(f[kk - 1:kk + 2]); y = g[kk - 1:kk + 2]
        c = np.polyfit(x - x[1], y, 2)
        xv = -c[1] / (2 * c[0])
        fp = 10 ** (x[1] + xv)
    else:
        fp = f[kk]
    return float(fp), float(g[kk]), bool(edge)


def halfwidth_oct(f, g, sign, thr):
    """Width in octaves of the region around the extremum where sign*g >= thr (None if it reaches the sweep edge)."""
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
    return float(np.log2(f2 / f1))


def load_summary():
    return json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}


def save_summary(key, value):
    S = load_summary()
    S[key] = value
    if os.path.exists(RETRY_FILE):
        S["retries"] = sorted(set(open(RETRY_FILE).read().split("\n")) - {""})
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)


def save_curves(study, curves):
    np.savez(os.path.join(fe.OUT, f"curves_{study}.npz"), **curves)


def pmap(fn, jobs, n=8):
    with Pool(min(n, len(jobs))) as p:
        return list(p.imap(fn, jobs))


# ================================================================================ study: band
def band_job(args):
    i, q = args
    f0 = F0[i]
    C = 2 * q / (2 * np.pi * f0 * R3)
    R2 = R1 / (2 * q * q - 1)
    tag = f"band_{NAMES[i]}_{san(q)}"
    text = "\n".join([f"* MFB band {NAMES[i]} Q={q}", f".include {fe.MODELS}/all.lib",
                      ".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
                      "VP vp 0 17", "VN vn 0 -17", "VIN w 0 DC 0 AC 1",
                      f"R1 w m {R1:.6g}", f"R2 m 0 {R2:.6g}", f"C1 m b {C:.6g}", f"C2 m n {C:.6g}",
                      f"R3 b n {R3:.6g}", f"XB 0 n vp vn b {OPM}",
                      ".control", f"ac dec 200 {f0 / 100} {f0 * 100}", f"wrdata {tag}.txt v(b)", ".endc", ".end"])
    run(text, tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    f = d[:, 0]; g = db(d[:, 1] + 1j * d[:, 2])
    fp, gp, edge = extremum(f, g, f0, +1)
    return dict(band=NAMES[i], q=q, peak_hz=fp, peak_db=gp, err_pct=(fp / f0 - 1) * 100,
                gain_f0_db=interp_db(f, g, f0), edge=edge)


def study_band():
    jobs = [(i, Q0) for i in range(10)] + [(5, q) for q in QS if q != Q0]
    res = pmap(band_job, jobs)
    ok = all(abs(x["err_pct"]) <= 1.0 and abs(x["gain_f0_db"]) <= 0.1 and not x["edge"] for x in res)
    for x in res:
        print(f"  {x['band']:>5} Q={x['q']}: peak {x['peak_hz']:.2f} Hz ({x['err_pct']:+.3f} %), "
              f"gain at f0 {x['gain_f0_db']:+.4f} dB, peak {x['peak_db']:+.4f} dB")
    print("band check (peak within 1 %, |gain| within 0.1 dB):", "PASS" if ok else "FAIL")
    save_summary("band", dict(all_pass=ok, rows=res))


# ================================================================================ study: check
def check_job(args):
    struct, i, v = args
    a = flat() if i is None else one(i, v)
    tag = f"chk_{struct}_{'flat' if i is None else NAMES[i]}_{san(v)}"
    f, z = ac_curve(struct, Q0, a, tag)
    g = db(z)
    out = dict(struct=struct, band=None if i is None else NAMES[i], v=v, f=f, g=g)
    if i is None:
        band = (f >= 20) & (f <= 2e4)
        out["max_dev_db"] = float(np.max(np.abs(g[band])))
    else:
        fp, gp, edge = extremum(f, g, F0[i], +1 if v == 1.0 else -1)
        out.update(gain_f0_db=interp_db(f, g, F0[i]), extr_hz=fp, extr_db=gp, err_pct=(fp / F0[i] - 1) * 100, edge=edge)
    return out


def study_check():
    jobs = []
    for s in STRUCTS:
        jobs.append((s, None, 0.5))
        for i in (0, 5, 9):
            jobs += [(s, i, 1.0), (s, i, 0.0)]
    res = pmap(check_job, jobs)
    summ, curves = {}, {}
    for x in res:
        if x["band"] is None:
            key = f"{x['struct']}_Q{Q0}_flat"
            summ[key] = dict(max_dev_db_20_20k=round(x["max_dev_db"], 4), limit_db=0.5, pass_=x["max_dev_db"] <= 0.5)
        else:
            key = f"{x['struct']}_Q{Q0}_{x['band']}_{'full_boost_a1' if x['v'] == 1.0 else 'full_cut_a0'}"
            summ[key] = dict(gain_f0_db=round(x["gain_f0_db"], 3), extremum_hz=round(x["extr_hz"], 3),
                             nominal_hz=F0[NAMES.index(x["band"])], err_pct=round(x["err_pct"], 3),
                             limit_pct=5.0, pass_=abs(x["err_pct"]) <= 5.0 and not x["edge"], edge_flag=x["edge"])
        curves[san(key)] = np.vstack([x["f"], x["g"]])
    for k, v in summ.items():
        print(k, v)
    save_summary("check", summ)
    save_curves("check", curves)


# ================================================================================ study: sym
def bracket(struct, T):
    if T > 0:
        return 0.5, 1.0
    return (0.0, 0.5) if struct in ("S2", "S3") else (1 / 3 + 1e-4, 0.5)


def bisect_job(args):
    struct, i = args
    out = {}
    for T in TARGETS:
        lo, hi = bracket(struct, T)

        def gdb(a, tag):
            return 20 * np.log10(abs(gain_at(struct, Q0, one(i, a), F0[i], tag))) - T

        base = f"bis_{struct}_{NAMES[i]}_{san(T)}"
        flo = gdb(lo, base + "_lo")
        fhi = gdb(hi, base + "_hi")
        if abs(flo) <= TOL_DB:
            pos, reached, end = lo, flo + T, "lo"
        elif abs(fhi) <= TOL_DB:
            pos, reached, end = hi, fhi + T, "hi"
        elif np.sign(flo) == np.sign(fhi):
            # target not reachable inside the slider range: the end nearest to it, value reached reported
            if abs(flo) < abs(fhi):
                pos, reached, end = lo, flo + T, "lo (target not reached)"
            else:
                pos, reached, end = hi, fhi + T, "hi (target not reached)"
        else:
            fm = None
            for it in range(40):
                mid = 0.5 * (lo + hi)
                fm = gdb(mid, f"{base}_m{it}")
                if abs(fm) <= TOL_DB:
                    break
                if np.sign(fm) == np.sign(flo):
                    lo, flo = mid, fm
                else:
                    hi, fhi = mid, fm
            pos, reached, end = mid, fm + T, None
        out[str(T)] = dict(pos=round(float(pos), 5), reached_db=round(float(reached), 3), end=end)
    return struct, i, out


def curve_job(args):
    s, i, T, p = args
    tag = f"sym_{s}_{NAMES[i]}_{san(T)}"
    f, z = ac_curve(s, Q0, one(i, p), tag)
    return s, i, T, f, db(z)


def study_sym():
    jobs = [(s, i) for s in STRUCTS for i in PAIR_BANDS]
    res = pmap(bisect_job, jobs)
    positions = {}
    for s, i, out in res:
        positions[f"{s}_{NAMES[i]}"] = out
    save_summary("sym_positions", positions)
    # full curves at the found positions for the study-2 bands (symmetry, half-setting bandwidth)
    cases = [(s, i, T, positions[f"{s}_{NAMES[i]}"][str(T)]["pos"]) for s in STRUCTS for i in SENS for T in TARGETS]
    cases = [c for c in cases if c[3] is not None]
    raw = pmap(curve_job, cases)
    curves, summ = {}, {}
    for s in STRUCTS:
        for i in SENS:
            key = f"{s}_{NAMES[i]}"
            G = {}
            for (sc, ic, T, f, g) in raw:
                if sc == s and ic == i:
                    G[T] = (f, g)
                    curves[san(f"{key}_{T}")] = np.vstack([f, g])
            sym, half = {}, {}
            for N in (12, 6, 3):
                if N in G and -N in G:
                    f, gb = G[N]; _, gc = G[-N]
                    band = (f >= 20) & (f <= 2e4)
                    err = np.abs(gb + gc)[band]
                    sym[str(N)] = dict(sym_err_db=round(float(err.max()), 4),
                                       at_hz=round(float(f[band][int(np.argmax(err))]), 2))
            for T in TARGETS:
                if T in G:
                    f, g = G[T]
                    sign = 1 if T > 0 else -1
                    half[str(T)] = dict(halfwidth_oct=(None if (w := halfwidth_oct(f, g, sign, abs(T) / 2)) is None
                                                       else round(w, 4)),
                                        reached_db=round(float(sign * np.max(sign * g)), 3))
            var = {}
            for side, nm in ((1, "boost"), (-1, "cut")):
                w3 = half.get(str(side * 3), {}).get("halfwidth_oct")
                w12 = half.get(str(side * 12), {}).get("halfwidth_oct")
                var[f"{nm}_3dB_vs_12dB_pct"] = None if (w3 is None or w12 is None) else round((w3 / w12 - 1) * 100, 2)
            summ[key] = dict(positions={str(T): positions[key][str(T)] for T in TARGETS},
                             symmetry_err_db=sym, half_setting=half, bw_variation=var)
    for k, v in summ.items():
        print(k)
        for N, pp in v["symmetry_err_db"].items():
            print(f"  +/-{N} dB: symmetry error {pp['sym_err_db']} dB (at {pp['at_hz']} Hz)")
        print("  half-setting widths (oct):", {T: x["halfwidth_oct"] for T, x in v["half_setting"].items()})
        print("  bandwidth variation 3 vs 12 dB (%):", v["bw_variation"])
    for k, v in positions.items():
        print(k, {T: (x["pos"], x["reached_db"]) for T, x in v.items()})
    save_summary("sym", summ)
    save_curves("sym", curves)


# ================================================================================ study: interp (decision 5b)
def pair_job(args):
    struct, q, pair, setting = args
    if setting in ("boost", "cut"):
        a = boost(pair) if setting == "boost" else cut(pair)
    else:
        posd = load_summary()["sym_positions"]
        T = "6" if setting == "p6" else "-6"
        a = [0.5] * 10
        for i in pair:
            a[i] = posd[f"{struct}_{NAMES[i]}"][T]["pos"]
    tag = f"pair_{struct}_{san(q)}_{NAMES[pair[0]]}_{NAMES[pair[1]]}_{setting}"
    f, z = ac_curve(struct, q, a, tag)
    g = db(z)
    c1, c2 = F0[pair[0]], F0[pair[1]]
    m = (f >= c1) & (f <= c2)
    return dict(struct=struct, q=q, pair=(NAMES[pair[0]], NAMES[pair[1]]), setting=setting,
                g1=round(interp_db(f, g, c1), 3), g2=round(interp_db(f, g, c2), 3),
                between_max=round(float(g[m].max()), 3), between_min=round(float(g[m].min()), 3),
                pos=[round(a[p], 5) for p in pair], f=f, g=g)


def single_job(args):
    struct, q, i, setting = args
    tag = f"single_{struct}_{san(q)}_{NAMES[i]}_{setting}"
    f, z = ac_curve(struct, q, one(i, 1.0 if setting == "boost" else 0.0), tag)
    g = db(z)
    return dict(struct=struct, q=q, band=NAMES[i], setting=setting, gain_f0_db=round(interp_db(f, g, F0[i]), 3),
                f=f, g=g)


def big_job(args):
    struct, q, name, a = args
    tag = f"big_{struct}_{san(q)}_{name}"
    f, z = ac_curve(struct, q, a, tag)
    g = db(z)
    band = (f >= 20) & (f <= 2e4)
    k = int(np.argmax(g))
    return dict(struct=struct, q=q, case=name, max_20_20k=round(float(g[band].max()), 3),
                min_20_20k=round(float(g[band].min()), 3), max_10_200k=round(float(g[k]), 3),
                max_at_hz=round(float(f[k]), 2)), f, g


def study_interp():
    pjobs = []
    for s in STRUCTS:
        for q in qs_for(s):
            for pr in PAIRS:
                pjobs += [(s, q, pr, st) for st in (("boost", "cut", "p6", "m6") if q == Q0 else ("boost", "cut"))]
    pres = pmap(pair_job, pjobs)
    sjobs = [(s, q, i, st) for s in STRUCTS for q in qs_for(s) for i in SINGLE_BANDS for st in ("boost", "cut")]
    sres = pmap(single_job, sjobs)
    single = {f"{x['struct']}_Q{x['q']}_{x['band']}_{x['setting']}": x["gain_f0_db"] for x in sres}
    bjobs = [(s, q, name, a) for s in STRUCTS for q in qs_for(s)
             for name, a in (("all_ten_boost", boost()), ("all_ten_cut", cut()), ("five_boost_250Hz_4kHz", boost(FIVE)))]
    bres = pmap(big_job, bjobs)

    summ, curves = {}, {}
    for x in pres:
        key = f"{x['struct']}_Q{x['q']}_{x['pair'][0]}+{x['pair'][1]}_{x['setting']}"
        d = {k: v for k, v in x.items() if k not in ("f", "g", "struct", "q", "pair", "setting")}
        if x["setting"] in ("boost", "cut"):
            d["single_band_gain_at_centres_db"] = {
                x["pair"][0]: single.get(f"{x['struct']}_Q{x['q']}_{x['pair'][0]}_{x['setting']}"),
                x["pair"][1]: single.get(f"{x['struct']}_Q{x['q']}_{x['pair'][1]}_{x['setting']}")}
        summ[key] = d
        curves[san(key)] = np.vstack([x["f"], x["g"]])
    summ["single_bands_at_centres_db"] = single
    for x in sres:
        curves[san(f"single_{x['struct']}_Q{x['q']}_{x['band']}_{x['setting']}")] = np.vstack([x["f"], x["g"]])
    for d, f, g in bres:
        summ[f"{d['struct']}_Q{d['q']}_{d['case']}"] = {k: v for k, v in d.items() if k not in ("struct", "q", "case")}
        curves[san(f"big_{d['struct']}_{d['q']}_{d['case']}")] = np.vstack([f, g])
    for k, v in summ.items():
        print(k, v)
    save_summary("interp", summ)
    save_curves("interp", curves)


# ================================================================================ study: stab (AC)
def stab_job(args):
    s, q, name, a = args
    f, z = ac_curve(s, q, a, f"stab_{s}_{san(q)}_{name}")
    g = db(z)
    k = int(np.argmax(g))
    return f"{s}_Q{q}_{name}", dict(max_db=round(float(g[k]), 3), max_at_hz=round(float(f[k]), 2),
                                   at_sweep_edge=bool(k in (0, len(f) - 1)))


def study_stab():
    jobs = []
    jobs += [(s, q, name, a) for s in STRUCTS for q in qs_for(s)
             for name, a in (("all_ten_boost", boost()), ("five_boost_250Hz_4kHz", boost(FIVE)))]
    res = dict(pmap(stab_job, jobs))
    for k, v in res.items():
        print(k, v)
    save_summary("stab_ac", res)


# ================================================================================ study: tran
def tran_job(args):
    s, q, name, a = args
    tag = f"tran_{s}_{san(q)}_{name}"
    an = f"tran 1u {TRAN_STOP} 0 {TRAN_TMAX}\nwrdata {tag}.txt v(out)"
    text = netlist(s, q, a, an, source="VIN vs 0 PULSE(0 10m 1m 1u 1u 100u 1)")
    if TRAN_NORETRY:
        import time
        t0 = time.monotonic()
        try:
            sim(text, tag, TRAN_TIMEOUT)
        except subprocess.TimeoutExpired:
            return f"{s}_Q{q}_{name}", dict(did_not_finish=f"timeout after {TRAN_TIMEOUT} s"), (np.zeros(1), np.zeros(1))
        except RuntimeError as e:
            return f"{s}_Q{q}_{name}", dict(did_not_finish=f"ngspice error: {e}"), (np.zeros(1), np.zeros(1))
        wall = round(time.monotonic() - t0, 1)
    else:
        run(text, tag, timeout=TRAN_TIMEOUT)
        wall = None
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    t, v = d[:, 0], d[:, 1] * 1e3                      # mV
    env = {}
    t_end = float(t[-1]) * 1e3
    for lo_, hi_ in ((1.1, 5), (5, 10), (10, 20), (20, 30), (30, 40), (40, 50)):
        m = (t >= lo_ * 1e-3) & (t < hi_ * 1e-3)
        if m.any():
            env[f"{lo_:g}-{hi_:g} ms"] = round(float(np.max(np.abs(v[m]))), 4)
    post = t >= 1.1e-3
    above = np.where(post & (np.abs(v) >= 1.0))[0]
    last_ms = float(t[above[-1]] * 1e3) if len(above) else 1.1
    decays = bool(last_ms < t_end - 0.5)
    # growth: peak of the last quarter of the record over the peak of its second quarter (> 1: growing, unstable)
    q1, q2 = 1.1 + (t_end - 1.1) / 4, 1.1 + (t_end - 1.1) / 2
    mq2 = (t >= q1 * 1e-3) & (t < q2 * 1e-3)
    mq4 = t >= (t_end - (t_end - 1.1) / 4) * 1e-3
    growth = float(np.max(np.abs(v[mq4])) / max(np.max(np.abs(v[mq2])), 1e-12))
    m = (t >= 1.1e-3) & (t < 6e-3)
    tt = np.arange(t[m][0], t[m][-1], 2e-6)
    vv = np.interp(tt, t[m], v[m]); vv = vv - vv.mean()
    X = np.abs(np.fft.rfft(vv * np.hanning(len(vv))))
    fr = np.fft.rfftfreq(len(vv), 2e-6)
    sel = (fr > 10) & (fr < 1e5)
    dom = float(fr[sel][int(np.argmax(X[sel]))])
    zc = int(np.sum(np.diff(np.sign(v[m])) != 0))
    return f"{s}_Q{q}_{name}", dict(envelope_peak_mv=env, last_above_1mv_ms=round(last_ms, 3),
                                    decays_below_1mv_within_50ms=decays, record_ms=round(t_end, 2),
                                    growth_last_vs_second_quarter=round(growth, 4),
                                    dominant_hz_1p1_to_6ms=round(dom, 1), zero_crossings_1p1_to_6ms=zc,
                                    wall_s=wall), (t, v)


def tran_jobs():
    jobs = []
    jobs += [(s, q, name, a) for s in STRUCTS for q in qs_for(s)
             for name, a in (("all_ten_boost", boost()), ("five_boost_250Hz_4kHz", boost(FIVE)))]
    return jobs


def study_tran(indices=None):
    """Transients are slow (about 10 min each): run a batch with indices (argv), results merged into summary."""
    jobs = tran_jobs()
    sel = [jobs[k] for k in indices] if indices else jobs
    res = pmap(tran_job, sel, n=min(8, len(sel)))
    summ = load_summary().get(TRAN_KEY, {})
    curves = {}
    for key, d, (t, v) in res:
        summ[key] = d
        curves[san(key)] = np.vstack([t, v])
    for k, v in summ.items():
        print(k, v)
    save_summary(TRAN_KEY, summ)
    save_curves(f"{TRAN_KEY}_{'_'.join(map(str, indices)) if indices else 'all'}", curves)


# ================================================================================ study: zin
def zin_job(args):
    name, a = args
    tag = f"zin_{name}"
    run(netlist(ZN, Q0, a, f"ac dec 100 20 20k\nwrdata {tag}.txt v(in) i(VIN)"), tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    f = d[:, 0]
    vin = d[:, 1] + 1j * d[:, 2]
    # wrdata of two vectors: freq, v(in) re, im, freq, i(VIN) re, im (each vector carries its own scale column)
    iin = d[:, 4] + 1j * d[:, 5]          # current of VIN = current through RS (the only path from vs)
    z = np.abs(vin / iin)
    k = int(np.argmin(z))
    return name, dict(min_ohm_20_20k=round(float(z[k]), 1), at_hz=round(float(f[k]), 1),
                      z_1k_ohm=round(float(np.interp(np.log10(1e3), np.log10(f), z)), 1),
                      limit_ohm=600, pass_=bool(z[k] >= 600)), (f, z)


def study_zin():
    res = pmap(zin_job, [("flat", flat()), ("all_ten_boost", boost()), ("all_ten_cut", cut())])
    summ, curves = {}, {}
    for name, d, (f, z) in res:
        summ[f"{ZN}_Q{Q0}_{name}"] = d
        curves[name] = np.vstack([f, z])
    for k, v in summ.items():
        print(k, v)
    save_summary("zin", summ)
    save_curves("zin", curves)


# ================================================================================ study: noise
def noise_job(args):
    rb_on, tag = args
    an = f"noise v(out) VIN dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum"
    run(netlist(ZN, Q0, flat(), an, rb_on=rb_on), tag)
    d = np.loadtxt(os.path.join(fe.OUT, tag + ".txt"))
    f, n = d[:, 0], d[:, 1]
    return dict(a_weighted_uv=round(rs.band_rms(f, n) * 1e6, 4), unweighted_uv=round(rs.band_rms(f, n, False) * 1e6, 4),
                density_1k_nv=round(float(np.interp(1e3, f, n)) * 1e9, 3)), (f, n)


def study_noise():
    res = pmap(noise_job, [(True, "noise_with_bands"), (False, "noise_without_bands")], n=2)
    summ = {"with_band_outputs": res[0][0], "without_band_outputs_RB_removed": res[1][0]}
    for k, v in summ.items():
        print(k, v)
    save_summary("noise", summ)
    save_curves("noise", {"with_bands_f_n": np.vstack(res[0][1]), "without_bands_f_n": np.vstack(res[1][1])})


# ================================================================================ plots
def plots():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                         "font.size": 10, "axes.titlesize": 11})
    cols = plt.cm.viridis(np.linspace(0, 0.85, len(QS)))
    cs = np.load(os.path.join(fe.OUT, "curves_sym.npz"))
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, s, title in zip(axs, ("S1", "S2"), ("S1 feed-forward", "S2 reciprocal")):
        for N, col in ((12, "#1f5fa8"), (6, "#c4622d")):
            fb, gb = cs[san(f"{s}_1k_{N}")]
            fc, gc = cs[san(f"{s}_1k_{-N}")]
            ax.semilogx(fb, gb, color=col, lw=1.6, label=f"+{N} dB")
            ax.semilogx(fc, -gc, color=col, lw=1.2, ls="--", label=f"-{N} dB, mirrored")
        ax.set_xlim(20, 2e4); ax.set_ylim(-14, 14); ax.set_title(f"{title}, 1 kHz band")
        ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)"); ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout(); fig.savefig(os.path.join(PLOTD, "01_sym_1k.png")); plt.close(fig)

    ci = np.load(os.path.join(fe.OUT, "curves_interp.npz"))
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for q, col in zip(QS, cols):
        fq, gq = ci[san(f"S2_Q{q}_1k+2k_boost")]
        axs[0].semilogx(fq, gq, color=col, lw=1.4, label=f"Q {q}")
    axs[0].set_title("S2, pair 1 kHz + 2 kHz at full boost")
    for q, col in zip(QS, cols):
        fq, gq = ci[san(f"single_S2_Q{q}_1k_boost")]
        axs[1].semilogx(fq, gq, color=col, lw=1.4, label=f"Q {q}")
    axs[1].set_title("S2, single 1 kHz band at full boost")
    for ax in axs:
        ax.set_xlim(20, 2e4); ax.set_ylim(-2, 40); ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Gain (dB)"); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTD, "02_interp_pairs.png")); plt.close(fig)

    fig, ax = plt.subplots()
    for q, col in zip(QS, cols):
        fq, gq = ci[san(f"big_S2_{q}_all_ten_boost")]
        ax.semilogx(fq, gq, color=col, lw=1.4, label=f"Q {q}")
    ax.set_xlim(20, 2e4); ax.set_ylim(-2, 50)
    ax.set_title("S2, all ten sliders at full boost, every Q")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)"); ax.legend(fontsize=8, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTD, "03_allboost.png")); plt.close(fig)

    fig, ax = plt.subplots()
    cc = np.load(os.path.join(fe.OUT, "curves_check.npz"))
    for key, lab, ls, col in [(f"S2_Q{Q0}_flat", "S2 flat", "-", "#222222"),
                              (f"S1_Q{Q0}_flat", "S1 flat", ":", "#777777"),
                              (f"S2_Q{Q0}_1k_full_boost_a1", "S2 1 kHz boost", "-", "#1f5fa8"),
                              (f"S2_Q{Q0}_1k_full_cut_a0", "S2 1 kHz at a=0 end (cut)", "-", "#c4622d"),
                              (f"S1_Q{Q0}_1k_full_boost_a1", "S1 1 kHz boost", "--", "#1f5fa8"),
                              (f"S1_Q{Q0}_1k_full_cut_a0", "S1 1 kHz at a=0 end (+6 dB, inverted)", "--", "#c4622d")]:
        d = cc[san(key)]
        ax.semilogx(d[0], d[1], color=col, ls=ls, lw=1.4, label=lab)
    ax.set_xlim(20, 2e4); ax.set_ylim(-20, 20)
    ax.set_title("Flat response and single 1 kHz band at its ends (Q 1.41)")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)"); ax.legend(fontsize=8, ncol=2)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTD, "04_check.png")); plt.close(fig)
    print("plots written to", PLOTD)


if __name__ == "__main__":
    study = sys.argv[1] if len(sys.argv) > 1 else ""
    spi = os.path.join(fe.OUT, ".spiceinit")
    if study != "plots":
        with open(spi, "w") as f:
            f.write("set ngbehavior=psa\n")
    funcs = {"band": study_band, "check": study_check, "sym": study_sym, "interp": study_interp,
             "stab": study_stab, "tran": study_tran, "zin": study_zin, "noise": study_noise, "plots": plots}
    if study == "tran":
        study_tran([int(x) for x in sys.argv[2:]] or None)
    else:
        funcs[study]()
