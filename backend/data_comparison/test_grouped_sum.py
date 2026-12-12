
import pandas as pd
from decimal import Decimal

from django.test import SimpleTestCase

from .services.grouped_sum import grouped_sum


class GroupedSumTests(SimpleTestCase):

    def setUp(self):
        self.data = pd.DataFrame({
            "Category": ["Food", "Rent", "Food", "Travel"],
            "Amount": ["4000", "12000", "2000", "2500"]
        })

    # Test 1: Correct category totals
    def test_grouped_totals(self):

        result = grouped_sum(
            self.data, "Category", "Amount"
        )

        self.assertEqual(result["Food"], Decimal("6000"))
        self.assertEqual(result["Rent"], Decimal("12000"))
        self.assertEqual(result["Travel"], Decimal("2500"))

        self.assertEqual(
            sum(result.values()), Decimal("20500")
        )

    # Test 2: Exact decimal calculation
    def test_decimal_amounts(self):

        data = pd.DataFrame({
            "Category": ["Food", "Food"],
            "Amount": ["0.10", "0.20"]
        })

        result = grouped_sum(
            data, "Category", "Amount"
        )

        self.assertEqual(
            result["Food"], Decimal("0.30")
        )

    # Test 3: Missing category
    def test_missing_category(self):

        invalid = self.data.copy()
        invalid.loc[0, "Category"] = None

        with self.assertRaisesRegex(
            ValueError, "Missing or blank category"
        ):
            grouped_sum(
                invalid, "Category", "Amount"
            )

    # Test 4: Blank category
    def test_blank_category(self):

        invalid = self.data.copy()
        invalid.loc[0, "Category"] = "   "

        with self.assertRaisesRegex(
            ValueError, "Missing or blank category"
        ):
            grouped_sum(
                invalid, "Category", "Amount"
            )

    # Test 5: Invalid numeric amount
    def test_invalid_amount(self):

        invalid = self.data.copy()
        invalid.loc[0, "Amount"] = "abc"

        with self.assertRaisesRegex(
            ValueError, "Invalid numeric amount"
        ):
            grouped_sum(
                invalid, "Category", "Amount"
            )

    # Test 6: Missing amount
    def test_missing_amount(self):

        invalid = self.data.copy()
        invalid.loc[0, "Amount"] = None

        with self.assertRaisesRegex(
            ValueError, "Missing or invalid amount"
        ):
            grouped_sum(
                invalid, "Category", "Amount"
            )

    # Test 7: Invalid column name
    def test_unknown_column(self):

        with self.assertRaisesRegex(
            ValueError, "Value column not found"
        ):
            grouped_sum(
                self.data, "Category", "UnknownAmount"
            )

    # Test 8: Infinite amount
    def test_infinite_amount(self):

        invalid = self.data.copy()
        invalid.loc[0, "Amount"] = "Infinity"

        with self.assertRaisesRegex(
            ValueError, "Non-finite amount"
        ):
            grouped_sum(
                invalid, "Category", "Amount"
            )
