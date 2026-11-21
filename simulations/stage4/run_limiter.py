"""Stage 4 output current limiter (protection item #4, DEC-26): V-I limiter per half (stage4.py keys climit, cl_*,
vaslim). Design: the CR-24 design (round-3 recommendation, as run_stress.py), bias trimmed to 450 mA at 28 V, 25 C.
Writes out/limiter/summary.json and plots/limiter/.

Run: python run_limiter.py <study> ...
  loads  : no interference with real loads at the 1 % clipping point (4, 3.2 ohm, 4 ohm at +/-45 deg), on vs off
  short  : output shorted at the speaker terminal, 1 kHz drive at rated, clipping and hard-clip levels; 20 Hz too
  loop   : loop gain with the limiter fitted (inactive), against without
  thd    : THD at the rated points, on vs off
  short20  : output shorted, 20 Hz (rated, clipping, clipping with hot drivers; v1 and v2 + no-limiter reference),
             with V_GS, time above 90 W and energy per half-cycle per MOSFET (keys short20_v1/_v2)
  shortvgs : the 1 kHz short cases with V_GS recorded, v1 and v2 (keys short_vgs_v1/_v2)
  chk8     : re-check of the loads_v1 8 ohm (and loads_v2 4 ohm -45 deg) on/off difference (keys chk8_v1, chk_m45_v2)
  batch    : short20 + shortvgs + chk8 in one parallel pool
  limiter stability (stage4.py keys cl_rc, cl_ccb, cl_rcb, cl_rbs, cl_snc, cl_snr, cl_side, cl_inj; all off by default):
  screen   : quick screen of the candidates in SCREEN (v2): step / kick benches, limiter loop gain, 1 kHz short
             (key stab_screen)
  fixchk   : full check of the fixes named in CL_FIX (e.g. CL_FIX=ccb220p): shorts 1 kHz / 20 Hz, benches and limiter
             loop gain at 25 / 50 C, DC characteristic, amplifier loop gain, loads (FIXCHK_PARTS selects parts;
             key fixchk_<names>[_<parts>])
  fine20   : the 20 Hz short with a 200 ns maximum step for the fixes in CL_FIX (key fine20_<names>)
  led      : v1 + Ccb 220 pF with / without the optocoupler LED in the collector paths (key led_v1_ccb220p)
  diag     : diagnosis figures: limiter loop gain with / without Ccb, unfixed upper limit cycle (key stab_diag)
  biasfault: bias network faults (stage4 key bias_fault: open_ra, open_tl, open_bd, open_r1) against the intact bias,
             no speaker and 8 ohm, drivers at 25 and 50 C, no input, 80 ms from the operating point, recorded from
             t = 0 and analysed over the last 20 ms: MOSFET currents, V_DS, power, output, LED currents (diode current
             = limiter collector current minus the 1 kohm shunt current), V_GS, oscillation, time to LED > 2 mA
             (key biasfault; figure plots/limiter/biasfault.png)
Options via environment: CL_RA, CL_RB, CL_RV, CL_CB, VASLIM (override the limiter values).
"""
import json, os, re, subprocess, sys
for _k, _v in dict(R3_REC="t100_r2k2", R3_FB="1000,1000,52.3,3.3e-12", R3_R10="2200", R3_FILT="1").items():
    os.environ.setdefault(_k, _v)     # the CR-24 design
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stage4 as s
import run_round2 as r2
import run_round3 as r3
import run_studies as r1

s.OUT = os.path.join(s.HERE, "out", "limiter"); os.makedirs(s.OUT, exist_ok=True)
r3.s.OUT = s.OUT
PLOTS = os.path.join(s.HERE, "plots", "limiter"); os.makedirs(PLOTS, exist_ok=True)
SUMMARY = os.path.join(s.OUT, "summary.json")
summary = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}

LIM = dict(climit=True, cl_ra=float(os.environ.get("CL_RA", 3300)), cl_rb=float(os.environ.get("CL_RB", 1270)),
           cl_rv=float(os.environ.get("CL_RV", 76800)), cl_cb=float(os.environ.get("CL_CB", 1e-9)),
           vaslim=int(os.environ.get("VASLIM", 0)))
TAGSFX = os.environ.get("CL_TAG", "")
VIN_CLIP = 1.04        # buffer input amplitude for 1 % THD into 4 ohm (run_stress.py), output ~20 V peak
VIN_RATED = 0.655      # 12.6 V peak at the output (20 W / 4 ohm, 10 W / 8 ohm)
VIN_HARD = 3.0         # hard clipping (run_stress.py)
F45 = 1e3
L45 = 2.83 / (2 * np.pi * F45)          # 4 ohm at +45 deg at 1 kHz: 2.83 ohm + j2.83 ohm
C45 = 1 / (2 * np.pi * F45 * 2.83)      # 4 ohm at -45 deg

_c0 = {}
CAL = os.path.join(s.OUT, "cal.json")
def c0():
    """CR-24 design trimmed to 450 mA (trim cached in out/limiter/cal.json: the calibration takes minutes)."""
    if "c" not in _c0:
        if os.path.exists(CAL):
            trim = json.load(open(CAL))
            c = dict(s.cfg(**r3.REF)); c.update({**r3.CAND[r3.REC], **r3.fb_kw(r3.FB_REC), "infilt": r3.FILT_REC,
                                                  "rde": r3.R10_REC, "rth": 4.7})
            c.pop("label", None); c.update(trim)
        else:
            c = r3.rec(); json.dump({k: c[k] for k in ("r2", "rb")}, open(CAL, "w"))
        _c0["c"] = c
    return _c0["c"]


def tran(c, tag, src, f0, nskip=3, ncyc=3, step=None, gate=False, extra_vec="", opcheck=True, info=None, raw=False):
    """Transient with probes; returns dict of arrays over the last ncyc periods.
    gate: also record the MOSFET gates v(gn), v(gp) (V_GS with v(sn), v(sp)); extra_vec: more ngspice vectors;
    opcheck=False: keep the first attempt even if the operating point was not solved (artefact reproduction only);
    info: dict filled with the options used and the operating-point notes of the accepted attempt;
    raw=True: ngspice batch run streaming only the recorded vectors to a binary raw file (memory-mapped, full
    resolution) - for long runs in which the circuit oscillates and ngspice takes tens of millions of steps."""
    c = dict(c, clprobe=True)
    T = 1 / f0; tstop = (nskip + ncyc) * T
    step = step or T / 2000
    vec = "v(spk) v(outs) v(sn) v(sp) v(top) v(ovas) i(VDN) i(VDP)"
    if c["climit"]:
        vec += " i(VLN) i(VLP)"
    vec += " i(VVAS)"
    if gate:
        vec += " v(gn) v(gp)"
    if extra_vec:
        vec += " " + extra_vec
    if raw:     # outs, top and ovas are not needed by metrics(): left out to keep the raw file small
        vec = " ".join(v for v in vec.split() if v not in ("v(outs)", "v(top)", "v(ovas)"))
    for extra in ("", r2.RELAXED, r2.RELAXED + " method=gear"):
        if raw:
            an = f".options{extra or ' reltol=1e-4'}\n.save {vec}\n.tran {step} {tstop} {nskip*T} {step}"
        else:
            an = (f".options{extra or ' reltol=1e-4'}\n.control\ntran {step} {tstop} {nskip*T} {step}\n"
                  f"wrdata {tag}.txt {vec}\n.endc")
        try:
            log = run_raw(s.netlist(c, src, an), tag) if raw else s.run(s.netlist(c, src, an), tag)
            if info is not None:
                info.update(options=extra or "reltol=1e-4",
                            op_notes=[l.strip() for l in log.splitlines() if "stepping" in l or "Transient op" in l])
            if opcheck and "stepping failed" in log and "completed" not in log.split("stepping failed")[-1]:
                raise RuntimeError("operating point not solved")     # ngspice continues from a wrong state
            break
        except RuntimeError as e:
            if info is not None:     # why the attempt was rejected (the log of the accepted attempt replaces it)
                try:
                    lg = open(os.path.join(s.OUT, tag + ".log")).read().splitlines()
                except OSError:
                    lg = []
                info.setdefault("rejected", []).append(dict(options=extra or "reltol=1e-4", why=str(e)[:120], log=[
                    l.strip()[:160] for l in lg if re.search(r"(?i)error|singular|timestep too|convergence|stepping f",
                                                             l)][:6]))
            if "gear" in extra:
                raise
    if raw:
        return read_raw(tag + ".raw")
    d = s.wrdata(tag + ".txt", 0)
    os.remove(os.path.join(s.OUT, tag + ".txt"))      # tens of MB per run
    names = vec.replace("(", "_").replace(")", "").split()
    out = {"t": d[:, 0]}
    for k, n in enumerate(names):
        out[n] = d[:, 2 * k + 1]
    return out


def run_raw(text, tag):
    """As stage4.run, in plain batch mode writing the saved vectors to out/limiter/<tag>.raw as they are computed."""
    path = os.path.join(s.OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    with open(os.path.join(s.OUT, ".spiceinit"), "w") as f:
        f.write("set ngbehavior=psa\n")
    res = subprocess.run(["ngspice", "-b", "-r", tag + ".raw", path], capture_output=True, text=True, cwd=s.OUT,
                         timeout=6 * 3600)
    log = res.stdout + res.stderr
    with open(os.path.join(s.OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/limiter/{tag}.log")
    return log


F64 = ("t", "i_VDN", "i_VDP", "v_sn", "v_sp")     # kept in double precision (power, V_GS); the rest as float32


def read_raw(fname):
    """Binary ngspice raw file (real data) -> dict of arrays named as tran() names them; the file is deleted."""
    path = os.path.join(s.OUT, fname)
    with open(path, "rb") as f:
        names = []; nv = None
        while True:
            line = f.readline().decode("latin-1")
            if line.startswith("No. Variables:"):
                nv = int(line.split(":")[1])
            elif line.startswith("Variables:"):
                for _ in range(nv):
                    names.append(f.readline().decode("latin-1").split()[1])
            elif line.startswith("Binary:"):
                off = f.tell(); break
    npts = (os.path.getsize(path) - off) // (8 * nv)
    mm = np.memmap(path, dtype="<f8", mode="r", offset=off, shape=(npts, nv))
    out = {}
    for k, n in enumerate(names):
        n = n.lower()
        if n == "time":
            key = "t"
        elif n.endswith("#branch"):
            key = "i_" + n[:-7].upper()
        elif n.startswith("i("):
            key = "i_" + n[2:-1].upper()
        else:
            key = "v_" + (n[2:-1] if n.startswith("v(") else n)
        out[key] = np.array(mm[:, k], dtype=np.float64 if key in F64 else np.float32)
    del mm
    os.remove(path)
    return out


def metrics(d, c):
    t = d["t"]; vcc = c["vcc"]
    iu = np.abs(d["i_VDN"]); il = np.abs(d["i_VDP"])
    pu = iu * (vcc - d["v_sn"]); pl = il * (d["v_sp"] + vcc)
    w = np.gradient(t)
    m = dict(vout_pk=float(np.abs(d["v_spk"]).max()), iu_pk=float(iu.max()), il_pk=float(il.max()),
             pu_pk=float(pu.max()), pl_pk=float(pl.max()),
             pu_avg=float((pu * w).sum() / w.sum()), pl_avg=float((pl * w).sum() / w.sum()),
             ivas_max=float(np.abs(d["i_VVAS"]).max()), ivas_min=float(np.abs(d["i_VVAS"]).min()),
             vds_u_at_ipk=float(vcc - d["v_sn"][iu.argmax()]))
    if "i_VLN" in d:
        m.update(iln_pk=float(np.abs(d["i_VLN"]).max()), ilp_pk=float(np.abs(d["i_VLP"]).max()))
    if "v_gn" in d:      # gate-source voltages (IRFP240 / IRFP9240 absolute maximum +/-20 V)
        vu = d["v_gn"] - d["v_sn"]; vl = d["v_gp"] - d["v_sp"]
        m.update(vgs_u_max=float(vu.max()), vgs_u_min=float(vu.min()),
                 vgs_l_max=float(vl.max()), vgs_l_min=float(vl.min()))
    return m


def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, name)); plt.close(fig)


# ------------------------------------------------------------------------------------------- loads
LOADS = {
    "4ohm": dict(rl=4.0),
    "3.2ohm": dict(rl=3.2),
    "4ohm_p45": dict(rl=2.83, lser=L45),
    "4ohm_m45": dict(rl=2.83, cser=C45),
    "8ohm": dict(rl=8.0),
}


def study_loads():
    res = {}
    fig, axs = plt.subplots(len(LOADS), 1, figsize=(9, 2.3 * len(LOADS)), sharex=True)
    for ax, (name, ld) in zip(axs, LOADS.items()):
        row = {}
        for on in (False, True):
            c = dict(c0(), **ld, **(LIM if on else {}))
            tag = f"loads_{name}_{'on' if on else 'off'}{TAGSFX}"
            d = tran(c, tag, f"VIN vin 0 SIN(0 {VIN_CLIP} {F45})", F45, nskip=4, ncyc=2)
            row["on" if on else "off"] = metrics(d, c)
            row["wave_" + ("on" if on else "off")] = d
            ax.plot(d["t"] * 1e3, d["v_spk"], lw=.9, label=("limiter" if on else "no limiter"),
                    ls="-" if on else "--")
        don, doff = row.pop("wave_on"), row.pop("wave_off")
        vo = np.interp(doff["t"], don["t"], don["v_spk"])
        row["max_dv"] = float(np.abs(vo - doff["v_spk"]).max())
        res[name] = row
        ax.set_ylabel("V"); ax.set_title(f"{name}: max difference {row['max_dv']*1e3:.1f} mV, limiter collector "
                                         f"peak {max(row['on']['iln_pk'], row['on']['ilp_pk'])*1e3:.3f} mA",
                                         fontsize=9)
        ax.legend(fontsize=7)
        print(name, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in row["on"].items()}),
              "dv", round(row["max_dv"], 4), flush=True)
    axs[-1].set_xlabel("ms")
    save(fig, f"loads{TAGSFX}.png")
    summary["loads" + TAGSFX] = dict(limiter=LIM, res=res)


