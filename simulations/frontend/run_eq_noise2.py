"""Noise-reduction options for both EQs (noise redesign for SNR 100 dB(A), user 2026-11-20), after run_eq_noise.py.

Breakdown (out/stages/eq_noise): parametric EQ 21.7 uV(A) = integrator op-amps 33 %, SVF resistors 26 %, Q network
25 % of the noise power; graphic-EQ cascade 19.7 uV(A) = band-pass op-amps 62 %. Suspected cause: OPA1612 current
noise (1.7 pA/rtHz) into the high-impedance networks. Each option below is simulated alone and in combinations.
Budget 16.8 uV(A) at the EQ output (flat).

Options (values relative to the present design; ratios inside each network kept, capacitors scaled to keep f0):
  GEQ  bp=1642   the 10 MFB band-pass op-amps OPA1642 (behavioural OPA1642B of run_peq_c.py: GBW 11 MHz, e_n
                 5.1 nV/rtHz, no current noise - JFET input) instead of OPA1612
       mfb=m     MFB resistors R1, R2, R3 x m, capacitors x 1/m (m = 1, 0.47, 0.22); slider stays 22k
       sum=s     summing network RIN, RF, RB x s, CF x 1/s (s = 1, 0.47)       -> grid of 12 variants
  PEQ  integ=1642 the 10 SVF integrators (A2, A3) OPA1642B instead of OPA1612
       q=x       Q network Pq (Q pot), Rbq, RLq x x (0.25 -> 25k pot, 0.1 -> 10k pot); q_rd: Rd too
       f=0.5     frequency network Pf (pot 20k -> 10k), Rbf, Ri x 0.5, integrator capacitors x 2
       r45=0.47  SVF summer resistors R4, R5 x 0.47
       sum=0.47  summing network + re-inverter x 0.47 (CF x 1/s)
Measured per variant:
  both  noise (flat, A-weighted 20 Hz-20 kHz); input impedance min (flat, worst boost); peak op-amp output current
        (2.83 V peak in, one band +12 dB at 1 kHz and at the top band); loop phase margin (Middlebrook) at a summing
        amp and a filter op-amp
  GEQ   1 kHz band boost / cut gain and mirror; centre-frequency error of the 31.5 Hz, 1 kHz and 16 kHz bands;
        1k+2k pair at full boost (max / min deviation from the setting between the centres); all-ten boost max
  PEQ   peak frequency of Mid and Higher at tf 0 / 0.5 / 1 (a = 1, tq 0.5); Mid at 1 kHz boost / cut gain, mirror;
        curve Q of Mid (1 kHz, full boost) at tq 0 / 0.5 / 1
Run: python run_eq_noise2.py [geq] [peq]   (env EQN_N parallel jobs, default 6); out/stages/eq_noise2/summary.json
"""
import json, os, re, sys, time
import numpy as np
from multiprocessing import Pool

os.environ["PEQ_OUTDIR"] = "eq_noise2"
os.environ["GEQ_CAS_TAG"] = "eq_noise2"
import frontend as fe
import run_stages as rs
import run_peq_c as pc
import run_geq_cas as g
import run_eq_noise as en          # helpers only (pc / g already imported, so the output folder stays eq_noise2)

SUMMARY = os.path.join(fe.OUT, "summary.json")
NPAR = int(os.environ.get("EQN_N", "6"))
GQ = 1.0
PV0 = dict(pc.V)
PB0 = list(pc.BANDS)
NOISE_AN = en.NOISE_AN

GEQ_VARS = {f"bp{bp}_mfb{m}_sum{s}": dict(bp=bp, mfb=m, sum=s)
            for bp in ("1612", "1642") for m in (1.0, 0.47, 0.22) for s in (1.0, 0.47)}
PEQ_VARS = {"base": {}, "integ1642": dict(integ="1642"), "q0.25": dict(q=0.25), "q0.25_rd": dict(q=0.25, q_rd=True),
            "q0.1_rd": dict(q=0.1, q_rd=True), "f0.5": dict(f=0.5), "r45_0.47": dict(r45=0.47),
            "integ1642_f0.5": dict(integ="1642", f=0.5), "integ1642_q0.25_rd": dict(integ="1642", q=0.25, q_rd=True),
            "integ1642_f0.5_q0.25_rd": dict(integ="1642", f=0.5, q=0.25, q_rd=True),
            "all": dict(integ="1642", f=0.5, q=0.25, q_rd=True, r45=0.47, sum=0.47)}


