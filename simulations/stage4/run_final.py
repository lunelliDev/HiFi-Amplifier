"""Final verification of Stage 4 with every protection and supply part (Hardware Rev. 0.5.559).

Two configurations, both the CR-24 design trimmed to 450 mA with the output limiter v1 (Ra 3.3 k, Rb 1.1 k, Rv 82 k,
Cb 1 nF, Ccb 220 pF, LED with 1 k shunt):
  baseline : round-3 / limiter design, the as-built switches off
  asbuilt  : asbuilt=True (gate-source clamps, output clamps, speaker switch 0.22 ohm + TVS, real rails, bias caps)
Two extra configurations (no limiter) check HW-PROT-010 with the clamps and without them.

Writes out/final/summary.json (one entry per study, both configurations side by side) and plots/final/.

Run: python run_final.py <study> ...   studies: loop square slew closed thd power imd noise dc psrr rails limiter
                                               shortnl plots   (or: all)
"""
import json, os, re, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_limiter as rl          # CR-24 design (c0), limiter helpers, LOADS
import stage4 as s
import run_round2 as r2
import run_round3 as r3
import run_studies as r1

OUT = os.path.join(HERE, "out", "final")
PLOTS = os.path.join(HERE, "plots", "final")
os.makedirs(OUT, exist_ok=True); os.makedirs(PLOTS, exist_ok=True)
s.OUT = OUT                                    # every netlist, log and data file of this run goes here
r3.PLOTS = PLOTS
SUMMARY = os.path.join(OUT, "summary.json")
NPROC = 4                                      # ngspice processes at once (memory limit)

KDRV = 0.95987        # output / drive ratio of the source path at 1 kHz (Rin 1 k against Rsrc 47 ohm): drive = target / KDRV
SQ_AMP = 0.66         # square-wave amplitude at the buffer input: about 12.7 V at the output (rated 12.65 V)
VIN_CLIP = rl.VIN_CLIP    # 1 % THD into 4 ohm (run_limiter), output ~20 V peak
VIN_RATED = rl.VIN_RATED  # 12.6 V peak at the output (20 W / 4 ohm, 10 W / 8 ohm)
VIN_HARD = rl.VIN_HARD
F45 = rl.F45

LIMV1 = dict(rl.lim_set("v1"), cl_ccb=220e-12, cl_led=True, cl_led_shunt=1000.0)
BASE = dict(rl.c0(), **LIMV1)
CF = {
    "baseline": BASE,
    "asbuilt": dict(BASE, asbuilt=True),
    "baseline_nolim": dict(BASE, climit=False, cl_led=False, cl_led_shunt=0.0, cl_ccb=0.0),
    "asbuilt_nolim": dict(BASE, asbuilt=True, climit=False, cl_led=False, cl_led_shunt=0.0, cl_ccb=0.0),
}
MAIN = ("baseline", "asbuilt")
NOLIM = ("baseline_nolim", "asbuilt_nolim")      # references without the output limiter (HW-PROT-010 / slew)


def _call(args):
    """Worker entry point: a failed simulation is recorded as an error entry instead of stopping the pool."""
    fn, job = args
    try:
        return fn(job)
    except Exception as e:     # noqa: BLE001 - the error text goes into the summary
        return job, dict(error=f"{type(e).__name__}: {str(e)[:200]}")


def todo(study, jobs):
    """Jobs without a valid entry in the summary (resume after an interruption or a failed run)."""
    done = json.load(open(SUMMARY)).get(study, {}) if os.path.exists(SUMMARY) else {}
    ok = {k for k, v in done.items() if "error" not in v}
    return [j for j in jobs if "/".join(map(str, j)) not in ok]


def run_jobs(fn, jobs):
    if not jobs:
        return {}
    with Pool(min(NPROC, len(jobs))) as p:
        return dict(p.imap_unordered(_call, [(fn, j) for j in jobs]))


def save_summary(study, res):
    summ = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
    old = summ.get(study, {})
    old = {k: v for k, v in old.items() if "error" not in v}          # keep valid earlier results
    summ[study] = dict(old, **{"/".join(map(str, k)) if isinstance(k, tuple) else str(k): v for k, v in res.items()})
    json.dump(summ, open(SUMMARY, "w"), indent=1, default=lambda o: float(o) if np.ndim(o) == 0 else o.tolist())


def ctag(*parts):
    return re.sub(r"[^A-Za-z0-9_.+-]", "_", "_".join(str(p) for p in parts))


# ----------------------------------------------------------------------------------------------- loop gain (REQ-05 / HW-PA)
LOOP_LOADS = {"8ohm": dict(rl=8.0), "4ohm": dict(rl=4.0), "open": dict(rl=1e6),
              "open_2u2": dict(rl=1e6, cload=2.2e-6), "8ohm_2u2": dict(rl=8.0, cload=2.2e-6),
              "4ohm_2u2": dict(rl=4.0, cload=2.2e-6)}


LOOP_OPTS = ("", " reltol=1e-4" + r2.RELAXED, r2.RELAXED, " method=gear")


def loop_full_try(c, tag):
    """run_round3.loop_full, retried with other solver options when the operating point is wrong. The default options
    give a wrong operating point for some loads (8 ohm || 2.2 uF baseline: loop gain -43 dB at 1 kHz; the true value is
    +93 dB), and the relaxed options fix one load but break another. The first option set that gives a crossover and
    a 1 kHz loop gain above 60 dB is used; the set is recorded in the summary."""
    last = None
    for k, opts in enumerate(LOOP_OPTS):
        c2 = dict(c, loopinj=True)
        an = (f".options{opts}\n.control\nac dec 40 0.01 200Meg\n"
              f"wrdata {tag}_{k}.txt v(outs) v(fbtop)\n.endc")
        try:
            s.run(s.netlist(c2, "VIN vin 0 DC 0", an), f"{tag}_{k}")
            f, (vo, vf) = r1.read_ac(f"{tag}_{k}.txt", 2)
            T = -vo / vf
            mag = 20 * np.log10(np.abs(T))
            ph = np.degrees(np.unwrap(np.angle(T[::-1])))[::-1]
            i = np.where(np.diff(np.sign(mag)) < 0)[0][-1]
            fu = float(np.interp(0, [mag[i + 1], mag[i]], [f[i + 1], f[i]]))
            ph -= 360 * np.ceil(np.interp(fu, f, ph) / 360)
            j = np.where((f > fu) & (ph < -180))[0]
            band = (f > 1.0) & (f < fu)
            kk = np.argmin(ph[band])
            m = dict(fu=fu, pm=float(180 + np.interp(fu, f, ph)),
                     gm=float(-np.interp(f[j[0]], f, mag)) if len(j) else None,
                     ph_min=float(ph[band][kk]), f_ph_min=float(f[band][kk]), t_at_ph_min=float(mag[band][kk]),
                     t_1k=float(np.interp(1e3, f, mag)), t_20k=float(np.interp(2e4, f, mag)),
                     t_1hz=float(np.interp(1, f, mag)), solver_options=opts or "default")
            if m["t_1k"] < 60:
                raise RuntimeError(f"loop gain at 1 kHz {m['t_1k']:.1f} dB: operating point suspect")
            return f, mag, ph, m
        except (RuntimeError, IndexError) as e:
            last = e
    raise RuntimeError(f"no solver option set gave a loop: {last}")


def job_loop(job):
    cn, ln = job
    c = dict(CF[cn], **LOOP_LOADS[ln])
    f, mag, ph, m = loop_full_try(c, ctag("fin_loop", cn, ln))
    np.savez(os.path.join(OUT, ctag("loop", cn, ln) + ".npz"), f=f, mag=mag, ph=ph)
    return job, m


def study_loop():
    jobs = [(cn, ln) for cn in MAIN for ln in LOOP_LOADS]
    save_summary("loop", run_jobs(job_loop, jobs))


# ----------------------------------------------------------------------------------------------- square waves
SQ_LOADS = {"8ohm": dict(rl=8.0), "8ohm_2u2": dict(rl=8.0, cload=2.2e-6)}