# ------------------------------------------------------------------------------------------- short
def study_short():
    res = {}
    cases = [("1k_rated", VIN_RATED, 1e3), ("1k_clip", VIN_CLIP, 1e3), ("1k_hard", VIN_HARD, 1e3),
             ("1k_clip_hot", VIN_CLIP, 1e3)]
    fig, axs = plt.subplots(2, 2, figsize=(11, 7))
    for ax, (name, vin, f0) in zip(axs.flat, cases):
        row = {}
        for on in ((False, True) if name == "1k_clip" else (True,)):
            c = dict(c0(), rl=0.01, buffer=None, **(LIM if on else {}), **(dict(tdrv=50.0) if name.endswith("hot") else {}))
            tag = f"short_{name}_{'on' if on else 'off'}{TAGSFX}"
            step = 1 / f0 / (2000 if f0 > 100 else 4000)
            d = tran(c, tag, f"VIN vin 0 SIN(0 {vin} {f0})", f0, nskip=2, ncyc=2, step=step)
            m = metrics(d, c); row["on" if on else "off"] = m
            ax.plot(d["t"] * 1e3, d["i_VDN"], lw=.8, label=f"upper {'(limiter)' if on else '(none)'}")
            ax.plot(d["t"] * 1e3, -d["i_VDP"], lw=.8, label=f"lower {'(limiter)' if on else '(none)'}")
            print(name, "on" if on else "off", json.dumps({k: round(v, 4) for k, v in m.items()}), flush=True)
        res[name] = row
        ax.set_title(f"Short circuit, {name}", fontsize=9); ax.set_ylabel("MOSFET current (A)"); ax.set_xlabel("ms")
        ax.legend(fontsize=7)
    save(fig, f"short{TAGSFX}.png")
    summary["short" + TAGSFX] = dict(limiter=LIM, res=res)


# ------------------------------------------------------------------------------------------- DC characteristic
def curve(c, tag, side="upper", vf=(-27.0, 27.0, 0.5)):
    """Limit current vs V_DS: amplifier driven into saturation (no servo, DC-coupled), output held at VF through
    50 mOhm; returns (V_DS, I) of the conducting MOSFET."""
    vin = 1.5 if side == "upper" else -1.5
    c = dict(c, coupling="dc", rl=0.05, vforce=0.0, clprobe=True, buffer=None)
    an = (f".control\ndc VF {vf[0]} {vf[1]} {vf[2]}\nwrdata {tag}.txt i(VDN) i(VDP) v(sn) v(sp)\n.endc")
    s.run(s.netlist(c, f"VIN vin 0 DC {vin}", an), tag)
    d = s.wrdata(tag + ".txt", 0)
    v = d[:, 0]
    if side == "upper":
        return c["vcc"] - d[:, 5], np.abs(d[:, 1])
    return d[:, 7] + c["vcc"], np.abs(d[:, 3])


# ------------------------------------------------------------------------------------------- loop gain
def study_loop():
    res = {}
    curves = []
    for on, kw in ((False, dict(ls="--")), (True, {})):
        for rl in (8.0, 4.0):
            c = dict(c0(), rl=rl, **(LIM if on else {}))
            f, mag, ph, m = r3.loop_full(c, f"loop_{'on' if on else 'off'}_{int(rl)}{TAGSFX}")
            res[f"{'on' if on else 'off'}_{int(rl)}"] = m
            curves.append((f"{'limiter' if on else 'no limiter'}, {rl:g} Ω", f, mag, ph, m, kw))
            print(on, rl, {k: (round(v, 3) if v is not None else None) for k, v in m.items()}, flush=True)
    r3.PLOTS = PLOTS
    r3.plot_loop(curves, "Loop gain with and without the current limiter", f"loop{TAGSFX}.png")
    summary["loop" + TAGSFX] = res


# ------------------------------------------------------------------------------------------- THD
def study_thd():
    jobs = []
    for on in (False, True):
        for cn, f0, vpk, rl in r2.CASES_FULL:
            jobs.append((f"thd_{'on' if on else 'off'}_{cn}{TAGSFX}", dict(c0(), rl=rl, **(LIM if on else {})),
                         f0, vpk))
    res = r3.pool_map(r2.thd_one, jobs, 8)
    for k in sorted(res):
        print(k, res[k], flush=True)
    summary["thd" + TAGSFX] = res


# ------------------------------------------------------------------------------------------- short circuit: 20 Hz,
# gate-source voltages, sustained dissipation (both limiter value sets in one process, cases run in parallel)
SETS = {"v1": dict(cl_rb=1100.0, cl_rv=82000.0), "v2": dict(cl_rb=1270.0, cl_rv=76800.0)}
P_THR = 90.0           # W: sustained-dissipation threshold per MOSFET
AVG_W = 20e-6          # s: averaging window for the "averaged power above P_THR" time


def lim_set(name):
    return dict(LIM, **SETS[name])


def reversals(x, h):
    """Direction reversals of x larger than h (hysteresis): a clean periodic waveform gives a few per period, an
    oscillation many."""
    n = 0; dr = 0; ext = x[0]
    for v in x:
        if dr == 0:
            if v - ext > h: dr, ext = 1, v
            elif ext - v > h: dr, ext = -1, v
        elif dr == 1:
            if v > ext: ext = v
            elif ext - v > h: dr, ext, n = -1, v, n + 1
        else:
            if v < ext: ext = v
            elif v - ext > h: dr, ext, n = 1, v, n + 1
    return n


def osc_check(d, f0):
    """Reversals per period (hysteresis 2 % of peak-to-peak) of the MOSFET currents, V_GS and the output, and the
    smallest time step ngspice took."""
    ncyc = (d["t"][-1] - d["t"][0]) * f0
    sig = {"i_VDN": d["i_VDN"], "i_VDP": d["i_VDP"], "v_spk": d["v_spk"], "i_VVAS": d["i_VVAS"]}
    if "v_gn" in d:
        sig.update(vgs_u=d["v_gn"] - d["v_sn"], vgs_l=d["v_gp"] - d["v_sp"])
    tt = d["t"]
    if len(tt) > 2_000_000:     # long raw runs: count on a uniform 100 ns resampling (the loop is pure Python)
        tu = np.arange(tt[0], tt[-1], 100e-9)
        sig = {k: np.interp(tu, tt, v) for k, v in sig.items()}
    r = {k: round(reversals(v, 0.02 * (v.max() - v.min() + 1e-12)) / ncyc, 2) for k, v in sig.items()}
    dt = np.diff(d["t"])
    # dominant component above 50 kHz of each MOSFET current (uniform resampling at 20 ns, or 100 ns for f0 < 100 Hz)
    du = 20e-9 if f0 >= 100 else 100e-9
    tu = np.arange(d["t"][0], d["t"][-1], du)
    hf = {}
    for k in ("i_VDN", "i_VDP"):
        y = np.interp(tu, d["t"], d[k]); Y = np.abs(np.fft.rfft((y - y.mean()) * np.hanning(len(y)))) * 4 / len(y)
        fr = np.fft.rfftfreq(len(y), du); sel = fr > 50e3
        i = np.argmax(Y[sel])
        hf[k] = dict(f=float(fr[sel][i]), amp=float(Y[sel][i]))
    return dict(rev_per_cycle=r, npts=int(len(d["t"])), dt_min=float(dt.min()), dt_max=float(dt.max()), hf=hf)


