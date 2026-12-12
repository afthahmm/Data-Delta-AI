
from decimal import Decimal, InvalidOperation
from .grouped_sum import grouped_sum



def calculate_change(old_amount, new_amount):

    # Convert values to Decimal
    try:
        old = Decimal(str(old_amount).strip())
        new = Decimal(str(new_amount).strip())

    except (InvalidOperation, ValueError):
        raise ValueError("Amounts must be numeric") from None

    # Reject Infinity and NaN
    if not old.is_finite() or not new.is_finite():
        raise ValueError("Amounts must be finite")

    # Calculate the difference
    difference = new - old

    # Avoid division by zero
    if old == 0:
        percentage = None

    else:
        percentage = (
            difference / old
        ) * Decimal("100")

    # Return comparison result
    return {
        "old": old,
        "new": new,
        "difference": difference,
        "percent_change": percentage
    }

def compare_grouped_data(
    old_data,
    new_data,
    category_column,
    value_column
):

    # Step 1: Calculate old category totals
    old_totals = grouped_sum(
        old_data,
        category_column,
        value_column
    )

    # Step 2: Calculate new category totals
    new_totals = grouped_sum(
        new_data,
        category_column,
        value_column
    )

    # Step 3: Check whether categories match
    old_categories = set(old_totals)
    new_categories = set(new_totals)

    only_old = sorted(
        old_categories - new_categories
    )

    only_new = sorted(
        new_categories - old_categories
    )

    if only_old or only_new:
        raise ValueError(
            "Category mismatch. "
            f"Only in old: {only_old}; "
            f"Only in new: {only_new}"
        )

    # Step 4: Compare each category
    comparison_rows = []

    for category in sorted(old_totals):

        change = calculate_change(
            old_totals[category],
            new_totals[category]
        )

        comparison_rows.append({
            "category": category,
            "old": change["old"],
            "new": change["new"],
            "difference": change["difference"],
            "percent_change": change["percent_change"]
        })

    # Step 5: Calculate overall totals
    old_grand_total = sum(old_totals.values())
    new_grand_total = sum(new_totals.values())

    overall_change = calculate_change(
        old_grand_total,
        new_grand_total
    )

    return {
        "rows": comparison_rows,
        "summary": overall_change
    }

