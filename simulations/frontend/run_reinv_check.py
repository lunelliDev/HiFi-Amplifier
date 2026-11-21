"""Stability check of the parametric-EQ output re-inverter (OPA1612, inverting x-1, RIO = RFO = 10 kOhm, load
3.98 kOhm || C_L = pad + volume), with candidate fixes.

Why: in run_peq_thd.py (2026-11-20) the re-inverter alone with the TI OPA1612 model oscillated at ~7.6 MHz,
1.36 V p-p (35 M time points, 0.55 ns steps, ~30 min per run); the full-cascade THD runs that end in the same
re-inverter never finished. Here each variant is checked alone with the TI model.

Variants (all OPA161x, +/-17 V): C_L 0 / 100 pF / 470 pF; a capacitor CF across RFO (10 / 22 pF); an isolation
resistor RISO between the op-amp output and the load, outside the loop (feedback taken at the op-amp output).

Studies per variant (results out/stages/reinv_check/summary.json):
  loop   loop gain by Middlebrook double injection at the op-amp output (voltage run + current run, 1 Hz-1 GHz):
         T = (Tv*Ti - 1) / (Tv + Ti + 2), Tv = -V(oa)/V(x), Ti = i(VINJ) / (1 - i(VINJ)); unity-gain frequency,
         phase margin (at the highest unity crossing), gain margin, number of unity crossings. Also the
         voltage-injection-only margins (Tv) for comparison.
  cl     closed-loop response in -> out, 1 Hz-100 MHz: gain at 1 kHz, deviation 20 Hz-20 kHz, peaking and its
         frequency, -3 dB frequency.
  step   100 mV input step (20 ns edges), 30 us at 1 ns max step: overshoot %, residual ringing p-p in the last
         10 us (sustained oscillation if not ~0), wall time.
  noise  output noise 20 Hz-20 kHz, A-weighted and unweighted (uV), density at 1 kHz.
  thd    1 kHz, 2.83 V and 11.3 V peak, 25 periods at T/500, fourier of the last period (fourgridsize 1024);
         harmonics 2-9 kept so a flat spectrum (glitch/oscillation) can be told from real distortion; skipped
         ("skipped_unstable") if the step study shows sustained ringing.
Run: python run_reinv_check.py [variant ...]   (default all; env REINV_N parallel runs (8), REINV_TIMEOUT s (900))
"""
import json, os, re, subprocess, sys, time
import numpy as np
from multiprocessing import Pool
import frontend as fe
import run_stages as rs

OUT = os.path.join(rs.ROOT_OUT, "reinv_check")
os.makedirs(OUT, exist_ok=True)
SUMMARY = os.path.join(OUT, "summary.json")
NPAR = int(os.environ.get("REINV_N", "8"))
TIMEOUT = int(os.environ.get("REINV_TIMEOUT", "900"))
OPM = "OPA161x"

VARIANTS = {
    "base_cl100p":        dict(cl=100e-12),
    "cl0":                dict(cl=0.0),
    "cl470p":             dict(cl=470e-12),
    "cf10p_cl100p":       dict(cl=100e-12, cf=10e-12),
    "cf22p_cl100p":       dict(cl=100e-12, cf=22e-12),
    "cf22p_cl470p":       dict(cl=470e-12, cf=22e-12),
    "riso47_cl100p":      dict(cl=100e-12, riso=47.0),
    "riso100_cl100p":     dict(cl=100e-12, riso=100.0),
    "riso47_cl470p":      dict(cl=470e-12, riso=47.0),
    "cf22p_riso47_cl470p": dict(cl=470e-12, cf=22e-12, riso=47.0),
    "cf22p_riso47_cl0":    dict(cl=0.0, cf=22e-12, riso=47.0),       # chosen fix (2026-11-20) at other loads
    "cf22p_riso47_cl100p": dict(cl=100e-12, cf=22e-12, riso=47.0),
    "cf22p_riso47_cl1n":   dict(cl=1e-9, cf=22e-12, riso=47.0),
}


