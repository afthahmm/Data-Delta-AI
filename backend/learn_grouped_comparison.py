
import pandas as pd
from decimal import Decimal

from data_comparison.services.grouped_comparison import (
    compare_grouped_data
)


# September expenses
september = pd.DataFrame({
    "Category": ["Food", "Rent", "Food", "Travel"],
    "Amount": [4000, 12000, 2000, 2500]
})


# October expenses
october = pd.DataFrame({
    "Category": ["Food", "Rent", "Food", "Travel"],
    "Amount": [5000, 12000, 2500, 1800]
})


# Run grouped comparison
result = compare_grouped_data(
    september,
    october,
    "Category",
    "Amount"
)


# Display category-wise results
print("SEPTEMBER VS OCTOBER")

for row in result["rows"]:

    percentage = row["percent_change"]

    if percentage is None:
        percent_text = "N/A"
    else:
        percent_text = f"{percentage:.2f}%"

    print(
        row["category"],
        "| September:", row["old"],
        "| October:", row["new"],
        "| Difference:", row["difference"],
        "| Change:", percent_text
    )


# Display overall totals
summary = result["summary"]

print("\nOVERALL SUMMARY")

print("September Total:", summary["old"])
print("October Total:", summary["new"])
print("Overall Difference:", summary["difference"])

print(
    "Overall Percentage:",
    f'{summary["percent_change"]:.2f}%'
)


# Verify results automatically
rows_by_category = {
    row["category"]: row
    for row in result["rows"]
}

assert (
    rows_by_category["Food"]["difference"]
    == Decimal("1500")
)

assert (
    rows_by_category["Food"]["percent_change"]
    == Decimal("25")
)

assert (
    rows_by_category["Travel"]["percent_change"]
    == Decimal("-28")
)

assert summary["old"] == Decimal("20500")
assert summary["new"] == Decimal("21300")
assert summary["difference"] == Decimal("800")

print("\nPASS: Grouped comparison verified")