def sustain(d, c, f0, thr=P_THR):
    """Per MOSFET: longest continuous time above thr (segments cut by the record edges excluded, reported apart),
    total time above thr in any half-period window, energy in any half-period window (max) and per period (mean)."""
    t = d["t"]; T = 1 / f0; vcc = c["vcc"]; ncyc = (t[-1] - t[0]) * f0
    pw = dict(u=np.abs(d["i_VDN"]) * (vcc - d["v_sn"]), l=np.abs(d["i_VDP"]) * (d["v_sp"] + vcc))
    out = {}
    for nm, p in pw.items():
        E = np.concatenate([[0.0], np.cumsum(0.5 * (p[1:] + p[:-1]) * np.diff(t))])
        ab = p > thr
        # time above thr: interval fraction from the linear crossing
        frac = np.where(ab[1:] & ab[:-1], 1.0, 0.0)
        one = ab[1:] ^ ab[:-1]
        with np.errstate(divide="ignore", invalid="ignore"):
            x = (thr - p[:-1]) / (p[1:] - p[:-1])
        frac = np.where(one & ab[1:], 1 - x, frac); frac = np.where(one & ab[:-1], x, frac)
        H = np.concatenate([[0.0], np.cumsum(frac * np.diff(t))])
        ts = t[t <= t[-1] - T / 2]
        e_half = float((np.interp(ts + T / 2, t, E) - np.interp(ts, t, E)).max())
        h_half = float((np.interp(ts + T / 2, t, H) - np.interp(ts, t, H)).max())
        starts = [t[0]] if ab[0] else []; ends = []
        for i in np.flatnonzero(one):
            tc = t[i] + x[i] * (t[i + 1] - t[i])
            (starts if ab[i + 1] else ends).append(tc)
        if ab[-1]:
            ends.append(t[-1])
        segs = [(a, b) for a, b in zip(starts, ends)]
        full = [b - a for a, b in segs if a > t[0] and b < t[-1]]
        cut = [b - a for a, b in segs if not (a > t[0] and b < t[-1])]
        # the same on the power averaged over AVG_W (a ~0.6 MHz oscillation splits the raw record into us-long pieces)
        du = 20e-9 if f0 >= 100 else 100e-9
        tu = np.arange(t[0], t[-1], du); Eu = np.interp(tu, t, E); nw = int(round(AVG_W / du))
        pa = (Eu[nw:] - Eu[:-nw]) / AVG_W; ta = tu[nw // 2: nw // 2 + len(pa)]
        aa = pa > thr; ch = np.flatnonzero(aa[1:] ^ aa[:-1])
        st_ = ([ta[0]] if aa[0] else []) + [ta[i] for i in ch if aa[i + 1]]
        en_ = [ta[i] for i in ch if not aa[i + 1]] + ([ta[-1]] if aa[-1] else [])
        fa = [b - a for a, b in zip(st_, en_) if a > ta[0] and b < ta[-1]]
        out[nm] = dict(t90_cont_max=max(full) if full else 0.0, t90_cut_max=max(cut) if cut else 0.0,
                       segs_per_cycle=round(len(segs) / ncyc, 2), t90_total_half=h_half,
                       t90_avg_cont_max=max(fa) if fa else 0.0, pavg_max=float(pa.max()),
                       e_half_max=e_half, e_cycle=float((E[-1] - E[0]) / ncyc), p_thr=thr)
    return out


def _job(job):
    """Worker: one transient; returns metrics, sustained dissipation, oscillation check, run info and waveforms."""
    info = {}
    try:
        d = tran(job["c"], job["tag"], job["src"], job["f0"], nskip=job["nskip"], ncyc=job["ncyc"],
                 step=job["step"], gate=True, extra_vec=job.get("extra_vec", ""), opcheck=job.get("opcheck", True),
                 info=info, raw=job.get("raw", False))
    except Exception as e:      # noqa: BLE001 - reported, not hidden
        return job["key"], dict(error=str(e), info=info)
    r = dict(metrics=metrics(d, job["c"]), sustain=sustain(d, job["c"], job["f0"]), osc=osc_check(d, job["f0"]),
             info=info)
    if job.get("ovs"):
        r["ovs"] = half_overshoot(d, job["f0"])
    if job.get("ledm"):
        r["led"] = led_metrics(d, job["f0"])
    if not job.get("raw"):
        return job["key"], dict(r, wave=d, plot=plot_data(d, job["c"]))
    return job["key"], dict(r, plot=plot_data(d, job["c"]))    # full raw data stays in the worker


def plot_data(d, c, nb=20000):
    """MOSFET currents, powers and V_GS for the plots; long records reduced to a min/max envelope of nb bins."""
    vcc = c["vcc"]; t = d["t"]
    p = dict(iu=d["i_VDN"], il=-d["i_VDP"], pu=np.abs(d["i_VDN"]) * (vcc - d["v_sn"]),
             pl=np.abs(d["i_VDP"]) * (d["v_sp"] + vcc), vgsu=d["v_gn"] - d["v_sn"], vgsl=d["v_gp"] - d["v_sp"])
    if "i_VLN" in d:     # limiter collector (= optocoupler LED when fitted) currents
        p.update(ledu=np.abs(d["i_VLN"]), ledl=np.abs(d["i_VLP"]))
    if len(t) <= 4 * nb:
        return dict(t=t, **p)
    # bins of equal time (not equal point count: the step size varies by orders of magnitude)
    edges = np.searchsorted(t, np.linspace(t[0], t[-1], nb + 1))[:-1]
    edges = np.unique(edges)
    out = {"t": np.repeat(t[edges], 2)}
    for k, v in p.items():
        lo = np.minimum.reduceat(v, edges); hi = np.maximum.reduceat(v, edges)
        out[k] = np.column_stack([lo, hi]).ravel()
    return out


def short_job(setname, case, vin, f0, on, hot=False):
    c = dict(c0(), rl=0.01, buffer=None, **(lim_set(setname) if on else {}), **(dict(tdrv=50.0) if hot else {}))
    T = 1 / f0
    tag = f"sv_{case}_{'on_' + setname if on else 'off'}"
    # 20 Hz: binary raw output (the limiter can oscillate at ~0.6 MHz: tens of millions of internal steps)
    return dict(key=(setname if on else "off", case, "on" if on else "off"), tag=tag, c=c,
                src=f"VIN vin 0 SIN(0 {vin} {f0})", f0=f0, nskip=2, ncyc=2, step=T / (2000 if f0 > 100 else 4000),
                raw=f0 < 100)


CASES_1K = [("1k_rated", VIN_RATED, 1e3, False), ("1k_clip", VIN_CLIP, 1e3, False), ("1k_hard", VIN_HARD, 1e3, False),
            ("1k_clip_hot", VIN_CLIP, 1e3, True)]
CASES_20 = [("20_rated", VIN_RATED, 20.0, False), ("20_clip", VIN_CLIP, 20.0, False),
            ("20_clip_hot", VIN_CLIP, 20.0, True)]


def jobs_short(cases, off_case):
    jobs = [short_job(sn, n, v, f, True, hot) for sn in SETS for n, v, f, hot in cases]
    n, v, f, hot = next(x for x in cases if x[0] == off_case)
    return jobs + [short_job("v2", n, v, f, False, hot)]      # no limiter: one run serves both sets


def post_short(res, cases, off_case, prefix):
    for sn in SETS:
        rows = {}
        fig, axs = plt.subplots(len(cases) + 1, 3, figsize=(14, 2.6 * (len(cases) + 1)))
        allc = [(n, f, "on", (sn, n, "on")) for n, v, f, hot in cases] + \
               [(off_case, f, "off", ("off", off_case, "off")) for n, v, f, hot in cases if n == off_case]
        for ax, (n, f, st, key) in zip(axs, allc):
            r = res.get(key)
            if r is None:
                continue
            rows.setdefault(n, {})[st] = {k: v for k, v in r.items() if k not in ("wave", "plot")}
            if "error" in r:
                print(prefix, sn, n, st, "FAILED", r["error"], flush=True); continue
            d = r["plot"]; tm = (d["t"] - d["t"][0]) * 1e3
            lab = f"{n}, {'limiter ' + sn if st == 'on' else 'no limiter'}"
            ax[0].plot(tm, d["iu"], lw=.6, label="upper (IRFP240)"); ax[0].plot(tm, d["il"], lw=.6,
                                                                              label="lower (IRFP9240)")
            ax[0].set_ylabel("I_D (A)"); ax[0].set_title(lab, fontsize=9)
            ax[1].plot(tm, d["pu"], lw=.6, label="upper"); ax[1].plot(tm, d["pl"], lw=.6, label="lower")
            ax[1].axhline(P_THR, color="k", ls=":", lw=.8); ax[1].set_ylabel("P (W)")
            su = r["sustain"]
            ax[1].set_title(f">{P_THR:g} W longest {su['u']['t90_cont_max']*1e3:.2f} / {su['l']['t90_cont_max']*1e3:.2f} ms,"
                            f" E/half {su['u']['e_half_max']:.3g} / {su['l']['e_half_max']:.3g} J (upper / lower)",
                            fontsize=8)
            ax[2].plot(tm, d["vgsu"], lw=.6, label="V_GS upper"); ax[2].plot(tm, d["vgsl"], lw=.6, label="V_GS lower")
            ax[2].axhline(20, color="r", ls=":", lw=.8); ax[2].axhline(-20, color="r", ls=":", lw=.8)
            ax[2].set_ylabel("V_GS (V)")
            for a in ax:
                a.legend(fontsize=6); a.set_xlabel("ms (recorded window)"); a.grid(alpha=.3)
            m = r["metrics"]
            print(prefix, sn, n, st, json.dumps({k: round(v, 4) for k, v in m.items()}),
                  json.dumps({k: {kk: round(vv, 5) for kk, vv in v.items()} for k, v in su.items()}),
                  json.dumps(r["osc"]), r["info"].get("options"), flush=True)
        save(fig, f"{prefix}_{sn}.png")
        summary[f"{prefix}_{sn}"] = dict(limiter=lim_set(sn), p_thr=P_THR, res=rows)


def study_short20():
    """Task: output shorted, 20 Hz, rated and clipping drive, clipping with hot drivers; no-limiter reference."""
    res = r3.pool_map(_job, jobs_short(CASES_20, "20_clip"), 9)
    post_short(res, CASES_20, "20_clip", "short20")


def study_shortvgs():
    """The 1 kHz short-circuit cases of study_short with the gate voltages recorded, both value sets."""
    res = r3.pool_map(_job, jobs_short(CASES_1K, "1k_clip"), 9)
    post_short(res, CASES_1K, "1k_clip", "short_vgs")


# ------------------------------------------------------------------------------------------- re-check of load anomalies
def chk_jobs(setname, load, prefix):
    """Limiter on / off at the 1 % clipping point (as study_loads), plus the limiter-on run kept from the first attempt
    even when the operating point is not solved (opcheck=False, as the loads runs were made)."""
    jobs = []
    for st, on, opc in (("off", False, True), ("on", True, True), ("on_raw", True, False)):
        c = dict(c0(), **LOADS[load], **(lim_set(setname) if on else {}))
        jobs.append(dict(key=(prefix, st), tag=f"{prefix}_{st}", c=c, src=f"VIN vin 0 SIN(0 {VIN_CLIP} {F45})",
                         f0=F45, nskip=4, ncyc=2, step=None, extra_vec="v(vccf) v(veef) v(sv)", opcheck=opc))
    return jobs


def post_chk(res, prefix, setname, load):
    out = {}
    w = {k[1]: v.pop("wave", None) for k, v in res.items() if k[0] == prefix}
    for k, v in res.items():
        v.pop("plot", None)
    for st in w:
        out[st] = res[(prefix, st)]
    off = w["off"]
    fig, axs = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    tm = off["t"] * 1e3
    for st, d in w.items():
        if d is None:
            continue
        T = 1 / F45; t = d["t"]
        a = t < t[0] + T; b = (t >= t[0] + T)
        vb = np.interp(t[a] + T, t[b], d["v_spk"][b])
        out[st].update(
            vccf_start=float(d["v_vccf"][0]), vccf_end=float(d["v_vccf"][-1]), veef_start=float(d["v_veef"][0]),
            sv_start=float(d["v_sv"][0]), sv_end=float(d["v_sv"][-1]),
            cycle_to_cycle_dv=float(np.abs(vb - d["v_spk"][a]).max()),
            max_dv_vs_off=float(np.abs(np.interp(off["t"], t, d["v_spk"]) - off["v_spk"]).max()))
        axs[0].plot(d["t"] * 1e3, d["v_spk"], lw=.8, label=st)
        if st != "off":
            axs[1].plot(tm, np.interp(off["t"], t, d["v_spk"]) - off["v_spk"], lw=.8, label=f"{st} - off")
        axs[2].plot(d["t"] * 1e3, d["v_vccf"], lw=.8, label=f"{st} V(vccf)")
        print(prefix, st, json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in out[st].items()
                                      if k not in ("metrics", "sustain")}),
              json.dumps({k: round(v, 4) for k, v in out[st]["metrics"].items()}), flush=True)
    axs[0].set_ylabel("V(spk)"); axs[1].set_ylabel("difference (V)"); axs[2].set_ylabel("filtered rail (V)")
    axs[2].set_xlabel("ms")
    axs[0].set_title(f"{load}, limiter {setname}, 1 kHz at the clipping drive: on, off, on without the "
                     f"operating-point check", fontsize=9)
    for a in axs:
        a.legend(fontsize=7); a.grid(alpha=.3)
    save(fig, f"{prefix}.png")
    for st in out:
        out[st].pop("sustain", None)
    summary[prefix] = dict(limiter=lim_set(setname), load=load, vin=VIN_CLIP, res=out)


def study_chk8():
    """Task: the v1 8 ohm difference (loads_v1), and the v2 4 ohm -45 deg case with the same symptom."""
    jobs = chk_jobs("v1", "8ohm", "chk8_v1") + chk_jobs("v2", "4ohm_m45", "chk_m45_v2")
    res = r3.pool_map(_job, jobs, 6)
    post_chk(res, "chk8_v1", "v1", "8ohm")
    post_chk(res, "chk_m45_v2", "v2", "4ohm_m45")


