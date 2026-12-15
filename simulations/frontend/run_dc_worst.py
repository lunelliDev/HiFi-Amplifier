"""Worst-case output DC of the two EQs from op-amp offsets (study dc_worst; requested 2026-11-21).

Why: the EQ output DC reaches the Stage 4 input through the pad (/4) and the volume control; HW-PA-005 allows
+/-50 mV there (the Stage 4 servo range is ~+/-65 mV). Hand bounds: Calculations Rev. 0.81 §15.3 (graphic EQ,
<= 75 / 82 mV at the EQ output) and §16.2 (parametric EQ, <= 152 / 159 mV). No simulation had checked them.

Method (superposition, DC operating points, behavioural op-amps OPB: Aol 3.16e6, so the DC gains are those of the
circuit): every op-amp instance gets a voltage source in series with its + input (V_os) and current sources drawing
I_b from its + and - inputs. Each source is set alone to a unit value (1 mV, 1 nA) and the EQ output DC is read;
the sensitivities S_k (output mV per unit) then give
  worst case   = sum_k |S_k| * max_k     (all offsets adding; I_b+ and I_b- taken independent, so slightly pessimistic)
  typical RSS  = sqrt(sum_k (S_k * typ_k)^2)
Datasheet values (docs/datasheets): OPA1612 V_os 0.1 typ / 0.5 max mV, I_b 60 typ / 300 max nA (350 nA over
temperature, DRG note); OPA1642 V_os 1 typ / 3.5 max mV, I_b 2 typ / 20 max pA. Case "hot": OPA1612 V_os 0.6 mV
(0.5 mV + 4 uV/degC x 25 degC), I_b 350 nA; OPA1642 V_os 3.5 mV (no maximum drift in its datasheet), I_b 0.12 nA.
The EQ input is grounded (DC 0): the preamp's own DC (<= 5 / 12 mV, Calc §5.5) passes with the gain printed as
"input_dc_gain" (a 1 mV input source run) and is added by hand.

Graphic EQ: run_geq_cas.netlist (E24 values, slider 20 kOhm, Q 1.0, no DC pilot, no wiper capacitor = Rev. 0.81),
settings flat / all boost / all cut. Parametric EQ: run_peq_c.netlist (Rev. 0.78 values, leak 100 MOhm), settings
tf 0 / 0.5 / 1 x tq 0 / 1, gains at the detent; plus tf 0 with all gains at full boost and at full cut.
Results: out/stages/dc_worst/summary.json. Run: python run_dc_worst.py   (env DC_N parallel jobs, default 8)
"""
import json, math, os, re, subprocess, sys
from multiprocessing import Pool

os.environ.setdefault("GEQ_VALUES", "e24")
os.environ.setdefault("GEQ_SLIDER", "20e3")
os.environ["GEQ_PILOT"] = "0"
os.environ.setdefault("GEQ_CAS_QS", "1.0")

import run_geq_cas as g
import run_peq_c as p
import frontend as fe
import run_stages as rs

OUTD = rs.use("dc_worst")
NPAR = int(os.environ.get("DC_N", "8"))
TIMEOUT = 120

OPA1612 = dict(vos_typ=0.1, vos_max=0.5, ib_typ=60.0, ib_max=300.0, vos_hot=0.6, ib_hot=350.0)       # mV, nA
OPA1642 = dict(vos_typ=1.0, vos_max=3.5, ib_typ=0.002, ib_max=0.020, vos_hot=3.5, ib_hot=0.12)

OPMODELS = ("OPB", "OPA161x", "OPA1642B", "OPA164x")


def part_of(name, eq):
    """datasheet set of an op-amp instance by its name in the netlist."""
    if eq == "geq":
        return OPA1612 if name.startswith("XA") else OPA1642      # XA* summing OPA1612, XB* band-pass OPA1642
    return OPA1612 if (name.startswith("XA0_") or name == "XAO") else OPA1642   # PEQ: A0 + re-inverter OPA1612


def instrument(text):
    """add V_os / I_b sources at every op-amp instance; returns text and the list of (op name, kind, source name)."""
    out, srcs = [], []
    for line in text.split("\n"):
        t = line.split()
        if t and t[0].upper().startswith("X") and t[-1] in OPMODELS and len(t) == 7 and not line.startswith(".subckt"):
            name, inp, inn = t[0], t[1], t[2]
            pin = f"pos_{name}"
            t[1] = pin
            out.append(" ".join(t))
            out.append(f"VOS_{name} {pin} {inp} DC 0")
            out.append(f"IBP_{name} {pin} 0 DC 0")
            out.append(f"IBN_{name} {inn} 0 DC 0")
            srcs += [(name, "vos", f"VOS_{name}"), (name, "ibp", f"IBP_{name}"), (name, "ibn", f"IBN_{name}")]
        else:
            out.append(line)
    return "\n".join(out), srcs


def set_source(text, src, value):
    return re.sub(rf"^({re.escape(src)} \S+ \S+) DC 0$", rf"\1 DC {value}", text, count=1, flags=re.M)


