
def compare_record_ids(old_data, new_data, id_column):

    # Ensure selected ID column exists
    if id_column not in old_data.columns:
        raise ValueError("ID column missing in old file")

    if id_column not in new_data.columns:
        raise ValueError("ID column missing in new file")

    # Extract and normalize IDs
    old_ids = old_data[id_column].astype("string").str.strip()
    new_ids = new_data[id_column].astype("string").str.strip()

    # Check missing and duplicate IDs
    for file_name, ids in [
        ("old", old_ids),
        ("new", new_ids)
    ]:
        if ids.isna().any() or ids.eq("").fillna(False).any():
            raise ValueError(f"{file_name} file has missing IDs")

        if ids.duplicated().any():
            raise ValueError(f"{file_name} file has duplicate IDs")


    # Convert validated IDs into sets
    old_id_set = set(old_ids)
    new_id_set = set(new_ids)

    # Find matching, added and removed IDs
    matching_ids = sorted(old_id_set & new_id_set)
    added_ids = sorted(new_id_set - old_id_set)
    removed_ids = sorted(old_id_set - new_id_set)

    # Get complete records for added IDs
    added_records = new_data.loc[
        new_ids.isin(added_ids)
    ].to_dict(orient="records")

    # Get complete records for removed IDs
    removed_records = old_data.loc[
        old_ids.isin(removed_ids)
    ].to_dict(orient="records")

    # Return structured comparison result
    return {
        "matching_ids": matching_ids,
        "added_ids": added_ids,
        "removed_ids": removed_ids,
        "added_records": added_records,
        "removed_records": removed_records
    }
