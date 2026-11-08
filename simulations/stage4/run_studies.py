"""Run the Stage 4 studies, write plots to plots/ and numbers to out/summary.json."""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import stage4 as s

PLOTS = os.path.join(s.HERE, "plots"); os.makedirs(PLOTS, exist_ok=True)
SUMMARY = os.path.join(s.OUT, "summary.json")
summary = json.load(open(SUMMARY)) if os.path.exists(SUMMARY) else {}
FB = {"A": dict(rf=2200.0, ri=115.0, clead=1.5e-12, rinj=22000.0, ci=2200e-6, label="Rf 2.2 kΩ / Ri 115 Ω"),
      "B": dict(rf=1000.0, ri=52.3, clead=3.3e-12, rinj=10000.0, ci=4700e-6, label="Rf 1 kΩ / Ri 52.3 Ω")}
plt.rcParams.update({"figure.figsize": (8, 4.6), "figure.dpi": 110, "axes.grid": True, "grid.alpha": .35,
                     "font.size": 10, "axes.titlesize": 11})


def save(fig, name):
    fig.tight_layout(); fig.savefig(os.path.join(PLOTS, name)); plt.close(fig)


def fbcfg(key, **kw):
    d = {k: v for k, v in FB[key].items() if k != "label"}; d.update(kw); return s.cfg(**d)


def calibrated(**kw):
    c = s.cfg(**kw)
    return s.calibrate_two(c, "cal") if c["bias"] == "two" else s.calibrate(c, "calp")


def cplx(fname):
    d = s.wrdata(fname, 0)
    f = d[:, 0]; cols = d[:, 1:]
    vals = [cols[:, 2 * k + 1 - 1] + 1j * cols[:, 2 * k + 1] for k in range(0)]  # placeholder
    return f, d


def read_ac(fname, nvec):
    """wrdata of complex vectors: f re1 im1 f re2 im2 ... (ngspice repeats the scale)."""
    d = s.wrdata(fname, 0)
    f = d[:, 0]
    out = [d[:, 3 * k + 1] + 1j * d[:, 3 * k + 2] for k in range(nvec)]
    return f, out


# ------------------------------------------------------------------ 1. loop gain / phase margin
def study_loop():
    base = calibrated()
    res = {}
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for key in ("A", "B"):
        for re_ in (0.0, 100.0, 220.0, 330.0):
            c = dict(base, **{k: v for k, v in FB[key].items() if k != "label"}, re=re_, loopinj=True)
            tag = f"loop_{key}_{int(re_)}"
            an = ".control\nac dec 60 10 200Meg\nwrdata {}.txt v(outs) v(fbtop)\n.endc".format(tag)
            s.run(s.netlist(c, "VIN vin 0 DC 0", an), tag)
            f, (vo, vf) = read_ac(tag + ".txt", 2)
            T = -vo / vf
            mag = 20 * np.log10(np.abs(T)); ph = np.degrees(np.unwrap(np.angle(T)))
            ph = ph - 360 * np.round(ph[0] / 360)
            i = np.where(np.diff(np.sign(mag)) < 0)[0][0]
            fu = float(np.interp(0, [mag[i + 1], mag[i]], [f[i + 1], f[i]]))
            pm = float(180 + np.interp(fu, f, ph))
            j = np.where(ph < -180)[0]
            gm = float(-np.interp(f[j[0]], f, mag)) if len(j) else None
            res[f"{key}_{int(re_)}"] = dict(fu=fu, pm=pm, gm=gm, t_1k=float(np.interp(1e3, f, mag)),
                                             t_20k=float(np.interp(2e4, f, mag)))
            if key == "A":
                a1.semilogx(f, mag, label=f"R_E = {int(re_)} Ω")
                a2.semilogx(f, ph + 180, label=f"R_E = {int(re_)} Ω (PM {pm:.0f}°)")
    a1.axhline(0, color="k", lw=.8); a1.set_ylabel("Loop gain |T| (dB)")
    a1.set_title("Stage 4 loop gain, feedback option A (2.2 kΩ / 115 Ω), MJE15032/33 drivers")
    a2.axhline(0, color="k", lw=.8); a2.set_ylabel("Phase margin curve 180°+∠T (°)")
    a2.set_xlabel("Frequency (Hz)"); a2.set_ylim(-60, 200); a1.legend(); a2.legend(fontsize=8)
    save(fig, "01_loop_gain.png")
    summary["loop"] = res


