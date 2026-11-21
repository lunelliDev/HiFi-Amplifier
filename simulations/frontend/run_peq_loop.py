"""Loop-gain stability margins of every op-amp in a parametric-EQ band stage (study peq_c), with the TI models.

Why: the output re-inverter (OPA1612, 10k/10k) had almost no phase margin (run_reinv_check.py, 2026-11-20); the
band stages also use OPA1612 with 10 kOhm networks, so each op-amp loop is checked before the full THD run.

Each band stage (A0 summing amp OPA1612, A1 SVF summer OPA1642B (behavioural model: its margin is indicative only),
A2 / A3 integrators OPA1612) is simulated alone, driven by an ideal source, loaded by the next band stage (flat,
behavioural op-amps "OPL") and 10 kOhm. The loop is broken at the output of one op-amp at a time by Middlebrook
double injection (voltage run + current run, 1 Hz-1 GHz): T = (Tv*Ti - 1) / (Tv + Ti + 2), Tv = -V(oa)/V(x),
Ti = i(VINJ) / (1 - i(VINJ)); this includes every loop that passes through that op-amp output (the SVF loops and
the gain-pot loop through the stage output).
Settings per band: gain a in {0 (cut), 0.5 (flat), 1 (boost)} x Q pot tq in {0, 1} x frequency pot tf in {0, 1}.
Reported per op-amp: unity-gain frequency, phase margin at the highest unity crossing, gain margin, number of
unity crossings, loop gain at 1 kHz; worst (minimum) phase margin over the settings.
Run: python run_peq_loop.py   (env PEQ_LOOP_N parallel jobs, default 8). Results out/stages/peq_c_loop/summary.json
Uses run_peq_c.py (netlist pieces, OPA1642B, 100 MOhm integrator leak, behavioural operating-point seed + fallbacks).
"""
import json, os, sys, time
import numpy as np
from multiprocessing import Pool

os.environ["PEQ_OUTDIR"] = os.environ.get("PEQ_LOOP_DIR", "peq_c_loop")   # PEQ_LOOP_DIR: other output folder
import frontend as fe
import run_peq_c as pc

SUMMARY = os.path.join(fe.OUT, "summary.json")
NPAR = int(os.environ.get("PEQ_LOOP_N", "8"))
OPL_SUB = pc.OPB_SUB.replace("OPB", "OPL")
OPS = tuple(os.environ.get("PEQ_LOOP_OPS", "A0,A1,A2,A3").split(","))   # e.g. A0,A4 (A4 = wiper buffer)


def netlist(i, st, opname, inj):
    j = (i + 1) % len(pc.BANDS)
    load = [l.replace(" OPB", " OPL") if l.startswith("XA") else l
            for l in pc.stage_lines(j, "y", "y2", dict(a=0.5, tf=0.5, tq=0.5), True)]
    lines = pc.stage_lines(i, "in", "y", st, False)
    xname = f"X{opname}_{i}"
    out = []
    node = None
    for l in lines:
        tok = l.split()
        if tok and tok[0] == xname:
            node = tok[5]
            tok[5] = node + "_oa"
            l = " ".join(tok)
        out.append(l)
    assert node, xname
    inj_lines = [f"VINJ {node} {node}_oa DC 0" + (" AC 1" if inj == "v" else "")]
    if inj == "i":
        inj_lines.append(f"IINJ 0 {node} DC 0 AC 1")
    L = [f"* peq_c loop gain, band {i} ({pc.BANDS[i][0]}) {json.dumps(st)}, break at {xname} output ({node})",
         f".include {fe.MODELS}/all.lib", OPL_SUB]
    if pc.OP_HI == "OPA1642B":
        L.append(pc.OPA1642B_SUB)
    L += [".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
          "VP vp 0 17", "VN vn 0 -17", "VIN vs 0 DC 0", "RS vs in 1m"]
    L += out + inj_lines + load + ["RL2 y2 0 10k"]
    an = f"ac dec 50 1 1e9\nwrdata TAG.txt v({node}_oa) v({node}) i(vinj)"
    return "\n".join(L + [".control", an, ".endc", ".end"])


