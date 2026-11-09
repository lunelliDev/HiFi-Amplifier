"""Stage 4 round 2: manufacturer models, mirror-resistor sweep, cascoded tail, input/feedback impedance variants,
servo op-amps and coupling capacitors. Writes out/round2/summary.json and plots/round2/*.png.

Every study is a one-factor sweep around BASE2 (the round-2 baseline). Run: python run_round2.py [study ...]
Studies: loop closed slew thd noise psrr thermal dc
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stage4 as s
import run_studies as r1          # helpers only (read_ac, thd_run, aweight, hot_temps)

s.OUT = os.path.join(s.HERE, "out", "round2"); os.makedirs(s.OUT, exist_ok=True)
PLOTS = os.path.join(s.HERE, "plots", "round2"); os.makedirs(PLOTS, exist_ok=True)
SUMMARY = os.path.join(s.OUT, "summary.json")
summary = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}

# Input resistor and feedback network. Gain x20 kept (Ri = Rf/19, E96). Rin = Rf balances the DC resistance seen by
# the two input bases. Clead keeps Rf*Clead = 3.3 ns as in round 1. Servo injection resistor = 10 x Rf (ESP rule).
# Coupling capacitors for ~0.6-0.7 Hz: Cin = 1/(2 pi 0.7 Rin), Ci = 1/(2 pi 0.65 Ri), rounded to stock values.
FB = {
    "F33": dict(rin=3300.0, rf=3300.0, ri=174.0, clead=1.0e-12, rinj=33000.0, cin=68e-6, ci=1500e-6,
                label="Rin = Rf = 3.3 kΩ, Ri 174 Ω"),
    "F22": dict(rin=22000.0, rf=22000.0, ri=1150.0, clead=0.15e-12, rinj=220000.0, cin=10e-6, ci=220e-6,
                label="Rin = Rf = 22 kΩ, Ri 1.15 kΩ"),
    "A33": dict(rin=3300.0, rf=2200.0, ri=115.0, clead=1.5e-12, rinj=22000.0, cin=68e-6, ci=2200e-6,
                label="Rin 3.3 kΩ, Rf 2.2 kΩ / Ri 115 Ω (round-1 option A)"),
    "A22": dict(rin=22000.0, rf=2200.0, ri=115.0, clead=1.5e-12, rinj=22000.0, cin=10e-6, ci=2200e-6,
                label="Rin 22 kΩ, Rf 2.2 kΩ / Ri 115 Ω (round 1 as run)"),
}
DRV = {"ttc": "TTC004B/TTA004B", "mje": "MJE15032/33"}
BASE2 = dict(devices="vendor", tl431="ti", bias="two", r1=5100.0, rde=1500.0, re=220.0, rm=470.0,
             tail_cascode=False, coupling="servo_esp", servo_op="OPA134", **{k: v for k, v in FB["F33"].items()
                                                                            if k != "label"})
RM_SWEEP = (0.0, 100.0, 220.0, 470.0, 1000.0)
plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                     "font.size": 10, "axes.titlesize": 11})
_cal = {}


def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, name)); plt.close(fig)


def fbk(key):
    return {k: v for k, v in FB[key].items() if k != "label"}


def base(drv="ttc", **kw):
    """Baseline for a driver pair, trimmed to 450 mA cold (cached per driver and bias options)."""
    c = s.cfg(**BASE2, drivers=("mje_vendor" if drv == "mje" else "ttc"))
    c.update(kw)
    key = (drv, c["bias"], c["r1"], c["rde"], c["coupling"], c["rf"], c["rin"])
    if key not in _cal:
        _cal[key] = (s.calibrate_two(c, f"cal_{drv}", rb_list=s.RB_E24_EXT) if c["bias"] == "two"
                     else s.calibrate(c, f"calp_{drv}"))
    c2 = dict(c); c2.update({k: _cal[key][k] for k in ("r2", "rb", "r2p")})
    return c2


# Dual-transistor mismatch (MMDT5401 input pair and MMDT5551 mirror; assumption, no MMDT matching spec):
# second half of each dual with V_BE 2 mV lower (emitter area) and hFE 10 % higher. "Matched" = identical halves.
MISMATCH = dict(mis_vbe=2e-3, mis_hfe=0.10)
CC_SWEEP = (22e-12, 33e-12, 68e-12, 100e-12)          # Miller capacitor (baseline 47 pF)
RZ_SWEEP = (0.0, 100.0, 680.0)                        # RHP-zero nulling resistor (baseline 330 ohm)
TPC_R = (1000.0, 2200.0, 4700.0, 10000.0)             # two-pole: junction resistor; 100 pF + 100 pF (= 50 pF in HF)


def variants(groups=None):
    """One-factor sweeps around the baseline: (name, driver, overrides, group)."""
    v = [(f"{d}_re{int(e)}", d, dict(re=e), "drv") for d in DRV for e in (100.0, 220.0)]
    v += [("ttc_mismatch", "ttc", MISMATCH, "mis")]
    v += [(f"ttc_rm{int(m)}", "ttc", dict(rm=m), "rm") for m in RM_SWEEP if m != 470.0]
    v += [(f"ttc_rm{int(m)}_mismatch", "ttc", dict(rm=m, **MISMATCH), "rm_mis") for m in RM_SWEEP]
    v += [("ttc_tailcasc", "ttc", dict(tail_cascode=True), "tail")]
    v += [(f"ttc_{k}", "ttc", fbk(k), "fb") for k in ("F22", "A33", "A22")]
    # Clead: fixed 1 pF and 10 pF for each input/feedback option (F33's Rf*Clead rule already gives 1 pF)
    v += [(f"ttc_{k}_cl{int(cl * 1e12)}p", "ttc", dict(fbk(k), clead=cl), "clead")
          for k in ("F33", "F22", "A33") for cl in (1e-12, 10e-12) if not (k == "F33" and cl == 1e-12)]
    v += [(f"ttc_cc{int(x * 1e12)}p", "ttc", dict(cc=x), "cc") for x in CC_SWEEP]
    v += [(f"ttc_rz{int(x)}", "ttc", dict(rz=x), "rz") for x in RZ_SWEEP]
    v += [(f"ttc_tpc_r{int(x)}", "ttc", dict(comp="tpc", tpc_r=x), "tpc") for x in TPC_R]
    return [x for x in v if groups is None or x[3] in groups]


# ------------------------------------------------------------------ 1. loop gain
def loop_from_file(tag):
    """Margins from a saved loop-gain run. The phase is unwrapped from 200 MHz downward and anchored so the phase at
    the crossover lies in (-360, 0]: below a few kHz the ESP servo's own loop (output -> servo -> inverting input) is
    not broken by VINJ, so the low-frequency phase is not a reliable anchor (it misplaced the two-pole cases by 360)."""
    f, (vo, vf) = r1.read_ac(tag + ".txt", 2)
    T = -vo / vf
    mag = 20 * np.log10(np.abs(T))
    ph = np.degrees(np.unwrap(np.angle(T[::-1])))[::-1]
    i = np.where(np.diff(np.sign(mag)) < 0)[0][-1]
    fu = float(np.interp(0, [mag[i + 1], mag[i]], [f[i + 1], f[i]]))
    ph -= 360 * np.ceil(np.interp(fu, f, ph) / 360)
    j = np.where((f > fu) & (ph < -180))[0]
    m = (f > 3e3) & (f < fu)
    return f, mag, ph, dict(fu=fu, pm=float(180 + np.interp(fu, f, ph)),
                            gm=float(-np.interp(f[j[0]], f, mag)) if len(j) else None,
                            ph_min_3k_fu=float(ph[m].min()),
                            t_1k=float(np.interp(1e3, f, mag)), t_20k=float(np.interp(2e4, f, mag)))


def loop_metrics(c, tag):
    c = dict(c, loopinj=True)
    s.run(s.netlist(c, "VIN vin 0 DC 0", f".control\nac dec 60 10 200Meg\nwrdata {tag}.txt v(outs) v(fbtop)\n.endc"), tag)
    return loop_from_file(tag)


def study_loopplot():
    """Redraw the loop-gain figures from the saved runs with loop_from_file's phase anchoring (no simulation)."""
    figs = {g: plt.subplots(2, 1, figsize=(8, 7), sharex=True) for g in ("main", "comp", "clead")}
    pick = {"drv": "main", "rm": "main", "tail": "main", "fb": "main", "cc": "comp", "rz": "comp", "tpc": "comp",
            "clead": "clead"}
    for name, d, o, g in [("ttc_baseline", "ttc", {}, "drv")] + variants():
        if g not in pick or name in INVALID:
            continue
        f, mag, ph, m = loop_from_file("loop_" + name)
        _, (a1, a2) = figs[pick[g]]
        a1.semilogx(f, mag, lw=.9, label=name); a2.semilogx(f, ph + 180, lw=.9, label=f"{name} (PM {m['pm']:.0f}°)")
    for g, title in (("main", "drivers, R_E, R_M, tail cascode, input/feedback"), ("comp", "Miller C/R sweep and two-pole"),
                     ("clead", "lead capacitor")):
        fig, (a1, a2) = figs[g]
        a1.axhline(0, color="k", lw=.8); a1.set_ylabel("|T| (dB)"); a1.legend(fontsize=6.5); a1.set_ylim(-40, 110)
        a1.set_title(f"Round 2 loop gain: {title}")
        a2.axhline(0, color="k", lw=.8); a2.set_ylim(-60, 200); a2.set_xlim(1e3, 2e8); a2.set_ylabel("180° + ∠T (°)")
        a2.set_xlabel("Frequency (Hz)  [below ≈ 3 kHz the servo's own loop is included; not shown]")
        a2.legend(fontsize=6.5)
        save(fig, f"01_loop_{g}.png")


