"""Stage 2 (OPA1612 voltage follower, x1, +/-17 V) with an output-isolation network, one channel.

Circuit: the op-amp output drives RISO (outside the feedback loop) into the output node s2out; the feedback is taken
from s2out through RF to the inverting input, with CF from the op-amp output to the feedback node (a lead network
that keeps the loop stable with capacitive load). Studies: loop gain (PM, GM, unity-gain frequency), closed-loop
response, 10 kHz square wave, load regulation (rl = 361 vs 1e5 ohm at 100 pF), noise, THD.
Value sets are tried in the order of the task; the first one that passes every criterion is the final set.
Writes out/stages/stage2_iso/summary.json and plots/stages/stage2_iso/.
Run: python run_stage2_iso.py
     python run_stage2_iso.py lowz [sweep] [thd] [current] [plots]
     (lowz: the extra value set riso 47 / rf 100 / cf 4.7 nF, plus THD and current probes for lowz and alt4; each part
     merges its results into out/stages/stage2_iso/summary.json; default = all four parts)
"""
import json, os, pickle, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import frontend as fe
import run_stages as rs          # also installs the robust fe.run (retries) used below

OUTD = rs.use("stage2_iso")       # sets fe.OUT to out/stages/stage2_iso and returns the plot folder
C = fe.cfg()
OPM = C["op_s2"]                  # "OPA161x": OPA1612 model

RL = (361.0, 1400.0, 1e5)
CL = (0.0, 100e-12, 330e-12, 1e-9, 3.3e-9, 10e-9)
SETS = [dict(name="start", riso=22.0, rf=1e3, cf=100e-12),
        dict(name="alt1", riso=22.0, rf=1e3, cf=220e-12),
        dict(name="alt2", riso=47.0, rf=1e3, cf=100e-12),
        dict(name="alt3", riso=47.0, rf=1e3, cf=220e-12),
        dict(name="alt4", riso=47.0, rf=1e3, cf=470e-12)]
PLAIN = dict(name="plain", plain=True)
# extra set for the "lowz" mode only (not in SETS, so the default run is unchanged): the alt4 time constant
# RF*CF = 1 kOhm * 470 pF = 100 Ohm * 4.7 nF = 470 ns, with the RF thermal noise cut by sqrt(10)
LOWZ = dict(name="lowz", riso=47.0, rf=100.0, cf=4.7e-9)
ALT4 = SETS[4]
THD_CASES = ((1e3, 361.0, 10e-9), (1e3, 1400.0, 100e-12), (2e4, 361.0, 10e-9), (2e4, 1400.0, 100e-12))
NOISE_RL, NOISE_CL = 1400.0, 100e-12
LOG = lambda *a: print(*a, flush=True)


# ------------------------------------------------------------------------------------------------ netlist
def nl_iso(c, source, analysis, rl, cl, riso, rf, cf, plain=False, loop=False, probe=False):
    """Stage 2 with the isolation network (or the round-1 plain follower with plain=True). probe=True puts a 0 V
    voltage source in series with RISO and with CF (their currents are read as i(VIRISO) and i(VICF))."""
    L = fe.header(c, source, f"Stage 2 isolated follower (plain={plain}, loop={loop})")
    L += ["RS1OUT vs s1out 1m", fe.op("S2", "s1out", "inm", "oa", c["op_s2"])]
    if plain:
        L += ["RISO oa s2out 1m", "RF s2out fbj 1m"]
    else:
        if probe:
            L += ["VIRISO oa risoa 0", f"RISO risoa s2out {fe.r(riso)}"]
        else:
            L += [f"RISO oa s2out {fe.r(riso)}"]
        L += [f"RF s2out fbj {fe.r(rf)}"]
        if cf > 0:
            if probe:
                L += ["VICF oa cfa 0", f"CF cfa fbj {cf:.6g}"]
            else:
                L += [f"CF oa fbj {cf:.6g}"]
    if loop:   # break at the inverting input: inductor open for AC, injection through a 1 GF capacitor
        L += ["LBRK fbj inm 1G", "CINJ inm vinj 1G", "VINJ vinj 0 DC 0 AC 1"]
    else:
        L += ["RBRK fbj inm 1m"]
    L += [f"RLOAD s2out 0 {rl:.6g}"]
    if cl > 0:
        L += [f"CLOAD s2out 0 {cl:.6g}"]
    L += [analysis, ".end"]
    return "\n".join(L)


