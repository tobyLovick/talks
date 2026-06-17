"""
Slide 3 schematic: new-physics vs systematic parameter.

Top:    New-physics parameter (e.g. w0).
        Uniform prior on [-2, 2]; posterior ~ N(-0.97, 0.5^2).

Bottom: Two square panels with arrow between them.
        Left:  noise hyperparameter tau — tight prior, posterior barely moves.
        Right: Omega_m posterior with vs without noise marginalisation —
               marginalised posterior slightly wider and slightly shifted.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch
from scipy.stats import norm, uniform

C0 = "#1f77b4"   # blue  — posterior / with marginalisation
C1 = "#ff7f0e"   # orange — prior / without marginalisation
Cg = "#555555"   # grey

with plt.xkcd(scale=0.7, length=120, randomness=2):

    fig = plt.figure(figsize=(4.8, 6.2))

    # -----------------------------------------------------------------------
    # TOP: new-physics parameter
    # -----------------------------------------------------------------------
    ax_top = fig.add_axes([0.12, 0.58, 0.80, 0.36])

    x_wide = np.linspace(-2, 2, 500)

    # Uniform prior on [-2, 2] — normalise peak to 1
    prior_np = np.where((x_wide >= -2) & (x_wide <= 2), 1.0, 0.0)

    # Posterior ~ N(-0.97, 0.38) — normalise peak to 1
    post_np = norm.pdf(x_wide, -0.97, 0.38)
    post_np /= post_np.max()

    ax_top.fill_between(x_wide, prior_np, alpha=0.25, color=Cg)
    ax_top.plot(x_wide, prior_np, color=Cg, lw=1.8, label="Prior")
    ax_top.fill_between(x_wide, post_np, alpha=0.35, color=C1)
    ax_top.plot(x_wide, post_np, color=C1, lw=2.0, label="Posterior")

    ax_top.set_title(r"New-physics parameter ($w_0$)", fontsize=11)
    ax_top.set_xlabel(r"$w_0$", fontsize=11)
    ax_top.set_xlim(-2, 2)
    ax_top.set_yticks([])
    ax_top.legend(fontsize=9, frameon=False, loc="upper right")

    # -----------------------------------------------------------------------
    # BOTTOM LEFT: calibration parameter — prior barely changes
    # -----------------------------------------------------------------------
    ax_bl = fig.add_axes([0.08, 0.06, 0.36, 0.40])

    x_cal = np.linspace(-1.5, 1.5, 400)
    prior_cal = norm.pdf(x_cal, 0.0, 0.40)
    post_cal  = norm.pdf(x_cal, 0.03, 0.38)   # barely shifts — same colour, dashed
    ymax = prior_cal.max()
    prior_cal /= ymax
    post_cal  /= ymax

    ax_bl.fill_between(x_cal, prior_cal, alpha=0.25, color=C0)
    ax_bl.plot(x_cal, prior_cal, color=C0, lw=2.0, label="Prior")
    ax_bl.fill_between(x_cal, post_cal, alpha=0.25, color=C0)
    ax_bl.plot(x_cal, post_cal, color=C0, lw=2.0, ls="--", label="Posterior")

    ax_bl.set_title(r"Calibration parameter $a$", fontsize=10)
    ax_bl.set_xlabel(r"$a$", fontsize=11)
    ax_bl.set_xlim(-1.4, 1.4)
    ax_bl.set_yticks([])
    ax_bl.legend(fontsize=6, frameon=False, loc="lower center",
                 bbox_to_anchor=(0.5, 0.08))

    # -----------------------------------------------------------------------
    # BOTTOM RIGHT: Omega_m posterior with/without marginalisation
    # -----------------------------------------------------------------------
    ax_br = fig.add_axes([0.56, 0.06, 0.36, 0.40])

    x_om = np.linspace(0.255, 0.375, 400)
    post_no_marg = norm.pdf(x_om, 0.315, 0.016)
    post_marg    = norm.pdf(x_om, 0.319, 0.022)   # slightly wider, barely shifted
    ymax2 = post_no_marg.max()
    post_no_marg /= ymax2
    post_marg    /= ymax2

    ax_br.fill_between(x_om, post_no_marg, alpha=0.30, color=Cg)
    ax_br.plot(x_om, post_no_marg, color=Cg, lw=2.0, label="$a=0$")
    ax_br.fill_between(x_om, post_marg, alpha=0.35, color=C1)
    ax_br.plot(x_om, post_marg, color=C1, lw=2.0, label="Marginalised")

    ax_br.set_title(r"$\Omega_m$ posterior", fontsize=10)
    ax_br.set_xlabel(r"$\Omega_m$", fontsize=11)
    ax_br.set_xlim(0.26, 0.37)
    ax_br.set_yticks([])
    ax_br.legend(fontsize=6, frameon=False, loc="lower center",
                 bbox_to_anchor=(0.5, 0.0))

    # -----------------------------------------------------------------------
    # Arrow between bottom panels
    # -----------------------------------------------------------------------
    ax_arrow = fig.add_axes([0.44, 0.20, 0.12, 0.12])
    ax_arrow.set_xlim(0, 1)
    ax_arrow.set_ylim(0, 1)
    ax_arrow.axis("off")
    ax_arrow.annotate(
        "", xy=(0.95, 0.5), xytext=(0.05, 0.5),
        arrowprops=dict(arrowstyle="-|>", color=Cg, lw=1.5),
    )

fig.savefig("prior_posterior_schematic.pdf", bbox_inches="tight")
print("Saved prior_posterior_schematic.pdf")
