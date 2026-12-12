
import pandas as pd

old_students = pd.read_csv(
    "../samples/old_students.csv",
    dtype={"StudentID": "string"}
)

new_students = pd.read_csv(
    "../samples/new_students.csv",
    dtype={"StudentID": "string"}
)

selected_id_column = "StudentID"

if selected_id_column not in old_students.columns:
    print("ERROR: ID column missing in old CSV")

elif selected_id_column not in new_students.columns:
    print("ERROR: ID column missing in new CSV")

else:
    old_ids = old_students[selected_id_column].str.strip()
    new_ids = new_students[selected_id_column].str.strip()

    old_missing = old_ids.isna() | old_ids.eq("").fillna(False)
    new_missing = new_ids.isna() | new_ids.eq("").fillna(False)

    old_duplicates = old_ids[
        old_ids.duplicated(keep=False) & ~old_missing
    ]

    new_duplicates = new_ids[
        new_ids.duplicated(keep=False) & ~new_missing
    ]

    if old_missing.any() or new_missing.any():
        print("ERROR: Missing or blank StudentID found")
        print("Old missing IDs:", old_missing.sum())
        print("New missing IDs:", new_missing.sum())

    elif not old_duplicates.empty or not new_duplicates.empty:
        print("ERROR: Duplicate StudentID found")
        print("Old duplicates:", old_duplicates.tolist())
        print("New duplicates:", new_duplicates.tolist())

    
    else:
        print("ID validation passed!")
        print("Old IDs:", old_ids.tolist())
        print("New IDs:", new_ids.tolist())

        # STEP 3: Find matching and unmatched IDs
        old_id_set = set(old_ids.tolist())
        new_id_set = set(new_ids.tolist())

        matching_ids = sorted(old_id_set & new_id_set)
        old_only_ids = sorted(old_id_set - new_id_set)
        new_only_ids = sorted(new_id_set - old_id_set)

        print("\nMatching IDs:", matching_ids)
        print("Old-only IDs:", old_only_ids)
        print("New-only IDs:", new_only_ids)

        print("\n--- Comparison Summary ---")
        print("Old total records:", len(old_ids))
        print("New total records:", len(new_ids))
        print("Matching records:", len(matching_ids))
        print("Old-only records:", len(old_only_ids))
        print("New-only records:", len(new_only_ids))


        
