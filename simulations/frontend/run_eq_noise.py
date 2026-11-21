"""Noise breakdown and summing-network scaling of both EQs (noise redesign for SNR 100 dB(A), user 2026-11-20).

Budget: 16.8 uV(A) at the EQ output (Calculations section 6, REQ-12 / HW-SYS-002). Simulated flat (2026-11-20):
parametric EQ 22.0 uV(A) (run_peq_c.py), graphic-EQ cascade 19.7 uV(A) at Q 1.0 (run_geq_cas.py).

Circuits: parametric EQ = run_peq_c.py netlist as now decided (TI OPA1612, behavioural OPA1642B on the SVF summers,
leak 100 MOhm, A0 CF 10 pF, re-inverter CF 22 pF + RISO 47 ohm); graphic EQ = run_geq_cas.py cascade, band-pass
Q 1.0, A0 CF 10 pF. Both flat unless stated, source 0 ohm, output v(out).

Studies (python run_eq_noise.py [breakdown] [scale]; results out/stages/eq_noise/summary.json):
  breakdown  A-weighted output noise 20 Hz-20 kHz (flat) with one group of parts made noiseless at a time:
             resistors replaced by noiseless VCCS conductances (G a b a b 1/R), op-amps of one role replaced by the
             noiseless behavioural OPN (Aol 3.16e6, GBW 40 MHz, controlled sources only). Group share =
             sqrt(total^2 - without^2). Groups: PEQ summing RIN/RF/RB, gain pot, Q network, SVF resistors,
             re-inverter resistors, source/load, op-amps A0 / A1 / A2+A3 / re-inverter; GEQ summing, slider,
             MFB resistors, source/load, op-amps A (summing) / B (band-pass); plus all resistors / all op-amps.
  scale      summing network of every stage (PEQ: RIN, RF, RB and the re-inverter RIO/RFO; GEQ: RIN, RF, RB) x s for
             s = 1, 0.47, 0.22, ratios kept; the feedback capacitors scaled as 1/s (same time constant).
             Per s and EQ: noise (flat), flat max deviation, one band +/-12 dB at 1 kHz (gain, mirror), input
             impedance min 20 Hz-20 kHz (flat and worst boost), peak op-amp output current with 2.83 V peak in and
             one band at +12 dB (1 kHz; top band at 20 kHz PEQ / 16 kHz GEQ), loop phase margin (Middlebrook)
             of summing amps (PEQ: A0 of the mid and last band, re-inverter; GEQ: A of 1 kHz band and last stage).
Env: EQN_N parallel jobs (6).
"""
import json, os, re, sys, time
import numpy as np
from multiprocessing import Pool

os.environ["PEQ_OUTDIR"] = "eq_noise"
os.environ["GEQ_CAS_TAG"] = "eq_noise"
import frontend as fe
import run_stages as rs
import run_peq_c as pc
import run_geq_cas as g

SUMMARY = os.path.join(fe.OUT, "summary.json")
NPAR = int(os.environ.get("EQN_N", "6"))
GQ = 1.0
SCALES = (1.0, 0.47, 0.22)
BASE_V = dict(pc.V)
BASE_PEQ_A0CF, BASE_REINV_CF, BASE_GEQ_A0CF = 10e-12, 22e-12, 10e-12
OPN_SUB = (".subckt OPN inp inn vp vn out\nGamp 0 n1 inp inn 1e-3\nGR1 n1 0 n1 0 {1/3.16e9}\n"
           "C1 n1 0 {1e-3/(6.283185307*40e6)}\nBout out 0 V=min(max(V(n1),-16.4),16.4)\n.ends OPN")

PEQ_GROUPS = dict(summing=(r"(RIN|RF|RB)_\d", None), gain_pot=(r"RG[AB]_\d", None),
                  q_network=(r"(RD1|RD2|RQA|RQB|RBQ|RLQ)_\d", None),
                  svf_res=(r"(R5|R4|RFA|RFB|RBF1|RI1|RL1|RFC|RFD|RBF2|RI2|RL2)_\d", None),
                  reinv_res=(r"RIO|RFO|RISO", None), source_load=(r"RS|RLOAD", None),
                  op_A0=(None, r"XA0_\d"), op_A1_svf_summer=(None, r"XA1_\d"), op_A2_A3_integrators=(None, r"XA[23]_\d"),
                  op_reinv=(None, r"XAO"))
