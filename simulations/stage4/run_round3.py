"""Stage 4 round 3: compensation and input-pair degeneration (DEC-27), the input filter, the input/feedback network and
the driver resistor R10, then the checks of the recommended design. Writes out/round3/summary.json and plots/round3/.

The source is the front end's output buffer (TI OPA1612 model, 47 ohm), so the input filter is tested with what drives
it. Every candidate study runs with the input filter (220 ohm + 2.7 nF) on and off. Nothing here is a decision: the
report gives the data and a recommendation; the hardware documents keep these items open until the designer decides.

Run: python run_round3.py <study> ...
  A (candidates x filter): loop closed square clip thd imd noise
  B (sweeps on the recommended compensation): fbsweep r10
  C (recommended design): tol thiele psrr swing driver thermal dc band
"""
import json, os, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stage4 as s
import run_studies as r1
import run_round2 as r2

s.OUT = os.path.join(s.HERE, "out", "round3"); os.makedirs(s.OUT, exist_ok=True)
PLOTS = os.path.join(s.HERE, "plots", "round3"); os.makedirs(PLOTS, exist_ok=True)
SUMMARY = os.path.join(s.OUT, "summary.json")
summary = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                     "font.size": 10, "axes.titlesize": 11})

# --------------------------------------------------------------------------------------------- configuration
# Fixed by CR-23 (Hardware Rev. 0.5): TTC004B/TTA004B, R_M 470, simple tail, ESP servo; Rev. 2.0 supply RC filter.
# Reference values for what this round sweeps (NOT decisions): input/feedback, input filter, R10, compensation, R_E.
REF = dict(devices="vendor", drivers="ttc", tl431="ti", bias="two", r1=4300.0, rm=470.0, tail_cascode=False,
           coupling="servo_esp", servo_op="OPA141", rcfilt=True, buffer="opa1612", rth=10.0,
           rin=3300.0, rf=3300.0, ri=174.0, clead=1.0e-12, rinj=33000.0, rde=1500.0, infilt=True)
CAND = {
    "m220": dict(re=220.0, comp="miller", label="Miller 47 pF, R_E 220 Ω"),
    "m100": dict(re=100.0, comp="miller", label="Miller 47 pF, R_E 100 Ω"),
    "t220_r1k5": dict(re=220.0, comp="tpc", tpc_r=1500.0, label="Two-pole, RTP 1.5 kΩ, R_E 220 Ω"),
    "t220_r2k2": dict(re=220.0, comp="tpc", tpc_r=2200.0, label="Two-pole, RTP 2.2 kΩ, R_E 220 Ω"),
    "t220_r3k3": dict(re=220.0, comp="tpc", tpc_r=3300.0, label="Two-pole, RTP 3.3 kΩ, R_E 220 Ω"),
    "t100_r1k5": dict(re=100.0, comp="tpc", tpc_r=1500.0, label="Two-pole, RTP 1.5 kΩ, R_E 100 Ω"),
    "t100_r2k2": dict(re=100.0, comp="tpc", tpc_r=2200.0, label="Two-pole, RTP 2.2 kΩ, R_E 100 Ω"),
    "t100_r3k3": dict(re=100.0, comp="tpc", tpc_r=3300.0, label="Two-pole, RTP 3.3 kΩ, R_E 100 Ω"),
}
REC = os.environ.get("R3_REC", "t100_r2k2")              # recommended compensation after part A
# input / feedback combinations (gain 1 + Rf/Ri = 20, Ri E96; Clead keeps Rf x Clead = 3.3 ns; injection 10 x Rf)
FBS = [(rin, rf, ri, cl) for rin in (3300.0, 22000.0)
       for rf, ri, cl in ((1000.0, 52.3, 3.3e-12), (2200.0, 115.0, 1.5e-12), (3300.0, 174.0, 1.0e-12),
                          (22000.0, 1150.0, 0.15e-12))]
# equal pairs below 3.3 kOhm (Rin = Rf, low for thermal noise; designer's criterion)
FBS += [(1000.0, 1000.0, 52.3, 3.3e-12), (2200.0, 2200.0, 115.0, 1.5e-12)]
_fb = [float(x) for x in os.environ.get("R3_FB", "3300,3300,174,1e-12").split(",")]
FB_REC = tuple(_fb)                                       # recommended after part B (input/feedback)
R10S = (470.0, 680.0, 1000.0, 1500.0, 2200.0, 3300.0)
R10_REC = float(os.environ.get("R3_R10", "1500"))        # recommended after part B (R10)
FILT_REC = os.environ.get("R3_FILT", "1") == "1"         # recommended after part A (input filter)
_cal = {}


def fmt_r(r):
    return f"{r/1e3:g} kΩ" if r >= 1000 else f"{r:g} Ω"


def fb_kw(fb):
    rin, rf, ri, cl = fb
    return dict(rin=rin, rf=rf, ri=ri, clead=cl, rinj=10 * rf)


def fb_label(fb):
    rin, rf, ri, cl = fb
    return f"Rin {fmt_r(rin)} · Rf {fmt_r(rf)} / Ri {fmt_r(ri)} · Clead {cl*1e12:g} pF"


def fb_key(fb):
    return f"rin{int(fb[0])}_rf{int(fb[1])}"


def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, name)); plt.close(fig)


def base(**kw):
    """Configuration trimmed to 450 mA with every part at 25 C (cached per bias-relevant settings)."""
    c = s.cfg(**REF); c.update({k: v for k, v in kw.items() if k != "label"})
    key = (c["r1"], c["rde"], c["drivers"], c["rcfilt"], c["coupling"])
    if key not in _cal:
        _cal[key] = s.calibrate_two(dict(c, rl=8.0, cload=0.0), f"cal_{len(_cal)}", rb_list=s.RB_E24_EXT)
    c2 = dict(c); c2.update({k: _cal[key][k] for k in ("r2", "rb")})
    return c2


def rec(**kw):
    """Recommended design (compensation, input/feedback, filter, R10) with overrides."""
    return base(**{**CAND[REC], **fb_kw(FB_REC), "infilt": FILT_REC, "rde": R10_REC, "rth": 4.7, **kw})


def pool_map(fn, jobs, n=10):
    from multiprocessing import Pool
    with Pool(min(n, len(jobs))) as p:
        return dict(p.imap_unordered(fn, jobs))


FILT = {True: "filter on", False: "filter off"}


