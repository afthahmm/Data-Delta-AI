
import pandas as pd
from pathlib import Path

from data_comparison.services.grouped_sum import grouped_sum


# Locate the project's samples folder
samples_folder = (
    Path(__file__).resolve().parent.parent / "samples"
)

# Read September expenses
september = pd.read_csv(
    samples_folder / "september_expenses.csv",
    dtype="string"
)

# Read October expenses
october = pd.read_csv(
    samples_folder / "october_expenses.csv",
    dtype="string"
)

# Display available column names
print("September Columns:", september.columns.tolist())
print("October Columns:", october.columns.tolist())


# Calculate September category totals
september_totals = grouped_sum(
    september,
    "Category",
    "Amount"
)

# Calculate October category totals
october_totals = grouped_sum(
    october,
    "Category",
    "Amount"
)


# Display September totals
print("\nSEPTEMBER EXPENSES")

for category, amount in september_totals.items():
    print(category, ":", amount)

print("Grand Total:", sum(september_totals.values()))


# Display October totals
print("\nOCTOBER EXPENSES")

for category, amount in october_totals.items():
    print(category, ":", amount)

print("Grand Total:", sum(october_totals.values()))


# Check which categories appear in each month
september_categories = set(september_totals)
october_categories = set(october_totals)

print("\nCATEGORY CHECK")

print(
    "Only September:",
    sorted(september_categories - october_categories)
)

print(
    "Only October:",
    sorted(october_categories - september_categories)
)

print("\nPASS: Both expense files grouped successfully")
