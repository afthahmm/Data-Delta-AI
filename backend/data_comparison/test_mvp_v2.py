"""Django integration tests. Run: python manage.py test data_comparison.test_mvp_v2"""

import json
from decimal import Decimal
from unittest.mock import patch

import pandas as pd
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .services.mvp_v2 import (
    InputError, json_safe, read_uploaded_csv, run_mvp_comparison,
    validate_mvp_plan,
)


def csv_upload(name, text):
    return SimpleUploadedFile(name, text.encode("utf-8"), content_type="text/csv")


class CsvMvpEngineTests(SimpleTestCase):
    def test_empty_lines_around_sample(self):
        frame = read_uploaded_csv(csv_upload("sample.csv", "\r\na,b\r\n1,2\r\n\r\n"))
        self.assertEqual(frame.shape, (1, 2))

    def test_quoted_comma_and_leading_zeros(self):
        data = read_uploaded_csv(csv_upload(
            "old.csv", 'ID,Name,Mark\n001,"Amal, K",70\n'
        ))
        self.assertEqual(data.iloc[0]["ID"], "001")
        self.assertEqual(data.iloc[0]["Name"], "Amal, K")

    def test_duplicate_headers_rejected(self):
        with self.assertRaisesRegex(InputError, "duplicate"):
            read_uploaded_csv(csv_upload("bad.csv", "ID,id\n1,2\n"))

    def test_bad_amount_rejected(self):
        old = pd.DataFrame({"Category": ["Food"], "Amount": ["abc"]})
        new = pd.DataFrame({"Category": ["Food"], "Amount": ["100"]})
        plan = {
            "operation": "grouped_sum", "aggregation": "sum",
            "old_category_column": "Category", "new_category_column": "Category",
            "old_value_column": "Amount", "new_value_column": "Amount",
        }
        with self.assertRaisesRegex(ValueError, "Invalid numeric"):
            run_mvp_comparison(old, new, plan)

    def test_zero_baseline_is_null(self):
        old = pd.DataFrame({"Category": ["Internet"], "Amount": ["0"]})
        new = pd.DataFrame({"Category": ["Internet"], "Amount": ["1000"]})
        plan = {
            "operation": "grouped_sum", "aggregation": "sum",
            "old_category_column": "Category", "new_category_column": "Category",
            "old_value_column": "Amount", "new_value_column": "Amount",
        }
        result = json_safe(run_mvp_comparison(old, new, plan))
        self.assertIsNone(result["rows"][0]["percent_change"])
        self.assertEqual(result["rows"][0]["difference"], "1000")

    def test_unknown_plan_rejected(self):
        data = pd.DataFrame({"A": ["x"], "B": ["1"]})
        with self.assertRaisesRegex(InputError, "Unsupported operation"):
            validate_mvp_plan(data, data, {"operation": "delete_data"})

    def test_record_mapping_and_changes(self):
        old = pd.DataFrame({
            "OldID": ["001", "002", "003"],
            "Mark": ["70", "80", "90"],
        })
        new = pd.DataFrame({
            "NewID": ["001", "002", "004"],
            "Score": ["85", "80", "95"],
        })
        result = run_mvp_comparison(old, new, {
            "operation": "record_diff", "old_id_column": "OldID",
            "new_id_column": "NewID",
            "compare_columns": [{"old": "Mark", "new": "Score"}],
        })
        self.assertEqual(result["summary"], {
            "added": 1, "removed": 1, "modified": 1, "unchanged": 1,
        })
        self.assertEqual(result["records"]["modified_records"][0]["id"], "001")


