
import pandas as pd
from decimal import Decimal

from django.test import SimpleTestCase

from .services.grouped_comparison import (
    calculate_change,
    compare_grouped_data
)


class ChangeCalculationTests(SimpleTestCase):

    # Test 1: Amount increased
    def test_increase(self):

        result = calculate_change(6000, 7500)

        self.assertEqual(
            result["difference"], Decimal("1500")
        )
        self.assertEqual(
            result["percent_change"], Decimal("25")
        )

    # Test 2: Amount decreased
    def test_decrease(self):

        result = calculate_change(2500, 1800)

        self.assertEqual(
            result["difference"], Decimal("-700")
        )
        self.assertEqual(
            result["percent_change"], Decimal("-28")
        )

    # Test 3: No change
    def test_unchanged(self):

        result = calculate_change(12000, 12000)

        self.assertEqual(
            result["difference"], Decimal("0")
        )
        self.assertEqual(
            result["percent_change"], Decimal("0")
        )

    # Test 4: Old amount is zero
    def test_zero_baseline(self):

        result = calculate_change(0, 1000)

        self.assertEqual(
            result["difference"], Decimal("1000")
        )
        self.assertIsNone(result["percent_change"])

    # Test 5: Both amounts are zero
    def test_both_zero(self):

        result = calculate_change(0, 0)

        self.assertEqual(
            result["difference"], Decimal("0")
        )
        self.assertIsNone(result["percent_change"])

    # Test 6: Invalid numeric input
    def test_invalid_amount(self):

        with self.assertRaisesRegex(
            ValueError, "Amounts must be numeric"
        ):
            calculate_change("abc", 1000)


class GroupedComparisonTests(SimpleTestCase):

    def setUp(self):

        self.september = pd.DataFrame({
            "Category": [
                "Food", "Rent", "Food", "Travel"
            ],
            "Amount": [4000, 12000, 2000, 2500]
        })

        self.october = pd.DataFrame({
            "Category": [
                "Food", "Rent", "Food", "Travel"
            ],
            "Amount": [5000, 12000, 2500, 1800]
        })

    # Test 7: Category-wise calculations
    def test_category_comparison(self):

        result = compare_grouped_data(
            self.september,
            self.october,
            "Category",
            "Amount"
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
            rows["Travel"]["percent_change"],
            Decimal("-28")
        )

        self.assertEqual(
            rows["Rent"]["difference"],
            Decimal("0")
        )

    # Test 8: Overall totals
    def test_overall_summary(self):

        result = compare_grouped_data(
            self.september,
            self.october,
            "Category",
            "Amount"
        )

        summary = result["summary"]

        self.assertEqual(
            summary["old"], Decimal("20500")
        )

        self.assertEqual(
            summary["new"], Decimal("21300")
        )

        self.assertEqual(
            summary["difference"], Decimal("800")
        )

        self.assertEqual(
            summary["percent_change"].quantize(
                Decimal("0.01")
            ),
            Decimal("3.90")
        )

    # Test 9: Category missing in October
    def test_category_missing_in_new_file(self):

        invalid_october = self.october[
            self.october["Category"] != "Travel"
        ].copy()

        with self.assertRaisesRegex(
            ValueError, "Category mismatch"
        ):
            compare_grouped_data(
                self.september,
                invalid_october,
                "Category",
                "Amount"
            )

    # Test 10: Category missing in September
    def test_category_missing_in_old_file(self):

        invalid_september = self.september[
            self.september["Category"] != "Travel"
        ].copy()

        with self.assertRaisesRegex(
            ValueError, "Category mismatch"
        ):
            compare_grouped_data(
                invalid_september,
                self.october,
                "Category",
                "Amount"
            )

    # Test 11: Explicit zero baseline
    def test_explicit_zero_category(self):

        old = pd.DataFrame({
            "Category": ["Internet"],
            "Amount": [0]
        })

        new = pd.DataFrame({
            "Category": ["Internet"],
            "Amount": [1000]
        })

        result = compare_grouped_data(
            old, new, "Category", "Amount"
        )

        internet = result["rows"][0]

        self.assertEqual(
            internet["difference"], Decimal("1000")
        )

        self.assertIsNone(
            internet["percent_change"]
        )
