
import pandas as pd

data = pd.read_csv(
    "../samples/invalid_expenses.csv",
    dtype={"ExpenseID": "string"}
)

print("Missing Values:")
print(data.isna().sum())

print("\nDuplicate IDs:")
print(data[
    data["ExpenseID"].duplicated(keep=False)
    & data["ExpenseID"].notna()
])

print("\nInvalid Amounts:")
numbers = pd.to_numeric(
    data["Amount"],
    errors="coerce"
)

print(data[
    numbers.isna() & data["Amount"].notna()
])