GEQ_GROUPS = dict(summing=(r"(RIN|RF|RB)\d", None), slider=(r"RP[AB]\d", None), mfb_res=(r"R[123]_\d", None),
                  source_load=(r"RS|RL|RISO", None), op_A_summing=(None, r"XA\d"), op_B_bandpass=(None, r"XB\d"))


def all_res(groups):
    return "|".join(f"(?:{p})" for p, o in groups.values() if p)


def all_op(groups):
    return "|".join(f"(?:{o})" for p, o in groups.values() if o)


def spice_val(s):
    m = re.fullmatch(r"([-+0-9.eE]+)(meg|k|m|u|n|p|g|t)?", s.lower())
    mult = dict(meg=1e6, k=1e3, m=1e-3, u=1e-6, n=1e-9, p=1e-12, g=1e9, t=1e12)
    return float(m.group(1)) * (mult[m.group(2)] if m.group(2) else 1.0)


def silence(text, res_pat=None, op_pat=None):
    out = []
    for l in text.split("\n"):
        tok = l.split()
        if res_pat and tok and tok[0][0] in "Rr" and re.fullmatch(res_pat, tok[0]) and len(tok) >= 4:
            R = spice_val(tok[3])
            out.append(f"GQ{tok[0]} {tok[1]} {tok[2]} {tok[1]} {tok[2]} {1 / R:.9g}")
            continue
        if op_pat and tok and tok[0][0] in "Xx" and re.fullmatch(op_pat, tok[0]):
            tok[-1] = "OPN"
            l = " ".join(tok)
        out.append(l)
    t = "\n".join(out)
    if op_pat:
        t = re.sub(r"(\.include [^\n]*\n)", lambda m: m.group(1) + OPN_SUB + "\n", t, count=1)
    return t


def set_scale(s):
    for k in ("Rin", "Rf", "RB"):
        pc.V[k] = BASE_V[k] * s
    pc.A0_CF = BASE_PEQ_A0CF / s
    pc.REINV_CF = BASE_REINV_CF / s
    g.RIN, g.RF, g.RB = 10e3 * s, 10e3 * s, 13.333e3 * s
    g.A0_CF = BASE_GEQ_A0CF / s


def peq_text(s, sett, analysis, source="VIN vs 0 DC 0 AC 1"):
    set_scale(s)
    t = pc.netlist(sett, analysis, source=source)
    return re.sub(r"(?m)^(R(?:IO|FO) \S+ sjo) 10k$", lambda m: f"{m.group(1)} {10e3 * s:.6g}", t)


def geq_text(s, a, analysis, source="VIN vs 0 DC 0 AC 1", brk=None):
    set_scale(s)
    return g.netlist(GQ, a, analysis, source=source, brk=brk)


def run(eq, text, tag, timeout=300):
    if eq == "peq":
        pc.run(text, tag, timeout)
    else:
        g.run(text, tag, timeout)


def load(tag):
    return np.atleast_2d(np.loadtxt(os.path.join(fe.OUT, tag + ".txt")))


def noise_uv(eq, text, tag):
    run(eq, text, tag)
    d = load(tag)
    return float(rs.band_rms(d[:, 0], d[:, 1]) * 1e6)


NOISE_AN = "noise v(out) VIN dec 40 10 100k\nsetplot noise1\nwrdata TAG.txt onoise_spectrum"