# ------------------------------------------------------------------------------------------------ builders
def p_apply(v):
    pc.V.clear(); pc.V.update(PV0)
    s = v.get("sum", 1.0)
    for k in ("Rin", "Rf", "RB"):
        pc.V[k] *= s
    pc.A0_CF = 10e-12 / s
    pc.REINV_CF = 22e-12 / s
    q = v.get("q", 1.0)
    for k in ("Pq", "Rbq", "RLq") + (("Rd",) if v.get("q_rd") else ()):
        pc.V[k] *= q
    f = v.get("f", 1.0)
    for k in ("Pf", "Rbf", "Ri"):
        pc.V[k] *= f
    pc.BANDS = [(n, lo, hi, c2 / f, c1 / f) for (n, lo, hi, c2, c1) in PB0]
    r45 = v.get("r45", 1.0)
    for k in ("R4", "R5"):
        pc.V[k] *= r45


def p_text(v, sett, analysis, source="VIN vs 0 DC 0 AC 1"):
    p_apply(v)
    t = pc.netlist(sett, analysis, source=source)
    s = v.get("sum", 1.0)
    t = re.sub(r"(?m)^(R(?:IO|FO) \S+ sjo) 10k$", lambda m: f"{m.group(1)} {10e3 * s:.6g}", t)
    if v.get("integ") == "1642":
        t = re.sub(r"(?m)^(XA[23]_\d .*) OPA161x$", r"\1 OPA1642B", t)
    return t


def g_apply(v):
    s = v.get("sum", 1.0)
    g.RIN, g.RF, g.RB = 10e3 * s, 10e3 * s, 13.333e3 * s
    g.A0_CF = 10e-12 / s
    m = v.get("mfb", 1.0)
    g.R1, g.R3 = 22e3 * m, 44e3 * m


def g_text(v, a, analysis, source="VIN vs 0 DC 0 AC 1", brk=None):
    g_apply(v)
    t = g.netlist(GQ, a, analysis, source=source, brk=brk)
    if v.get("bp") == "1642":
        t = re.sub(r"(?m)^(XB\d .*) OPA161x$", r"\1 OPA1642B", t)
        t = re.sub(r"(\.include [^\n]*\n)", lambda mm: mm.group(1) + pc.OPA1642B_SUB + "\n", t, count=1)
    return t


def text(eq, v, x, analysis, source="VIN vs 0 DC 0 AC 1", brk=None):
    if eq == "peq":
        t = p_text(v, x, analysis, source)
        return en.break_text(t, brk[0], brk[1]) if brk else t
    return g_text(v, x, analysis, source, brk)


def run(eq, t, tag, timeout=300):
    (pc.run if eq == "peq" else g.run)(t, tag, timeout)


def curve(eq, v, x, tag, f1=10, f2=100e3):
    an = f"ac dec 100 {f1} {f2}\nwrdata {tag}.txt v(out) v(in) i(vin)"
    run(eq, text(eq, v, x, an), tag)
    d = en.load(tag)
    f = d[:, 0]
    gdb = 20 * np.log10(np.abs(d[:, 1] + 1j * d[:, 2]))
    zin = np.abs((d[:, 4] + 1j * d[:, 5]) / -(d[:, 7] + 1j * d[:, 8]))
    return f, gdb, zin


def peak(f, gdb, sign=1):
    k = int(np.argmax(sign * gdb))
    if 0 < k < len(f) - 1:
        x = np.log10(f[k - 1:k + 2]); y = gdb[k - 1:k + 2]
        c = np.polyfit(x - x[1], y, 2)
        return float(10 ** (x[1] - c[1] / (2 * c[0]))), float(gdb[k])
    return float(f[k]), float(gdb[k])


def band20(f):
    return (f >= 20) & (f <= 2e4)


# ------------------------------------------------------------------------------------------------ measures
def m_noise(eq, name, v):
    tag = f"{eq}_{name}_noise"
    x = pc.flat() if eq == "peq" else g.flat()
    run(eq, text(eq, v, x, NOISE_AN.replace("TAG", tag)), tag)
    d = en.load(tag)
    return dict(noise_flat_uv=round(float(rs.band_rms(d[:, 0], d[:, 1]) * 1e6), 4),
                pass_16p8=bool(rs.band_rms(d[:, 0], d[:, 1]) * 1e6 <= 16.8))


