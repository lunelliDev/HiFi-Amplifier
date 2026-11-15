"""Front end, simulation round 1, stage by stage: each stage alone, with its own source and load, checked against its
own requirements (as Stage 4 round 1). The starting values are the Specifications' (sec. 3.1, 4.4, 4.5, 4.7, 7.3).
Nothing here is a decision: the report gives the data; the hardware documents keep the values open.

Blocks
  stage1 : source -> input connector (100 kOhm, RF filter 1 kOhm + 220 pF) -> [jack x2 stage] -> K-ANA, K-SRC
           contacts -> Stage 1 Z-buffer (OPA1642 follower). Load: Stage 2's input (Assumption: 100 MOhm || 10 pF).

Writes out/stages/<block>/summary.json and plots/stages/<block>/.
  stage2 : ideal source (Stage 1 output) -> Stage 2 follower (OPA1612) -> lumped worst-case load (both EQ inputs and
           the pad, from the Stage 3 runs) || 100 pF.
  geq/peq: Stage 3 alone: ideal source (Stage 2 output) -> graphic or parametric EQ -> K-EQ1 contact -> pad -> volume.
Run: python run_stages.py stage1 geq peq stage2   (stage2 needs the geq and peq summaries for its load)
     ONLY=noise,thd python run_stages.py stage1   (re-run some sub-studies, keep the others in the summary)
"""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import frontend as fe

ROOT_OUT = os.path.join(fe.HERE, "out", "stages")
ROOT_PLOTS = os.path.join(fe.HERE, "plots", "stages")
plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                     "font.size": 10, "axes.titlesize": 11})

VIN_RCA = 2.0 * np.sqrt(2)      # 2 V RMS maximum on the RCA input (HW-IN-003)
VIN_JACK = 1.0 * np.sqrt(2)     # 1 V RMS maximum on the jack (HW-IN-003)
S2_LOAD = ("RLS2 s1out 0 100meg", "CLS2 s1out 0 {cl}")   # Stage 2 input + trace (Assumption)


ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x]   # sub-studies to run (empty = all)


def want(name):
    return not ONLY or name in ONLY


_fe_run = fe.run


def run_robust(text, tag, timeout=7200):
    """fe.run with fallbacks when ngspice fails (operating point): every node starting at 0 V (.nodeset all=0, a
    starting guess only), then rshunt = 1 TOhm, then 1 GOhm. No single start converges for every control setting. Retries are
    listed in retries.txt next to the summary."""
    tries = [("default", text),
             ("nodeset", text.replace("\n.control", "\n.nodeset all=0\n.control", 1)),
             # 1 TOhm from every node to ground: negligible against the kOhm networks, helps the DC solution
             ("rshunt", text.replace(".options reltol=1e-5", ".options rshunt=1e12 reltol=1e-5", 1)),
             # 1 GOhm: changed a converging parametric-EQ response by 0.0004 dB
             ("rshunt1g", text.replace(".options reltol=1e-5", ".options rshunt=1e9 reltol=1e-5", 1))]
    import subprocess
    is_tran = "\ntran " in text
    errors = (RuntimeError,) if is_tran else (RuntimeError, subprocess.TimeoutExpired)
    for k, (name, t) in enumerate(tries):
        try:
            # AC/noise/op runs take < 2 s; one that hangs for 45 s counts as a failure. Transient stalls are
            # handled by run_tr (gear).
            log = _fe_run(t, tag, timeout if is_tran else min(timeout, 45))
            if k:
                with open(os.path.join(fe.OUT, "retries.txt"), "a") as f:
                    f.write(f"{tag} {name}\n")
            return log
        except errors:
            if k == len(tries) - 1:
                raise


fe.run = run_robust


def use(block):
    fe.OUT = os.path.join(ROOT_OUT, block); os.makedirs(fe.OUT, exist_ok=True)
    d = os.path.join(ROOT_PLOTS, block); os.makedirs(d, exist_ok=True)
    return d


def aweight(f):
    f2 = f * f
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return ra * 10 ** (2.0 / 20)


def band_rms(f, n, weight=True):
    m = (f >= 20) & (f <= 2e4)
    w = aweight(f[m]) if weight else 1.0
    return float(np.sqrt(np.trapezoid((n[m] * w) ** 2, f[m])))


# --------------------------------------------------------------------------------------------- block netlists
def nl_stage1(c, source, analysis, cl=10e-12):
    L = fe.header(c, source, "Stage 1 alone (input network, [jack x2], Z-buffer)")
    L += fe.input_lines(c) + fe.stage1_lines(c)
    L += [S2_LOAD[0], S2_LOAD[1].format(cl=f"{cl:.6g}"), analysis, ".end"]
    return "\n".join(L)


def nl_eq(c, source, analysis, cl=10e-12):
    """Stage 3 alone: ideal source as Stage 2's output (1 ohm to measure the input current) -> graphic EQ, parametric
    EQ or the bypass wire (c["mode"]) -> K-EQ1 contact -> pad -> volume pot at maximum -> output-buffer input
    (Assumption: 100 MOhm || 10 pF). The other EQ only loads Stage 2 and is left out."""
    L = fe.header(c, source, f"Stage 3 alone ({c['mode']})")
    L += ["RS2OUT vs s2out 1"]
    if c["mode"] == "geq":
        L += fe.geq_lines(c)
    elif c["mode"] == "peq":
        L += fe.peq_lines(c)
    out = {"bypass": "s2out", "geq": "geq", "peq": "peq"}[c["mode"]]
    L += [f"RKEQ {out} eqo {fe.r(c['contact'])}", f"RPADS eqo pado {fe.r(c['pad_rs'])}",
          f"RPADSH pado 0 {fe.r(c['pad_rsh'])}"]
    L += fe.pot("VOL", "0", "volw", "pado", c["vol_pot"], c["vol"])
    L += ["RLBUF volw 0 100meg", f"CLBUF volw 0 {cl:.6g}", analysis, ".end"]
    return "\n".join(L)


def nl_stage2(c, source, analysis, cl=None):
    """Stage 2 alone: ideal source as Stage 1's output -> OPA1612 follower -> lumped load (c["s2_rl"], c["s2_cl"]):
    the worst-case input impedance of both EQs and the pad, from the Stage 3 runs."""
    L = fe.header(c, source, "Stage 2 alone")
    L += ["RS1OUT vs s1out 1m"] + fe.stage2_lines(c)
    L += [f"RLOAD s2out 0 {c['s2_rl']:.6g}", f"CLOAD s2out 0 {(cl if cl is not None else c['s2_cl']):.6g}",
          analysis, ".end"]
    return "\n".join(L)


BLOCKS = {"stage1": nl_stage1, "eq": nl_eq, "stage2": nl_stage2}


def run_tr(text, tag, timeout=300):
    """Transient with the default (trapezoidal) method; if it does not finish in `timeout` s (the gyrator and SVF
    models can stall it), retry with method=gear. Returns the method used."""
    import subprocess
    try:
        fe.run(text, tag, timeout=timeout)
        return "trap"
    except (subprocess.TimeoutExpired, RuntimeError):
        subprocess.run(["pkill", "-f", f"ngspice -b {os.path.join(fe.OUT, tag)}.cir"])
        fe.run(text.replace(".options reltol=1e-5", ".options method=gear reltol=1e-5", 1), tag, timeout=7200)
        return "gear"


