"""Stage 4 RF immunity of the speaker terminal (CR-24 design, current limiter off). Writes out/rf/summary.json and
plots/rf/. Speaker cables act as antennas: RF arriving at the output is injected at the speaker node through an
IEC 61000-4-6 style 150 ohm source; the 200 pF capacitor is the new terminal TVS (estimate of its capacitance).

Run: python run_rf.py <study> ...
  ac      : AC transfer 100 kHz - 200 MHz, 1 V behind 150 ohm at spk, amplifier input at 0 V, 8 ohm load
  demod   : unmodulated carrier at the 80 % AM peak (7.64 V peak EMF), 0.15 ... 80 MHz, 8 ohm: DC shift at spk
  demod4  : the carriers whose shift exceeds 1 mV, repeated into 4 ohm (set RF_CARRIERS_4 or let it pick them)
Everything uses the CR-24 design (environment R3_REC, R3_FB, R3_R10, R3_FILT as run_limiter.py) with the bias trim
cached in out/limiter/cal.json.
"""
import json, os, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import run_limiter as L            # sets the CR-24 environment defaults and imports stage4 / run_round2 / run_round3
import stage4 as s
import run_round2 as r2
import run_round3 as r3

s.OUT = os.path.join(s.HERE, "out", "rf"); os.makedirs(s.OUT, exist_ok=True)
PLOTS = os.path.join(s.HERE, "plots", "rf"); os.makedirs(PLOTS, exist_ok=True)
SUMMARY = os.path.join(s.OUT, "summary.json")
summary = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                     "font.size": 10, "axes.titlesize": 11})

EMF_PK = 3 * np.sqrt(2) * 1.8     # 3 V RMS at 80 % AM: carrier peak at the AM peak = 7.64 V (EMF behind 150 ohm)
RS_RF = 150.0                     # IEC 61000-4-6 coupling source impedance
C_TVS = 200e-12                   # estimate of the terminal TVS capacitance (new part, not yet designed)
CARRIERS = [0.15e6, 0.5e6, 1e6, 3e6, 10e6, 30e6, 80e6]
T_RAMP = 5e-6                     # soft ramp of the carrier amplitude
T_STOP = 60e-6                    # carrier on for 55 us after the ramp (>= 50 us), check window ends here
T_EARLY = 30e-6                   # early window start (settling check)
T_REC = 25e-6                     # waveforms recorded from here (tran is still run from 0)
PTS = 50                          # points per carrier period
WIN_S = 10e-6                     # averaging window length, rounded to whole carrier periods
VEC = "v(spk) v(outs) v(fb) i(VDN) i(VDP)"
RELTOL = os.environ.get("RF_RELTOL", "1e-6")   # first attempt; the transient error is ~reltol x V(spk)


def base_cfg(rl=8.0):
    c = L.c0()
    c = dict(c, rl=rl, climit=False, cload=0.0, vforce=None, lser=0.0, cser=0.0)
    assert c["climit"] is False and c["thiele"] is True
    return c


def rf_lines(mode, f=None, amp=EMF_PK):
    """Elements added at the speaker node: 150 ohm coupling source, 200 pF terminal capacitor."""
    if mode == "ac":
        src = ["VRFX vrfs 0 DC 0 AC 1"]
    elif mode == "off":
        src = ["VRFX vrfs 0 DC 0"]
    else:   # carrier with a linear 5 us amplitude ramp; amplitude in volts, time in s (B source, top level)
        src = [f"BRFX vrfs 0 V={{{amp:.6g}*min(1,time/5e-6)*sin(2*3.14159265358979*{f:.6g}*time)}}"]
    return src + [f"RRFX vrfs spk {RS_RF:g}", f"CTVS spk 0 {C_TVS:g}"]


def with_lines(text, lines):
    """Insert element lines before the final .end card."""
    parts = text.rstrip().split("\n")
    assert parts[-1].strip() == ".end"
    return "\n".join(parts[:-1] + lines + parts[-1:])