# --------------------------------------------------------------------------------------------- loop gain
def loop_full(c, tag):
    """Loop gain 0.01 Hz - 200 MHz. VINJ breaks the main feedback and the servo together (both sense fbtop), so the
    curve is the whole loop at every frequency. Phase unwrapped from 200 MHz downward, anchored at crossover."""
    c = dict(c, loopinj=True)
    s.run(s.netlist(c, "VIN vin 0 DC 0", f".control\nac dec 40 0.01 200Meg\nwrdata {tag}.txt v(outs) v(fbtop)\n.endc"), tag)
    f, (vo, vf) = r1.read_ac(tag + ".txt", 2)
    T = -vo / vf
    mag = 20 * np.log10(np.abs(T))
    ph = np.degrees(np.unwrap(np.angle(T[::-1])))[::-1]
    i = np.where(np.diff(np.sign(mag)) < 0)[0][-1]
    fu = float(np.interp(0, [mag[i + 1], mag[i]], [f[i + 1], f[i]]))
    ph -= 360 * np.ceil(np.interp(fu, f, ph) / 360)
    j = np.where((f > fu) & (ph < -180))[0]
    band = (f > 1.0) & (f < fu)
    k = np.argmin(ph[band])
    m = dict(fu=fu, pm=float(180 + np.interp(fu, f, ph)), gm=float(-np.interp(f[j[0]], f, mag)) if len(j) else None,
             ph_min=float(ph[band][k]), f_ph_min=float(f[band][k]), t_at_ph_min=float(mag[band][k]),
             t_1k=float(np.interp(1e3, f, mag)), t_20k=float(np.interp(2e4, f, mag)), t_1hz=float(np.interp(1, f, mag)))
    return f, mag, ph, m


def plot_loop(curves, title, name):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7.5), sharex=True)
    for lab, f, mag, ph, m, kw in curves:
        a1.semilogx(f, mag, lw=.9, label=lab, **kw)
        a2.semilogx(f, ph, lw=.9, label=f"{lab}: PM {m['pm']:.0f}°, GM {m['gm'] or 0:.0f} dB", **kw)
    a1.axhline(0, color="k", lw=.8); a1.set_ylabel("Loop gain |T| (dB)"); a1.set_ylim(-60, 140); a1.legend(fontsize=7)
    a1.set_title(title)
    a2.axhline(-180, color="r", lw=1, ls="--")
    a2.text(0.012, -195, "−180°: the loop oscillates only if |T| = 0 dB at this phase", color="r", fontsize=8)
    a2.set_ylim(-270, 0); a2.set_yticks(range(-270, 1, 45)); a2.set_ylabel("Phase of T (°)")
    a2.set_xlabel("Frequency (Hz)"); a2.set_xlim(0.01, 2e8); a2.legend(fontsize=6.5, loc="upper right")
    save(fig, name)


def study_loop():
    res = {}
    curves = []
    for k, o in CAND.items():
        for filt in (True, False):
            f, mag, ph, m = loop_full(base(**o, infilt=filt), f"loop_{k}_f{int(filt)}")
            res[f"{k}_f{int(filt)}"] = m
            if filt:
                curves.append((o["label"], f, mag, ph, m, {}))
    plot_loop(curves, "Loop gain of the candidates, 0.01 Hz – 200 MHz (input filter on, OPA1612 buffer)",
              "01_loop_candidates.png")
    curves = []
    for k, st in (("m220", ":"), ("t100_r2k2", "-")):
        for filt, col in ((True, "tab:blue"), (False, "tab:red")):
            f, mag, ph, m = loop_full(base(**CAND[k], infilt=filt), f"loop_{k}_f{int(filt)}")
            curves.append((f"{CAND[k]['label']}, {FILT[filt]}", f, mag, ph, m, dict(color=col, ls=st)))
    plot_loop(curves, "Input filter on and off: loop gain of Stage 4", "02_loop_filter.png")
    summary["loop"] = res


# --------------------------------------------------------------------------------------------- closed loop, buffer
def study_closed():
    """Response from the buffer input to the speaker, and at the buffer output (does the buffer peak into the
    filter capacitance?), filter on and off."""
    res = {}
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    for k in ("m220", "t100_r2k2"):
        for filt, col in ((True, "tab:blue"), (False, "tab:red")):
            tag = f"cl_{k}_f{int(filt)}"
            s.run(s.netlist(base(**CAND[k], infilt=filt), "VIN vin 0 DC 0 AC 1",
                            f".control\nac dec 50 0.01 50Meg\nwrdata {tag}.txt v(spk) v(vin)\n.endc"), tag)
            f, (v, vb) = r1.read_ac(tag + ".txt", 2)
            g = 20 * np.log10(np.abs(v)); gb = 20 * np.log10(np.abs(vb)); g1k = float(np.interp(1e3, f, g))
            hi = f[(f > 1e3) & (g < g1k - 3)]; lo = f[(f < 1e3) & (g < g1k - 3)]
            res[f"{k}_f{int(filt)}"] = dict(g1k=g1k, f3_hi=float(hi[0]), f3_lo=float(lo[-1]) if len(lo) else None,
                                            peak=float(g[f > 1e3].max() - g1k), g20k=float(np.interp(2e4, f, g) - g1k),
                                            g100k=float(np.interp(1e5, f, g) - g1k),
                                            buf_peak=float(gb.max()), buf_f3=float(f[np.where(gb < -3)[0][0]]))
            ls = ":" if k == "m220" else "-"
            a1.semilogx(f, g, color=col, ls=ls, label=f"{CAND[k]['label']}, {FILT[filt]}: −3 dB {hi[0]/1e3:.0f} kHz")
            a2.semilogx(f, gb, color=col, ls=ls, label=f"{CAND[k]['label']}, {FILT[filt]}")
    a1.set_ylim(0, 30); a1.set_ylabel("Buffer input → speaker (dB)"); a1.legend(fontsize=7)
    a1.set_title("Closed-loop response through the OPA1612 buffer, input filter on and off")
    a2.set_ylim(-20, 3); a2.set_ylabel("Buffer output (dB)"); a2.set_xlabel("Frequency (Hz)"); a2.legend(fontsize=7)
    a2.set_xlim(1, 5e7)
    save(fig, "03_closed_filter.png")
    summary["closed"] = res


