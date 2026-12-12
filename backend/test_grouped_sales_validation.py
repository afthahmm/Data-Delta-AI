
import pandas as pd


def validate_sales_amounts(sales_data):

    numeric_amounts = pd.to_numeric(
        sales_data["SalesAmount"],
        errors="raise"
    )

    if numeric_amounts.isna().any():
        raise ValueError("SalesAmount contains missing values")

    return numeric_amounts


# Read our original September CSV
valid_sales = pd.read_csv(
    "../samples/september_sales.csv",
    dtype={"SaleID": "string"}
)

# Test 1: Invalid text amount
invalid_sales = valid_sales.copy()

invalid_sales["SalesAmount"] = (
    invalid_sales["SalesAmount"].astype("object")
)

invalid_sales.loc[0, "SalesAmount"] = "abc"


# Test 2: Missing amount
missing_sales = valid_sales.copy()

missing_sales.loc[0, "SalesAmount"] = None


# Run all three tests
test_cases = [
    ("Valid Sales", valid_sales),
    ("Invalid Amount", invalid_sales),
    ("Missing Amount", missing_sales)
]

for test_name, test_data in test_cases:

    try:
        amounts = validate_sales_amounts(test_data)

        print(
            test_name,
            ": ACCEPTED | Total:",
            amounts.sum()
        )

    except ValueError as error:
        print(test_name, ": REJECTED |", error)