def netlist(v, source, analysis, inj=None):
    """inj None: normal; 'v': voltage injection AC 1 at the op-amp output; 'i': current injection AC 1."""
    out = "y" if v.get("riso") else "x"
    L = ["* PEQ re-inverter check", f".include {fe.MODELS}/all.lib",
         ".options reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
         "VP vp 0 17", "VN vn 0 -17", source, "RS vs in 1m",
         "RIO in sjo 10k", f"XAO 0 sjo vp vn oa {OPM}",
         "VINJ x oa DC 0" + (" AC 1" if inj == "v" else ""),       # + node x: V(x) - V(oa) = injected voltage
         "RFO x sjo 10k"]
    if inj == "i":
        L += ["IINJ 0 x DC 0 AC 1"]                                 # 1 A AC into node x
    if v.get("cf"):
        L += [f"CFO x sjo {v['cf']:.6g}"]
    if v.get("riso"):
        L += [f"RISO x y {v['riso']:.6g}"]
    L += [f"RLOAD {out} 0 3.98k"]
    if v.get("cl"):
        L += [f"CLOAD {out} 0 {v['cl']:.6g}"]
    return "\n".join(L + [".control", analysis, ".endc", ".end"]), out


def sim(text, tag, timeout=TIMEOUT):
    path = os.path.join(OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    t0 = time.monotonic()
    p = subprocess.Popen(["ngspice", "-b", path], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=OUT)
    try:
        log, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill(); p.communicate()
        raise
    wall = time.monotonic() - t0
    with open(os.path.join(OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/stages/reinv_check/{tag}.log")
    return wall, log


def cplx(tag, n):
    d = np.atleast_2d(np.loadtxt(os.path.join(OUT, tag + ".txt")))
    return d[:, 0], [d[:, 3 * k + 1] + 1j * d[:, 3 * k + 2] for k in range(n)]


def margins(f, T):
    ph = np.degrees(np.unwrap(np.angle(T)))
    dB = 20 * np.log10(np.abs(T))
    lf = np.log10(f)
    out = dict(fu_hz=None, pm_deg=None, gm_db=None, gm_hz=None, unity_crossings=0,
               t_1khz_db=float(np.interp(3.0, lf, dB)), phase_1hz_deg=float(ph[0]))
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


# ------------------------------------------------------------------------------------------------ studies
def study_loop(name, v):
    an = "ac dec 50 1 1e9\nwrdata {t}.txt v(oa) v(x) i(vinj)"
    tv_tag, ti_tag = f"{name}_loopv", f"{name}_loopi"
    sim(netlist(v, "VIN vs 0 DC 0", an.format(t=tv_tag), "v")[0], tv_tag)
    sim(netlist(v, "VIN vs 0 DC 0", an.format(t=ti_tag), "i")[0], ti_tag)
    f, (oa, x, _) = cplx(tv_tag, 3)
    _, (_, _, iv) = cplx(ti_tag, 3)
    Tv = -oa / x
    Ti = iv / (1 - iv)
    T = (Tv * Ti - 1) / (Tv + Ti + 2)
    np.savetxt(os.path.join(OUT, f"{name}_loopgain.txt"), np.column_stack([f, 20 * np.log10(np.abs(T)),
               np.degrees(np.unwrap(np.angle(T)))]), header="f_hz T_db T_phase_deg")
    r = margins(f, T)
    r["voltage_injection_only"] = margins(f, Tv)
    return r


def study_cl(name, v):
    tag = f"{name}_cl"
    text, out = netlist(v, "VIN vs 0 DC 0 AC 1", f"ac dec 50 1 1e8\nwrdata {tag}.txt v(OUTN)")
    sim(text.replace("OUTN", out), tag)
    f, (h,) = cplx(tag, 1)
    g = 20 * np.log10(np.abs(h))
    g1k = float(np.interp(3.0, np.log10(f), g))
    band = (f >= 20) & (f <= 2e4)
    return dict(gain_1k_db=g1k, phase_1k_deg=float(np.interp(3.0, np.log10(f), np.degrees(np.unwrap(np.angle(h))))),
                dev_min_db=float(g[band].min() - g1k), dev_max_db=float(g[band].max() - g1k),
                peaking_db=float(g.max() - g1k), peak_hz=float(f[np.argmax(g)]), f3_hz=rs.f3db(f, h, g1k))


def study_step(name, v):
    tag = f"{name}_step"
    text, out = netlist(v, "VIN vs 0 PULSE(0 0.1 1u 20n 20n 1 2)", f"tran 1n 30u 0 1n\nwrdata {tag}.txt v(OUTN)")
    wall, _ = sim(text.replace("OUTN", out), tag)
    d = np.atleast_2d(np.loadtxt(os.path.join(OUT, tag + ".txt")))
    t, y = d[:, 0], d[:, 1]
    final = float(np.mean(y[t > 25e-6]))
    after = y[t > 1e-6]
    over = float((after.min() - final) / final * 100) if final < 0 else float((after.max() - final) / final * 100)
    late = y[t > 20e-6]
    return dict(final_v=final, overshoot_pct=over, ringing_pp_last10us_v=float(late.max() - late.min()),
                points=int(len(t)), wall_s=round(wall, 1))


def study_noise(name, v):
    tag = f"{name}_noise"
    text, out = netlist(v, "VIN vs 0 DC 0 AC 1", f"noise v(OUTN) VIN dec 40 10 100k\nsetplot noise1\nwrdata {tag}.txt onoise_spectrum")
    sim(text.replace("OUTN", out), tag)
    d = np.atleast_2d(np.loadtxt(os.path.join(OUT, tag + ".txt")))
    f, n = d[:, 0], d[:, 1]
    return dict(a_uv=rs.band_rms(f, n) * 1e6, unw_uv=rs.band_rms(f, n, False) * 1e6, d1k_nv=float(np.interp(1e3, f, n)) * 1e9)


def study_thd(name, v, vin):
    tag = f"{name}_thd_{str(vin).replace('.', 'p')}"
    T = 1e-3
    text, out = netlist(v, f"VIN vs 0 SIN(0 {vin} 1000)",
                        f"set fourgridsize=1024\nsave v(OUTN)\ntran {T / 500:.6g} {25 * T:.6g} 0 {T / 500:.6g}\n"
                        f"fourier 1000 v(OUTN)\nwrdata {tag}.txt v(OUTN)")
    wall, log = sim(text.replace("OUTN", out), tag)
    m = re.search(r"THD:\s*([0-9.eE+-]+)\s*%", log)
    harm = [float(x) for x in re.findall(r"^\s*[2-9]\s+[0-9.eE+-]+\s+([0-9.eE+-]+)", log, re.M)][:8]
    d = np.atleast_2d(np.loadtxt(os.path.join(OUT, tag + ".txt")))
    return dict(thd_pct=float(m.group(1)) if m else None, harmonics_2_9_v=harm,
                out_peak_v=float(np.abs(d[:, 1]).max()), points=int(len(d)), wall_s=round(wall, 1))


def guarded(fn, *a):
    try:
        return fn(*a)
    except subprocess.TimeoutExpired:
        return dict(did_not_finish=f"timeout after {TIMEOUT} s")
    except (RuntimeError, ValueError, OSError) as e:
        return dict(did_not_finish=str(e))


def job(name):
    v = VARIANTS[name]
    r = dict(variant=v)
    r["loop"] = guarded(study_loop, name, v)
    r["cl"] = guarded(study_cl, name, v)
    r["step"] = guarded(study_step, name, v)
    r["noise"] = guarded(study_noise, name, v)
    st = r["step"]
    unstable = "did_not_finish" in st or st.get("ringing_pp_last10us_v", 1) > 1e-3
    for vin in (2.83, 11.3):
        r[f"thd_{str(vin).replace('.', 'p')}"] = (dict(skipped_unstable=True) if unstable
                                                  else guarded(study_thd, name, v, vin))
    print(name, json.dumps(r), flush=True)
    return name, r


if __name__ == "__main__":
    with open(os.path.join(OUT, ".spiceinit"), "w") as f:     # once, before the workers (a rewrite per run raced)
        f.write("set ngbehavior=psa\n")
    names = sys.argv[1:] or list(VARIANTS)
    t0 = time.time()
    with Pool(min(NPAR, len(names))) as p:
        res = dict(p.map(job, names))
    S = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
    S.update(res)
    S["_config"] = dict(op="OPA161x (TI OPA1612)", rio_rfo_ohm=10e3, rload_ohm=3980, rails_v=17,
                        loop_method="Middlebrook double injection at op-amp output", timeout_s=TIMEOUT)
    with open(SUMMARY, "w") as f:
        json.dump(S, f, indent=1)
    print(f"done in {time.time() - t0:.0f} s", flush=True)