def study_slewplot():
    """Square-wave figure from the saved runs: drivers with the low-pass off and on, and two-pole RTP 2.2 k."""
    fig, ax = plt.subplots()
    for name, filt, col, ls in (("ttc", 0, "tab:blue", "-"), ("ttc", 1, "tab:blue", "--"), ("mje", 0, "tab:orange", "-"),
                                ("mje", 1, "tab:orange", "--"), ("ttc_tpc_r2200", 0, "tab:red", "-"),
                                ("ttc_tpc_r2200", 1, "tab:red", "--")):
        d = s.wrdata(f"slew_{name}_{filt}.txt", 0); m = summary["slew"][f"{name}_{filt}"]
        ax.plot(d[:, 0] * 1e6, d[:, 1], color=col, ls=ls, lw=1,
                label=f"{name.replace('ttc_', 'TTC, ').replace('ttc', 'TTC').replace('mje', 'MJE')}, low-pass "
                      f"{'on' if filt else 'off'}: +{m['rise']:.0f}/−{m['fall']:.0f} V/µs, overshoot {m['overshoot_pct']:.0f} %")
    ax.set_xlim(9, 20); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Output (V)"); ax.legend(fontsize=7.5, loc="lower right")
    ax.set_title("±14 V square wave into 8 Ω (rising edge)")
    save(fig, "03_slew.png")