def args(v, rl, cl, **extra):
    if v.get("plain"):
        return dict(rl=rl, cl=cl, riso=0.0, rf=0.0, cf=0.0, plain=True, **extra)
    return dict(rl=rl, cl=cl, riso=v["riso"], rf=v["rf"], cf=v["cf"], plain=False, **extra)


def lab(cl):
    if cl == 0:
        return "0"
    if cl >= 1e-9:
        return f"{cl * 1e9:g}n"
    return f"{cl * 1e12:g}p"


def key(rl, cl):
    return f"rl{int(rl)}_cl{lab(cl)}"


def gi(f, g, x):
    """Interpolate a dB curve on the log-frequency grid."""
    return float(np.interp(np.log10(x), np.log10(f), g))


# ------------------------------------------------------------------------------------------------ studies
def margins(f, T):
    """PM (deg) at the highest unity-gain crossing of |T|, GM (dB) at the first -180 deg crossing of the unwrapped
    phase, unity-gain frequency (Hz). None where the crossing does not exist."""
    ph = np.degrees(np.unwrap(np.angle(T)))
    dB = 20 * np.log10(np.abs(T))
    lf = np.log10(f)
    out = dict(fu_hz=None, pm_deg=None, gm_db=None, gm_hz=None, phase_1hz_deg=float(ph[0]))
    cross = np.where(np.sign(dB[:-1]) * np.sign(dB[1:]) < 0)[0]
    if len(cross):
        k = cross[-1]
        t = dB[k] / (dB[k] - dB[k + 1])
        lfu = lf[k] + t * (lf[k + 1] - lf[k])
        phu = ph[k] + t * (ph[k + 1] - ph[k])
        out.update(fu_hz=float(10 ** lfu), pm_deg=float(180 + phu))
    below = np.where(ph <= -180)[0]
    if len(below):
        k = below[0]
        if k == 0:
            out.update(gm_db=float(-dB[0]), gm_hz=float(f[0]))
        else:
            t = (-180 - ph[k - 1]) / (ph[k] - ph[k - 1])
            lfg = lf[k - 1] + t * (lf[k] - lf[k - 1])
            gdb = dB[k - 1] + t * (dB[k] - dB[k - 1])
            out.update(gm_db=float(-gdb), gm_hz=float(10 ** lfg))
    return out


def loop_case(v, rl, cl, tag):
    f, d = rs.ac_resp(nl_iso, C, tag, ["fbj", "inm"], 1, 1e8, 50, source="VSRC vs 0 DC 0",
                      **args(v, rl, cl, loop=True))
    T = -d["fbj"] / d["inm"]
    return margins(f, T), (f, T)


def resp_case(v, rl, cl, tag):
    f, d = rs.ac_resp(nl_iso, C, tag, ["s2out"], 1, 1e8, 50, **args(v, rl, cl))
    h = d["s2out"]
    g = 20 * np.log10(np.abs(h))
    g1k = gi(f, g, 1e3)
    band = (f >= 20) & (f <= 2e4)
    res = dict(gain_1k_db=g1k, dev_min_db=float(g[band].min() - g1k), dev_max_db=float(g[band].max() - g1k),
               peaking_db=float(g.max() - g1k), peak_hz=float(f[np.argmax(g)]), f3_hz=rs.f3db(f, h, g1k))
    return res, (f, g)


def square_iso(v, rl, cl, tag):
    r, (t, y) = rs.square_case(nl_iso, C, tag, "s2out", edge=20e-9, amp=1.0, **args(v, rl, cl))

    def amp(a, b):
        m = (t >= a) & (t < b)
        return float(y[m].max() - y[m].min())

    w = [amp(5e-6, 10e-6), amp(10e-6, 15e-6), amp(15e-6, 20e-6)]
    # sustained: the ripple of the last 5 us has not decayed below half of the 5-10 us ripple (and is above 0.2 %)
    r.update(ripple_windows_pct=[x * 100 for x in w], sustained=bool(w[2] > 0.5 * w[0] and w[2] > 0.002))
    return r, (t, y)


def noise_iso(v, rl, cl, tag):
    res, (f, n) = rs.noise_case(nl_iso, C, tag, "s2out", **args(v, rl, cl))
    return res, (f, n)


