# Simulations

Circuit simulations of the Hi-Fi Stereo Amplifier. Reports with the results and the decisions they support are in `docs/simulation-reports/` (Markdown). After a run, copy the figures a report uses from `<stage>/plots/` to `docs/simulation-reports/img/<report>/`.

| Folder | Contents |
| --- | --- |
| `models/` | Every device model used by any simulation. Netlists include `models/all.lib`, which includes the per-family files. |
| `stage4/` | Power amplifier (Stage 4): netlist builder and studies. `out/` holds the generated netlists, logs, data and `summary.json`; `plots/` holds the figures. |
| `frontend/` | Front end, Stages 1–3 (input network and jack ×2 stage, Stage 1 Z-buffer, Stage 2 preamp, 10-band graphic EQ, 3-band parametric EQ) plus the pad, volume and output buffer: `frontend.py` builds one channel's netlist from one function per block (every option a `cfg(...)` key). `run_stages.py` runs round 1 stage by stage, each stage alone (`out/stages/<block>/summary.json`, `plots/stages/<block>/`; report `docs/simulation-reports/frontend-round1.md`). `run_round1.py` is a preliminary whole-chain run (`out/round1/`), used only for its op-amp model check. |
| `model_check/` | `check_models.py`: each device model against its datasheet test conditions (`out/model_check.json`). |
| `qucs/` | Your Qucs-S prototype schematics and their ngspice results (`AB_Amplifier_Design.sch`, `AB_Amplifier_Design_v2.sch`, `AB_Amplifier.sch`). Reference only; the studies take their device parameters from `AB_Amplifier_Design.sch`. |

## Models

| File | Devices | Source |
| --- | --- | --- |
| `models/transistors.lib` (local, not tracked) | BC546A, BC556A, BD139, MJE15032, MJE15033 | Qucs-S prototype schematic (round 1) |
| `models/diodes.lib` (local, not tracked) | 1N4148 | Qucs-S prototype schematic (round 1) |
| `models/mosfets.lib` (generated, not tracked) | IRFP240, IRFP9240 | Vishay models via `build_vendor_libs.py`; gate-voltage temperature drift corrected to the datasheet curves (`vtotc`) |
| `models/behavioural.lib` | TL431, servo op-amp (`OPAMP`, parametrised: vos, aol, gbw, ib, rn) | Behavioural |
| `models/bjt_vendor.lib` | MMDT5551, MMDT5401, TTC004B, TTA004B | Parameters copied unchanged from the vendor subcircuits (`MMDT*.spice.txt`, `TTC004B.lib`, `TTA004B.lib`) as plain models |
| `models/2n5551.lib`, `2n5401.lib` | 2N5551, 2N5401 | Central Semiconductor (licence forbids redistribution) |
| `models/MJE15032.lib`, `MJE15033.lib` | Qmje15032, Qmje15033 | onsemi |
| `models/OPAx134.LIB`, `OPA161x.LIB`, `OPAx141.LIB`, `OPA164x.LIB`, `tl07xh_tl08xh.lib` | OPA134, OPA1612, OPA141, OPA1642, TL071H | TI (unzipped from `sbom042f.zip`, `sbom396g.zip`, `sbom494e.zip`, `sbom627d.zip`, `slom513a.zip`); need PSpice compatibility mode |
| `models/tl431_ti.lib` | TL431_TI (pins REF ANODE CATHODE) | TI `tl431.mod` (`sloj174.zip`), subcircuit renamed |
| `models/1N4148W.spice.txt` | 1N4148W | Diodes Inc. |

Not included in `all.lib`: `BD139_spice_model.txt` (duplicate of the BD139 above) and `IRFP240/9240_spice_model.txt` (no `vtotc` correction, unbalanced brackets). Every run sets `ngbehavior=psa` (an `.spiceinit` in the output folder) for the TI models; round 1 reproduces exactly with it.

The manufacturers' files are **not in git** (licence terms); `models/README.md` lists them and how to rebuild the derived files with `models/build_vendor_libs.py`.

When a manufacturer model is added, put it in its own file in `models/` and include it from `all.lib`.

## Running

Requires `ngspice` (version 47 used) and the Python environment with numpy, matplotlib and scipy:

```
source ~/PythonEnvs/Numpy/bin/activate
cd simulations/stage4
python run_studies.py                 # all studies; or name some: loop closed slew thd noise thermal servo
python make_plots.py                  # extra figures from out/summary.json
python run_round2.py                  # round 2 (vendor models): out/round2/summary.json, plots/round2/
python run_round3.py loop thd ...      # round 3 (compensation, input filter, sweeps, final checks): out/round3/, plots/round3/
python run_stress.py                  # component stresses at the 28.5 V rail limit (Calculations §14): out/stress/
python run_final.py all               # final verification, baseline vs as-built (Rev. 0.5.559 parts; also ring, slewramp, loadstep, dcns): out/final/, plots/final/

cd ../frontend
python run_stages.py stage1 geq peq stage2   # round 1, each stage alone (stage2 needs the geq and peq summaries for its load)
ONLY=noise,thd python run_stages.py peq       # re-run some sub-studies, keep the others in the summary
python run_round1.py models           # preliminary whole chain; the op-amp model check
python run_stage2_iso.py              # Stage 2 output isolation network (Rev. 0.5.565): out/stages/stage2_iso/, plots/stages/stage2_iso/
python run_stage2_iso.py lowz         # the chosen 47 ohm / 100 ohm / 4.7 nF set alone (sweep thd current plots)
```

Stage-by-stage runs (`run_stages.py`): the parametric EQ's operating point fails or hangs at many control settings with the OPA1642 model, so every parametric-EQ run has 1 GΩ across each integrator capacitor (`peq_rdc`), and a failed run is retried with `.nodeset all=0`, then `rshunt` 1 TΩ, then 1 GΩ (listed in `retries.txt`). Transients that stall are retried with `method=gear` (marked in the summary). Square waves into the EQs use 500 ns edges (20 ns edges stall the gyrator models). THD and IMD report the method's floor, measured on the ideal source in the same run.

The full front end holds 21 op-amp macromodels, whose operating point does not converge from scratch: `frontend.netlist()` adds a `.nodeset` taken from the graphic-EQ-only and parametric-EQ-only netlists with the controls flat (each converges alone; at DC every node is near 0 V whatever the control positions).

Every option studied is a parameter of `cfg(...)` in `stage4/stage4.py` (`re`, `rm`, `rf`, `ri`, `bias`, `rde`, `coupling`, temperatures, ...).