# ------------------------------------------------------------------------------------------- 1. AC transfer
def study_ac():
    c = base_cfg()
    nodes = ["spk", "outs", "fb", "tail", "bin2", "vin"]   # bin2: non-inverting input; vin: buffer output
    an = ".control\nac dec 30 1e5 2e8\nwrdata rf_ac.txt " + " ".join(f"v({n})" for n in nodes) + "\n.endc"
    text = with_lines(s.netlist(c, "VIN vin 0 DC 0", an), rf_lines("ac"))
    s.run(text, "ac")
    f, vals = L.r3.r1.read_ac("rf_ac.txt", len(nodes))
    res = {}
    for n, v in zip(nodes, vals):
        db = 20 * np.log10(np.abs(v))           # 1 V injected: dB re 1 V
        res[n] = dict(db=db, mag=np.abs(v))
    pick = {}
    for fm in (0.15, 1, 10, 30, 80, 150):
        fi = fm * 1e6
        pick[f"{fm:g}MHz"] = {n: float(np.interp(np.log10(fi), np.log10(f), res[n]["db"])) for n in nodes}
    # peak of each node over the sweep
    peak = {n: dict(db=float(res[n]["db"].max()), f_hz=float(f[np.argmax(res[n]["db"])])) for n in nodes}
    summary["ac"] = dict(table_db_re_1V=pick, peak=peak, f_hz=[float(x) for x in f],
                         db={n: [float(x) for x in res[n]["db"]] for n in nodes})
    fig, ax = plt.subplots()
    for n in nodes:
        ax.semilogx(f, res[n]["db"], label=n)
    ax.set_xlabel("RF frequency (Hz)"); ax.set_ylabel("|V| re 1 V injected (dB)")
    ax.set_title("RF injection at spk (150 ohm source, 200 pF TVS, 8 ohm load): AC transfer")
    ax.legend(); fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "ac_transfer.png")); plt.close(fig)
    print("AC done", {k: round(v, 1) for k, v in pick["10MHz"].items()})


# ------------------------------------------------------------------------------------------- 2/3. demodulation
def windows(f):
    T = 1 / f
    k = max(1, int(round(WIN_S / T)))
    L_ = k * T
    return dict(T=T, k=k, Lwin=L_, early=(T_EARLY, T_EARLY + L_), late=(T_STOP - L_, T_STOP))


def window_mean(t, v, a, b, npp, T):
    """Mean over [a, b] on a uniform grid of npp points per carrier period (interpolated from the step data)."""
    n = int(round((b - a) / T * npp))
    tg = np.linspace(a, b, n, endpoint=False)
    return float(np.mean(np.interp(tg, t, v))), tg, np.interp(tg, t, v)


def tran_run(c, tag, f, amp):
    T = 1 / f if f else 1e-6
    step = T / PTS
    src = "VIN vin 0 DC 0"
    lines = rf_lines("tran", f=f, amp=amp) if f else rf_lines("off")
    last = None
    for extra in (f" reltol={RELTOL}", r2.RELAXED, r2.RELAXED + " method=gear"):
        an = (f".options{extra}\n.control\ntran {step:.6g} {T_STOP:.6g} {T_REC:.6g} {step:.6g}\n"
              f"wrdata {tag}.txt {VEC}\n.endc")
        text = with_lines(s.netlist(c, src, an), lines)
        try:
            log = s.run(text, tag)
            if "stepping failed" in log and "completed" not in log.split("stepping failed")[-1]:
                raise RuntimeError("operating point not solved")
            d = np.loadtxt(os.path.join(s.OUT, tag + ".txt"))
            os.remove(os.path.join(s.OUT, tag + ".txt"))
            names = VEC.replace("(", "_").replace(")", "").split()
            out = {"t": d[:, 0]}
            for k, nm in enumerate(names):
                out[nm] = d[:, 2 * k + 1]
            return out, dict(options=extra, steps=int(len(d)),
                             op_ok=True, log_warn=sorted(set(re.findall(r"(?i)[^\n]*(?:warning|timestep)[^\n]*", log)))[:5])
        except RuntimeError as e:
            last = str(e)[:200]
    raise RuntimeError(f"{tag}: all attempts failed: {last}")


def demod_job(args):
    key, f, amp, rl = args
    c = base_cfg(rl)
    tag = f"tr_{key}"
    d, info = tran_run(c, tag, f, amp)
    t, v = d["t"], d["v_spk"]
    if f:
        w = windows(f)
    else:
        w = windows(1e6)
    res = dict(info=info)
    m = {}
    for name in ("early", "late"):
        a, b = w[name]
        mean, tg, vs = window_mean(t, v, a, b, PTS, w["T"])
        m[name] = mean
    res["mean_early"], res["mean_late"] = m["early"], m["late"]
    # oscillation / settling checks over the late window
    a, b = w["late"]
    tgp = np.linspace(a, b, int(round((b - a) / w["T"] * PTS)), endpoint=False)
    vv = np.interp(tgp, t, v)
    nper = int(round((b - a) / w["T"]))
    pm = vv.reshape(nper, PTS).mean(axis=1) if f else np.array([vv.mean()])
    res["per_period_mean_pp_late_V"] = float(pm.max() - pm.min())
    res["outs_mean_late_V"] = float(np.mean(np.interp(tgp, t, d["v_outs"])))
    res["vspk_peak_late_V"] = float(np.max(np.abs(np.interp(tgp, t, v))))
    res["fb_mean_late_V"] = float(np.mean(np.interp(tgp, t, d["v_fb"])))
    res["tstop_s"] = T_STOP
    # envelope trace (carrier-period means) for the plot
    if f:
        tt = np.linspace(T_REC, T_STOP, int(round((T_STOP - T_REC) / w["T"] * PTS)), endpoint=False)
        vt = np.interp(tt, t, v)
        ncyc = len(vt) // PTS
        res["_env_t"] = (tt[:ncyc * PTS].reshape(ncyc, PTS).mean(1)).tolist()
        res["_env_v"] = (vt[:ncyc * PTS].reshape(ncyc, PTS).mean(1)).tolist()
    return key, res


