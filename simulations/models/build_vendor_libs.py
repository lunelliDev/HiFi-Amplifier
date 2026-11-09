"""Rebuild the model files derived from the manufacturers' downloads (see README.md in this folder).

The vendor files are not in git (licence terms); put the downloads listed in README.md here, then run
    python build_vendor_libs.py
It unzips the TI and Toshiba libraries and writes bjt_vendor.lib and tl431_ti.lib. Parameters are copied unchanged;
only model or subcircuit names change.
"""
import os, re, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))

# (zip, member) -> extracted next to this script under the member's base name
UNZIP = [("sbom042f.zip", "OPAx134.LIB"), ("sbom396g.zip", "OPA161x.LIB"), ("sbom494e.zip", "OPAx141.LIB"),
         ("slom513a.zip", "tl07xh_tl08xh.lib"), ("TTC004B_PSpice_20161213.zip", "TTC004B.lib"),
         ("TTA004B_PSpice_20161214.zip", "TTA004B.lib"), ("sloj174.zip", "tl431.mod")]

BJT = [("MMDT5551.spice.txt", "Mod1", "MMDT5551",
        "Diodes Inc. MMDT5551 (SOT-363 dual NPN), SPICE model 10 Feb 2011, subcircuit MMDT5551 / model Mod1"),
       ("MMDT5401.spice.txt", "Mod1", "MMDT5401",
        "Diodes Inc. MMDT5401 (SOT-363 dual PNP), SPICE model 10 Feb 2011, subcircuit MMDT5401 / model Mod1"),
       ("TTC004B.lib", "TTC004B_BJT", "TTC004B",
        "Toshiba TTC004B PSpice model Ver.1, 05/08/2016 (TTC004B_PSpice_20161213.zip), model TTC004B_BJT"),
       ("TTA004B.lib", "TTA004B_BJT", "TTA004B",
        "Toshiba TTA004B PSpice model Ver.2, 21/08/2016 (TTA004B_PSpice_20161214.zip), model TTA004B_BJT")]

BJT_HEADER = [
    "* Vendor BJT models re-declared at top level so netlists can use Q instances with a per-instance temp=.",
    "* Parameters are copied verbatim by script from the vendor files in this folder; only the model name changes.",
    "* The vendor subcircuits wrap one transistor per half (MMDT: two identical halves; Toshiba: substrate tied to",
    "* the emitter, no CJS), so the bare model is electrically identical to one half of the vendor subcircuit.",
    "* ngspice accepts every parameter (PSpice NK maps to nkf; QUASIMOD/RCO/VO/GAMMA quasi-saturation is supported).",
    ""]

TL431_HEADER = [
    "* TI TL431 macromodel (sloj174.zip, file tl431.mod, 3-26-92), copied verbatim; only the subcircuit name changes",
    "* (TL431 -> TL431_TI) so it can coexist with the behavioural TL431 in behavioural.lib. Pins: REF ANODE CATHODE.",
    "* DC-only model: no capacitances or poles, so it cannot show loop stability.",
    ""]


def unzip():
    for zname, member in UNZIP:
        zpath = os.path.join(HERE, zname)
        if not os.path.exists(zpath):
            print(f"missing {zname}: {member} not extracted")
            continue
        with zipfile.ZipFile(zpath) as z:
            name = next(n for n in z.namelist() if os.path.basename(n) == member)
            with open(os.path.join(HERE, member), "wb") as f:
                f.write(z.read(name))


def bjt_vendor():
    out = list(BJT_HEADER)
    for fn, inner, new, note in BJT:
        lines = open(os.path.join(HERE, fn), encoding="latin-1").read().replace("\r", "").split("\n")
        i = next(k for k, l in enumerate(lines) if re.match(r"\s*\.model\s+" + inner + r"\b", l, re.I))
        blk = [lines[i]]
        for l in lines[i + 1:]:
            if not l.lstrip().startswith("+"):
                break
            blk.append(l)
        blk[0] = re.sub(r"(?i)(\.model\s+)" + inner, r"\g<1>" + new, blk[0])
        out += ["* Source: " + note + " (file " + fn + ")"] + blk + [""]
    open(os.path.join(HERE, "bjt_vendor.lib"), "w").write("\n".join(out))


def tl431_ti():
    txt = open(os.path.join(HERE, "tl431.mod"), encoding="latin-1").read().replace("\r", "")
    txt = re.sub(r"^\.SUBCKT  TL431 ", ".SUBCKT  TL431_TI ", txt, flags=re.M)
    open(os.path.join(HERE, "tl431_ti.lib"), "w").write("\n".join(TL431_HEADER) + "\n" + txt)


if __name__ == "__main__":
    unzip()
    bjt_vendor()
    tl431_ti()
    print("written: bjt_vendor.lib, tl431_ti.lib")
