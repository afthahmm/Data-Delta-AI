
from decimal import Decimal

from .plan_validation import validate_comparison_plan
from .grouped_sum import grouped_sum
from .grouped_comparison import calculate_change
from .field_changes import compare_all_records


def run_approved_comparison(
    old_data,
    new_data,
    plan,
    *,
    approved=False
):

    # Step 1: Require explicit human approval
    if approved is not True:
        raise ValueError("Human approval is required")

    # Step 2: Validate the comparison plan
    validated_plan = validate_comparison_plan(
        old_data,
        new_data,
        plan
    )

    operation = validated_plan["operation"]

    # Step 3: Run record_diff when selected
    if operation == "record_diff":

        result = compare_all_records(
            old_data,
            new_data,
            validated_plan["id_column"]
        )

        return {
            "operation": "record_diff",
            "result": result
        }

    # Step 4: Get validated grouped_sum mapping
    mapping = validated_plan["mapping"]

    old_totals = grouped_sum(
        old_data,
        mapping["old_category_column"],
        mapping["old_value_column"]
    )

    new_totals = grouped_sum(
        new_data,
        mapping["new_category_column"],
        mapping["new_value_column"]
    )

    # Step 5: Never silently assume missing = zero
    if set(old_totals) != set(new_totals):
        raise ValueError(
            "Category mismatch between old and new data"
        )

    # Step 6: Calculate category-wise changes
    rows = []

    for category in sorted(old_totals):

        change = calculate_change(
            old_totals[category],
            new_totals[category]
        )

        rows.append({
            "category": category,
            "old": change["old"],
            "new": change["new"],
            "difference": change["difference"],
            "percent_change": change["percent_change"]
        })

    # Step 7: Calculate overall change
    old_total = sum(
        old_totals.values(), Decimal("0")
    )

    new_total = sum(
        new_totals.values(), Decimal("0")
    )

    summary = calculate_change(
        old_total,
        new_total
    )

    return {
        "operation": "grouped_sum",
        "rows": rows,
        "summary": summary
    }
