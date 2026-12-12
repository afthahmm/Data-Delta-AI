
import pandas as pd

from data_comparison.services.record_diff import compare_record_ids

old_students = pd.read_csv(
    "../samples/old_students.csv",
    dtype={"StudentID": "string"}
)

new_students = pd.read_csv(
    "../samples/new_students.csv",
    dtype={"StudentID": "string"}
)

# Test 1: Duplicate StudentID
duplicate_old = old_students.copy()
duplicate_old.loc[1, "StudentID"] = "101"

# Test 2: Missing StudentID
missing_old = old_students.copy()
missing_old.loc[1, "StudentID"] = pd.NA

# Run three negative tests
test_cases = [
    ("Duplicate ID", duplicate_old, "StudentID"),
    ("Missing ID", missing_old, "StudentID"),
    ("Wrong ID Column", old_students, "RollNumber")
]

for test_name, test_data, id_column in test_cases:
    try:
        result = compare_record_ids(
            test_data,
            new_students,
            id_column
        )

        print(test_name, ": UNEXPECTED SUCCESS", result)

    except ValueError as error:
        print(test_name, ":", error)
