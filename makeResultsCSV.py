'''
This script:
    - extracts frequency information from Resonance Testing CSVs
    - uses extracted frequency and given mass to calculate Young's modulus
    - consolidates frequency, error, mass, and Young's modulus into a CSV that can be used
        with existing makePlankJSON.py

This script accepts as arguments:
    [1] directory housing DFT spectrum magnitudes from resonance testing
    [2] plank layer of interest
    [3] CSV of measured plank masses in grams
'''

import pandas as pd
import numpy as np
import sys
import glob
import math

data_dir = sys.argv[1]
freq_csv_list = glob.glob(f"{data_dir}/*.csv")
layer = sys.argv[2]
mass_df = pd.read_csv(sys.argv[3], skipinitialspace=True)
mass_list = mass_df['mass'].tolist()
avg_mass = sum(m for m in mass_list if not math.isnan(m)) / sum(1 for m in mass_list if not math.isnan(m))

n_planks = {
    "L1": 20,
    "L2": 26
}    


def find_peak(frequency, magnitude, f_min, f_max, n_points=5):

    # Restrict data to specified frequency window
    mask = (frequency >= f_min) & (frequency <= f_max)

    f = frequency[mask]
    m = magnitude[mask]

    if len(f) < n_points:
        raise ValueError("Not enough points in the selected frequency window.")

    # Find maximum within window
    i = np.argmax(m)

    # Select points around the maximum
    half = n_points // 2
    start = max(0, i - half)
    end = min(len(f), i + half + 1)

    # Fit parabola in log-frequency space
    x = np.log(f[start:end])
    y = m[start:end]

    a, b, c = np.polyfit(x, y, 2)

    if a >= 0:
        return f[i], None, "No valid maximum from fit"

    # Calculate fitted peak frequency
    peak_frequency = np.exp(-b / (2*a))

    # Check if fitted peak lies within selected window
    if not (f_min <= peak_frequency <= f_max):
        return f[i], None, "Fitted peak outside window"

    # Check whether maximum is at the edge of the search window
    if i == 0 or i == len(f)-1:
        warning = "Maximum at window boundary"
    else:
        warning = "OK"

    # Estimate local frequency-bin spacing
    spacing = np.diff(f)
    local_spacing = np.mean(spacing[max(0, i-1):min(len(spacing), i+1)])

    grid_uncertainty = local_spacing

    return peak_frequency, grid_uncertainty, warning

def combine_measurements(frequencies):

    frequencies = np.asarray(frequencies)

    N = len(frequencies)

    mean_freq = np.mean(frequencies)
    std_dev = np.std(frequencies, ddof=1)
    std_error = std_dev / np.sqrt(N)

    return N, mean_freq, std_dev, std_error

def calc_Y(m, f, L):
    h = 0.000254
    b = 0.138
    d = 0.0038 - (2*h)

    # Combined cross-sectional area
    A = 2 * b * h

    # Total volume (excluding foam)
    V = A * L

    # Density (m = total mass in kg)
    rho = m / V;

    # Combined moment of inertia
    I = 2 * ( ((b * np.power(h, 3)) / 12) +  (b * h * np.power(d / 2, 2)) )

    # Calculate Young's modulus
    result = (np.power(2 * np.pi * f, 2) * np.power(L, 4) * rho * A) / (np.power(1.5 * np.pi, 4) * I)

    return result / 1e9 # GPa

freq_uncert_plank_test = {}

for file in (freq_csv_list):
    # get test info from file name
    filename = file[len(data_dir):]
    filename_sep = filename.split('_')
    plank_num = int(filename_sep[1])
    side = filename_sep[2]
    if not (side == "Top"): continue
    version = int(filename_sep[-1][4])

    # open csv and get peak frequency
    data = pd.read_csv(file)

    if data.columns[0] == "DFT Spectrum":
        frequencies = data.iloc[4:, 0].to_numpy().astype(float)
        magnitudes = data.iloc[4:, 1].to_numpy().astype(float)
    elif data.columns[0] == "Sweeped Octave":
        frequencies = data.iloc[3:, 0].to_numpy().astype(float)
        magnitudes = data.iloc[3:, 1].to_numpy().astype(float)
    else:
        print(f"Data for plank {layer} {plank_num} measured as {data.columns[0]}, could not compute")
        continue

    # constrain around expected peak to prevent harmonics from interfereing with calculations
    if (layer == "L1"):
        fmin, fmax = 250, 300
    if (layer == "L2"):
        fmin, fmax = 100, 150
    peak, grid_uncertainty, warning = find_peak(frequencies, magnitudes, fmin, fmax)

    freq_uncert_plank_test.setdefault(plank_num, {})[version] = (peak, grid_uncertainty)

plank_data = {
    'plank num': [],
    'mean freq': [],
    'freq error': [],
    'Y': [],
    'Y error': [],
    'mass': []
}

for i in range(1, n_planks[layer]+1):
    plank_data['plank num'].append(i)
    mass = mass_list[i-1]
    # plank_data['mass'].append(mass)
    if (math.isnan(mass)): mass = avg_mass
    plank_data['mass'].append(mass)
    if i not in freq_uncert_plank_test: 
        plank_data['mean freq'].append(None)
        plank_data['freq error'].append(None)
        plank_data['Y'].append(None)
        plank_data['Y error'].append(None)
        continue
    plank_freq_list = freq_uncert_plank_test[i]
    plank_frequencies = []
    plank_grid_errors = []
    j = 1
    while len(plank_frequencies) < len(plank_freq_list):
        if j in plank_freq_list:
            plank_frequencies.append(plank_freq_list[j][0])
            plank_grid_errors.append(plank_freq_list[j][1])
        j += 1
    N, mean_freq, std_dev, std_error = combine_measurements(plank_frequencies)
    combined_freq_error = np.sqrt(std_error**2 + np.mean(plank_grid_errors)**2)
    plank_data['mean freq'].append(mean_freq)
    plank_data['freq error'].append(combined_freq_error)

    if (layer == "L1"):
        L = 0.33
    if (layer == "L2"):
        L = 0.517
    Y = calc_Y(mass/1000, mean_freq, L)

    plank_data['Y'].append(Y)
    plank_data['Y error'].append(2*combined_freq_error*(Y/mean_freq))

# print(plank_data)
plank_df = pd.DataFrame(plank_data)
plank_df.to_csv(f"{layer}_results.csv", index=False, na_rep="None")

