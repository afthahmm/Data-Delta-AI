
import pandas as pd

from data_comparison.services.grouped_sum import grouped_sum


# Create sample household expenses
expenses = pd.DataFrame({
    "Category": ["Food", "Rent", "Food", "Travel"],
    "Amount": [4000, 12000, 2000, 2500]
})

# Call our reusable function
result = grouped_sum(
    expenses,
    "Category",
    "Amount"
)

print("SEPTEMBER EXPENSE TOTALS")

for category, amount in result.items():
    print(category, ":", amount)

print("Grand Total:", sum(result.values()))

# Verify the calculation
assert result["Food"] == 6000
assert result["Rent"] == 12000
assert result["Travel"] == 2500

print("\nPASS: Grouped sum calculation")
