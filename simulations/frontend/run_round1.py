"""Front end (Stages 1-3), simulation round 1: the Specifications' starting values (sec. 3.1, 4.4, 4.7, 7.3) and the
parametric-EQ values proposed in frontend.py, checked against the front-end requirements. Nothing here is a
decision: the report gives the data; the hardware documents keep the values open until the designer decides.
Writes out/round1/summary.json and plots/round1/.
Run: python run_round1.py [models gain geq peq headroom noise thd imd square track]   (no argument = all)
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import frontend as fe

fe.OUT = os.path.join(fe.HERE, "out", "round1"); os.makedirs(fe.OUT, exist_ok=True)
PLOTS = os.path.join(fe.HERE, "plots", "round1"); os.makedirs(PLOTS, exist_ok=True)
SUMMARY = os.path.join(fe.OUT, "summary.json")
summary = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                     "font.size": 10, "axes.titlesize": 11})

VCLIP = 15.5          # front-end clipping level, V peak (Calculations sec. 5.1)
VIN_PK = 2.0 * np.sqrt(2)   # 2 V RMS maximum source (HW-IN-003)
REC = {}              # values chosen inside this round (graphic-EQ resistor), filled by study_geq


def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, name)); plt.close(fig)


def db(x):
    return 20 * np.log10(np.abs(x))


def base(**kw):
    c = fe.cfg(**kw)
    if "geq_r" in REC and "geq_r" not in kw:
        c["geq_r"] = REC["geq_r"]
    return c


def lean(c):
    """Transient runs only: keep just the EQ in the signal path (the unused one only loads S2's low-impedance
    output). With all 21 op-amp macromodels a 10 kHz square wave ran > 1 h without finishing."""
    return dict(c, with_geq=c["mode"] == "geq", with_peq=c["mode"] == "peq")


def peak(f, g, sign=1):
    """Centre frequency, extreme gain (dB) and Q from the points 3 dB inside the extreme (sign -1 for a cut)."""
    y = sign * g
    k = int(np.argmax(y)); top = y[k]
    lvl = top - 3.0
    i = k
    while i > 0 and y[i] > lvl:
        i -= 1
    j = k
    while j < len(y) - 1 and y[j] > lvl:
        j += 1
    if i == 0 or j == len(y) - 1:
        return float(f[k]), float(g[k]), float("nan")
    f1 = np.exp(np.interp(lvl, [y[i], y[i + 1]], np.log([f[i], f[i + 1]])))
    f2 = np.exp(np.interp(lvl, [y[j], y[j - 1]], np.log([f[j], f[j - 1]])))
    f0 = np.sqrt(f1 * f2)
    return float(f0), float(g[k]), float(f0 / (f2 - f1))


def f3_above(f, g, ref):
    """First frequency above 1 kHz where the gain is 3 dB below ref; None if it stays above inside the sweep."""
    m = (f > 1e3) & (g < ref - 3)
    return float(f[m][0]) if np.any(m) else None


def aweight(f):
    f2 = f * f
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return ra * 10 ** (2.0 / 20)


# --------------------------------------------------------------------------------------------- 1. op-amp models
def study_models():
    """Each op-amp model against its datasheet: unity-gain crossing, slew rate, voltage noise at 1 kHz."""
    ds = {"OPA164x": dict(part="OPA1642", gbw=11e6, sr=20e6, en=5.1e-9),
          "OPA161x": dict(part="OPA1612", gbw=40e6, sr=27e6, en=1.1e-9)}
    res = {}
    for m, d in ds.items():
        txt = "\n".join([f"* model check {m}", f".include {fe.MODELS}/all.lib", "VP vp 0 17", "VN vn 0 -17",
                         "VIN in 0 DC 0 AC 1", f"XA in fb vp vn out {m}", "LB out fb 1G", "CB fb 0 1G", "RL out 0 2k",
                         "VS sin 0 DC 0 AC 1 PULSE(-5 5 1u 1n 1n 5u 10u)", f"XB sin fbs vp vn outs {m}", "R0 outs fbs 1m",
                         "RLS outs 0 2k",
                         ".control", "ac dec 50 10 200Meg", f"wrdata mc_{m}_ac.txt v(out)",
                         "tran 2n 10u", f"wrdata mc_{m}_tr.txt v(outs)",
                         "noise v(outs) VS dec 20 10 100k", "setplot noise1", f"wrdata mc_{m}_n.txt onoise_spectrum",
                         ".endc", ".end"])
        fe.run(txt, f"mc_{m}")
        a = fe.wrdata(f"mc_{m}_ac.txt"); f, g = a[:, 0], db(a[:, 1] + 1j * a[:, 2])
        i = np.where(np.diff(np.sign(g)) < 0)[0][0]
        fu = float(np.exp(np.interp(0, [g[i + 1], g[i]], np.log([f[i + 1], f[i]]))))
        t = fe.wrdata(f"mc_{m}_tr.txt"); tt, v = t[:, 0], t[:, 1]
        m1 = (tt > 1e-6) & (tt < 4e-6)
        lo, hi = -5 + 0.2 * 10, -5 + 0.8 * 10
        t1 = tt[m1][np.argmax(v[m1] > lo)]; t2 = tt[m1][np.argmax(v[m1] > hi)]
        sr = 6.0 / (t2 - t1)
        n = fe.wrdata(f"mc_{m}_n.txt"); en = float(np.interp(1e3, n[:, 0], n[:, 1]))
        res[m] = dict(part=d["part"], unity_hz=fu, gbw_ds=d["gbw"], sr_vus=sr / 1e6, sr_ds=d["sr"] / 1e6,
                      en_nv=en * 1e9, en_ds=d["en"] * 1e9, a1k_db=float(np.interp(1e3, f, g)))
    summary["models"] = res


# --------------------------------------------------------------------------------------------- 2. gains, Zin, flatness
NODES_G = ["conn", "s1out", "s2out", "eqo", "pado", "ob", "pa"]


def study_gain():
    res = {}
    curves = {}
    for mode in ("bypass", "geq", "peq"):
        f, v = fe.ac(base(mode=mode), f"gain_{mode}", NODES_G, 1, 2e6, 50)
        curves[mode] = (f, v)
        k = np.argmin(abs(f - 1e3))
        g = db(v["eqo"])
        hi = f3_above(f, g, g[k])
        res[mode] = dict(eqo_1k_db=float(g[k]), pad_db=float(db(v["pado"][k] / v["eqo"][k])),
                         buf_db=float(db(v["ob"][k] / v["pado"][k])), pa_1k_db=float(db(v["pa"][k])),
                         s1_db=float(db(v["s1out"][k] / v["conn"][k])), s2_db=float(db(v["s2out"][k] / v["s1out"][k])),
                         eqo_20_db=float(np.interp(20, f, g)), eqo_20k_db=float(np.interp(2e4, f, g)), f3_hi=hi,
                         phase_1k_deg=float(np.degrees(np.angle(v["eqo"][k]))),
                         max_peaking_db=float(g[f > 2e4].max() - g[k]))
    # flat EQ against bypass (HW-EQ-102), 20 Hz-20 kHz
    fb, vb = curves["bypass"]; band = (fb >= 20) & (fb <= 2e4)
    for mode in ("geq", "peq"):
        d = db(curves[mode][1]["eqo"]) - db(vb["eqo"])
        res[mode]["flat_vs_bypass_max_db"] = float(np.abs(d[band]).max())
    # input impedance of the RCA input (HW-IN-001): Zin = V(conn) / I(RSRC)
    c = base()
    f, v = curves["bypass"]
    I = (1 - v["conn"]) / c["rsrc"]; Z = np.abs(v["conn"] / I)
    res["zin"] = {str(fx): float(np.interp(fx, f, Z)) for fx in (20, 1e3, 1e4, 2e4)}
    # jack x2 stage (HW-IN-014)
    f, vj = fe.ac(base(input="jack"), "gain_jack", ["rfo", "s1in", "eqo"], 1, 2e6, 50)
    k = np.argmin(abs(f - 1e3))
    gj = db(vj["s1in"] / vj["rfo"])
    res["jack"] = dict(gain_1k_db=float(gj[k]), eqo_1k_db=float(db(vj["eqo"][k])), f3_hi=f3_above(f, gj, gj[k]))
    summary["gain"] = res
    fig, ax = plt.subplots()
    for mode, col in (("bypass", "k"), ("geq", "tab:blue"), ("peq", "tab:orange")):
        f, v = curves[mode]
        ax.semilogx(f, db(v["eqo"]), color=col, label=f"{mode}: EQ output (K-EQ1 common)")
    f, v = curves["bypass"]
    ax.semilogx(f, db(v["pa"]), "k--", lw=.9, label="bypass: Stage 4 input (pad, volume max, buffer)")
    ax.set_xlim(1, 2e6); ax.set_ylim(-20, 2); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
    ax.set_title("Front-end response, EQ controls flat (RCA input, 100 Ω source)"); ax.legend(fontsize=8)
    save(fig, "01_response.png")


# --------------------------------------------------------------------------------------------- 3. graphic EQ
def geq_band(c, i, pos, tag, ppd=200):
    p = [0.5] * 10; p[i] = pos
    f, v = fe.ac(dict(c, mode="geq", geq_pos=p), tag, ["eqo"], 10, 6e4, ppd)
    return f, db(v["eqo"])


def study_geq():
    res = {"sweep": {}}
    # (a) boost/cut resistor: the 1 kHz band at both ends
    for R in (3000.0, 4700.0, 6800.0, 10e3, 15e3, 22e3, 33e3, 47e3):
        c = fe.cfg(geq_r=R)
        _, gb = geq_band(c, 5, 1.0, f"geq_sw_{int(R)}_b", 100)
        _, gc = geq_band(c, 5, 0.0, f"geq_sw_{int(R)}_c", 100)
        res["sweep"][str(int(R))] = dict(boost=float(gb.max()), cut=float(gc.min()))
    best = min(res["sweep"], key=lambda k: abs(res["sweep"][k]["boost"] - 12) + abs(res["sweep"][k]["cut"] + 12))
    REC["geq_r"] = float(best); res["geq_r"] = float(best)
    c = base()
    # (b) every band at full boost and full cut
    res["bands"] = {}
    fig, ax = plt.subplots()
    for i, fn in enumerate(fe.GEQ_F):
        f, gb = geq_band(c, i, 1.0, f"geq_b{i}")
        _, gc = geq_band(c, i, 0.0, f"geq_c{i}")
        f0b, pb, qb = peak(f, gb, 1); f0c, pc, qc = peak(f, gc, -1)
        res["bands"][str(fn)] = dict(f0_boost=f0b, err_boost_pct=(f0b / fn - 1) * 100, gain_boost=pb, q_boost=qb,
                                     f0_cut=f0c, err_cut_pct=(f0c / fn - 1) * 100, gain_cut=pc, q_cut=qc)
        ax.semilogx(f, gb, color="tab:blue", lw=.9); ax.semilogx(f, gc, color="tab:red", lw=.9)
    ax.set_xlim(10, 6e4); ax.set_ylim(-14, 14); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
    ax.set_title(f"Graphic EQ: each band alone at full boost and full cut (R_in = R_fb = {c['geq_r']:.0f} Ω)")
    save(fig, "02_geq_bands.png")
    # (c) proportional Q: 1 kHz band at several slider positions
    res["propq"] = {}
    fig, ax = plt.subplots()
    for pos in (0.55, 0.625, 0.75, 0.875, 1.0):
        f, g = geq_band(c, 5, pos, f"geq_pq_{pos}")
        f0, pk, q = peak(f, g, 1)
        res["propq"][str(pos)] = dict(gain=pk, q=q, f0=f0)
        ax.semilogx(f, g, label=f"slider {pos:.3g}: {pk:+.1f} dB, Q {q:.2f}")
    ax.set_xlim(100, 1e4); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
    ax.set_title("Graphic EQ, 1 kHz band: Q against boost"); ax.legend(fontsize=8)
    save(fig, "03_geq_propq.png")
    # (d) all bands at full boost / full cut together
    for name, pos in (("all_boost", 1.0), ("all_cut", 0.0)):
        f, v = fe.ac(dict(c, mode="geq", geq_pos=[pos] * 10), f"geq_{name}", ["eqo"], 10, 6e4, 100)
        g = db(v["eqo"]); band = (f >= 20) & (f <= 2e4)
        res[name] = dict(max=float(g[band].max()), min=float(g[band].min()))
    summary["geq"] = res


def study_geqr():
    """Trade-off of the graphic-EQ input/feedback resistor: range, Q and f0 of the end bands, all-boost level and
    the worst adjacent-pair headroom, for 3, 10 and 47 kOhm."""
    res = {}
    fig, ax = plt.subplots()
    for R, col in ((3000.0, "tab:cyan"), (10e3, "tab:purple"), (47e3, "tab:blue")):
        c = fe.cfg(geq_r=R)
        r = {}
        for i in (0, 5, 9):
            f, g = geq_band(c, i, 1.0, f"geqr_{int(R)}_b{i}")
            f0, pk, q = peak(f, g, 1)
            r[f"band_{fe.GEQ_F[i]:g}"] = dict(f0=f0, err_pct=(f0 / fe.GEQ_F[i] - 1) * 100, gain=pk, q=q)
        f, v = fe.ac(dict(c, mode="geq", geq_pos=[1.0] * 10), f"geqr_{int(R)}_all", ["eqo"], 10, 6e4, 100)
        g = db(v["eqo"]); band = (f >= 20) & (f <= 2e4)
        r["all_boost_max_db"] = float(g[band].max()); r["all_boost_min_db"] = float(g[band].min())
        ax.semilogx(f, g, color=col, label=f"{R/1e3:g} kΩ: all sliders at full boost")
        worst = None
        for i in range(9):
            p = [0.5] * 10; p[i] = p[i + 1] = 1.0
            f, v = fe.ac(dict(c, mode="geq", geq_pos=p), f"geqr_{int(R)}_pair{i}", ["eqo"], 10, 3e4, 60)
            vpk = float(np.abs(v["eqo"][(f >= 20) & (f <= 2e4)]).max() * VIN_PK)
            if worst is None or vpk > worst[1]:
                worst = (f"{fe.GEQ_F[i]:g}+{fe.GEQ_F[i+1]:g}", vpk)
        r["pair_worst"] = worst[0]; r["pair_worst_vpk"] = worst[1]
        r["pair_margin_db"] = float(20 * np.log10(VCLIP / worst[1]))
        res[str(int(R))] = r
    ax.axhline(12, color="k", ls=":", lw=.8)
    ax.set_xlim(10, 6e4); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
    ax.set_title("Graphic EQ, every slider at full boost, against R_in = R_fb"); ax.legend(fontsize=8)
    save(fig, "07_geq_allboost.png")
    summary["geqr"] = res


# --------------------------------------------------------------------------------------------- 4. parametric EQ
def study_peq():
    c = base(mode="peq")
    res = {}
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4))
    for i, (name, flo, fhi) in enumerate(fe.PEQ_BANDS):
        r = {}
        for fp in (0.0, 1.0):
            for gp in (1.0, 0.0):
                g_ = [0.5] * 3; g_[i] = gp; fpos = [0.5] * 3; fpos[i] = fp
                cc = dict(c, peq_gain=g_, peq_f=fpos)
                f, v = fe.ac(cc, f"peq_{name}_f{fp}_g{gp}", ["eqo"], 2, 1e5, 200)
                gd = db(v["eqo"])
                f0, pk, q = peak(f, gd, 1 if gp else -1)
                r[f"f{fp:g}_g{gp:g}"] = dict(f0=f0, gain=pk, q=q, f0_calc=fe.peq_range(cc, i)[1])
                axs[0].semilogx(f, gd, color=("tab:blue", "tab:orange", "tab:green")[i], lw=.8)
        for qp in (0.0, 0.5, 1.0):
            g_ = [0.5] * 3; g_[i] = 1.0; qq = [0.5] * 3; qq[i] = qp
            cc = dict(c, peq_gain=g_, peq_q=qq)
            b = f"pb{i}"
            f, v = fe.ac(cc, f"peq_{name}_q{qp}", ["eqo", f"{b}w", f"{b}bp"], 2, 1e5, 200)
            gd = db(v["eqo"])
            f0, pk, q = peak(f, gd, 1)
            # the state-variable filter alone: band-pass output against its input (the pot wiper)
            hf = db(v[f"{b}bp"] / v[f"{b}w"])
            ff0, fpk, fq = peak(f, hf, 1)
            r[f"q{qp:g}"] = dict(f0=f0, gain=pk, q=q, q_calc=fe.peq_qval(cc, i), f0_calc=fe.peq_range(cc, i)[1],
                                 svf_f0=ff0, svf_peak_db=fpk, svf_q=fq)
            axs[1].semilogx(f, gd, color=("tab:blue", "tab:orange", "tab:green")[i], lw=.8,
                            ls={0.0: "--", 0.5: ":", 1.0: "-"}[qp])
        r["range_req"] = [flo, fhi]
        res[name] = r
    for ax in axs:
        ax.set_xlim(5, 1e5); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
    axs[0].set_title("Parametric EQ: each band at both frequency ends, full boost and cut")
    axs[1].set_title("Full boost, mid frequency: Q pot at maximum (solid), middle (dotted), minimum (dashed)", fontsize=9)
    save(fig, "04_peq.png")
    summary["peq"] = res


# --------------------------------------------------------------------------------------------- 5. headroom
def outputs(mode):
    n = ["s1out", "s2out", "eqo", "ob", "geq", "peq"] + [f"go{i}" for i in range(10)]
    n += [f"pb{i}{x}" for i in range(3) for x in ("hp", "bp", "lp")]
    return n


def study_headroom():
    """Peak voltage at every op-amp output for the 2 V RMS maximum input (HW-IN-003), 20 Hz-20 kHz."""
    res = {}
    cases = {"bypass": base(mode="bypass"),
             "geq_all_boost": base(mode="geq", geq_pos=[1.0] * 10)}
    for i in range(9):
        p = [0.5] * 10; p[i] = p[i + 1] = 1.0
        cases[f"geq_pair_{fe.GEQ_F[i]:g}_{fe.GEQ_F[i+1]:g}"] = base(mode="geq", geq_pos=p)
    for qp in (0.0, 1.0):
        for fp in (0.0, 0.5, 1.0):
            # three bands at full boost, each at the same frequency position and Q
            cases[f"peq_all_boost_f{fp:g}_q{qp:g}"] = base(mode="peq", peq_gain=[1.0] * 3, peq_f=[fp] * 3,
                                                          peq_q=[qp] * 3)
    for name, c in cases.items():
        f, v = fe.ac(c, f"hr_{name}", outputs(c["mode"]), 10, 3e4, 60)
        band = (f >= 20) & (f <= 2e4)
        pk = {n: float(np.abs(x[band]).max() * VIN_PK) for n, x in v.items()}
        worst = max(pk, key=pk.get)
        res[name] = dict(worst_node=worst, worst_vpk=pk[worst], margin_db=float(20 * np.log10(VCLIP / pk[worst])),
                         eqo_vpk=pk["eqo"], ob_vpk=pk["ob"])
    summary["headroom"] = res


# --------------------------------------------------------------------------------------------- 6. noise
def study_noise():
    """A-weighted noise, RCA input shorted at the connector (HW-SYS-001/002): at the EQ output (allowance 17 uV(A),
    Spec 4.8) and at the output buffer with the volume at maximum."""
    res = {}
    fig, ax = plt.subplots()
    cases = [("bypass", "k", {}), ("geq", "tab:blue", {}), ("peq", "tab:orange", {}),
             ("geq_r3000", "tab:cyan", dict(geq_r=3000.0)), ("geq_r10000", "tab:purple", dict(geq_r=10e3))]
    for mode, col, kw in cases:
        for node in ("eqo", "ob"):
            c = base(mode=mode.split("_")[0], rsrc=1e-3, **kw)
            tag = f"noise_{mode}_{node}"
            an = f".control\nnoise v({node}) VSRC dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum\n.endc"
            fe.run(fe.netlist(c, "VSRC vs 0 DC 0 AC 1", an), tag)
            d = fe.wrdata(tag + ".txt"); f, n = d[:, 0], d[:, 1]
            m = (f >= 20) & (f <= 2e4)
            res[f"{mode}_{node}"] = dict(a_uv=float(np.sqrt(np.trapezoid((n[m] * aweight(f[m])) ** 2, f[m]))) * 1e6,
                                         unw_uv=float(np.sqrt(np.trapezoid(n[m] ** 2, f[m]))) * 1e6,
                                         d1k_nv=float(np.interp(1e3, f, n)) * 1e9)
            if node == "eqo":
                lab = mode if not kw else f"geq, R_in = R_fb = {kw['geq_r']/1e3:g} kΩ"
                if mode == "geq":
                    lab = f"geq, R_in = R_fb = {c['geq_r']/1e3:g} kΩ"
                ax.loglog(f, n * 1e9, color=col, label=f"{lab}: {res[f'{mode}_{node}']['a_uv']:.2f} µV(A)")
    # jack input (x2 stage in front)
    c = base(input="jack", rsrc=1e-3)
    an = ".control\nnoise v(eqo) VSRC dec 40 10 100k\nsetplot noise1\nwrdata noise_jack.txt onoise_spectrum\n.endc"
    fe.run(fe.netlist(c, "VSRC vs 0 DC 0 AC 1", an), "noise_jack")
    d = fe.wrdata("noise_jack.txt"); f, n = d[:, 0], d[:, 1]; m = (f >= 20) & (f <= 2e4)
    res["jack_bypass_eqo"] = dict(a_uv=float(np.sqrt(np.trapezoid((n[m] * aweight(f[m])) ** 2, f[m]))) * 1e6)
    ax.axhline(17e-6 / np.sqrt(2e4) * 1e9, color="grey", ls=":", lw=.8)
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Noise density at the EQ output (nV/√Hz)")
    ax.set_title("Front-end noise at the EQ output, RCA input shorted, controls flat"); ax.legend(fontsize=8)
    save(fig, "05_noise.png")
    summary["noise"] = res


# --------------------------------------------------------------------------------------------- 7. distortion
def tran_fft(job):
    """One transient (worker): returns harmonic amplitudes relative to the fundamental."""
    tag, c, src, node, f0, ncyc_skip, ncyc = job
    T = 1 / f0; tstop = (ncyc_skip + ncyc) * T; npts = 2048 * ncyc
    step = ncyc * T / npts
    an = (".options reltol=1e-6 vntol=1e-9\n.control\n"
          f"tran {step} {tstop} {ncyc_skip*T} {step/2}\nlinearize v({node})\nwrdata {tag}.txt v({node})\n.endc")
    fe.run(fe.netlist(lean(c), src, an), tag)
    d = fe.wrdata(tag + ".txt"); t, v = d[:, 0], d[:, 1]
    tt = np.linspace(ncyc_skip * T, tstop, npts, endpoint=False)
    v = np.interp(tt, t, v); v = v - v.mean()
    X = np.abs(np.fft.rfft(v * np.hanning(npts))) / (npts / 4)
    return tag, X, ncyc


def pool_map(fn, jobs, n=10):
    from multiprocessing import Pool
    with Pool(min(n, len(jobs))) as p:
        return list(p.imap_unordered(fn, jobs))


def study_thd():
    """THD (harmonics 2-10) for the 2 V RMS maximum input (HW-FE-001: THD+N <= 0.002 %)."""
    jobs = []
    for mode in ("bypass", "geq", "peq"):
        for f0 in (1e3, 2e4):
            for node in ("eqo", "pa"):
                jobs.append((f"thd_{mode}_{int(f0)}_{node}", base(mode=mode), f"VSRC vs 0 SIN(0 {VIN_PK} {f0})",
                             node, f0, 2, 8))
    p = [0.5] * 10; p[5] = 1.0
    jobs.append(("thd_geq_boost1k_1000_eqo", base(mode="geq", geq_pos=p), f"VSRC vs 0 SIN(0 {VIN_PK} 1000)",
                 "eqo", 1e3, 2, 8))
    jobs.append(("thd_peq_boostmid_1000_eqo", base(mode="peq", peq_gain=[0.5, 1.0, 0.5], peq_f=[0.5, 0.5, 0.5]),
                 f"VSRC vs 0 SIN(0 {VIN_PK} {fe.peq_range(base(), 1)[1]:.6g})", "eqo",
                 fe.peq_range(base(), 1)[1], 2, 8))
    res = {}
    for tag, X, ncyc in pool_map(tran_fft, jobs):
        h = [X[ncyc * k] for k in range(1, 11)]
        res[tag] = dict(thd_pct=float(np.sqrt(sum(x * x for x in h[1:])) / h[0] * 100), fund_vpk=float(h[0]),
                        harm=[float(x / h[0]) for x in h[1:5]])
    summary["thd"] = res


def study_imd():
    """SMPTE IMD, 60 Hz + 7 kHz 4:1, at the 2 V RMS-equivalent peak (2.83 V peak) (HW-FE-002 <= 0.002 %)."""
    jobs = []
    a1, a2 = VIN_PK * 0.8, VIN_PK * 0.2
    src = f"VSRC vs 0 SIN(0 {a1} 60)\nVSRC2 vsx vs SIN(0 {a2} 7000)"
    for mode in ("bypass", "geq", "peq"):
        jobs.append((f"imd_{mode}", base(mode=mode), mode))
    res = {}
    for tag, X, ncyc in pool_map(imd_one, jobs):
        res[tag] = X
    summary["imd"] = res


def imd_one(job):
    tag, c, mode = job
    a1, a2 = VIN_PK * 0.8, VIN_PK * 0.2
    T = 0.05; skip = 1 / 60
    npts = 2 ** 16; step = T / npts
    an = (".options reltol=1e-6 vntol=1e-9\n.control\n"
          f"tran {step} {skip + T} {skip} {step/2}\nlinearize v(eqo)\nwrdata {tag}.txt v(eqo)\n.endc")
    text = fe.netlist(lean(c), f"VSRC vs1 0 SIN(0 {a1} 60)\nVSRC2 vs vs1 SIN(0 {a2} 7000)", an)
    fe.run(text, tag)
    d = fe.wrdata(tag + ".txt"); t, v = d[:, 0], d[:, 1]
    tt = np.linspace(skip, skip + T, npts, endpoint=False)
    v = np.interp(tt, t, v); v = v - v.mean()
    X = np.abs(np.fft.rfft(v * np.hanning(npts))) / (npts / 4)
    df = 1 / T
    a7 = X[int(round(7000 / df))]
    side = [X[int(round((7000 + s * n * 60) / df))] for n in range(1, 5) for s in (-1, 1)]
    return tag, dict(imd_pct=float(np.sqrt(sum(x * x for x in side)) / a7 * 100), a7k=float(a7))


# --------------------------------------------------------------------------------------------- 8. square wave
def study_square():
    """10 kHz square wave, 1 V peak at the source (20 ns edges), DC-coupled: overshoot at the EQ output and at the
    Stage 4 input, with and without 1 nF of cable on the buffer output."""
    res = {}
    fig, ax = plt.subplots()
    for name, c, node in (("bypass_eqo", base(mode="bypass"), "eqo"), ("geq_eqo", base(mode="geq"), "eqo"),
                          ("peq_eqo", base(mode="peq"), "eqo"), ("bypass_pa", base(mode="bypass"), "pa"),
                          ("bypass_pa_cable1n", base(mode="bypass", cable_c=1e-9), "pa")):
        tag = f"sq_{name}"
        an = f".control\ntran 5n 30u 0 5n\nwrdata {tag}.txt v({node})\n.endc"
        fe.run(fe.netlist(lean(c), "VSRC vs 0 PULSE(-1 1 0 20n 20n 50u 100u)", an), tag)
        d = fe.wrdata(tag + ".txt"); t, v = d[:, 0], d[:, 1]
        v0 = float(v[0]); settled = float(np.median(v[(t > 20e-6) & (t < 29.9e-6)]))
        vmax = float(v.max()) if settled > v0 else float(v.min())
        i10 = np.argmax((v - v0) / (settled - v0) >= 0.1); i90 = np.argmax((v - v0) / (settled - v0) >= 0.9)
        res[name] = dict(overshoot_pct=float((vmax - settled) / (settled - v0) * 100), settled=settled, start=v0,
                         rise_10_90_ns=float((t[i90] - t[i10]) * 1e9))
        t = t + 100e-6; settled = abs(settled)
        ax.plot((t - 100e-6) * 1e6, v / abs(settled), label=name, lw=.9)
    ax.set_xlim(-1, 6); ax.set_xlabel("Time from the rising edge (µs)"); ax.set_ylabel("Normalised output")
    ax.set_title("10 kHz square wave through the front end"); ax.legend(fontsize=8)
    save(fig, "06_square.png")
    summary["square"] = res


# --------------------------------------------------------------------------------------------- 9. L/R tracking
def study_track():
    """HW-EQ-002 (L and R within 1 dB): the two gangs of one control offset by 2 % and 5 % of travel."""
    res = {}
    for off in (0.02, 0.05):
        p = [0.5] * 10; p[5] = 0.75; q = list(p); q[5] = 0.75 + off
        f, a = fe.ac(base(mode="geq", geq_pos=p), "trk_a", ["eqo"], 20, 2e4, 50)
        _, b = fe.ac(base(mode="geq", geq_pos=q), "trk_b", ["eqo"], 20, 2e4, 50)
        res[f"geq_slider_{off}"] = float(np.abs(db(a["eqo"]) - db(b["eqo"])).max())
        for what, key, val in (("gain", "peq_gain", 0.75), ("freq", "peq_f", 0.5)):
            g1 = [0.5] * 3; g1[1] = val; g2 = list(g1); g2[1] = val + off
            kw1 = {key: g1}; kw2 = {key: g2}
            if what == "freq":
                kw1["peq_gain"] = kw2["peq_gain"] = [0.5, 1.0, 0.5]
            f, a = fe.ac(base(mode="peq", **kw1), "trk_a", ["eqo"], 20, 2e4, 50)
            _, b = fe.ac(base(mode="peq", **kw2), "trk_b", ["eqo"], 20, 2e4, 50)
            res[f"peq_{what}_{off}"] = float(np.abs(db(a["eqo"]) - db(b["eqo"])).max())
    summary["track"] = res


STUDIES = {"models": study_models, "gain": study_gain, "geq": study_geq, "geqr": study_geqr, "peq": study_peq,
           "headroom": study_headroom, "noise": study_noise, "thd": study_thd, "imd": study_imd,
           "square": study_square, "track": study_track}

if __name__ == "__main__":
    names = sys.argv[1:] or list(STUDIES)
    if "geq_r" in summary.get("geq", {}):
        REC["geq_r"] = summary["geq"]["geq_r"]
    for n in names:
        print("study", n, flush=True)
        STUDIES[n]()
        json.dump(summary, open(SUMMARY, "w"), indent=1)
