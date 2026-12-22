#!/usr/bin/env python3
from pathlib import Path
import sys
import pandas as pd

YEARS = list(range(1394, 1403))
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data" / "years"

REQUIRED_COLUMNS = ['ID', 'Year', 'Urban_Rural', 'Province', 'Tenure', 'House_Area', 'Gross_Expenditure', 'Housing, Water, Electricity, Gas and Other Fuels', 'Food and Non-Alcoholic Beverages', 'Health', 'Education Services', 'Furnishings Household Equipment and Routine Household Maintenance', 'Recreation and Culture', 'Family_Size', 'Head_Age', 'Number_of_Childs', 'Head_Years_of_Schooling', 'Weight', 'OECD_Modified_Equivalence_Scale', 'Income_Decile_OECD_Modified', 'Head_Sex']

errors = []
warnings = []
files = {}

print("Checking:", DATA_DIR)
for year in YEARS:
    matches = sorted(DATA_DIR.glob(f"*{year}*.xlsx"))
    if len(matches) == 0:
        errors.append(f"Missing Excel workbook for year {year}.")
        continue
    if len(matches) > 1:
        errors.append(
            f"Multiple workbooks match year {year}: " +
            ", ".join(p.name for p in matches)
        )
        continue
    files[year] = matches[0]

if errors:
    print("\nDATA VALIDATION FAILED")
    for e in errors:
        print("ERROR:", e)
    sys.exit(1)

print("\nFound all 9 yearly workbooks:")
for year, path in files.items():
    print(f"  {year} -> {path.name}")

for year, path in files.items():
    try:
        df = pd.read_excel(path, nrows=10)
    except Exception as exc:
        errors.append(f"Could not read {path.name}: {exc}")
        continue

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        errors.append(
            f"{path.name} is missing required columns: {missing}"
        )

    if "Year" in df.columns:
        observed = pd.to_numeric(df["Year"], errors="coerce").dropna().astype(int).unique()
        if len(observed) and year not in observed:
            warnings.append(
                f"{path.name} filename matches {year}, but sampled Year values are {observed.tolist()}."
            )

if errors:
    print("\nDATA VALIDATION FAILED")
    for e in errors:
        print("ERROR:", e)
    if warnings:
        for w in warnings:
            print("WARNING:", w)
    sys.exit(1)

print("\nColumn check passed.")
for w in warnings:
    print("WARNING:", w)

print("\nREADY: open FINAL_housing_cost_pressure_analysis.ipynb and use Restart Kernel + Run All.")
