# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "matplotlib~=3.10.9",
#     "numpy~=2.2",
#     "pandas~=2.3",
# ]
# ///

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from matplotlib import rcParams
from matplotlib.colors import to_rgba
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator

# =============================================================================
# DEFINING FILES, COLORS AND METHODS FOR PLOTTING
# =============================================================================

BASE_DIR = Path(__file__).parent

FILES = {
    "cc2-svp": "all_cc2_svp_data.out",
    "cc2": "all_cc2_avdz_data.out",
    "eom-ccsd": "all_ccsd_avdz_data.out",
    "cc3-svp": "all_cc3_svp_data.out",
    "cc3": "all_cc3_avdz_data.out",
}

COLORS = {
    "cc2": to_rgba("#440154"),
    "eom-ccsd": to_rgba("#fde725"),
    "composite": to_rgba("#7ad151"),
    "cc3": to_rgba("#2a788e"),
}

LABELS = {
    "cc2": "CC2",
    "eom-ccsd": "CCSD",
    "composite": "CC2/3",
    "cc3": "CC3",
}

PLOT_METHODS = ["cc2", "eom-ccsd", "composite", "cc3"]


# =============================================================================
# OPTIONAL: SETTING GLOBAL FONT TO HELVETICA
# =============================================================================

helvetica_path = Path(r"C:\Users\wu24135\AppData\Local\Microsoft\Windows\Fonts\Helvetica_0.ttf")  #update to font location in your system

if helvetica_path.exists():
    fm.fontManager.addfont(helvetica_path)            
    font_name = fm.FontProperties(fname=helvetica_path).get_name()
    rcParams["font.family"] = font_name
    rcParams["mathtext.fontset"] = "custom"          
    rcParams["mathtext.rm"] = font_name
    rcParams["mathtext.it"] = f"{font_name}:italic"
    rcParams["mathtext.bf"] = f"{font_name}:bold"
else:
    print(f"Helvetica not found: {helvetica_path}")

rcParams.update({
    "font.size": 18,
    "axes.labelsize": 18,
    "xtick.labelsize": 18,
    "ytick.labelsize": 18,
    "legend.fontsize": 18,
})


# =============================================================================
# LOADING DATA INTO A DATAFRAME
# =============================================================================

data = {}

for key, filename in FILES.items():
    path = BASE_DIR / filename

    if not path.exists():
        sys.exit(f"ERROR: File not found: {path}")

    data[key] = pd.read_csv(path, sep=r"\s+")


# =============================================================================
# CALCULATE CC2/3 EXCITATION ENERGIES AND OSCILLATOR STRENGTHS
# =============================================================================

# Combine the methods by water count, not by row position, so that a missing
# or reordered row in one file cannot silently mix different cluster sizes.
cc2, cc3_svp, cc2_svp = (
    data[k].set_index("WATER") for k in ("cc2", "cc3-svp", "cc2-svp")
)
if not (cc2.index.equals(cc3_svp.index) and cc2.index.equals(cc2_svp.index)):
    sys.exit(
        "ERROR: WATER values differ between "
        f"{FILES['cc2']}, {FILES['cc3-svp']} and {FILES['cc2-svp']}"
    )

composite = cc2.copy()

composite["ENERGY(eV)"] = (
    cc2["ENERGY(eV)"]
    + cc3_svp["ENERGY(eV)"]
    - cc2_svp["ENERGY(eV)"]
)

composite["OSCILLATOR"] = (
    cc2["OSCILLATOR"]
    * cc3_svp["OSCILLATOR"]
    / cc2_svp["OSCILLATOR"]
)

composite["WALL_TIME(s)"] = (
    cc2["WALL_TIME(s)"]
    + cc3_svp["WALL_TIME(s)"]
    + cc2_svp["WALL_TIME(s)"]
)

composite = composite.reset_index()

composite_path = BASE_DIR / "cc2_3_data.out"
composite.to_csv(composite_path, sep="\t", index=False)

data["composite"] = composite


# =============================================================================
# CONVERT OSCILLATOR STRENGTH
# =============================================================================

for df in data.values():
    df["OSCILLATOR"] = df["OSCILLATOR"] * 1e4


# =============================================================================
# FUNCTIONS FOR PLOTTING AND FORMATTING DATA
# =============================================================================

def plot_method(ax, key, x_col, y_col):
    """Plot one method using the standard or CC3 style."""

    is_cc3 = key == "cc3"

    ax.plot(
        data[key][x_col],
        data[key][y_col],
        color=COLORS[key],
        linewidth=1.5 if is_cc3 else 1.0,
        linestyle="-" if is_cc3 else "--",
        marker="*" if is_cc3 else "o",
        markersize=14 if is_cc3 else 8,
        label=LABELS[key],
    )


def fit_power_law(x, y):
    """Fit y = a*x^b in log space and return a, b, r²."""

    logx = np.log10(x)
    logy = np.log10(y)

    b, loga = np.polyfit(logx, logy, 1)
    a = 10**loga

    y_fit_log = np.polyval([b, loga], logx)

    ss_res = np.sum((logy - y_fit_log) ** 2)
    ss_tot = np.sum((logy - logy.mean()) ** 2)
    r2 = 1 - ss_res / ss_tot

    return a, b, r2