def run_set(v):
    """Studies 1-3 for every (rl, cl), 4 from the same responses, 5 at NOISE_RL / NOISE_CL."""
    R = dict(riso=v.get("riso"), rf=v.get("rf"), cf=v.get("cf"), plain=bool(v.get("plain")),
             loop={}, response={}, square={}, arr={})
    for rl in RL:
        for cl in CL:
            k = key(rl, cl)
            tg = f"{v['name']}_{int(rl)}_{lab(cl)}"
            LOG(f"  {v['name']} rl={rl:g} cl={lab(cl)}")
            m, (f, T) = loop_case(v, rl, cl, tg + "_loop")
            R["loop"][k] = m
            rr, (fr, g) = resp_case(v, rl, cl, tg + "_ac")
            R["response"][k] = rr
            sq, (t, y) = square_iso(v, rl, cl, tg + "_sq")
            R["square"][k] = sq
            R["arr"][k] = dict(f=f, T=T, fr=fr, g=g, t=t, y=y)
    LOG(f"  {v['name']} noise")
    R["noise"], (fn, n) = noise_iso(v, NOISE_RL, NOISE_CL, f"{v['name']}_noise")
    R["arr"]["noise"] = dict(f=fn, n=n)
    return R


def load_reg(R):
    fr = R["arr"][key(361, 100e-12)]["fr"]
    g_lo = R["arr"][key(361, 100e-12)]["g"]
    g_hi = R["arr"][key(1e5, 100e-12)]["g"]
    out = {f"{x:g}Hz": float(gi(fr, g_lo, x) - gi(fr, g_hi, x)) for x in (20, 1e3, 2e4)}
    out["max_abs_db"] = max(abs(x) for x in out.values())
    return out


def checks(R, plain):
    crit = {}
    pms = {k: m["pm_deg"] for k, m in R["loop"].items()}
    gms = {k: m["gm_db"] for k, m in R["loop"].items()}
    ok_pm = all(p is not None and p >= 45 for p in pms.values())
    crit["pm_ge_45"] = dict(ok=ok_pm, min_pm_deg=min((p for p in pms.values() if p is not None), default=None))
    ok_gm = all(g is None or g >= 10 for g in gms.values())
    crit["gm_ge_10"] = dict(ok=ok_gm, min_gm_db=min((g for g in gms.values() if g is not None), default=None))
    sus = [k for k, s in R["square"].items() if s["sustained"]]
    crit["no_sustained_osc"] = dict(ok=not sus, flagged=sus)
    os_max = max(s["overshoot_pct"] for s in R["square"].values())
    crit["overshoot_le_25"] = dict(ok=os_max <= 25, max_overshoot_pct=os_max)
    gain_ok = all(abs(r["gain_1k_db"]) <= 0.1 and r["dev_min_db"] >= -0.1 and r["dev_max_db"] <= 0.1
                  for r in R["response"].values())
    crit["gain_HW_GAIN_002"] = dict(ok=gain_ok, worst_gain_1k_db=max(abs(r["gain_1k_db"]) for r in R["response"].values()),
                                    worst_dev_db=max(max(abs(r["dev_min_db"]), abs(r["dev_max_db"]))
                                                     for r in R["response"].values()))
    lr = R["load_reg"]["max_abs_db"]
    crit["load_reg_le_0.01"] = dict(ok=lr <= 0.01, max_abs_db=lr)
    inc = R["noise"]["a_uv"] - plain["noise"]["a_uv"]
    crit["noise_inc_le_0.05uVA"] = dict(ok=inc <= 0.05, increase_uva=inc)
    crit["all_pass"] = dict(ok=all(c["ok"] for c in crit.values()))
    return crit


def strip(R):
    return {k: v for k, v in R.items() if k != "arr"}


def thd_case(v, rl, cl, f0, tag):
    T = 1 / f0
    text = nl_iso(C, f"VSRC vs 0 SIN(0 2.83 {f0:g})",
                  f".control\ntran {T / 2000:.6g} {10 * T:.6g} 0 {T / 2000:.6g}\nfourier {f0:g} v(s2out)\n.endc",
                  **args(v, rl, cl))
    log = fe.run(text, tag, timeout=600)
    m = re.search(r"THD:\s*([-+]?[0-9.]+(?:[eE][-+]?\d+)?)\s*%", log)
    line = next((ln.strip() for ln in log.splitlines() if "Fourier analysis" in ln), None)
    return dict(f0_hz=f0, rl=rl, cl=cl, thd_pct=float(m.group(1)) if m else None,
                fourier_line=line, thd_line=m.group(0) if m else None)