def run_demod(rl, tag_suffix, carriers):
    jobs = [("off_%g" % rl + tag_suffix, None, 0.0, rl)] + [(f"c{f/1e6:g}M_{rl:g}{tag_suffix}", f, EMF_PK, rl)
                                                              for f in carriers]
    out = r3.pool_map(demod_job, jobs, n=min(8, len(jobs)))
    return out


def report_demod(out, rl, suffix):
    off = out["off_%g" % rl + suffix]
    rows = {}
    for f in CARRIERS:
        key = f"c{f/1e6:g}M_{rl:g}{suffix}"
        if key not in out:
            continue
        r = out[key]
        dv_early = (r["mean_early"] - off["mean_early"])
        dv = r["mean_late"] - off["mean_late"]
        rows[f"{f/1e6:g}MHz"] = dict(
            shift_late_mV=dv * 1e3, shift_early_mV=dv_early * 1e3,
            shift_settle_diff_mV=(dv - dv_early) * 1e3,
            est_1k_peak_mV=0.8 * abs(dv) * 1e3,
            est_1k_rms_dB_re_2p83V=20 * np.log10(0.8 * abs(dv) / np.sqrt(2) / np.sqrt(8)) if dv else None,
            per_period_mean_pp_late_mV=r["per_period_mean_pp_late_V"] * 1e3,
            per_period_mean_pp_off_mV=off["per_period_mean_pp_late_V"] * 1e3,
            outs_mean_late_V=r["outs_mean_late_V"], vspk_peak_late_V=r["vspk_peak_late_V"],
            fb_mean_late_V=r["fb_mean_late_V"],
            options=r["info"]["options"], steps=r["info"]["steps"], warnings=r["info"]["log_warn"])
    return rows


def study_demod():
    out = run_demod(8.0, "", CARRIERS)
    rows = report_demod(out, 8.0, "")
    summary["demod_8ohm"] = rows
    summary["demod_8ohm_off"] = dict(mean_early_V=out["off_8"]["mean_early"], mean_late_V=out["off_8"]["mean_late"],
                                     options=out["off_8"]["info"]["options"])
    fig, ax = plt.subplots()
    for f in CARRIERS:
        key = f"c{f/1e6:g}M_8"
        if key in out:
            ax.plot(np.array(out[key]["_env_t"]) * 1e6, np.array(out[key]["_env_v"]) * 1e3, lw=.9,
                    label=f"{f/1e6:g} MHz")
    ax.axvline(T_RAMP * 1e6, color="k", lw=.7, ls=":")
    ax.set_xlabel("time (us)"); ax.set_ylabel("mean of v(spk) per carrier period (mV)")
    ax.set_title("8 ohm: speaker DC during an 80 % AM peak carrier (7.64 V peak EMF)")
    ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "demod_8ohm_envelope.png")); plt.close(fig)
    bars = [(k, v["shift_late_mV"]) for k, v in rows.items()]
    print("8 ohm shifts (mV):", [(k, round(x, 3)) for k, x in bars])


def save_env(out, rl, suffix):
    for k in list(out):
        if "_env_t" in out[k]:
            del out[k]["_env_t"], out[k]["_env_v"]


def study_demod4():
    rows8 = summary.get("demod_8ohm", {})
    sel = [float(k[:-3]) * 1e6 for k, v in rows8.items() if abs(v["shift_late_mV"]) > 1.0]
    if not sel:
        summary["demod_4ohm"] = dict(note="no carrier above 1 mV at 8 ohm; not run")
        print("no carrier above 1 mV at 8 ohm")
        return
    out = run_demod(4.0, "", sel)
    summary["demod_4ohm"] = report_demod(out, 4.0, "")
    summary["demod_4ohm_off"] = dict(mean_early_V=out["off_4"]["mean_early"], mean_late_V=out["off_4"]["mean_late"])
    print("4 ohm shifts (mV):", {k: round(v["shift_late_mV"], 3) for k, v in summary["demod_4ohm"].items()})


# ------------------------------------------------------------------------------------------- 4. parasitics (new runs)
# Added in Rev. 0.5.555 work: the NEW studies (sens, services) use these parasitics. The stage4.py netlist is not
# edited: the lines it contains are rewritten in the generated text (add_para), and the appended RF lines carry the
# injection and TVS parasitics. The old studies (ac, demod, demod4) keep the bare 200 pF TVS.
PV = dict(tvs_L=3e-9,        # terminal TVS: 200 pF in series with 3 nH (package + trace)
          zobel_L=10e-9,     # Zobel C2 (100 nF film): 10 nH series
          thiele_Cp=5e-12,   # Thiele inductor 1.5 uH: 5 pF across it (the RTH || LTH pair is between outs and spk)
          mos_lead_L=7e-9,   # each output MOSFET source lead: 7 nH between the device source and R13 / R14
          inj_L=20e-9)       # injection lead: 20 nH between the RF source and the 150 ohm source resistor