def ac_resp(nl, c, tag, nodes, f1=1.0, f2=10e6, ppd=50, source="VSRC vs 0 DC 0 AC 1", **kw):
    vec = " ".join(f"v({n})" for n in nodes)
    fe.run(nl(c, source, f".control\nac dec {ppd} {f1} {f2}\nwrdata {tag}.txt {vec}\n.endc", **kw), tag)
    d = fe.wrdata(tag + ".txt")
    return d[:, 0], {n: d[:, 3 * k + 1] + 1j * d[:, 3 * k + 2] for k, n in enumerate(nodes)}


def f3db(f, h, ref):
    """Highest frequency where |h| is still within 3 dB of ref (None if beyond the sweep)."""
    g = 20 * np.log10(np.abs(h)) - ref
    above = np.where((g < -3) & (f > 1e3))[0]
    if not len(above):
        return None
    k = above[0]
    return float(np.interp(-3, [g[k], g[k - 1]], [f[k], f[k - 1]]))


def tran_fft(job):
    """Worker: transient, FFT; returns harmonics (relative) at the output and at the ideal source (method floor)."""
    block, tag, c, src, node, f0 = job
    ncyc_skip, ncyc = 3, 8
    T = 1 / f0; tstop = (ncyc_skip + ncyc) * T; npts = 2048 * ncyc
    step = ncyc * T / npts
    an = (".options reltol=1e-6 vntol=1e-9\n.control\n"
          f"tran {step} {tstop} {ncyc_skip*T} {step/2}\nlinearize v({node}) v(vs)\n"
          f"wrdata {tag}.txt v({node}) v(vs)\n.endc")
    method = run_tr(BLOCKS[block](c, src, an), tag, timeout=900)
    d = fe.wrdata(tag + ".txt")
    tt = np.linspace(ncyc_skip * T, tstop, npts, endpoint=False)
    out = {"method": method}
    for name, col in (("out", 1), ("src", 3)):
        v = np.interp(tt, d[:, 0], d[:, col]); v = v - v.mean()
        X = np.abs(np.fft.rfft(v * np.hanning(npts))) / (npts / 4)
        h = [X[ncyc * k] for k in range(1, 11)]
        out[name] = dict(thd_pct=float(np.sqrt(sum(x * x for x in h[1:])) / h[0] * 100), fund_vpk=float(h[0]),
                         h2_db=float(20 * np.log10(h[1] / h[0])), h3_db=float(20 * np.log10(h[2] / h[0])))
    return tag, out


def imd_one(job):
    """Worker: SMPTE IMD (60 Hz + 7 kHz, 4:1), sidebands n = 1..4 relative to 7 kHz."""
    block, tag, c, vpk, node = job
    a1, a2 = vpk * 0.8, vpk * 0.2
    T = 0.05; skip = 2 / 60; npts = 2 ** 16; step = T / npts
    an = (".options reltol=1e-6 vntol=1e-9\n.control\n"
          f"tran {step} {skip + T} {skip} {step/2}\nlinearize v({node}) v(vs)\nwrdata {tag}.txt v({node}) v(vs)\n.endc")
    method = run_tr(BLOCKS[block](c, f"VSRC vs1 0 SIN(0 {a1} 60)\nVSRC2 vs vs1 SIN(0 {a2} 7000)", an), tag, timeout=1800)
    d = fe.wrdata(tag + ".txt")
    tt = np.linspace(skip, skip + T, npts, endpoint=False)
    res = {"method": method}
    for name, col in (("imd_pct", 1), ("floor_pct", 3)):      # floor: the ideal source through the same method
        v = np.interp(tt, d[:, 0], d[:, col]); v = v - v.mean()
        X = np.abs(np.fft.rfft(v * np.hanning(npts))) / (npts / 4)
        df = 1 / T; a7 = X[int(round(7000 / df))]
        side = [X[int(round((7000 + s * n * 60) / df))] for n in range(1, 5) for s in (-1, 1)]
        res[name] = float(np.sqrt(sum(x * x for x in side)) / a7 * 100)
    return tag, res


def _in_dir(args):
    out, fn, job = args            # workers start fresh (forkserver): set the output folder in each
    fe.OUT = out
    return fn(job)


def pool_map(fn, jobs, n=10):
    from multiprocessing import Pool
    with Pool(min(n, len(jobs))) as p:
        return dict(p.imap_unordered(_in_dir, [(fe.OUT, fn, j) for j in jobs]))


def save(fig, d, name):
    fig.tight_layout(); fig.savefig(os.path.join(d, name)); plt.close(fig)


