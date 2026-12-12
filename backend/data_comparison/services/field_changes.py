
import pandas as pd
import numpy as np

from .record_diff import compare_record_ids


def compare_field_values(old_data, new_data, id_column, field_column):

    # Check whether the field exists in both datasets
    if field_column not in old_data.columns:
        raise ValueError("Selected field missing in old file")

    if field_column not in new_data.columns:
        raise ValueError("Selected field missing in new file")

    # Get matching IDs from our Day 9 service
    id_result = compare_record_ids(
        old_data, new_data, id_column
    )

    # Create copies to preserve original data
    old_records = old_data.copy()
    new_records = new_data.copy()

    # Normalize ID values
    old_records[id_column] = (
        old_records[id_column].astype("string").str.strip()
    )

    new_records[id_column] = (
        new_records[id_column].astype("string").str.strip()
    )

    # Use ID as the lookup index
    old_records = old_records.set_index(id_column)
    new_records = new_records.set_index(id_column)

    comparisons = []

    # Compare matching records
    for record_id in id_result["matching_ids"]:

        old_value = old_records.loc[record_id, field_column]
        new_value = new_records.loc[record_id, field_column]


        # Handle missing values consistently
        if pd.isna(old_value):
            old_value = None

        if pd.isna(new_value):
            new_value = None

        # Convert NumPy values to Python values
        if isinstance(old_value, np.generic):
            old_value = old_value.item()

        if isinstance(new_value, np.generic):
            new_value = new_value.item()

        comparisons.append({
            "id": record_id,
            "field": field_column,
            "old": old_value,
            "new": new_value,
            "changed": old_value != new_value
        })


    return comparisons


def compare_all_records(old_data, new_data, id_column):

    # Both files should have the same columns
    if set(old_data.columns) != set(new_data.columns):
        raise ValueError("Old and new CSV columns must match")

    # Reuse Day 9 record matching service
    id_result = compare_record_ids(
        old_data,
        new_data,
        id_column
    )

    # Compare all columns except the unique ID
    compare_columns = [
        column for column in old_data.columns
        if column != id_column
    ]

    # Prepare a place to store changes for each ID
    changes_by_id = {
        record_id: []
        for record_id in id_result["matching_ids"]
    }

    # Compare each field using our Step 2 function
    for column in compare_columns:

        field_results = compare_field_values(
            old_data,
            new_data,
            id_column,
            column
        )

        for result in field_results:

            if result["changed"]:
                changes_by_id[result["id"]].append({
                    "field": result["field"],
                    "old": result["old"],
                    "new": result["new"]
                })

    modified_records = []
    unchanged_ids = []

    # Classify each matching record
    for record_id, changes in changes_by_id.items():

        if changes:
            modified_records.append({
                "id": record_id,
                "changes": changes
            })

        else:
            unchanged_ids.append(record_id)

    return {
        "modified_records": modified_records,
        "unchanged_ids": unchanged_ids,
        "added_ids": id_result["added_ids"],
        "removed_ids": id_result["removed_ids"],
        "added_records": id_result["added_records"],
        "removed_records": id_result["removed_records"]
    }