def sq_metrics(t, v, P):
    tr, tf, H = P / 4, 3 * P / 4, P / 2
    hi = float(np.median(v[(t > tf - 0.2 * H) & (t < tf)]))
    lo = float(np.median(v[(t > P - 0.2 * (P / 4)) & (t <= P)]))
    step = hi - lo
    up = (t > tr) & (t < tf); dn = (t > tf) & (t <= P)
    bad = np.where(np.abs(v[up] - hi) > 0.01 * abs(step))[0]
    hp = (t > tf - 0.5 * H) & (t < tf)
    return dict(hi_V=hi, lo_V=lo, step_V=step,
                overshoot_pct=max(0.0, float((v[up].max() - hi) / step * 100)),
                undershoot_pct=max(0.0, float((lo - v[dn].min()) / step * 100)),
                settle_1pct_us=float((t[up][bad[-1]] - tr) * 1e6) if len(bad) else 0.0,
                sign_changes_rise=int(np.sum(np.diff(np.sign(np.where(np.abs(v[up] - hi) > 0.01 * abs(step),
                                                                       v[up] - hi, 0.0))) != 0)),
                plateau_pp_mV=float((v[hp].max() - v[hp].min()) * 1e3))


SQ_OPTS = (" reltol=1e-5", " reltol=1e-4" + r2.RELAXED, " reltol=1e-4" + r2.RELAXED + " gmin=1e-10")


def sq_run(c, tag, A, P):
    """One period of a 0 -> +A -> 0 pulse (rise at P/4, fall at 3P/4), DC-coupled with the servo off. The pulse starts
    at 0 V (a start at -A left the limiter-fitted netlist in a dead state). Records v(spk) and v(outs), 20 ns edges,
    print step P/2000, maximum step 2 ns. The solver options are tried in turn: a run is accepted only if ngspice
    finishes and the output follows the step (a dead output, held at 0 V, was seen with the limiter and the 0.22 ohm
    switch under the relaxed options: gmin = 1e-10 is what let the transient move). Returns the data and the set used."""
    last = None
    for k, opts in enumerate(SQ_OPTS):
        try:
            s.run(s.netlist(dict(c, coupling="dc"), f"VIN vin 0 PULSE(0 {A} {P / 4:.9g} 20n 20n {P / 2:.9g} {P:.9g})",
                            f".options{opts}\n.control\ntran {P / 2000:.9g} {P:.9g} 0 2n\n"
                            f"wrdata {tag}.txt v(spk) v(outs)\n.endc"), tag)
        except RuntimeError as e:
            last = str(e)[:100]; continue
        d = s.wrdata(tag + ".txt", 0)
        if d[:, 3].max() > 5.0:
            return d, k
        last = "output did not follow the step (dead state)"
    raise RuntimeError(f"no solver option set worked: {last}")


SINE_OPTS = (" reltol=1e-4", " reltol=1e-4" + r2.RELAXED, " reltol=1e-4" + r2.RELAXED + " gmin=1e-10")


def tran_f(c, tag, src, f0, nskip, ncyc, step, gate=False, extra=""):
    """run_limiter.tran with the solver sets of SINE_OPTS (the limiter netlists need gmin = 1e-10 in some cases). Returns
    the same keys as run_limiter.tran, plus solver_set. Accepted only if ngspice finishes and the record is not empty."""
    c = dict(c, clprobe=True)
    T = 1 / f0; tstop = (nskip + ncyc) * T
    vec = "v(spk) v(outs) v(sn) v(sp) v(top) v(ovas) i(VDN) i(VDP) i(VVAS)"
    if c["climit"]:
        vec += " i(VLN) i(VLP)"
    if gate:
        vec += " v(gn) v(gp)"
    if extra:
        vec += " " + extra
    last = None
    for k, opts in enumerate(SINE_OPTS):
        an = f".options{opts}\n.control\ntran {step:.9g} {tstop:.9g} {nskip * T:.9g} {step:.9g}\nwrdata {tag}.txt {vec}\n.endc"
        try:
            s.run(s.netlist(c, src, an), tag)
        except RuntimeError as e:
            last = str(e)[:100]; continue
        d = s.wrdata(tag + ".txt", 0)
        os.remove(os.path.join(OUT, tag + ".txt"))
        out = {"t": d[:, 0]}
        for j, n in enumerate(vec.split()):
            out[n.replace("(", "_").replace(")", "")] = d[:, 2 * j + 1]
        out["solver_set"] = k
        return out
    raise RuntimeError(f"no solver option set worked: {last}")


THD_SETS = (" reltol=1e-6 vntol=1e-8", " reltol=1e-4 abstol=1e-10 chgtol=1e-14 itl4=1000 gmin=1e-10")