PARA_SUBST = {                                  # stage4.py lines -> parasitic version (each must occur once)
    "C2 zb 0 100n": ["C2 zb zbx 100n", f"LZOB zbx 0 {PV['zobel_L']:g}"],
    "R13 sn outs 0.33": [f"LSNL sn snl {PV['mos_lead_L']:g}", "R13 snl outs 0.33"],
    "R14 sp outs 0.33": [f"LSPL sp spl {PV['mos_lead_L']:g}", "R14 spl outs 0.33"],
    "LTH outs spk 1.5u": ["LTH outs spk 1.5u", f"CTHP outs spk {PV['thiele_Cp']:g}"],
}
PARA_NODES = ("zbx", "snl", "spl", "vrx", "ctv")      # new node names: must not already exist in the netlist
PARA_ELEMS = ("LZOB", "LSNL", "LSPL", "CTHP", "LRFX", "LTVS")


def rf_lines_para(mode, f=None, amp=EMF_PK):
    """RF source (as rf_lines) with the injection lead and the TVS series inductance."""
    src = rf_lines(mode, f, amp)[:-2]            # rf_lines ends with RRFX and CTVS (bare TVS): replaced here
    return src + [f"LRFX vrfs vrx {PV['inj_L']:g}", f"RRFX vrx spk {RS_RF:g}",
                  f"LTVS spk ctv {PV['tvs_L']:g}", f"CTVS ctv 0 {C_TVS:g}"]


def add_para(text):
    """Rewrite the stage4.py netlist lines that carry a parasitic. Only the generated text changes."""
    out, hits = [], set()
    for ln in text.split("\n"):
        k = ln.strip()
        if k in PARA_SUBST:
            out += PARA_SUBST[k]; hits.add(k)
        else:
            out.append(ln)
    assert hits == set(PARA_SUBST), f"parasitic targets not found: {set(PARA_SUBST) - hits}"
    return "\n".join(out)


def build_para(c, source, analysis, lines):
    base = s.netlist(c, source, analysis)
    for nm in PARA_NODES:        # new node names must not occur in the stage4 netlist itself
        assert not re.search(rf"\b{nm}\b", base), f"node name {nm} already used"
    return add_para(with_lines(base, lines))


# ------------------------------------------------------------------------------------------- 5. CW sensitivity sweep
SENS_F = [0.15e6, 0.5e6, 1e6, 3e6, 10e6, 27e6, 30e6, 80e6, 100e6, 200e6, 433e6, 700e6, 900e6, 1800e6, 2400e6,
          3500e6, 5500e6]
PTS_BUDGET = 1.9e6                # max transient points per run (CLAUDE: ~2e6); the window is shortened to fit
W_MAX = 10e-6                     # measurement window (total, both halves) for carriers that fit
VEC_S = "v(spk) v(fb)"


def sens_window(f):
    """Ramp 5 us, then two equal windows of whole carrier periods: early (settling) and late (the result)."""
    T = 1 / f
    W = min(W_MAX, PTS_BUDGET / (f * PTS) - T_RAMP)
    assert W > 0, f"{f} Hz: no room for a window"
    k = max(1, int(np.floor((W / 2) / T)))
    Lh = k * T
    t_stop = T_RAMP + 2 * Lh
    return dict(T=T, k=k, Lh=Lh, t_stop=t_stop, early=(T_RAMP, T_RAMP + Lh), late=(T_RAMP + Lh, t_stop),
                points=int(round(t_stop * f * PTS)), shortened=bool(W < W_MAX - 1e-15),
                win_us=2 * Lh * 1e6)


SENS_ATTEMPTS = (f" reltol={RELTOL}", r2.RELAXED, r2.RELAXED + " method=gear")
FIX_ATTEMPTS = (f" reltol={RELTOL}{r2.RELAXED} method=gear trtol=7",       # converges to 3 ns at 2.4 GHz (probe)
                f" reltol={RELTOL}{r2.RELAXED} method=gear trtol=7 rshunt=1e12")


