
def validate_column_mapping(old_data, new_data, mapping):

    # Step 1: Ensure mapping is a dictionary
    if not isinstance(mapping, dict):
        raise ValueError("Mapping must be a dictionary")

    # Step 2: Define required mapping fields
    required_fields = [
        "old_category_column",
        "new_category_column",
        "old_value_column",
        "new_value_column"
    ]

    # Step 3: Check required fields and values
    for field in required_fields:

        if field not in mapping:
            raise ValueError(
                f"Missing mapping field: {field}"
            )

        if (
            not isinstance(mapping[field], str)
            or not mapping[field].strip()
        ):
            raise ValueError(
                f"Invalid mapping value: {field}"
            )

    # Step 4: Reject duplicate CSV column names
    if not old_data.columns.is_unique:
        raise ValueError("Old CSV has duplicate columns")

    if not new_data.columns.is_unique:
        raise ValueError("New CSV has duplicate columns")

    # Step 5: Check that mapped columns exist
    checks = [
        (
            "old_category_column",
            old_data,
            "Old CSV"
        ),
        (
            "old_value_column",
            old_data,
            "Old CSV"
        ),
        (
            "new_category_column",
            new_data,
            "New CSV"
        ),
        (
            "new_value_column",
            new_data,
            "New CSV"
        )
    ]

    for field, data, file_name in checks:

        column_name = mapping[field]

        if column_name not in data.columns:
            raise ValueError(
                f"{file_name}: Column not found: "
                f"{column_name}"
            )

    # Step 6: Category and amount columns must differ
    if (
        mapping["old_category_column"]
        == mapping["old_value_column"]
    ):
        raise ValueError(
            "Old category and value columns must differ"
        )

    if (
        mapping["new_category_column"]
        == mapping["new_value_column"]
    ):
        raise ValueError(
            "New category and value columns must differ"
        )

    # Step 7: Return validated mapping
    return {
        field: mapping[field]
        for field in required_fields
    }

def validate_comparison_plan(old_data, new_data, plan):

    # Step 1: Check plan format
    if not isinstance(plan, dict):
        raise ValueError("Plan must be a dictionary")

    # Step 2: Check allowed operations
    operation = plan.get("operation")

    allowed_operations = [
        "grouped_sum",
        "record_diff"
    ]

    if operation not in allowed_operations:
        raise ValueError(
            "Unsupported comparison operation"
        )

    # Step 3: Validate grouped_sum plan
    if operation == "grouped_sum":

        allowed_fields = {
            "operation",
            "aggregation",
            "mapping"
        }

        if set(plan) - allowed_fields:
            raise ValueError(
                "Unexpected fields in grouped_sum plan"
            )

        if plan.get("aggregation") != "sum":
            raise ValueError(
                "Only sum aggregation is supported"
            )

        # Reuse the function from Step 1
        validated_mapping = validate_column_mapping(
            old_data,
            new_data,
            plan.get("mapping")
        )

        return {
            "operation": "grouped_sum",
            "aggregation": "sum",
            "mapping": validated_mapping
        }

    # Step 4: Validate record_diff plan
    allowed_fields = {
        "operation",
        "id_column"
    }

    if set(plan) - allowed_fields:
        raise ValueError(
            "Unexpected fields in record_diff plan"
        )

    id_column = plan.get("id_column")

    if (
        not isinstance(id_column, str)
        or not id_column.strip()
    ):
        raise ValueError(
            "Valid ID column required"
        )

    # Prevent ambiguous column selection
    if (
        not old_data.columns.is_unique
        or not new_data.columns.is_unique
    ):
        raise ValueError(
            "Duplicate CSV columns found"
        )

    if id_column not in old_data.columns:
        raise ValueError(
            "ID column missing in old CSV"
        )

    if id_column not in new_data.columns:
        raise ValueError(
            "ID column missing in new CSV"
        )

    return {
        "operation": "record_diff",
        "id_column": id_column
    }