def study_batch():
    """short20 + shortvgs + chk8 in one pool (all cases in parallel)."""
    j20 = jobs_short(CASES_20, "20_clip"); j1 = jobs_short(CASES_1K, "1k_clip")
    for j in j20: j["key"] = ("20",) + j["key"]
    for j in j1: j["key"] = ("1k",) + j["key"]
    jc = chk_jobs("v1", "8ohm", "chk8_v1") + chk_jobs("v2", "4ohm_m45", "chk_m45_v2")
    res = r3.pool_map(_job, j20 + j1 + jc, 10)
    post_short({k[1:]: v for k, v in res.items() if k[0] == "20"}, CASES_20, "20_clip", "short20")
    post_short({k[1:]: v for k, v in res.items() if k[0] == "1k"}, CASES_1K, "1k_clip", "short_vgs")
    rc = {k: v for k, v in res.items() if k[0] in ("chk8_v1", "chk_m45_v2")}
    post_chk(rc, "chk8_v1", "v1", "8ohm")
    post_chk(rc, "chk_m45_v2", "v2", "4ohm_m45")


# ------------------------------------------------------------------------------------------- limiter stability
# The limiter's own loop (limiter transistor -> injection node -> driver -> MOSFET -> source resistor -> Ra/Rb/Cb ->
# limiter base, plus the emitter on the output node) measured at its limiting point: output held at VF through
# 50 mOhm, amplifier driven into saturation with a DC input (as curve()). Every limiter path passes through the
# limiter collector, so the loop is broken there (cfg cl_inj). Both sides of that break are high impedance (collector,
# and the current-source / VAS node behind the diode), so Middlebrook's combined method is used: voltage injection
# Tv = -v(collector) / v(diode side), current injection Ti = -i(into collector) / i(into diode side),
# T = (Tv Ti - 1) / (Tv + Ti + 2). (A break in series with Ra is not valid: the output node moves with I_D and the
# loop opened there leaves an unstable inner path through the limiter emitter.)
def lim_loop(c, tag, side="upper", vforce=0.0, fmin=10.0, fmax=1e9):
    vin = 1.5 if side == "upper" else -1.5
    S = "N" if side == "upper" else "P"
    q = "qln" if side == "upper" else "qlp"
    rc = c.get("cl_rc") and c.get("cl_side", "both") in ("both", side)
    bn = q + "d" + ("l" if c.get("cl_led") else "") + ("r" if rc else "")
    res = {}
    for mode in ("v", "i"):
        cc = dict(c, coupling="dc", rl=0.05, vforce=vforce, clprobe=True, buffer=None, cl_inj=(side, mode))
        vec = f"v({q}c) v({bn})" if mode == "v" else f"i(VLX{S}) i(VL{S})"
        an = (f".control\nop\nprint i(VDN) i(VDP) i(VL{S}) v(sn) v(sp) v(outs)\nac dec 50 {fmin:g} {fmax:g}\n"
              f"wrdata {tag}_{mode}.txt {vec}\n.endc")
        log = s.run(s.netlist(cc, f"VIN vin 0 DC {vin}", an), f"{tag}_{mode}")
        res["op"] = {k: float(v) for k, v in re.findall(r"(\S+) = (\S+)", log)}
        f, (a, b) = r1.read_ac(f"{tag}_{mode}.txt", 2)
        os.remove(os.path.join(s.OUT, f"{tag}_{mode}.txt"))
        res[mode] = -a / b
    Tv, Ti = res["v"], res["i"]
    T = (Tv * Ti - 1) / (Tv + Ti + 2)
    op = res["op"]
    mag = 20 * np.log10(np.abs(T)); ph = np.degrees(np.unwrap(np.angle(T)))
    ph -= 360 * np.round(ph[0] / 360)          # low-frequency phase near 0 (negative feedback)
    m = dict(t_lf=float(mag[0]), ph_lf=float(ph[0]), i_d=abs(op.get("i(vdn)" if side == "upper" else "i(vdp)", np.nan)),
             i_col=abs(op.get(f"i(vl{S.lower()})", np.nan)),
             vds=float(c["vcc"] - op["v(sn)"]) if side == "upper" else float(op["v(sp)"] + c["vcc"]))
    cr = np.where(np.diff(np.sign(mag)) < 0)[0]
    if len(cr):
        i = cr[-1]; fu = float(np.exp(np.interp(0, [mag[i + 1], mag[i]], [np.log(f[i + 1]), np.log(f[i])])))
        m.update(fu=fu, pm=float(180 + np.interp(np.log(fu), np.log(f), ph)))
        j = np.where((f > fu) & (ph < -180))[0]
        m["gm"] = float(-np.interp(f[j[0]], f, mag)) if len(j) else None
    else:
        m.update(fu=None, pm=None, gm=None)
    k = np.where(ph < -180)[0]
    m["f180"] = float(f[k[0]]) if len(k) else None
    m["n_cross"] = int(len(cr) + len(np.where(np.diff(np.sign(mag)) > 0)[0]))
    return f, mag, ph, m


# Large-signal test benches at the limiting point (output shorted with 10 mOhm, DC-coupled, DC or step drive):
# "step": input stepped in 1 us from 0 to +/-VIN_CLIP (the amplifier slams into the limit, as when a short appears
# under drive); "kick": DC drive into the limit, then a 1 us, 20 mA current pulse into the injection node at 100 us.
# Either leaves the uncompensated limiter in a sustained ~0.6-2 MHz oscillation (a limit cycle that coexists with a
# stable equilibrium: a 5 mA kick decays). Metric: MOSFET current peak-to-peak over the last 50 us (0 = settled).
OPT_BENCH = ".options reltol=1e-4 abstol=1e-10 chgtol=1e-14 itl4=1000 method=gear"


def bench_job(job):
    side, kind, c, tag = job["side"], job["kind"], job["c"], job["tag"]
    sg = 1 if side == "upper" else -1
    node = "top" if side == "upper" else "ovas"
    tstop = 200e-6
    if kind == "step":
        src, k = f"VIN vin 0 PULSE(0 {sg * VIN_CLIP} 10u 1u 1u 1 2)", ""
    else:
        src, k = f"VIN vin 0 DC {sg * 1.5}", f"IKICK 0 {node} PULSE(0 {sg * 20e-3} 100u 50n 50n 1u 1)\n"
    c = dict(c, rl=0.01, clprobe=True, buffer=None, coupling="dc")
    an = f"{k}{OPT_BENCH}\n.control\ntran 5n {tstop} 0 5n\nwrdata {tag}.txt i(VDN) i(VDP)\n.endc"
    try:
        s.run(s.netlist(c, src, an), tag)
    except RuntimeError as e:
        return job["key"], dict(error=str(e))
    d = s.wrdata(tag + ".txt", 0); os.remove(os.path.join(s.OUT, tag + ".txt"))
    t = d[:, 0]; i = np.abs(d[:, 1] if side == "upper" else d[:, 3])
    w = t > tstop - 50e-6
    t0 = 10e-6 if kind == "step" else 100e-6
    a = (t > t0) & (t < t0 + 40e-6)
    return job["key"], dict(pp_end=float(np.ptp(i[w])), i_end=float(i[w].mean()), pk=float(i[a].max()),
                            overshoot=float(i[a].max() - i[w].mean()))


def lim_loop_job(job):
    try:
        f, mag, ph, m = lim_loop(job["c"], job["tag"], job["side"], job.get("vforce", 0.0))
    except Exception as e:      # noqa: BLE001 - reported
        return job["key"], dict(error=str(e))
    return job["key"], dict(m, curve=(f, mag, ph))


def any_job(job):
    return job["fn"](job)


SCREEN = {
    "base": {},
    "cb2n2": dict(cl_cb=2.2e-9), "cb4n7": dict(cl_cb=4.7e-9), "cb10n": dict(cl_cb=10e-9),
    "rc100": dict(cl_rc=100.0), "rc220": dict(cl_rc=220.0), "rc470": dict(cl_rc=470.0), "rc1k": dict(cl_rc=1000.0),
    "ccb100p": dict(cl_ccb=100e-12), "ccb220p": dict(cl_ccb=220e-12), "ccb470p": dict(cl_ccb=470e-12),
    "sn470p": dict(cl_snc=470e-12), "sn1n": dict(cl_snc=1e-9), "sn2n2": dict(cl_snc=2.2e-9), "sn4n7": dict(cl_snc=4.7e-9),
    "rbs1k": dict(cl_rbs=1000.0),
}


def screen_jobs(cands, sets=("v2",), short=True):
    jobs = []
    for sn in sets:
        for name, kw in cands.items():
            c = dict(c0(), **{**lim_set(sn), **kw})
            for side in ("upper", "lower"):
                for kind in ("step", "kick"):
                    jobs.append(dict(fn=bench_job, key=(sn, name, kind, side), side=side, kind=kind, c=c,
                                     tag=f"scr_{sn}_{name}_{kind}_{side}"))
                jobs.append(dict(fn=lim_loop_job, key=(sn, name, "loop", side), side=side, c=c,
                                 tag=f"scl_{sn}_{name}_{side}"))
            if short:
                jobs.append(dict(fn=_job, key=(sn, name, "short1k", ""), tag=f"scs_{sn}_{name}",
                                 c=dict(c, rl=0.01, buffer=None), src=f"VIN vin 0 SIN(0 {VIN_CLIP} 1000.0)", f0=1e3,
                                 nskip=2, ncyc=2, step=1e-3 / 2000))
    return jobs


def _short_row(r):
    """Compact 1 kHz short result: peaks, HF component, reversals per cycle (clean ~ 1-2; oscillating: hundreds)."""
    if "error" in r:
        return dict(error=r["error"])
    m, o = r["metrics"], r["osc"]
    return dict(iu_pk=m["iu_pk"], il_pk=m["il_pk"], pu_avg=m["pu_avg"], pl_avg=m["pl_avg"],
                rev_u=o["rev_per_cycle"]["i_VDN"], rev_l=o["rev_per_cycle"]["i_VDP"],
                hf_u=o["hf"]["i_VDN"], hf_l=o["hf"]["i_VDP"], options=r["info"].get("options"))


def study_screen():
    """Quick screen of the stability candidates (v2): step / kick benches, local loop gain, 1 kHz short (clipping)."""
    res = pool_run(screen_jobs(SCREEN), 10)
    out = {}
    for (sn, name, kind, side), r in sorted(res.items()):
        row = out.setdefault(name, {})
        if kind == "short1k":
            row["short1k"] = _short_row(r)
        elif kind == "loop":
            row[f"loop_{side}"] = {k: v for k, v in r.items() if k != "curve"}
        else:
            row[f"{kind}_{side}"] = r
    for name, row in out.items():
        print(name, json.dumps(row, default=lambda x: round(x, 4) if isinstance(x, float) else x), flush=True)
    summary["stab_screen"] = dict(limiter=lim_set("v2"), cands=SCREEN, res=out)


def pool_run(jobs, n):
    from multiprocessing import Pool
    with Pool(min(n, len(jobs))) as p:
        out = {}
        for k, v in p.imap_unordered(any_job, jobs):
            out[k] = v
            print("done", k, flush=True) if os.environ.get("VERBOSE") else None
        return out


def half_overshoot(d, f0):
    """Per MOSFET, for each half-cycle in which it limits: first peak (first 20 % of the interval where the current is
    above half its maximum) against the settled limited current (median of the middle 50 %); worst half-cycle."""
    t = d["t"]; out = {}
    for nm, k in (("u", "i_VDN"), ("l", "i_VDP")):
        i = np.abs(d[k]); on = i > 0.5 * i.max()
        ch = np.flatnonzero(on[1:] ^ on[:-1])
        st = ([0] if on[0] else []) + [j + 1 for j in ch if on[j + 1]]
        en = [j for j in ch if not on[j + 1]] + ([len(t) - 1] if on[-1] else [])
        rows = []
        for a, b in zip(st, en):
            if b <= a or t[b] - t[a] < 0.2 / f0 or a == 0 or b == len(t) - 1:
                continue        # glitches and intervals cut by the record edges
            ta, tb = t[a], t[b]; L_ = tb - ta
            w1 = (t >= ta) & (t < ta + 0.2 * L_); w2 = (t >= ta + 0.25 * L_) & (t < ta + 0.75 * L_)
            pk = float(i[w1].max()); se = float(np.median(i[w2]))
            rows.append((pk - se, pk, se))
        if rows:
            ov, pk, se = max(rows)
            out[nm] = dict(first_pk=pk, settled=se, overshoot=ov, n_half=len(rows))
        else:
            out[nm] = None
    return out


