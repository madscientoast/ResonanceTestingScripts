import matplotlib.pyplot as plt 
import json
import numpy as np
import sys

layer = sys.argv[1]

# Load JSON file
with open(f"{layer}_Top_Results.json", "r") as file:
    data = json.load(file)

# Extract Young's modulus values
mass = np.array([
    plank["mass"]
    for plank in data.values()
    if not np.isnan(plank["mass"]) and not np.isnan(plank["youngs_modulus"])
], dtype=float)

Y = np.array([
    plank["youngs_modulus"]
    for plank in data.values()
    if not np.isnan(plank["mass"]) and not np.isnan(plank["youngs_modulus"])
], dtype=float)

# y_unc = np.full_like(Y, 2.0) # evaluated from max propagated error in spreadsheets
y_unc = np.array([
    plank["youngs_modulus_error"] for plank in data.values()
    if not np.isnan(plank["mass"]) and not np.isnan(plank["youngs_modulus"])
], dtype=float)

# Plot data with uncertainties
plt.errorbar(
    mass, Y, yerr=y_unc,
    fmt='o', capsize=3, label="Data"
)

# Add titles and labels
plt.title(f"Young's Modulus of {layer} Planks (Top)")
plt.xlabel("mass (g)")
plt.ylabel("Young's Modulus (GPa)")
plt.ylim(Y.min() - 20, Y.max() + 20)

# Fit linear trend line
slope, intercept = np.polyfit(mass, Y, 1, w=1/y_unc)
# Calculate fitted values
y_pred = slope * mass + intercept
# Calculate chi-square and reduced chi-square
chi2 = np.sum(((Y - y_pred) / y_unc)**2)
dof = (len(Y)) - 2
chi2_red = chi2 / dof

print(f"Slope: {slope:.4f}")
print(f"Intercept: {intercept:.4f}")
print(f"Chi-square: {chi2:.3f}")
print(f"DOF: {dof}")
print(f"Reduced chi-square: {chi2_red:.3f}")

# Generate trend line
x_fit = np.linspace(min(mass), max(mass), 100)
y_fit = slope * x_fit + intercept

# Plot trend line
plt.plot(
    x_fit, y_fit, 'r--',
    label=fr"Linear Fit ($\chi^2/\mathrm{{dof}}={chi2_red:.2f}$)"
)
plt.legend()

# Display the plot
plt.savefig(f"{layer}_Top_ym_scatter.png",dpi=300)
