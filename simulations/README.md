# Simulations

Circuit simulations of the Hi-Fi Stereo Amplifier. Reports with the results and the decisions they support are in `docs/simulation-reports/` (Markdown). After a run, copy the figures a report uses from `<stage>/plots/` to `docs/simulation-reports/img/<report>/`.

| Folder | Contents |
| --- | --- |
| `models/` | Every device model used by any simulation. Netlists include `models/all.lib`, which includes the per-family files. |
| `stage4/` | Power amplifier (Stage 4): netlist builder and studies. `out/` holds the generated netlists, logs, data and `summary.json`; `plots/` holds the figures. |
| `qucs/` | Your Qucs-S prototype schematics and their ngspice results (`AB_Amplifier_Design.sch`, `AB_Amplifier_Design_v2.sch`, `AB_Amplifier.sch`). Reference only; the studies take their device parameters from `AB_Amplifier_Design.sch`. |

## Models

| File | Devices | Source |
| --- | --- | --- |
| `models/transistors.lib` | BC546A, BC556A, BD139, MJE15032, MJE15033 | Qucs-S prototype schematic |
| `models/diodes.lib` | 1N4148 | Qucs-S prototype schematic |
| `models/mosfets.lib` | IRFP240, IRFP9240 | Vishay models; gate-voltage temperature drift corrected to the datasheet curves (`vtotc`) |
| `models/behavioural.lib` | TL431, servo op-amp | Behavioural, to be replaced by vendor models |

When a manufacturer model is added, put it in its own file in `models/` and include it from `all.lib`.

## Running

Requires `ngspice` (version 47 used) and the Python environment with numpy, matplotlib and scipy:

```
source ~/PythonEnvs/Numpy/bin/activate
cd simulations/stage4
python run_studies.py                 # all studies; or name some: loop closed slew thd noise thermal servo
python make_plots.py                  # extra figures from out/summary.json
```

Every option studied is a parameter of `cfg(...)` in `stage4/stage4.py` (`re`, `rm`, `rf`, `ri`, `bias`, `rde`, `coupling`, temperatures, ...).
