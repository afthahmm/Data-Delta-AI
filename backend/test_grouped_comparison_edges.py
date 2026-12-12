
import pandas as pd
from decimal import Decimal

from data_comparison.services.grouped_comparison import (
    calculate_change,
    compare_grouped_data
)


# Test 1: Old amount is zero
zero_result = calculate_change(0, 1000)

assert zero_result["difference"] == Decimal("1000")
assert zero_result["percent_change"] is None

print("PASS: Zero baseline handled")


# Test 2: Both amounts are zero
both_zero = calculate_change(0, 0)

assert both_zero["difference"] == Decimal("0")
assert both_zero["percent_change"] is None

print("PASS: Both-zero case handled")


# Test 3: Category missing in new file
old_data = pd.DataFrame({
    "Category": ["Food", "Rent", "Travel"],
    "Amount": [6000, 12000, 2500]
})

new_data = pd.DataFrame({
    "Category": ["Food", "Rent"],
    "Amount": [7500, 12000]
})

try:
    compare_grouped_data(
        old_data,
        new_data,
        "Category",
        "Amount"
    )

except ValueError as error:
    assert "Category mismatch" in str(error)
    assert "Travel" in str(error)

    print("PASS: Missing new category rejected")

else:
    raise AssertionError(
        "Missing category was incorrectly accepted"
    )


# Test 4: Category missing in old file
old_data_2 = pd.DataFrame({
    "Category": ["Food"],
    "Amount": [6000]
})

new_data_2 = pd.DataFrame({
    "Category": ["Food", "Internet"],
    "Amount": [7500, 1000]
})

try:
    compare_grouped_data(
        old_data_2,
        new_data_2,
        "Category",
        "Amount"
    )

except ValueError as error:
    assert "Category mismatch" in str(error)
    assert "Internet" in str(error)

    print("PASS: Missing old category rejected")

else:
    raise AssertionError(
        "Missing category was incorrectly accepted"
    )


# Test 5: Explicit zero amount in old file
old_data_3 = pd.DataFrame({
    "Category": ["Food", "Internet"],
    "Amount": [6000, 0]
})

new_data_3 = pd.DataFrame({
    "Category": ["Food", "Internet"],
    "Amount": [7500, 1000]
})

result = compare_grouped_data(
    old_data_3,
    new_data_3,
    "Category",
    "Amount"
)

internet = next(
    row for row in result["rows"]
    if row["category"] == "Internet"
)

assert internet["difference"] == Decimal("1000")
assert internet["percent_change"] is None

print("PASS: Explicit zero category compared")

print("\nPASS: All Day 14 edge-case tests")
