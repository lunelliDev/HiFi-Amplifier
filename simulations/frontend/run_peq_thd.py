"""THD of the 5-band parametric EQ (study peq_c), stage by stage, plus a speed probe of the full cascade.

Why: the full-cascade THD runs of run_peq_c.py (33 TI OPA1612 models, 6 ms at 0.5 us) did not finish in 45 min
(2026-11-20). Here each band stage (summing amp A0 + SVF: A1 OPA1642B, A2/A3 OPA1612 = 4 op-amps) is simulated
alone with full models, driven by an ideal sine and loaded by the next band stage (flat, behavioural op-amps
"OPL" = the OPB model, so the load impedance is right without the cost of more TI models). The output re-inverter
(OPA1612, 10k/10k, 3.98k || 100 pF) is simulated alone as well. The cascade THD is bounded by the sum of the
stage THDs (distortion adding in phase, worst case); limit 0.002 % (HW-DIST / Calc front-end budget).

Studies (python run_peq_thd.py <study> ...; results out/stages/peq_c_thd/summary.json):
  probe   full cascade (same netlist as run_peq_c.py thd: mid +12 dB at 1 kHz, Q mid, 2.83 V peak), 0.2 ms of
          transient at 0.5 us max step: (a) all nodes saved, (b) only v(out) saved. Wall time per simulated ms and
          the extrapolation to the 6 ms run; peak memory (ru_maxrss of the ngspice child).
  stages  each band at its geometric-centre frequency (tf set from the range study), gain +12 dB (a = 1),
          Q max (tq = 1) and Q min (tq = 0), input 0.707 V and 2.83 V peak; re-inverter at 2.83 V and 11.3 V peak
          (flat and +12 dB cascade outputs). 25 signal periods (settling: curve Q 4.9 decays with tau ~ 1.5 periods),
          max step T/500, only the stage output saved, ngspice fourier on the last period (fourgridsize 1024).
          Steady-state check: peak of the last period vs the one before (ratio should be ~1).
Environment: PEQ_THD_N (parallel runs, default 6), PEQ_THD_TIMEOUT (s per run, default 1800).
Uses run_peq_c.py (netlist pieces, OPA1642B, 100 MOhm integrator leak, behavioural operating-point seed).
"""
import json, os, re, resource, subprocess, sys, time
import numpy as np
from multiprocessing import Pool

os.environ["PEQ_OUTDIR"] = "peq_c_thd"
import frontend as fe
import run_peq_c as pc

SUMMARY = os.path.join(fe.OUT, "summary.json")
NPAR = int(os.environ.get("PEQ_THD_N", "6"))
TIMEOUT = int(os.environ.get("PEQ_THD_TIMEOUT", "1800"))
MAIN_SUMMARY = os.path.join(os.path.dirname(fe.OUT), "peq_c", "summary.json")
OPL_SUB = pc.OPB_SUB.replace("OPB", "OPL")
LIMIT_PCT = 0.002


def load(path):
    return json.load(open(path)) if os.path.exists(path) else {}


def save_summary(key, value):
    S = load(SUMMARY)
    S[key] = value
    S["config"] = dict(op_svf_summer=pc.OP_HI, op_other="OPA161x (TI OPA1612)", cleak_ohm=pc.V["Cleak"],
                       load_stage_ops="OPL (behavioural)", limit_pct=LIMIT_PCT)
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)


def tf_for(i, f_target):
    law = load(MAIN_SUMMARY)["range"][pc.BANDS[i][0]]["law_hz"]
    keys = sorted(law, key=float)
    t = np.array([float(k) for k in keys]); fr = np.array([law[k] for k in keys])
    return float(np.clip(np.interp(np.log10(f_target), np.log10(fr), t), 0, 1))