# --------------------------------------------------------------------------------------------- square wave
def square_one(c, tag, amp=0.7, tend=80e-6):
    """+/-amp at the buffer input (x20 at the output), 20 kHz; DC-coupled (servo off: it plays no part in a
    microsecond edge, and with it on the solver starts from the pulse's initial value)."""
    # 20 ns edges at the buffer input (a 1 ns step stalls the TI buffer model; the OPA1612 output edge is set by
    # its own 27 V/us anyway)
    for extra in ("", r2.RELAXED):
        try:
            s.run(s.netlist(dict(c, coupling="dc"), f"VIN vin 0 PULSE(-{amp} {amp} 10u 20n 20n 25u 50u)",
                            f".options{extra or ' reltol=1e-5'}\n.control\ntran 2n {tend} 0 2n\n"
                            f"linearize v(outs) v(spk) v(vin)\nwrdata {tag}.txt v(outs) v(spk) v(vin)\n.endc"), tag)
            break
        except RuntimeError:
            if extra:
                raise
    d = s.wrdata(tag + ".txt", 0); t, v, vs, vb = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
    sr = np.diff(v) / np.diff(t) / 1e6
    lo = float(np.median(vs[(t > 8e-6) & (t < 9.9e-6)])); fin = float(np.median(vs[(t > 30e-6) & (t < 35e-6)]))
    blo = float(np.median(vb[(t > 8e-6) & (t < 9.9e-6)])); bfin = float(np.median(vb[(t > 30e-6) & (t < 35e-6)]))
    return dict(rise=float(sr.max()), fall=float(-sr.min()),
                overshoot_pct=float((vs[(t > 10e-6) & (t < 35e-6)].max() - fin) / (fin - lo) * 100),
                buf_overshoot_pct=float((vb[(t > 10e-6) & (t < 35e-6)].max() - bfin) / (bfin - blo) * 100))


def study_square():
    res = {}
    for k, o in CAND.items():
        for filt in (True, False):
            res[f"{k}_f{int(filt)}"] = square_one(base(**o, infilt=filt), f"sq_{k}_f{int(filt)}")
    summary["square"] = res
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    for ax, k in zip(axs, ("m220", "t100_r2k2")):
        for filt, col in ((False, "tab:red"), (True, "tab:blue")):
            d = s.wrdata(f"sq_{k}_f{int(filt)}.txt", 0); r = res[f"{k}_f{int(filt)}"]
            ax.plot(d[:, 0] * 1e6, d[:, 3], color=col, lw=1,
                    label=f"{FILT[filt]}: +{r['rise']:.0f} / −{r['fall']:.0f} V/µs, overshoot {r['overshoot_pct']:.0f} %")
        ax.set_xlim(9, 16); ax.set_xlabel("Time (µs)"); ax.set_title(CAND[k]["label"])
        ax.legend(fontsize=8, loc="lower right")
    axs[0].set_ylabel("Speaker terminal (V)")
    fig.suptitle("±14 V square wave into 8 Ω, rising edge (slew rate measured at the amplifier output)")
    save(fig, "05_square.png")


# --------------------------------------------------------------------------------------------- clipping
def clip_one(job):
    """Sine overdriven to twice the clipping level for 5 cycles, then a 2 V peak sine from a zero crossing.
    Error = output minus the same run without the burst; recovery = time until |error| < 20 mV after the release."""
    tag, c, f0 = job
    gain = 1 + c["rf"] / c["ri"]; T = 1 / f0; nb = 5; trel = (2 + nb) * T; tstop = trel + 4 * T + 200e-6
    big, small = 44.0 / gain, 2.0 / gain
    out = {}
    for name, amp1 in (("burst", big), ("ref", small)):
        src = (f"BIN vin 0 V=sin(6.283185307*{f0}*time)*(({small})+(({amp1})-({small}))*u(time-{2*T})*u({trel}-time))")
        tg = f"{tag}_{name}"
        for extra in (" reltol=1e-5", r2.RELAXED):
            an = (f".options{extra}\n.control\ntran {T/400} {tstop} 0 {T/400}\n"
                  f"linearize v(spk)\nwrdata {tg}.txt v(spk)\n.endc")
            try:
                s.run(s.netlist(c, src, an), tg); break
            except RuntimeError:
                if extra == r2.RELAXED:
                    return tag, dict(error="timestep too small")
        d = s.wrdata(tg + ".txt", 0); out[name] = (d[:, 0], d[:, 1])
    t, vb = out["burst"]; vr = np.interp(t, *out["ref"])
    err = vb - vr; m = t > trel
    bad = np.where(np.abs(err[m]) > 0.02)[0]
    rec_t = float(t[m][bad[-1]] - trel) if len(bad) else 0.0
    mb = (t > 3 * T) & (t < trel)
    tt = np.linspace(3 * T, trel, 4000, endpoint=False); vv = np.interp(tt, t, vb)
    X = np.abs(np.fft.rfft(vv)); fr = np.fft.rfftfreq(len(vv), tt[1] - tt[0])
    harm = np.isclose(fr / f0, np.round(fr / f0), atol=1e-6)
    return tag, dict(recovery_us=rec_t * 1e6, err_after_10us_mV=float(np.abs(err[t > trel + 10e-6]).max() * 1e3),
                     peak_clip_V=float(np.abs(vb[mb]).max()),
                     nonharm_hf=float(X[(~harm) & (fr > 3e5)].max() / X.max()))


def study_clip():
    jobs = [(f"clip_{k}_f{int(filt)}_{int(f0/1e3)}k", base(**o, infilt=filt), f0)
            for k, o in CAND.items() for filt in (True, False) for f0 in (1e3, 10e3)]
    res = pool_map(clip_one, jobs)
    summary["clip"] = res
    fig, axs = plt.subplots(2, 2, figsize=(12, 7))
    for col, k in enumerate(("m220", "t100_r2k2")):
        for filt, c_ in ((False, "tab:red"), (True, "tab:blue")):
            tg = f"clip_{k}_f{int(filt)}_10k"
            db = s.wrdata(tg + "_burst.txt", 0); dr = s.wrdata(tg + "_ref.txt", 0)
            t = db[:, 0]; err = db[:, 1] - np.interp(t, dr[:, 0], dr[:, 1]); r = res[tg]
            axs[0, col].plot(t * 1e6, db[:, 1], color=c_, lw=.8, label=f"{FILT[filt]}")
            axs[1, col].plot(t * 1e6, err * 1e3, color=c_, lw=.8,
                             label=f"{FILT[filt]}: back within 20 mV in {r['recovery_us']:.1f} µs")
        axs[0, col].set_title(f"{CAND[k]['label']}: 10 kHz, 2× overdrive, then 2 V peak")
        axs[0, col].set_ylabel("Speaker (V)"); axs[0, col].legend(fontsize=8)
        axs[1, col].set_xlim(680, 760); axs[1, col].set_ylim(-200, 200)
        axs[1, col].axvline(700, color="grey", ls=":"); axs[1, col].set_xlabel("Time (µs)  [overdrive ends at 700 µs]")
        axs[1, col].set_ylabel("Output − unclipped run (mV)"); axs[1, col].legend(fontsize=8)
    save(fig, "06_clipping.png")