def thd_f(tag, c, f0, vpk, sets=THD_SETS):
    """run_round2.thd_one (same method: 6 cycles at 4096 points, H2 to H10 relative to H1) with the solver sets of
    SINE_OPTS and a check that the fundamental is near the target (a dead output would give almost none)."""
    gain = 1 + c["rf"] / c["ri"]; T = 1 / f0; nskip, ncyc = 3, 6
    tstop = (nskip + ncyc) * T; npts = 4096 * ncyc; step = ncyc * T / npts
    last = None
    for k, opts in enumerate(sets):
        an = (f".options{opts}\n.control\n"
              f"tran {step:.9g} {tstop:.9g} {nskip * T:.9g} {step / 2:.9g}\nlinearize v(spk)\nwrdata {tag}.txt v(spk)\n.endc")
        try:
            s.run(s.netlist(c, f"VIN vin 0 SIN(0 {vpk / gain} {f0})", an), tag)
        except RuntimeError as e:
            last = str(e)[:100]; continue
        d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
        tt = np.linspace(nskip * T, tstop, npts, endpoint=False)
        v = np.interp(tt, t, v); v = v - v.mean()
        X = np.abs(np.fft.rfft(v)) / (npts / 2); fr = np.fft.rfftfreq(npts, step)
        h = [X[ncyc * kk] for kk in range(1, 11)]
        mask = fr > 1e5; mask[[ncyc * kk for kk in range(1, len(X) // ncyc) if ncyc * kk < len(X)]] = False
        if h[0] < 0.5 * vpk:
            last = f"fundamental {h[0]:.3f} V for a {vpk:.3f} V target (dead output)"; continue
        return dict(thd=float(np.sqrt(sum(x * x for x in h[1:])) / h[0] * 100), harm=[float(x / h[0]) for x in h],
                    amp=float(h[0]), hf_ratio=float(np.sqrt((X[mask] ** 2).sum()) / h[0]), solver_set=k)
    raise RuntimeError(f"no solver option set worked: {last}")


def job_square(job):
    cn, f0, ln = job
    P = 1 / f0
    c = dict(CF[cn], **SQ_LOADS[ln])
    d, k = sq_run(c, ctag("sq", cn, int(f0), ln), SQ_AMP, P)
    return job, dict(sq_metrics(d[:, 0], d[:, 1], P), solver_set=k)


def study_square():
    jobs = [(cn, f0, ln) for cn in MAIN + NOLIM for f0 in (1e3, 2e4) for ln in SQ_LOADS]
    save_summary("square", run_jobs(job_square, jobs))


# ----------------------------------------------------------------------------------------------- slew rate (REQ-06)
def job_slew(job):
    cn, ln = job
    c = dict(CF[cn], infilt=False, **{"8ohm": dict(rl=8.0), "4ohm": dict(rl=4.0)}[ln])
    P = 1 / 2e4
    d, k = sq_run(c, ctag("slew", cn, ln), SQ_AMP, P)
    t, vo = d[:, 0], d[:, 3]                      # v(outs) at the amplifier output
    dt = np.diff(t); ok = dt > 0
    sr = np.where(ok, np.diff(vo) / np.where(ok, dt, 1.0), 0.0) / 1e6      # V/us; zero steps (duplicates) skipped
    tm = t[1:]
    up = (tm > P / 4 - 2e-6) & (tm < P / 4 + 4e-6); dn = (tm > 3 * P / 4 - 2e-6) & (tm < 3 * P / 4 + 4e-6)
    return job, dict(rise_V_us=float(sr[up].max()), fall_V_us=float(-sr[dn].min()), solver_set=k,
                     vout_hi_V=float(np.median(vo[(t > P / 4 + 10e-6) & (t < 3 * P / 4 - 2e-6)])))


def job_slew_r3(job):
    """Round-3 method: pulse from -A to +A (run_round3.square_one), which the limiter-fitted netlists may not solve."""
    cn, ln = job
    c = dict(CF[cn], infilt=False, **{"8ohm": dict(rl=8.0), "4ohm": dict(rl=4.0)}[ln])
    try:
        r = r3.square_one(c, ctag("slewr3", cn, ln), amp=SQ_AMP)
        return job, dict(rise_V_us=r["rise"], fall_V_us=r["fall"])
    except RuntimeError as e:
        return job, dict(error=f"{str(e)[:80]}")


def study_slew():
    save_summary("slew", run_jobs(job_slew, [(cn, ln) for cn in MAIN + NOLIM for ln in ("8ohm", "4ohm")]))
    save_summary("slew_r3method", run_jobs(job_slew_r3, [(cn, ln) for cn in MAIN + NOLIM for ln in ("8ohm", "4ohm")]))


# ----------------------------------------------------------------------------------------------- closed loop (REQ-05)
def job_closed(job):
    cn, ln = job
    c = dict(CF[cn], buffer=None, infilt=False, **{"8ohm": dict(rl=8.0), "4ohm": dict(rl=4.0)}[ln])
    tag = ctag("cl", cn, ln)
    s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", f".control\nac dec 50 0.01 50Meg\nwrdata {tag}.txt v(spk) v(ina)\n.endc"),
          tag)
    f, (v, vi) = r1.read_ac(tag + ".txt", 2)
    g = 20 * np.log10(np.abs(v / vi))            # Stage 4 closed loop, input at the 1 kohm node ina
    g1k = float(np.interp(1e3, f, g))
    hi = f[(f > 1e3) & (g < g1k - 3)]; lo = f[(f < 1e3) & (g < g1k - 3)]
    return job, dict(gain_1k_dB=g1k, gain_1k_lin=float(10 ** (g1k / 20)),
                     f3_low_Hz=float(lo[-1]) if len(lo) else None, f3_high_Hz=float(hi[0]) if len(hi) else None,
                     peak_dB=float(g.max() - g1k), gain_20k_dB=float(np.interp(2e4, f, g) - g1k),
                     gain_100k_dB=float(np.interp(1e5, f, g) - g1k))


def study_closed():
    save_summary("closed", run_jobs(job_closed, [(cn, ln) for cn in MAIN for ln in ("8ohm", "4ohm")]))


# ----------------------------------------------------------------------------------------------- THD and power
THD_CASES = {"1k_10W_8": (1e3, 12.65, 8.0), "20k_10W_8": (2e4, 12.65, 8.0), "1k_20W_4": (1e3, 12.65, 4.0),
             "1k_1W_8": (1e3, 4.0, 8.0), "20Hz_10W_8": (20.0, 12.65, 8.0)}
THD_VARIANTS = {"baseline": ("baseline", {}), "asbuilt": ("asbuilt", {}), "asbuilt_sw0.05": ("asbuilt", dict(swr=0.05))}


def job_thd(job):
    vl, cname = job
    cn, extra = THD_VARIANTS[vl]
    f0, vpk, rload = THD_CASES[cname]
    c = dict(CF[cn], rl=rload, **extra)
    return job, thd_f(ctag("thd", vl, cname), c, f0, vpk / KDRV, sets=(THD_SETS[1],))


def job_thdcheck(job):
    """Solver-set cross-check on the 10 W / 8 ohm 1 kHz point: each configuration with each option set."""
    vl, k = job
    cn, extra = THD_VARIANTS[vl]
    c = dict(CF[cn], rl=8.0, **extra)
    f0, vpk, rload = THD_CASES["1k_10W_8"]
    res = thd_f(ctag("thdchk", vl, k), c, f0, vpk / KDRV, sets=(THD_SETS[k],))
    return job, res


def study_thdcheck():
    save_summary("thdcheck", run_jobs(job_thdcheck, [(vl, k) for vl in ("baseline", "asbuilt") for k in (0, 1)]))


def study_thd():
    jobs = todo("thd", [(vl, cn) for vl in THD_VARIANTS for cn in THD_CASES])
    save_summary("thd", run_jobs(job_thd, jobs))


POWER_AMPS = {8.0: [14.0, 16.0, 18.0, 19.5, 20.5, 21.5, 22.5, 23.5], 4.0: [12.0, 14.0, 16.0, 18.5, 19.5, 20.5]}


def job_power(job):
    cn, rload, amp = job
    c = dict(CF[cn], rl=rload)
    return job, thd_f(ctag("pw", cn, rload, amp), c, 1e3, amp / KDRV, sets=(THD_SETS[1],))


def study_power():
    jobs = [(cn, rload, a) for cn in MAIN for rload, amps in POWER_AMPS.items() for a in amps]
    save_summary("power", run_jobs(job_power, todo("power", jobs)))


# ----------------------------------------------------------------------------------------------- IMD (REQ-11)
IMD = {"smpte": (60.0, 7020.0, 10.08, 2.52, 60.0, 1, 4), "ccif": (19e3, 20e3, 6.3, 6.3, 1e3, 2, 4)}


def job_imd(job):
    """As run_round3.imd_one, with the sources scaled by 1 / KDRV so the output carries the stated peak level."""
    cn, kind = job
    c = dict(CF[cn], rl=8.0)
    f1, f2, a1, a2, fb, nskip, nwin = IMD[kind]
    gain = 1 + c["rf"] / c["ri"]
    npts = 2 ** 18 if kind == "smpte" else 2 ** 16
    T = 1 / fb; step = nwin * T / npts; tstop = (nskip + nwin) * T
    src = f"VIN vin vin2 SIN(0 {a1 / KDRV / gain} {f1})\nVIN2 vin2 0 SIN(0 {a2 / KDRV / gain} {f2})"
    tag = ctag("imd", cn, kind)
    last = None
    for opts in THD_SETS:
        an = (f".options{opts}\n.control\n"
              f"tran {step:.9g} {tstop:.9g} {nskip * T:.9g} {step:.9g}\nwrdata {tag}.txt v(spk)\n.endc")
        try:
            s.run(s.netlist(c, src, an), tag); break
        except RuntimeError as e:
            last = str(e)[:100]
    else:
        raise RuntimeError(f"no solver option set worked: {last}")
    d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
    tt = np.linspace(nskip * T, tstop, npts, endpoint=False)
    v = np.interp(tt, t, v); v -= v.mean()
    X = np.abs(np.fft.rfft(v)) / (npts / 2); df = 1 / (nwin * T)
    A = lambda fx: float(X[int(round(fx / df))])
    if kind == "smpte":
        sb = [A(f2 + n * f1) for n in range(1, 5)] + [A(f2 - n * f1) for n in range(1, 5)]
        res = dict(imd_pct=float(np.sqrt(sum(x * x for x in sb)) / A(f2) * 100))
    else:
        res = dict(imd_pct=A(f2 - f1) / A(f2) * 100, d3_pct=max(A(2 * f1 - f2), A(2 * f2 - f1)) / A(f2) * 100)
    res["amp_f2_V"] = A(f2)
    return job, res


def study_imd():
    save_summary("imd", run_jobs(job_imd, [(cn, k) for cn in MAIN for k in IMD]))


# ----------------------------------------------------------------------------------------------- noise (HW-SYS-003)
def job_noise(job):
    cn, buf = job
    c = dict(CF[cn], buffer=buf)
    f, n, m = r2.noise_of(c, ctag("noise", cn, buf))
    return job, m


def study_noise():
    save_summary("noise", run_jobs(job_noise, [(cn, b) for cn in MAIN for b in (None, "opa1612")]))


# ----------------------------------------------------------------------------------------------- DC offset, servo, idle
def job_dc(job):
    """DC operating point with the output offset, the servo output and the idle current (ngspice prints the branch
    currents in lower case). Solver sets as SINE_OPTS: a failed operating point is retried with gmin = 1e-10."""
    cn, label, vdc, vos = job
    c = dict(CF[cn], rl=8.0, vos_servo=vos)
    tag = ctag("dc", cn, label)
    last = None
    for opts in ("", " reltol=1e-4" + r2.RELAXED + " gmin=1e-10"):
        try:
            log = s.run(s.netlist(c, f"VIN vin 0 DC {vdc}",
                                  f".options{opts}\n.control\nop\nprint v(outs) v(spk) v(sv) i(VDN) i(VDP)\n.endc"), tag)
            vals = {k.lower(): float(x) for k, x in re.findall(r"(\S+) = (\S+)", log) if k.lower().startswith(("v(", "i("))}
            if abs(vals["i(vdn)"]) < 0.2:          # idle current 0 A: the bias string did not settle (dead state)
                last = "idle current 0 A (dead bias state)"; continue
            break
        except RuntimeError as e:
            last = str(e)[:100]
    else:
        raise RuntimeError(f"operating point not solved: {last}")
    vals = {}
    for k, x in re.findall(r"(\S+) = (\S+)", log):
        k = k.lower()
        if k.startswith(("v(", "i(")):
            vals[k] = float(x)
    return job, dict(outs_mV=vals["v(outs)"] * 1e3, spk_mV=vals["v(spk)"] * 1e3, servo_V=vals["v(sv)"],
                     i_VDN_mA=vals["i(vdn)"] * 1e3, i_VDP_mA=vals["i(vdp)"] * 1e3)


def study_dc():
    servo_worst = (3.5e-3 - 0.996e-3)       # OPA141: datasheet maximum Vos 3.5 mV, typical 0.996 mV (SERVO_OPS)
    cases = [("typ_0V", 0.0, 0.0), ("worst_0V", 0.0, servo_worst), ("typ_+50mV", 0.05, 0.0),
             ("typ_-50mV", -0.05, 0.0), ("worst_+50mV", 0.05, servo_worst)]
    save_summary("dc", run_jobs(job_dc, [(cn, lb, v, vo) for cn in MAIN for lb, v, vo in cases]))


# ----------------------------------------------------------------------------------------------- PSRR
def job_psrr(job):
    cn, rail = job
    c = dict(CF[cn], rail_ac=rail, rl=8.0)
    tag = ctag("psrr", cn, rail)
    s.run(s.netlist(c, "VIN vin 0 DC 0", f".control\nac dec 30 10 1Meg\nwrdata {tag}.txt v(spk)\n.endc"), tag)
    f, (v,) = r1.read_ac(tag + ".txt", 1)
    g = 20 * np.log10(np.abs(v))
    return job, {f"{int(fx)}Hz_dB": float(np.interp(fx, f, g)) for fx in (100, 1e3, 1e4, 2e4, 1e5)}


def study_psrr():
    save_summary("psrr", run_jobs(job_psrr, [(cn, r) for cn in MAIN for r in ("vcc", "vee")]))


# ----------------------------------------------------------------------------------------------- rails: droop and ripple
RAIL_CASES = {"20k_4ohm_clip": (VIN_CLIP, 2e4, 4.0), "20k_4ohm_rated": (VIN_RATED, 2e4, 4.0),
              "1k_4ohm_clip": (VIN_CLIP, 1e3, 4.0)}


def job_rail(job):
    cn, cname = job
    vin, f0, rl = RAIL_CASES[cname]
    c = dict(CF[cn], rl=rl)
    extra = "v(vcc) v(vee)" + (" v(vsp) v(vsn)" if c["asbuilt"] else "")
    d = tran_f(c, ctag("rail", cn, cname), f"VIN vin 0 SIN(0 {vin} {f0})", f0, nskip=3, ncyc=3, step=1 / f0 / 2000,
               extra=extra)
    vdc = c["vcc"]
    res = dict(local_pos_min_V=float(d["v_vcc"].min()), local_pos_max_V=float(d["v_vcc"].max()),
               local_neg_min_V=float(d["v_vee"].min()), local_neg_max_V=float(d["v_vee"].max()),
               local_pos_droop_V=float(vdc - d["v_vcc"].min()), local_neg_droop_V=float(vdc + d["v_vee"].max()),
               local_pos_pp_mV=float((d["v_vcc"].max() - d["v_vcc"].min()) * 1e3),
               local_neg_pp_mV=float((d["v_vee"].max() - d["v_vee"].min()) * 1e3),
               iout_pk_A=float(np.abs(d["i_VDN"]).max()), out_pk_V=float(np.abs(d["v_spk"]).max()))
    if "v_vsp" in d:
        res.update(bulk_pos_pp_mV=float((d["v_vsp"].max() - d["v_vsp"].min()) * 1e3),
                   bulk_pos_min_V=float(d["v_vsp"].min()))
    return job, res


def study_rails():
    jobs = [(cn, cn2) for cn in MAIN for cn2 in RAIL_CASES]
    res = run_jobs(job_rail, jobs)
    res["cable_resonance_Hz_analytic"] = 1 / (2 * np.pi * np.sqrt(1e-6 * 1000e-6))   # 1 uH against 1000 uF
    save_summary("rails", res)


# ----------------------------------------------------------------------------------------------- limiter at 1 % and rated
LIM_CASES = {"4ohm_clip": ("4ohm", VIN_CLIP), "3.2ohm_clip": ("3.2ohm", VIN_CLIP),
             "4ohm_p45_clip": ("4ohm_p45", VIN_CLIP), "4ohm_m45_clip": ("4ohm_m45", VIN_CLIP),
             "8ohm_rated": ("8ohm", VIN_RATED), "4ohm_rated": ("4ohm", VIN_RATED)}
LED_DARK = 0.71e-3        # A: the LED stays dark up to this current (HW-PROT-008 normal-use pulses, Hardware Spec 8.2)


def job_limiter(job):
    cn, cname = job
    load, vin = LIM_CASES[cname]
    c = dict(CF[cn], **rl.LOADS[load])
    extra = "v(qlnd) v(qlndl) v(qlpd) v(qlpdl)"
    d = tran_f(c, ctag("lim", cn, cname), f"VIN vin 0 SIN(0 {vin} {F45})", F45, nskip=4, ncyc=2, step=1 / F45 / 2000,
               gate=True, extra=extra)
    m = rl.metrics(d, c)
    led_u = np.maximum(np.abs(d["i_VLN"]) - np.abs(d["v_qlnd"] - d["v_qlndl"]) / 1000, 0)     # minus the 1 k shunt
    led_l = np.maximum(np.abs(d["i_VLP"]) - np.abs(d["v_qlpd"] - d["v_qlpdl"]) / 1000, 0)
    w = np.gradient(d["t"]); T = d["t"][-1] - d["t"][0]
    res = dict(out_pk_V=m["vout_pk"], iu_pk_A=m["iu_pk"], il_pk_A=m["il_pk"],
               limiter_iu_pk_mA=float(np.abs(d["i_VLN"]).max() * 1e3), limiter_il_pk_mA=float(np.abs(d["i_VLP"]).max() * 1e3),
               led_u_pk_mA=float(led_u.max() * 1e3), led_l_pk_mA=float(led_l.max() * 1e3),
               led_frac_above_dark=float((w * ((led_u > LED_DARK) | (led_l > LED_DARK))).sum() / w.sum()),
               vgs_u_max=m["vgs_u_max"], vgs_u_min=m["vgs_u_min"], vgs_l_max=m["vgs_l_max"], vgs_l_min=m["vgs_l_min"])
    return job, res


def study_limiter():
    save_summary("limiter", run_jobs(job_limiter, [(cn, k) for cn in MAIN for k in LIM_CASES]))


# ----------------------------------------------------------------------------------------------- short without limiter
SHORT_CASES = {"rated_1k": VIN_RATED, "hard_1k": VIN_HARD}


def job_shortnl(job):
    cn, cname = job
    c = dict(CF[cn], rl=0.01)
    d = tran_f(c, ctag("shortnl", cn, cname), f"VIN vin 0 SIN(0 {SHORT_CASES[cname]} 1000)", 1e3, nskip=2, ncyc=2,
               step=1 / 1e3 / 2000, gate=True)
    m = rl.metrics(d, c)
    return job, dict(out_pk_V=m["vout_pk"], iu_pk_A=m["iu_pk"], il_pk_A=m["il_pk"], vgs_u_max=m["vgs_u_max"],
                     vgs_u_min=m["vgs_u_min"], vgs_l_max=m["vgs_l_max"], vgs_l_min=m["vgs_l_min"])


def study_shortnl():
    jobs = [(cn, k) for cn in ("baseline_nolim", "asbuilt_nolim") for k in SHORT_CASES]
    save_summary("shortnl", run_jobs(job_shortnl, jobs))


# ----------------------------------------------------------------------------------------------- figures
def plot_all():
    summ = json.load(open(SUMMARY))
    # loop gain: 8 ohm, 4 ohm, open, 8 ohm || 2.2 uF; baseline dashed, as-built solid
    curves = []
    cols = {"8ohm": "tab:blue", "4ohm": "tab:red", "open": "tab:green", "8ohm_2u2": "tab:purple"}
    for cn in MAIN:
        for ln in ("8ohm", "4ohm", "open", "8ohm_2u2"):
            d = np.load(os.path.join(OUT, ctag("loop", cn, ln) + ".npz"))
            m = summ["loop"]["/".join((cn, ln))]
            curves.append((f"{cn}, {ln}", d["f"], d["mag"], d["ph"], m,
                           dict(color=cols[ln], ls="-" if cn == "asbuilt" else "--")))
    r3.plot_loop(curves, "Final Stage 4: loop gain, baseline (dashed) and as built (solid)", "final_loop_gain.png")
    # square waves
    fig, axs = plt.subplots(2, 2, figsize=(12, 8))
    for i, f0 in enumerate((1e3, 2e4)):
        for j, cn in enumerate(MAIN):
            ax = axs[i, j]
            for ln, col in (("8ohm", "tab:blue"), ("8ohm_2u2", "tab:purple")):
                d = s.wrdata(ctag("sq", cn, int(f0), ln) + ".txt", 0)
                t = d[:, 0] * 1e6; v = d[:, 1]
                ax.plot(t, v, color=col, lw=.8, label=ln)
            ax.set_title(f"{cn}: square {int(f0)} Hz, ±12.7 V"); ax.set_xlabel("µs")
            ax.set_ylabel("Speaker (V)"); ax.legend(fontsize=8)
            ax.set_xlim(0, 1e6 / f0)
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "final_square.png")); plt.close(fig)
    # THD bars
    res = summ["thd"]
    names = list(THD_CASES)
    fig, ax = plt.subplots(figsize=(11, 5)); x = np.arange(len(names)); w = .27
    for k, vl in enumerate(THD_VARIANTS):
        vals = [res.get(f"{vl}/{n}", {}).get("thd", np.nan) for n in names]
        ax.bar(x + (k - 1) * w, vals, w, label=vl)
    ax.set_xticks(x, names); ax.set_yscale("log"); ax.set_ylabel("THD, H2–H10 (%)")
    ax.axhline(0.005, color="k", ls="--", lw=.8, label="REQ-07 / HW-DIST-001 0.005 %")
    ax.axhline(0.01, color="grey", ls=":", lw=1, label="HW-DIST-002/003 0.01 %")
    ax.legend(fontsize=8); ax.set_title("Final Stage 4: THD, baseline vs as built (0.22 Ω and 0.05 Ω switch)")
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "final_thd.png")); plt.close(fig)