def probe_square(v, rl, cl, tag):
    """Op-amp output current during the +/-1 V square of square_iso (same edges) into rl || cl. The current the op-amp
    sources is -(i(VIRISO) + i(VICF)) (SPICE branch-current sign); columns of wrdata: t, i, t, i, t, v."""
    text = nl_iso(C, "VSRC vs 0 PULSE(-1 1 0 20n 20n 50u 100u)",
                  f".control\ntran 2n 20u 0 2n\nwrdata {tag}.txt i(VIRISO) i(VICF) v(s2out)\n.endc",
                  **args(v, rl, cl, probe=True))
    method = rs.run_tr(text, tag, 120)
    d = fe.wrdata(tag + ".txt")
    t, ir, ic = d[:, 0], -d[:, 1], -d[:, 3]
    tot = ir + ic
    k = int(np.argmax(np.abs(tot)))
    return dict(peak_total_a=float(abs(tot[k])), peak_riso_a=float(np.max(np.abs(ir))),
                peak_cf_a=float(np.max(np.abs(ic))), peak_at_us=float(t[k] * 1e6), method=method)


def probe_sine(v, tag):
    """RMS currents in steady state (last 10 of 20 cycles) for a 2.83 V peak 20 kHz sine into rl 1400 || 100 pF."""
    f0 = 20e3; T = 1 / f0
    text = nl_iso(C, f"VSRC vs 0 SIN(0 2.83 {f0:g})",
                  f".control\ntran {T / 400:.6g} {20 * T:.6g} 0 {T / 400:.6g}\nwrdata {tag}.txt i(VIRISO) i(VICF) v(s2out)\n.endc",
                  **args(v, 1400.0, 100e-12, probe=True))
    method = rs.run_tr(text, tag, 600)
    d = fe.wrdata(tag + ".txt")
    t, ir, ic, vo = d[:, 0], -d[:, 1], -d[:, 3], d[:, 5]
    m = t >= 10 * T
    rms = lambda x: float(np.sqrt(np.trapezoid(x[m] ** 2, t[m]) / (t[m][-1] - t[m][0])))
    return dict(rms_cf_a=rms(ic), rms_riso_a=rms(ir), rms_total_a=rms(ir + ic),
                peak_total_a=float(np.max(np.abs((ir + ic)[m]))), vout_peak_v=float(np.max(np.abs(vo[m]))),
                f0_hz=f0, rl=1400.0, cl=100e-12, method=method)


def merge_summary(upd):
    sp = os.path.join(fe.OUT, "summary.json")
    S = json.load(open(sp)) if os.path.exists(sp) else {}
    S.update(upd)
    json.dump(S, open(sp, "w"), indent=1)


def lowz_sweep():
    """All studies of the lowz set on the full load grid, the same criteria as main(), plus the plain and alt4 noise
    arrays for plot 04 (kept in lowz_arrays.pkl for the plots part)."""
    R = run_set(LOWZ)
    R["load_reg"] = load_reg(R)
    pres, (fp, npl) = noise_iso(PLAIN, NOISE_RL, NOISE_CL, "lowzrun_plain_noise")
    ares, (fa, na) = noise_iso(ALT4, NOISE_RL, NOISE_CL, "lowzrun_alt4_noise")
    R["checks"] = checks(R, {"noise": {"a_uv": pres["a_uv"]}})
    LOG(f"  lowz pass_all={R['checks']['all_pass']['ok']}")
    pickle.dump(dict(arr=R["arr"], plain=dict(f=fp, n=npl), alt4=dict(f=fa, n=na)),
                open(os.path.join(fe.OUT, "lowz_arrays.pkl"), "wb"))
    return {"set_lowz": dict(strip(R), checks=R["checks"]),
            "noise_compare_rl1400_cl100p": {"plain": pres, "alt4": ares, "lowz": R["noise"]}}


def lowz_thd():
    out = {}
    for v, k in ((LOWZ, "thd_lowz"), (ALT4, "thd_alt4")):
        out[k] = [thd_case(v, rl, cl, f0, f"lowzrun_{v['name']}_thd_{int(f0)}_{int(rl)}_{lab(cl)}")
                  for f0, rl, cl in THD_CASES]
    return out