# ------------------------------------------------------------------------------------------- full check of a fix
FIXES = dict(SCREEN)      # candidate name -> extra cfg keys (screen candidates and combinations added below)


def fix_names():
    return [x for x in os.environ.get("CL_FIX", "").split(",") if x]


def fixchk_short_jobs(names, sets=("v1", "v2")):
    """(i) 1 kHz short (rated, clipping) and 20 Hz short (clipping, clipping with 50 C drivers) with each fix."""
    jobs = []
    for nm in names:
        for sn in sets:
            for case, vin, f0, hot in (("1k_rated", VIN_RATED, 1e3, False), ("1k_clip", VIN_CLIP, 1e3, False),
                                       ("20_clip", VIN_CLIP, 20.0, False), ("20_clip_hot", VIN_CLIP, 20.0, True)):
                c = dict(c0(), rl=0.01, buffer=None, **{**lim_set(sn), **FIXES[nm]}, **(dict(tdrv=50.0) if hot else {}))
                jobs.append(dict(fn=_job, key=("short", nm, sn, case), tag=f"fx_{nm}_{sn}_{case}", c=c,
                                 src=f"VIN vin 0 SIN(0 {vin} {f0})", f0=f0, nskip=2, ncyc=2,
                                 step=1 / f0 / (2000 if f0 > 100 else 4000), raw=f0 < 100, ovs=True))
    return jobs


def fixchk_bench_jobs(names, sets=("v1", "v2")):
    jobs = []
    for nm in ["base"] + [n for n in names if n != "base"]:
        for sn in sets:
            for tdrv in (25.0, 50.0):
                c = dict(c0(), **{**lim_set(sn), **FIXES[nm]}, tdrv=tdrv)
                for side in ("upper", "lower"):
                    for kind in ("step", "kick"):
                        jobs.append(dict(fn=bench_job, key=("bench", nm, sn, f"{kind}_{side}_{int(tdrv)}"), side=side,
                                         kind=kind, c=c, tag=f"fb_{nm}_{sn}_{kind}_{side}_{int(tdrv)}"))
                    for vf in ((14.0, 0.0, -14.0) if side == "upper" else (-14.0, 0.0, 14.0)):
                        jobs.append(dict(fn=lim_loop_job, key=("lloop", nm, sn, f"{side}_{int(tdrv)}_{int(vf)}"),
                                         side=side, c=c, vforce=vf, tag=f"fl_{nm}_{sn}_{side}_{int(tdrv)}_{int(vf)}"))
    return jobs


def curve_job(job):
    try:
        v, i = curve(job["c"], job["tag"], job["side"])
    except Exception as e:      # noqa: BLE001
        return job["key"], dict(error=str(e))
    os.remove(os.path.join(s.OUT, job["tag"] + ".txt"))
    return job["key"], dict(vds=v, i=i)


def fixchk_curve_jobs(names, sets=("v1", "v2")):
    """(ii) DC limit characteristic (curve(): current vs V_DS), limiter transistors and drivers at 25 and 50 C."""
    jobs = []
    for nm in ["base"] + [n for n in names if n != "base"]:
        for sn in sets:
            for tdrv in (25.0, 50.0):
                for side in ("upper", "lower"):
                    c = dict(c0(), **{**lim_set(sn), **FIXES[nm]}, tdrv=tdrv)
                    jobs.append(dict(fn=curve_job, key=("curve", nm, sn, f"{side}_{int(tdrv)}"), side=side, c=c,
                                     tag=f"fc_{nm}_{sn}_{side}_{int(tdrv)}"))
    return jobs


def loopfull_job(job):
    try:
        f, mag, ph, m = r3.loop_full(job["c"], job["tag"])
    except Exception as e:      # noqa: BLE001
        return job["key"], dict(error=str(e))
    return job["key"], dict(m=m, curve=(f, mag, ph))


def fixchk_loop_jobs(names, sets=("v1", "v2")):
    """(iii) amplifier loop gain, limiter fitted but inactive, 8 and 4 ohm: no limiter, limiter, limiter + fix."""
    jobs = []
    for rl in (8.0, 4.0):
        jobs.append(dict(fn=loopfull_job, key=("loop", "off", "-", int(rl)), c=dict(c0(), rl=rl),
                         tag=f"fg_off_{int(rl)}"))
        for nm in ["base"] + [n for n in names if n != "base"]:
            for sn in sets:
                jobs.append(dict(fn=loopfull_job, key=("loop", nm, sn, int(rl)),
                                 c=dict(c0(), rl=rl, **{**lim_set(sn), **FIXES[nm]}), tag=f"fg_{nm}_{sn}_{int(rl)}"))
    return jobs


def fixchk_load_jobs(names, sets=("v1", "v2")):
    """(iv) real loads at the 1 % clipping point: no limiter against limiter + fix (operating point checked)."""
    jobs = []
    # the LOADS cases at 1 kHz, plus 8 and 4 ohm at 20 kHz (a collector-base capacitor couples the driver-base slew
    # into the limiter base while the blocking diode conducts)
    cases = [(ld, LOADS[ld], F45) for ld in LOADS] + [("8ohm_20k", dict(rl=8.0), 2e4), ("4ohm_20k", dict(rl=4.0), 2e4)]
    for ld, kw, f0 in cases:
        # series-capacitor load: 1 MOhm DC leak across the capacitor (2.83 ohm at 1 kHz), without which the operating
        # point of the limiter netlist is not solved (gmin and source stepping fail; also the unmodified limiter)
        src = f"VIN vin 0 SIN(0 {VIN_CLIP} {f0})" + ("\nRCDC zl 0 1Meg" if kw.get("cser") else "")
        jobs.append(dict(fn=_job, key=("load", "off", "-", ld), tag=f"fd_off_{ld}", c=dict(c0(), **kw),
                         src=src, f0=f0, nskip=4, ncyc=2, step=None))
        for nm in names:
            for sn in sets:
                jobs.append(dict(fn=_job, key=("load", nm, sn, ld), tag=f"fd_{nm}_{sn}_{ld}",
                                 c=dict(c0(), **kw, **{**lim_set(sn), **FIXES[nm]}),
                                 src=src, f0=f0, nskip=4, ncyc=2, step=None))
    return jobs


def post_fixchk(res, names, prefix):
    out = {}
    # (i) shorts
    for (kind, nm, sn, case), r in res.items():
        if kind != "short":
            continue
        row = {k: v for k, v in r.items() if k not in ("wave", "plot")}
        out.setdefault(nm, {}).setdefault(sn, {}).setdefault("short", {})[case] = row
    # benches and local loop gain
    for (kind, nm, sn, case), r in res.items():
        if kind == "bench":
            out.setdefault(nm, {}).setdefault(sn, {}).setdefault("bench", {})[case] = r
        elif kind == "lloop":
            out.setdefault(nm, {}).setdefault(sn, {}).setdefault("lim_loop", {})[case] = \
                {k: v for k, v in r.items() if k != "curve"}
    # (ii) DC characteristic: change against the unmodified limiter at V_DS = 14, 28, 42 V
    for (kind, nm, sn, case), r in res.items():
        if kind != "curve" or "error" in r:
            if kind == "curve":
                out.setdefault(nm, {}).setdefault(sn, {}).setdefault("curve", {})[case] = r
            continue
        b = res.get(("curve", "base", sn, case))
        row = {}
        for vds in (14.0, 28.0, 42.0):
            o = np.argsort(r["vds"]); ob = np.argsort(b["vds"])
            ix = float(np.interp(vds, r["vds"][o], r["i"][o])); ib = float(np.interp(vds, b["vds"][ob], b["i"][ob]))
            row[f"i_{int(vds)}"] = ix; row[f"di_{int(vds)}"] = ix - ib
        out.setdefault(nm, {}).setdefault(sn, {}).setdefault("curve", {})[case] = row
    # (iii) loop gain
    for (kind, nm, sn, rl), r in res.items():
        if kind == "loop":
            out.setdefault(nm, {}).setdefault(sn, {}).setdefault("loop", {})[str(rl)] = r.get("m", r)
    # (iv) loads: max output difference against no limiter
    for (kind, nm, sn, ld), r in res.items():
        if kind != "load" or nm == "off":
            continue
        off = res[("load", "off", "-", ld)]
        row = dict(info_on=r.get("info"), info_off=off.get("info"))
        if "error" in r or "error" in off:
            row["error"] = r.get("error") or off.get("error")
        else:
            don, doff = r["wave"], off["wave"]
            dv = np.interp(doff["t"], don["t"], don["v_spk"]) - doff["v_spk"]
            # the first recorded samples carry a start-of-window interpolation artefact: also give the difference
            # without the first and last 1 % of a period
            T_ = 1 / [f for c_, k_, f, v_ in led_load_cases() if c_ == case][0]
            inner = (doff["t"] > doff["t"][0] + 0.01 * T_) & (doff["t"] < doff["t"][-1] - 0.01 * T_)
            row.update(max_dv=float(np.abs(dv).max()), max_dv_inner=float(np.abs(dv[inner]).max()),
                       vout_pk_on=r["metrics"]["vout_pk"], vout_pk_off=off["metrics"]["vout_pk"],
                       iln_pk=r["metrics"].get("iln_pk"), ilp_pk=r["metrics"].get("ilp_pk"),
                       rev_on=r["osc"]["rev_per_cycle"], hf_on=r["osc"]["hf"])
        out.setdefault(nm, {}).setdefault(sn, {}).setdefault("loads", {})[ld] = row
    summary[prefix] = dict(fixes={n: FIXES[n] for n in set(names) | {"base"}}, limiter_sets=SETS, res=out)
    return out


def study_fixchk():
    """Full check of the fixes named in CL_FIX (comma-separated FIXES keys): shorts (i), DC characteristic (ii), loop
    gain (iii), loads (iv), plus the step / kick benches and the local loop gain at 25 and 50 C. Key fixchk_<names>."""
    names = fix_names()
    parts = os.environ.get("FIXCHK_PARTS", "short,bench,curve,loop,load").split(",")
    jobs = []
    for p_, fn in (("short", fixchk_short_jobs), ("bench", fixchk_bench_jobs), ("curve", fixchk_curve_jobs),
                   ("loop", fixchk_loop_jobs), ("load", fixchk_load_jobs)):
        if p_ in parts:
            jobs += fn(names)
    # the long 20 Hz runs first, so they are not left to the end of the pool
    jobs.sort(key=lambda j: 0 if j.get("raw") else 1)
    res = pool_run(jobs, int(os.environ.get("NPROC", 10)))
    key = "fixchk_" + "_".join(names) + ("" if parts == ["short", "bench", "curve", "loop", "load"] else
                                         "_" + "_".join(parts))
    post_fixchk(res, names, key)
    plot_fixchk(res, names, key)


