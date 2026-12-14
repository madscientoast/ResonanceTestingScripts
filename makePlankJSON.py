import json
import pandas as pd
import sys

# #plank_num = numbers = list(range(1, 21))
# #plank_num.pop(1) # Did not measure L1 02 yet
# plank_num = numbers = list(range(1, 18))
# print(plank_num[16])
# plank_num.pop(16) # Did not measure L1 02 yet

# Load spreadsheet #
data = pd.read_csv(sys.argv[1], skipinitialspace=True)
layer = sys.argv[2]

plank_num = data['plank num'].tolist()
mass = data['mass'].tolist()
freq = data['mean freq'].tolist()
freq_error = data['freq error'].tolist()
ym = data["Y"].tolist()
ym_error = data['Y error'].tolist()

results = {
    f"L1_{num:02d}": {
        "num": num,
        "mass": m,
        "frequency": f,
        "freq_error": fe,
        "youngs_modulus": y,
        "youngs_modulus_error": ye
    }
    for num, m, f, fe, y, ye in zip(plank_num, mass, freq, freq_error, ym, ym_error)
}

# Save JSON
with open(f"{layer}_Top_Results.json", "w") as f:
    json.dump(results, f, indent=4)