"""Extra plots built from out/summary.json and a few short re-runs."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stage4 as s
import run_studies as R

S = json.load(open(os.path.join(s.OUT, "summary.json")))
P = R.PLOTS

# 04: THD against R_E at 1 kHz and 20 kHz (10 W / 8 ohm), option A; R_E = 0 oscillates
fig, ax = plt.subplots()
res = [100, 150, 220]
for name, mk, lab in (("1k_10W_8", "o-", "1 kHz, 10 W / 8 Ω"), ("20k_10W_8", "s-", "20 kHz, 10 W / 8 Ω")):
    ax.semilogy(res, [S["thd"][f"thd_A_{r}_{name}"]["thd"] for r in res], mk, label=lab)
ax.axhline(0.005, color="k", ls="--", lw=.8); ax.text(222, 0.0055, "REQ-07: 0.005 % (1 kHz)", ha="right", fontsize=8)
ax.axhline(0.01, color="tab:red", ls=":", lw=1); ax.text(222, 0.011, "HW-DIST-002: 0.01 % (20 Hz–20 kHz)", ha="right", fontsize=8, color="tab:red")
ax.set_xlabel("Input-pair emitter degeneration R_E (Ω)"); ax.set_ylabel("THD, harmonics 2–10 (%)")
ax.set_title("Stage 4 THD against R_E (option A, MJE drivers). R_E = 0 oscillates at 0.76 MHz: not plotted")
ax.legend(fontsize=8); ax.set_xticks(res)
R.save(fig, "04_thd.png")

# 09: thermal multiplication ratio
fig, ax = plt.subplots()
for sensor, mk in (("heatsink", "o-"), ("body", "s-")):
    rows = sorted(S["thermal_ratio"][sensor], key=lambda r: r["n"])
    n = [r["n"] for r in rows]
    ax.plot(n, [r["iq_45"] for r in rows], mk, label=f"sensor on {('MOSFET body' if sensor=='body' else 'heatsink')}, heatsink 45 °C (25 °C room)")
    ax.plot(n, [r["iq_55"] for r in rows], mk, mfc="none", ls="--", label=f"sensor on {('MOSFET body' if sensor=='body' else 'heatsink')}, heatsink 55 °C (35 °C room)")
ax.axhspan(405, 495, color="green", alpha=.12, label="450 mA ± 10 %")
ax.set_xlabel("Thermal multiplication of the BD139 stage, n = 1 + R1/R2")
ax.set_ylabel("Warm idle current (mA), set to 450 mA cold")
ax.set_title("Choosing n: idle current after warm-up (R10 = 1.5 kΩ, TL431 flat part)")
ax.legend(fontsize=7.5)
R.save(fig, "09_thermal_ratio.png")

# 10: positive slew with MJE driver vs a low-Cob driver (Cjc 15 pF), input low-pass off
base = R.calibrated(rf=2200.0, ri=115.0, clead=1.5e-12)
lib = os.path.join(s.MODELS, "transistors.lib"); orig = open(lib).read()
fig, ax = plt.subplots()
for label, txt in (("MJE15032/33 (Cob ≈ 300 pF)", orig),
                   ("low-Cob driver (Cob 15 pF, TTC004B class)", orig.replace("Cjc=3.00108e-10", "Cjc=15p").replace("Cjc=3.00101e-10", "Cjc=15p"))):
    open(lib, "w").write(txt)
    try:
        s.run(s.netlist(dict(base, infilt=False), "VIN vin 0 PULSE(-0.7 0.7 10u 1n 1n 25u 50u)",
                        ".control\ntran 2n 80u 0 2n\nlinearize v(outs)\nwrdata slew_drv.txt v(outs)\n.endc"), "slew_drv")
        d = s.wrdata("slew_drv.txt", 0); sr = np.diff(d[:, 1]) / np.diff(d[:, 0]) / 1e6
        ax.plot(d[:, 0] * 1e6, d[:, 1], label=f"{label}: +{sr.max():.0f} / −{-sr.min():.0f} V/µs")
    finally:
        open(lib, "w").write(orig)
ax.set_xlim(9, 13); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Output (V)")
ax.set_title("Rising edge: the driver's base–collector capacitance limits positive slew (input low-pass off)")
ax.legend(fontsize=8)
R.save(fig, "10_driver_slew.png")
print("plots done")
