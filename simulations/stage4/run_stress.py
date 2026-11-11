"""Component stresses of the final Stage 4 design (CR-24: the round-3 recommended design) for the rating checks of
Hardware Design Calculations section 14. Rails at 28.5 V (HW-PSU-021 upper limit), parts at 25 C, bias trimmed to
450 mA at 28 V. Cases: idle; 1 kHz sine at the 1 % clipping point into 4 ohm and 8 ohm; 20 kHz rated 20 W / 4 ohm;
1 kHz hard clipping into 4 ohm with 3.0 V peak at the buffer input (above the 2.8 V peak maximum of HW-IN-003 +
12 dB boost through the -12 dB pad at full volume). Writes out/stress/summary.json.
Run: python run_stress.py"""
import os, sys, re, json
for _k, _v in dict(R3_REC="t100_r2k2", R3_FB="1000,1000,52.3,3.3e-12", R3_R10="2200", R3_FILT="1").items():
    os.environ.setdefault(_k, _v)     # the CR-24 design
import numpy as np
import stage4 as s
import run_round3 as r3
s.OUT = os.path.join(s.HERE, "out", "stress"); os.makedirs(s.OUT, exist_ok=True)

MULT = {"meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "p": 1e-12, "g": 1e9}
def val(x):
    m = re.match(r"^([0-9.eE+-]+)([a-zA-Z]*)$", x)
    if not m:
        return None
    v = float(m.group(1)); suf = m.group(2).lower()
    for k in ("meg", "k", "m", "u", "n", "p", "g"):
        if suf.startswith(k):
            return v * MULT[k]
    return v

c0 = r3.rec()                       # trimmed to 450 mA at 28 V, 25 C, 8 ohm
print("trim:", {k: c0[k] for k in ("r2", "rb")})

def elements(text):
    R, C = {}, {}
    for ln in text.splitlines():
        t = ln.split()
        if len(t) >= 4 and t[0][0] in "RrCc" and not t[0].upper().startswith("CLOAD"):
            v = val(t[3])
            if v is None:
                continue
            (R if t[0][0] in "Rr" else C)[t[0].upper()] = (t[1], t[2], v)
    return R, C

CASES = {
    "idle_28.5": dict(vcc=28.5, rl=8.0, src="VIN vin 0 DC 0", f=1e3),
    "1k_4ohm_1pc_28.5": dict(vcc=28.5, rl=4.0, src="VIN vin 0 SIN(0 1.04 1k)", f=1e3),
    "1k_8ohm_1pc_28.5": dict(vcc=28.5, rl=8.0, src="VIN vin 0 SIN(0 1.10 1k)", f=1e3),
    "20k_4ohm_20W_28.5": dict(vcc=28.5, rl=4.0, src="VIN vin 0 SIN(0 0.655 20k)", f=20e3),
    "1k_4ohm_hardclip_28.5": dict(vcc=28.5, rl=4.0, src="VIN vin 0 SIN(0 3.0 1k)", f=1e3),
}
res = {}
for name, k in CASES.items():
    c = dict(c0, vcc=k["vcc"], rl=k["rl"], drvprobe=True)
    probe = s.netlist(c, k["src"], ".end")
    R, C = elements(probe)
    nodes = sorted({n for d in (R, C) for (a, b, _) in d.values() for n in (a, b) if n != "0"} |
                   {"vcc", "vee", "top", "ovas", "mid", "bb", "tref", "en", "ep", "gn", "gp", "sn", "sp", "outs",
                    "vas", "mir", "e2", "e3", "tail", "et", "eu", "cu", "vc", "ev", "em1", "em2", "alb", "albc", "cb",
                    "sv", "svp", "svn", "fb"})
    per = 1.0 / k["f"]
    tstop = 6e-3 if k["f"] < 5e3 else 2e-3
    tstart = tstop - (2 * per if k["f"] < 5e3 else 10 * per)
    vec = " ".join(f"v({n})" for n in nodes) + " i(VDN) i(VDP) i(VIDN) i(VIDP)"
    if name.startswith("idle"):
        an = f".control\nop\nwrdata {name}.txt {vec}\n.endc"
    else:
        an = f".control\ntran 0.2u {tstop} {tstart} 0.2u\nwrdata {name}.txt {vec}\n.endc"
    s.run(s.netlist(c, k["src"], an), name)
    d = np.loadtxt(os.path.join(s.OUT, name + ".txt"))
    if d.ndim == 1:
        d = d[None, :]
    cols = nodes + ["I_VDN", "I_VDP", "I_VIDN", "I_VIDP"]
    V = {n: d[:, 2 * i + 1] for i, n in enumerate(cols)}
    V["0"] = np.zeros(len(d))
    out = {"R": {}, "C": {}, "Q": {}}
    for nm, (a, b, r) in R.items():
        u = V[a] - V[b]
        out["R"][nm] = dict(value=r, p_avg=float(np.mean(u ** 2) / r), p_peak=float(np.max(u ** 2) / r),
                            v_peak=float(np.max(np.abs(u))))
    for nm, (a, b, cv) in C.items():
        u = V[a] - V[b]
        out["C"][nm] = dict(value=cv, v_peak=float(np.max(np.abs(u))), v_min=float(np.min(u)), v_max=float(np.max(u)))
    def bjt(nm, vce, ic):
        out["Q"][nm] = dict(vce_max=float(np.max(np.abs(vce))), ic_max=float(np.max(np.abs(ic))),
                            p_avg=float(np.mean(np.abs(vce * ic))))
    I = lambda a, b, r: (V[a] - V[b]) / r
    vf = "vccf"; nf = "veef"
    bjt("QT 2N5401 tail", V["et"] - V["tail"], I(vf, "et", 330))
    bjt("QU 2N5401 VAS CCS", V["eu"] - V["cu"], I(vf, "eu", 100))
    bjt("QUC 2N5401 cascode", V["cu"] - V["top"], I(vf, "eu", 100))
    bjt("QV 2N5551 VAS", V["vc"] - V["ev"], I("ev", nf, 68))
    bjt("QVC 2N5551 cascode", V["ovas"] - V["vc"], I("ev", nf, 68))
    bjt("Q2 DMMT5401 input", V["e2"] - V["vas"], I("e2", "tail", R["RE2"][2]))
    bjt("Q3 DMMT5401 feedback", V["e3"] - V["mir"], I("e3", "tail", R["RE3"][2]))
    bjt("QM1 DMMT5551 mirror out", V["vas"] - V["em1"], I("em1", nf, R["RM1"][2]))
    bjt("QM2 DMMT5551 mirror diode", V["mir"] - V["em2"], I("em2", nf, R["RM2"][2]))
    bjt("QB BD139 multiplier", V["top"] - V["mid"], I("eu", vf, -100) - I("top", "bb", R["R1B"][2]))
    i_ra = I("mid", "tref", 1e4)
    bjt("TLA431 (K-A)", V["mid"] - V["ovas"], I(vf, "eu", 100) - i_ra)
    bjt("QDN TTC004B driver", V["vcc"] - V["en"], V["I_VIDN"])
    bjt("QDP TTA004B driver", V["ep"] - V["vee"], V["I_VIDP"])
    bjt("MN IRFP240", V["vcc"] - V["sn"], V["I_VDN"])
    bjt("MP IRFP9240", V["sp"] - V["vee"], V["I_VDP"])
    out["vout_peak"] = float(np.max(np.abs(V["outs"])))
    out["rails"] = dict(vcc=float(np.mean(V["vcc"])), vccf=float(np.mean(V[vf])), veef=float(np.mean(V[nf])))
    res[name] = out
    print(name, "vout_peak", round(out["vout_peak"], 2))

json.dump(dict(trim={k: c0[k] for k in ("r2", "rb")}, cases=res), open(os.path.join(s.OUT, "summary.json"), "w"), indent=1)