def op_out(text, tag):
    path = os.path.join(fe.OUT, tag + ".cir")
    with open(path, "w") as f:
        f.write(text)
    r = subprocess.run(["ngspice", "-b", path], capture_output=True, text=True, cwd=fe.OUT, timeout=TIMEOUT)
    log = r.stdout + r.stderr
    m = re.search(r"^v\(out\)\s*=\s*([-+0-9.eE]+)", log, re.M | re.I)
    if not m or re.search(r"(?i)\berror\b|singular|no convergence", log):
        with open(os.path.join(fe.OUT, tag + ".log"), "w") as f:
            f.write(log)
        return None
    return float(m.group(1)) * 1e3     # mV


def job(args):
    tag, text = args
    try:
        return tag, op_out(text, tag)
    except subprocess.TimeoutExpired:
        return tag, None


def analyse(eq, setting_name, base_text):
    text, srcs = instrument(base_text)
    jobs = [(f"{eq}_{setting_name}_base", text),
            (f"{eq}_{setting_name}_vin1mV", text.replace("VIN vs 0 DC 0", "VIN vs 0 DC 1e-3", 1))]
    for name, kind, src in srcs:
        unit = 1e-3 if kind == "vos" else 1e-9          # 1 mV or 1 nA
        jobs.append((f"{eq}_{setting_name}_{src}", set_source(text, src, unit)))
    with Pool(NPAR) as pool:
        res = dict(pool.map(job, jobs))
    base = res[f"{eq}_{setting_name}_base"]
    failed = [k for k, v in res.items() if v is None]
    if base is None:
        return dict(failed=failed)
    sens = {}
    for name, kind, src in srcs:
        v = res[f"{eq}_{setting_name}_{src}"]
        if v is not None:
            sens[src] = (name, kind, v - base)          # mV per mV (vos) or mV per nA (ib)
    tot = {}
    for case, vk, ik in (("typ", "vos_typ", "ib_typ"), ("max", "vos_max", "ib_max"), ("hot", "vos_hot", "ib_hot")):
        terms = []
        for src, (name, kind, s) in sens.items():
            d = part_of(name, eq)
            terms.append(abs(s) * (d[vk] if kind == "vos" else d[ik]))
        tot[case] = math.sqrt(sum(x * x for x in terms)) if case == "typ" else sum(terms)
    top = sorted(((abs(s) * (part_of(n, eq)["vos_max"] if k == "vos" else part_of(n, eq)["ib_max"]), src)
                  for src, (n, k, s) in sens.items()), reverse=True)[:8]
    vin = res[f"{eq}_{setting_name}_vin1mV"]
    return dict(base_mv=base, input_dc_gain=None if vin is None else (vin - base) / 1.0,
                typ_rss_mv=tot["typ"], worst_mv=tot["max"], worst_hot_mv=tot["hot"],
                largest_terms_mv=[(src, round(v, 3)) for v, src in top],
                n_sources=len(srcs), failed=failed,
                sens={src: dict(op=n, kind=k, s=round(s, 6)) for src, (n, k, s) in sens.items()})


def main():
    summ = dict(config=dict(geq="E24, slider 20k, Q 1.0, no pilot / no C_W (Rev. 0.81), behavioural op-amps",
                            peq="Rev. 0.78 values, leak 100 MOhm, behavioural op-amps", opa1612=OPA1612, opa1642=OPA1642))
    # graphic EQ
    for nm, a in (("flat", [0.5] * 10), ("all_boost", [1.0] * 10), ("all_cut", [0.0] * 10)):
        txt = g.netlist(1.0, a, "op\nprint v(out)", source="VIN vs 0 DC 0", behav=True)
        summ[f"geq_{nm}"] = analyse("geq", nm, txt)
        print(f"[geq {nm}] done", flush=True)
    # parametric EQ
    cases = [(f"tf{tf}_tq{tq}", p.setting({i: dict(a=0.5, tf=tf, tq=tq) for i in range(5)}))
             for tf in (0.0, 0.5, 1.0) for tq in (0.0, 1.0)]
    cases += [("tf0_all_boost", p.setting({i: dict(a=1.0, tf=0.0, tq=0.5) for i in range(5)})),
              ("tf0_all_cut", p.setting({i: dict(a=0.0, tf=0.0, tq=0.5) for i in range(5)}))]
    for nm, st in cases:
        txt = p.netlist(st, "op\nprint v(out)", source="VIN vs 0 DC 0", behav=True)
        summ[f"peq_{nm}"] = analyse("peq", nm, txt)
        print(f"[peq {nm}] done", flush=True)
    with open(os.path.join(OUTD if os.path.isdir(OUTD) else fe.OUT, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    with open(os.path.join(fe.OUT, "summary.json"), "w") as f:
        json.dump(summ, f, indent=1)
    print("written", os.path.join(fe.OUT, "summary.json"))


if __name__ == "__main__":
    main()
