import matplotlib.pyplot as plt 
import json
import numpy as np
import sys

layer = sys.argv[1]

# Load JSON file
with open(f"{layer}_Top_Results.json", "r") as file:
    data = json.load(file)

# Extract Young's modulus values
Y = np.array([
    plank["youngs_modulus"]
    for plank in data.values()
], dtype=float)

plt.hist(Y, bins=5)

# Add titles and labels
plt.title(f"Young's Modulus of {layer} Planks (Top)")
plt.xlabel("Young's Modulus (GPa)")
plt.ylabel('Number of Planks')

# Display the plot
plt.savefig(f"{layer}_Top_YM_hist.png",dpi=300)