def format_power_law(a, b):
    """Format a*x^b for a matplotlib legend."""

    exponent = int(np.floor(np.log10(abs(a))))
    coefficient = a / 10**exponent

    return rf"${coefficient:.2f}\times10^{{{exponent}}}N^{{{b:.2f}}}$"


def plot_timing_fit(ax, key, method_handles, fit_handles):
    """Plot timing data and its log-log power-law fit."""

    x = data[key]["BASIS"].to_numpy()
    y = data[key]["WALL_TIME(s)"].to_numpy()

    a, b, r2 = fit_power_law(x, y)

    # Smooth fitted curve
    x_fit = np.linspace(x.min(), x.max(), 200)
    y_fit = a * x_fit**b

    is_cc3 = key == "cc3"

    # Data points
    ax.scatter(
        x,
        y,
        color=COLORS[key],
        marker="*" if is_cc3 else "o",
        s=14**2 if is_cc3 else None,
    )

    # Method legend handle
    method_handles.append(
        Line2D(
            [],
            [],
            marker="*" if is_cc3 else "o",
            markersize=14 if is_cc3 else 8,
            color=COLORS[key],
            linestyle="None",
            label=LABELS[key],
        )
    )

    # Fitted curve
    line, = ax.plot(
        x_fit,
        y_fit,
        color=COLORS[key],
        linestyle="--",
        linewidth=1.5,
        label=format_power_law(a, b),
    )

    fit_handles.append(line)

    print(f"{LABELS[key]}: y = {a:.3e} N^{b:.2f}, R² = {r2:.4f}")


# =============================================================================
# FIGURE LAYOUT
# =============================================================================

fig = plt.figure(figsize=(12, 10))

gs = fig.add_gridspec(
    2,
    2,
    wspace=0,
    hspace=0,
)

ax_top = fig.add_subplot(gs[0, 0])
ax_bottom = fig.add_subplot(gs[1, 0], sharex=ax_top)
ax_right = fig.add_subplot(gs[:, 1])

ax_top.tick_params(axis="x", labelbottom=False, which="both", length=0)

for ax in (ax_top, ax_bottom):
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))


# =============================================================================
# PLOTTING EXCITATION ENERGY IN ax_top
# =============================================================================

for key in PLOT_METHODS:
    plot_method(
        ax_top,
        key,
        "WATER",
        "ENERGY(eV)",
    )

ax_top.set_ylabel("Excitation energy (eV)")
ax_top.text(
    0.98, 0.02, "A",
    transform=ax_top.transAxes,
    fontsize=18,
    fontweight="bold",
    ha="right",
    va="bottom",
)

ax_top.legend(loc="lower right", frameon=False, fontsize=15)


# =============================================================================
# PLOTTING OSCILLATOR STRENGTH IN ax_bottom
# =============================================================================

for key in PLOT_METHODS:
    plot_method(
        ax_bottom,
        key,
        "WATER",
        "OSCILLATOR",
    )

# Water-number guide lines
for x in data["cc2"]["WATER"]:
    ax_top.axvline(x, color="gray", linestyle="dotted", alpha=0.2)
    ax_bottom.axvline(x, color="gray", linestyle="dotted", alpha=0.2)

ax_bottom.set_ylabel(r"Oscillator strength ($\times10^{-4}$)")
ax_bottom.set_xlabel("Number of water molecules")
ax_bottom.text(
    0.98, 0.90, "B",
    transform=ax_bottom.transAxes,
    fontsize=18,
    fontweight="bold",
    ha="right",
    va="bottom",
)


# =============================================================================
# PLOTTING WALL TIME DATA AND POWER LAW FIT
# =============================================================================

method_handles = []
fit_handles = []

for key in PLOT_METHODS:
    plot_timing_fit(
        ax_right,
        key,
        method_handles,
        fit_handles,
    )

ax_right.legend(
    handles=fit_handles,
    loc="lower right",
    frameon=True,
    facecolor="none",
    edgecolor="none",
    bbox_to_anchor=(1.02, -0.01),
    fontsize=15,
)

ax_right.set(
    xlabel="Number of basis functions",
    ylabel="Wall time (s)",
    xscale="log",
    yscale="log",
)

ax_right.yaxis.tick_right()
ax_right.yaxis.set_label_position("right")

ax_right.text(
    0.07, 0.95, "C",
    transform=ax_right.transAxes,
    fontsize=18,
    fontweight="bold",
    ha="right",
    va="bottom",
)


# =============================================================================
# CHECK FONT
# =============================================================================

print(
    "X-axis font:",
    ax_right.xaxis.get_label().get_fontproperties().get_name(),
)
print(
    "Y-axis font:",
    ax_right.yaxis.get_label().get_fontproperties().get_name(),
)
print(
    "Tick font:",
    ax_right.get_xticklabels()[0].get_fontproperties().get_name(),
)


# =============================================================================
# SAVE
# =============================================================================

plt.savefig(
    BASE_DIR / "accuracy_v_scalability_plot.png",
    dpi=600,
    bbox_inches="tight",
)

plt.show()
