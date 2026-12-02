# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "matplotlib>=3.10.9",
#     "numpy>=2.2.6",
#     "pandas>=2.3.3",
# ]
# ///

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib import rcParams

# =================================================================================================
# DEFINING FILES AND BASIS SETS FOR PLOTTING
# =================================================================================================

BASE_DIR = Path(__file__).parent

FILES = {
    "cc2": "cc2_basis_set_data.out",
    "cc2-large": "cc2_large_basis_data.out",
    "cc3": "cc3_basis_set_data.out",
    "cc3-ref": "cc3_reference.out",
}

BASIS = ("STO-3G", "def2-SV", "def2-SV(P)", "def2-SVP", "def2-SVPD")
BASIS_POS = np.arange(len(BASIS))

# ===================================================================================================
# OPTIONAL: SETTING GLOBAL FONT TO HELVETICA
# ===================================================================================================
    
helvetica_path = Path(r"C:\Users\wu24135\AppData\Local\Microsoft\Windows\Fonts\Helvetica_0.ttf")
if helvetica_path.exists():
    helvetica_font = fm.FontProperties(fname=helvetica_path, size=13)
    rcParams['font.family'] = helvetica_font.get_name()
    plt.rcParams['mathtext.fontset'] = 'custom'
    plt.rcParams['mathtext.rm'] = 'Helvetica'
    plt.rcParams['mathtext.it'] = 'Helvetica:italic'
    plt.rcParams['mathtext.bf'] = 'Helvetica:bold'
else:
    print(f"Helvetica font not found at {helvetica_path}. Skipping font setup. Update with the font path in your system.")
plt.rcParams['font.size'] = 14


# ====================================================================================================
# LOADING DATA INTO DATAFRAME
# ====================================================================================================

data = {}

for label, filename in FILES.items():
    file_path = BASE_DIR / filename
    if not file_path.exists():
        sys.exit(f"File not found: {file_path}")
    data[label] = pd.read_csv(file_path, sep=r'\s+')

# All files are combined row by row, so they must have one row per basis set,
# and the small-basis CC2 and CC3 rows must be for the same basis sets.
for label, df in data.items():
    if len(df) != len(BASIS):
        sys.exit(f"{FILES[label]} has {len(df)} rows, expected {len(BASIS)} (one per basis set)")
if not data["cc2"]["Basis"].equals(data["cc3"]["Basis"]):
    sys.exit(f"Basis sets in {FILES['cc2']} and {FILES['cc3']} do not match row by row")


# =====================================================================================================
# CALCULATE CC2/3 EXCITATION ENERGIES, OSCILLATOR STRENGTHS AND WALL TIME
# =====================================================================================================

calculated_comp = data["cc2"].copy()

calculated_comp["Energy(eV)"] = (
    data["cc2-large"]["Energy(eV)"]
    + (data["cc3"]["Energy(eV)"] - data["cc2"]["Energy(eV)"])
)

calculated_comp["Oscillator"] = (
    data["cc2-large"]["Oscillator"]
    * (data["cc3"]["Oscillator"] / data["cc2"]["Oscillator"])
)

calculated_comp["Wall_Time(s)"] = (
    data["cc2-large"]["Wall_Time(s)"]
    + data["cc3"]["Wall_Time(s)"]
    + data["cc2"]["Wall_Time(s)"]
)

calculated_comp.to_csv(BASE_DIR / "cc2_3_basis_data.out", sep="\t", index=False)

data["composite"] = calculated_comp

# ======================================================================================================
# CALCULATE RELATIVE TO REFERENCE DATA AND ADD TO FILES
# ======================================================================================================

ref = data["cc3-ref"]

composite = data["composite"]
composite["Relative_Excitation"] = composite["Energy(eV)"] - ref["Energy(eV)"]
composite["Relative_Oscillator"] = (composite["Oscillator"] - ref["Oscillator"]) * 1e5

# ======================================================================================================
# CONFIGURE PLOT LAYOUT
# ======================================================================================================

fig, (ax_top, ax_bottom) = plt.subplots(
    2, 1,
    figsize=(7, 7),
    sharex=True,
    gridspec_kw={"height_ratios": [1, 2], "hspace": 0}
)

METHODS = {
    "cc2": ("CC2", '#414487'),
    "cc3": ("CC3", '#22a884'),
    "composite": ("CC2/3", '#73D055FF'),
}

# =======================================================================================================
# TOP PANEL: WALL TIME PER BASIS SET COMBINATION
# =======================================================================================================

for key, (label, color) in METHODS.items():
    ax_top.plot(
        BASIS_POS,
        data[key]["Wall_Time(s)"],
        color=color,
        linestyle='--',
        linewidth=1.0,
        marker='o',
        markersize=8,
        label=label
    )
    
ax_top.set_ylabel("Wall time (s)")
ax_top.set_yscale('log')
ax_top.tick_params(axis='x', labelbottom=False)
ax_top.legend(ncol=2, loc="upper left", frameon=False)
ax_top.text(0.98, 0.8, "A", transform=ax_top.transAxes,
            fontsize=18, fontweight='bold', ha='right', va='bottom')

# =======================================================================================================
# BOTTOM PANEL: RELATIVE ENERGY AND OSCILLATOR STRENGTHS FOR CC2/3 WITH DIFFERENT SMALL BASIS SETS
# =======================================================================================================

ax_right = ax_bottom.twinx()

width = 0.4

energy_bars = ax_bottom.bar(
    BASIS_POS - width / 2,
    data["composite"]["Relative_Excitation"],
    width,
    color='#cc4778',
    label="Energy",
)

oscillator_bars = ax_right.bar(
    BASIS_POS + width / 2,
    data["composite"]["Relative_Oscillator"],
    width,
    color="#0d0887",
    label="Oscillator strength",
)

ax_bottom.axhline(0, color='black', linewidth=1, linestyle='--')

ax_bottom.set_ylabel(r"${{E_{\mathrm{CC2/3}}} - {E_{\mathrm{CC3}}}}$ (eV)")
ax_right.set_ylabel(r'$f_{\mathrm{CC2/3}} - f_{\mathrm{CC3}}$ ($\times 10^{-5}$)')


ax_bottom.set_xticks(BASIS_POS) 
ax_bottom.set_xticklabels(BASIS, rotation=45)
ax_bottom.text(0.98, 0.89, "B", transform=ax_bottom.transAxes,
         fontsize=18, fontweight='bold', ha='right', va='bottom')

ax_bottom.legend([energy_bars, oscillator_bars], ["Energy", "Oscillator strength"], frameon=False, loc='lower right')

# =============================================================================================================
# ADD VERTICAL GUIDE LINES
# =============================================================================================================

for ax in (ax_top, ax_bottom):
    for x in BASIS_POS:
        ax.axvline(x, color="gray", linestyle='--', alpha=0.2)

# =============================================================================================================
# MAKE ZERO ALIGN ON BOTH Y AXES
# =============================================================================================================

def align_zero(ax1, ax2):
    limits = [
        max(abs(v) for v in ax.get_ylim())
        for ax in (ax1, ax2)
    ]

    for ax, limit in zip((ax1, ax2), limits):
        ax.set_ylim(-limit, limit)

align_zero(ax_bottom, ax_right)

# ==============================================================================================================
# SAVE
# ==============================================================================================================

plt.savefig(BASE_DIR / "small_basis_accuracy_v_time.png", dpi=600, bbox_inches='tight')
plt.show()