def guarded(fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        return dict(did_not_finish=f"{type(e).__name__}: {e}")


# ------------------------------------------------------------------------------------------------ breakdown
def base_text(eq, analysis):
    return peq_text(1.0, pc.flat(), analysis) if eq == "peq" else geq_text(1.0, g.flat(), analysis)


def breakdown_job(args):
    eq, name, res_pat, op_pat = args
    def go():
        tag = f"bd_{eq}_{name}"
        t = silence(base_text(eq, NOISE_AN.replace("TAG", tag)), res_pat, op_pat)
        return noise_uv(eq, t, tag)
    return (eq, name), guarded(go)


def study_breakdown():
    jobs = []
    for eq, groups in (("peq", PEQ_GROUPS), ("geq", GEQ_GROUPS)):
        jobs.append((eq, "total", None, None))
        for n, (p, o) in groups.items():
            jobs.append((eq, n, p, o))
        jobs.append((eq, "all_resistors", all_res(groups), None))
        jobs.append((eq, "all_opamps", None, all_op(groups)))
    with Pool(NPAR) as p:
        res = dict(p.map(breakdown_job, jobs))
    out = {}
    for eq in ("peq", "geq"):
        tot = res[(eq, "total")]
        d = dict(total_uv=tot, budget_uv=16.8, groups={})
        for (e, n), v in res.items():
            if e != eq or n == "total":
                continue
            if isinstance(v, dict) or isinstance(tot, dict):
                d["groups"][n] = v
            else:
                d["groups"][n] = dict(without_uv=round(v, 4), share_uv=round(float(np.sqrt(max(tot ** 2 - v ** 2, 0))), 4),
                                      share_of_power_pct=round(float(max(tot ** 2 - v ** 2, 0) / tot ** 2 * 100), 2))
        out[eq] = d
    save("breakdown", out)


# ------------------------------------------------------------------------------------------------ scale
def add_iprobes(text):
    out, names = [], []
    for l in text.split("\n"):
        tok = l.split()
        if tok and re.fullmatch(r"X(A\d|A\d_\d|AO|B\d)", tok[0]):
            node = tok[5]
            tok[5] = node + "_io"
            out.append(" ".join(tok))
            out.append(f"VIO{tok[0]} {node}_io {node} DC 0")
            names.append(tok[0])
            continue
        out.append(l)
    return "\n".join(out), names


def peak_current(eq, s, label, sett_or_a, f):
    tag = f"cur_{eq}_s{pc.san(s)}_{label}"
    an = f"ac lin 1 {f} {f}\nwrdata {tag}.txt IPROBES"
    t = (peq_text(s, sett_or_a, an, source="VIN vs 0 DC 0 AC 2.83") if eq == "peq"
         else geq_text(s, sett_or_a, an, source="VIN vs 0 DC 0 AC 2.83"))
    t, names = add_iprobes(t)
    t = t.replace("IPROBES", " ".join(f"i(VIO{n})" for n in names))
    run(eq, t, tag)
    d = load(tag)
    cur = {n: float(abs(complex(d[0, 3 * k + 1], d[0, 3 * k + 2]))) * 1e3 for k, n in enumerate(names)}
    k = max(cur, key=cur.get)
    return dict(f_hz=f, max_ma=round(cur[k], 4), at=k)


def ac_db(eq, s, x, tag, f1=10, f2=100e3, node="out"):
    an = f"ac dec 100 {f1} {f2}\nwrdata {tag}.txt v({node}) v(in) i(vin)"
    t = peq_text(s, x, an) if eq == "peq" else geq_text(s, x, an)
    run(eq, t, tag)
    d = load(tag)
    f = d[:, 0]
    h = d[:, 1] + 1j * d[:, 2]
    zin = np.abs((d[:, 4] + 1j * d[:, 5]) / -(d[:, 7] + 1j * d[:, 8]))
    return f, 20 * np.log10(np.abs(h)), zin


def scale_ac_job(args):
    eq, s = args
    def go():
        r = {}
        tag0 = f"sc_{eq}_s{pc.san(s)}"
        r["noise_flat_uv"] = round(noise_uv(eq, (peq_text(s, pc.flat(), NOISE_AN.replace("TAG", tag0 + "_noise"))
                                                 if eq == "peq" else geq_text(s, g.flat(), NOISE_AN.replace("TAG", tag0 + "_noise"))),
                                             tag0 + "_noise"), 4)
        if eq == "peq":
            tf = pc.tf_for(2, 1000)
            flat, boost, cut = pc.flat(), pc.setting({2: dict(a=1.0, tf=tf, tq=0.5)}), pc.setting({2: dict(a=0.0, tf=tf, tq=0.5)})
            worst = [dict(a=1.0, tf=0.5, tq=0.0) for _ in pc.BANDS]
        else:
            flat, boost, cut = g.flat(), g.setpos([5], 1.0), g.setpos([5], 0.0)
            worst = g.setpos(range(10), 1.0)
        f, gfl, zfl = ac_db(eq, s, flat, tag0 + "_flat")
        m = (f >= 20) & (f <= 2e4)
        r["flat_max_dev_db"] = round(float(np.max(np.abs(gfl[m]))), 4)
        r["zin_flat_min_ohm"] = round(float(zfl[m].min()), 1)
        _, gb, _ = ac_db(eq, s, boost, tag0 + "_boost")
        _, gc, _ = ac_db(eq, s, cut, tag0 + "_cut")
        r["boost_1k_db"] = round(float(np.interp(3.0, np.log10(f), gb)), 4)
        r["cut_1k_db"] = round(float(np.interp(3.0, np.log10(f), gc)), 4)
        r["mirror_max_db"] = round(float(np.max(np.abs(gb[m] + gc[m]))), 4)
        _, _, zw = ac_db(eq, s, worst, tag0 + "_worst")
        r["zin_worst_boost_min_ohm"] = round(float(zw[m].min()), 1)
        if eq == "peq":
            r["current_1k_mid_boost"] = peak_current(eq, s, "mid1k", boost, 1000.0)
            tft = pc.tf_for(4, 2e4)
            r["current_20k_top_boost"] = peak_current(eq, s, "top20k", pc.setting({4: dict(a=1.0, tf=tft, tq=0.5)}), 2e4)
        else:
            r["current_1k_boost"] = peak_current(eq, s, "b1k", boost, 1000.0)
            r["current_16k_boost"] = peak_current(eq, s, "b16k", g.setpos([9], 1.0), 16e3)
        return r
    return (eq, s), guarded(go)


def break_text(text, xname, inj):
    out, node = [], None
    for l in text.split("\n"):
        tok = l.split()
        if tok and tok[0] == xname:
            node = tok[5]
            tok[5] = node + "_oa"
            l = " ".join(tok)
        out.append(l)
    t = "\n".join(out)
    inj_l = f"VINJ {node} {node}_oa DC 0" + (" AC 1" if inj == "v" else "")
    if inj == "i":
        inj_l += f"\nIINJ 0 {node} DC 0 AC 1"
    return t.replace("\n.control", "\n" + inj_l + "\n.control", 1).replace("BRKNODE", node)


def loop_job(args):
    eq, s, label, x, xname = args
    def go():
        tags = {}
        for inj in ("v", "i"):
            tag = f"loop_{eq}_s{pc.san(s)}_{label}_{xname}_{inj}"
            an = f"ac dec 50 1 1e9\nwrdata {tag}.txt v(BRKNODE_oa) v(BRKNODE) i(vinj)"
            if eq == "peq":
                t = break_text(peq_text(s, x, an, source="VIN vs 0 DC 0"), xname, inj)
            else:
                t = geq_text(s, x, an, source="VIN vs 0 DC 0", brk=(xname, inj))
            run(eq, t, tag)
            tags[inj] = tag
        dv, di = load(tags["v"]), load(tags["i"])
        oa = dv[:, 1] + 1j * dv[:, 2]; xx = dv[:, 4] + 1j * dv[:, 5]; iv = di[:, 7] + 1j * di[:, 8]
        Tv = -oa / xx
        Ti = iv / (1 - iv)
        mm = g.margins(dv[:, 0], (Tv * Ti - 1) / (Tv + Ti + 2))
        return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in mm.items()}
    return (eq, s, f"{label}_{xname}"), guarded(go)


