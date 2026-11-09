"""Check the device models in simulations/models/ against their datasheets (docs/datasheets/).

Each test bench reproduces a datasheet test condition; results go to out/model_check.json and are printed as a table.
Datasheet limits are the electrical-characteristics tables at 25 C; "-" means the datasheet is not in docs/datasheets/.
"""
import json, os, re, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.normpath(os.path.join(HERE, "..", "models"))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
HEAD = [f".include {MODELS}/all.lib", ".options temp=25 tnom=25"]


def run(body, tag):
    path = os.path.join(OUT, tag + ".cir")
    open(path, "w").write("\n".join([f"* {tag}"] + HEAD + body + [".end"]))
    open(os.path.join(OUT, ".spiceinit"), "w").write("set ngbehavior=psa\n")
    r = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=OUT, timeout=600)
    log = r.stdout + r.stderr
    open(os.path.join(OUT, tag + ".log"), "w").write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}")
    return {k.lower(): float(v) for k, v in re.findall(r"^(\S+)\s*=\s*(\S+)", log, re.M)}


# ------------------------------------------------------------------ BJTs
# model name, polarity, datasheet in docs/datasheets/ (None if missing), hFE points (VCE, IC, min, max)
BJTS = {
    "MMDT5551": ("npn", "MMDT5551.pdf", [(5, 1e-3, 80, None), (5, 10e-3, 100, 300), (5, 50e-3, 30, None)],
                 dict(fT=(100e6, 300e6), cob10=(None, 6e-12))),
    "MMDT5401": ("pnp", "5399_MMDT5401 SOT-363.pdf", [(5, 1e-3, 50, None), (5, 10e-3, 60, 240), (5, 50e-3, 50, None)],
                 dict(fT=(100e6, 300e6), cob10=(None, 6e-12))),
    "2N5551": ("npn", "2N5551T-D.PDF", [(5, 1e-3, 80, None), (5, 10e-3, 80, 250), (5, 50e-3, 30, None)],
               dict(fT=(100e6, None), cob10=(None, 6e-12))),
    "2N5401": ("pnp", "2N5401-D.pdf", [(5, 1e-3, 30, None), (5, 10e-3, 60, 240), (5, 50e-3, 50, None)],
               dict(fT=(100e6, 400e6), cob10=(None, 6e-12))),
    "BD139": ("npn", "BD135-D.PDF", [(2, 5e-3, 25, None), (2, 0.15, 40, 250), (2, 0.5, 25, None)], {}),
    # Toshiba gives Cob and fT as typical values only: "ok" here means within +/-30 % of typical
    "TTC004B": ("npn", "TTC004B_datasheet_en_20180223.pdf", [(5, 1e-3, 80, None), (5, 0.1, 140, 280), (5, 0.5, None, None)],
                dict(fT=(70e6, 130e6), cob10=(8.4e-12, 15.6e-12))),
    "TTA004B": ("pnp", "TTA004B_datasheet_en_20170109.pdf", [(5, 1e-3, 80, None), (5, 0.1, 140, 280), (5, 0.5, None, None)],
                dict(fT=(70e6, 130e6), cob10=(11.9e-12, 22.1e-12))),
    "Qmje15032": ("npn", "MJE15032-D.PDF", [(5, 10e-3, None, None), (5, 0.5, 70, None), (5, 1.0, 50, None)],
                  dict(fT=(30e6, None))),
    "Qmje15033": ("pnp", "MJE15032-D.PDF", [(5, 10e-3, None, None), (5, 0.5, 70, None), (5, 1.0, 50, None)],
                  dict(fT=(30e6, None))),
}
# fT test points of the datasheets (the 2N5401 sheet gives no current; 10 mA as for the 2N5551)
FT_POINT = {"MMDT5551": (10, 10e-3), "MMDT5401": (10, 10e-3), "2N5551": (10, 10e-3), "2N5401": (10, 10e-3),
            "BD139": (5, 50e-3), "TTC004B": (10, 0.1), "TTA004B": (10, 0.1), "Qmje15032": (10, 0.5),
            "Qmje15033": (10, 0.5)}