# --------------------------------------------------------------------------------------------- Stage 1
def stage1():
    pd = use("stage1")
    nl = nl_stage1
    sp = os.path.join(fe.OUT, "summary.json")
    S = json.load(open(sp)) if ONLY and os.path.exists(sp) else {}
    rca, jack = fe.cfg(), fe.cfg(input="jack")
    vin = {"rca": VIN_RCA, "jack": VIN_JACK}
    gain_nom = {"rca": 0.0, "jack": 20 * np.log10(2)}

    if want("response"):
        # 1. response and gain (HW-GAIN-002 x1 +/- 0.1 dB; HW-IN-014 +6 dB +/- 0.2 dB), source 100 ohm and 1 kOhm
        print("stage1: response"); res = {}
        fig, ax = plt.subplots()
        for name, c in (("rca_rs100", rca), ("rca_rs1k", fe.cfg(rsrc=1e3)), ("jack_rs100", jack),
                        ("jack_rs1k", fe.cfg(input="jack", rsrc=1e3))):
            f, h = ac_resp(nl, c, f"s1_ac_{name}", ["s1out", "conn"])
            g = 20 * np.log10(np.abs(h["s1out"]))
            g1k = float(np.interp(1e3, f, g)); m = (f >= 20) & (f <= 2e4)
            zin = np.abs(h["conn"] / ((1 - h["conn"]) / c["rsrc"]))
            res[name] = dict(gain_1k_db=g1k, gain_err_db=g1k - gain_nom[name.split("_")[0]],
                             dev_20_20k_db=[float(g[m].min() - g1k), float(g[m].max() - g1k)],
                             f3_hz=f3db(f, h["s1out"], g1k),
                             zin_kohm={str(fz): float(np.interp(fz, f, zin) / 1e3) for fz in (20, 1e3, 1e4, 2e4)})
            ax.semilogx(f, g - g1k, label=f"{name}: f−3dB {res[name]['f3_hz']/1e3:.0f} kHz")
            if name == "rca_rs100":
                zf, zz = f, zin
        ax.set_xlim(10, 10e6); ax.set_ylim(-12, 2); ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Gain relative to 1 kHz (dB)"); ax.set_title("Stage 1: response from the source to the Z-buffer output")
        ax.legend(fontsize=8); save(fig, pd, "01_response.png")
        fig, ax = plt.subplots()
        ax.loglog(zf, zz / 1e3); ax.axhline(100, color="grey", ls=":"); ax.set_xlim(10, 1e6)
        ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("|Z_in| (kΩ)")
        ax.set_title("Stage 1: input impedance at the RCA connector (HW-IN-001: ≥ 100 kΩ)")
        save(fig, pd, "02_zin.png")
        S["response"] = res

    if want("noise"):
        # 2. noise at the Z-buffer output: input shorted at the connector and input open (nothing plugged in)
        print("stage1: noise"); res = {}
        fig, ax = plt.subplots()
        cases = [("rca_shorted", fe.cfg(rsrc=1e-3)), ("rca_open", fe.cfg(rsrc=1e9)),
                 ("jack_shorted_r1k", fe.cfg(input="jack", rsrc=1e-3)),
                 ("jack_shorted_r4k7", fe.cfg(input="jack", rsrc=1e-3, jack_r=4.7e3)),
                 ("jack_shorted_r10k", fe.cfg(input="jack", rsrc=1e-3, jack_r=10e3))]
        for name, c in cases:
            tag = f"s1_noise_{name}"
            an = f".control\nnoise v(s1out) VSRC dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum\n.endc"
            fe.run(nl(c, "VSRC vs 0 DC 0 AC 1", an), tag)
            d = fe.wrdata(tag + ".txt"); f, n = d[:, 0], d[:, 1]
            res[name] = dict(a_uv=band_rms(f, n) * 1e6, unw_uv=band_rms(f, n, False) * 1e6,
                             d1k_nv=float(np.interp(1e3, f, n)) * 1e9)
            ax.loglog(f, n * 1e9, label=f"{name}: {res[name]['a_uv']:.2f} µV(A)")
        ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Output noise density (nV/√Hz)")
        ax.set_title("Stage 1: noise at the Z-buffer output"); ax.legend(fontsize=8)
        save(fig, pd, "03_noise.png")
        S["noise"] = res

    if want("thd"):
        # 3. THD (harmonics 2-10) at the maximum input level and SMPTE IMD (HW-FE-001/002 share, <= 0.002 % for all)
        print("stage1: thd, imd")
        jobs = [("stage1", f"s1_thd_{k}_{int(f0)}", c, f"VSRC vs 0 SIN(0 {vin[k]} {f0})", "s1out", f0)
                for k, c in (("rca", rca), ("jack", jack)) for f0 in (1e3, 2e4)]
        S["thd"] = pool_map(tran_fft, jobs)
        S["imd"] = pool_map(imd_one, [("stage1", f"s1_imd_{k}", c, vin[k], "s1out")
                                      for k, c in (("rca", rca), ("jack", jack))])

    if want("transfer"):
        # 4. transfer: a slow 100 Hz sine up to near the rails (a DC sweep fails where the jack stage saturates): input
        # (jack 8.2 V: the run stalls at 7.5 V, a numerical problem of the model; 8.2 V clips the x2 stage) range before the output leaves the ideal gain by 1 % (clipping) and monotonic (no phase reversal)
        print("stage1: transfer"); res = {}
        fig, ax = plt.subplots()
        for name, c, g, vmax in (("rca", rca, 1.0, 16.5), ("jack", jack, 2.0, 8.2)):
            tag = f"s1_xfer_{name}"
            fe.run(nl(c, f"VSRC vs 0 SIN(0 {vmax} 100)", f".control\ntran 5u 10m 0 5u\nwrdata {tag}.txt v(vs) v(s1out)\n.endc"),
                   tag)
            d = fe.wrdata(tag + ".txt"); x, y = d[:, 1], d[:, 3]
            ideal = g * x * fe.BASE["rzin"] / (fe.BASE["rzin"] + c["rsrc"])
            bad = np.abs(y - ideal) > np.maximum(0.01 * np.abs(ideal), 0.02)   # 1 %, 20 mV floor (offset)
            lo = float(x[bad & (x < 0)].max()) if np.any(bad & (x < 0)) else float(x.min())
            hi = float(x[bad & (x > 0)].min()) if np.any(bad & (x > 0)) else float(x.max())
            dx, dy = np.diff(x), np.diff(y)
            res[name] = dict(in_lin_v=[lo, hi], out_lin_v=[g * lo, g * hi], out_min_v=float(y.min()),
                             out_max_v=float(y.max()), monotonic=bool(np.all(dx * dy >= -1e-4)),
                             margin_db=float(20 * np.log10(min(abs(lo), abs(hi)) / vin[name])),
                             sweep_vpk=vmax)
            ax.plot(x, y, label=name)
        ax.set_xlabel("Source voltage (V)"); ax.set_ylabel("Z-buffer output (V)")
        ax.set_title("Stage 1: transfer on ±17 V rails (100 Hz sine)"); ax.legend()
        save(fig, pd, "04_transfer.png")
        S["transfer"] = res

    if want("square"):
        # 5. square wave, 10 kHz, 1 V peak, 20 ns edges: overshoot with 10 pF and 100 pF on the output
        print("stage1: square"); res = {}
        fig, ax = plt.subplots()
        for name, c, cl in (("rca_10p", rca, 10e-12), ("rca_100p", rca, 100e-12), ("jack_10p", jack, 10e-12),
                            ("jack_100p", jack, 100e-12)):
            tag = f"s1_sq_{name}"
            fe.run(nl(c, "VSRC vs 0 PULSE(-1 1 0 20n 20n 50u 100u)",
                      f".control\ntran 2n 20u 0 2n\nwrdata {tag}.txt v(s1out)\n.endc", cl=cl), tag)
            d = fe.wrdata(tag + ".txt"); t, v = d[:, 0], d[:, 1]
            v0 = float(v[0]); vs = float(np.median(v[(t > 15e-6)]))
            y = (v - v0) / (vs - v0)
            i10 = int(np.argmax(y >= 0.1)); i90 = int(np.argmax(y >= 0.9))
            res[name] = dict(overshoot_pct=float((y.max() - 1) * 100), rise_10_90_ns=float((t[i90] - t[i10]) * 1e9))
            ax.plot(t * 1e6, y, label=f"{name}: {res[name]['overshoot_pct']:.1f} %")
        ax.set_xlim(0, 2); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Normalised output")
        ax.set_title("Stage 1: 10 kHz square-wave edge"); ax.legend(fontsize=8)
        save(fig, pd, "05_square.png")
        S["square"] = res

    if want("offset"):
        # 6. DC offset at the output: source 100 ohm (connected) and open (100 kOhm to ground only)
        print("stage1: offset"); res = {}
        for name, c in (("rca_rs100", rca), ("rca_open", fe.cfg(rsrc=1e9)), ("jack_rs100", jack),
                        ("jack_open", fe.cfg(input="jack", rsrc=1e9))):
            log = fe.run(nl(c, "VSRC vs 0 DC 0", ".control\nop\nprint v(s1out)\n.endc"), f"s1_op_{name}")
            res[name] = dict(vout_mv=float(log.split("v(s1out) =")[1].split()[0]) * 1e3)
        S["offset"] = res

    if want("psrr"):
        # 7. supply rejection: 1 V AC on one rail, output in dB, at 100 Hz, 1 kHz, 20 kHz, 100 kHz, 500 kHz
        print("stage1: psrr"); res = {}
        for name, c in (("rca", rca), ("jack", jack)):
            for rail in ("VP", "VN"):
                tag = f"s1_psrr_{name}_{rail}"
                text = nl(c, "VSRC vs 0 DC 0", f".control\nac dec 20 10 1meg\nwrdata {tag}.txt v(s1out)\n.endc")
                v0 = c["vrail"] if rail == "VP" else -c["vrail"]
                text = text.replace(f"{rail} {rail.lower()} 0 {v0}", f"{rail} {rail.lower()} 0 DC {v0} AC 1")
                fe.run(text, tag)
                d = fe.wrdata(tag + ".txt"); f = d[:, 0]; g = 20 * np.log10(np.abs(d[:, 1] + 1j * d[:, 2]))
                res[f"{name}_{rail}"] = {str(int(fz)): float(np.interp(fz, f, g)) for fz in (100, 1e3, 2e4, 1e5, 5e5)}
        S["psrr_db"] = res

    json.dump(S, open(os.path.join(fe.OUT, "summary.json"), "w"), indent=1)
    print(json.dumps(S, indent=1))