def plot_fixchk(res, names, key):
    # short-circuit waveforms (MOSFET currents) for each fix and set
    for nm in names:
        rows = [(sn, case) for sn in ("v1", "v2") for case in ("1k_clip", "20_clip_hot") if ("short", nm, sn, case) in res]
        if not rows:
            continue
        fig, axs = plt.subplots(len(rows), 1, figsize=(11, 2.4 * len(rows)))
        for ax, (sn, case) in zip(np.atleast_1d(axs), rows):
            r = res[("short", nm, sn, case)]
            if "error" in r:
                ax.set_title(f"{sn} {case}: FAILED"); continue
            d = r["plot"]; tm = (d["t"] - d["t"][0]) * 1e3
            ax.plot(tm, d["iu"], lw=.6, label="upper I_D"); ax.plot(tm, d["il"], lw=.6, label="lower I_D")
            o = r["osc"]["rev_per_cycle"]
            ax.set_title(f"fix {nm}, limiter {sn}, short {case}: reversals/cycle upper {o['i_VDN']}, lower {o['i_VDP']}",
                         fontsize=9)
            ax.set_ylabel("A"); ax.legend(fontsize=7); ax.grid(alpha=.3)
        np.atleast_1d(axs)[-1].set_xlabel("ms (recorded window)")
        save(fig, f"{key}_short_{nm}.png")
    # DC characteristic
    if not any(k[0] == "curve" for k in res):
        _plot_loopgain(res, key)
        return
    fig, axs = plt.subplots(2, 2, figsize=(11, 7))
    for ax, (sn, side) in zip(axs.flat, [(a, b) for a in ("v1", "v2") for b in ("upper", "lower")]):
        for nm in ["base"] + names:
            for tdrv, ls in ((25, "-"), (50, "--")):
                r = res.get(("curve", nm, sn, f"{side}_{tdrv}"))
                if r is None or "error" in r:
                    continue
                o = np.argsort(r["vds"])
                ax.plot(r["vds"][o], r["i"][o], ls=ls, lw=.9, label=f"{nm} {tdrv} °C")
        ax.set_title(f"{sn}, {side}: limit current vs V_DS", fontsize=9); ax.set_xlabel("V_DS (V)"); ax.set_ylabel("A")
        ax.legend(fontsize=6); ax.grid(alpha=.3)
    save(fig, f"{key}_curve.png")
    _plot_loopgain(res, key)


def _plot_loopgain(res, key, sets=("-", "v2")):
    curves = []
    for (kind, nm, sn, rl), r in sorted(res.items(), key=lambda x: str(x[0])):
        if kind == "loop" and "curve" in r and sn in sets:
            f, mag, ph = r["curve"]
            curves.append((f"{'no limiter' if nm == 'off' else nm + ' ' + sn}, {rl} Ω", f, mag, ph, r["m"],
                           dict(ls="--") if nm == "off" else {}))
    if curves:
        r3.PLOTS = PLOTS
        r3.plot_loop(curves, f"Loop gain: no limiter, limiter, limiter + fix ({sets[-1]})", f"{key}_loop.png")


def study_fine20():
    """20 Hz short (clipping, and clipping with 50 C drivers) with a 200 ns maximum step (the fixchk 20 Hz runs use
    T/4000 = 12.5 us), one recorded period after one skipped, for the fixes in CL_FIX, v1 and v2. Key fine20_<names>."""
    names = fix_names(); jobs = []
    for nm in names:
        for sn in ("v1", "v2"):
            for case, hot in (("20_clip", False), ("20_clip_hot", True)):
                c = dict(c0(), rl=0.01, buffer=None, **{**lim_set(sn), **FIXES[nm]}, **(dict(tdrv=50.0) if hot else {}))
                jobs.append(dict(fn=_job, key=(nm, sn, case), tag=f"f20_{nm}_{sn}_{case}", c=c,
                                 src=f"VIN vin 0 SIN(0 {VIN_CLIP} 20.0)", f0=20.0, nskip=1, ncyc=1, step=200e-9,
                                 raw=True, ovs=True))
    res = pool_run(jobs, 8)
    out = {}
    for (nm, sn, case), r in res.items():
        out.setdefault(nm, {}).setdefault(sn, {})[case] = {k: v for k, v in r.items() if k not in ("wave", "plot")}
        if "error" not in r:
            print(nm, sn, case, json.dumps(r["osc"]), json.dumps({k: round(v, 3) for k, v in r["metrics"].items()}),
                  flush=True)
        else:
            print(nm, sn, case, "FAILED", r["error"], flush=True)
    summary["fine20_" + "_".join(names)] = dict(step=200e-9, res=out)


def study_diag():
    """Diagnosis figures (v2, 25 C): (1) limiter local loop gain at the limiting point (V_DS ~ 26 V) without and with
    the collector-base capacitor; (2) one stretch of the unfixed upper-half limit cycle in the 1 kHz short (clipping
    drive): driver base (top) and emitter (en), output node, MOSFET current, limiter V_CE and V_BC. Key stab_diag."""
    variants = {"base": {}, "ccb100p": FIXES["ccb100p"], "ccb220p": FIXES["ccb220p"], "ccb470p": FIXES["ccb470p"]}
    jobs = [dict(fn=lim_loop_job, key=("ll", n, side), side=side, c=dict(c0(), **{**lim_set("v2"), **kw}),
                 tag=f"dg_{n}_{side}") for n, kw in variants.items() for side in ("upper", "lower")]
    jobs.append(dict(fn=_job, key=("lc", "base", ""), tag="dg_limitcycle", c=dict(c0(), rl=0.01, buffer=None, **lim_set("v2")),
                     src=f"VIN vin 0 SIN(0 {VIN_CLIP} 1000.0)", f0=1e3, nskip=1, ncyc=1, step=1e-3 / 2000,
                     extra_vec="v(en) v(bln) v(qlnc)"))
    res = pool_run(jobs, 9)
    fig, axs = plt.subplots(2, 2, figsize=(12, 7), sharex=True)
    out = {}
    for j, side in enumerate(("upper", "lower")):
        for n in variants:
            r = res[("ll", n, side)]
            if "error" in r:
                continue
            f, mag, ph = r["curve"]
            out[f"{n}_{side}"] = {k: v for k, v in r.items() if k != "curve"}
            axs[0, j].semilogx(f, mag, lw=.9, label=n); axs[1, j].semilogx(f, ph, lw=.9, label=n)
        axs[0, j].axhline(0, color="k", lw=.8); axs[1, j].axhline(-180, color="r", lw=.8, ls="--")
        axs[0, j].set_title(f"{side} limiter loop gain at the limit (v2, V_DS ≈ 26 V)", fontsize=9)
        axs[0, j].set_ylabel("|T| (dB)"); axs[1, j].set_ylabel("phase (°)"); axs[1, j].set_xlabel("Hz")
        axs[0, j].set_ylim(-40, 60); axs[1, j].set_ylim(-300, 30)
        for a in axs[:, j]:
            a.legend(fontsize=7); a.grid(alpha=.3)
    save(fig, "stab_lim_loop.png")
    r = res[("lc", "base", "")]
    if "error" not in r:
        d = r["wave"]; t = d["t"]; tc = t[0] + 0.25e-3; w = (t > tc) & (t < tc + 5e-6); tm = (t[w] - tc) * 1e6
        fig, axs = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
        axs[0].plot(tm, d["v_top"][w], label="driver base (top)"); axs[0].plot(tm, d["v_en"][w], label="driver emitter (en)")
        axs[0].plot(tm, d["v_outs"][w], label="output node (outs)"); axs[0].set_ylabel("V")
        axs[1].plot(tm, d["i_VDN"][w], label="IRFP240 I_D"); axs[1].plot(tm, d["i_VLN"][w] * 1e3 / 2, label="limiter I_C (mA / 2)")
        axs[1].set_ylabel("A")
        axs[2].plot(tm, d["v_top"][w] - d["v_en"][w], label="driver V_BE")
        axs[2].plot(tm, d["v_qlnc"][w] - d["v_outs"][w], label="limiter V_CE")
        axs[2].plot(tm, d["v_bln"][w] - d["v_qlnc"][w], label="limiter V_BC (> 0: saturated)"); axs[2].set_ylabel("V")
        axs[2].set_xlabel("µs (1 kHz short, clipping drive, v2, unfixed limiter, upper half)")
        for a in axs:
            a.legend(fontsize=7); a.grid(alpha=.3)
        axs[0].set_title("Upper-half limit cycle: the limiter pulls the driver base below its emitter (driver cut off), "
                         "saturates, then the current source recharges it", fontsize=9)
        save(fig, "stab_limit_cycle.png")
        out["limit_cycle"] = dict(window_us=(0, 5), drv_vbe_min=float((d["v_top"] - d["v_en"])[w].min()),
                                  lim_vbc_max=float((d["v_bln"] - d["v_qlnc"])[w].max()),
                                  outs_min=float(d["v_outs"][w].min()), outs_max=float(d["v_outs"][w].max()),
                                  info=r["info"])
    summary["stab_diag"] = out


# ------------------------------------------------------------------------------------------- optocoupler LED
# Decided design (coordinator): limiter set v1 + Ccb 220 pF; layer 2 senses "limiter acting" with an optocoupler LED in
# series with each limiter collector (cfg cl_led; the VLN / VLP probes carry the LED currents).
LED_VARIANTS = {"noled": dict(cl_ccb=220e-12), "led": dict(cl_ccb=220e-12, cl_led=True)}
LED_THR = (0.1e-3, 0.5e-3, 1e-3, 2e-3)


def _intervals(t, on):
    """Contiguous intervals (start, end) where the boolean sample array is true (sample resolution)."""
    ch = np.flatnonzero(on[1:] ^ on[:-1])
    st = ([0] if on[0] else []) + [j + 1 for j in ch if on[j + 1]]
    en = [j for j in ch if not on[j + 1]] + ([len(t) - 1] if on[-1] else [])
    return [(t[a], t[b], a > 0 and b < len(t) - 1) for a, b in zip(st, en)]


def led_metrics(d, f0):
    """LED currents (upper |i(VLN)|, lower |i(VLP)|): peak and time average of each; for the channel (either LED above
    the threshold) the fraction of time above 0.1 / 0.5 / 1 / 2 mA, number of pulses per signal period, the widest
    pulse and the longest gap (pulses / gaps cut by the record edges counted, flagged by *_cut)."""
    t = d["t"]; iu = np.abs(d["i_VLN"]).astype(float); il = np.abs(d["i_VLP"]).astype(float)
    w = np.gradient(t); T = t[-1] - t[0]; ncyc = T * f0
    m = dict(iu_pk=float(iu.max()), il_pk=float(il.max()), iu_avg=float((iu * w).sum() / w.sum()),
             il_avg=float((il * w).sum() / w.sum()))
    ich = np.maximum(iu, il)
    for thr in LED_THR:
        k = f"{thr * 1e3:g}mA"
        on = ich > thr
        iv = _intervals(t, on)
        gaps = _intervals(t, ~on)
        m[k] = dict(frac=float((w * on).sum() / w.sum()), pulses_per_cycle=len(iv) / ncyc,
                    width_max=max((b - a for a, b, _ in iv), default=0.0),
                    width_min=min((b - a for a, b, full in iv if full), default=None),
                    gap_max=max((b - a for a, b, _ in gaps), default=0.0),          # including record edges
                    gap_max_full=max((b - a for a, b, full in gaps if full), default=0.0),
                    frac_upper=float((w * (iu > thr)).sum() / w.sum()), frac_lower=float((w * (il > thr)).sum() / w.sum()))
    return m


def led_load_cases():
    """Normal loads: 8, 4, 3.2 ohm, 4 ohm at +45 / -45 deg (the reactance recomputed at each frequency), 1 kHz and
    20 kHz, at the 1 % clipping drive and the rated drive."""
    out = []
    for f0 in (1e3, 2e4):
        for name, kw in (("8ohm", dict(rl=8.0)), ("4ohm", dict(rl=4.0)), ("3.2ohm", dict(rl=3.2)),
                         ("4ohm_p45", dict(rl=2.83, lser=2.83 / (2 * np.pi * f0))),
                         ("4ohm_m45", dict(rl=2.83, cser=1 / (2 * np.pi * f0 * 2.83)))):
            for lv, vin in (("clip", VIN_CLIP), ("rated", VIN_RATED)):
                out.append((f"{name}_{int(f0 / 1e3)}k_{lv}", kw, f0, vin))
    return out


