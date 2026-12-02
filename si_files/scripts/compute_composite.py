# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "numpy~=2.2",
#     "pandas~=2.3",
# ]
# ///

from pathlib import Path

import numpy as np
import pandas as pd

# ==============================================================================================
# CALCULATION OF CC2/3 EXCITATION ENERGIES AND OSCILLATOR STRENGTHS
# ==============================================================================================

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR.parent / "data"
KEYS = ["MOLECULE", "STATE"]
COLS = KEYS + ["ENERGY(eV)", "OSCILLATOR"]

def load(tag):
    """Read one method's data and give its value columns a unique name"""
    df = pd.read_csv(DATA_DIR / f"all_valence_{tag}_data_degen_corrected.txt", sep=r"\s+", usecols=COLS)
    return df.rename(columns={"ENERGY(eV)": f"E_{tag}", "OSCILLATOR": f"f_{tag}"})

cc2_avtz = load("cc2_avtz")
cc3_svpd = load("cc3_svpd")
cc2_svpd = load("cc2_svpd")

# Join on (MOLECULE, STATE). validate= raises if a pair appears twice in any file
merged = (
    cc2_avtz
    .merge(cc3_svpd, on=KEYS, how="inner", validate="one_to_one")
    .merge(cc2_svpd, on=KEYS, how="inner", validate="one_to_one")
)

# Stop if any (MOLECULE, STATE) pair is missing from one of the files
all_keys = pd.concat([df[KEYS] for df in (cc2_avtz, cc3_svpd, cc2_svpd)]).drop_duplicates()
unmatched = (
    all_keys.merge(merged[KEYS], on=KEYS, how="left", indicator=True)
    .query('_merge == "left_only"')[KEYS]
)

if not unmatched.empty:
    raise ValueError(
        "These (MOLECULE, STATE) pairs are not present in all three files:\n"
        f"{unmatched.to_string(index=False)}"
    )

composite = merged[KEYS].copy()

composite["ENERGY(eV)"] = (merged["E_cc2_avtz"] + (merged["E_cc3_svpd"] - merged["E_cc2_svpd"]))

f_ratio = merged["f_cc3_svpd"] / merged["f_cc2_svpd"]
composite["OSCILLATOR"] = (
    (merged["f_cc2_avtz"] * f_ratio)
    .replace([np.inf, -np.inf], np.nan)
    .fillna(0)
)

out_path = DATA_DIR / "valence_cc2_3_composite.txt"
composite.to_csv(out_path, sep=" ", index=False)
print(f"Composite file written to {out_path} ({len(composite)} states)")