def sens_tran(c, tag, f, t_stop, step, attempts=SENS_ATTEMPTS):
    lines = rf_lines_para("tran", f=f) if f else rf_lines_para("off")
    last = None
    for idx, extra in enumerate(attempts):
        an = (f".options{extra}\n.control\ntran {step:.9g} {t_stop:.9g} {T_RAMP / 2:.9g} {step:.9g}\n"
              f"wrdata {tag}.txt {VEC_S}\n.endc")
        text = build_para(c, "VIN vin 0 DC 0", an, lines)
        try:
            log = s.run(text, tag)
            if "stepping failed" in log and "completed" not in log.split("stepping failed")[-1]:
                raise RuntimeError("operating point not solved")
            path = os.path.join(s.OUT, tag + ".txt")
            if not os.path.exists(path):          # ngspice finished without writing the data (seen at 1800 MHz)
                raise RuntimeError("no output file written")
            d = np.loadtxt(path)
            os.remove(path)
            warn = sorted(set(re.findall(r"(?i)[^\n]*(?:warning|timestep)[^\n]*", log)))[:5]
            return dict(t=d[:, 0], spk=d[:, 1], fb=d[:, 3]), dict(options=extra, attempt=idx, steps=int(len(d)),
                                                                  log_warn=warn)
        except RuntimeError as e:
            last = str(e)[:200]
    raise RuntimeError(f"{tag}: all attempts failed: {last}")


def sens_job(args):
    key, f = args[0], args[1]
    attempts = FIX_ATTEMPTS if len(args) > 2 and args[2] == "fix" else SENS_ATTEMPTS
    c = base_cfg(8.0)
    if f is None:
        t_stop, step, tag = max(sens_window(g)["t_stop"] for g in SENS_F), 20e-9, "sens_off_para"
    else:
        w = sens_window(f)
        t_stop, step = w["t_stop"], w["T"] / PTS
        tag = f"sens_c{f / 1e6:g}M_para" + ("_fix" if attempts is FIX_ATTEMPTS else "")
    try:
        d, info = sens_tran(c, tag, f, t_stop, step, attempts)
    except Exception as e:           # a failed carrier is recorded, it does not stop the sweep
        return key, dict(failed=True, error=str(e)[:300], t_stop_s=t_stop, step_s=step)
    t, vs, vf = d["t"], d["spk"], d["fb"]
    res = dict(info=info, t_stop_s=t_stop, step_s=step)
    if f is None:                                   # off run: keep the waveform, windows are taken per carrier
        res.update(t=t, spk=vs)
        return key, res
    w = sens_window(f)
    res["early_mean"] = window_mean(t, vs, *w["early"], PTS, w["T"])[0]
    res["late_mean"] = window_mean(t, vs, *w["late"], PTS, w["T"])[0]
    a, b = w["late"]
    n = w["k"] * PTS
    tg = np.linspace(a, b, n, endpoint=False)
    for nm, arr in (("spk", vs), ("fb", vf)):
        vv = np.interp(tg, t, arr).reshape(w["k"], PTS)
        res[f"amp_{nm}"] = float(np.mean((vv.max(1) - vv.min(1)) / 2))   # mean over periods of half peak-to-peak
        res[f"pp_{nm}"] = float(vv.mean(1).max() - vv.mean(1).min())     # per-period mean scatter
    res["window"] = dict(T_us=w["T"] * 1e6, periods_per_half=w["k"], half_us=w["Lh"] * 1e6, t_stop_us=t_stop * 1e6,
                         win_total_us=w["win_us"], points=int(len(t)), shortened=w["shortened"])
    return key, res


def sens_rows(out, freqs):
    off = out["off"]
    rows = {}
    for f in freqs:
        r = out[f"c{f / 1e6:g}M"]
        if r.get("failed"):
            rows[f"{f / 1e6:g}MHz"] = dict(f_MHz=f / 1e6, failed=True, error=r["error"],
                                          window=dict(t_stop_us=r["t_stop_s"] * 1e6, step_ps=r["step_s"] * 1e12),
                                          indicative_only=bool(f > 300e6))
            continue
        w = sens_window(f)
        off_e = window_mean(off["t"], off["spk"], *w["early"], PTS, w["T"])[0]
        off_l = window_mean(off["t"], off["spk"], *w["late"], PTS, w["T"])[0]
        sh_l = (r["late_mean"] - off_l) * 1e3
        sh_e = (r["early_mean"] - off_e) * 1e3
        vrms2 = r["amp_spk"] ** 2 / 2                 # RMS^2 of the carrier at spk (volt-squared)
        rows[f"{f / 1e6:g}MHz"] = dict(
            f_MHz=f / 1e6, shift_late_mV=sh_l, shift_early_mV=sh_e, shift_settle_diff_mV=sh_l - sh_e,
            S_mV_per_V2_rms_spk=sh_l / vrms2 if vrms2 > 0 else None,
            rf_amp_spk_V=r["amp_spk"], rf_amp_fb_mV=r["amp_fb"] * 1e3,
            per_period_pp_late_mV=r["pp_spk"] * 1e3,
            late_mean_V=r["late_mean"], off_late_mean_V=off_l,
            options=r["info"]["options"], attempt=r["info"]["attempt"], fallback=r["info"]["attempt"] > 0,
            steps=r["info"]["steps"], warnings=r["info"]["log_warn"], window=r["window"],
            indicative_only=bool(f > 300e6))
    return rows


