
import matplotlib.pyplot as plt
import json
import numpy as np

# Load JSON file
with open("L2_Top_Results.json", "r") as file:
    data = json.load(file)

# Extract values
mass = np.array([
    plank["mass"] for plank in data.values()
], dtype=float)

freq = np.array([
    plank["frequency"] for plank in data.values()
], dtype=float)

# Assign bin-size as freq error (Hz)
freq_err = np.full_like(freq, 0.73)

# Weighted linear fit
slope, intercept = np.polyfit(
    mass, freq, 1, w=1/freq_err
)

# Calculate fitted values
freq_pred = slope * mass + intercept

# Calculate chi-square and reduced chi-square
chi2 = np.sum(((freq - freq_pred) / freq_err)**2)
dof = (len(freq)) - 2
chi2_red = chi2 / dof

print(f"Slope: {slope:.4f}")
print(f"Intercept: {intercept:.4f}")
print(f"Chi-square: {chi2:.3f}")
print(f"DOF: {dof}")
print(f"Reduced chi-square: {chi2_red:.3f}")

# Plot data with uncertainties
plt.errorbar(
    mass, freq, yerr=freq_err,
    fmt='o', capsize=3, label="Data"
)

# Generate trend line
x_fit = np.linspace(min(mass), max(mass), 100)
y_fit = slope * x_fit + intercept

# Plot trend line
plt.plot(
    x_fit, y_fit, 'r--',
    label=fr"Linear Fit ($\chi^2/\mathrm{{dof}}={chi2_red:.2f}$)"
)

# Labels
plt.title("Mean Frequency of L2 Planks (Top)")
plt.xlabel("mass (g)")
plt.ylabel("Frequency (Hz)")
plt.ylim(80, 120) # Change for each plank
plt.legend()

plt.tight_layout()
plt.savefig("L2_Top_freq_scatter.png", dpi=300)
plt.show()
