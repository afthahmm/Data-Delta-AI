
import pandas as pd

from data_comparison.services.grouped_sum import grouped_sum


# Prepare valid sample data
valid_data = pd.DataFrame({
    "Category": ["Food", "Rent", "Food"],
    "Amount": ["4000", "12000", "2000"]
})


# Reusable error testing function
def expect_error(
    test_name,
    data,
    expected_message,
    category_column="Category",
    value_column="Amount"
):

    try:
        grouped_sum(
            data,
            category_column,
            value_column
        )

    except ValueError as error:

        assert expected_message in str(error), (
            f"{test_name}: Unexpected error: {error}"
        )

        print(f"PASS: {test_name} rejected")

    else:
        raise AssertionError(
            f"{test_name}: Invalid data was accepted"
        )


# Test 1: Valid data
result = grouped_sum(
    valid_data,
    "Category",
    "Amount"
)

assert result["Food"] == 6000
assert result["Rent"] == 12000

print("PASS: Valid data accepted")


# Test 2: Missing category
missing_category = valid_data.copy()
missing_category.loc[0, "Category"] = None

expect_error(
    "Missing Category",
    missing_category,
    "Missing or blank category found"
)


# Test 3: Blank category
blank_category = valid_data.copy()
blank_category.loc[0, "Category"] = "   "

expect_error(
    "Blank Category",
    blank_category,
    "Missing or blank category found"
)


# Test 4: Invalid numeric amount
invalid_amount = valid_data.copy()
invalid_amount.loc[1, "Amount"] = "abc"

expect_error(
    "Invalid Amount",
    invalid_amount,
    "Invalid numeric amount found"
)


# Test 5: Missing numeric amount
missing_amount = valid_data.copy()
missing_amount.loc[1, "Amount"] = None

expect_error(
    "Missing Amount",
    missing_amount,
    "Missing or invalid amount found"
)


# Test 6: Non-finite amount
infinite_amount = valid_data.copy()
infinite_amount.loc[1, "Amount"] = "Infinity"

expect_error(
    "Infinite Amount",
    infinite_amount,
    "Non-finite amount found"
)


# Test 7: Wrong column name
expect_error(
    "Unknown Value Column",
    valid_data,
    "Value column not found",
    value_column="UnknownAmount"
)


print("\nPASS: All validation tests")