# ----------------------------------------------------------------------------------------------- checks of 2026-11-15
# Method notes (all runs DC-coupled, servo off, buffer = OPA1612 model, as run_round3.square_one):
#  - the -A -> +A edge is taken from a -A state reached by a 50 us ramp from the 0 V operating point, so no run starts
#    at -A (the op point at -A is a dead state with the limiter fitted); edges are the round-3 ones (20 ns, 60 us / 85 us)
#  - ringing and the load step use the same start (ramp from 0 V); every run is checked for idle current (0.2 A min)

def pwl(points):
    return "PWL(" + " ".join(f"{t:.9g} {v:.9g}" for t, v in points) + ")"


NEW_OPTS = (" reltol=1e-5", " reltol=1e-4" + r2.RELAXED, " reltol=1e-4" + r2.RELAXED + " gmin=1e-10")
SLEW_LOADS = {"8ohm": dict(rl=8.0), "4ohm": dict(rl=4.0)}
RING_LOADS = {"8ohm_2u2": dict(rl=8.0, cload=2.2e-6), "open_2u2": dict(rl=1e6, cload=2.2e-6),
              "4ohm_2u2": dict(rl=4.0, cload=2.2e-6)}


def tran_try(c, tag, src, tstop, tmax, probes, sets=NEW_OPTS):
    """Transient from the 0 V operating point to tstop, print and max step tmax, DC-coupled. wrdata columns: time and
    value per probe (2k+1). Solver sets are tried in turn; the first one ngspice finishes is used."""
    last = None
    for k, opts in enumerate(sets):
        an = (f".options{opts}\n.control\ntran {tmax:.9g} {tstop:.9g} 0 {tmax:.9g}\n"
              f"wrdata {tag}.txt {probes}\n.endc")
        try:
            s.run(s.netlist(dict(c, coupling="dc"), src, an), tag)
        except RuntimeError as e:
            last = str(e)[:100]; continue
        return s.wrdata(tag + ".txt", 0), k
    raise RuntimeError(f"no solver option set worked: {last}")


