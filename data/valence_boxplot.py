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

# ===================================================================================================
# DEFINE FILES FOR PLOTTING
# ===================================================================================================

BASE_DIR = Path(__file__).parent

FILES = {
    "cc2_svpd": "all_cc2_svpd_data.out",
    "cc3_svpd": "all_cc3_svpd_data.out",
    "cc2_avtz": "all_cc2_avtz_data.out",
    "eom_ccsd": "all_eom_ccsd_avtz_data.out",
    "cc3_avtz": "all_cc3_avtz_data.out",   # reference
}

DEGENERACY = {
    "bf": 2,
    "carbon_dimer": 2,
    "carbon_trimer": 2,
    "hydrogen_chloride": 2,
}

# ===================================================================================================
# LOAD DATA AND ALIGN BY MOLECULE
# ===================================================================================================

data = {
    key: pd.read_csv(BASE_DIR / fname, sep=r"\s+").sort_values("MOLECULE").reset_index(drop=True) 
    for key, fname in FILES.items()
}

#Apply degeneracy correction to osccilator strengths in all datasets

for key, df in data.items():
    for mol, factor in DEGENERACY.items():
        mask = df["MOLECULE"] == mol
        df.loc[mask, "OSCILLATOR"] *= factor

    corrected_fname = BASE_DIR / FILES[key].replace(".out", "_degen_corrected.out")
    df.to_csv(corrected_fname, sep=" ", index=False)

# ====================================================================================================
# OPTIONAL: SET GLOBAL FONT AS HELVETICA
# ====================================================================================================

helvetica_path = Path(r"C:\Users\wu24135\AppData\Local\Microsoft\Windows\Fonts\Helvetica_0.ttf")
if helvetica_path.exists():
    helvetica_font = fm.FontProperties(fname=helvetica_path, size=13)
    rcParams['font.family'] = helvetica_font.get_name()
else:
    print(f"Helvetica font not found at {helvetica_path}. Skipping font setup. Update with the font path in your system.")

plt.rcParams['font.size'] = 18         # base font
plt.rcParams['axes.labelsize'] = 19  # axis labels
plt.rcParams['xtick.labelsize'] = 19    # x tick labels
plt.rcParams['ytick.labelsize'] = 19    # y tick labels
plt.rcParams['legend.fontsize'] = 18    # legends
plt.rcParams["mathtext.fontset"] = "custom"
plt.rcParams["mathtext.rm"] = "Helvetica"
plt.rcParams["mathtext.it"] = "Helvetica:italic"
plt.rcParams["mathtext.bf"] = "Helvetica:bold"

# ====================================================================================================
#  CALCULATE CC2/3 EXCITATION ENERGIES AND OSCILLATOR STRENGTHS
# ====================================================================================================

composite = pd.DataFrame()
composite["MOLECULE"] = data["cc2_avtz"]["MOLECULE"]

composite["ENERGY(eV)"] = (
    data["cc2_avtz"]["ENERGY(eV)"]
    + (data["cc3_svpd"]["ENERGY(eV)"] - data["cc2_svpd"]["ENERGY(eV)"])
)

f_ratio = data["cc3_svpd"]["OSCILLATOR"] / data["cc2_svpd"]["OSCILLATOR"]
composite["OSCILLATOR"] = (data["cc2_avtz"]["OSCILLATOR"] * f_ratio).fillna(0)

composite_file = BASE_DIR / "valence_cc2_3_composite.out"
composite.to_csv(composite_file, index=False)
print("Composite file saved to:", composite_file)

data["composite"]=composite

# ======================================================================================================
# RELATIVE EXCITATION ENERGY AND NORMALISED OSCILLATOR STRENGTH VS CC3 REF
# ======================================================================================================

cc3_ref = data["cc3_avtz"]

for key, df in data.items():
    if key != "cc3_avtz":
        df["Relative_Excitation"] = df["ENERGY(eV)"] - cc3_ref["ENERGY(eV)"]
        df["Normalised_Osc"] = 100 * (df["OSCILLATOR"] - cc3_ref["OSCILLATOR"]) / cc3_ref["OSCILLATOR"]
        
# ======================================================================================================
# DEFINE FUNCTION FOR IDENTIFYING OUTLIERS FOR EACH METHOD
# ======================================================================================================