# --------------------------------------------------------------------------------------------- THD, IMD, noise
CASES = [("1k_10W_8", 1e3, 12.65, 8.0), ("20k_10W_8", 2e4, 12.65, 8.0), ("1k_20W_4", 1e3, 12.65, 4.0),
         ("1k_1W_8", 1e3, 4.0, 8.0)]


def study_thd():
    jobs = [(f"thd_{k}_f{int(filt)}_{cn}", base(**o, infilt=filt, rl=rl), f0, vpk)
            for k, o in CAND.items() for filt in (True, False) for cn, f0, vpk, rl in CASES]
    res = pool_map(r2.thd_one, jobs)
    summary["thd"] = res
    plot_thd()


SHORT = {"m220": "Miller\nR_E 220", "m100": "Miller\nR_E 100", "t220_r1k5": "2-pole\nRTP 1.5k\nR_E 220",
         "t220_r2k2": "2-pole\nRTP 2.2k\nR_E 220", "t220_r3k3": "2-pole\nRTP 3.3k\nR_E 220",
         "t100_r1k5": "2-pole\nRTP 1.5k\nR_E 100", "t100_r2k2": "2-pole\nRTP 2.2k\nR_E 100",
         "t100_r3k3": "2-pole\nRTP 3.3k\nR_E 100"}


def plot_thd():
    res = summary["thd"]
    fig, axs = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    x = np.arange(len(CAND))
    for ax, cn, lim, ttl in zip(axs, ("1k_10W_8", "20k_10W_8"), (0.005, 0.01),
                                ("1 kHz, 10 W / 8 Ω (REQ-07: 0.005 %)", "20 kHz, 10 W / 8 Ω (HW-DIST-002: 0.01 %)")):
        for j, filt in enumerate((True, False)):
            ax.bar(x + (j - .5) * .38, [res[f"thd_{k}_f{int(filt)}_{cn}"].get("thd", np.nan) for k in CAND], .38,
                   label=FILT[filt], color=("tab:blue", "tab:red")[j])
        ax.axhline(lim, color="k", ls="--", lw=.8)
        ax.set_xticks(x, [SHORT[k] for k in CAND], fontsize=7.5)
        ax.set_yscale("log"); ax.set_title(ttl); ax.legend(fontsize=8)
    axs[0].set_ylabel("THD, harmonics 2–10 (%)")
    save(fig, "04_thd.png")


IMD_DEF = {"smpte": (60.0, 7020.0, 10.08, 2.52, 60.0, 1, 4), "ccif": (19e3, 20e3, 6.3, 6.3, 1e3, 2, 4)}


def imd_one(job):
    """SMPTE (60 Hz + 7.02 kHz, 4:1) or CCIF (19 + 20 kHz, 1:1), 12.6 V peak sum into 8 ohm; >= 512 points per cycle
    of the highest tone. SMPTE: RMS of f2 +/- n f1 (n = 1..4) re f2. CCIF: 1 kHz product re one tone (conservative)."""
    tag, c, kind = job
    gain = 1 + c["rf"] / c["ri"]
    f1, f2, a1, a2, fb, nskip, nwin = IMD_DEF[kind]
    T = 1 / fb; npts = 2 ** 18 if kind == "smpte" else 2 ** 16; step = nwin * T / npts; tstop = (nskip + nwin) * T
    src = f"VIN vin vin2 SIN(0 {a1 / gain} {f1})\nVIN2 vin2 0 SIN(0 {a2 / gain} {f2})"
    for extra in ("", r2.RELAXED):
        an = (f".options reltol=1e-6 vntol=1e-8{extra}\n.control\n"
              f"tran {step} {tstop} {nskip*T} {step}\nlinearize v(spk)\nwrdata {tag}.txt v(spk)\n.endc")
        try:
            s.run(s.netlist(c, src, an), tag); break
        except RuntimeError:
            if extra:
                return tag, dict(error="timestep too small")
    d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
    tt = np.linspace(nskip * T, tstop, npts, endpoint=False)
    v = np.interp(tt, t, v); v -= v.mean()
    X = np.abs(np.fft.rfft(v)) / (npts / 2); df = 1 / (nwin * T)
    A = lambda fx: float(X[int(round(fx / df))])
    if kind == "smpte":
        sb = [A(f2 + n * f1) for n in range(1, 5)] + [A(f2 - n * f1) for n in range(1, 5)]
        return tag, dict(imd=float(np.sqrt(sum(x * x for x in sb)) / A(f2) * 100))
    return tag, dict(imd=A(f2 - f1) / A(f2) * 100, d3=max(A(2 * f1 - f2), A(2 * f2 - f1)) / A(f2) * 100)


def study_imd():
    jobs = [(f"imd_{k}_f{int(filt)}_{kind}", base(**o, infilt=filt), kind)
            for k, o in CAND.items() for filt in (True, False) for kind in ("smpte", "ccif")]
    summary["imd"] = pool_map(imd_one, jobs)


def study_noise():
    res = {}
    fig, ax = plt.subplots(figsize=(9, 5))
    for k, o in CAND.items():
        for filt in (True, False):
            f, n, m = r2.noise_of(base(**o, infilt=filt), f"noise_{k}_f{int(filt)}")
            res[f"{k}_f{int(filt)}"] = m
            if k in ("m220", "m100", "t220_r2k2", "t100_r2k2"):
                col = {"m220": "tab:blue", "m100": "tab:orange", "t220_r2k2": "tab:green", "t100_r2k2": "tab:red"}[k]
                ax.loglog(f, n * 1e9, ls="-" if filt else ":", lw=1.1, color=col,
                          label=f"{o['label']}, {FILT[filt]}: {m['a_uV']:.1f} µV(A)")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Output noise density (nV/√Hz)"); ax.legend(fontsize=7)
    ax.set_title("Noise at the speaker: OPA1612 buffer + Stage 4, buffer input shorted (budget 30 µV(A))")
    save(fig, "07_noise.png")
    summary["noise"] = res