def unpack(d, names):
    return {n: d[:, 2 * j + 1] for j, n in enumerate(names)}


# ---- slew rate, round-3 edges from the -A state
SLEW_SRC = pwl([(0, 0), (50e-6, -SQ_AMP), (60e-6, -SQ_AMP), (60.02e-6, SQ_AMP), (85e-6, SQ_AMP),
                (85.02e-6, -SQ_AMP), (110e-6, -SQ_AMP)])


def job_slewramp(job):
    cn, ln = job
    c = dict(CF[cn], infilt=False, **SLEW_LOADS[ln])
    d, k = tran_try(c, ctag("slewramp", cn, ln), "VIN vin 0 " + SLEW_SRC, 110e-6, 2e-9, "v(outs) v(spk) i(VDN) i(VDP)")
    t = d[:, 0]; v = unpack(d, ("outs", "spk", "idn", "idp"))
    vo = v["outs"]
    idle = float(np.median(np.abs(v["idn"][t < 1e-6])))
    lo = float(np.median(vo[(t > 52e-6) & (t < 59e-6)])); hi = float(np.median(vo[(t > 70e-6) & (t < 84e-6)]))
    if idle < 0.2 or abs(lo) < 5 or hi < 5:
        raise RuntimeError(f"dead state: idle {idle:.3f} A, -A plateau {lo:.2f} V, +A plateau {hi:.2f} V")
    dt = np.diff(t); ok = dt > 0
    sr = np.where(ok, np.diff(vo) / np.where(ok, dt, 1.0), 0.0) / 1e6          # V/us, same as run_round3.square_one
    tm = t[1:]
    up = (tm > 59e-6) & (tm < 62e-6); dn = (tm > 84e-6) & (tm < 87e-6)
    return job, dict(rise_V_us=float(sr[up].max()), fall_V_us=float(-sr[dn].min()), idle_A=idle,
                     plateau_lo_V=lo, plateau_hi_V=hi, solver_set=k)


def study_slewramp():
    jobs = [(cn, ln) for cn in MAIN + NOLIM for ln in SLEW_LOADS]
    save_summary("slew_ramp", run_jobs(job_slewramp, jobs))