def model_params(name):
    """Model card as ngspice reports it (showmod), lower-case keys."""
    s = -1 if BJTS[name][0] == "pnp" else 1
    log = run([f"VC c 0 {5*s}", f"VB b 0 {0.6*s}", f"Q1 c b 0 {name}", ".control", "op", "showmod q1", ".endc"],
              f"par_{name}")
    p = {}
    for k, v in re.findall(r"^\s+(\w+)\s+(\S+)\s*$", open(os.path.join(OUT, f"par_{name}.log")).read(), re.M):
        try: p[k.lower()] = float(v)
        except ValueError: pass
    return p


def bjt_point(name, vce, ic):
    """hFE and VBE at (VCE, IC): servo the base current with a DC sweep and interpolate."""
    pol, s = BJTS[name][0], (-1 if BJTS[name][0] == "pnp" else 1)
    tag = f"hfe_{name}_{int(ic*1e4)}"
    run([f"VC c 0 {vce*s}", "VE e 0 0", f"IB 0 b {1e-7*s}", f"Q1 c b e {name}", ".control",
         f"dc IB {ic/2000*s} {ic/5*s} {ic/20000*s}", f"wrdata {tag}.txt i(VC) v(b)", ".endc"], tag)
    d = np.loadtxt(os.path.join(OUT, tag + ".txt"))
    ib, icv, vb = np.abs(d[:, 0]), np.abs(d[:, 1]), np.abs(d[:, 3])
    ibx = float(np.interp(ic, icv, ib))
    return ic / ibx, float(np.interp(ic, icv, vb))


def bjt_ft(name, vce, ic):
    """fT from |h21| (AC base current, collector AC-shorted), extrapolated at -20 dB/dec above the beta corner."""
    s = -1 if BJTS[name][0] == "pnp" else 1
    hfe, vbe = bjt_point(name, vce, ic)
    tag = f"ft_{name}"
    run([f"VC c 0 {vce*s}", f"IB 0 b DC {ic/hfe*s} AC 1", f"Q1 c b 0 {name}", ".control",
         "ac dec 20 1k 10G", f"wrdata {tag}.txt i(VC)", ".endc"], tag)
    d = np.loadtxt(os.path.join(OUT, tag + ".txt"))
    f, h = d[:, 0], np.hypot(d[:, 1], d[:, 2])
    k = np.where(h < hfe / 10)[0]
    if not len(k):
        return None                      # no transit time in the model (TF = 0): fT not defined
    return float(f[k[0]] * h[k[0]])


def cob(p, vcb):
    """Collector-base depletion capacitance at reverse bias VCB (all of CJC, i.e. what a Cob test measures)."""
    return p.get("cjc", 0) / (1 + vcb / p.get("vjc", 0.75)) ** p.get("mjc", 0.33)


def check_bjts():
    res = {}
    for name, (pol, ds, pts, lim) in BJTS.items():
        p = model_params(name)
        r = dict(datasheet=ds, hfe=[])
        for vce, ic, lo, hi in pts:
            h, vbe = bjt_point(name, vce, ic)
            ok = None if (lo is None and hi is None) else ((lo is None or h >= lo) and (hi is None or h <= hi))
            r["hfe"].append(dict(vce=vce, ic=ic, hfe=h, vbe=vbe, min=lo, max=hi, ok=ok))
        r["fT"] = bjt_ft(name, *FT_POINT[name]); r["fT_point"] = FT_POINT[name]
        r["cob10"] = cob(p, 10.0); r["cob28"] = cob(p, 28.0)
        for key, (lo, hi) in lim.items():
            v = r[key]
            r[key + "_ok"] = None if v is None else ((lo is None or v >= lo) and (hi is None or v <= hi))
            r[key + "_lim"] = (lo, hi)
        res[name] = r
    return res


