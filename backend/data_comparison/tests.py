
import pandas as pd

from django.test import SimpleTestCase

from .services.record_diff import compare_record_ids


class RecordIDValidationTests(SimpleTestCase):

    def setUp(self):
        self.old_data = pd.DataFrame({
            "StudentID": ["101", "102", "103"],
            "Name": ["Amal", "Rahul", "Fathima"]
        })

        self.new_data = pd.DataFrame({
            "StudentID": ["101", "102", "104"],
            "Name": ["Amal", "Rahul", "Aisha"]
        })

    def test_duplicate_id_in_old_file(self):

        invalid_old = self.old_data.copy()
        invalid_old.loc[1, "StudentID"] = "101"

        with self.assertRaisesRegex(
            ValueError,
            "old file has duplicate IDs"
        ):
            compare_record_ids(
                invalid_old,
                self.new_data,
                "StudentID"
            )

    def test_duplicate_id_in_new_file(self):

        invalid_new = self.new_data.copy()
        invalid_new.loc[1, "StudentID"] = "101"

        with self.assertRaisesRegex(
            ValueError,
            "new file has duplicate IDs"
        ):
            compare_record_ids(
                self.old_data,
                invalid_new,
                "StudentID"
            )

    # Test 3: Missing ID in old file
    def test_missing_id_in_old_file(self):

        invalid_old = self.old_data.copy()
        invalid_old.loc[1, "StudentID"] = pd.NA

        with self.assertRaisesRegex(
            ValueError,
            "old file has missing IDs"
        ):
            compare_record_ids(
                invalid_old,
                self.new_data,
                "StudentID"
            )

    # Test 4: Missing ID in new file
    def test_missing_id_in_new_file(self):

        invalid_new = self.new_data.copy()
        invalid_new.loc[1, "StudentID"] = pd.NA

        with self.assertRaisesRegex(
            ValueError,
            "new file has missing IDs"
        ):
            compare_record_ids(
                self.old_data,
                invalid_new,
                "StudentID"
            )

    # Test 5: Empty-string ID in old file
    def test_blank_id_in_old_file(self):

        invalid_old = self.old_data.copy()
        invalid_old.loc[1, "StudentID"] = ""

        with self.assertRaisesRegex(
            ValueError,
            "old file has missing IDs"
        ):
            compare_record_ids(
                invalid_old,
                self.new_data,
                "StudentID"
            )

    # Test 6: Whitespace-only ID in new file
    def test_blank_id_in_new_file(self):

        invalid_new = self.new_data.copy()
        invalid_new.loc[1, "StudentID"] = "   "

        with self.assertRaisesRegex(
            ValueError,
            "new file has missing IDs"
        ):
            compare_record_ids(
                self.old_data,
                invalid_new,
                "StudentID"
            )

    # Test 7: Leading zeros are preserved
    def test_leading_zeros_are_preserved(self):

        old_data = self.old_data.copy()
        new_data = self.new_data.copy()

        old_data.loc[0, "StudentID"] = "00101"
        new_data.loc[0, "StudentID"] = "00101"

        result = compare_record_ids(
            old_data,
            new_data,
            "StudentID"
        )

        self.assertIn("00101", result["matching_ids"])
        self.assertNotIn("101", result["matching_ids"])


    # Test 8: 00101 and 101 are different IDs
    def test_leading_zero_ids_are_distinct(self):

        old_data = self.old_data.copy()
        old_data.loc[0, "StudentID"] = "00101"

        result = compare_record_ids(
            old_data,
            self.new_data,
            "StudentID"
        )

        self.assertIn("00101", result["removed_ids"])
        self.assertIn("101", result["added_ids"])


    # Test 9: Surrounding whitespace is removed
    def test_whitespace_normalization(self):

        old_data = self.old_data.copy()
        old_data.loc[0, "StudentID"] = " 101 "

        result = compare_record_ids(
            old_data,
            self.new_data,
            "StudentID"
        )

        self.assertIn("101", result["matching_ids"])


    # Test 10: Normalization creates a duplicate
    def test_duplicate_after_whitespace_removal(self):

        old_data = self.old_data.copy()
        old_data.loc[1, "StudentID"] = " 101 "

        with self.assertRaisesRegex(
            ValueError,
            "old file has duplicate IDs"
        ):
            compare_record_ids(
                old_data,
                self.new_data,
                "StudentID"
            )