# --------------------------------------------------------------------------------------------- B1 input/feedback
def study_fbsweep():
    """Input resistor and feedback network on the recommended compensation, filter on and off."""
    res = {}
    for fb in FBS:
        for filt in (True, False):
            c = base(**CAND[REC], **fb_kw(fb), infilt=filt)
            key = f"{fb_key(fb)}_f{int(filt)}"
            m = loop_full(c, f"fbl_{key}")[3]
            tag = f"fbcl_{key}"
            s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", f".control\nac dec 40 1 20Meg\nwrdata {tag}.txt v(spk)\n.endc"),
                  tag)
            f, (v,) = r1.read_ac(tag + ".txt", 1); g = 20 * np.log10(np.abs(v)); g1k = float(np.interp(1e3, f, g))
            m.update(f3_hi=float(f[(f > 1e3) & (g < g1k - 3)][0]), peak=float(g[f > 1e3].max() - g1k), g1k=g1k)
            if filt:
                m.update(r2.noise_of(c, f"fbn_{key}")[2])
                log = s.run(s.netlist(dict(c, **r2.MISMATCH), "VIN vin 0 DC 0",
                                      ".control\nop\nprint v(outs) v(sv)\n.endc"), f"fbdc_{key}")
                v_ = {a: float(b) for a, b in re.findall(r"(\S+) = (\S+)", log) if a.startswith("v(")}
                m.update(vout_mV=v_["v(outs)"] * 1e3, servo_V=v_["v(sv)"])
            res[key] = m
    jobs = [(f"fbthd_{fb_key(fb)}_{cn}", base(**CAND[REC], **fb_kw(fb), rl=rl), f0, vpk)
            for fb in FBS for cn, f0, vpk, rl in CASES[:2]]
    res.update(pool_map(r2.thd_one, jobs))
    summary["fbsweep"] = res
    plot_fbsweep()


def plot_fbsweep():
    res = summary["fbsweep"]
    labs = [f"Rin {fmt_r(fb[0])}\nRf {fmt_r(fb[1])}\nRi {fmt_r(fb[2])}\nClead {fb[3]*1e12:g} pF" for fb in FBS]
    x = np.arange(len(FBS))
    fig, axs = plt.subplots(2, 2, figsize=(15, 9.5))
    a = axs[0, 0]
    a.bar(x - .2, [res[f"{fb_key(fb)}_f1"]["pm"] for fb in FBS], .4, label="phase margin (°)")
    a.bar(x + .2, [res[f"{fb_key(fb)}_f1"]["gm"] for fb in FBS], .4, label="gain margin (dB)")
    a.set_title("Stability (filter on; filter off differs by < 0.5°)"); a.legend(fontsize=8)
    a = axs[0, 1]
    for j, cn in enumerate(("1k_10W_8", "20k_10W_8")):
        a.bar(x + (j - .5) * .4, [res[f"fbthd_{fb_key(fb)}_{cn}"]["thd"] for fb in FBS], .4,
              label={"1k_10W_8": "1 kHz", "20k_10W_8": "20 kHz"}[cn])
    a.set_yscale("log"); a.set_title("THD at 10 W / 8 Ω, % (filter on)"); a.legend(fontsize=8)
    a.axhline(0.01, color="grey", ls=":")
    a = axs[1, 0]
    a.bar(x, [res[f"{fb_key(fb)}_f1"]["a_uV"] for fb in FBS], .6, color="tab:green")
    a.set_title("Noise at the speaker, µV(A) (filter on; budget 30)")
    a = axs[1, 1]
    a.bar(x - .2, [res[f"{fb_key(fb)}_f1"]["f3_hi"] / 1e3 for fb in FBS], .4, label="filter on")
    a.bar(x + .2, [res[f"{fb_key(fb)}_f0"]["f3_hi"] / 1e3 for fb in FBS], .4, label="filter off", color="tab:red")
    a.set_title("Upper −3 dB frequency (kHz)"); a.legend(fontsize=8)
    for a in axs.flat:
        a.set_xticks(x, labs, fontsize=7.5)
        a.axvline(3.5, color="k", lw=.6); a.axvline(7.5, color="k", lw=.6)
    save(fig, "08_input_feedback.png")


def study_plots():
    """Redraw the figures that come only from summary data (no simulation)."""
    plot_thd(); plot_fbsweep()


# --------------------------------------------------------------------------------------------- B2 R10
RTH_DRV = 83.0     # TTC004B free-air thermal resistance, C/W (datasheet: 1.5 W at 25 C, Tj 150 C)


def room_temps(room, pdrv):
    """Idle equilibrium in a room at `room` C: heatsink +20 C, MOSFET body +6.3 C over it, junction +16.8 C, chassis
    air +10 C over the room, drivers at chassis air + their own dissipation x 83 C/W."""
    ths = room + 20.0; tair = room + 10.0
    return dict(ths=ths, tj=ths + 12.6 * 1.33, tsense=ths + 12.6 * 0.5, tair=tair, tdrv=tair + pdrv * RTH_DRV,
                tglobal=tair)


def driver_op(c, tag):
    log = s.run(s.netlist(dict(c, drvprobe=True), "VIN vin 0 DC 0",
                          ".control\nop\nprint i(VIDN) v(en) v(en,ep)\n.endc"), tag)
    v = {a: float(b) for a, b in re.findall(r"(\S+) = (\S+)", log) if a.startswith(("v(", "i("))}
    idn = v["i(vidn)"]; pn = (c["vcc"] - v["v(en)"]) * idn
    return dict(i_drv_mA=idn * 1e3, p_drv_W=pn, v_r10=v["v(en,ep)"], dt_self=pn * RTH_DRV)


