
import pandas as pd
from decimal import Decimal, InvalidOperation


def grouped_sum(data, category_column, value_column):

    # Check whether selected columns exist
    if category_column not in data.columns:
        raise ValueError("Category column not found")

    if value_column not in data.columns:
        raise ValueError("Value column not found")

    if category_column == value_column:
        raise ValueError("Category and value columns must be different")

    if data.empty:
        raise ValueError("No data rows found")

    # Normalize category names
    categories = (
        data[category_column]
        .astype("string")
        .str.strip()
        .reset_index(drop=True)
    )

    # Reject missing or blank categories
    if categories.isna().any() or categories.eq("").fillna(False).any():
        raise ValueError("Missing or blank category found")

    # Convert amounts into Decimal numbers
    amounts = []

    for value in data[value_column]:

        if pd.isna(value) or isinstance(value, bool):
            raise ValueError("Missing or invalid amount found")

        try:
            amount = Decimal(str(value).strip())
        except (InvalidOperation, ValueError):
            raise ValueError("Invalid numeric amount found") from None

        if not amount.is_finite():
            raise ValueError("Non-finite amount found")

        amounts.append(amount)

    # Create a validated DataFrame
    clean_data = pd.DataFrame({
        "Category": categories,
        "Amount": amounts
    })

    # Calculate category-wise totals
    totals = clean_data.groupby(
        "Category"
    )["Amount"].sum()

    return totals.to_dict()