def study_scale():
    ac_jobs = [(eq, s) for eq in ("peq", "geq") for s in SCALES]
    tf = pc.tf_for(2, 1000)
    lj = []
    for s in SCALES:
        lj += [("peq", s, "flat", pc.flat(), "XA0_2"), ("peq", s, "midboost", pc.setting({2: dict(a=1.0, tf=tf, tq=0.5)}), "XA0_2"),
               ("peq", s, "flat", pc.flat(), "XA0_4"), ("peq", s, "flat", pc.flat(), "XAO"),
               ("geq", s, "flat", g.flat(), "XA5"), ("geq", s, "allboost", g.setpos(range(10), 1.0), "XA5"),
               ("geq", s, "flat", g.flat(), "XA9"), ("geq", s, "allboost", g.setpos(range(10), 1.0), "XA9")]
    with Pool(NPAR) as p:
        ac = dict(p.map(scale_ac_job, ac_jobs))
        lp = dict(p.map(loop_job, lj))
    out = {}
    for (eq, s), v in ac.items():
        out.setdefault(eq, {})[f"s{s}"] = dict(v, loop={k[2]: r for k, r in lp.items() if k[0] == eq and k[1] == s})
    save("scale", out)


def save(key, value):
    S = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
    S[key] = value
    S["config"] = dict(peq="run_peq_c.py design (A0 CF 10p, reinv CF 22p + RISO 47, OPA1642B, leak 100M)",
                       geq=f"run_geq_cas.py cascade, Q {GQ}, A0 CF 10p", scales=SCALES,
                       scaled="PEQ RIN/RF/RB + reinv RIO/RFO, GEQ RIN/RF/RB; CF x 1/s", budget_uv=16.8)
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)


if __name__ == "__main__":
    with open(os.path.join(fe.OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    studies = dict(breakdown=study_breakdown, scale=study_scale)
    for st in (sys.argv[1:] or list(studies)):
        t0 = time.monotonic()
        studies[st]()
        print(f"[{st}] done in {time.monotonic() - t0:.0f} s", flush=True)