def warm_trim(c, pdrv, tag):
    """Trim to 450 mA at equilibrium in a 25 C room; return the idle current at a cold start and in 0..35 C rooms."""
    cw = s.calibrate_two(dict(c, **room_temps(25.0, pdrv)), tag, rb_list=s.RB_E24_EXT)
    cold = dict(ths=25.0, tj=25.0, tsense=25.0, tair=25.0, tdrv=25.0, tglobal=None)
    out = dict(n=1 + c["r1"] / cw["r2"], rb=cw["rb"], trim=cw["r2"] - 910.0,
               cold_start=s.idle_current(dict(cw, **cold), tag + "_t")["i(vdn)"] * 1e3)
    for room in (0.0, 15.0, 25.0, 35.0):
        out[f"room_{int(room)}C"] = s.idle_current(dict(cw, **room_temps(room, pdrv)), tag + "_t")["i(vdn)"] * 1e3
    return out


def study_r10():
    res = {}
    for r10 in R10S:
        c = base(**CAND[REC], **fb_kw(FB_REC), rde=r10)
        k = f"r10_{int(r10)}"
        m = driver_op(c, f"{k}_op")
        m.update({f"loop_{a}": b for a, b in loop_full(c, f"{k}_loop")[3].items() if a in ("pm", "gm", "fu")})
        m.update({f"sq_{a}": b for a, b in square_one(dict(c, infilt=False), f"{k}_sq").items()})
        m.update({f"warm_{a}": b for a, b in warm_trim(c, m["p_drv_W"], f"{k}_wt").items()})
        res[k] = m
    jobs = [(f"r10thd_{int(r)}_{cn}", base(**CAND[REC], **fb_kw(FB_REC), rde=r, rl=rl), f0, vpk)
            for r in R10S for cn, f0, vpk, rl in (CASES[0], CASES[1], ("20k_20W_4", 2e4, 12.65, 4.0))]
    res.update(pool_map(r2.thd_one, jobs))
    res.update(pool_map(imd_one, [(f"r10imd_{int(r)}_ccif", base(**CAND[REC], **fb_kw(FB_REC), rde=r), "ccif")
                                  for r in R10S]))
    summary["r10"] = res
    x = [r / 1e3 for r in R10S]; R = [res[f"r10_{int(r)}"] for r in R10S]
    fig, axs = plt.subplots(2, 3, figsize=(15, 8.5))
    a = axs[0, 0]; a.plot(x, [m["i_drv_mA"] for m in R], "o-", label="standing current (mA)")
    a.plot(x, [m["dt_self"] for m in R], "s-", label="self-heating (°C)")
    a.plot(x, [m["p_drv_W"] * 100 for m in R], "^-", label="dissipation (×10 mW)")
    a.set_title("Driver operating point (each driver)"); a.legend(fontsize=8)
    a = axs[0, 1]; a.plot(x, [m["loop_pm"] for m in R], "o-", label="phase margin (°)")
    a.plot(x, [m["loop_gm"] for m in R], "s-", label="gain margin (dB)"); a.set_title("Stability"); a.legend(fontsize=8)
    a = axs[0, 2]; a.plot(x, [m["sq_rise"] for m in R], "o-", label="rising edge")
    a.plot(x, [m["sq_fall"] for m in R], "s-", label="falling edge"); a.axhline(40, color="grey", ls=":")
    a.set_title("Slew rate, input filter off (V/µs; REQ-06: 40)"); a.legend(fontsize=8)
    a = axs[1, 0]
    for cn, lab in (("1k_10W_8", "THD 1 kHz, 10 W / 8 Ω"), ("20k_10W_8", "THD 20 kHz, 10 W / 8 Ω"),
                    ("20k_20W_4", "THD 20 kHz, 20 W / 4 Ω")):
        a.semilogy(x, [res[f"r10thd_{int(r)}_{cn}"]["thd"] for r in R10S], "o-", label=lab)
    a.semilogy(x, [res[f"r10imd_{int(r)}_ccif"]["imd"] for r in R10S], "s--", label="CCIF IMD")
    a.axhline(0.01, color="grey", ls=":"); a.set_title("Distortion (%)"); a.legend(fontsize=8)
    a = axs[1, 1]
    for room in (0, 15, 25, 35):
        a.plot(x, [m[f"warm_room_{room}C"] for m in R], "o-", label=f"{room} °C room")
    a.plot(x, [m["warm_cold_start"] for m in R], "k--", label="cold start")
    a.axhspan(405, 495, color="green", alpha=.12); a.set_title("Idle current, trimmed warm, R1 4.3 kΩ (mA)")
    a.legend(fontsize=8)
    a = axs[1, 2]; a.plot(x, [m["warm_n"] for m in R], "o-"); a.set_title("Multiplication n chosen by the trim")
    for a in axs.flat:
        a.set_xscale("log"); a.set_xticks(x, [fmt_r(r) for r in R10S], fontsize=8); a.set_xlabel("R10")
        a.minorticks_off()
    save(fig, "09_r10.png")


# --------------------------------------------------------------------------------------------- C. recommended design
def study_tol():
    o = CAND[REC]; res = {}
    var = {"nominal": {}, "tpc_c_-5pct": dict(tpc_c=95e-12), "tpc_c_+5pct": dict(tpc_c=105e-12),
           "rz_-5pct": dict(rz=313.5), "rz_+5pct": dict(rz=346.5), "rtp_-5pct": dict(tpc_r=o["tpc_r"] * .95),
           "rtp_+5pct": dict(tpc_r=o["tpc_r"] * 1.05), "clead_0": dict(clead=1e-15), "clead_2p2": dict(clead=2.2e-12),
           "hot_35C_room": room_temps(35.0, 0.14), "load_4R": dict(rl=4.0), "load_open": dict(rl=1e6),
           "mismatch": r2.MISMATCH, "filter_off": dict(infilt=False), "ideal_source": dict(buffer=None)}
    for k, kw in var.items():
        res[k] = loop_full(rec(**kw), f"tol_{k}")[3]
    summary["tol"] = res


