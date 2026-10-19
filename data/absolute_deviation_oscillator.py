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
from matplotlib.colors import to_rgba

# ===============================================================================================
# DEFINE FILES FOR PLOTTING 
# ===============================================================================================

BASE_DIR = Path(__file__).parent

FILES = {
    "cc2_svpd": "all_cc2_svpd_data_degen_corrected.out",
    "cc3_svpd": "all_cc3_svpd_data_degen_corrected.out",
    "cc2_avtz": "all_cc2_avtz_data_degen_corrected.out",
    "eom-ccsd": "all_eom_ccsd_avtz_data_degen_corrected.out",
    "cc3_avtz": "all_cc3_avtz_data_degen_corrected.out",   # reference
}


# ===============================================================================================
# LOAD AND ALIGN ALL DATA BY MOLECULE
# ===============================================================================================

data = {
    key: pd.read_csv(BASE_DIR / fname, sep=r"\s+").sort_values("MOLECULE").reset_index(drop=True)
    for key, fname in FILES.items()
}

# ===============================================================================================
# OPTIONAL: SET HELVETICA AS GLOBAL FONT
# ===============================================================================================

helvetica_path = Path(r"C:\Users\wu24135\AppData\Local\Microsoft\Windows\Fonts\Helvetica_0.ttf")
if helvetica_path.exists():
    helvetica_font = fm.FontProperties(fname=helvetica_path, size=13)
    rcParams['font.family'] = helvetica_font.get_name()
else:
    print(f"Helvetica font not found at {helvetica_path}. Skipping font setup. Update with the font path in your system.")

plt.rcParams['font.size'] = 18         # base font
plt.rcParams['axes.labelsize'] = 19  # axis labels
plt.rcParams['xtick.labelsize'] = 18    # x tick labels
plt.rcParams['ytick.labelsize'] = 19    # y tick labels
plt.rcParams['legend.fontsize'] = 18    # legends
plt.rcParams["mathtext.fontset"] = "custom"
plt.rcParams["mathtext.rm"] = "Helvetica"
plt.rcParams["mathtext.it"] = "Helvetica:italic"
plt.rcParams["mathtext.bf"] = "Helvetica:bold"

# ===============================================================================================
#  CALCULATE CC2/3 EXCITATION ENERGIES AND OSCILLATOR STRENGTHS
# ===============================================================================================

composite = pd.DataFrame()
composite["MOLECULE"] = data["cc2_avtz"]["MOLECULE"]

composite["ENERGY(eV)"] = (
    data["cc2_avtz"]["ENERGY(eV)"]
    + (data["cc3_svpd"]["ENERGY(eV)"] - data["cc2_svpd"]["ENERGY(eV)"])
)

f_ratio = data["cc3_svpd"]["OSCILLATOR"] / data["cc2_svpd"]["OSCILLATOR"]
composite["OSCILLATOR"] = (data["cc2_avtz"]["OSCILLATOR"] * f_ratio).fillna(0)

composite_file = BASE_DIR / "cc2_3_data.out"
composite.to_csv(composite_file, sep=" ", index=False)
print("Composite file saved to:", composite_file)

data["composite"]=composite

# =================================================================================================
# ABSOLUTE OSCILLATOR STRENGTHS VS CC3/AVTZ REFERENCE (DEVIATION = METHOD VALUE - REFERENCE VALUE)
# =================================================================================================

cc3_ref = data["cc3_avtz"]

for key, df in data.items():
    if key != "cc3_avtz":
        df["Relative_Oscillator"] = df["OSCILLATOR"] - cc3_ref["OSCILLATOR"]

# =================================================================================================
# DEFINE FUNCTION FOR IDENTIFYING OUTLIERS FOR EACH METHOD
# =================================================================================================

def find_outliers(method, column):
    series = data[method][column]
    Q1, Q3 = series.quantile([0.25, 0.75])
    IQR = Q3 - Q1
    lower, upper = Q1 - 1.5 * IQR, Q3 + 1.5 * IQR
    outliers = data[method][(series < lower) | (series > upper)]
 
    print(f"\nMethod: {method}, Column: {column}, Outliers found: {len(outliers)}")
    if not outliers.empty:
        molecule_col = "MOLECULE" if "MOLECULE" in outliers.columns else "NAME"
        print(outliers[[molecule_col, column]].to_string(index=False))
 
 
for method in data:
    if method == "cc3_avtz":
        continue
    find_outliers(method, "Relative_Oscillator")
        
# =================================================================================================
# DEFINING GROUPS, GROUP LABELS AND PLOT FORMAT
# =================================================================================================

# (data_key, x_position, box_colour)
groups = [
    ("cc2_avtz", 0.5, to_rgba('#440154')),
    ("eom-ccsd", 2.0, to_rgba('#fde725')),
    ("cc3_svpd", 3.5, to_rgba('#22a884')),
    ("composite", 5.0, to_rgba('#7ad151')),
]

group_labels = ["CC2/AVTZ", "CCSD/AVTZ", "CC3/SVPD", "CC2/3"]

fig, ax = plt.subplots(figsize=(8, 8))

# ====================================================================================================
# PLOT ABSOLUTE OSCILLATOR STRENGTH FOR EACH METHOD
# ====================================================================================================

for key, pos, color in groups:
    ax.boxplot(
        data[key]["Relative_Oscillator"],
        positions=[pos],
        patch_artist=True,
        widths=0.55,
        boxprops={"facecolor": color},
        flierprops={
            "marker": "o", 
            "markerfacecolor": "black", 
            "markeredgecolor": "black", 
            "markersize": "5"},
    )

ax.set_ylabel(r"${f_{i}} - {f_{\mathrm{CC3}}}$", fontsize=20)
ax.ticklabel_format(axis='y', style='sci', scilimits=(0, 0), useMathText=True)
ax.axhline(y=0, color='gray', linestyle='--')

ax.set_xticks([pos for _, pos, _ in groups])
ax.set_xticklabels(group_labels)

# ====================================================================================================
# SAVE 
# ====================================================================================================

plt.savefig(BASE_DIR / "si-oscillator-boxplot.png", dpi=600)
plt.show()