def lowz_current():
    out = {}
    for v in (LOWZ, ALT4):
        n = v["name"]
        out[n] = dict(square_rl361_cl10n=probe_square(v, 361.0, 10e-9, f"lowzrun_{n}_probe_sq"),
                      sine_20k_2v83_rl1400_cl100p=probe_sine(v, f"lowzrun_{n}_probe_sine"))
    return {"current_probe": out}


def lowz_plots():
    pk = pickle.load(open(os.path.join(fe.OUT, "lowz_arrays.pkl"), "rb"))
    S = json.load(open(os.path.join(fe.OUT, "summary.json")))
    cmp_ = S["noise_compare_rl1400_cl100p"]
    fig, ax = plt.subplots()
    ax.loglog(pk["plain"]["f"], pk["plain"]["n"] * 1e9, "k--", lw=.9,
              label=f"plain follower ({cmp_['plain']['a_uv']:.3f} uV(A))")
    ax.loglog(pk["alt4"]["f"], pk["alt4"]["n"] * 1e9, lw=.9,
              label=f"alt4: 47 / 1k / 470p ({cmp_['alt4']['a_uv']:.3f} uV(A))")
    ax.loglog(pk["arr"]["noise"]["f"], pk["arr"]["noise"]["n"] * 1e9, lw=.9,
              label=f"lowz: 47 / 100 / 4.7n ({cmp_['lowz']['a_uv']:.3f} uV(A))")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Output noise density (nV/rtHz)")
    ax.set_title(f"Stage 2 isolation: noise, rl = {NOISE_RL:g} ohm, cl = {lab(NOISE_CL)}"); ax.legend(fontsize=8)
    rs.save(fig, OUTD, "04_lowz_vs_alt4_noise.png")

    fig, (b1, b2) = plt.subplots(1, 2, figsize=(10, 4.6))
    for cl in CL:
        A = pk["arr"][key(1400, cl)]
        for b in (b1, b2):
            b.plot(A["t"] * 1e6, A["y"], lw=.9, label=f"lowz, {lab(cl)}")
    b1.set_xlim(0, 5); b1.set_title("edge (0-5 us)"); b2.set_xlim(0, 20); b2.set_ylim(0.97, 1.03)
    b2.set_title("ripple (0-20 us)")
    for b in (b1, b2):
        b.set_xlabel("Time (us)"); b.set_ylabel("Normalised output")
    b1.legend(fontsize=7)
    fig.suptitle(f"lowz (47 / 100 / 4.7n), 10 kHz square wave, rl = {NOISE_RL:g} ohm")
    rs.save(fig, OUTD, "05_lowz_square.png")


def lowz_main(parts):
    parts = parts or ["sweep", "thd", "current", "plots"]
    for p in parts:
        LOG(f"lowz part: {p}")
        if p == "sweep":
            merge_summary(lowz_sweep())
        elif p == "thd":
            merge_summary(lowz_thd())
        elif p == "current":
            merge_summary(lowz_current())
        elif p == "plots":
            lowz_plots()
        else:
            raise SystemExit(f"unknown part {p}")
    LOG("done: " + ", ".join(parts))


