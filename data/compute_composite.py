# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pandas~=2.3",
# ]
# ///

from pathlib import Path

import pandas as pd

# ==============================================================================================
# CALCULATION OF CC2/3 EXCITATION ENERGIES AND OSCILLATOR STRENGTHS
# ==============================================================================================

BASE_DIR = Path(__file__).parent

cc2_avtz = pd.read_csv(BASE_DIR / "all_cc2_avtz_data_degen_corrected.out", sep=r"\s+")
cc3_svpd = pd.read_csv(BASE_DIR / "all_cc3_svpd_data_degen_corrected.out", sep=r"\s+")
cc2_svpd = pd.read_csv(BASE_DIR / "all_cc2_svpd_data_degen_corrected.out", sep=r"\s+")

composite = pd.DataFrame()
composite["MOLECULE"] = cc2_avtz["MOLECULE"]

composite["ENERGY(eV)"] = (
    cc2_avtz["ENERGY(eV)"]
    + (cc3_svpd["ENERGY(eV)"] - cc2_svpd["ENERGY(eV)"])
)

f_ratio = cc3_svpd["OSCILLATOR"] / cc2_svpd["OSCILLATOR"]
composite["OSCILLATOR"] = (cc2_avtz["OSCILLATOR"] * f_ratio).fillna(0)

composite.to_csv(BASE_DIR / "cc2_3_composite.out", sep=" ", index=False)
print("Composite file written to cc2_3_composite.out")