# --------------------------------------------------------------------------------------------- shared checks
OUT_LIM = {"OPA161x": 16.4, "OPA164x": 16.65}   # output swing on +/-17 V (datasheets: 0.6 V and 0.35 V from the rails)
CM_LIM = {"OPA161x": 15.0, "OPA164x": 13.5}     # upper input common-mode limit (V+ - 2 V, V+ - 3.5 V); lower is wider


def db(x):
    return 20 * np.log10(np.abs(x))


def peak(f, g, sign=1):
    """Centre frequency, extreme gain (dB) and Q from the points 3 dB inside the extreme (sign -1 for a cut)."""
    y = sign * g
    k = int(np.argmax(y)); lvl = y[k] - 3.0
    i = k
    while i > 0 and y[i] > lvl:
        i -= 1
    j = k
    while j < len(y) - 1 and y[j] > lvl:
        j += 1
    if i == 0 or j == len(y) - 1:
        return float(f[k]), float(g[k]), None
    f1 = np.exp(np.interp(lvl, [y[i], y[i + 1]], np.log([f[i], f[i + 1]])))
    f2 = np.exp(np.interp(lvl, [y[j], y[j - 1]], np.log([f[j], f[j - 1]])))
    f0 = np.sqrt(f1 * f2)
    return float(f0), float(g[k]), float(f0 / (f2 - f1))


def ops_geq(c):
    return [("GSUM", c["op_sum"], "gp", "geq")] + [(f"GYR{i}", c["op_gyr"], f"gg{i}", f"go{i}") for i in range(10)]


def ops_peq(c):
    L = [("PSUM", c["op_sum"], None, "peq")]
    for i in range(3):
        b = f"pb{i}"
        L += [(f"{b}A1", c["op_svf"], f"{b}sp", f"{b}hp"), (f"{b}A2", c["op_svf"], None, f"{b}bp"),
              (f"{b}A3", c["op_svf"], None, f"{b}lp")]
    return L


def op_nodes(ops):
    return sorted({n for _, _, a, b in ops for n in (a, b) if n})


def headroom(f, v, ops, vin):
    """Peak output and input common-mode voltage of every op-amp for a sine of vin peak, 20 Hz-20 kHz, against its
    datasheet limits. Returns the worst op-amp and its margin (dB)."""
    band = (f >= 20) & (f <= 2e4)
    worst = None
    for name, model, inp, out in ops:
        items = [("output", np.abs(v[out][band]).max() * vin, OUT_LIM[model])]
        if inp:
            items.append(("input CM", np.abs(v[inp][band]).max() * vin, CM_LIM[model]))
        for kind, pk, lim in items:
            m = float(20 * np.log10(lim / pk))
            if worst is None or m < worst["margin_db"]:
                worst = dict(op=name, model=model, kind=kind, peak_v=float(pk), limit_v=lim, margin_db=m)
    return worst


def noise_case(nl, c, tag, node, **kw):
    an = f".control\nnoise v({node}) VSRC dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum\n.endc"
    fe.run(nl(c, "VSRC vs 0 DC 0 AC 1", an, **kw), tag)
    d = fe.wrdata(tag + ".txt"); f, n = d[:, 0], d[:, 1]
    return dict(a_uv=band_rms(f, n) * 1e6, unw_uv=band_rms(f, n, False) * 1e6,
                d1k_nv=float(np.interp(1e3, f, n)) * 1e9), (f, n)


def square_case(nl, c, tag, node, edge=20e-9, amp=1.0, **kw):
    """10 kHz square wave, 1 V peak, DC-coupled; first rising edge at t = 0. The EQs get 500 ns edges (Stage 1's
    output rises in 540 ns behind the RF filter); with 20 ns edges the gyrator run did not finish in 20 min."""
    step = min(edge / 10, 10e-9)
    method = run_tr(nl(c, f"VSRC vs 0 PULSE({-amp:.4g} {amp:.4g} 0 {edge:.3g} {edge:.3g} 50u 100u)",
                       f".control\ntran {step:.3g} 20u 0 {step:.3g}\nwrdata {tag}.txt v({node})\n.endc", **kw), tag, 120)
    d = fe.wrdata(tag + ".txt"); t, v = d[:, 0], d[:, 1]
    v0 = float(v[0]); vs = float(np.median(v[t > 15e-6]))
    y = (v - v0) / (vs - v0)
    i10 = int(np.argmax(y >= 0.1)); i90 = int(np.argmax(y >= 0.9))
    late = y[t > 5e-6]
    return dict(overshoot_pct=float((y.max() - 1) * 100), rise_10_90_ns=float((t[i90] - t[i10]) * 1e9),
                ripple_after_5us_pct=float((late.max() - late.min()) * 100), step_v=float(vs - v0),
                method=method, amp_vpk=amp), (t, y)


def offset_case(nl, c, tag, node):
    log = fe.run(nl(c, "VSRC vs 0 DC 0", f".control\nop\nprint v({node})\n.endc"), tag)
    return float(log.split(f"v({node}) =")[1].split()[0]) * 1e3


def psrr_case(nl, c, tag, node):
    res = {}
    for rail in ("VP", "VN"):
        t = f"{tag}_{rail}"
        text = nl(c, "VSRC vs 0 DC 0", f".control\nac dec 20 10 1meg\nwrdata {t}.txt v({node})\n.endc")
        v0 = c["vrail"] if rail == "VP" else -c["vrail"]
        text = text.replace(f"{rail} {rail.lower()} 0 {v0}", f"{rail} {rail.lower()} 0 DC {v0} AC 1")
        fe.run(text, t)
        d = fe.wrdata(t + ".txt"); f = d[:, 0]; g = db(d[:, 1] + 1j * d[:, 2])
        res[rail] = {str(int(fz)): float(np.interp(fz, f, g)) for fz in (100, 1e3, 2e4, 1e5, 5e5)}
    return res


def zin(f, v):
    """Input impedance at s2out from the 1 ohm source resistor."""
    z = np.abs(v["s2out"] / ((1 - v["s2out"]) / 1.0))
    band = (f >= 20) & (f <= 2e4)
    k = int(np.argmin(np.where(band, z, np.inf)))
    return dict(min_ohm=float(z[k]), at_hz=float(f[k]), z1k_ohm=float(np.interp(1e3, f, z)))


def load_summary(block):
    sp = os.path.join(ROOT_OUT, block, "summary.json")
    return json.load(open(sp)) if ONLY and os.path.exists(sp) else {}


def dump(S):
    json.dump(S, open(os.path.join(fe.OUT, "summary.json"), "w"), indent=1)