class CsvMvpApiTests(SimpleTestCase):
    def setUp(self):
        self.client = APIClient()
        self.old_text = "Category,Amount\nFood,4000\nFood,2000\nRent,12000\n"
        self.new_text = "Type,Cost\nFood,7500\nRent,12000\n"
        self.plan = {
            "operation": "grouped_sum", "aggregation": "sum",
            "old_category_column": "Category", "new_category_column": "Type",
            "old_value_column": "Amount", "new_value_column": "Cost",
        }

    def files(self, **extra):
        return {
            "old_file": csv_upload("old.csv", self.old_text),
            "new_file": csv_upload("new.csv", self.new_text),
            **extra,
        }

    def test_schema_endpoint(self):
        response = self.client.post(reverse("datadelta-v2-schema"), self.files(), format="multipart")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["old"]["row_count"], 3)
        self.assertEqual(response.data["new"]["columns"], ["Type", "Cost"])

    def test_rejects_non_csv_upload(self):
        response = self.client.post(reverse("datadelta-v2-schema"), {
            "old_file": csv_upload("old.pdf", self.old_text),
            "new_file": csv_upload("new.csv", self.new_text),
        }, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn(".csv", response.data["error"])

    def test_compare_rejects_missing_approval(self):
        response = self.client.post(reverse("datadelta-v2-compare"), self.files(
            plan=json.dumps(self.plan)
        ), format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("approval", response.data["error"])

    def test_compare_accepted(self):
        response = self.client.post(reverse("datadelta-v2-compare"), self.files(
            plan=json.dumps(self.plan), approved="true"
        ), format="multipart")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["summary"]["difference"], "1500")
        self.assertEqual(response.data["rows"][0]["percent_change"], "25.00")

    def test_suggest_manual_fallback_without_api(self):
        with patch("data_comparison.services.ai_planner_v2.suggest_plan", side_effect=RuntimeError("offline")):
            response = self.client.post(reverse("datadelta-v2-suggest"), self.files(
                question="Compare group totals"
            ), format="multipart")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "manual_fallback")

    def test_suggest_validated_before_return(self):
        with patch("data_comparison.services.ai_planner_v2.suggest_plan", return_value=self.plan):
            response = self.client.post(reverse("datadelta-v2-suggest"), self.files(
                question="Compare group totals"
            ), format="multipart")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "suggested")

    def test_suggest_invented_column_rejected(self):
        bad_plan = {**self.plan, "new_value_column": "Invented"}
        with patch("data_comparison.services.ai_planner_v2.suggest_plan", return_value=bad_plan):
            response = self.client.post(reverse("datadelta-v2-suggest"), self.files(
                question="Compare groups"
            ), format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("not found", response.data["error"])

class CsvBoundaryTests(SimpleTestCase):
    def test_reject_invalid_files(self):
        for text in ("", "a,b\n", 'a,b\n"x,y', "a,\n1,2", "a,b\n1", "a,b\n1,2,3",
                     "a,b\n" + "1,2\n" * 10001, "a,b\n1,\x00"):
            with self.subTest(sample=text[:15]), self.assertRaises(InputError):
                read_uploaded_csv(csv_upload("sample.csv", text))
        upload = csv_upload("large.csv", "x,y\n1,2")
        upload.size = 20 * 1024 ** 2 + 1
        with self.assertRaises(InputError):
            read_uploaded_csv(upload)

    def test_bom_and_distinct_ids(self):
        old = read_uploaded_csv(csv_upload("old.csv", "\ufeffid,value\n001,50"))
        new = read_uploaded_csv(csv_upload("new.csv", "id,value\n1,50"))
        plan = dict(operation="record_diff", old_id_column="id", new_id_column="id",
                    compare_columns=[{"old": "value", "new": "value"}])
        result = run_mvp_comparison(old, new, plan)
        self.assertEqual(result["records"]["removed_ids"], ["001"])
        self.assertEqual(result["records"]["added_ids"], ["1"])
        for rows in ["1,x\n1,y", ",x"]:
            with self.assertRaises(ValueError):
                run_mvp_comparison(old, read_uploaded_csv(csv_upload("new.csv", "id,value\n"+rows)), plan)

    def test_grouped_boundaries(self):
        plan = dict(operation="grouped_sum", aggregation="sum", old_category_column="c",
                    new_category_column="c", old_value_column="a", new_value_column="a")
        old = read_uploaded_csv(csv_upload("old.csv", "c,a\nx,-2.30"))
        self.assertTrue(run_mvp_comparison(old, old, plan)["warnings"])
        for row in ["y,1", "x,Infinity", "x,", "x,1e1000000"]:
            with self.assertRaises(InputError):
                run_mvp_comparison(old, read_uploaded_csv(csv_upload("new.csv", "c,a\n"+row)), plan)



class GeminiAdapterTests(SimpleTestCase):
    def test_sdk_receives_only_schema_and_question(self):
        import os
        from .services.ai_planner_v2 import suggest_plan
        try:
            from google import genai
        except ImportError:
            self.skipTest("Optional Gemini SDK absent")
        with patch.dict(os.environ, GEMINI_API_KEY="test-only", GEMINI_MODEL="test-model"), patch.object(genai, "Client") as client:
            generate = client.return_value.__enter__.return_value.models.generate_content
            generate.return_value.text = '{"operation":"record_diff"}'
            result = suggest_plan(question="Compare marks", old_columns=["Mark"], new_columns=["Score"])
            self.assertEqual(result["operation"], "record_diff")
            args = generate.call_args.kwargs
            self.assertEqual(args["model"], "test-model")
            metadata = json.loads(args["contents"])
            self.assertEqual(metadata["old_columns"], ["Mark"])
            self.assertEqual(metadata["new_columns"], ["Score"])
            self.assertEqual(metadata["question"], "Compare marks")
            self.assertNotIn("test-only", args["contents"])
            generate.return_value.text = "[]"
            with self.assertRaises(ValueError):
                suggest_plan(question="Compare", old_columns=["Mark"], new_columns=["Score"])

    def test_setup_saves_only_after_success_and_never_overwrites(self):
        import os
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from dotenv import dotenv_values
        try:
            import setup_gemini as setup
        except ImportError:
            self.skipTest("Optional Gemini SDK absent")
        with (
            tempfile.TemporaryDirectory() as directory,
            patch.object(setup, "LOCAL_CONFIG", Path(directory) / ".env.gemini"),
            patch.dict(os.environ, {}, clear=True),
            patch("sys.stdin.isatty", return_value=True),
            patch("getpass.getpass", return_value="test-only"),
            patch("builtins.input", return_value="1"),
            patch("sys.stdout"),
            patch.object(setup.genai, "Client") as client,
        ):
            models = client.return_value.__enter__.return_value.models
            models.list.return_value = [SimpleNamespace(
                name="models/gemini-example", supported_actions=["generateContent"])]
            models.generate_content.return_value.text = "{}"
            with self.assertRaises(SystemExit):
                setup.main()
            self.assertFalse(setup.LOCAL_CONFIG.exists())
            models.generate_content.return_value.text = json.dumps(dict(
                operation="grouped_sum", aggregation="sum",
                old_category_column="Category", new_category_column="Category",
                old_value_column="Amount", new_value_column="Amount"))
            setup.main()
            config = dotenv_values(setup.LOCAL_CONFIG)
            self.assertEqual(config["GEMINI_MODEL"], "gemini-example")
            if os.name == "posix":
                self.assertEqual(setup.LOCAL_CONFIG.stat().st_mode & 0o777, 0o600)
            with self.assertRaisesRegex(SystemExit, "Existing configuration"):
                setup.main()
