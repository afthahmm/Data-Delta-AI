
from decimal import Decimal

from data_comparison.services.grouped_comparison import (
    calculate_change
)


# Example monthly expenses
examples = [
    ("Food", 6000, 7500),
    ("Rent", 12000, 12000),
    ("Travel", 2500, 1800),
    ("New Category", 0, 1000)
]


print("MONTHLY EXPENSE COMPARISON")

for category, old, new in examples:

    result = calculate_change(old, new)

    percentage = result["percent_change"]

    if percentage is None:
        percentage_text = "N/A (no old baseline)"
    else:
        percentage_text = f"{percentage:.2f}%"

    print(
        category,
        "| Difference:", result["difference"],
        "| Percentage:", percentage_text
    )


# Check calculations automatically
food = calculate_change(6000, 7500)
rent = calculate_change(12000, 12000)
travel = calculate_change(2500, 1800)
zero = calculate_change(0, 1000)

assert food["difference"] == Decimal("1500")
assert food["percent_change"] == Decimal("25")

assert rent["percent_change"] == Decimal("0")

assert travel["difference"] == Decimal("-700")
assert travel["percent_change"] == Decimal("-28")

assert zero["percent_change"] is None

print("\nPASS: Percentage calculations verified")