def study_loopfix():
    """Recompute the loop margins from the saved runs (no simulation)."""
    summary["loop"] = {k: loop_from_file("loop_" + k)[3] for k in summary["loop"]}


def study_loop():
    res = {}
    figs = {g: plt.subplots(2, 1, figsize=(8, 7), sharex=True) for g in ("main", "comp", "clead")}
    pick = {"drv": "main", "rm": "main", "tail": "main", "fb": "main", "cc": "comp", "rz": "comp", "tpc": "comp",
            "clead": "clead"}
    for name, d, o, g in [("ttc_baseline", "ttc", {}, "drv")] + variants():
        f, mag, ph, m = loop_metrics(base(d, **o), "loop_" + name)
        res[name] = m
        if g in pick:
            _, (a1, a2) = figs[pick[g]]
            a1.semilogx(f, mag, label=name); a2.semilogx(f, ph + 180, label=f"{name} (PM {m['pm']:.0f}°)")
    for g, title in (("main", "drivers, R_E, R_M, tail cascode, input/feedback"), ("comp", "Miller C/R sweep and two-pole"),
                     ("clead", "lead capacitor")):
        fig, (a1, a2) = figs[g]
        a1.axhline(0, color="k", lw=.8); a1.set_ylabel("|T| (dB)"); a1.legend(fontsize=6.5)
        a1.set_title(f"Round 2 loop gain: {title}")
        a2.axhline(0, color="k", lw=.8); a2.set_ylim(-60, 200); a2.set_ylabel("180° + ∠T (°)")
        a2.set_xlabel("Frequency (Hz)"); a2.legend(fontsize=6.5)
        save(fig, f"01_loop_{g}.png")
    summary["loop"] = res


