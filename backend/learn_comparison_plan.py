
import pandas as pd

from data_comparison.services.plan_validation import (
    validate_comparison_plan
)


# Old sales data
old_sales = pd.DataFrame({
    "Product": ["Rice", "Sugar", "Oil"],
    "Sales": [400, 200, 600]
})

# New sales data
new_sales = pd.DataFrame({
    "Item": ["Rice", "Sugar", "Oil"],
    "Revenue": [500, 300, 450]
})


# Test 1: Valid grouped_sum plan
grouped_plan = {
    "operation": "grouped_sum",
    "aggregation": "sum",
    "mapping": {
        "old_category_column": "Product",
        "new_category_column": "Item",
        "old_value_column": "Sales",
        "new_value_column": "Revenue"
    }
}

result = validate_comparison_plan(
    old_sales,
    new_sales,
    grouped_plan
)

assert result["operation"] == "grouped_sum"
assert result["aggregation"] == "sum"

print("PASS: Grouped sum plan validated")


# Test 2: Valid record_diff plan
old_students = pd.DataFrame({
    "StudentID": ["101", "102"],
    "Name": ["Amal", "Rahul"]
})

new_students = pd.DataFrame({
    "StudentID": ["101", "103"],
    "Name": ["Amal", "Aisha"]
})

record_plan = {
    "operation": "record_diff",
    "id_column": "StudentID"
}

result = validate_comparison_plan(
    old_students,
    new_students,
    record_plan
)

assert result["operation"] == "record_diff"
assert result["id_column"] == "StudentID"

print("PASS: Record diff plan validated")


# Test 3: Reject unsupported operation
invalid_plan = {
    "operation": "delete_data"
}

try:
    validate_comparison_plan(
        old_sales,
        new_sales,
        invalid_plan
    )

except ValueError as error:
    assert "Unsupported comparison operation" in str(error)
    print("PASS: Unsupported operation rejected")

else:
    raise AssertionError(
        "Invalid operation was accepted"
    )


# Test 4: Reject unsupported aggregation
invalid_grouped_plan = grouped_plan.copy()
invalid_grouped_plan["aggregation"] = "average"

try:
    validate_comparison_plan(
        old_sales,
        new_sales,
        invalid_grouped_plan
    )

except ValueError as error:
    assert "Only sum aggregation" in str(error)
    print("PASS: Unsupported aggregation rejected")

else:
    raise AssertionError(
        "Invalid aggregation was accepted"
    )


print("\nPASS: Comparison plan validation verified")
