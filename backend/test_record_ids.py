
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

result = compare_record_ids(
    old_students,
    new_students,
    "StudentID"
)

print("Matching IDs:", result["matching_ids"])
print("Added IDs:", result["added_ids"])
print("Removed IDs:", result["removed_ids"])

print("\nAdded Records:")
print(result["added_records"])

print("\nRemoved Records:")
print(result["removed_records"])