# --------------------------------------------------------------------------------------------- Stage 3: graphic EQ
GEQ_RS = (3000.0, 10e3, 47e3)    # input = feedback resistor of the boost/cut stage: not in the Spec, three candidates


def geq():
    """Stage 3, graphic EQ alone (Spec 4.4 cell values): HW-EQ-002/010/011/012/102, HW-GAIN-001, HW-FE-001/002,
    noise allowance 17 uV(A) at the EQ output (Spec 4.8)."""
    pd = use("geq"); S = load_summary("geq"); nl = nl_eq
    cg = lambda R, **kw: fe.cfg(mode="geq", geq_r=R, **kw)
    vin = VIN_RCA

    def band_curve(R, i, pos, tag, ppd=200, nodes=("eqo",)):
        p = [0.5] * 10; p[i] = pos
        f, v = ac_resp(nl, cg(R, geq_pos=p), tag, list(nodes), 10, 6e4, ppd)
        return f, v

    if want("range"):
        print("geq: range"); res = {}
        for R in (3000.0, 4700.0, 6800.0, 10e3, 15e3, 22e3, 33e3, 47e3, 68e3, 100e3):
            _, vb = band_curve(R, 5, 1.0, f"g_rng_{int(R)}_b", 60); _, vc = band_curve(R, 5, 0.0, f"g_rng_{int(R)}_c", 60)
            res[str(int(R))] = dict(boost_db=float(db(vb["eqo"]).max()), cut_db=float(db(vc["eqo"]).min()))
        S["range_1k_band"] = res; dump(S)

    if want("bands"):
        print("geq: bands"); res = {}
        fig, axs = plt.subplots(1, 3, figsize=(14, 4.4), sharey=True)
        for ax, R in zip(axs, GEQ_RS):
            r = {}
            for i, fn in enumerate(fe.GEQ_F):
                f, vb = band_curve(R, i, 1.0, f"g_b_{int(R)}_{i}"); _, vc = band_curve(R, i, 0.0, f"g_c_{int(R)}_{i}")
                gb, gc = db(vb["eqo"]), db(vc["eqo"])
                f0b, pb, qb = peak(f, gb, 1); f0c, pc, qc = peak(f, gc, -1)
                r[f"{fn:g}"] = dict(f0_boost=f0b, err_boost_pct=(f0b / fn - 1) * 100, gain_boost=pb, q_boost=qb,
                                    f0_cut=f0c, err_cut_pct=(f0c / fn - 1) * 100, gain_cut=pc, q_cut=qc)
                ax.semilogx(f, gb, color="tab:blue", lw=.8); ax.semilogx(f, gc, color="tab:red", lw=.8)
            ax.set_title(f"R_in = R_fb = {R/1e3:g} kΩ", fontsize=10); ax.set_xlim(10, 6e4); ax.set_xlabel("Frequency (Hz)")
            for y in (12, -12):
                ax.axhline(y, color="grey", ls=":", lw=.8)
            res[str(int(R))] = r
        axs[0].set_ylabel("Gain (dB)"); fig.suptitle("Graphic EQ alone: each band at full boost and full cut")
        save(fig, pd, "01_bands.png")
        S["bands"] = res; dump(S)

    if want("law"):
        print("geq: slider law"); res = {}
        fig, ax = plt.subplots()
        pos = [round(x, 2) for x in np.linspace(0, 1, 11)]
        for R in GEQ_RS:
            r = {}
            for p in pos:
                f, v = band_curve(R, 5, p, f"g_law_{int(R)}_{p}", 100)
                g = db(v["eqo"]); f0, pk, q = peak(f, g, 1 if p >= 0.5 else -1) if p != 0.5 else (1e3, float(np.interp(1e3, f, g)), None)
                r[str(p)] = dict(gain_db=pk, q=q)
            res[str(int(R))] = r
            ax.plot(pos, [r[str(p)]["gain_db"] for p in pos], "o-", label=f"{R/1e3:g} kΩ")
        ax.plot([0, 1], [-12, 12], "k:", lw=.8, label="linear in dB")
        ax.set_xlabel("Slider position (0 = full cut, 1 = full boost)"); ax.set_ylabel("1 kHz band gain (dB)")
        ax.set_title("Graphic EQ: slider law of the 1 kHz band"); ax.legend(fontsize=8)
        save(fig, pd, "02_slider_law.png")
        S["slider_law"] = res; dump(S)

    if want("flat"):
        print("geq: flat vs bypass"); res = {}
        fb, vb = ac_resp(nl, fe.cfg(mode="bypass"), "g_bypass", ["eqo"], 10, 1e7, 50)
        band = (fb >= 20) & (fb <= 2e4)
        for R in GEQ_RS:
            f, v = ac_resp(nl, cg(R), f"g_flat_{int(R)}", ["eqo"], 10, 1e7, 50)
            d = db(v["eqo"]) - db(vb["eqo"])
            g = db(v["eqo"]); g1k = float(np.interp(1e3, f, g))
            res[str(int(R))] = dict(max_dev_vs_bypass_db=float(np.abs(d[band]).max()), gain_1k_db=g1k,
                                    f3_hz=f3db(f, v["eqo"], g1k), peaking_above_20k_db=float(g[f > 2e4].max() - g1k))
        S["flat"] = res; dump(S)

    if want("combos"):
        print("geq: combinations and headroom"); res = {}
        nodes = ["eqo", "s2out"] + op_nodes(ops_geq(fe.cfg()))
        for R in GEQ_RS:
            cases = {"flat": [0.5] * 10, "one_band_1k_boost": [0.5] * 5 + [1.0] + [0.5] * 4,
                     "all_boost": [1.0] * 10, "all_cut": [0.0] * 10}
            for i in range(9):
                p = [0.5] * 10; p[i] = p[i + 1] = 1.0
                cases[f"pair_{fe.GEQ_F[i]:g}_{fe.GEQ_F[i+1]:g}"] = p
            r = {}
            for name, p in cases.items():
                f, v = ac_resp(nl, cg(R, geq_pos=p), f"g_hr_{int(R)}_{name}", nodes, 10, 3e4, 40)
                band = (f >= 20) & (f <= 2e4); g = db(v["eqo"][band])
                r[name] = dict(max_db=float(g.max()), min_db=float(g.min()),
                               eqo_vpk=float(np.abs(v["eqo"][band]).max() * vin), worst=headroom(f, v, ops_geq(cg(R)), vin))
            pairs = {k: x for k, x in r.items() if k.startswith("pair")}
            r["worst_pair"] = min(pairs, key=lambda k: pairs[k]["worst"]["margin_db"])
            res[str(int(R))] = r
        S["combos"] = res; dump(S)

    if want("track"):
        print("geq: L/R tracking"); res = {}
        grid = sorted({round(x, 2) for p in np.arange(0, 0.951, 0.05) for x in (p, p + 0.02, p + 0.05) if x <= 1.0})
        for R in GEQ_RS:
            curves = {}
            for p in grid:
                f, v = band_curve(R, 5, p, f"g_tr_{int(R)}_{p}", 40)
                curves[p] = db(v["eqo"])
            band = (f >= 20) & (f <= 2e4)
            r = {}
            for dlt in (0.02, 0.05):
                worst = (0, None)
                for p in grid:
                    q = round(p + dlt, 2)
                    if q in curves and p in curves:
                        m = float(np.abs(curves[q] - curves[p])[band].max())
                        if m > worst[0]:
                            worst = (m, p)
                r[str(dlt)] = dict(max_diff_db=worst[0], at_pos=worst[1])
            res[str(int(R))] = r
        S["tracking_1k_band"] = res; dump(S)

    if want("noise"):
        print("geq: noise"); res = {}
        fig, ax = plt.subplots()
        for R in GEQ_RS:
            for name, p in (("flat", [0.5] * 10), ("all_boost", [1.0] * 10)):
                r, (f, n) = noise_case(nl, cg(R, geq_pos=p), f"g_n_{int(R)}_{name}", "eqo")
                res[f"{int(R)}_{name}"] = r
                if name == "flat":
                    ax.loglog(f, n * 1e9, label=f"{R/1e3:g} kΩ, flat: {r['a_uv']:.2f} µV(A)")
        ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Noise density at the EQ output (nV/√Hz)")
        ax.set_title("Graphic EQ alone: output noise, input shorted, controls flat"); ax.legend(fontsize=8)
        save(fig, pd, "03_noise.png")
        S["noise"] = res; dump(S)

    if want("zin"):
        print("geq: input impedance"); res = {}
        for R in GEQ_RS:
            for name, p in (("flat", [0.5] * 10), ("all_boost", [1.0] * 10), ("all_cut", [0.0] * 10)):
                f, v = ac_resp(nl, cg(R, geq_pos=p), f"g_z_{int(R)}_{name}", ["s2out"], 10, 3e4, 40)
                res[f"{int(R)}_{name}"] = zin(f, v)
        S["zin"] = res; dump(S)

    if want("square"):
        print("geq: square"); res = {}
        fig, ax = plt.subplots()
        for R in GEQ_RS:
            for name, p in (("flat", [0.5] * 10), ("all_boost", [1.0] * 10)):
                # linear test: amplitude scaled so the output stays near 5 V peak (all boost: up to +36 dB)
                gmax = S["combos"][str(int(R))][name]["max_db"]
                amp = min(1.0, 5.0 / 10 ** (gmax / 20))
                r, (t, y) = square_case(nl, cg(R, geq_pos=p), f"g_sq_{int(R)}_{name}", "eqo", edge=500e-9, amp=amp)
                res[f"{int(R)}_{name}"] = r
                ax.plot(t * 1e6, y, lw=.9, label=f"{R/1e3:g} kΩ {name}")
        ax.set_xlim(0, 20); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Normalised output")
        ax.set_title("Graphic EQ alone: 10 kHz square wave, 500 ns edges"); ax.legend(fontsize=8)
        save(fig, pd, "04_square.png")
        S["square"] = res; dump(S)

    if want("offset"):
        print("geq: offset, psrr")
        S["offset_mv"] = {str(int(R)): offset_case(nl, cg(R), f"g_op_{int(R)}", "eqo") for R in GEQ_RS}
        S["psrr_db"] = {str(int(R)): psrr_case(nl, cg(R), f"g_ps_{int(R)}", "eqo") for R in GEQ_RS}
        dump(S)

    if want("thd"):
        print("geq: thd, imd")
        jobs = []
        for R in GEQ_RS:
            for f0 in (1e3, 2e4):
                jobs.append(("eq", f"g_thd_{int(R)}_flat_{int(f0)}", cg(R), f"VSRC vs 0 SIN(0 {vin} {f0})", "eqo", f0))
            jobs.append(("eq", f"g_thd_{int(R)}_boost1k_1000", cg(R, geq_pos=[0.5] * 5 + [1.0] + [0.5] * 4),
                         f"VSRC vs 0 SIN(0 {vin} 1000)", "eqo", 1e3))
        S["thd"] = pool_map(tran_fft, jobs)
        S["imd"] = pool_map(imd_one, [("eq", f"g_imd_{int(R)}", cg(R), vin, "eqo") for R in GEQ_RS])
        dump(S)
    print(json.dumps(S, indent=1)[:3000])