# ------------------------------------------------------------------ op-amps
OPAMPS = {   # subckt: datasheet, typical values (GBW Hz, SR V/us, en nV/rtHz @1 kHz, |Ib| A, |Vos| V max, Iq A)
    "OPAx134": (None, {}),
    "OPA161x": ("opa1612.pdf", dict(gbw=40e6, sr=27, en=1.1, ib=60e-9, vos_max=500e-6, iq=3.6e-3)),
    "OPAx141": ("opa141.pdf", dict(gbw=10e6, sr=20, en=6.5, ib=2e-12, vos_max=3.5e-3, iq=1.8e-3)),
    "TL07XH_TL08XH": ("tl071h.pdf", dict(gbw=5.25e6, sr=20, en=37, ib=1e-12, vos_max=4e-3, iq=0.96e-3)),
}


def check_opamps():
    res = {}
    for name, (ds, typ) in OPAMPS.items():
        sup = ["VP vp 0 15", "VN vn 0 -15"]
        # DC: follower at 0 V -> Vos, Ib, Iq
        r = run(sup + ["VI in 0 0", f"X1 in out vp vn out {name}", ".control", "op",
                       "print v(out) i(VI) i(VP)", ".endc"], f"dc_{name}")
        vos, ib, iq = r["v(out)"], abs(r["i(vi)"]), abs(r["i(vp)"])
        # open-loop gain: DC feedback through 1 GH, AC drive at the inverting input via 1 F
        run(sup + ["VI ac 0 DC 0 AC 1", "C1 ac inn 1", "L1 out inn 1G", f"X1 0 inn vp vn out {name}", "RL out 0 2k",
                   ".control", "ac dec 20 1 1G", f"wrdata aol_{name}.txt v(out) v(inn)", ".endc"], f"aol_{name}")
        d = np.loadtxt(os.path.join(OUT, f"aol_{name}.txt"))
        f = d[:, 0]; A = (d[:, 1] + 1j * d[:, 2]) / (d[:, 4] + 1j * d[:, 5])
        g = 20 * np.log10(np.abs(A)); i = np.where(g < 0)[0][0]
        gbw = float(np.interp(0, [g[i], g[i - 1]], [f[i], f[i - 1]]))
        pm = float(180 + np.degrees(np.angle(-A[i])))
        # noise at 1 kHz, follower, input shorted
        run(sup + ["VI in 0 DC 0 AC 1", f"X1 in out vp vn out {name}", ".control", "noise v(out) VI dec 20 10 100k",
                   "setplot noise1", f"wrdata en_{name}.txt onoise_spectrum", ".endc"], f"en_{name}")
        d = np.loadtxt(os.path.join(OUT, f"en_{name}.txt"))
        en = float(np.interp(1e3, d[:, 0], d[:, 1])) * 1e9
        # slew: follower, 10 V step (G = +1, 2 kOhm)
        # (starts at 0 V: the OPA1612 model fails its transient operating point at -5 V)
        run(sup + ["VI in 0 PWL(0 0 1u 0 1.001u -5 4u -5 4.001u 5 8u 5 8.001u -5)", f"X1 in out vp vn out {name}",
                   "RL out 0 2k", ".control", "tran 1n 12u", "linearize v(out)", f"wrdata sr_{name}.txt v(out)",
                   ".endc"], f"sr_{name}")
        d = np.loadtxt(os.path.join(OUT, f"sr_{name}.txt")); t, v = d[:, 0], d[:, 1]

        def edge(t0, t1, rising):     # 20-80 % of the 10 V step
            m = (t > t0) & (t < t1); tt, vv = t[m], (v[m] if rising else -v[m])
            ta, tb = tt[np.argmax(vv > -3)], tt[np.argmax(vv > 3)]
            return 6.0 / (tb - ta) / 1e6
        sr = np.array([edge(4e-6, 8e-6, True), -edge(8e-6, 12e-6, False)])
        res[name] = dict(datasheet=ds, typ=typ, vos=vos, ib=ib, iq=iq, gbw=gbw, en=en,
                         sr_rise=float(sr.max()), sr_fall=float(-sr.min()))
    return res