def study_led():
    """v1 + Ccb 220 pF with and without the optocoupler LED: shorts and benches (1), LED current in the shorts (2) and
    with normal loads (3), DC characteristic (4), amplifier loop gain (5). Key led_v1_ccb220p."""
    for k, v in LED_VARIANTS.items():
        FIXES["v1c_" + k] = v
    names = ["v1c_noled", "v1c_led"]
    jobs = fixchk_short_jobs(names, sets=("v1",))
    for j in jobs:
        j["ledm"] = True
    # 20 Hz clipping with a 200 ns maximum step, both variants (the fixchk 20 Hz runs use 12.5 us)
    for nm in names:
        c = dict(c0(), rl=0.01, buffer=None, **{**lim_set("v1"), **FIXES[nm]})
        jobs.append(dict(fn=_job, key=("short", nm, "v1", "20_clip_fine"), tag=f"ld_{nm}_20fine", c=c,
                         src=f"VIN vin 0 SIN(0 {VIN_CLIP} 20.0)", f0=20.0, nskip=1, ncyc=1, step=200e-9, raw=True,
                         ovs=True, ledm=True))
    for nm in names:
        for tdrv in (25.0, 50.0):
            c = dict(c0(), **{**lim_set("v1"), **FIXES[nm]}, tdrv=tdrv)
            for side in ("upper", "lower"):
                for kind in ("step", "kick"):
                    jobs.append(dict(fn=bench_job, key=("bench", nm, "v1", f"{kind}_{side}_{int(tdrv)}"), side=side,
                                     kind=kind, c=c, tag=f"lb_{nm}_{kind}_{side}_{int(tdrv)}"))
            for side in ("upper", "lower"):
                jobs.append(dict(fn=curve_job, key=("curve", nm, "v1", f"{side}_{int(tdrv)}"), side=side, c=c,
                                 tag=f"lc_{nm}_{side}_{int(tdrv)}"))
    for rl in (8.0, 4.0):
        jobs.append(dict(fn=loopfull_job, key=("loop", "off", "-", int(rl)), c=dict(c0(), rl=rl), tag=f"lg_off_{int(rl)}"))
        for nm in names:
            jobs.append(dict(fn=loopfull_job, key=("loop", nm, "v1", int(rl)),
                             c=dict(c0(), rl=rl, **{**lim_set("v1"), **FIXES[nm]}), tag=f"lg_{nm}_{int(rl)}"))
    for case, kw, f0, vin in led_load_cases():
        # series-capacitor load: 1 MOhm DC leak, and a nodeset (with the LED the operating point is not solved
        # without it); used for the no-limiter and no-LED runs of this load too
        src = f"VIN vin 0 SIN(0 {vin} {f0})" + ("\nRCDC zl 0 1Meg\n.nodeset v(zl)=0 v(spk)=0 v(outs)=0"
                                                 if kw.get("cser") else "")
        jobs.append(dict(fn=_job, key=("load", "off", "-", case), tag=f"ll_off_{case}", c=dict(c0(), **kw), src=src,
                         f0=f0, nskip=4, ncyc=2, step=None))
        for nm in names:
            jobs.append(dict(fn=_job, key=("load", nm, "v1", case), tag=f"ll_{nm}_{case}",
                             c=dict(c0(), **kw, **{**lim_set("v1"), **FIXES[nm]}), src=src, f0=f0, nskip=4, ncyc=2,
                             step=None, ledm=True))
    jobs.sort(key=lambda j: 0 if j.get("raw") else 1)
    cache = os.path.join(s.OUT, "led_res.pkl")      # raw results kept so a post-processing error costs no rerun
    if os.environ.get("LED_CACHE") and os.path.exists(cache):
        import pickle; res = pickle.load(open(cache, "rb"))
        only = os.environ.get("LED_RERUN")      # re-run the jobs whose case name contains this text, merge them
        if only:
            res.update(pool_run([j for j in jobs if only in str(j["key"][-1])], int(os.environ.get("NPROC", 8))))
            pickle.dump(res, open(cache, "wb"))
    else:
        res = pool_run(jobs, int(os.environ.get("NPROC", 8)))
        import pickle; pickle.dump(res, open(cache, "wb"))
    key = "led_v1_ccb220p"
    # DC characteristic: post_fixchk compares against "base"; here the reference is the same design without the LED
    for k_ in [k_ for k_ in res if k_[0] == "curve" and k_[1] == "v1c_noled"]:
        res[("curve", "base") + k_[2:]] = res[k_]
    # loads: output difference against no limiter, LED metrics (post_fixchk handles shorts, benches, curves, loops)
    loads = {}
    for (kind, nm, sn, case), r in res.items():
        if kind != "load" or nm == "off":
            continue
        off = res[("load", "off", "-", case)]
        row = dict(info_on=r.get("info"), info_off=off.get("info"))
        if "error" in r or "error" in off:
            row["error"] = r.get("error") or off.get("error")
        else:
            don, doff = r["wave"], off["wave"]
            dv = np.interp(doff["t"], don["t"], don["v_spk"]) - doff["v_spk"]
            # the first recorded samples carry a start-of-window interpolation artefact: also give the difference
            # without the first and last 1 % of a period
            T_ = 1 / [f for c_, k_, f, v_ in led_load_cases() if c_ == case][0]
            inner = (doff["t"] > doff["t"][0] + 0.01 * T_) & (doff["t"] < doff["t"][-1] - 0.01 * T_)
            row.update(max_dv=float(np.abs(dv).max()), max_dv_inner=float(np.abs(dv[inner]).max()),
                       vout_pk_on=r["metrics"]["vout_pk"], vout_pk_off=off["metrics"]["vout_pk"],
                       rev_on=r["osc"]["rev_per_cycle"], hf_on=r["osc"]["hf"], led=r.get("led"))
        loads.setdefault(nm, {})[case] = row
    for k_ in [k_ for k_ in res if k_[0] == "load"]:
        res.pop(k_)
    out = post_fixchk(res, names, key)
    out.pop("base", None)
    for nm in names:
        out.setdefault(nm, {}).setdefault("v1", {})["loads"] = loads.get(nm, {})
    summary[key] = dict(design="limiter v1 + Ccb 220 pF", led_model=".model OPTOLED D(IS=1e-15 N=1.6 RS=1 CJO=20p "
                        "BV=6 IBV=10u)", variants=LED_VARIANTS, res=out)
    plot_led(res, names, key)


def plot_led(res, names, key):
    rows = [("1k_clip", 1e3), ("20_clip_fine", 20.0)]
    fig, axs = plt.subplots(len(rows), 2, figsize=(13, 3.2 * len(rows)))
    for i, (case, f0) in enumerate(rows):
        r = res.get(("short", "v1c_led", "v1", case))
        if r is None or "error" in r:
            continue
        d = r["plot"]; tm = (d["t"] - d["t"][0]) * 1e3
        axs[i, 0].plot(tm, d["iu"], lw=.6, label="upper I_D"); axs[i, 0].plot(tm, d["il"], lw=.6, label="lower I_D")
        axs[i, 0].set_title(f"short {case}, v1 + Ccb 220 pF + LED: MOSFET currents", fontsize=9)
        axs[i, 0].set_ylabel("A")
        m = r.get("led", {})
        axs[i, 1].plot(tm, d["ledu"] * 1e3, lw=.6, label="upper LED"); axs[i, 1].plot(tm, d["ledl"] * 1e3, lw=.6,
                                                                                      label="lower LED")
        axs[i, 1].set_ylabel("mA"); axs[i, 1].legend(fontsize=7)
        axs[i, 1].set_title(f"LED: peak {max(m.get('iu_pk', 0), m.get('il_pk', 0))*1e3:.2f} mA, time > 0.5 mA "
                            f"{m.get('0.5mA', {}).get('frac', 0)*100:.1f} %", fontsize=9)
        for a in axs[i]:
            a.grid(alpha=.3); a.set_xlabel("ms (recorded window)")
        axs[i, 0].legend(fontsize=7)
    save(fig, f"{key}_short.png")
    _plot_loopgain(res, key, sets=("-", "v1"))


# ------------------------------------------------------------------------------------------- bias network faults
BF_FAULTS = (None, "open_ra", "open_tl", "open_bd", "open_r1")
BF_LOADS = dict(noload=dict(rl=1e6), ohm8=dict(rl=8.0))     # 1 MOhm stands for no speaker
BF_TDRV = (25.0, 50.0)
BF_TSTOP, BF_TMAX, BF_T0 = 80e-3, 0.5e-6, 60e-3      # analysis window: BF_T0 .. BF_TSTOP (last 20 ms)
BF_LED_NODES = ("qlnd", "qlndl", "qlpd", "qlpdl")    # LED anode/cathode nodes, upper and lower (stage4.lim_half)
BF_SHUNT = 1000.0
BF_THR = 2e-3


def bf_design(**kw):
    """The v1 limiter with Ccb 220 pF, the optocoupler LEDs and their 1 kOhm shunts (as the design)."""
    return dict(c0(), **lim_set("v1"), cl_ccb=220e-12, cl_led=True, cl_led_shunt=BF_SHUNT, **kw)


def bias_tran(c, tag, src="VIN vin 0 DC 0"):
    """Transient from the operating point to BF_TSTOP, recorded from t = 0 (raw binary). The same three-attempt
    retry as tran(): default options, RELAXED, RELAXED with gear."""
    c = dict(c, clprobe=True)
    vec = "v(spk) v(outs) v(sn) v(sp) v(top) v(ovas) i(VDN) i(VDP) i(VLN) i(VLP) i(VVAS) v(gn) v(gp) " + \
        " ".join(f"v({n})" for n in BF_LED_NODES)
    last = None
    for extra in ("", r2.RELAXED, r2.RELAXED + " method=gear"):
        an = f".options{extra or ' reltol=1e-4'}\n.save {vec}\n.tran {BF_TMAX} {BF_TSTOP} 0 {BF_TMAX}"
        try:
            log = run_raw(s.netlist(c, src, an), tag)
            if "stepping failed" in log and "completed" not in log.split("stepping failed")[-1]:
                raise RuntimeError("operating point not solved")
            return read_raw(tag + ".raw"), dict(options=extra or "reltol=1e-4")
        except RuntimeError as e:
            last = e
            raw = os.path.join(s.OUT, tag + ".raw")
            if os.path.exists(raw):
                os.remove(raw)
    raise last


def _wmean(t, w, x, win):
    return float((x[win] * w[win]).sum() / w[win].sum())


def _osc(d, win):
    """Direction reversals of the currents, output and V_GS in the window (hysteresis 2 % of peak-to-peak, floored
    at 1 uA / 1 uV), the dominant component above 50 kHz of the MOSFET currents and the output (0.5 us grid)."""
    tw = d["t"][win]
    sig = {"i_VDN": d["i_VDN"][win], "i_VDP": d["i_VDP"][win], "v_spk": d["v_spk"][win],
           "vgs_u": (d["v_gn"] - d["v_sn"])[win], "vgs_l": (d["v_gp"] - d["v_sp"])[win]}
    rev = {}
    for k, v in sig.items():
        pp = float(v.max() - v.min())
        rev[k] = reversals(v, max(0.02 * pp, 1e-6))
    grid = np.arange(tw[0], tw[-1], BF_TMAX)
    hf = {}
    for k in ("i_VDN", "i_VDP", "v_spk"):
        y = np.interp(grid, tw, sig[k]); y = y - y.mean()
        Y = np.abs(np.fft.rfft(y * np.hanning(len(y)))) * 4 / len(y)
        fr = np.fft.rfftfreq(len(y), BF_TMAX); sel = fr > 50e3
        i = int(np.argmax(Y[sel]))
        hf[k] = dict(f_khz=round(float(fr[sel][i]) / 1e3, 2), amp=float(Y[sel][i]))
    return dict(rev=rev, rev_max=max(rev.values()), oscillates=bool(max(rev.values()) > 10), hf=hf,
                dt_min=float(np.diff(tw).min()), npts=int(win.sum()))


