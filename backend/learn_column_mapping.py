
import pandas as pd

from data_comparison.services.plan_validation import (
    validate_column_mapping
)


# September sales
old_data = pd.DataFrame({
    "Product": ["Rice", "Sugar", "Oil"],
    "Sales": [400, 200, 600]
})


# October sales
new_data = pd.DataFrame({
    "Item": ["Rice", "Sugar", "Oil"],
    "Revenue": [500, 300, 450]
})


# User-approved column mapping example
mapping = {
    "old_category_column": "Product",
    "new_category_column": "Item",
    "old_value_column": "Sales",
    "new_value_column": "Revenue"
}


# Validate mapping
validated_mapping = validate_column_mapping(
    old_data,
    new_data,
    mapping
)


print("COLUMN MAPPING VALIDATION")

for field, column in validated_mapping.items():
    print(field, ":", column)


print("\nPASS: Column mapping validated")