# --------------------------------------------------------------------------------------------- Stage 3: parametric EQ
def peq():
    """Stage 3, parametric EQ alone (topology Spec 4.5, values proposed in frontend.py): HW-PEQ-001/002/005,
    HW-EQ-002/102, HW-GAIN-001, HW-FE-001/002, noise allowance 17 uV(A) at the EQ output."""
    pd = use("peq"); S = load_summary("peq"); nl = nl_eq
    # 1 GOhm across each integrator capacitor (peq_rdc, like capacitor leakage): the integrators have no DC path
    # and the operating point failed or hung at many control settings; it changed a converging response by 0.0015 dB
    c0 = fe.cfg(mode="peq", peq_rdc=1e9); vin = VIN_RCA
    cp = lambda **kw: dict(c0, **kw)

    def setting(i=None, g=None, f=None, q=None, gall=0.5, fall=0.5, qall=0.5):
        G, F, Q = [gall] * 3, [fall] * 3, [qall] * 3
        if i is not None:
            if g is not None: G[i] = g
            if f is not None: F[i] = f
            if q is not None: Q[i] = q
        return cp(peq_gain=G, peq_f=F, peq_q=Q)

    if want("ranges"):
        print("peq: ranges"); res = {}
        fig, ax = plt.subplots()
        for i, (name, flo, fhi) in enumerate(fe.PEQ_BANDS):
            r = dict(required_hz=[flo, fhi])
            for fp in (0.0, 0.5, 1.0):
                for gp in (1.0, 0.0):
                    c = setting(i, g=gp, f=fp)
                    f, v = ac_resp(nl, c, f"p_rng_{name}_f{fp}_g{gp}", ["eqo"], 2, 1e5, 150)
                    g = db(v["eqo"]); f0, pk, q = peak(f, g, 1 if gp else -1)
                    r[f"f{fp:g}_{'boost' if gp else 'cut'}"] = dict(f0=f0, gain=pk, q=q, f0_calc=fe.peq_range(c, i)[1])
                    if fp != 0.5:
                        ax.semilogx(f, g, color=("tab:blue", "tab:orange", "tab:green")[i], lw=.8)
            res[name] = r
        ax.set_xlim(5, 1e5); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
        ax.set_title("Parametric EQ alone: each band at its frequency ends, full boost and cut (others flat)")
        save(fig, pd, "01_ranges.png")
        S["ranges"] = res; dump(S)

    if want("q"):
        print("peq: Q"); res = {}
        fig, ax = plt.subplots()
        for i, (name, _, _) in enumerate(fe.PEQ_BANDS):
            r = {}
            for qp in (0.0, 0.5, 1.0):
                c = setting(i, g=1.0, q=qp); b = f"pb{i}"
                f, v = ac_resp(nl, c, f"p_q_{name}_{qp}", ["eqo", f"{b}w", f"{b}bp"], 2, 1e5, 150)
                f0, pk, q = peak(f, db(v["eqo"]), 1)
                sf0, spk, sq = peak(f, db(v[f"{b}bp"] / v[f"{b}w"]), 1)
                r[str(qp)] = dict(curve_q=q, curve_gain=pk, curve_f0=f0, filter_q=sq, filter_peak_db=spk, filter_f0=sf0,
                                  q_calc=fe.peq_qval(c, i), f0_calc=fe.peq_range(c, i)[1])
                ax.semilogx(f, db(v["eqo"]), color=("tab:blue", "tab:orange", "tab:green")[i],
                            ls={0.0: "--", 0.5: ":", 1.0: "-"}[qp], lw=.8)
            res[name] = r
        ax.set_xlim(5, 1e5); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain (dB)")
        ax.set_title("Parametric EQ: full boost, mid frequency; Q pot min (dashed), middle (dotted), max (solid)", fontsize=10)
        save(fig, pd, "02_q.png")
        S["q"] = res; dump(S)

    if want("flat"):
        print("peq: flat"); res = {}
        fb, vb = ac_resp(nl, fe.cfg(mode="bypass"), "p_bypass", ["eqo"], 10, 1e7, 50)
        band = (fb >= 20) & (fb <= 2e4)
        for fp in (0.0, 0.5, 1.0):
            for qp in (0.0, 1.0):
                f, v = ac_resp(nl, setting(fall=fp, qall=qp), f"p_flat_f{fp}_q{qp}", ["eqo"], 10, 1e7, 50)
                d = db(v["eqo"]) - db(vb["eqo"])
                res[f"f{fp:g}_q{qp:g}"] = dict(max_dev_vs_bypass_db=float(np.abs(d[band]).max()),
                                               phase_1k_deg=float(np.degrees(np.angle(np.interp(1e3, f, v["eqo"].real)
                                                                                       + 1j * np.interp(1e3, f, v["eqo"].imag)))))
        f, v = ac_resp(nl, setting(), "p_flat_hf", ["eqo"], 10, 1e7, 50)
        g = db(v["eqo"]); g1k = float(np.interp(1e3, f, g))
        res["f3_hz"] = f3db(f, v["eqo"], g1k); res["peaking_above_20k_db"] = float(g[f > 2e4].max() - g1k)
        S["flat"] = res; dump(S)

    if want("combos"):
        print("peq: combinations and headroom"); res = {}
        nodes = ["eqo", "s2out"] + op_nodes(ops_peq(c0))
        cases = {"flat": setting()}
        for i, (name, _, _) in enumerate(fe.PEQ_BANDS):
            cases[f"{name}_boost_qmax"] = setting(i, g=1.0, q=1.0)
        for fp in (0.0, 0.5, 1.0):
            for qp in (0.0, 1.0):
                cases[f"all_boost_f{fp:g}_q{qp:g}"] = setting(gall=1.0, fall=fp, qall=qp)
                cases[f"all_cut_f{fp:g}_q{qp:g}"] = setting(gall=0.0, fall=fp, qall=qp)
        # low band at its top and mid band at its bottom: the two overlap (200-400 Hz)
        cases["low_top_mid_bottom_boost"] = cp(peq_gain=[1.0, 1.0, 0.5], peq_f=[1.0, 0.0, 0.5], peq_q=[0.5] * 3)
        for name, c in cases.items():
            f, v = ac_resp(nl, c, f"p_hr_{name}", nodes, 10, 3e4, 40)
            band = (f >= 20) & (f <= 2e4); g = db(v["eqo"][band])
            res[name] = dict(max_db=float(g.max()), min_db=float(g.min()),
                             eqo_vpk=float(np.abs(v["eqo"][band]).max() * vin), worst=headroom(f, v, ops_peq(c0), vin))
        S["combos"] = res; dump(S)

    if want("track"):
        print("peq: L/R tracking (mid band)"); res = {}
        grid = sorted({round(x, 2) for p in np.arange(0, 0.951, 0.05) for x in (p, p + 0.02, p + 0.05) if x <= 1.0})
        for ctl in ("gain", "freq", "q"):
            curves = {}; skipped = []
            for p in grid:
                c = setting(1, g=p) if ctl == "gain" else setting(1, g=1.0, f=p) if ctl == "freq" else setting(1, g=1.0, q=p)
                try:
                    f, v = ac_resp(nl, c, f"p_tr_{ctl}_{p}", ["eqo"], 10, 3e4, 40)
                except Exception:          # the model's operating point fails or hangs at a few positions
                    skipped.append(p); continue
                curves[p] = db(v["eqo"])
            band = (f >= 20) & (f <= 2e4); r = {"skipped_positions": skipped}
            for dlt in (0.02, 0.05):
                worst = (0, None)
                for p in grid:
                    q = round(p + dlt, 2)
                    if q in curves and p in curves:
                        m = float(np.abs(curves[q] - curves[p])[band].max())
                        if m > worst[0]:
                            worst = (m, p)
                r[str(dlt)] = dict(max_diff_db=worst[0], at_pos=worst[1])
            res[ctl] = r
        S["tracking_mid_band"] = res; dump(S)

    if want("noise"):
        print("peq: noise"); res = {}
        fig, ax = plt.subplots()
        for name, c in (("flat", setting()), ("mid_boost", setting(1, g=1.0)), ("all_boost", setting(gall=1.0)),
                        ("all_boost_qmax", setting(gall=1.0, qall=1.0))):
            r, (f, n) = noise_case(nl, c, f"p_n_{name}", "eqo")
            res[name] = r
            ax.loglog(f, n * 1e9, label=f"{name}: {r['a_uv']:.2f} µV(A)")
        ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Noise density at the EQ output (nV/√Hz)")
        ax.set_title("Parametric EQ alone: output noise, input shorted"); ax.legend(fontsize=8)
        save(fig, pd, "03_noise.png")
        S["noise"] = res; dump(S)

    if want("zin"):
        print("peq: input impedance"); res = {}
        for name, c in (("flat", setting()), ("all_boost", setting(gall=1.0)), ("all_cut", setting(gall=0.0)),
                        ("all_boost_qmax", setting(gall=1.0, qall=1.0)), ("all_cut_qmax", setting(gall=0.0, qall=1.0))):
            f, v = ac_resp(nl, c, f"p_z_{name}", ["s2out"], 10, 3e4, 40)
            res[name] = zin(f, v)
        S["zin"] = res; dump(S)

    if want("square"):
        print("peq: square"); res = {}
        fig, ax = plt.subplots()
        for name, c in (("flat", setting()), ("all_boost_qmax", setting(gall=1.0, qall=1.0))):
            gmax = S["combos"]["all_boost_f0.5_q1" if name != "flat" else "flat"]["max_db"]
            r, (t, y) = square_case(nl, c, f"p_sq_{name}", "eqo", edge=500e-9, amp=min(1.0, 5.0 / 10 ** (gmax / 20)))
            res[name] = r
            ax.plot(t * 1e6, y, lw=.9, label=name)
        ax.set_xlim(0, 20); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Normalised output")
        ax.set_title("Parametric EQ alone: 10 kHz square wave, 500 ns edges"); ax.legend(fontsize=8)
        save(fig, pd, "04_square.png")
        S["square"] = res; dump(S)

    if want("offset"):
        print("peq: offset, psrr, op-amp count")
        S["offset_mv"] = offset_case(nl, setting(), "p_op", "eqo")
        S["psrr_db"] = psrr_case(nl, setting(), "p_ps", "eqo")
        S["opamp_sections_stereo"] = 2 * sum(1 for l in fe.peq_lines(c0) if l.startswith("X"))
        dump(S)

    if want("thd"):
        print("peq: thd, imd")
        cm = setting(1, g=1.0); f0m = fe.peq_range(cm, 1)[1]
        jobs = [("eq", "p_thd_flat_1000", setting(), f"VSRC vs 0 SIN(0 {vin} 1000)", "eqo", 1e3),
                ("eq", "p_thd_flat_20000", setting(), f"VSRC vs 0 SIN(0 {vin} 20000)", "eqo", 2e4),
                ("eq", "p_thd_midboost_f0", cm, f"VSRC vs 0 SIN(0 {vin} {f0m:.6g})", "eqo", f0m)]
        S["thd"] = pool_map(tran_fft, jobs)
        S["imd"] = pool_map(imd_one, [("eq", "p_imd_flat", setting(), vin, "eqo")])
        dump(S)
    print(json.dumps(S, indent=1)[:3000])