def timed_sim(text, tag, timeout):
    """ngspice in batch; returns (wall s, peak RSS MB of ngspice, log text)."""
    path = os.path.join(fe.OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    t0 = time.monotonic()
    p = subprocess.Popen(["ngspice", "-b", path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=fe.OUT)
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill(); p.communicate()
        raise
    wall = time.monotonic() - t0
    with open(os.path.join(fe.OUT, tag + ".log"), "w") as f:
        f.write(out)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", out):
        raise RuntimeError(f"ngspice problem in {tag}: see out/stages/peq_c_thd/{tag}.log")
    return wall, out


def seeded(text, tag):
    try:
        return text.replace("\n.control", "\n" + pc.behav_seed(text, tag) + "\n.control", 1), True
    except (RuntimeError, subprocess.TimeoutExpired):
        return text, False


# ------------------------------------------------------------------------------------------------ probe
def probe_job(args):
    name, save_all = args
    tf = tf_for(2, 1000)
    tag = f"probe_{name}"
    an = ("" if save_all else "save v(out)\n") + "tran 0.5u 0.2m 0 0.5u\nprint v(out)[0]"
    text = pc.netlist(pc.setting({2: dict(a=1.0, tf=tf, tq=0.5)}), an, source="VIN vs 0 SIN(0 2.83 1k)")
    text, ok = seeded(text, tag)
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    try:
        wall, _ = timed_sim(text, tag, 900)
    except subprocess.TimeoutExpired:
        return name, dict(did_not_finish="timeout after 900 s for 0.2 ms", seeded=ok)
    except RuntimeError as e:
        return name, dict(did_not_finish=str(e), seeded=ok)
    rss = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    per_ms = wall / 0.2
    return name, dict(wall_s_for_0p2ms=round(wall, 1), wall_s_per_ms=round(per_ms, 1),
                      extrapolated_6ms_min=round(per_ms * 6 / 60, 1), peak_rss_mb_children=round(max(rss, r0) / 1024, 0),
                      seeded=ok, note="extrapolation assumes a constant step rate; includes operating point")


def study_probe():
    res = {}
    for job in (("all_nodes", True), ("out_only", False)):     # one at a time: wall times not disturbed
        k, v = probe_job(job)
        res[k] = v
        print(k, v)
    save_summary(os.environ.get("PEQ_PROBE_KEY", "probe"), res)   # PEQ_PROBE_KEY: keep earlier probes


# ----------------------------------------------------------------------------------------------- stages
def stage_netlist(i, st, vin, f, nper=25, ppp=500):
    T = 1.0 / f
    j = (i + 1) % len(pc.BANDS)                 # load: the next band stage, flat, behavioural op-amps
    load = [l.replace(" OPB", " OPL") if l.startswith("XA") else l
            for l in pc.stage_lines(j, "y", "y2", dict(a=0.5, tf=0.5, tq=0.5), True)]
    L = [f"* peq_c stage {i} ({pc.BANDS[i][0]}) THD, {json.dumps(st)}, {vin} V peak at {f:.4g} Hz",
         f".include {fe.MODELS}/all.lib", OPL_SUB]
    if pc.OP_HI == "OPA1642B":
        L.append(pc.OPA1642B_SUB)
    L += [".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
          "VP vp 0 17", "VN vn 0 -17", f"VIN vs 0 SIN(0 {vin} {f:.6g})", "RS vs in 1m"]
    L += pc.stage_lines(i, "in", "y", st, False)
    L += load + ["RL2 y2 0 10k"]
    an = (f"set fourgridsize=1024\nsave v(y)\ntran {T / ppp:.6g} {nper * T:.6g} 0 {T / ppp:.6g}\n"
          f"fourier {f:.6g} v(y)\nwrdata TAG.txt v(y)")
    return "\n".join(L + [".control", an, ".endc", ".end"])


def reinv_netlist(vin, f=1000.0, nper=25, ppp=500):
    T = 1.0 / f
    L = ["* peq_c output re-inverter THD", f".include {fe.MODELS}/all.lib",
         ".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
         "VP vp 0 17", "VN vn 0 -17", f"VIN vs 0 SIN(0 {vin} {f:.6g})", "RS vs in 1m",
         "RIO in sjo 10k", "RFO y sjo 10k", f"XAO 0 sjo vp vn y {pc.OP_LO}", "RLOAD y 0 3.98k", "CLOAD y 0 100p"]
    an = (f"set fourgridsize=1024\nsave v(y)\ntran {T / ppp:.6g} {nper * T:.6g} 0 {T / ppp:.6g}\n"
          f"fourier {f:.6g} v(y)\nwrdata TAG.txt v(y)")
    return "\n".join(L + [".control", an, ".endc", ".end"])


def thd_job(args):
    tag, text, f = args
    text = text.replace("TAG.txt", tag + ".txt")
    text, ok = seeded(text, tag)
    try:
        wall, log = timed_sim(text, tag, TIMEOUT)
    except subprocess.TimeoutExpired:
        return tag, dict(did_not_finish=f"timeout after {TIMEOUT} s", seeded=ok)
    except RuntimeError as e:
        return tag, dict(did_not_finish=str(e), seeded=ok)
    mm = re.search(r"THD:\s*([0-9.eE+-]+)\s*%", log)
    d = np.atleast_2d(np.loadtxt(os.path.join(fe.OUT, tag + ".txt")))
    t, v = d[:, 0], d[:, 1]
    T = 1.0 / f
    last = np.abs(v[t >= t[-1] - T]).max()
    prev = np.abs(v[(t >= t[-1] - 2 * T) & (t < t[-1] - T)]).max()
    thd = float(mm.group(1)) if mm else None
    return tag, dict(thd_pct=thd, pass_limit=(None if thd is None else bool(thd <= LIMIT_PCT)),
                     out_peak_v=round(float(last), 4), settle_ratio_last_prev=round(float(last / prev), 6),
                     clipped=bool(last > 15.5), wall_s=round(wall, 1), seeded=ok)


def study_stages():
    jobs = []
    for i, b in enumerate(pc.BANDS):
        fc = float(np.sqrt(b[1] * b[2]))
        tf = tf_for(i, fc)
        for tq in (1.0, 0.0):
            for vin in (0.707, 2.83):
                st = dict(a=1.0, tf=tf, tq=tq)
                tag = f"thd_{b[0]}_tq{pc.san(tq)}_{pc.san(vin)}"
                jobs.append((tag, stage_netlist(i, st, vin, fc), fc))
    for vin in (2.83, 11.3):
        jobs.append((f"thd_reinv_{pc.san(vin)}", reinv_netlist(vin), 1000.0))
    with Pool(min(NPAR, len(jobs))) as p:
        res = dict(p.imap_unordered(thd_job, jobs))
    for k in sorted(res):
        print(k, res[k])
    # worst-case cascade bound: per input level and Q, the sum of the five stages + re-inverter
    bound = {}
    for tq in ("1p0", "0p0"):
        for vin, rvin in (("0p707", "2p83"), ("2p83", "11p3")):
            parts = [res.get(f"thd_{b[0]}_tq{tq}_{vin}", {}).get("thd_pct") for b in pc.BANDS]
            parts.append(res.get(f"thd_reinv_{rvin}", {}).get("thd_pct"))
            if all(p is not None for p in parts):
                s = sum(parts)
                bound[f"tq{tq}_in{vin}"] = dict(sum_pct=round(s, 6), pass_limit=bool(s <= LIMIT_PCT),
                                                 note="all five bands at +12 dB together is outside HW-GAIN-001 "
                                                      "(running total <= +12 dB); upper bound only")
            else:
                bound[f"tq{tq}_in{vin}"] = dict(incomplete=True)
    print("bound", bound)
    save_summary("stages", res)
    save_summary("cascade_bound", bound)


if __name__ == "__main__":
    with open(os.path.join(fe.OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    funcs = {"probe": study_probe, "stages": study_stages}
    for st in sys.argv[1:]:
        t0 = time.monotonic()
        funcs[st]()
        print(f"[{st}] done in {time.monotonic() - t0:.0f} s")