def study_thiele():
    res = {}
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), sharey=True)
    for ax, rth in zip(axs, (10.0, 4.7, 2.2)):
        for name, rl, cl in (("8R", 8.0, 0.0), ("8R_470n", 8.0, 0.47e-6), ("8R_2u2", 8.0, 2.2e-6), ("open_2u2", 1e6, 2.2e-6)):
            c = rec(rl=rl, cload=cl, rth=rth); key = f"rth{rth:g}_{name}"
            m = loop_full(c, f"lth_{key}")[3]
            tag = f"sqth_{key}"
            for extra in (" reltol=1e-5", r2.RELAXED):
                try:
                    s.run(s.netlist(dict(c, coupling="dc"), "VIN vin 0 PULSE(-0.1 0.1 10u 20n 20n 200u 400u)",
                                    f".options{extra}\n.control\ntran 5n 220u 0 5n\nlinearize v(spk)\n"
                                    f"wrdata {tag}.txt v(spk)\n.endc"), tag)
                    break
                except RuntimeError:
                    if extra == r2.RELAXED:
                        raise
            d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
            late = v[(t > 110e-6) & (t < 160e-6)]; lo = np.median(v[(t > 5e-6) & (t < 9.9e-6)])
            m.update(overshoot_pct=float((v[(t > 10e-6) & (t < 200e-6)].max() - np.median(late)) /
                                         (np.median(late) - lo) * 100),
                     ring_late_mV=float((late.max() - late.min()) / 2 * 1e3))
            res[key] = m
            ax.plot(t * 1e6, v, lw=.8, label=f"{name}: PM {m['pm']:.0f}°, overshoot {m['overshoot_pct']:.0f} %")
        ax.set_xlim(5, 120); ax.set_title(f"Thiele 1.5 µH ∥ {rth:g} Ω"); ax.set_xlabel("Time (µs)"); ax.legend(fontsize=7)
    axs[0].set_ylabel("Speaker terminal (V)")
    fig.suptitle("±2 V step into resistive, capacitive and open loads")
    save(fig, "10_thiele.png")
    res.update(pool_map(r2.thd_one, [(f"thd_thiele{r:g}_20k", rec(rth=r), 2e4, 12.65) for r in (10.0, 4.7, 2.2)], 3))
    summary["thiele"] = res


def study_psrr():
    res = {}
    fig, ax = plt.subplots()
    for rc in (False, True):
        for rail in ("vcc", "vee"):
            tag = f"psrr_{rail}_rc{int(rc)}"
            s.run(s.netlist(rec(rcfilt=rc, rail_ac=rail), "VIN vin 0 DC 0",
                            f".control\nac dec 30 10 1Meg\nwrdata {tag}.txt v(spk)\n.endc"), tag)
            f, (v,) = r1.read_ac(tag + ".txt", 1); g = 20 * np.log10(np.abs(v))
            res[tag] = {f"{int(fx)}": float(np.interp(fx, f, g)) for fx in (100, 1e3, 1e4, 2e4, 1e5)}
            ax.semilogx(f, g, label=f"{'+' if rail == 'vcc' else '−'}V_PA, RC filter {'on' if rc else 'off'}")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Rail → speaker (dB)"); ax.legend(fontsize=8)
    ax.set_title("Supply rejection, with and without the 22 Ω + 100 µF filter")
    save(fig, "11_psrr.png")
    summary["psrr"] = res


def study_swing():
    levels = {8.0: [18.0, 19.0, 20.0, 21.0, 22.0, 23.0], 4.0: [16.0, 17.0, 18.0, 19.0, 20.0, 21.0]}
    jobs = [(f"swing_{int(rl)}R_{int(v*10)}", rec(rl=rl), 1e3, v) for rl, vs in levels.items() for v in vs]
    res = pool_map(r2.thd_one, jobs)
    out = {}
    fig, ax = plt.subplots()
    for rl, vs in levels.items():
        th = [res[f"swing_{int(rl)}R_{int(v*10)}"].get("thd", np.nan) for v in vs]
        ap = [res[f"swing_{int(rl)}R_{int(v*10)}"].get("amp", np.nan) for v in vs]
        pk = {}
        for lim in (0.1, 1.0):
            i = np.where(np.array(th) > lim)[0]
            if len(i) and i[0] > 0:
                a = float(np.interp(np.log10(lim), np.log10([th[i[0] - 1], th[i[0]]]), [ap[i[0] - 1], ap[i[0]]]))
                pk[f"vpk_at_{lim}pct"] = a; pk[f"w_at_{lim}pct"] = a * a / (2 * rl)
        out[f"{int(rl)}R"] = dict(vpk=ap, thd=th, **pk)
        ax.semilogy(ap, th, "o-", label=f"{int(rl)} Ω")
    ax.axhline(1, color="grey", ls=":"); ax.axhline(0.1, color="grey", ls=":")
    ax.set_xlabel("Output peak (V)"); ax.set_ylabel("THD at 1 kHz (%)"); ax.legend()
    ax.set_title("Clipping onset with ideal ±28 V rails (no supply sag)")
    save(fig, "12_swing.png")
    summary["swing"] = out


def driver_one(job):
    tag, c, f0, vpk = job
    gain = 1 + c["rf"] / c["ri"]; T = 1 / f0
    an = (f".options reltol=1e-5{r2.RELAXED}\n.control\ntran {T/2000} {6*T} {3*T} {T/2000}\n"
          f"linearize i(VIDN) i(VIDP) v(en) v(ep)\nwrdata {tag}.txt i(VIDN) i(VIDP) v(en) v(ep)\n.endc")
    s.run(s.netlist(c, f"VIN vin 0 SIN(0 {vpk/gain} {f0})", an), tag)
    d = s.wrdata(tag + ".txt", 0)
    idn, idp, ven, vep = d[:, 1], d[:, 3], d[:, 5], d[:, 7]
    return tag, dict(ipk_n_mA=float(np.abs(idn).max() * 1e3), ipk_p_mA=float(np.abs(idp).max() * 1e3),
                     p_n_W=float(np.mean((c["vcc"] - ven) * idn)), p_p_W=float(np.mean((vep + c["vcc"]) * np.abs(idp))))


def study_driver():
    jobs = [(f"drv_{n}", rec(rl=rl, drvprobe=True), f0, vpk) for n, f0, vpk, rl in
            (("idle", 1e3, 1e-3, 8.0), ("1k_10W_8", 1e3, 12.65, 8.0), ("20k_10W_8", 2e4, 12.65, 8.0),
             ("1k_20W_4", 1e3, 12.65, 4.0), ("20k_20W_4", 2e4, 12.65, 4.0), ("1k_45W_4", 1e3, 19.0, 4.0))]
    summary["driver"] = pool_map(driver_one, jobs, 6)