# --------------------------------------------------------------------------------------------- Stage 2
PAD_Z = fe.BASE["pad_rs"] + 1 / (1 / fe.BASE["pad_rsh"] + 1 / fe.BASE["vol_pot"])   # pad + volume at maximum


def stage2():
    """Stage 2 alone (OPA1612 follower): HW-GAIN-002, HW-EQ-103, HW-FE-001/002, noise. Load: worst case of both EQs
    (from the Stage 3 runs, every candidate and setting) in parallel with the pad (bypass mode), plus 100 pF."""
    pd = use("stage2"); S = load_summary("stage2"); nl = nl_stage2
    zg = json.load(open(os.path.join(ROOT_OUT, "geq", "summary.json")))["zin"]
    zp = json.load(open(os.path.join(ROOT_OUT, "peq", "summary.json")))["zin"]
    g_min = min(v["min_ohm"] for v in zg.values()); p_min = min(v["min_ohm"] for v in zp.values())
    par = lambda *z: 1 / sum(1 / x for x in z)
    rl = par(PAD_Z, g_min, p_min)
    S["load"] = dict(pad_ohm=PAD_Z, geq_zin_min_ohm=g_min, peq_zin_min_ohm=p_min, worst_ohm=rl, c_pf=100,
                     per_mode_flat_1k_ohm={  # HW-EQ-103: the pad moves from Stage 2 (bypass) to the EQ output
                         "bypass": {R: par(PAD_Z, zg[f"{R}_flat"]["z1k_ohm"], zp["flat"]["z1k_ohm"])
                                    for R in ("3000", "10000", "47000")},
                         "eq_modes": {R: par(zg[f"{R}_flat"]["z1k_ohm"], zp["flat"]["z1k_ohm"])
                                      for R in ("3000", "10000", "47000")}})
    c = dict(fe.cfg(), s2_rl=rl, s2_cl=100e-12)
    vin = VIN_RCA
    S["load"]["iout_peak_ma"] = vin / rl * 1e3

    if want("response"):
        print("stage2: response")
        f, v = ac_resp(nl, c, "s2_ac", ["s2out"], 1, 1e8, 40)
        g = db(v["s2out"]); g1k = float(np.interp(1e3, f, g)); band = (f >= 20) & (f <= 2e4)
        S["response"] = dict(gain_1k_db=g1k, dev_20_20k_db=[float(g[band].min() - g1k), float(g[band].max() - g1k)],
                             f3_hz=f3db(f, v["s2out"], g1k), peaking_db=float(g.max() - g1k))
        fig, ax = plt.subplots(); ax.semilogx(f, g - g1k); ax.set_xlim(1, 1e8); ax.set_ylim(-12, 4)
        ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain relative to 1 kHz (dB)")
        ax.set_title(f"Stage 2 alone: response into {rl:.0f} Ω ∥ 100 pF"); save(fig, pd, "01_response.png")
        dump(S)

    if want("noise"):
        print("stage2: noise")
        S["noise"], (f, n) = noise_case(nl, dict(c), "s2_noise", "s2out")
        fig, ax = plt.subplots(); ax.loglog(f, n * 1e9); ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Output noise density (nV/√Hz)"); ax.set_title("Stage 2 alone: output noise, input shorted")
        save(fig, pd, "02_noise.png"); dump(S)

    if want("thd"):
        print("stage2: thd, imd")
        jobs = [("stage2", f"s2_thd_{int(f0)}", c, f"VSRC vs 0 SIN(0 {vin} {f0})", "s2out", f0) for f0 in (1e3, 2e4)]
        S["thd"] = pool_map(tran_fft, jobs)
        S["imd"] = pool_map(imd_one, [("stage2", "s2_imd", c, vin, "s2out")])
        dump(S)

    if want("transfer"):
        print("stage2: transfer")
        # 14 V peak: below the +/-15 V input common-mode limit (16.5 and 15.4 V stalled the model) and past the
        # output-current limit into the 303 ohm worst-case load
        tag = "s2_xfer"; amp = 14.0
        method = run_tr(nl(c, f"VSRC vs 0 SIN(0 {amp} 100)", f".control\ntran 5u 10m 0 5u\nwrdata {tag}.txt v(vs) v(s2out)\n.endc"), tag)
        d = fe.wrdata(tag + ".txt"); x, y = d[:, 1], d[:, 3]
        bad = np.abs(y - x) > np.maximum(0.01 * np.abs(x), 0.02)
        lo = float(x[bad & (x < 0)].max()) if np.any(bad & (x < 0)) else float(x.min())
        hi = float(x[bad & (x > 0)].min()) if np.any(bad & (x > 0)) else float(x.max())
        S["transfer"] = dict(in_lin_v=[lo, hi], out_min_v=float(y.min()), out_max_v=float(y.max()),
                             monotonic=bool(np.all(np.diff(x) * np.diff(y) >= -1e-4)),
                             margin_db=float(20 * np.log10(min(abs(lo), abs(hi)) / vin)), sweep_vpk=amp, method=method,
                             iout_max_ma=float(np.abs(y).max() / rl * 1e3))
        fig, ax = plt.subplots(); ax.plot(x, y); ax.set_xlabel("Input (V)"); ax.set_ylabel("Output (V)")
        ax.set_title("Stage 2 alone: transfer on ±17 V rails (100 Hz sine)"); save(fig, pd, "03_transfer.png")
        dump(S)

    if want("square"):
        print("stage2: square"); res = {}
        fig, ax = plt.subplots()
        for cl in (100e-12, 1e-9, 10e-9):
            r, (t, y) = square_case(nl, c, f"s2_sq_{int(cl*1e12)}p", "s2out", cl=cl)
            res[f"{int(cl*1e12)}pF"] = r
            ax.plot(t * 1e6, y, lw=.9, label=f"{cl*1e12:g} pF: {r['overshoot_pct']:.1f} %")
        ax.set_xlim(0, 2); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Normalised output")
        ax.set_title(f"Stage 2 alone: 10 kHz square-wave edge into {rl:.0f} Ω"); ax.legend(fontsize=8)
        save(fig, pd, "04_square.png")
        S["square"] = res; dump(S)

    if want("offset"):
        print("stage2: offset, psrr")
        S["offset_mv"] = offset_case(nl, c, "s2_op", "s2out")
        S["psrr_db"] = psrr_case(nl, c, "s2_ps", "s2out")
        dump(S)
    print(json.dumps(S, indent=1)[:3000])


STUDIES = {"stage1": stage1, "geq": geq, "peq": peq, "stage2": stage2}

if __name__ == "__main__":
    for n in (sys.argv[1:] or list(STUDIES)):
        STUDIES[n]()
