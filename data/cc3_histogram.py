# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "matplotlib~=3.10.9",
#     "numpy~=2.2",
#     "pandas~=2.3",
# ]
# ///

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib import rcParams

# ==============================================================================================
# OPTIONAL: SETTING GLOBAL FONT TO HELVETICA
# ==============================================================================================

helvetica_path = Path(r"C:\Users\wu24135\AppData\Local\Microsoft\Windows\Fonts\Helvetica_0.ttf")
if helvetica_path.exists():
    helvetica_font = fm.FontProperties(fname=helvetica_path, size=13)
    rcParams['font.family'] = helvetica_font.get_name()
else:
    print(f"Helvetica font not found at {helvetica_path}. Skipping font setup. Update with the font path in your system.")

plt.rcParams['font.size'] = 18         # base font
plt.rcParams['axes.labelsize'] = 19  # axis labels
plt.rcParams['xtick.labelsize'] = 18    # x tick labels
plt.rcParams['ytick.labelsize'] = 18    # y tick labels
plt.rcParams['legend.fontsize'] = 18    # legends

# ==============================================================================================
# DEFINING DATA FILE FOR PLOTTING
# ==============================================================================================

BASE_DIR = Path(__file__).parent
data_file = BASE_DIR / "all_cc3_avtz_data_degen_corrected.out"
df = pd.read_csv(data_file, sep=r"\s+")

# ==============================================================================================
# DEFINING FIGURE LAYOUT
# ==============================================================================================

fig, (ax1, ax2) = plt.subplots(2,1, figsize=(8, 8), constrained_layout=True)

# ==============================================================================================
# PLOTTING RAW CC3 EXCITATION ENERGIES
# ==============================================================================================

ax1.hist(df["ENERGY(eV)"], bins=30, edgecolor='black', color='#cc4778')
ax1.set_xlabel("Excitation energy (eV)")
ax1.set_ylabel("Count")
ax1.yaxis.get_major_locator().set_params(integer=True)

# ==============================================================================================
# PLOTTING RAW CC3 OSCILLATOR STRENGTHS
# ==============================================================================================

ax2.hist(df["OSCILLATOR"], bins=30, edgecolor='black', color='#0d0887')
ax2.set_xlabel("Oscillator strength")
ax2.set_ylabel("Count")
ax2.yaxis.get_major_locator().set_params(integer=True)

# ==============================================================================================
# SAVE
# ==============================================================================================

plt.savefig(BASE_DIR / "si-cc3-distribution.png", dpi=600)
plt.show()