def m_zin(eq, name, v):
    if eq == "peq":
        flat, worst = pc.flat(), [dict(a=1.0, tf=0.5, tq=0.0) for _ in pc.BANDS]
    else:
        flat, worst = g.flat(), g.setpos(range(10), 1.0)
    f, _, z1 = curve(eq, v, flat, f"{eq}_{name}_zflat")
    _, _, z2 = curve(eq, v, worst, f"{eq}_{name}_zworst")
    m = band20(f)
    return dict(zin_flat_min_ohm=round(float(z1[m].min()), 1), zin_worst_min_ohm=round(float(z2[m].min()), 1))


def m_cur(eq, name, v):
    out = {}
    if eq == "peq":
        cases = (("mid1k", pc.setting({2: dict(a=1.0, tf=pc.tf_for(2, 1000), tq=0.5)}), 1000.0),
                 ("top20k", pc.setting({4: dict(a=1.0, tf=pc.tf_for(4, 2e4), tq=0.5)}), 2e4))
    else:
        cases = (("b1k", g.setpos([5], 1.0), 1000.0), ("b16k", g.setpos([9], 1.0), 16e3))
    for lab, x, f in cases:
        tag = f"{eq}_{name}_cur_{lab}"
        t = text(eq, v, x, f"ac lin 1 {f} {f}\nwrdata {tag}.txt IPROBES", source="VIN vs 0 DC 0 AC 2.83")
        t, names = en.add_iprobes(t)
        t = t.replace("IPROBES", " ".join(f"i(VIO{n})" for n in names))
        run(eq, t, tag)
        d = en.load(tag)
        cur = {n: float(abs(complex(d[0, 3 * k + 1], d[0, 3 * k + 2]))) * 1e3 for k, n in enumerate(names)}
        k = max(cur, key=cur.get)
        out[lab] = dict(max_ma=round(cur[k], 4), at=k)
    return dict(current=out)


def m_loop(eq, name, v):
    out = {}
    ops = ("XA0_2", "XA2_2", "XA3_2") if eq == "peq" else ("XA9", "XB5")
    for op in ops:
        tags = {}
        for inj in ("v", "i"):
            tag = f"{eq}_{name}_loop_{op}_{inj}"
            an = f"ac dec 50 1 1e9\nwrdata {tag}.txt v(BRKNODE_oa) v(BRKNODE) i(vinj)"
            x = pc.flat() if eq == "peq" else g.flat()
            run(eq, text(eq, v, x, an, source="VIN vs 0 DC 0", brk=(op, inj)), tag)
            tags[inj] = tag
        dv, di = en.load(tags["v"]), en.load(tags["i"])
        oa = dv[:, 1] + 1j * dv[:, 2]; xx = dv[:, 4] + 1j * dv[:, 5]; iv = di[:, 7] + 1j * di[:, 8]
        Tv = -oa / xx
        Ti = iv / (1 - iv)
        mm = g.margins(dv[:, 0], (Tv * Ti - 1) / (Tv + Ti + 2))
        out[op] = dict(pm_deg=round(mm["pm_deg"], 3) if mm["pm_deg"] is not None else None,
                       fu_hz=mm["fu_hz"], unity_crossings=mm["unity_crossings"])
    return dict(loop=out)