# ------------------------------------------------------------------ TL431 (shunt reference)
# instance templates (k = cathode, a = anode, r = reference); datasheet limits at 25 C
TL431S = {"TL431 (behavioural)": "XT {k} {a} {r} TL431", "TL431_TI (TI 1992 macromodel)": "XT {r} {a} {k} TL431_TI"}
TL431_DS = {   # parameter: (SLKOR TL431 typ, max), (TI TLA431 typ, max)
    "vref": ((2.50, (2.45, 2.55)), (2.495, (2.470, 2.520))),
    "iref_uA": ((1.5, 4.0), (2.0, 4.0)),
    "imin_mA": ((0.45, 1.0), (0.15, 0.2)),
    "zka": ((0.15, 0.5), (0.2, 0.5)),
    "dvref_dvka_mV_V": ((-1.0, -2.7), (-1.4, -2.7)),
    "dev_0_70_mV": ((4.5, 17), (5, 13)),          # TLA431: Q grade 0..90 C
}


def tl431(name, inst):
    X = lambda k, a, r: inst.format(k=k, a=a, r=r)
    t = name.split()[0]
    # Vref at IKA = 10 mA, VKA = Vref, over temperature
    run(["IK 0 k 10m", X("k", "0", "k"), ".control", "foreach tt -40 0 25 70 90 125", "option temp = $tt", "op",
         "print v(k)", "end", ".endc"], f"tlv_{t}")
    vt = [float(x) for x in re.findall(r"^v\(k\) = (\S+)", open(os.path.join(OUT, f"tlv_{t}.log")).read(), re.M)]
    temps = [-40, 0, 25, 70, 90, 125]
    vref = vt[2]
    # Imin and Zka: sweep IKA at VKA = Vref
    run(["IK 0 k 1m", X("k", "0", "k"), ".control", "dc IK 1u 100m 1u", f"wrdata tli_{t}.txt v(k)", ".endc"], f"tli_{t}")
    d = np.loadtxt(os.path.join(OUT, f"tli_{t}.txt")); i, v = d[:, 0], d[:, 1]
    imin = float(i[np.argmax(v > vref - 5e-3)])          # first current within 5 mV of the 10 mA value
    zka = float((np.interp(100e-3, i, v) - np.interp(1e-3, i, v)) / 99e-3)
    # Iref (R1 = 10 k from cathode to ref, R2 open) and dVref/dVKA (divider sets VKA = 10 V)
    r = run(["IK 0 k 10m", "R1 k r 10k", X("k", "0", "r"), ".control", "op", "print v(k) v(r)", ".endc"], f"tlr_{t}")
    iref = (r["v(k)"] - r["v(r)"]) / 10e3
    r = run(["IK 0 k 10m", "R1 k r 30.08k", "R2 r 0 10k", X("k", "0", "r"), ".control", "op", "print v(k) v(r)", ".endc"],
            f"tld_{t}")
    ratio = (r["v(r)"] - vref) / (r["v(k)"] - vref) * 1e3
    # small-signal check: does the model have any frequency dependence? |Z| at 1 kHz vs 1 MHz
    run(["IK 0 k DC 10m AC 1", X("k", "0", "k"), ".control", "ac dec 5 1k 1Meg", f"wrdata tlz_{t}.txt v(k)", ".endc"],
        f"tlz_{t}")
    d = np.loadtxt(os.path.join(OUT, f"tlz_{t}.txt")); z = np.hypot(d[:, 1], d[:, 2])
    v070 = [vv for tt, vv in zip(temps, vt) if 0 <= tt <= 70]
    return dict(vref=vref, vref_vs_t=dict(zip(temps, vt)), dev_0_70_mV=(max(v070) - min(v070)) * 1e3,
                dev_m40_125_mV=(max(vt) - min(vt)) * 1e3, imin_mA=imin * 1e3, zka=zka, iref_uA=iref * 1e6,
                dvref_dvka_mV_V=ratio, z1k=float(z[0]), z1M=float(z[-1]))


