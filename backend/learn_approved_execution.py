
import pandas as pd
from decimal import Decimal

from data_comparison.services.approved_execution import (
    run_approved_comparison
)


# September expense data
september = pd.DataFrame({
    "Category": [
        "Food", "Rent", "Food", "Travel"
    ],
    "Amount": [4000, 12000, 2000, 2500]
})


# October expense data - different column names
october = pd.DataFrame({
    "ExpenseType": [
        "Food", "Rent", "Food", "Travel"
    ],
    "Cost": [5000, 12000, 2500, 1800]
})


# Prepare comparison plan
grouped_plan = {
    "operation": "grouped_sum",
    "aggregation": "sum",
    "mapping": {
        "old_category_column": "Category",
        "new_category_column": "ExpenseType",
        "old_value_column": "Amount",
        "new_value_column": "Cost"
    }
}


# TEST 1: Execution without approval
try:
    run_approved_comparison(
        september,
        october,
        grouped_plan
    )

except ValueError as error:
    assert "Human approval is required" in str(error)
    print("PASS: Unapproved execution rejected")

else:
    raise AssertionError(
        "Unapproved execution was accepted"
    )


# TEST 2: Approved grouped_sum execution
grouped_result = run_approved_comparison(
    september,
    october,
    grouped_plan,
    approved=True
)

assert grouped_result["operation"] == "grouped_sum"

rows = {
    row["category"]: row
    for row in grouped_result["rows"]
}

assert rows["Food"]["difference"] == Decimal("1500")
assert rows["Food"]["percent_change"] == Decimal("25")
assert rows["Travel"]["difference"] == Decimal("-700")

summary = grouped_result["summary"]

assert summary["old"] == Decimal("20500")
assert summary["new"] == Decimal("21300")
assert summary["difference"] == Decimal("800")

print("PASS: Approved grouped_sum executed")
print("Overall Difference:", summary["difference"])


# TEST 3: Approved record_diff execution
old_students = pd.DataFrame({
    "StudentID": ["101", "102", "103"],
    "Name": ["Amal", "Rahul", "Fathima"],
    "Mark": [70, 80, 90]
})

new_students = pd.DataFrame({
    "StudentID": ["101", "102", "104"],
    "Name": ["Amal", "Rahul", "Aisha"],
    "Mark": [85, 80, 95]
})

record_plan = {
    "operation": "record_diff",
    "id_column": "StudentID"
}

record_result = run_approved_comparison(
    old_students,
    new_students,
    record_plan,
    approved=True
)

records = record_result["result"]

assert record_result["operation"] == "record_diff"
assert records["added_ids"] == ["104"]
assert records["removed_ids"] == ["103"]
assert records["unchanged_ids"] == ["102"]

assert any(
    item["id"] == "101"
    for item in records["modified_records"]
)

print("PASS: Approved record_diff executed")


print("\nPASS: All approval tests verified")
