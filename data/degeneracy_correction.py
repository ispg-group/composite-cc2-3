# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pandas~=2.3",
# ]
# ///

from pathlib import Path

import pandas as pd

# =============================================================================================
# DEGENERACY CORRECTION PREPROCESSING SCRIPT
# Run this once to generate _degen_corrected.out files from raw data
# =============================================================================================

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "raw_data"

FILES = {
    "cc2_svpd": "all_cc2_svpd_data.out",
    "cc3_svpd": "all_cc3_svpd_data.out",
    "cc2_avtz": "all_cc2_avtz_data.out",
    "eom_ccsd": "all_eom_ccsd_avtz_data.out",
    "cc3_avtz": "all_cc3_avtz_data.out",
}

DEGENERACY = {
    ("bf", "S1"): 2,
    ("carbon_dimer", "S1"): 2,
    ("carbon_trimer", "S1"): 2,
    ("hydrogen_chloride", "S1"): 2,
}

for key, fname in FILES.values():
    df = pd.read_csv(RAW_DIR / fname, sep=r"\s+").sort_values("MOLECULE").reset_index(drop=True)

    for (mol, state), factor in DEGENERACY.items():
        mask = (df["MOLECULE"] == mol) & (df["STATE"] == state)
        df.loc[mask, "OSCILLATOR"] *= factor

    corrected_fname = BASE_DIR / fname.replace(".out", "_degen_corrected.out")
    df.to_csv(corrected_fname, sep=" ", index=False)
    print(f"Written: {corrected_fname.name}")