def find_outliers(method, column):
    Q1 = data[method][column].quantile(0.25)
    Q3 = data[method][column].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    outliers = data[method][(data[method][column] < lower_bound) | (data[method][column] > upper_bound)]

    print(f"\nMethod: {method}, Column: {column}, Outliers found: {len(outliers)}")
    
    if not outliers.empty:
        # Check if the molecule column exists
        molecule_col = "MOLECULE" if "MOLECULE" in outliers.columns else ("NAME" if "NAME" in outliers.columns else None)
        
        if molecule_col:
            print(outliers[[molecule_col, column]].to_string(index=False))
        else:
            print(outliers[column].to_string(index=False))
        
for method, value in data.items():
    if method !="cc3":
        if "Relative_Excitation" in value.columns:
            find_outliers(method, "Relative_Excitation")
        if "Normalised_Osc" in value.columns:
           find_outliers(method, "Normalised_Osc")
        

# ==========================================================================================================
# DEFINING GROUPS, GROUP LABELS AND PLOT FORMAT
# ==========================================================================================================

# (data_key, x_position, box_colour)

groups = [
    ("cc2_avtz", 0.5, to_rgba('#440154')),
    ("eom_ccsd", 2.0, to_rgba('#fde725')),
    ("cc3_svpd", 3.5, to_rgba('#22a884')),
    ("composite", 5.0, to_rgba('#7ad151')),
]

group_labels = ["CC2/AVTZ", "CCSD/AVTZ", "CC3/SVPD", "CC2/3"]


fig, ax = plt.subplots(2, 1, sharex=True, figsize=(8, 12))
plt.subplots_adjust(left=0.2, right=0.95, top=0.95, bottom=0.1, hspace=0.04)

# =============================================================================================================
# PLOT RELATIVE EXCITATION FOR EACH METHOD
# =============================================================================================================

for key, pos, color in groups:
    ax[0].boxplot(
        data[key]["Relative_Excitation"],
        positions=[pos],
        patch_artist=True,
        widths=0.55,
        boxprops={"facecolor": color},
        flierprops={
            "marker": 'o', 
            "markerfacecolor": 'black', 
            "markeredgecolor": 'black', 
            "markersize": "5"},
    )

ax[0].set_ylabel(r"${{E_i} - {E_{\mathrm{CC3}}}}$ (eV)")
ax[0].axhline(y=0, color='gray', linestyle='--')
ax[0].text(0.98, 0.88, "A", transform=ax[0].transAxes,
         fontsize=22, fontweight='bold', ha='right', va='bottom')
ax[0].set_xticks([pos for _, pos, _ in groups])

# =================================================================================================================
# PLOT NORMALISED OSCILLATOR STRENGTH FOR EACH METHOD
# =================================================================================================================

for key, pos, color in groups:
    ax[1].boxplot(
        data[key]["Normalised_Osc"],
        positions=[pos],
        patch_artist=True,
        widths=0.55,
        boxprops={"facecolor": color},
        flierprops={
            "marker": 'o',
            "markerfacecolor": 'black',
            "markeredgecolor": 'black',
            "markersize": "5"},
    )

ax[1].set_ylabel(r"$({f_i} - {f_{\mathrm{CC3}}}) / {f_{\mathrm{CC3}}}$ (%)", fontsize=20)
ax[1].axhline(y=0, color='gray', linestyle='--')
ax[1].text(0.98, 0.88, "B", transform=ax[1].transAxes,
         fontsize=22, fontweight='bold', ha='right', va='bottom') #0.98, 0.88 for stacked plots

ax[1].set_xticks([pos for _, pos, _ in groups])
ax[1].set_xticklabels(group_labels)

# ===============================================================================================================
# PRINT MEDIAN VALUES FOR EACH METHOD
# ===============================================================================================================

print("\n{:<12} {:>20} {:>25}".format("Method", "Median ΔE (eV)", "Median Δf/f_CC3 (%)"))
print("-" * 60)
for (key, _, _), label in zip(groups, group_labels):
    median_energy = data[key]["Relative_Excitation"].median()
    median_osc    = data[key]["Normalised_Osc"].median()
    print(f"{label:<12} {median_energy:>20.4f} {median_osc:>25.4f}")
print()

# ===============================================================================================================
# CHECK GLOBAL FONT
# ===============================================================================================================

ax = plt.gca()
print("X-axis font: ", ax.xaxis.get_label().get_fontproperties().get_name())
print("Y-axis font: ", ax.yaxis.get_label().get_fontproperties().get_name())
print("Tick label font: ", ax.get_xticklabels()[0].get_fontproperties().get_name())

# ===============================================================================================================
# SAVE
# ===============================================================================================================

plt.savefig("data/valence-boxplot.png", dpi=600)
plt.show()