# ------------------------------------------------------------------ 2. closed-loop response
def study_closed():
    res = {}
    fig, ax = plt.subplots()
    runs = [(f"{d}_F33", d, {}) for d in DRV] + [("ttc_F22", "ttc", fbk("F22"))]
    runs += [(n, d, o) for n, d, o, g in variants(("clead", "cc", "tpc"))]
    for name, d, o in runs:
        c = base(d, **o)
        tag = "cl_" + name
        s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", f".control\nac dec 50 0.01 20Meg\nwrdata {tag}.txt v(spk)\n.endc"), tag)
        f, (v,) = r1.read_ac(tag + ".txt", 1)
        g = 20 * np.log10(np.abs(v)); g1k = float(np.interp(1e3, f, g))
        hi = f[(f > 1e3) & (g < g1k - 3)]; lo = f[(f < 1e3) & (g < g1k - 3)]
        res[name] = dict(g1k=g1k, f3_hi=float(hi[0]) if len(hi) else None, f3_lo=float(lo[-1]) if len(lo) else None,
                         peak=float(g[f > 1e3].max() - g1k), g20k=float(np.interp(2e4, f, g) - g1k),
                         g100k=float(np.interp(1e5, f, g) - g1k))
        ax.semilogx(f, g, label=name)
    ax.set_ylim(0, 32); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)"); ax.legend(fontsize=6.5)
    ax.set_title("Closed-loop response into 8 Ω (servo on)")
    save(fig, "02_closed_loop.png")
    summary["closed"] = res


# ------------------------------------------------------------------ 3. slew rate
def study_slew():
    res = {}
    fig, ax = plt.subplots()
    runs = [(d, d, {}) for d in DRV]
    runs += [(n, d, o) for n, d, o, g in variants(("cc", "tpc", "clead")) if g != "clead" or "cl10p" in n]
    for name, d, o in runs:
        for filt in (False, True):
            # DC-coupled: with the servo on, the operating point is solved at the pulse's -0.7 V start value and the
            # saturated servo offsets the square wave by ~1.5 V; the servo plays no part on a microsecond edge
            c = dict(base(d, **o), infilt=filt, coupling="dc")
            tag = f"slew_{name}_{int(filt)}"
            s.run(s.netlist(c, "VIN vin 0 PULSE(-0.7 0.7 10u 1n 1n 25u 50u)",
                            f".control\ntran 2n 80u 0 2n\nlinearize v(outs)\nwrdata {tag}.txt v(outs)\n.endc"), tag)
            dd = s.wrdata(tag + ".txt", 0); t, v = dd[:, 0], dd[:, 1]
            sr = np.diff(v) / np.diff(t) / 1e6
            hi = v[(t > 10e-6) & (t < 35e-6)]; final = float(np.median(v[(t > 30e-6) & (t < 35e-6)]))
            res[f"{name}_{int(filt)}"] = dict(rise=float(sr.max()), fall=float(-sr.min()),
                                              overshoot_pct=float((hi.max() - final) / (2 * abs(final)) * 100))
            if name in DRV or filt:
                ax.plot(t * 1e6, v, lw=.8, label=f"{name}, low-pass {'on' if filt else 'off'}: "
                                                 f"+{sr.max():.0f}/−{-sr.min():.0f} V/µs")
    ax.set_xlim(8, 45); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Output (V)"); ax.legend(fontsize=6)
    ax.set_title("±14 V square wave, 8 Ω")
    save(fig, "03_slew.png")
    summary["slew"] = res