def study_sens():
    jobs = [("off", None)] + [(f"c{f / 1e6:g}M", f) for f in SENS_F]
    out = r3.pool_map(sens_job, jobs, n=min(int(os.environ.get("RF_JOBS", 8)), len(jobs)))
    off = out["off"]
    off = out["off"]
    rows = sens_rows(out, SENS_F)
    summary["sens_cw_para"] = dict(
        carrier=dict(kind="CW, unmodulated, soft 5 us ramp", peak_V=EMF_PK,
                     label="ASSUMED terminal level: 7.64 V peak EMF behind 150 ohm (IEC-style source)"),
        parasitics=dict(PV, tvs_C=C_TVS, rs_ohm=RS_RF, load_ohm=8.0, reltol=RELTOL,
                        included=["terminal TVS 200 pF + 3 nH (LTVS)", "Zobel C2 + 10 nH (LZOB)",
                                  "Thiele 1.5 uH + 5 pF (CTHP)", "MOSFET source leads 7 nH each (LSNL, LSPL)",
                                  "injection lead 20 nH (LRFX)"]),
        measurement=f"DC shift = mean v(spk) over whole carrier periods in the late half-window minus the carrier-off "
                    f"run over the identical window; RF amplitude = mean over periods of half peak-to-peak",
        off=dict(options=off["info"]["options"], t_stop_us=off["t_stop_s"] * 1e6), rows=rows)
    fig, ax = plt.subplots()
    ok = [r for r in rows.values() if not r.get("failed")]
    fs = [r["f_MHz"] for r in ok]; sh = [r["shift_late_mV"] for r in ok]
    ax.semilogx(fs, sh, "o-", ms=4)
    ax.axhline(0, color="k", lw=.6)
    ax.axvspan(300, 6000, color="0.9", zorder=0)
    ax.text(330, ax.get_ylim()[1] * 0.9, "indicative only (> 300 MHz)", fontsize=8)
    ax.set_xlabel("carrier frequency (MHz)"); ax.set_ylabel("DC shift of mean v(spk) (mV)")
    ax.set_title("CW sensitivity, 7.64 V peak EMF (ASSUMED) behind 150 ohm, 8 ohm, with parasitics")
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "sens_cw_shift.png")); plt.close(fig)
    fig, ax = plt.subplots()
    ax.loglog(fs, [r["rf_amp_spk_V"] for r in ok], "o-", ms=4, label="RF amplitude at spk (V)")
    ax.loglog(fs, [r["rf_amp_fb_mV"] / 1e3 for r in ok], "s-", ms=4, label="RF amplitude at fb (V)")
    ax.axvspan(300, 6000, color="0.9", zorder=0)
    ax.set_xlabel("carrier frequency (MHz)"); ax.set_ylabel("peak amplitude (V)")
    ax.set_title("CW carrier amplitude at the speaker node and at the feedback node (with parasitics)")
    ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "sens_cw_rf_amp.png")); plt.close(fig)
    print("sens done:", {k: (round(v["shift_late_mV"], 4) if not v.get("failed") else "FAILED") for k, v in rows.items()})


# ------------------------------------------------------------------------------------------- 6. services (post-proc.)
FS_ENV = 1e6                      # envelope sample rate; 1 s per service
V_2W8 = 2.83                      # 1 W into 8 ohm (RMS volts), dB reference
DUR = 1.0


def env_am(t, rng=None):          # 80 % AM at 1 kHz; normalised to the AM peak (= 7.64 V peak carrier)
    return (1 + 0.8 * np.sin(2 * np.pi * 1e3 * t)) / 1.8


def env_burst(period, on, phase=0.0):
    def g(t, rng=None):
        return (((t - phase) % period) < on).astype(float)
    return g


def env_slots(slot, p=0.5):       # random on/off per slot (Wi-Fi data proxy)
    def g(t, rng):
        n = int(np.ceil(DUR / slot))
        on = (rng.random(n) < p).astype(float)
        return on[np.minimum((t / slot).astype(int), n - 1)]
    return g


def env_const(t, rng=None):
    return np.ones_like(t)


