"""Which operating-point variant of the parametric-EQ cascade converges with the TI models? (diagnostic)
Run: python design/peq_op_probe.py   (from simulations/frontend). Each variant: one 'op' with a 120 s limit.
Writes out/stages/peq_c/op_probe.json."""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VARIANTS = [("leak1G_opa1642", "1e9", "OPA164x"), ("leak100M_opa1642", "1e8", "OPA164x"),
            ("leak10M_opa1642", "1e7", "OPA164x"), ("leak1G_opa1612", "1e9", "OPA161x"),
            ("leak100M_opa1612", "1e8", "OPA161x"), ("leak10M_opa1612", "1e7", "OPA161x")]
code = r'''
import os, sys, run_peq_c as p
tag = sys.argv[1]
text = p.netlist(p.flat(), "op\nprint v(out) v(y_0) v(lp_0) v(bp_2) v(hp_4)")
try:
    p.sim(text, tag, 120); print("CONVERGED")
except Exception as e:
    print("FAILED", type(e).__name__)
'''
res = {}
for name, leak, ophi in VARIANTS:
    env = dict(os.environ, PEQ_CLEAK=leak, PEQ_OP_HI=ophi)
    t0 = time.monotonic()
    r = subprocess.run([sys.executable, "-c", code, f"probe_{name}"], capture_output=True, text=True, env=env,
                       cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = (r.stdout + r.stderr).strip().splitlines()
    res[name] = dict(result=next((l for l in out if l.startswith(("CONVERGED", "FAILED"))), out[-1] if out else "?"),
                     seconds=round(time.monotonic() - t0, 1))
    print(name, res[name], flush=True)
json.dump(res, open("out/stages/peq_c/op_probe.json", "w"), indent=1)