# ------------------------------------------------------------------ 2. closed-loop response
def study_closed():
    base = calibrated()
    res = {}
    fig, ax = plt.subplots()
    for key in ("A", "B"):
        for re_ in (0.0, 220.0):
            c = dict(base, **{k: v for k, v in FB[key].items() if k != "label"}, re=re_)
            tag = f"cl_{key}_{int(re_)}"
            an = ".control\nac dec 50 1 20Meg\nwrdata {}.txt v(spk)\n.endc".format(tag)
            s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", an), tag)
            f, (v,) = read_ac(tag + ".txt", 1)
            g = 20 * np.log10(np.abs(v)); g1k = float(np.interp(1e3, f, g))
            hi = f[(f > 1e3) & (g < g1k - 3)]
            res[f"{key}_{int(re_)}"] = dict(g1k=g1k, f3=float(hi[0]) if len(hi) else None,
                                             peak=float(g.max() - g1k), g20k=float(np.interp(2e4, f, g) - g1k),
                                             g100k=float(np.interp(1e5, f, g) - g1k))
            ax.semilogx(f, g, label=f"{FB[key]['label']}, R_E {int(re_)} Ω")
    ax.set_ylim(0, 32); ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Gain V(speaker)/V(in) (dB)")
    ax.set_title("Closed-loop response into 8 Ω (input low-pass 220 Ω + 2.7 nF and Thiele included)")
    ax.axvline(1e5, color="grey", ls="--", lw=.8); ax.legend(fontsize=8)
    save(fig, "02_closed_loop.png")
    summary["closed"] = res


# ------------------------------------------------------------------ 3. slew rate / square wave
def study_slew():
    base = calibrated(**{k: v for k, v in FB["A"].items() if k != "label"})
    res = {}
    fig, ax = plt.subplots()
    for re_, filt in ((0.0, False), (220.0, False), (220.0, True)):
        c = dict(base, re=re_, infilt=filt)
        tag = f"slew_{int(re_)}_{int(filt)}"
        src = "VIN vin 0 PULSE(-0.7 0.7 10u 1n 1n 25u 50u)"
        an = (".control\ntran 2n 80u 0 2n\nlinearize v(outs)\nwrdata {}.txt v(outs)\n.endc").format(tag)
        s.run(s.netlist(c, src, an), tag)
        d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
        sr = np.diff(v) / np.diff(t) / 1e6
        res[f"{int(re_)}_{int(filt)}"] = dict(rise=float(sr.max()), fall=float(-sr.min()))
        ax.plot(t * 1e6, v, label=f"R_E {int(re_)} Ω, input low-pass {'on' if filt else 'off'}: "
                                    f"+{sr.max():.0f}/−{-sr.min():.0f} V/µs")
    ax.set_xlim(8, 45); ax.set_xlabel("Time (µs)"); ax.set_ylabel("Output (V)")
    ax.set_title("±14 V square-wave response, 8 Ω (option A)"); ax.legend(fontsize=8)
    save(fig, "03_slew.png")
    summary["slew"] = res


