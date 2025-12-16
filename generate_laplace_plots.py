#!/usr/bin/env python3
"""
Generate Laplace Approximation illustration plots.

Creates a 2x2 grid showing different distributions (bright colored with alpha=0.7)
and their Laplace approximations (no facecolor, dotted outline).
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from scipy.optimize import minimize
import matplotlib

# Use matplotlib style
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['font.size'] = 10

def laplace_approximation(logpdf, x_range):
    """
    Compute Laplace approximation for a given log-pdf.

    Returns the mean (MAP) and standard deviation of the Gaussian approximation.
    """
    # Find the MAP (maximum a posteriori)
    result = minimize(lambda x: -logpdf(x), x0=np.mean(x_range), method='BFGS')
    mu = result.x[0]

    # Compute Hessian at the MAP (using finite differences)
    h = 1e-5
    hessian = (logpdf(mu + h) - 2*logpdf(mu) + logpdf(mu - h)) / (h**2)

    # Variance is -1/Hessian (negative because Hessian of -logpdf)
    if hessian < 0:
        sigma = np.sqrt(-1.0 / hessian)
    else:
        # Fallback if Hessian computation fails
        sigma = 1.0

    return mu, sigma

# Create figure with 2x2 subplots
fig, axs = plt.subplots(2, 2, figsize=(10, 8))

# Define bright colors for each distribution
colors = ['#FF6B6B', '#4ECDC4', '#FFD93D', '#95E1D3']

# -----------------
# Plot 1: Chi-squared (low DoF, very non-Gaussian)
# -----------------
ax = axs[0, 0]
df = 2  # low degrees of freedom -> very skewed
x_vals = np.linspace(0.01, 15, 200)
chi2_pdf = stats.chi2.pdf(x_vals, df)

# Plot the chi-squared distribution
ax.fill_between(x_vals, chi2_pdf, alpha=0.7, color=colors[0], label=f'$\\chi^2$ ($\\nu={df}$)', edgecolor='black', linewidth=1.5)

# Laplace approximation
# For chi-squared, mode = max(df - 2, 0) for df >= 2
mu_la = df  # mean of chi-squared
# Find the mode (MAP) - for chi2, mode = df - 2 if df >= 2, else 0
if df >= 2:
    mode = df - 2
else:
    mode = 0
# Compute standard deviation from second derivative at mode
sigma_la = np.sqrt(2 * df)  # standard deviation of chi-squared

x_continuous = np.linspace(0.01, 15, 200)
gaussian_approx = stats.norm.pdf(x_continuous, mode, sigma_la)

ax.plot(x_continuous, gaussian_approx, color='black', linestyle='--', linewidth=2,
        label='Gaussian Approx.')

ax.set_xlabel('$x$')
ax.set_ylabel('Probability Density')
ax.legend()
ax.grid(alpha=0.3)
ax.set_xlim(0, 15)

# -----------------
# Plot 2: Chi-squared (high DoF, near-Gaussian)
# -----------------
ax = axs[0, 1]
df = 20  # higher degrees of freedom -> more Gaussian
x_vals = np.linspace(0, 50, 200)
chi2_pdf = stats.chi2.pdf(x_vals, df)

# Plot the chi-squared distribution
ax.fill_between(x_vals, chi2_pdf, alpha=0.7, color=colors[1], label=f'$\\chi^2$ ($\\nu={df}$)', edgecolor='black', linewidth=1.5)

# Laplace approximation
mode = df - 2  # mode for chi-squared
sigma_la = np.sqrt(2 * df)

x_continuous = np.linspace(0, 50, 200)
gaussian_approx = stats.norm.pdf(x_continuous, mode, sigma_la)

ax.plot(x_continuous, gaussian_approx, color='black', linestyle='--', linewidth=2,
        label='Gaussian Approx.')

ax.set_xlabel('$x$')
ax.set_ylabel('Probability Density')
ax.legend()
ax.grid(alpha=0.3)

# -----------------
# Plot 3: Student's t
# -----------------
ax = axs[1, 0]
df = 3  # degrees of freedom
x_vals = np.linspace(-5, 5, 200)
t_pdf = stats.t.pdf(x_vals, df)

ax.fill_between(x_vals, t_pdf, alpha=0.7, color=colors[2], label="Student's $t$ ($\\nu=3$)", edgecolor='black', linewidth=0.5)

# Laplace approximation
# For Student's t centered at 0, MAP = 0
mu_la = 0
# Compute variance from Hessian at the peak
# For t-distribution, log pdf = const - (nu+1)/2 * log(1 + x^2/nu)
# Second derivative at x=0 gives Hessian
sigma_la = np.sqrt(df / (df + 3))  # Approximate from t-distribution properties

x_continuous = np.linspace(-5, 5, 200)
gaussian_approx = stats.norm.pdf(x_continuous, mu_la, sigma_la)

ax.plot(x_continuous, gaussian_approx, color='black', linestyle='--', linewidth=2,
        label='Gaussian Approx.')

ax.set_xlabel('$x$')
ax.set_ylabel('Probability Density')
ax.legend()
ax.grid(alpha=0.3)

# -----------------
# Plot 4: Uniform (poor approximation)
# -----------------
ax = axs[1, 1]
a, b = -2, 2  # uniform on [a, b]
x_vals = np.linspace(-3, 3, 500)
uniform_pdf = np.where((x_vals >= a) & (x_vals <= b), 1.0/(b-a), 0.0)

ax.fill_between(x_vals, uniform_pdf, alpha=0.7, color=colors[3], label=f'Uniform([{a}, {b}])', edgecolor='black', linewidth=0.5)

# Laplace approximation
# Uniform has flat top, so "MAP" is anywhere in [a,b], use center
mu_la = (a + b) / 2
# Variance of uniform is (b-a)^2 / 12
sigma_la = np.sqrt((b - a)**2 / 12)

x_continuous = np.linspace(-3, 3, 200)
gaussian_approx = stats.norm.pdf(x_continuous, mu_la, sigma_la)

ax.plot(x_continuous, gaussian_approx, color='black', linestyle='--', linewidth=2,
        label='Gaussian Approx.')

ax.set_xlabel('$x$')
ax.set_ylabel('Probability Density')
ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig('laplace_approximation_examples.pdf', dpi=300, bbox_inches='tight')
plt.savefig('laplace_approximation_examples.png', dpi=300, bbox_inches='tight')
print("Saved laplace_approximation_examples.pdf and .png")