def margins(f, T):
    ph = np.degrees(np.unwrap(np.angle(T)))
    dB = 20 * np.log10(np.abs(T))
    lf = np.log10(f)
    out = dict(fu_hz=None, pm_deg=None, gm_db=None, gm_hz=None, unity_crossings=0,
               t_1khz_db=float(np.interp(3.0, lf, dB)))
    cross = np.where(np.sign(dB[:-1]) * np.sign(dB[1:]) < 0)[0]
    out["unity_crossings"] = int(len(cross))
    if len(cross):
        k = cross[-1]
        t = dB[k] / (dB[k] - dB[k + 1])
        out.update(fu_hz=float(10 ** (lf[k] + t * (lf[k + 1] - lf[k]))), pm_deg=float(180 + ph[k] + t * (ph[k + 1] - ph[k])))
    below = np.where(ph <= -180)[0]
    if len(below) and below[0] > 0:
        k = below[0]
        t = (-180 - ph[k - 1]) / (ph[k] - ph[k - 1])
        out.update(gm_db=float(-(dB[k - 1] + t * (dB[k] - dB[k - 1]))), gm_hz=float(10 ** (lf[k - 1] + t * (lf[k] - lf[k - 1]))))
    return out


def read(tag):
    d = np.atleast_2d(np.loadtxt(os.path.join(fe.OUT, tag + ".txt")))
    return d[:, 0], [d[:, 3 * k + 1] + 1j * d[:, 3 * k + 2] for k in range(3)]


def job(args):
    i, a, tq, tf, opname = args
    st = dict(a=a, tf=tf, tq=tq)
    key = f"{pc.BANDS[i][0]}_a{pc.san(a)}_tq{pc.san(tq)}_tf{pc.san(tf)}_{opname}"
    try:
        tags = {}
        for inj in ("v", "i"):
            tag = f"{key}_{inj}"
            pc.run(netlist(i, st, opname, inj).replace("TAG.txt", tag + ".txt"), tag)
            tags[inj] = tag
        f, (oa, x, _) = read(tags["v"])
        _, (_, _, iv) = read(tags["i"])
        Tv = -oa / x
        Ti = iv / (1 - iv)
        r = margins(f, (Tv * Ti - 1) / (Tv + Ti + 2))
    except Exception as e:          # any failure is recorded, the other jobs go on
        r = dict(did_not_finish=f"{type(e).__name__}: {e}")
    print(key, json.dumps(r), flush=True)
    return key, r


if __name__ == "__main__":
    with open(os.path.join(fe.OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    t0 = time.time()
    jobs = [(i, a, tq, tf, op) for i in range(len(pc.BANDS)) for a in (0.0, 0.5, 1.0)
            for tq in (0.0, 1.0) for tf in (0.0, 1.0) for op in OPS]
    with Pool(NPAR) as p:
        res = dict(p.map(job, jobs))
    worst = {}
    for b in pc.BANDS:
        for op in OPS:
            ks = [k for k in res if k.startswith(b[0] + "_") and k.endswith("_" + op)]
            ok = [(res[k]["pm_deg"], k) for k in ks if res[k].get("pm_deg") is not None]
            worst[f"{b[0]}_{op}"] = dict(
                min_pm_deg=min(ok)[0] if ok else None, at=min(ok)[1] if ok else None,
                max_unity_crossings=max((res[k].get("unity_crossings", 0) for k in ks), default=None),
                n_failed=sum(1 for k in ks if "did_not_finish" in res[k] or res[k].get("pm_deg") is None))
    S = dict(runs=res, worst=worst, config=dict(op_a0_a2_a3="OPA161x (TI OPA1612)", op_a1=pc.OP_HI,
             cleak_ohm=pc.V["Cleak"], a0_cf_f=pc.A0_CF, load="next band stage flat, behavioural OPL, + 10 kOhm",
             method="Middlebrook double injection at the op-amp output"))
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)
    print(f"done in {time.time() - t0:.0f} s", flush=True)