# ------------------------------------------------------------------ 4. THD
def thd_run(c, tag, f0, vpk_out, ncyc_skip, ncyc):
    gain = 1 + c["rf"] / c["ri"]
    amp = vpk_out / gain
    T = 1 / f0; tstop = (ncyc_skip + ncyc) * T; npts = 4096 * ncyc
    step = ncyc * T / npts
    src = f"VIN vin 0 SIN(0 {amp} {f0})"
    an = (".options reltol=1e-6 vntol=1e-8\n.control\n"
          f"tran {step} {tstop} {ncyc_skip*T} {step/2}\nlinearize v(spk)\nwrdata {tag}.txt v(spk)\n.endc")
    s.run(s.netlist(c, src, an), tag)
    d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
    tt = np.linspace(ncyc_skip * T, tstop, npts, endpoint=False)
    v = np.interp(tt, t, v); v = v - v.mean()
    X = np.abs(np.fft.rfft(v)) / (npts / 2)
    h = [X[ncyc * k] for k in range(1, 11)]
    thd = float(np.sqrt(sum(x * x for x in h[1:])) / h[0] * 100)
    return thd, [float(x / h[0]) for x in h], float(h[0])


def study_thd():
    base = calibrated()
    res = {}
    cases = [("1k_10W_8", 1e3, 12.65, 8.0), ("20k_10W_8", 2e4, 12.65, 8.0), ("1k_20W_4", 1e3, 12.65, 4.0),
             ("1k_1W_8", 1e3, 4.0, 8.0)]
    for key in ("A", "B"):
        for re_ in (0.0, 220.0):
            for name, f0, vpk, rl in cases:
                if key == "B" and name != "1k_10W_8":
                    continue
                c = dict(base, **{k: v for k, v in FB[key].items() if k != "label"}, re=re_, rl=rl)
                tag = f"thd_{key}_{int(re_)}_{name}"
                thd, h, a = thd_run(c, tag, f0, vpk, 3, 6)
                res[tag] = dict(thd=thd, harm=h, amp=a)
    summary["thd"] = res
    fig, ax = plt.subplots()
    names = [n for n, *_ in cases]
    x = np.arange(len(names))
    for k, (re_, col) in enumerate(((0.0, "tab:red"), (220.0, "tab:blue"))):
        vals = [res[f"thd_A_{int(re_)}_{n}"]["thd"] for n in names]
        ax.bar(x + (k - .5) * .38, vals, .38, color=col, label=f"R_E {int(re_)} Ω (option A)")
    ax.set_xticks(x, ["1 kHz, 10 W/8 Ω", "20 kHz, 10 W/8 Ω", "1 kHz, 20 W/4 Ω", "1 kHz, 1 W/8 Ω"])
    ax.set_yscale("log"); ax.set_ylabel("THD, harmonics 2–10 (%)")
    ax.axhline(0.005, color="k", ls="--", lw=.8); ax.text(3.45, 0.0053, "REQ-07 0.005 %", fontsize=8, ha="right")
    ax.axhline(0.01, color="grey", ls=":", lw=.8)
    ax.set_title("Simulated THD of Stage 4 (MJE drivers, 450 mA idle)"); ax.legend(fontsize=8)
    save(fig, "04_thd.png")


# ------------------------------------------------------------------ 5. noise
def aweight(f):
    f2 = f * f
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))
    return ra * 10 ** (2.0 / 20)


def study_noise():
    base = calibrated()
    res = {}
    fig, ax = plt.subplots()
    for key in ("A", "B"):
        for re_ in (0.0, 220.0):
            c = dict(base, **{k: v for k, v in FB[key].items() if k != "label"}, re=re_)
            tag = f"noise_{key}_{int(re_)}"
            an = ".control\nnoise v(spk) VIN dec 40 10 100k\nsetplot noise1\nwrdata {}.txt onoise_spectrum\n.endc".format(tag)
            s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", an), tag)
            d = s.wrdata(tag + ".txt", 0); f, n = d[:, 0], d[:, 1]
            m = (f >= 20) & (f <= 2e4)
            un = float(np.sqrt(np.trapezoid(n[m] ** 2, f[m])))
            aw = float(np.sqrt(np.trapezoid((n[m] * aweight(f[m])) ** 2, f[m])))
            res[f"{key}_{int(re_)}"] = dict(unweighted_uV=un * 1e6, a_uV=aw * 1e6,
                                             en_in_1k=float(np.interp(1e3, f, n)) / (1 + c["rf"] / c["ri"]) * 1e9)
            ax.loglog(f, n * 1e9, label=f"{FB[key]['label']}, R_E {int(re_)} Ω: {aw*1e6:.1f} µV(A)")
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Output noise density (nV/√Hz)")
    ax.set_title("Stage 4 output noise at the speaker, input driven from 47 Ω (budget HW-SYS-003: 30 µV(A))")
    ax.legend(fontsize=8)
    save(fig, "05_noise.png")
    summary["noise"] = res