def bf_metrics(d, c):
    t = d["t"]; vcc = c["vcc"]; w = np.gradient(t)
    win = t >= BF_T0 - 1e-12
    m = dict(npts_total=int(len(t)), t_end_ms=float(t[-1] * 1e3))
    iu = np.abs(d["i_VDN"]); il = np.abs(d["i_VDP"])
    vdsu = vcc - d["v_sn"]; vdsl = d["v_sp"] + vcc          # |V_DS| (upper: vcc - v_sn; lower: v_sp - vee)
    pu = iu * vdsu; pl = il * vdsl
    vu = d["v_gn"] - d["v_sn"]; vl = d["v_gp"] - d["v_sp"]
    # LED diode current = limiter collector current - shunt current; upper LED anode qlnd -> cathode qlndl,
    # lower LED anode qlpdl -> cathode qlpd (the collector current flows into the probe in both halves)
    ledu = d["i_VLN"] - (d["v_qlnd"] - d["v_qlndl"]) / BF_SHUNT
    ledl = d["i_VLP"] - (d["v_qlpdl"] - d["v_qlpd"]) / BF_SHUNT
    def stat(name, x, scale=1.0):
        m[name] = dict(mean=_wmean(t, w, x, win) * scale, min=float(x[win].min()) * scale,
                       max=float(x[win].max()) * scale)
    stat("I_D_upper_A", iu); stat("I_D_lower_A", il)
    stat("V_DS_upper_V", vdsu); stat("V_DS_lower_V", vdsl)
    stat("P_upper_W", pu); stat("P_lower_W", pl)
    stat("v_outs_V", d["v_outs"]); stat("v_spk_V", d["v_spk"])
    stat("V_GS_upper_V", vu); stat("V_GS_lower_V", vl)
    stat("I_coll_upper_A", d["i_VLN"]); stat("I_coll_lower_A", d["i_VLP"])
    stat("LED_upper_mA", ledu, 1e3); stat("LED_lower_mA", ledl, 1e3)
    both = np.maximum(ledu, ledl)
    m["LED_either_min_mA"] = float(both[win].min() * 1e3)           # >= 2 mA throughout the window?
    m["LED_either_ge_2mA_continuously"] = bool(both[win].min() >= BF_THR)
    for nm, x in (("upper", ledu), ("lower", ledl)):
        idx = np.flatnonzero(x > BF_THR)
        m[f"t_LED_{nm}_gt_2mA_ms"] = float(t[idx[0]] * 1e3) if len(idx) else None
    m["osc"] = _osc(d, win)
    return m


def biasfault_job(job):
    try:
        d, info = bias_tran(job["c"], job["tag"])
    except Exception as e:      # noqa: BLE001 - reported, not hidden
        return job["key"], dict(error=str(e)[:200])
    r = bf_metrics(d, job["c"]); r["options"] = info["options"]
    if job["keep"]:
        ledu = (d["i_VLN"] - (d["v_qlnd"] - d["v_qlndl"]) / BF_SHUNT) * 1e3
        ledl = (d["i_VLP"] - (d["v_qlpdl"] - d["v_qlpd"]) / BF_SHUNT) * 1e3
        r["plot"] = dict(t=d["t"] * 1e3, led_u=ledu, led_l=ledl, iu=np.abs(d["i_VDN"]), il=np.abs(d["i_VDP"]))
    return job["key"], r


def study_biasfault():
    jobs = []
    for f in BF_FAULTS:
        nm = f or "none"
        for ln, ld in BF_LOADS.items():
            for td in BF_TDRV:
                jobs.append(dict(fn=biasfault_job, key=f"{nm}|{ln}|{int(td)}", tag=f"bf_{nm}_{ln}_{int(td)}",
                                 c=bf_design(bias_fault=f, tdrv=td, **ld),
                                 keep=(f == "open_ra" and ln == "noload" and td == 25.0)))
    res = pool_run(jobs, int(os.environ.get("NPROC", 4)))
    plot = None
    for k in list(res):
        if "plot" in res[k]:
            plot = res[k].pop("plot")
    cases = {k: res[k] for k in sorted(res)}
    summary["biasfault"] = dict(design="limiter v1 + Ccb 220 pF + LED with 1 kOhm shunt", led_shunt_ohm=BF_SHUNT,
                                method=dict(tstop_ms=BF_TSTOP * 1e3, window_ms=[BF_T0 * 1e3, BF_TSTOP * 1e3],
                                            tmax_us=BF_TMAX * 1e6, start="operating point, no input (VIN 0 V)"),
                                cases=cases)
    if plot is not None:
        fig, axs = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
        axs[0].plot(plot["t"], plot["led_u"], lw=.5, label="upper LED")
        axs[0].plot(plot["t"], plot["led_l"], lw=.5, label="lower LED")
        axs[0].axhline(2.0, color="k", ls=":", lw=.8, label="2 mA")
        axs[0].set_ylabel("LED current (mA)")
        axs[1].plot(plot["t"], plot["iu"], lw=.5, label="upper MOSFET |I_D|")
        axs[1].plot(plot["t"], plot["il"], lw=.5, label="lower MOSFET |I_D|")
        axs[1].set_ylabel("MOSFET current (A)"); axs[1].set_xlabel("ms from operating point")
        for a in axs:
            a.legend(fontsize=7); a.grid(alpha=.3); a.axvline(BF_T0 * 1e3, color="grey", ls="--", lw=.8)
        axs[0].set_title("Bias fault open_ra, 25 C, no speaker, no input (dashed: start of 20 ms analysis window)",
                         fontsize=9)
        save(fig, "biasfault.png")


# ------------------------------------------------------------------------------------------- low-V_DS limit curve
CURVELOW_VDS = (4, 6, 8, 10, 12, 14, 20, 28)


def study_curvelow():
    """Limit current vs V_DS at 4-28 V for limiter v1 with the 220 pF collector-base fix (ccb220p) and for the
    unmodified v1 (base, the fixchk reference), upper and lower side, 25 and 50 C. The jobs are those of
    fixchk_curve_jobs (curve(): VF -27..27 V in 0.5 V steps, linear interpolation in V_DS). Checked against the
    stored 14 / 28 V values and compared with the as-built load-step results (out/final/summary.json, loadstep)."""
    jobs = []
    for j in fixchk_curve_jobs(["ccb220p"], sets=("v1",)):
        _, nm, sn, case = j["key"]
        if nm in ("base", "ccb220p") and sn == "v1":
            j["tag"] = f"cvl_{nm}_{sn}_{case}"
            jobs.append(j)
    res = pool_run(jobs, 3)
    out, curves = {}, {}
    for (kind, nm, sn, case), r in res.items():
        if "error" in r:
            out.setdefault(nm, {})[case] = r
            continue
        vds = np.asarray(r["vds"], float); i = np.asarray(r["i"], float); o = np.argsort(vds)
        vds, i = vds[o], i[o]
        if vds[0] > CURVELOW_VDS[0] or vds[-1] < CURVELOW_VDS[-1]:
            raise RuntimeError(f"{nm} {case}: sweep {vds[0]:.2f}..{vds[-1]:.2f} V does not cover 4-28 V")
        curves[(nm, case)] = (vds, i)
        row = {f"i_{v}": float(np.interp(v, vds, i)) for v in CURVELOW_VDS}
        row.update(sweep_min_V=float(vds[0]), sweep_max_V=float(vds[-1]), n_points=int(len(vds)))
        out.setdefault(nm, {})[case] = row
    # check against the stored fixchk values (14 and 28 V, ccb220p, v1)
    stored = summary["fixchk_ccb220p_ccb470p"]["res"]["ccb220p"]["v1"]["curve"]
    check = {}
    for case in ("upper_25", "upper_50", "lower_25", "lower_50"):
        for v in (14, 28):
            new = out["ccb220p"][case][f"i_{v}"]; old = stored[case][f"i_{v}"]
            check[f"{case}_{v}V"] = dict(new_A=new, stored_A=old, diff_pct=100 * (new - old) / old)
    base_vs_fix = max(abs(out["base"][c][f"i_{v}"] - out["ccb220p"][c][f"i_{v}"])
                      for c in ("upper_25", "upper_50", "lower_25", "lower_50") for v in CURVELOW_VDS)
    # load-step points (as-built, limiter on): compare with the curve at the same V_DS
    ls = json.load(open(os.path.join(s.HERE, "out", "final", "summary.json")))["loadstep"]["asbuilt"]
    points = [("upper steady clip", "upper", ls["steady_vds_upper_V"], ls["steady_idn_pk_A"]),
              ("lower steady clip", "lower", ls["steady_vds_lower_V"], ls["steady_idp_pk_A"]),
              ("upper onset peak", "upper", ls["vds_at_ipk_V"], ls["ipk_A"])]
    cmp_rows = []
    for name, side, vds, ils in points:
        row = dict(point=name, vds_V=float(vds), loadstep_A=float(ils))
        for t in (25, 50):
            vc, ic = curves[("ccb220p", f"{side}_{t}")]
            ib = curves[("base", f"{side}_{t}")][1]
            i_fix = float(np.interp(vds, vc, ic)); i_base = float(np.interp(vds, vc, ib))
            row[f"curve_ccb220p_{t}C_A"] = i_fix
            row[f"diff_vs_ccb220p_{t}C_pct"] = 100 * (ils - i_fix) / i_fix
            row[f"diff_vs_base_{t}C_pct"] = 100 * (ils - i_base) / i_base
        cmp_rows.append(row)
    summary["curvelow_v1_ccb220p"] = dict(
        method=dict(function="curve()", limiter="v1 (Ra 3.3 k, Rb 1.1 k, Rv 82 k)", fix="ccb220p (220 pF C-B)",
                    vf_grid_V=[-27.0, 27.0, 0.5], vds_definition="upper: VCC - v(sn); lower: VCC + v(sp), VCC = 28 V",
                    interpolation="linear in V_DS between sweep points", base="unmodified v1 (fixchk base)"),
        ccb220p=out["ccb220p"], base=out["base"], check_vs_stored=check, base_minus_ccb220p_max_abs_A=float(base_vs_fix),
        loadstep_compare=cmp_rows)
    # plot: I vs V_DS, upper/lower, 25/50 C, load-step points marked
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    sty = {("upper", 25): ("#0072B2", "-"), ("upper", 50): ("#0072B2", "--"),
           ("lower", 25): ("#D55E00", "-"), ("lower", 50): ("#D55E00", "--")}
    for (side, t), (col, ls_) in sty.items():
        vc, ic = curves[("ccb220p", f"{side}_{t}")]
        m = (vc >= 0) & (vc <= 30)
        ax.plot(vc[m], ic[m], color=col, ls=ls_, lw=1.8, label=f"{side} side, {t} °C")
    for r in cmp_rows:
        side = "upper" if "upper" in r["point"] else "lower"
        ax.plot(r["vds_V"], r["loadstep_A"], marker="o", ms=8, mfc="white", mec="black", mew=1.4, ls="none",
                label="load-step, as-built (limiter on)" if r is cmp_rows[0] else None)
        tpos = {"upper onset peak": (13.5, 9.4), "upper steady clip": (13.5, 8.4), "lower steady clip": (17.5, 7.0)}
        ax.annotate(f"{r['point']}\n{r['vds_V']:.2f} V, {r['loadstep_A']:.2f} A", xy=(r["vds_V"], r["loadstep_A"]),
                    xytext=tpos[r["point"]], fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6, color="0.3"))
    for v in (4, 14, 28):
        ax.axvline(v, color="0.85", lw=0.8, zorder=0)
    ax.set_xlim(0, 30); ax.set_ylim(0, 10)
    ax.set_xlabel("V_DS of the conducting output MOSFET (V)")
    ax.set_ylabel("Limit current (A)")
    ax.set_title("Output limiter v1 with 220 pF collector-base fix: limit curve at low V_DS (curve(), DC)", fontsize=10)
    ax.grid(alpha=.3); ax.legend(fontsize=8, loc="upper right")
    save(fig, "curvelow_v1_ccb220p.png")
    print(json.dumps(dict(check=check, base_vs_fix=base_vs_fix, loadstep=cmp_rows), indent=1, default=float))


if __name__ == "__main__":
    for st in sys.argv[1:]:
        globals()["study_" + st]()
        json.dump(summary, open(SUMMARY, "w"), indent=1, default=float)
