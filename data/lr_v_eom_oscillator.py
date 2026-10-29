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
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib import rcParams
from matplotlib.colors import to_rgba

# =============================================================================================
# LOAD DATA AND SET FILE INDEXING
# =============================================================================================

datasets = {
    "CC2": {"file": "data/cc2-eom-v-lr.out", "position": 0.5, "color": to_rgba('#440154')},
    "CC3": {"file": "data/cc3-eom-v-lr.out", "position": 1.0, "color": to_rgba('#2a788e')},
}

for name, d in datasets.items():
    df = pd.read_csv(d["file"], sep=r"\s+")
    d["molecules"] = df["MOLECULE"].to_numpy()
    d["f_EOM"]     = df["f_EOM"].to_numpy()
    d["f_LR"]      = df["f_LR"].to_numpy()
    d["relative_error"] = 100 * (d["f_EOM"] - d["f_LR"]) / d["f_LR"]

# ==============================================================================================
# OPTIONAL: SET HELVETICA AS GLOBAL FONT
# ==============================================================================================

helvetica_path = Path(r"C:\Users\wu24135\AppData\Local\Microsoft\Windows\Fonts\Helvetica_0.ttf")
if helvetica_path.exists():
    helvetica_font = fm.FontProperties(fname=helvetica_path, size=13)
    rcParams['font.family'] = helvetica_font.get_name()
else:
    print(f"Helvetica font not found at {helvetica_path}. Skipping font setup. Update with the font path in your system.")

plt.rcParams['font.size'] = 16         # base font
plt.rcParams['axes.labelsize'] = 16  # axis labels
plt.rcParams['xtick.labelsize'] = 16    # x tick labels
plt.rcParams['ytick.labelsize'] = 16    # y tick labels
plt.rcParams['legend.fontsize'] = 16    # legends


# =============================================================================================
# DEFINE OUTLIERS
# =============================================================================================

def find_outliers(values, eom, lr, molecules=None):
    q1, q3 = np.percentile(values, [25, 75])
    iqr = q3 - q1
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    mask = (values < lower) | (values > upper)
    if molecules is not None:
        return values[mask], eom[mask], lr[mask], molecules[mask]
    return values[mask], eom[mask], lr[mask], None

for method in ["CC2", "CC3"]:
    d = datasets[method]
    out_vals, out_eom, out_lr, out_mols = find_outliers(
        d["relative_error"], d["f_EOM"], d["f_LR"], molecules=d.get("molecules")
    )

    print(f"\n{'='*60}")
    print(f"  Outliers for {method}  ({len(out_vals)} found)")
    print(f"{'='*60}")

    if len(out_vals) == 0:
        print("  None")
    else:
        header = f"  {'Molecule':<20}" if out_mols is not None else ""
        print(f"{header}  {'Rel. Error (%)':>15}  {'f_EOM':>12}  {'f_LR':>12}")
        print(f"  {'-'*57}")

        for i in range(len(out_vals)):
            mol_str = f"  {out_mols[i]:<20}" if out_mols is not None else ""
            print(f"{mol_str}  {out_vals[i]:>+15.4f}  {out_eom[i]:>12.6f}  {out_lr[i]:>12.6f}")


# ==============================================================================================
# FORMAT PLOT AND PLOT OSCILLATOR STRENGTH VALUES
# ==============================================================================================

plt.figure(figsize=(7,8))

for name, d in datasets.items():
    plt.boxplot(
        d["relative_error"],
        positions=[d["position"]],
        patch_artist=True,
        widths=0.3,
        boxprops={"facecolor": d["color"]},
        flierprops={
            "marker": 'o', 
            "markerfacecolor": 'black', 
            "markeredgecolor":'black', 
            "markersize": "5"},
        tick_labels=[name],
    )

plt.axhline(0, color='gray', linestyle='--')
plt.ylabel(r"$(f_{\mathrm{EOM}}-f_{\mathrm{LR}})/f_{\mathrm{LR}}$ (%)")

# ===============================================================================================
# CHECK FONT IS HELVETICA
# ===============================================================================================

ax = plt.gca()
print("X-axis font: ", ax.xaxis.get_label().get_fontproperties().get_name())
print("Y-axis font: ", ax.yaxis.get_label().get_fontproperties().get_name())
print("Tick label font: ", ax.get_xticklabels()[0].get_fontproperties().get_name())


# ================================================================================================
# SAVE
# ================================================================================================

plt.savefig("data/normalised-lr-v-eom.png", dpi=600)
plt.show()
