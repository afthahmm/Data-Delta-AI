
import pandas as pd
from decimal import Decimal

from django.test import SimpleTestCase

from .services.plan_validation import (
    validate_column_mapping,
    validate_comparison_plan
)

from .services.approved_execution import (
    run_approved_comparison
)


class ComparisonPlanTests(SimpleTestCase):

    def setUp(self):

        self.old_data = pd.DataFrame({
            "Product": ["Rice", "Sugar", "Oil"],
            "Sales": [400, 200, 600]
        })

        self.new_data = pd.DataFrame({
            "Item": ["Rice", "Sugar", "Oil"],
            "Revenue": [500, 300, 450]
        })

        self.mapping = {
            "old_category_column": "Product",
            "new_category_column": "Item",
            "old_value_column": "Sales",
            "new_value_column": "Revenue"
        }

        self.plan = {
            "operation": "grouped_sum",
            "aggregation": "sum",
            "mapping": self.mapping
        }

    # Test 1: Valid column mapping
    def test_valid_column_mapping(self):

        result = validate_column_mapping(
            self.old_data,
            self.new_data,
            self.mapping
        )

        self.assertEqual(
            result["new_value_column"],
            "Revenue"
        )

    # Test 2: Unknown column rejected
    def test_unknown_column(self):

        invalid_mapping = {
            **self.mapping,
            "new_value_column": "TotalProfit"
        }

        with self.assertRaisesRegex(
            ValueError, "Column not found"
        ):
            validate_column_mapping(
                self.old_data,
                self.new_data,
                invalid_mapping
            )

    # Test 3: Valid grouped_sum plan
    def test_valid_grouped_plan(self):

        result = validate_comparison_plan(
            self.old_data,
            self.new_data,
            self.plan
        )

        self.assertEqual(
            result["operation"], "grouped_sum"
        )

        self.assertEqual(
            result["aggregation"], "sum"
        )

    # Test 4: Unsupported operation
    def test_invalid_operation(self):

        invalid_plan = {
            "operation": "delete_data"
        }

        with self.assertRaisesRegex(
            ValueError, "Unsupported comparison operation"
        ):
            validate_comparison_plan(
                self.old_data,
                self.new_data,
                invalid_plan
            )

    # Test 5: Unsupported aggregation
    def test_invalid_aggregation(self):

        invalid_plan = {
            **self.plan,
            "aggregation": "average"
        }

        with self.assertRaisesRegex(
            ValueError, "Only sum aggregation"
        ):
            validate_comparison_plan(
                self.old_data,
                self.new_data,
                invalid_plan
            )

    # Test 6: Unexpected plan field
    def test_unexpected_plan_field(self):

        invalid_plan = {
            **self.plan,
            "delete_files": True
        }

        with self.assertRaisesRegex(
            ValueError, "Unexpected fields"
        ):
            validate_comparison_plan(
                self.old_data,
                self.new_data,
                invalid_plan
            )

    # Test 7: Valid record_diff plan
    def test_valid_record_plan(self):

        old = pd.DataFrame({
            "StudentID": ["101", "102"]
        })

        new = pd.DataFrame({
            "StudentID": ["101", "103"]
        })

        plan = {
            "operation": "record_diff",
            "id_column": "StudentID"
        }

        result = validate_comparison_plan(
            old, new, plan
        )

        self.assertEqual(
            result["id_column"], "StudentID"
        )


class ApprovedExecutionTests(SimpleTestCase):

    def setUp(self):

        self.old_data = pd.DataFrame({
            "Category": [
                "Food", "Rent", "Food", "Travel"
            ],
            "Amount": [
                4000, 12000, 2000, 2500
            ]
        })

        self.new_data = pd.DataFrame({
            "ExpenseType": [
                "Food", "Rent", "Food", "Travel"
            ],
            "Cost": [
                5000, 12000, 2500, 1800
            ]
        })

        self.plan = {
            "operation": "grouped_sum",
            "aggregation": "sum",
            "mapping": {
                "old_category_column": "Category",
                "new_category_column": "ExpenseType",
                "old_value_column": "Amount",
                "new_value_column": "Cost"
            }
        }

    # Test 8: Approval is required
    def test_approval_required(self):

        with self.assertRaisesRegex(
            ValueError, "Human approval is required"
        ):
            run_approved_comparison(
                self.old_data,
                self.new_data,
                self.plan
            )

    # Test 9: String approval rejected
    def test_string_approval_rejected(self):

        with self.assertRaisesRegex(
            ValueError, "Human approval is required"
        ):
            run_approved_comparison(
                self.old_data,
                self.new_data,
                self.plan,
                approved="yes"
            )

    # Test 10: Approved grouped execution
    def test_approved_grouped_execution(self):

        result = run_approved_comparison(
            self.old_data,
            self.new_data,
            self.plan,
            approved=True
        )

        rows = {
            row["category"]: row
            for row in result["rows"]
        }

        self.assertEqual(
            rows["Food"]["difference"],
            Decimal("1500")
        )

        self.assertEqual(
            rows["Food"]["percent_change"],
            Decimal("25")
        )

        self.assertEqual(
            result["summary"]["difference"],
            Decimal("800")
        )

    # Test 11: Category mismatch rejected
    def test_missing_category_rejected(self):

        invalid_new = self.new_data[
            self.new_data["ExpenseType"] != "Travel"
        ].copy()

        with self.assertRaisesRegex(
            ValueError, "Category mismatch"
        ):
            run_approved_comparison(
                self.old_data,
                invalid_new,
                self.plan,
                approved=True
            )

    # Test 12: Approved record_diff execution
    def test_approved_record_diff(self):

        old = pd.DataFrame({
            "StudentID": ["101", "102", "103"],
            "Name": ["Amal", "Rahul", "Fathima"],
            "Mark": [70, 80, 90]
        })

        new = pd.DataFrame({
            "StudentID": ["101", "102", "104"],
            "Name": ["Amal", "Rahul", "Aisha"],
            "Mark": [85, 80, 95]
        })

        plan = {
            "operation": "record_diff",
            "id_column": "StudentID"
        }

        result = run_approved_comparison(
            old,
            new,
            plan,
            approved=True
        )

        records = result["result"]

        self.assertIn(
            "104", records["added_ids"]
        )

        self.assertIn(
            "103", records["removed_ids"]
        )

        self.assertIn(
            "102", records["unchanged_ids"]
        )

        self.assertTrue(
            any(
                item["id"] == "101"
                for item in records["modified_records"]
            )
        )