def m_geq_resp(eq, name, v):
    r = {}
    f, gb, _ = curve(eq, v, g.setpos([5], 1.0), f"geq_{name}_b5")
    _, gc, _ = curve(eq, v, g.setpos([5], 0.0), f"geq_{name}_c5")
    m = band20(f)
    r["boost_1k_db"] = round(peak(f, gb)[1], 4)
    r["cut_1k_db"] = round(peak(f, gc, -1)[1], 4)
    r["mirror_max_db"] = round(float(np.max(np.abs(gb[m] + gc[m]))), 4)
    ferr = {}
    for i in (0, 5, 9):
        fi, gi_, _ = curve(eq, v, g.setpos([i], 1.0), f"geq_{name}_f{i}")
        mm = (fi >= g.F0[i] / 2) & (fi <= g.F0[i] * 2)
        fp, _ = peak(fi[mm], gi_[mm])
        ferr[g.NAMES[i]] = round((fp / g.F0[i] - 1) * 100, 3)
    r["f0_err_pct"] = ferr
    fp_, gp, _ = curve(eq, v, g.setpos([5, 6], 1.0), f"geq_{name}_pair")
    _, g6, _ = curve(eq, v, g.setpos([6], 1.0), f"geq_{name}_b6")
    setting = 0.5 * (float(np.interp(3.0, np.log10(f), gb)) + float(np.interp(np.log10(2e3), np.log10(f), g6)))
    mb = (fp_ >= 1e3) & (fp_ <= 2e3)
    r["pair_1k2k_boost"] = dict(setting_db=round(setting, 4), max_dev_db=round(float((gp[mb] - setting).max()), 4),
                                min_dev_db=round(float((gp[mb] - setting).min()), 4))
    fa, ga, _ = curve(eq, v, g.setpos(range(10), 1.0), f"geq_{name}_all")
    r["all_ten_boost_max_db"] = round(float(ga[band20(fa)].max()), 4)
    return r


def m_peq_resp(eq, name, v):
    r = {}
    rng = {}
    for i in (2, 4):
        for tf in (0.0, 0.5, 1.0):
            f, gdb, _ = curve(eq, v, pc.setting({i: dict(a=1.0, tf=tf, tq=0.5)}), f"peq_{name}_r{i}_{pc.san(tf)}", 5, 200e3)
            rng[f"{pc.BANDS[i][0]}_tf{tf}"] = round(peak(f, gdb)[0], 2)
    r["peak_hz"] = rng
    tf = pc.tf_for(2, 1000)
    f, gb, _ = curve(eq, v, pc.setting({2: dict(a=1.0, tf=tf, tq=0.5)}), f"peq_{name}_b")
    _, gc, _ = curve(eq, v, pc.setting({2: dict(a=0.0, tf=tf, tq=0.5)}), f"peq_{name}_c")
    m = band20(f)
    r["boost_db"] = round(peak(f, gb)[1], 4)
    r["cut_db"] = round(peak(f, gc, -1)[1], 4)
    r["mirror_max_db"] = round(float(np.max(np.abs(gb[m] + gc[m]))), 4)
    ql = {}
    for tq in (0.0, 0.5, 1.0):
        fq, gq, _ = curve(eq, v, pc.setting({2: dict(a=1.0, tf=tf, tq=tq)}), f"peq_{name}_q{pc.san(tq)}")
        fp, gp = peak(fq, gq)
        hb = g.half_band(fq, gq, 1, gp / 2)
        ql[str(tq)] = round(fp / (hb[1] - hb[0]), 4) if hb else None
    r["curve_q_mid"] = ql
    return r


MEASURES = dict(noise=m_noise, zin=m_zin, cur=m_cur, loop=m_loop)


def job(args):
    eq, name, meas = args
    v = (PEQ_VARS if eq == "peq" else GEQ_VARS)[name]
    fn = MEASURES.get(meas) or (m_peq_resp if eq == "peq" else m_geq_resp)
    return (eq, name, meas), en.guarded(fn, eq, name, v)


def study(eq):
    names = list(PEQ_VARS if eq == "peq" else GEQ_VARS)
    jobs = [(eq, n, m) for n in names for m in ("noise", "resp", "zin", "cur", "loop")]
    with Pool(NPAR) as p:
        res = p.map(job, jobs)
    out = {}
    for (e, n, m), r in res:
        d = out.setdefault(n, dict(variant=(PEQ_VARS if eq == "peq" else GEQ_VARS)[n]))
        if "did_not_finish" in r:
            d[f"{m}_did_not_finish"] = r["did_not_finish"]
        else:
            d.update(r)
    S = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
    S[eq] = out
    S["config"] = dict(budget_uv=16.8, geq_q=GQ, opa1642_model="OPA1642B behavioural (run_peq_c.py)",
                       base="decided designs: PEQ A0 CF 10p, reinv CF 22p + RISO 47; GEQ cascade A0 CF 10p")
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)


if __name__ == "__main__":
    with open(os.path.join(fe.OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    for st in (sys.argv[1:] or ["geq", "peq"]):
        t0 = time.monotonic()
        study(st)
        print(f"[{st}] done in {time.monotonic() - t0:.0f} s", flush=True)