# ------------------------------------------------------------------ 6. thermal bias drift
SELF = {470.0: 37.0, 1500.0: 12.0}     # driver self-heating above chassis air (0.46 W / 0.14 W x 80 C/W)


def hot_temps(ths, rde, sensor):
    tj = ths + 12.6 * 1.33                      # junction above heatsink at idle
    tcase = ths + 12.6 * 0.5                    # MOSFET case (through the insulating pad)
    tair = 25 + 0.5 * (ths - 25)                # chassis air: half of the heatsink rise (assumption)
    return dict(ths=ths, tj=tj, tsense=(ths if sensor == "heatsink" else tcase), tair=tair,
                tdrv=tair + SELF[rde])


def study_thermal():
    scen = [("plain", "body", 470.0, "Rev. 2.0: plain ×15.7 on MOSFET body, R10 470 Ω"),
            ("two", "heatsink", 470.0, "BD139 ×4 + TL431, sensor on heatsink, R10 470 Ω"),
            ("two", "heatsink", 1500.0, "BD139 ×4 + TL431, sensor on heatsink, R10 1.5 kΩ"),
            ("two", "body", 1500.0, "BD139 ×4 + TL431, sensor on MOSFET body, R10 1.5 kΩ")]
    ths_list = np.arange(25, 66, 5.0)
    res = {}
    fig, ax = plt.subplots()
    for bias, sensor, rde, label in scen:
        c0 = calibrated(bias=bias, rde=rde)          # 450 mA with everything at 25 C (cold start)
        iq = []
        for ths in ths_list:
            c = dict(c0, **hot_temps(ths, rde, sensor))
            r = s.idle_current(c, "th")
            iq.append(r["i(vdn)"] * 1e3)
        key = f"{bias}_{sensor}_{int(rde)}"
        res[key] = dict(label=label, ths=ths_list.tolist(), iq_mA=iq,
                        iq_55=float(np.interp(55, ths_list, iq)), iq_45=float(np.interp(45, ths_list, iq)))
        ax.plot(ths_list, iq, "o-", ms=3, label=label)
    ax.axhspan(405, 495, color="green", alpha=.12, label="HW-THM-006: 450 mA ± 10 %")
    ax.axhline(450, color="k", lw=.8)
    ax.set_xlabel("Heatsink temperature (°C)  [MOSFET junction = heatsink + 16.8 °C at idle]")
    ax.set_ylabel("Idle current per channel (mA)")
    ax.set_title("Idle-current drift: set to 450 mA cold (all parts 25 °C), then warmed")
    ax.legend(fontsize=7.5); ax.set_ylim(0, 1000)
    save(fig, "06_thermal_bias.png")
    summary["thermal"] = res
    # best thermal multiplication for each sensor position (R10 1.5 k)
    best = {}
    for sensor in ("heatsink", "body"):
        rows = []
        for r1 in (2400.0, 3000.0, 3600.0, 4300.0, 5100.0, 6200.0):
            c0 = calibrated(r1=r1, rde=1500.0)
            vals = []
            for ths in (45.0, 55.0):
                vals.append(s.idle_current(dict(c0, **hot_temps(ths, 1500.0, sensor)), "th")["i(vdn)"] * 1e3)
            rows.append(dict(r1=r1, n=1 + r1 / c0["r2"], rb=c0["rb"], iq_45=vals[0], iq_55=vals[1]))
        best[sensor] = rows
    summary["thermal_ratio"] = best