def study_thermal():
    pdrv = driver_op(rec(), "thop")["p_drv_W"]
    warm, cold = {}, {}
    for r1v in (4300.0, 4700.0, 5100.0, 5600.0):
        c = rec(r1=r1v)
        warm[f"r1_{int(r1v)}"] = warm_trim(c, pdrv, f"thw_{int(r1v)}")
        cold[f"r1_{int(r1v)}"] = {f"room_{int(r)}C": s.idle_current(dict(c, **room_temps(r, pdrv)), "thc")["i(vdn)"] * 1e3
                                  for r in (0.0, 15.0, 25.0, 35.0)}
    summary["thermal"] = dict(warm=warm, cold=cold, p_drv_W=pdrv)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    rooms = [0, 15, 25, 35]
    for k in warm:
        axs[0].plot(rooms, [cold[k][f"room_{r}C"] for r in rooms], "o-", label=f"R1 {int(k[3:])/1e3:g} kΩ")
        axs[1].plot(rooms, [warm[k][f"room_{r}C"] for r in rooms], "o-",
                    label=f"R1 {int(k[3:])/1e3:g} kΩ (n {warm[k]['n']:.2f}), cold start {warm[k]['cold_start']:.0f} mA")
    for a, t in zip(axs, ("Trimmed cold (every part at 25 °C)", "Trimmed warm (30 min idle, 25 °C room)")):
        a.axhspan(405, 495, color="green", alpha=.12); a.axhline(450, color="k", lw=.8); a.set_title(t)
        a.set_xlabel("Room temperature (°C)"); a.legend(fontsize=7.5)
    axs[0].set_ylabel("Idle current at equilibrium (mA)")
    save(fig, "13_thermal.png")


def study_dc():
    res = {}
    for match, mo in (("matched", {}), ("mismatched", r2.MISMATCH)):
        for op in ("OPA141", "OPA134", "TL071H"):
            for worst in (False, True):
                o = s.SERVO_OPS[op]
                if worst and o["vos_max"] is None:
                    continue
                c = rec(servo_op=op, vos_servo=(o["vos_max"] - o["vos"]) if worst else 0.0, **mo)
                log = s.run(s.netlist(c, "VIN vin 0 DC 0", ".control\nop\nprint v(outs) v(sv)\n.endc"),
                            f"dc_{match}_{op}_{int(worst)}")
                v = {k: float(x) for k, x in re.findall(r"(\S+) = (\S+)", log) if k.startswith("v(")}
                res[f"{match}_{op}_{'max' if worst else 'typ'}"] = dict(vout_mV=v["v(outs)"] * 1e3, servo_V=v["v(sv)"])
    for vdc in (0.02, 0.05, 0.065, 0.08):
        log = s.run(s.netlist(rec(), f"VIN vin 0 DC {vdc}", ".control\nop\nprint v(outs) v(sv)\n.endc"),
                    f"dcr_{int(vdc*1e3)}")
        v = {k: float(x) for k, x in re.findall(r"(\S+) = (\S+)", log) if k.startswith("v(")}
        res[f"range_{int(vdc*1e3)}mV"] = dict(vout_mV=v["v(outs)"] * 1e3, servo_V=v["v(sv)"])
    summary["dc"] = res


def study_band():
    """Closed-loop response, THD, IMD, noise, square wave and loop of the recommended design."""
    res = {}
    fig, ax = plt.subplots()
    for name, kw in (("8R", {}), ("4R", dict(rl=4.0)), ("open", dict(rl=1e6))):
        tag = "band_" + name
        s.run(s.netlist(rec(**kw), "VIN vin 0 DC 0 AC 1",
                        f".control\nac dec 50 0.01 20Meg\nwrdata {tag}.txt v(spk)\n.endc"), tag)
        f, (v,) = r1.read_ac(tag + ".txt", 1)
        g = 20 * np.log10(np.abs(v)); g1k = float(np.interp(1e3, f, g))
        hi = f[(f > 1e3) & (g < g1k - 3)]; lo = f[(f < 1e3) & (g < g1k - 3)]
        res[name] = dict(g1k=g1k, f3_hi=float(hi[0]), f3_lo=float(lo[-1]), peak=float(g[f > 1e3].max() - g1k),
                         g20=float(np.interp(20, f, g) - g1k), g20k=float(np.interp(2e4, f, g) - g1k),
                         g100k=float(np.interp(1e5, f, g) - g1k))
        ax.semilogx(f, g, label=f"{name}: −3 dB {res[name]['f3_lo']:.3f} Hz … {res[name]['f3_hi']/1e3:.0f} kHz")
    ax.set_ylim(0, 30); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)"); ax.legend(fontsize=8)
    ax.set_title("Closed-loop response of the recommended design (buffer input → speaker)")
    save(fig, "14_band.png")
    jobs = [(f"band_thd_{n}", rec(rl=rl), f0, vpk) for n, f0, vpk, rl in
            (("20_10W_8", 20.0, 12.65, 8.0), ("100_10W_8", 100.0, 12.65, 8.0), ("1k_10W_8", 1e3, 12.65, 8.0),
             ("10k_10W_8", 1e4, 12.65, 8.0), ("20k_10W_8", 2e4, 12.65, 8.0), ("1k_20W_4", 1e3, 12.65, 4.0),
             ("20k_20W_4", 2e4, 12.65, 4.0), ("1k_1W_8", 1e3, 4.0, 8.0))]
    res.update(pool_map(r2.thd_one, jobs, 8))
    res.update(pool_map(imd_one, [("band_smpte", rec(), "smpte"), ("band_ccif", rec(), "ccif")], 2))
    res["noise"] = r2.noise_of(rec(), "band_noise")[2]
    res["square"] = square_one(rec(), "band_sq"); res["square_nofilt"] = square_one(rec(infilt=False), "band_sq0")
    res["loop"] = loop_full(rec(), "band_loop")[3]
    summary["band"] = res


STUDIES = dict(loop=study_loop, closed=study_closed, square=study_square, clip=study_clip, thd=study_thd,
               imd=study_imd, noise=study_noise, fbsweep=study_fbsweep, r10=study_r10, tol=study_tol,
               thiele=study_thiele, psrr=study_psrr, swing=study_swing, driver=study_driver, thermal=study_thermal,
               dc=study_dc, band=study_band, plots=study_plots)

if __name__ == "__main__":
    for name in sys.argv[1:]:
        print("running", name, flush=True)
        STUDIES[name]()
        json.dump(summary, open(SUMMARY, "w"), indent=1)
        print(json.dumps(summary.get(name, ""), indent=1)[:2500], flush=True)
