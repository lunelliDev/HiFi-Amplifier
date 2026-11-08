"""Stage 4 (power amplifier) netlist builder and ngspice runner.

Topology follows simulations/qucs/AB_Amplifier_Design.sch (Qucs-S prototype) with the decisions of the hardware
documents: +/-28 V rails, 450 mA idle, x20 gain. Every option studied in the report is a key of CFG.
"""
import os, re, subprocess, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.normpath(os.path.join(HERE, "..", "models"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

BASE = dict(
    vcc=28.0,
    re=220.0,            # input-pair emitter degeneration per side (0 = prototype)
    rm=470.0,            # current-mirror emitter resistors (0 = prototype)
    rf=2200.0, ri=115.0, clead=1.5e-12,
    bias="two",          # "two" = BD139 x4 + TL431 (Rev. 0.3.5); "plain" = single multiplier (Rev. 2.0)
    r1=3000.0, r2=1000.0, rb=4700.0,   # two-part network (r2 = 910 + trimmer, set by calibration)
    r1p=10000.0, r2p=650.0,            # plain multiplier (r2p set by calibration)
    rde=470.0,           # resistor between driver emitters (R10)
    coupling="dc",       # "dc" (Ri to ground, loop/THD studies), "caps", "servo_esp", "servo_rev2"
    rin=22000.0, cin=10e-6, ci=2200e-6, rinj=22000.0,
    infilt=True,         # 220 ohm + 2.7 nF input stopper / low-pass
    rsrc=47.0,           # output buffer isolation resistor driving Stage 4
    rl=8.0, thiele=True,
    vos_ltp=0.0, vos_servo=0.0, vin_dc=0.0,
    ths=25.0, tj=25.0, tsense=25.0, tair=25.0, tdrv=25.0,
    loopinj=False,
)


def netlist(c, source, analysis):
    """Return the netlist text for configuration c, input source line and analysis/control text."""
    re_ = max(c["re"], 1e-3); rm = max(c["rm"], 1e-3)
    lines = [f"* Stage 4 study", f".include {MODELS}/all.lib",
             ".options temp=25 tnom=25 reltol=1e-5 abstol=1e-12 vntol=1e-7 itl1=500 itl4=200",
             f"VCC vcc 0 {c['vcc']}", f"VEE vee 0 {-c['vcc']}",
             # input: buffer (47 ohm) -> optional coupling capacitor -> Rin -> stopper/low-pass -> LTP base
             source,
             f"Rsrc vin src {c['rsrc']}"]
    if c["coupling"] == "caps":
        lines += [f"Cin src ina {c['cin']}", f"Rin ina 0 {c['rin']}"]
    else:
        lines += ["Vcpl src ina 0", f"Rin ina 0 {c['rin']}"]
    if c["infilt"]:
        lines += ["Rst ina bin 220", "Cst bin 0 2.7n"]
    else:
        lines += ["Rst ina bin 1m"]
    T = c
    lines += [
        # upper diode string: VCC - D1 - D2 - alb - D3 - albc - R3 - 0
        f"D1 vcc d1 D1N4148 temp={T['tair']}", f"D2 d1 alb D1N4148 temp={T['tair']}",
        f"D3 alb albc D1N4148 temp={T['tair']}", "R3 albc 0 10k",
        # tail current source (R2 = 330 ohm) and input pair
        "R2 vcc et 330", f"QT tail alb et BC556A temp={T['tair']}",
        f"VOS bin bin2 {c['vos_ltp']}",
        f"Q2 vas bin2 e2 BC556A temp={T['tair']}", f"RE2 e2 tail {re_}",
        f"Q3 mir fb e3 BC556A temp={T['tair']}", f"RE3 e3 tail {re_}",
        # current mirror
        f"QM1 vas mir em1 BC546A temp={T['tair']}", f"RM1 em1 vee {rm}",
        f"QM2 mir mir em2 BC546A temp={T['tair']}", f"RM2 em2 vee {rm}",
        # lower diode string for the VAS cascode base
        "R7 0 cb 10k", f"D6 cb d5 D1N4148 temp={T['tair']}", f"D5 d5 d4 D1N4148 temp={T['tair']}",
        f"D4 d4 vee D1N4148 temp={T['tair']}",
        # VAS + cascode, current source + cascode
        f"QV vc vas ev BC546A temp={T['tair']}", "R4 ev vee 68",
        f"QVC ovas cb vc BC546A temp={T['tair']}",
        "R5 vcc eu 100", f"QU cu alb eu BC556A temp={T['tair']}",
        f"QUC top albc cu BC556A temp={T['tair']}",
        # Miller compensation (C6 + R17)
        "C6 vas cz 47p", "R17 cz ovas 330",
    ]
    if c["bias"] == "two":
        lines += [f"QB top bb mid BD139 temp={T['tsense']}", f"R1B top bb {c['r1']}", f"R2B bb mid {c['r2']}",
                  "XTL mid ovas tref TL431", "RA mid tref 10k", f"RB tref ovas {c['rb']}"]
    else:
        lines += [f"QB top bb ovas BD139 temp={T['tsense']}", f"R1B top bb {c['r1p']}", f"R2B bb ovas {c['r2p']}"]
    lines += [
        # drivers (MJE15032/33), R10, gate stoppers, MOSFETs, source resistors
        f"QDN vcc top en MJE15032 temp={T['tdrv']}", f"RDE en ep {c['rde']}",
        f"QDP vee ovas ep MJE15033 temp={T['tdrv']}",
        "R11 en gn 220", "R12 ep gp 220",
        "VDN vcc dn 0", f"MN dn gn sn sn IRFP240 temp={T['tj']}", "R13 sn outs 0.33",
        "VDP vee dp 0", f"MP dp gp sp sp IRFP9240 temp={T['tj']}", "R14 sp outs 0.33",
        # Zobel, Thiele, load
        "R15 outs zb 10", "C2 zb 0 100n",
    ]
    if c["thiele"]:
        lines += ["RTH outs spk 10", "LTH outs spk 1.5u"]
    else:
        lines += ["VTH outs spk 0"]
    lines += [f"RL spk 0 {c['rl']}"]
    # feedback network (optionally broken by a series voltage source for loop-gain measurement)
    if c["loopinj"]:
        lines += ["VINJ fbtop outs DC 0 AC 1"]
    else:
        lines += ["VINJ fbtop outs DC 0"]
    lines += [f"RF fbtop fb {c['rf']}", f"CL fbtop fb {c['clead']}"]
    if c["coupling"] == "caps":
        lines += [f"RI fb rib {c['ri']}", f"CI rib 0 {c['ci']}"]
    else:
        lines += [f"RI fb 0 {c['ri']}"]
    if c["coupling"] == "servo_esp":
        # ESP non-inverting integrator, injected at the feedback node
        lines += ["RS5 outs svp 2.2Meg", "CS3 svp 0 100n", "RS6 svn 0 2.2Meg", "CS2 sv svn 100n",
                  f"XSV svp svn sv OPAMP PARAMS: vos={c['vos_servo']}", f"RINJ sv fb {c['rinj']}"]
    elif c["coupling"] == "servo_rev2":
        # Rev. 2.0 text: inverting integrator (1 Meg, 1 uF) injected at the inverting input
        lines += ["RS outs svn 1Meg", "CS sv svn 1u",
                  f"XSV 0 svn sv OPAMP PARAMS: vos={c['vos_servo']}", f"RINJ sv fb {c['rinj']}"]
    lines += [analysis, ".end"]
    return "\n".join(lines)


def run(text, tag):
    path = os.path.join(OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    res = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=OUT, timeout=3600)
    log = res.stdout + res.stderr
    with open(os.path.join(OUT, tag + ".log"), "w") as f:
        f.write(log)
    if re.search(r"(?i)\berror\b|singular|timestep too small|no convergence", log):
        raise RuntimeError(f"ngspice problem in {tag}: see out/{tag}.log")
    return log


def wrdata(fname, ncols):
    """Read an ngspice wrdata file (pairs of x/y columns; complex values as re im)."""
    d = np.loadtxt(os.path.join(OUT, fname))
    return d


def cfg(**kw):
    c = dict(BASE); c.update(kw); return c


# ---------------------------------------------------------------- operating point / calibration
def idle_current(c, tag):
    an = "\n".join([".control", "op", "print i(VDN) i(VDP) v(outs) v(top,ovas) v(en,ep) v(vcc,et) v(vcc,eu)",
                    ".endc"])
    log = run(netlist(c, "VIN vin 0 DC {}".format(c["vin_dc"]), an), tag)
    vals = dict(re.findall(r"(\S+) = (\S+)", log))
    return {k: float(v) for k, v in vals.items()}


def calibrate(c, tag, target=0.45):
    """Find the trimmer/ratio resistor that gives the target idle current at the given temperatures."""
    if c["bias"] == "two":
        name, lo, hi, key = "R2B", 600.0, 1500.0, "r2"
    else:
        name, lo, hi, key = "R2B", 300.0, 1500.0, "r2p"
    an = "\n".join([".control", f"dc {name} {lo} {hi} 1", "wrdata " + tag + "_cal.txt i(VDN)", ".endc"])
    run(netlist(c, "VIN vin 0 DC 0", an), tag)
    d = wrdata(tag + "_cal.txt", 2)
    r, i = d[:, 0], np.abs(d[:, 1])
    # idle current falls as R2 rises (multiplication 1+R1/R2 falls); use the conducting region only
    ok = i > 0.05
    r, i = r[ok], i[ok]
    if not (i.min() <= target <= i.max()):
        raise ValueError(f"{tag}: {target} A not reachable ({i.min():.3f}..{i.max():.3f} A)")
    order = np.argsort(i)
    val = float(np.interp(target, i[order], r[order]))
    c2 = dict(c); c2[key] = val
    return c2


RB_E24 = [7500, 6200, 5600, 5100, 4700, 4300, 3900, 3600, 3300]


def calibrate_two(c, tag, target=0.45):
    """Select-on-test: choose the E24 Rb that puts R2 (910 + 0..200 ohm trimmer) nearest mid-travel."""
    best = None
    for rb in RB_E24:
        try:
            c2 = calibrate(dict(c, rb=float(rb)), f"{tag}_rb{rb}", target)
        except ValueError:
            continue
        score = abs(c2["r2"] - 1010.0)
        if best is None or score < best[0]:
            best = (score, c2)
    if best is None:
        raise ValueError(f"{tag}: no Rb gives {target} A")
    return best[1]