# ---- capacitive load ringing: -A -> +A -> -A square, 10 full periods
def square_pwl(A, P, nper, t0=60e-6):
    """Ramp 0 -> -A over 50 us, hold to t0, then nper periods of a -A/+A square (rise at t0 + kP, fall P/2 later)."""
    pts = [(0, 0), (50e-6, -A)]
    for k in range(nper):
        tr = t0 + k * P; tf = tr + P / 2
        pts += [(tr, -A), (tr + 20e-9, A), (tf, A), (tf + 20e-9, -A)]
    pts += [(t0 + nper * P + P / 2 + 5e-6, -A)]
    return pts


def ring_edges(t, v, P, t0, nper):
    """Per steady-state edge (periods 2 .. nper - 2): overshoot and undershoot (% of the step, measured after the first
    crossing of the new plateau), ringing frequency from the extrema above 1 % of the step, envelope ratio per full ring
    (amplitude of extremum k+2 over k), time to settle within 1 % (None = not settled before the next edge) and the
    peak-to-peak ripple on the plateau before the next edge (sustained oscillation check)."""
    from scipy.signal import find_peaks
    H = P / 2; out = []
    for k in range(2, nper - 1):
        for kind in ("rise", "fall"):
            te = t0 + k * P + (0 if kind == "rise" else H)
            ini = float(np.median(v[(t > te - 0.2 * H) & (t < te)]))
            post = (t > te + 0.8 * H) & (t < te + H)
            fin = float(np.median(v[post]))
            step = fin - ini
            w = (t >= te) & (t < te + H)
            dev = (v[w] - fin) / step * 100          # 0 on the new plateau, -100 at the start, + beyond it
            tw = t[w] - te
            i0 = int(np.argmax(dev >= 0)) if np.any(dev >= 0) else len(dev)
            ov = float(max(0.0, dev.max()))
            und = float(max(0.0, -dev[i0:].min())) if i0 < len(dev) else 0.0
            d2, t2 = dev[i0:], tw[i0:]
            ex = np.sort(np.concatenate([find_peaks(d2, height=1.0)[0], find_peaks(-d2, height=1.0)[0]]))
            freq = float(1 / (2 * np.median(np.diff(t2[ex])))) if len(ex) >= 3 else None
            amp = np.abs(d2[ex])
            ratio = float(np.median(amp[2:] / amp[:-2])) if len(amp) >= 4 else None
            sig = np.where(np.abs(dev) > 1.0)[0]
            settled = len(sig) == 0 or sig[-1] < len(dev) - 1
            settle = float(tw[sig[-1]] * 1e6) if len(sig) and settled else (0.0 if not len(sig) else None)
            rip = v[post]
            out.append(dict(kind=kind, overshoot_pct=ov, undershoot_pct=und, ring_f_Hz=freq, env_ratio=ratio,
                            settle_1pct_us=settle, plateau_pp_mV=float((rip.max() - rip.min()) * 1e3), step_V=step))
    return out


RING_CASES = [(cn, f0, ln) for cn in MAIN for f0 in (1e3, 2e4) for ln in ("8ohm_2u2", "open_2u2")] + \
             [(cn, 1e3, "4ohm_2u2") for cn in MAIN]