# ------------------------------------------------------------------ diodes
def diodes():
    res = {}
    for m in ("D1N4148", "1N4148W"):
        vals = {}
        for tt in (25, 75):
            run(["ID 0 a 1m", f"D1 a 0 {m}", ".control", f"option temp = {tt}", "dc ID 0.1m 20m 0.1m",
                 f"wrdata dio_{m}_{tt}.txt v(a)", ".endc"], f"dio_{m}_{tt}")
            d = np.loadtxt(os.path.join(OUT, f"dio_{m}_{tt}.txt"))
            vals[tt] = {ia: float(np.interp(ia, d[:, 0], d[:, 1])) for ia in (1e-3, 2e-3, 10e-3)}
        res[m] = dict(vf_1mA=vals[25][1e-3], vf_2mA=vals[25][2e-3], vf_10mA=vals[25][10e-3],
                      tc_2mA_mV_K=(vals[75][2e-3] - vals[25][2e-3]) / 50 * 1e3)
    return res


def fmt(v, unit, scale=1.0, nd=3):
    return "-" if v is None else f"{v/scale:.{nd}g} {unit}"


if __name__ == "__main__":
    only = sys.argv[1:] or ["bjt", "opamp", "tl431", "diode"]
    res = {}
    if "bjt" in only: res["bjt"] = check_bjts()
    if "opamp" in only: res["opamp"] = check_opamps()
    if "tl431" in only: res["tl431"] = {n: tl431(n, i) for n, i in TL431S.items()}
    if "diode" in only: res["diode"] = diodes()
    json.dump(res, open(os.path.join(OUT, "model_check.json"), "w"), indent=1)
    if "tl431" in res:
        print("TL431 model check  [SLKOR TL431 typ/max | TI TLA431 typ/max]")
        for k, (sl, tla) in TL431_DS.items():
            print(f"  {k:16s} " + "  ".join(f"{n.split()[0]}={r[k]:.4g}" for n, r in res["tl431"].items())
                  + f"   [{sl} | {tla}]")
        for n, r in res["tl431"].items():
            print(f"  {n}: dev -40..125 C {r['dev_m40_125_mV']:.1f} mV; |Z| 1 kHz {r['z1k']:.3f} ohm, 1 MHz {r['z1M']:.3f} ohm")
    if "diode" in res:
        for n, r in res["diode"].items():
            print(f"{n:8s} VF 1 mA {r['vf_1mA']:.3f} V, 2 mA {r['vf_2mA']:.3f} V, 10 mA {r['vf_10mA']:.3f} V, "
                  f"TC at 2 mA {r['tc_2mA_mV_K']:.2f} mV/K")
    if "bjt" in res:
      print("BJT                hFE (VCE, IC) [datasheet]                                  VBE      fT        Cob@10V Cob@28V")
      for n, r in res["bjt"].items():
        hs = "; ".join(f"{h['hfe']:.0f}@{h['ic']*1e3:g}mA[{h['min'] or ''}-{h['max'] or ''}]"
                       f"{'' if h['ok'] is None else ('ok' if h['ok'] else ' FAIL')}" for h in r["hfe"])
        print(f"{n:10s} {hs:65s} {r['hfe'][1]['vbe']:.3f} V  {fmt(r['fT'], 'MHz', 1e6)}"
              f"{'' if r.get('fT_ok') is None else (' ok' if r['fT_ok'] else ' FAIL')}  "
              f"{r['cob10']*1e12:.1f} pF{'' if r.get('cob10_ok') is None else (' ok' if r['cob10_ok'] else ' FAIL')}"
              f"  {r['cob28']*1e12:.1f} pF  ds={r['datasheet'] or 'missing'}")
    if "opamp" in res:
      print("\nOp-amp          Vos       Ib        Iq       GBW       en@1k       SR+/SR-    [datasheet typ]")
      for n, r in res["opamp"].items():
        t = r["typ"]
        print(f"{n:14s} {r['vos']*1e3:7.3f} mV {fmt(r['ib'], 'nA', 1e-9)} {r['iq']*1e3:5.2f} mA {r['gbw']/1e6:6.2f} MHz "
              f"{r['en']:6.2f} nV/rtHz {r['sr_rise']:5.1f}/{r['sr_fall']:5.1f}  "
              + (f"[Vos<={t['vos_max']*1e3:g} mV, Ib {t['ib']*1e9:g} nA, Iq {t['iq']*1e3:g} mA, GBW {t['gbw']/1e6:g} MHz, "
                 f"en {t['en']:g}, SR {t['sr']:g}]" if t else f"[ds missing]"))