# ------------------------------------------------------------------ 4. THD
CASES_FULL = [("1k_10W_8", 1e3, 12.65, 8.0), ("20k_10W_8", 2e4, 12.65, 8.0), ("1k_20W_4", 1e3, 12.65, 4.0),
              ("1k_1W_8", 1e3, 4.0, 8.0)]
CASES_SHORT = CASES_FULL[:2]


RELAXED = " abstol=1e-10 chgtol=1e-14 itl4=1000"     # retry only: the 4 ohm runs can hit "timestep too small"


def thd_one(job):
    """One THD transient (worker process). Same method as round 1, plus a retry with relaxed tolerances and an
    oscillation check: RMS of everything above 100 kHz that is not a harmonic, relative to the fundamental."""
    tag, c, f0, vpk = job
    gain = 1 + c["rf"] / c["ri"]; T = 1 / f0; nskip, ncyc = 3, 6
    tstop = (nskip + ncyc) * T; npts = 4096 * ncyc; step = ncyc * T / npts
    for extra in ("", RELAXED):
        an = (f".options reltol=1e-6 vntol=1e-8{extra}\n.control\n"
              f"tran {step} {tstop} {nskip*T} {step/2}\nlinearize v(spk)\nwrdata {tag}.txt v(spk)\n.endc")
        try:
            s.run(s.netlist(c, f"VIN vin 0 SIN(0 {vpk / gain} {f0})", an), tag)
            break
        except RuntimeError:
            if extra:
                return tag, dict(error="timestep too small with relaxed tolerances too")
    d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
    tt = np.linspace(nskip * T, tstop, npts, endpoint=False)
    v = np.interp(tt, t, v); v = v - v.mean()
    X = np.abs(np.fft.rfft(v)) / (npts / 2); fr = np.fft.rfftfreq(npts, step)
    h = [X[ncyc * k] for k in range(1, 11)]
    mask = fr > 1e5; mask[[ncyc * k for k in range(1, len(X) // ncyc) if ncyc * k < len(X)]] = False
    return tag, dict(thd=float(np.sqrt(sum(x * x for x in h[1:])) / h[0] * 100), harm=[float(x / h[0]) for x in h],
                     amp=float(h[0]), hf_ratio=float(np.sqrt((X[mask] ** 2).sum()) / h[0]), relaxed=bool(extra))


def study_thd():
    from multiprocessing import Pool
    jobs = []
    for name, d, o, g in variants():
        cases = CASES_FULL if g in ("drv", "mis", "tpc") else CASES_SHORT
        for cn, f0, vpk, rl in cases:
            jobs.append((f"thd_{name}_{cn}", base(d, **o, rl=rl), f0, vpk))   # calibrated here, before forking
    res = {}
    with Pool(10) as pool:
        for tag, r in pool.imap_unordered(thd_one, jobs):
            res[tag] = r
            print(f"  {tag}: " + (f"{r['thd']:.5f} %  hf {r['hf_ratio']:.1e}{'  (relaxed)' if r['relaxed'] else ''}"
                                  if "thd" in r else r["error"]), flush=True)
    summary["thd"] = res
    plot_thd()


INVALID = ("ttc_rm1000", "ttc_rm1000_mismatch")    # mirror transistor saturated (R_M too large for this VAS)


def plot_thd():
    res = summary["thd"]
    fig, ax = plt.subplots(figsize=(11, 5))
    names = [n for n, *_ in variants() if n not in INVALID]
    x = np.arange(len(names))
    for k, (cn, col) in enumerate((("1k_10W_8", "tab:blue"), ("20k_10W_8", "tab:red"))):
        ax.bar(x + (k - .5) * .38, [res[f"thd_{n}_{cn}"].get("thd", np.nan) for n in names], .38, color=col,
               label={"1k_10W_8": "1 kHz", "20k_10W_8": "20 kHz"}[cn])
    ax.set_xticks(x, names, rotation=55, ha="right", fontsize=7.5); ax.set_yscale("log"); ax.set_ylabel("THD, H2–H10 (%)")
    ax.axhline(0.005, color="k", ls="--", lw=.8, label="REQ-07 0.005 % (1 kHz)")
    ax.axhline(0.01, color="grey", ls=":", lw=1, label="HW-DIST-002 0.01 % (20 kHz)"); ax.legend(fontsize=8)
    ax.set_title("THD at 10 W / 8 Ω, every round-2 variant")
    save(fig, "04_thd.png")
    # 20 kHz THD against loop gain at 20 kHz
    loop = summary["loop"]
    fig, ax = plt.subplots()
    for grp, col, lab in (("miller", "tab:blue", "Miller (Cc, Rz, R_E, R_M, drivers, feedback, Clead)"),
                          ("tpc", "tab:red", "Two-pole")):
        pts = [(loop[n]["t_20k"], res[f"thd_{n}_20k_10W_8"]["thd"], n) for n, d, o, g in variants()
               if n not in INVALID and ((g == "tpc") == (grp == "tpc"))]
        ax.scatter([p[0] for p in pts], [p[1] for p in pts], color=col, s=18, label=lab)
        for t, v, n in pts:
            if grp == "tpc" or n in ("ttc_re100", "ttc_cc22p", "ttc_cc100p", "ttc_re220"):
                ax.annotate(n.replace("ttc_", ""), (t, v), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_yscale("log"); ax.axhline(0.01, color="grey", ls=":", lw=1)
    ax.set_xlabel("Loop gain at 20 kHz (dB)"); ax.set_ylabel("THD at 20 kHz, 10 W / 8 Ω (%)"); ax.legend(fontsize=8)
    ax.set_title("20 kHz distortion falls with the loop gain at 20 kHz")
    save(fig, "09_thd_vs_loopgain.png")


def study_thdplot():
    plot_thd()


# ------------------------------------------------------------------ 5. noise
def noise_of(c, tag):
    s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1",
                    f".control\nnoise v(spk) VIN dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum\n.endc"), tag)
    d = s.wrdata(tag + ".txt", 0); f, n = d[:, 0], d[:, 1]
    m = (f >= 20) & (f <= 2e4)
    return f, n, dict(unweighted_uV=float(np.sqrt(np.trapezoid(n[m] ** 2, f[m]))) * 1e6,
                      a_uV=float(np.sqrt(np.trapezoid((n[m] * r1.aweight(f[m])) ** 2, f[m]))) * 1e6,
                      en_in_1k=float(np.interp(1e3, f, n)) / (1 + c["rf"] / c["ri"]) * 1e9)


def study_noise():
    res = {}
    fig, ax = plt.subplots()
    runs = [("ttc_baseline", "ttc", {})]
    runs += [(n, d, o) for n, d, o, g in variants(("drv", "rm", "tail", "fb", "tpc")) if n.startswith("ttc")]
    runs += [(f"ttc_servo_{op}", "ttc", dict(servo_op=op)) for op in ("TL071H", "OPA141")]
    runs += [("ttc_caps", "ttc", dict(coupling="caps"))]
    for name, d, o in runs:
        f, n, m = noise_of(base(d, **o), "noise_" + name)
        res[name] = m
        ax.loglog(f, n * 1e9, label=f"{name}: {m['a_uV']:.1f} µV(A)")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Output noise (nV/√Hz)"); ax.legend(fontsize=6.5)
    ax.set_title("Output noise at the speaker, driven from 47 Ω (budget 30 µV(A))")
    save(fig, "05_noise.png")
    summary["noise"] = res


# ------------------------------------------------------------------ 6. PSRR (tail cascode)
def study_psrr():
    res = {}
    fig, ax = plt.subplots()
    for casc in (False, True):
        for rail in ("vcc", "vee"):
            c = base("ttc", tail_cascode=casc, rail_ac=rail)
            tag = f"psrr_{rail}_{int(casc)}"
            s.run(s.netlist(c, "VIN vin 0 DC 0", f".control\nac dec 30 10 1Meg\nwrdata {tag}.txt v(spk)\n.endc"), tag)
            f, (v,) = r1.read_ac(tag + ".txt", 1)
            g = 20 * np.log10(np.abs(v))
            res[tag] = {f"{int(fx)}": float(np.interp(fx, f, g)) for fx in (100, 1e3, 1e4, 2e4, 1e5)}
            ax.semilogx(f, g, label=f"{'+' if rail == 'vcc' else '−'}V_PA, tail {'cascoded' if casc else 'plain'}")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Rail → speaker (dB)"); ax.legend(fontsize=8)
    ax.set_title("Supply rejection, plain vs cascoded input-pair tail")
    save(fig, "06_psrr.png")
    summary["psrr"] = res


# ------------------------------------------------------------------ 7. thermal (TL431 model heated with the chassis air)
def study_thermal():
    ths_list = np.arange(25, 66, 5.0)
    res = {}
    fig, ax = plt.subplots()
    scen = [(d, "body", 5100.0, 1500.0) for d in DRV] + [(d, "heatsink", 3000.0, 470.0) for d in DRV]
    for d, sensor, r1v, rde in scen:
        c0 = base(d, r1=r1v, rde=rde)
        iq = []
        for ths in ths_list:
            t = r1.hot_temps(ths, rde, sensor)
            iq.append(s.idle_current(dict(c0, **t, tglobal=t["tair"]), "th")["i(vdn)"] * 1e3)
        key = f"{d}_{sensor}_r1_{int(r1v)}_rde{int(rde)}"
        res[key] = dict(ths=ths_list.tolist(), iq_mA=iq, rb=c0["rb"], r2=c0["r2"],
                        iq_45=float(np.interp(45, ths_list, iq)), iq_55=float(np.interp(55, ths_list, iq)))
        ax.plot(ths_list, iq, "o-", ms=3, label=f"{DRV[d]}, sensor {sensor}, n={1 + r1v / c0['r2']:.1f}, R10 {rde:.0f} Ω")
    ax.axhspan(405, 495, color="green", alpha=.12, label="450 mA ± 10 %"); ax.axhline(450, color="k", lw=.8)
    ax.set_xlabel("Heatsink temperature (°C)"); ax.set_ylabel("Idle current (mA)"); ax.legend(fontsize=7)
    ax.set_title("Idle-current drift with vendor models (TI TL431 at chassis-air temperature)")
    save(fig, "07_thermal.png")
    summary["thermal"] = res
    ratio = {}
    for d in DRV:
        rows = []
        for r1v in (4300.0, 5100.0, 5600.0, 6200.0, 6800.0):
            c0 = base(d, r1=r1v)
            vals = [s.idle_current(dict(c0, **r1.hot_temps(t, 1500.0, "body"), tglobal=r1.hot_temps(t, 1500.0, "body")["tair"]),
                                   "th")["i(vdn)"] * 1e3 for t in (45.0, 55.0)]
            rows.append(dict(r1=r1v, n=1 + r1v / c0["r2"], rb=c0["rb"], r2=c0["r2"], trim=c0["r2"] - 910.0,
                             iq_45=vals[0], iq_55=vals[1]))
        ratio[d] = rows
    summary["thermal_ratio"] = ratio


# ------------------------------------------------------------------ 8. DC handling: coupling capacitors vs servo
def study_dc():
    res = {}
    for match, mo in (("matched", {}), ("mismatched", MISMATCH)):
        for fk in FB:
            for opt in ("caps", "OPA134", "TL071H", "OPA141", "TL071H_max", "OPA141_max"):
                if opt == "caps":
                    o = dict(coupling="caps")
                else:
                    op = opt.split("_")[0]
                    extra = s.SERVO_OPS[op]["vos_max"] - s.SERVO_OPS[op]["vos"] if opt.endswith("_max") else 0.0
                    o = dict(coupling="servo_esp", servo_op=op, vos_servo=extra)
                r = s.idle_current(base("ttc", **fbk(fk), **o, **mo), f"dc_{match}_{fk}_{opt}")
                res[f"{match}_{fk}_{opt}"] = dict(vout_dc_mV=r["v(outs)"] * 1e3, iq=r["i(vdn)"] * 1e3)
        # mirror resistor vs output offset (capacitor coupling, where nothing nulls it)
        for m in RM_SWEEP:
            r = s.idle_current(base("ttc", coupling="caps", rm=m, **mo), f"dc_{match}_rm{int(m)}")
            res[f"{match}_caps_rm{int(m)}"] = dict(vout_dc_mV=r["v(outs)"] * 1e3)
    # low-frequency response and DC-step recovery (20 mV at the input at t = 1 s)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for fk in ("F33", "F22"):
        for opt in ("caps", "servo_esp"):
            c = base("ttc", **fbk(fk), coupling=opt)
            tag = f"lf_{fk}_{opt}"
            s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", f".control\nac dec 40 0.01 10k\nwrdata {tag}.txt v(spk)\n.endc"), tag)
            f, (v,) = r1.read_ac(tag + ".txt", 1)
            g = 20 * np.log10(np.abs(v)); g -= np.interp(1e3, f, g); ph = np.degrees(np.angle(v))
            res[tag] = dict(lf3=float(f[np.where(g > -3)[0][0]]), g1=float(np.interp(1, f, g)),
                            ph20=float(np.interp(20, f, ph)), peak=float(g[f < 100].max()))
            a1.semilogx(f, g, label=tag); a2.semilogx(f, ph, label=tag)
            tag = f"step_{fk}_{opt}"
            s.run(s.netlist(c, "VIN vin 0 PWL(0 0 1 0 1.001 20m 30 20m)",
                            f".control\ntran 1m 12 0 5m\nlinearize v(outs)\nwrdata {tag}.txt v(outs)\n.endc"), tag)
            d = s.wrdata(tag + ".txt", 0); t, vv = d[:, 0], d[:, 1]; mk = t > 0.9
            res[tag] = dict(step_peak_mV=float(np.abs(vv[mk] - vv[mk][0]).max() * 1e3),
                            final_mV=float(vv[-1] * 1e3))
    a1.set_ylim(-30, 3); a1.set_ylabel("Gain re 1 kHz (dB)"); a1.legend(fontsize=7)
    a2.set_ylabel("Phase (°)"); a2.set_xlabel("Frequency (Hz)")
    a1.set_title("Low-frequency response: coupling capacitors vs ESP servo")
    save(fig, "08_dc_lf.png")
    summary["dc"] = res


STUDIES = dict(slewplot=study_slewplot, loopplot=study_loopplot, thdplot=study_thdplot, loopfix=study_loopfix, loop=study_loop, closed=study_closed, slew=study_slew, thd=study_thd, noise=study_noise,
               psrr=study_psrr, thermal=study_thermal, dc=study_dc)

if __name__ == "__main__":
    for name in (sys.argv[1:] or STUDIES):
        print("running", name, flush=True)
        STUDIES[name]()
        json.dump(summary, open(SUMMARY, "w"), indent=1)
        print(json.dumps(summary.get(name, summary.get("loop")), indent=1)[:2500], flush=True)