# ------------------------------------------------------------------------------------------------ plots
def plots(final, P, R):
    fig, (a1, a2) = plt.subplots(2, 1, sharex=True)
    for cl in CL[1:]:
        k = key(NOISE_RL, cl)
        A = R["arr"][k]
        a1.semilogx(A["f"], 20 * np.log10(np.abs(A["T"])), label=f"{cl * 1e12:g} pF" if cl < 1e-9 else lab(cl))
        a2.semilogx(A["f"], np.degrees(np.unwrap(np.angle(A["T"]))), label=lab(cl))
    a1.set_ylabel("|T| (dB)"); a2.set_ylabel("phase T (deg)"); a2.set_xlabel("Frequency (Hz)")
    a1.set_title(f"Stage 2 isolation ({final}): loop gain, rl = {NOISE_RL:g} ohm"); a1.legend(fontsize=8)
    rs.save(fig, OUTD, "01_loop_gain.png")

    fig, (b1, b2) = plt.subplots(1, 2, figsize=(10, 4.6))
    for cl in CL[1:]:
        k = key(NOISE_RL, cl)
        A = R["arr"][k]
        b1.plot(A["t"] * 1e6, A["y"], lw=.9, label=f"{final}, {lab(cl)}")
        b2.plot(A["t"] * 1e6, A["y"], lw=.9, label=f"{final}, {lab(cl)}")
    Pp = P["arr"][key(NOISE_RL, 1e-9)]
    b1.plot(Pp["t"] * 1e6, Pp["y"], "k--", lw=.9, label="plain follower, 1n")
    b2.plot(Pp["t"] * 1e6, Pp["y"], "k--", lw=.9, label="plain follower, 1n")
    b1.set_xlim(0, 5); b1.set_title("edge (0-5 us)"); b2.set_xlim(0, 20); b2.set_ylim(0.97, 1.03)
    b2.set_title("ripple (0-20 us)")
    for b in (b1, b2):
        b.set_xlabel("Time (us)"); b.set_ylabel("Normalised output")
    b1.legend(fontsize=7)
    fig.suptitle(f"10 kHz square wave, rl = {NOISE_RL:g} ohm")
    rs.save(fig, OUTD, "02_square.png")

    fig, ax = plt.subplots()
    for cl in CL[1:]:
        A = R["arr"][key(361, cl)]
        ax.semilogx(A["fr"], A["g"] - gi(A["fr"], A["g"], 1e3), label=lab(cl))
    ax.set_xlim(1, 1e8); ax.set_ylim(-1, 1)
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain relative to 1 kHz (dB)")
    ax.set_title(f"Stage 2 isolation ({final}): closed-loop response, rl = 361 ohm"); ax.legend(fontsize=8)
    rs.save(fig, OUTD, "03_response.png")


# ------------------------------------------------------------------------------------------------ main
def main():
    S = dict(circuit="OPA1612 follower x1, RISO outside the loop, RF/CF feedback, +/-17 V, one channel",
             sets_order=[s["name"] for s in SETS], rl=list(RL), cl_pf=[0, 100, 330, 1000, 3300, 10000],
             noise_point=dict(rl=NOISE_RL, cl_pf=100),
             notes=["rf is fixed at 1 kOhm for every value set (task rule): its thermal noise sets the noise increase, "
                    "which is the same for every riso/cf"])
    LOG("plain follower (round-1 circuit)")
    P = run_set(PLAIN)
    P["load_reg"] = load_reg(P)
    P_out = strip(P)
    S["plain"] = P_out

    final = None
    tried = {}
    for v in SETS:
        LOG(f"value set {v['name']}: riso={v['riso']:g} rf={v['rf']:g} cf={v['cf']:.4g}")
        R = run_set(v)
        R["load_reg"] = load_reg(R)
        R["checks"] = checks(R, P)
        tried[v["name"]] = R
        LOG(f"  pass_all={R['checks']['all_pass']['ok']}")
        if R["checks"]["all_pass"]["ok"]:
            final = v["name"]
            break

    if final is None:
        # no set passes everything: report the one that fails the fewest criteria (ties: smaller worst overshoot)
        def nfail(n):
            c = tried[n]["checks"]
            return (sum(1 for k, x in c.items() if k != "all_pass" and not x["ok"]),
                    tried[n]["checks"]["overshoot_le_25"]["max_overshoot_pct"])
        best = min(tried, key=nfail)
        S["notes"].append(f"no value set passed every criterion; best (fewest failed criteria) is {best}")
        final_label = best
    else:
        final_label = final

    R = tried[final_label]
    for name, Rv in tried.items():
        S[f"set_{name}"] = dict(strip(Rv), checks=Rv["checks"])
    S["final"] = final_label
    S["final_passes_all"] = final is not None
    S["final_sets"] = dict(riso=R["riso"], rf=R["rf"], cf=R["cf"])
    S["final_load_reg"] = R["load_reg"]
    S["noise_plain_a_uv"] = P["noise"]["a_uv"]

    plots(final_label, P, R)

    LOG("THD, start values")
    thd = []
    for f0 in (1e3, 2e4):
        for rl, cl in ((361.0, 10e-9), (1400.0, 100e-12)):
            thd.append(thd_case(SETS[0], rl, cl, f0, f"start_thd_{int(f0)}_{int(rl)}_{lab(cl)}"))
    S["thd_start"] = thd
    fe_dir = fe.OUT
    S["run_dir"] = fe_dir
    merge_summary(S)      # keeps the lowz keys written by lowz_main() when main() is run again
    LOG(json.dumps({k: S[k] for k in ("final", "final_passes_all", "final_sets", "final_load_reg", "thd_start")},
                   indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "lowz":
        lowz_main(sys.argv[2:])
    else:
        main()
