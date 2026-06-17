"""
Slide 5 schematic: misestimated error bars, single panel.

True noise sigma = 2. Fiducial (Welch-like) noise = 1.
Show fixed sigma=1 bars with exclamation marks on apparent outliers,
underlaid with large grey sigma~2 bars showing what the marginalised
noise model infers.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

mpl.rcParams.update({
    "font.family": "serif",
    "font.size": 13,
    "axes.labelsize": 14,
    "figure.dpi": 150,
})

rng = np.random.default_rng(42)

m, b = 1.2, 0.5
x = np.array([0.5, 1.2, 2.1, 3.0, 3.8, 5.0])
y_true = m * x + b

sigma_true = 2.0
sigma_fixed = 1.0

y_obs = y_true + rng.normal(0, sigma_true, size=len(x))

x_line = np.linspace(0.0, 5.5, 200)
y_line = m * x_line + b

C0 = "#1f77b4"
Cg = "#aaaaaa"

sigma_grey = np.array([0.8, 2.1, 2.0, 2.0, 3.2, 2.8])

def make_plot(ax, show_grey):
    if show_grey:
        ax.errorbar(
            x, y_obs, yerr=sigma_grey,
            fmt="none", ecolor=Cg, elinewidth=6, capsize=0,
            alpha=0.45, zorder=1, label=r"Inferred Noise",
        )
    ax.plot(x_line, y_line, color="k", lw=2.2, ls="--", zorder=3, label="Best Fit")
    ax.errorbar(
        x, y_obs, yerr=sigma_fixed,
        fmt="o", color="orange", ecolor="orange",
        elinewidth=1.8, capsize=4, capthick=1.8,
        markersize=5, zorder=4, label=r"Fixed Noise",
    )
    for xi, yi in zip(x, y_obs):
        if abs(yi - (m * xi + b)) > 1.4 * sigma_fixed:
            ax.text(xi + 0.12, yi + 0.35, "!", color="orange",
                    fontsize=16, fontweight="bold", zorder=5)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_xlim(0.0, 5.7)
    ax.tick_params(direction="in")
    ax.legend(fontsize=11, frameon=True, framealpha=0.9, loc="upper left")

for show_grey, fname in [(False, "noise_schematic_fixed.pdf"),
                         (True,  "noise_schematic.pdf")]:
    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    make_plot(ax, show_grey)
    fig.tight_layout()
    fig.savefig(fname, bbox_inches="tight")
    print(f"Saved {fname}")
    plt.close(fig)
