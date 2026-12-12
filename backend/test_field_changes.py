
import pandas as pd

from data_comparison.services.field_changes import compare_all_records

old_students = pd.read_csv(
    "../samples/old_students.csv",
    dtype={"StudentID": "string"}
)

new_students = pd.read_csv(
    "../samples/new_students.csv",
    dtype={"StudentID": "string"}
)

result = compare_all_records(
    old_students,
    new_students,
    "StudentID"
)

print("Modified Records:", result["modified_records"])
print("Unchanged IDs:", result["unchanged_ids"])
print("Added IDs:", result["added_ids"])
print("Removed IDs:", result["removed_ids"])


import json

assert len(result["modified_records"]) == 1
assert result["modified_records"][0]["id"] == "101"

assert result["unchanged_ids"] == ["102"]
assert result["added_ids"] == ["104"]
assert result["removed_ids"] == ["103"]

change = result["modified_records"][0]["changes"][0]

assert change["field"] == "Mark"
assert change["old"] == 70
assert change["new"] == 85

# Ensure this sample result can be encoded as JSON
json.dumps(result, allow_nan=False)

print("\nPASS: Day 10 comparison tests")