SERVICES = [
    ("AM 80 % 1 kHz, LW/MW/SW", f, "AM 80 % sine 1 kHz", env_am) for f in
    (0.15e6, 0.5e6, 1e6, 3e6, 10e6, 27e6, 30e6)
] + [
    ("FM broadcast", 100e6, "constant envelope (DC only)", env_const),
    ("GSM 900", 900e6, "1/8 duty, 577 us on per 4.615 ms (217 Hz)", env_burst(4.615e-3, 577e-6)),
    ("GSM 1800", 1800e6, "1/8 duty, 577 us on per 4.615 ms (217 Hz)", env_burst(4.615e-3, 577e-6)),
    ("LTE 700", 700e6, "1 ms on / 1 ms off proxy (500 Hz)", env_burst(2e-3, 1e-3)),
    ("LTE 1800", 1800e6, "1 ms on / 1 ms off proxy (500 Hz)", env_burst(2e-3, 1e-3)),
    ("LTE 2400", 2400e6, "1 ms on / 1 ms off proxy (500 Hz)", env_burst(2e-3, 1e-3)),
    ("LTE/5G NR 3500", 3500e6, "1 ms on / 1 ms off proxy (500 Hz)", env_burst(2e-3, 1e-3)),
    ("Wi-Fi 2.4 GHz beacon", 2400e6, "1 ms burst every 102.4 ms", env_burst(102.4e-3, 1e-3)),
    ("Wi-Fi 2.4 GHz data", 2400e6, "random 50 % duty, 1 ms slots (10 seeds)", env_slots(1e-3)),
    ("Wi-Fi 5.5 GHz beacon", 5500e6, "1 ms burst every 102.4 ms", env_burst(102.4e-3, 1e-3)),
    ("Wi-Fi 5.5 GHz data", 5500e6, "random 50 % duty, 1 ms slots (10 seeds)", env_slots(1e-3)),
    ("Bluetooth 2.4 GHz", 2400e6, "625 us slots, alternate slots on (800 Hz)", env_burst(1.25e-3, 625e-6)),
]


def audio_of(S_mV, env, rng):
    t = np.arange(int(FS_ENV * DUR)) / FS_ENV
    e = env(t, rng)
    audio = S_mV * e ** 2                        # square-law detection, S = shift at the 7.64 V peak envelope
    ac = audio - audio.mean()
    rms_mV = float(np.sqrt(np.mean(ac ** 2)))
    spec = np.abs(np.fft.rfft(ac)) / len(ac)
    fr = np.fft.rfftfreq(len(ac), 1 / FS_ENV)
    return rms_mV, float(fr[np.argmax(spec[1:]) + 1]), float(audio.mean())


def study_services():
    rows_s = summary["sens_cw_para"]["rows"]
    out = []
    for name, f, mod, env in SERVICES:
        if rows_s[f"{f / 1e6:g}MHz"].get("failed"):
            out.append(dict(service=name, carrier_MHz=f / 1e6, modulation=mod, failed=True,
                            indicative_only=bool(f > 300e6)))
            continue
        S = rows_s[f"{f / 1e6:g}MHz"]["shift_late_mV"]
        if env in (env_const,):
            rms, fd, dc = 0.0, None, S
        elif mod.startswith("random"):
            vals = [audio_of(S, env, np.random.default_rng(seed)) for seed in range(10)]
            rms = float(np.mean([v[0] for v in vals])); fd = vals[0][1]; dc = S
            rng_rms = (min(v[0] for v in vals), max(v[0] for v in vals))
        else:
            rms, fd, _ = audio_of(S, env, None)
            dc = S
        dB = None if rms <= 0 else 20 * np.log10(rms / 1e3 / V_2W8)
        row = dict(service=name, carrier_MHz=f / 1e6, modulation=mod, S_mV=S, dc_shift_mV=dc,
                   audio_rms_mV=rms, dB_re_2p83V=dB, dominant_Hz=fd, indicative_only=bool(f > 300e6))
        if mod.startswith("random"):
            row["audio_rms_range_mV"] = list(rng_rms)
        out.append(row)
    summary["services_para"] = dict(
        method="audio(t) = S(f) * (env(t)/env_peak)^2 (square-law small-signal detection, S from sens_cw_para at the "
               "same carrier; env_peak = 7.64 V carrier amplitude); AC part after removing the mean; 1 s, 1 MHz grid; "
               "dominant = largest rfft bin (1 Hz resolution) above DC",
        reference="2.83 V RMS = 1 W into 8 ohm", rows=out)
    fig, ax = plt.subplots(figsize=(8, 5))
    out_ok = [r for r in out if not r.get("failed")]
    out = out_ok
    labels = [f"{r['service']} ({r['carrier_MHz']:g} MHz)" for r in out]
    vals = [r["dB_re_2p83V"] if r["dB_re_2p83V"] is not None else -200 for r in out]
    ax.barh(labels[::-1], vals[::-1], color=["0.6" if r["indicative_only"] else "C0" for r in out][::-1])
    ax.axvline(0, color="k", lw=.6)
    ax.set_xlabel("audio at speaker, dB re 2.83 V RMS (1 W / 8 ohm)")
    ax.set_title("Estimated audio from RF envelope detection (-200 = no AC component)")
    ax.tick_params(axis="y", labelsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "services_audio_db.png")); plt.close(fig)
    for r in out:
        print(f"{r['service']:<26} {r['carrier_MHz']:>7g} MHz  rms {r['audio_rms_mV']:.4g} mV  "
              f"dB {r['dB_re_2p83V'] if r['dB_re_2p83V'] is None else round(r['dB_re_2p83V'], 1)}  "
              f"f {r['dominant_Hz']}")