# ------------------------------------------------------------------ 7. coupling capacitors and servos
def study_servo():
    base = calibrated(**{k: v for k, v in FB["A"].items() if k != "label"})
    res = {}
    # (a) DC operating point with the input offsets of real parts
    opts = {
        "caps_rin22k": dict(coupling="caps", rin=22000.0, cin=10e-6),
        "caps_rin2k2": dict(coupling="caps", rin=2200.0, cin=100e-6),
        "servo_esp": dict(coupling="servo_esp", rin=22000.0, vos_servo=3e-3),
        "servo_rev2": dict(coupling="servo_rev2", rin=22000.0, rinj=2200.0 / 0.033),
    }
    for name, o in opts.items():
        c = dict(base, **o, vos_ltp=2e-3)
        try:
            r = s.idle_current(c, "dc_" + name)
            res[name] = dict(vout_dc_mV=r["v(outs)"] * 1e3, iq=r["i(vdn)"] * 1e3)
        except RuntimeError as e:
            res[name] = dict(error=str(e))
    # (b) low-frequency response
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
    for name in ("caps_rin22k", "caps_rin2k2", "servo_esp"):
        c = dict(base, **opts[name])
        tag = "lf_" + name
        an = ".control\nac dec 40 0.01 10k\nwrdata {}.txt v(spk)\n.endc".format(tag)
        s.run(s.netlist(c, "VIN vin 0 DC 0 AC 1", an), tag)
        f, (v,) = read_ac(tag + ".txt", 1)
        g = 20 * np.log10(np.abs(v)); g = g - np.interp(1e3, f, g)
        ph = np.degrees(np.angle(v))
        res[name].update(lf3=float(f[np.where(g > -3)[0][0]]), g1=float(np.interp(1, f, g)),
                         ph20=float(np.interp(20, f, ph)), ph1=float(np.interp(1, f, ph)),
                         peak=float(g[f < 100].max()))
        a1.semilogx(f, g, label=name); a2.semilogx(f, ph, label=name)
    a1.set_ylabel("Gain re 1 kHz (dB)"); a1.set_ylim(-30, 3)
    a1.set_title("Low-frequency response: coupling capacitors vs ESP non-inverting servo (option A)")
    a2.set_ylabel("Phase (°)"); a2.set_xlabel("Frequency (Hz)"); a1.legend(fontsize=8)
    save(fig, "07_servo_lf.png")
    # (c) DC step at the input (front-end DC shifting when the volume moves): 20 mV at t = 1 s
    fig, ax = plt.subplots()
    for name in ("caps_rin22k", "servo_esp"):
        c = dict(base, **opts[name])
        tag = "step_" + name
        src = "VIN vin 0 PWL(0 0 1 0 1.001 20m 30 20m)"
        an = ".control\ntran 1m 12 0 5m\nlinearize v(outs)\nwrdata {}.txt v(outs)\n.endc".format(tag)
        s.run(s.netlist(c, src, an), tag)
        d = s.wrdata(tag + ".txt", 0); t, v = d[:, 0], d[:, 1]
        m = t > 0.9
        res[name].update(step_peak_mV=float(np.abs(v[m] - v[m][0]).max() * 1e3))
        ax.plot(t, v * 1e3, label=name)
    ax.set_xlabel("Time (s)"); ax.set_ylabel("Output DC (mV)")
    ax.set_title("Output after a 20 mV DC step at the Stage 4 input at t = 1 s")
    ax.legend(fontsize=8)
    save(fig, "08_servo_step.png")
    summary["servo"] = res


STUDIES = dict(loop=study_loop, closed=study_closed, slew=study_slew, thd=study_thd, noise=study_noise,
               thermal=study_thermal, servo=study_servo)

if __name__ == "__main__":
    for name in (sys.argv[1:] or STUDIES):
        print("running", name, flush=True)
        STUDIES[name]()
        json.dump(summary, open(SUMMARY, "w"), indent=1)
        print(json.dumps(summary[name if name != "thermal" else "thermal"], indent=1)[:3000], flush=True)
