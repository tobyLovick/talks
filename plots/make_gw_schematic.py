"""
Slide 4 schematic: frequency-domain GW data d_i and template h_i.

Shows (on a log-log ASD plot):
  - Noise floor sqrt(S_i)  — grey shaded / dashed
  - Template |h_i|         — smooth blue curve (chirp shape ~ f^{-7/6})
  - Strain data |d_i|      — noisy orange line
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

mpl.rcParams.update({
    "font.family": "serif",
    "font.size": 12,
    "axes.labelsize": 13,
    "figure.dpi": 150,
})

rng = np.random.default_rng(7)

# Frequency axis (log-spaced, 20-800 Hz)
f = np.geomspace(20, 800, 600)

# --- Noise floor: rough LIGO-shape ASD ---------------------------------
# Seismic wall at low f, flat mid, rising at high f
asd_floor = (
    2e-23 * (20 / f)**4          # seismic at low f
    + 4e-24                      # flat floor
    + 3e-25 * (f / 200)**2       # photon shot at high f
)

# --- Template: chirp amplitude ~ f^{-7/6}, windowed --------------------
f_isco = 300.0   # rough ISCO frequency for ~30 Msun merger
h_amp = 8e-24 * (f / 50)**(-7/6) * np.exp(-((f / f_isco)**4))
h_amp = np.where(f < 25, 0, h_amp)   # below sensitivity band

# --- Data: template + noise --------------------------------------------
# Noise realization: log-normal around ASD floor
noise_real = asd_floor * np.exp(rng.normal(0, 0.35, len(f)))
d_amp = np.sqrt(h_amp**2 + noise_real**2) * np.exp(rng.normal(0, 0.15, len(f)))

C0  = "#1f77b4"   # blue  — template
C1  = "#ff7f0e"   # orange — data
Cg  = "#aaaaaa"   # grey  — noise floor

fig, ax = plt.subplots(figsize=(5.5, 3.8))

# Data
ax.plot(f, d_amp, color=C1, lw=0.9, alpha=0.85, zorder=3,
        label=r"Data $|d_i|$")

# Template
ax.plot(f, h_amp, color=C0, lw=2.2, zorder=4,
        label=r"Template $|h_i|$")

ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("Frequency")
ax.set_ylabel(r"Strain")
ax.set_xlim(25, 450)
ax.set_ylim(d_amp[(f >= 25) & (f <= 450)].min() * 0.5,
            d_amp[(f >= 25) & (f <= 450)].max() * 2.0)
ax.tick_params(labelbottom=False, labelleft=False, which="both")
ax.set_xticks([])
ax.set_yticks([])
ax.legend(fontsize=10, frameon=True, framealpha=0.9, loc="upper right")

fig.tight_layout()
fig.savefig("gw_schematic.pdf", bbox_inches="tight")
print("Saved gw_schematic.pdf")