FIX_F = [1.7e9, 1.8e9, 2.4e9, 2.6e9]     # failed points 1800 and 2400 MHz, plus neighbours 1700 and 2600 MHz


def study_sens_fix():
    jobs = [("off", None)] + [(f"c{f / 1e6:g}M", f, "fix") for f in FIX_F]
    out = r3.pool_map(sens_job, jobs, n=min(int(os.environ.get("RF_JOBS", 6)), len(jobs)))
    rows = sens_rows(out, FIX_F)
    summary["sens_cw_para_fix"] = dict(
        note="re-run of the points that failed in sens_cw_para (1800, 2400 MHz) plus neighbours 1700 and 2600 MHz; "
             "same carrier, window and parasitics; solver: method=gear trtol=7 with relaxed abstol/chgtol, "
             "second attempt adds rshunt=1e12; missing output file now detected and retried",
        attempts=list(FIX_ATTEMPTS), rows=rows)
    for k, r in rows.items():
        if r.get("failed"):
            print(k, "FAILED", r["error"][:120])
        else:
            print(k, round(r["shift_late_mV"], 5), round(r["shift_early_mV"], 5), r["options"], r["attempt"])


def services_rows_for(S_of):
    out = []
    for name, f, mod, env in SERVICES:
        S = S_of(f)
        if S is None:
            out.append(dict(service=name, carrier_MHz=f / 1e6, modulation=mod, failed=True,
                            indicative_only=bool(f > 300e6)))
            continue
        if env is env_const:
            rms, fd, dc = 0.0, None, S
            rng_rms = None
        elif mod.startswith("random"):
            vals = [audio_of(S, env, np.random.default_rng(seed)) for seed in range(10)]
            rms = float(np.mean([v[0] for v in vals])); fd = vals[0][1]; dc = S
            rng_rms = [min(v[0] for v in vals), max(v[0] for v in vals)]
        else:
            rms, fd, _ = audio_of(S, env, None)
            dc = S; rng_rms = None
        dB = None if rms <= 0 else 20 * np.log10(rms / 1e3 / V_2W8)
        row = dict(service=name, carrier_MHz=f / 1e6, modulation=mod, S_mV=S, dc_shift_mV=dc,
                   audio_rms_mV=rms, dB_re_2p83V=dB, dominant_Hz=fd, indicative_only=bool(f > 300e6))
        if rng_rms is not None:
            row["audio_rms_range_mV"] = rng_rms
        out.append(row)
    return out


def study_services_full():
    base = summary["sens_cw_para"]["rows"]
    fix = summary["sens_cw_para_fix"]["rows"]

    def S_of(f):
        k = f"{f / 1e6:g}MHz"
        r = fix.get(k) if k in fix else base.get(k)
        return None if (r is None or r.get("failed")) else r["shift_late_mV"]

    rows = services_rows_for(S_of)
    summary["services_para_full"] = dict(
        method=summary["services_para"]["method"] + "; S from sens_cw_para, or sens_cw_para_fix for 1800 and 2400 MHz",
        reference="2.83 V RMS = 1 W into 8 ohm", rows=rows)
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ok = [r for r in rows if not r.get("failed")]
    labels = [f"{r['service']} ({r['carrier_MHz']:g} MHz)" for r in ok]
    vals = [r["dB_re_2p83V"] if r["dB_re_2p83V"] is not None else -200 for r in ok]
    ax.barh(labels[::-1], vals[::-1], color=["0.6" if r["indicative_only"] else "C0" for r in ok][::-1])
    ax.axvline(0, color="k", lw=.6)
    ax.set_xlabel("audio at speaker, dB re 2.83 V RMS (1 W / 8 ohm)")
    ax.set_title("Estimated audio from RF envelope detection, all services (-200 = no AC component)")
    ax.tick_params(axis="y", labelsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "services_full_audio_db.png")); plt.close(fig)
    for r in rows:
        if r.get("failed"):
            print(r["service"], "FAILED")
        else:
            print(f"{r['service']:<26} {r['carrier_MHz']:>7g} MHz  rms {r['audio_rms_mV']:.4g} mV  "
                  f"dB {None if r['dB_re_2p83V'] is None else round(r['dB_re_2p83V'], 1)}  f {r['dominant_Hz']}")


if __name__ == "__main__":
    studies = sys.argv[1:] or ["ac", "demod", "demod4"]
    for st in studies:
        {"ac": study_ac, "demod": study_demod, "demod4": study_demod4, "sens": study_sens,
         "services": study_services, "sens_fix": study_sens_fix, "services_full": study_services_full}[st]()
        json.dump(summary, open(SUMMARY, "w"), indent=1)
    json.dump(summary, open(SUMMARY, "w"), indent=1)
