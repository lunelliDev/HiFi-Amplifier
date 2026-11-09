# Simulations

Circuit simulations of the Hi-Fi Stereo Amplifier. Reports with the results and the decisions they support are in `docs/simulation-reports/` (Markdown). After a run, copy the figures a report uses from `<stage>/plots/` to `docs/simulation-reports/img/<report>/`.

| Folder | Contents |
| --- | --- |
| `models/` | Every device model used by any simulation. Netlists include `models/all.lib`, which includes the per-family files. |
| `stage4/` | Power amplifier (Stage 4): netlist builder and studies. `out/` holds the generated netlists, logs, data and `summary.json`; `plots/` holds the figures. |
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
| `models/OPAx134.LIB`, `OPA161x.LIB`, `OPAx141.LIB`, `tl07xh_tl08xh.lib` | OPA134, OPA1612, OPA141, TL071H | TI (unzipped from `sbom042f.zip`, `sbom396g.zip`, `sbom494e.zip`, `slom513a.zip`); need PSpice compatibility mode |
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
```

Every option studied is a parameter of `cfg(...)` in `stage4/stage4.py` (`re`, `rm`, `rf`, `ri`, `bias`, `rde`, `coupling`, temperatures, ...).