def job_ring(job):
    cn, f0, ln = job
    P = 1 / f0; nper = 10
    c = dict(CF[cn], infilt=False, **RING_LOADS[ln])
    src = "VIN vin 0 " + pwl(square_pwl(SQ_AMP, P, nper))
    tmax = min(P / 2000, 100e-9) if f0 == 1e3 else 50e-9
    tstop = 60e-6 + nper * P + P / 2 + 10e-6
    d, k = tran_try(c, ctag("ring", cn, int(f0), ln), src, tstop, tmax,
                    "v(spk) v(outs) i(VDN) i(VDP)")
    t = d[:, 0]; v = unpack(d, ("spk", "outs", "idn", "idp"))
    idle = float(np.median(np.abs(v["idn"][t < 1e-6])))
    if idle < 0.2:
        raise RuntimeError(f"dead bias: idle {idle:.3f} A")
    E = ring_edges(t, v["spk"], P, 60e-6, nper)
    def med(key, kind):
        vals = [e[key] for e in E if e["kind"] == kind and e[key] is not None]
        return float(np.median(vals)) if vals else None
    res = dict(idle_A=idle, solver_set=k, n_edges=len(E) // 2)
    for kind in ("rise", "fall"):
        res.update({f"{kind}_overshoot_pct": med("overshoot_pct", kind), f"{kind}_undershoot_pct": med("undershoot_pct", kind),
                    f"{kind}_ring_f_Hz": med("ring_f_Hz", kind), f"{kind}_env_ratio": med("env_ratio", kind),
                    f"{kind}_settle_1pct_us": med("settle_1pct_us", kind)})
        res[f"{kind}_settled_all"] = all(e["settle_1pct_us"] is not None for e in E if e["kind"] == kind)
    res["sustained_pp_mV_max"] = float(max(e["plateau_pp_mV"] for e in E))
    res["step_V"] = float(np.median([abs(e["step_V"]) for e in E]))
    return job, res


def study_ring():
    jobs = [(cn, f0, ln) for cn, f0, ln in RING_CASES]
    save_summary("ring", run_jobs(job_ring, jobs))


# ---- 10 A load step, as-built rails (local rail nodes after the cable)
LOADSTEP = dict(tb=2e-3, tend=12e-3, tstop=17e-3, A=1.04, f=1e3,
                tmax=50e-9,            # maximum step (200 ns gave a ring at the Nyquist limit of the step)
                pre=(1.0e-3, 1.9e-3),  # pre-burst window for the rail DC reference (median)
                steady_pad=1e-3, end_pad=0.1e-3,   # steady part of the burst for the sine fit: tb+1 ms .. tend-0.1 ms
                onset_win=50e-6,       # onset residual window after tb
                env_win=10e-6,         # envelope window (running max of |deviation|)
                band=0.010)            # 10 mV recovery band


def job_loadstep(job):
    """2 ohm load on the speaker terminal, drive switched on at tb with a cosine start (the output jumps to about
    20 V peak at once: a 10 A peak current step into 2 ohm), 10 cycles at 1 kHz, then off (the output returns to 0 V).
    The limiter (as-built) caps the output current at about 5 A; the asbuilt_nolim reference shows the 10 A step."""
    cn, = job

    def win_max(t, x, t0, t1, win):
        """Envelope: max of |x| in consecutive windows of length win from t0 to t1. Returns window starts and maxima."""
        starts, mx = [], []
        for a in np.arange(t0, t1, win):
            m = (t >= a) & (t < a + win)
            if m.any():
                starts.append(a); mx.append(np.abs(x[m]).max())
        return np.array(starts), np.array(mx)

    def sine_fit(t, x, m, tb, f):
        """Least-squares sin + cos at f (t - tb) over the samples m. Returns (coefficients, fitted curve on all of t)."""
        w = 6.2831853 * f * (t - tb)
        X = np.c_[np.sin(w[m]), np.cos(w[m])]
        coef, *_ = np.linalg.lstsq(X, x[m], rcond=None)
        return coef, coef[0] * np.sin(w) + coef[1] * np.cos(w)

    c = dict(CF[cn], rl=2.0, infilt=True)
    L = LOADSTEP
    tb, te, A, f = L["tb"], L["tend"], L["A"], L["f"]
    dt = L["tmax"]
    src = (f"BIN vin 0 V={A}*min(max((time-{tb})/1e-6,0),1)*min(max(({te}-time)/1e-6,0),1)"
           f"*cos(6.2831853*{f:g}*(time-{tb}))")
    names = ("spk", "outs", "vcc", "vee", "vsp", "vsn", "idn", "idp")
    d, k = tran_try(c, ctag("loadstep", cn), src, L["tstop"], dt,
                    "v(spk) v(outs) v(vcc) v(vee) v(vsp) v(vsn) i(VDN) i(VDP)")
    t = d[:, 0]; v = unpack(d, names)
    burst = (t > tb) & (t < te)
    vdc = c["vcc"]
    res = dict(solver_set=k, vdc_V=vdc, tmax_ns=dt * 1e9,
               out_pk_V=float(np.abs(v["spk"][burst]).max()),
               iout_pk_A=float(max(np.abs(v["idn"]).max(), np.abs(v["idp"]).max())))

    # current peak: the conducting MOSFET, its V_DS (drain on vcc / vee, source at outs) and v(spk) at that moment
    ia, ib = np.abs(v["idn"]), np.abs(v["idp"])
    kp = int(np.argmax(np.maximum(ia, ib)))
    up = bool(ia[kp] >= ib[kp])
    res.update(ipk_side="upper" if up else "lower", ipk_t_us_after_tb=float((t[kp] - tb) * 1e6),
               ipk_A=float(max(ia[kp], ib[kp])), spk_at_ipk_V=float(v["spk"][kp]),
               vds_at_ipk_V=float(v["vcc"][kp] - v["outs"][kp]) if up else float(v["outs"][kp] - v["vee"][kp]))

    # rails on a uniform grid (the transient steps are adaptive); 3 kHz high-pass for the ring
    from scipy.signal import butter, sosfiltfilt, hilbert
    tu = np.arange(t[0], t[-1], dt)
    sos = butter(4, 3000, "hp", fs=1 / dt, output="sos")
    m_pre = (t > L["pre"][0]) & (t < L["pre"][1])
    m_steady = (t > tb + L["steady_pad"]) & (t < te - L["end_pad"])
    for key, nm, sgn in (("vcc", "pos", 1.0), ("vee", "neg", -1.0)):
        dc = float(np.median(v[key][m_pre]))              # pre-burst DC reference of this rail
        dev = v[key] - dc                                 # deviation from the pre-burst DC value
        hp = sosfiltfilt(sos, np.interp(tu, t, v[key]))
        env = np.abs(hilbert(hp))
        res[f"{nm}_ring_env_step_mV"] = float(env[(tu > tb) & (tu < tb + 0.1e-3)].max() * 1e3)
        res[f"{nm}_ring_env_1ms_mV"] = float(env[(tu > tb + 0.8e-3) & (tu < tb + 1e-3)].max() * 1e3)
        # frequency content of the step transient (10 us .. 0.5 ms): a spectrum, not peak spacing (the peak spacing
        # on the 50 ns grid gave sample-level values of 1-3 MHz that are not a ring)
        win = (tu > tb + 10e-6) & (tu < tb + 0.5e-3)
        S = np.abs(np.fft.rfft(hp[win] * np.hanning(win.sum()), n=1 << 18))
        fr = np.fft.rfftfreq(1 << 18, dt)
        res[f"{nm}_step_dom_f_kHz"] = float(fr[1 + np.argmax(S[1:])] / 1e3)
        res[f"{nm}_step_share_above_0p5MHz"] = float((S[fr > 0.5e6] ** 2).sum() / (S[1:] ** 2).sum())
        # onset: peak sag of the rail from the pre-burst DC over the burst
        res[f"{nm}_onset_droop_mV"] = float((np.max(dev[burst]) if sgn < 0 else -np.min(dev[burst])) * 1e3)
        # after 1 ms: envelope of the 3 kHz high-pass (ring) and of the raw deviation (includes the 1 kHz ripple)
        _, e_hp = win_max(tu, hp, tb + 1e-3, te, L["env_win"])
        _, e_raw = win_max(t, dev, tb + 1e-3, te, L["env_win"])
        res[f"{nm}_onset_env_after1ms_hp_max_mV"] = float(e_hp.max() * 1e3)
        res[f"{nm}_onset_env_after1ms_raw_max_mV"] = float(e_raw.max() * 1e3)
        coef, _ = sine_fit(t, dev, m_steady, tb, f)
        res[f"{nm}_rail_1kHz_fit_pk_mV"] = float(np.hypot(*coef) * 1e3)
        # recovery after the burst: the 10 us envelope of the deviation must stay below the 10 mV band until tstop
        t_s, env_post = win_max(t, dev, te, L["tstop"], L["env_win"])
        bad = np.where(env_post >= L["band"])[0]
        res[f"{nm}_env_at_tstop_mV"] = float(env_post[-1] * 1e3)
        if len(bad) == 0:
            res[f"{nm}_recovered"] = True; res[f"{nm}_recovery_us"] = 0.0
        elif bad[-1] == len(env_post) - 1:
            res[f"{nm}_recovered"] = False; res[f"{nm}_recovery_us"] = None
        else:
            res[f"{nm}_recovered"] = True; res[f"{nm}_recovery_us"] = float((t_s[bad[-1] + 1] - te) * 1e6)

    # output: best 1 kHz sine (sin + cos) on the steady part of the burst only
    coef, fit = sine_fit(t, v["spk"], m_steady, tb, f)
    resid = v["spk"] - fit
    res["out_fit_pk_V"] = float(np.hypot(*coef))
    res["out_resid_pk_steady_mV"] = float(np.abs(resid[m_steady]).max() * 1e3)
    res["out_resid_pk_onset_mV"] = float(np.abs(resid[(t > tb) & (t < tb + L["onset_win"])]).max() * 1e3)
    # steady-window diagnostics: clipping by the limiter and the 20 kHz high-pass content of v(spk)
    idx = np.where(m_steady)[0]
    res["out_pos_pk_steady_V"] = float(v["spk"][idx].max()); res["out_neg_pk_steady_V"] = float(v["spk"][idx].min())
    ku = idx[np.argmax(v["idn"][idx])]; kl = idx[np.argmin(v["idp"][idx])]
    res.update(steady_idn_pk_A=float(v["idn"][ku]), steady_vds_upper_V=float(v["vcc"][ku] - v["outs"][ku]),
               steady_idp_pk_A=float(-v["idp"][kl]), steady_vds_lower_V=float(v["outs"][kl] - v["vee"][kl]))
    tus = np.arange(tb + L["steady_pad"], te - L["end_pad"], dt)
    hp20 = sosfiltfilt(butter(4, 20e3, "hp", fs=1 / dt, output="sos"), np.interp(tus, t, v["spk"]))
    res["out_hp20k_steady_mV"] = float(np.abs(hp20).max() * 1e3)
    return job, res


def study_loadstep():
    save_summary("loadstep", run_jobs(job_loadstep, [("asbuilt",), ("asbuilt_nolim",)]))


# ---- worst-case DC offset from a nodeset of the converged typical solution
def job_dc_ns(job):
    cn = job[0]
    base = dict(CF[cn], rl=8.0)
    # `print all` writes one "name = value" line per vector: node voltages are bare names (outs = 9.96e-04); branch
    # currents carry "#" (vdn#branch, mn#gate) and are skipped, as are names with "+", "-" or "$" (not valid in .nodeset)
    log0 = s.run(s.netlist(dict(base, vos_servo=0.0), "VIN vin 0 DC 0", ".control\nop\nprint all\n.endc"), ctag("dcns_typ", cn))
    ns = [f"v({n})={float(x):.9g}" for n, x in re.findall(r"^([A-Za-z_][\w.]*) = (\S+)\s*$", log0, re.M)]
    if not ns:
        raise RuntimeError("no node voltages in the typical operating point")
    out = {}
    for label, vos in (("typ_0V", 0.0), ("worst_0V", 3.5e-3 - 0.996e-3)):
        an = f".nodeset {' '.join(ns)}\n.control\nop\nprint v(outs) v(spk) v(sv) i(VDN) i(VDP)\n.endc"
        log = s.run(s.netlist(dict(base, vos_servo=vos), "VIN vin 0 DC 0", an), ctag("dcns", cn, label))
        # the second print gives "v(outs) = ...", "i(vdn) = ..." (lower case)
        vals = {k.lower(): float(x) for k, x in re.findall(r"^(\S+) = (\S+)\s*$", log, re.M)
                if k.lower().startswith(("v(", "i("))}
        if "i(vdn)" not in vals or "i(vdp)" not in vals:
            raise RuntimeError(f"{label}: branch currents not found in the operating-point print")
        if abs(vals["i(vdn)"]) < 0.2:
            raise RuntimeError(f"{label}: idle current {vals['i(vdn)']:.3f} A (dead bias state)")
        out[label] = dict(outs_mV=vals["v(outs)"] * 1e3, spk_mV=vals["v(spk)"] * 1e3, servo_V=vals["v(sv)"],
                          i_VDN_mA=vals["i(vdn)"] * 1e3, i_VDP_mA=vals["i(vdp)"] * 1e3, nodeset_nodes=len(ns))
    return job, out


def study_dcns():
    res = {}
    for cn in ("baseline",):
        _, r = job_dc_ns((cn,))
        res[cn] = r
    summ = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
    summ["dc_nodeset"] = dict(summ.get("dc_nodeset", {}), **res)
    json.dump(summ, open(SUMMARY, "w"), indent=1, default=lambda o: float(o) if np.ndim(o) == 0 else o.tolist())


# ---- slewcmp: one factor at a time between the slew (pulse) and slew_ramp methods (run with the 8 ohm load)
# f1: slew as is (0 -> +A pulse, edges at 12.5 / 37.5 us); f3: ramp-method timeline, 0 V start, 0 -> +A (edges at 60 / 85 us);
# f4: full slew_ramp (-A -> +A -> -A); f5: extra, 0 -> +2A (separates the step size from the starting level of f4).
# A "_setN" label forces solver option set N (no fallback) to test the solver-set effect.
SLEWCMP_CASES = {
    "f1": dict(src=f"VIN vin 0 PULSE(0 {SQ_AMP} 12.5e-6 20n 20n 25e-6 50e-6)", tstep=25e-9, tstop=50e-6,
               er=12.5e-6, ef=37.5e-6, amp=SQ_AMP, set=None),
    "f1_set1": dict(src=f"VIN vin 0 PULSE(0 {SQ_AMP} 12.5e-6 20n 20n 25e-6 50e-6)", tstep=25e-9, tstop=50e-6,
                    er=12.5e-6, ef=37.5e-6, amp=SQ_AMP, set=1),
    "f3": dict(src="VIN vin 0 " + pwl([(0, 0), (60e-6, 0), (60.02e-6, SQ_AMP), (85e-6, SQ_AMP), (85.02e-6, 0), (110e-6, 0)]),
               tstep=2e-9, tstop=110e-6, er=60e-6, ef=85e-6, amp=SQ_AMP, set=None),
    "f4": dict(src="VIN vin 0 " + SLEW_SRC, tstep=2e-9, tstop=110e-6, er=60e-6, ef=85e-6, amp=SQ_AMP, set=None),
    "f4_set0": dict(src="VIN vin 0 " + SLEW_SRC, tstep=2e-9, tstop=110e-6, er=60e-6, ef=85e-6, amp=SQ_AMP, set=0),
    "f5": dict(src="VIN vin 0 " + pwl([(0, 0), (60e-6, 0), (60.02e-6, 2 * SQ_AMP), (85e-6, 2 * SQ_AMP),
                                       (85.02e-6, 0), (110e-6, 0)]),
               tstep=2e-9, tstop=110e-6, er=60e-6, ef=85e-6, amp=2 * SQ_AMP, set=None),
}
SLEWCMP_JOBS = ([("baseline", "8ohm", l) for l in ("f1", "f3", "f4", "f5")]
                + [("baseline_nolim", "8ohm", l) for l in ("f1", "f1_set1", "f3", "f4", "f4_set0", "f5")])


def cmp_measure(t, vo, idn, case):
    """Slew from the edges of the case (window: edge - 1 us to edge + 2 us, same for every case), plateaus, idle current."""
    dt = np.diff(t); ok = dt > 0
    sr = np.where(ok, np.diff(vo) / np.where(ok, dt, 1.0), 0.0) / 1e6          # V/us
    tm = t[1:]; er, ef, tstop = case["er"], case["ef"], case["tstop"]
    up = (tm > er - 1e-6) & (tm < er + 2e-6); dn = (tm > ef - 1e-6) & (tm < ef + 2e-6)

    def med(x, a, b):
        return float(np.median(x[(t > a) & (t < b)]))
    aidn = np.abs(idn)
    return dict(rise_V_us=float(sr[up].max()), fall_V_us=float(-sr[dn].min()),
                lo_pre_V=med(vo, er - 3e-6, er - 0.5e-6), hi_V=med(vo, er + 3e-6, ef - 0.5e-6),
                lo_post_V=med(vo, ef + 3e-6, tstop - 0.5e-6),
                idle_start_A=med(aidn, 0, 1e-6), idle_pre_A=med(aidn, er - 3e-6, er - 0.5e-6),
                idle_hi_A=med(aidn, er + 3e-6, ef - 0.5e-6),
                dt_median_ns=float(np.median(dt) * 1e9), dt_max_ns=float(dt.max() * 1e9), n_points=int(len(t)))


def cmp_run(c, tag, case):
    """Transient of one case, DC-coupled, servo off, print step case['tstep'], max step 2 ns. Solver option sets
    as SQ_OPTS (fallback in turn unless 'set' forces one); a run is accepted when the idle current is >= 0.2 A and the
    output reaches half the expected plateau. The record keeps i(VDN) for the idle current."""
    sets = [(k, o) for k, o in enumerate(SQ_OPTS)] if case["set"] is None else [(case["set"], SQ_OPTS[case["set"]])]
    last = None
    for k, opts in sets:
        an = (f".options{opts}\n.control\ntran {case['tstep']:.9g} {case['tstop']:.9g} 0 2n\n"
              f"wrdata {tag}.txt v(outs) v(spk) i(VDN) i(VDP)\n.endc")
        try:
            s.run(s.netlist(dict(c, coupling="dc"), case["src"], an), tag)
        except RuntimeError as e:
            last = str(e)[:100]; continue
        d = s.wrdata(tag + ".txt", 0)
        os.remove(os.path.join(OUT, tag + ".txt"))
        t = d[:, 0]
        m = cmp_measure(t, d[:, 1], d[:, 5], case)
        if m["idle_start_A"] < 0.2 or m["hi_V"] < 0.5 * 20 * case["amp"]:
            last = f"dead state: idle {m['idle_start_A']:.3f} A, plateau {m['hi_V']:.2f} V"; continue
        return dict(m, solver_set=k, solver_opts=opts.strip())
    raise RuntimeError(f"no solver option set worked: {last}")


def job_slewcmp(job):
    cn, ln, label = job
    case = SLEWCMP_CASES[label]
    c = dict(CF[cn], infilt=False, **SLEW_LOADS[ln])
    return job, cmp_run(c, ctag("slewcmp", cn, ln, label), case)


def study_slewcmp():
    jobs = todo("slewcmp", SLEWCMP_JOBS)
    if not jobs:
        print("slewcmp: nothing to run"); return
    with Pool(min(3, len(jobs))) as p:          # at most 3 ngspice processes
        res = dict(p.imap_unordered(_call, [(job_slewcmp, j) for j in jobs]))
    save_summary("slewcmp", res)
    for k, v in sorted(res.items(), key=lambda kv: str(kv[0])):
        print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()}, flush=True)


STUDIES = dict(thdcheck=study_thdcheck, loop=study_loop, square=study_square, slew=study_slew, closed=study_closed, thd=study_thd,
               power=study_power, imd=study_imd, noise=study_noise, dc=study_dc, psrr=study_psrr, rails=study_rails,
               limiter=study_limiter, shortnl=study_shortnl, slewramp=study_slewramp, ring=study_ring,
               loadstep=study_loadstep, dcns=study_dcns, slewcmp=study_slewcmp, plots=plot_all)

if __name__ == "__main__":
    names = sys.argv[1:] or ["loop"]
    if names == ["all"]:
        names = list(STUDIES)
    for n in names:
        print("== ", n, flush=True)
        STUDIES[n]()
        print("done", n, flush=True)
