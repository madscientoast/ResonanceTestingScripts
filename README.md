# ResonanceTestingScripts
Scripts for FNAL CMS OT Plank Resonance Testing

# makeResultsCSV.py
Takes frequency data directory, plank layer information, and CSV of plank masses to find peak frequency per CSV, calculate Young's Modulus, and propagate error. Can then be used with makePlankJSON.py to produce a summary JSON that can be used with the plotting scripts.

Use: `python3 makeResultsCSV.py path/to/plank_freq_csvs/ L1|L2 path/to/plank_mass_file.csv`

# makePlankJSON.py
Takes CSV file with plank parameters and makes a convenient JSON file for future use/plotting.

Use: `python3 makePlankJSON.py path/to/plank_results.csv L1|L2`

# plotPlankHist.py
This makes a histogram of the Young's Moduli of each plank.

Use: `python3 plotPlankHist.py plotPlankHist.py L1|L2`

# plotPlankScatter.py
This makes a scatter plot of Plank mass (in grams) vs. Young's Modulus.

Use: `python3 plotPlankScatter.py L1|L2`

# plotPlankFreq.py
This makes a scatter plot of Plank mass (in grams) vs. the mean measured frequency of each plank.

Use: `python3 plotPlankFreq.py L1|L2`
