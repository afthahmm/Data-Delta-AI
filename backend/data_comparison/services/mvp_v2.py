"""DataDelta v2: stateless, safe CSV comparison helpers.

This module adds an API adapter; existing Day 9–15 services remain untouched.
"""

import csv
import io
from decimal import Decimal
from pathlib import Path

import pandas as pd

from .grouped_sum import grouped_sum
from .grouped_comparison import calculate_change
from .field_changes import compare_all_records

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_ROWS = 10_000
MAX_COLUMNS = 200
MAX_COMPARED_FIELDS = 30


class InputError(ValueError):
    """Safe, user-facing validation failure."""


def read_uploaded_csv(upload):
    if upload is None:
        raise InputError("Upload both old_file and new_file")
    filename = getattr(upload, "name", "")
    if Path(filename).suffix.lower() != ".csv":
        raise InputError("Only .csv files are supported")
    if upload.size == 0:
        raise InputError("CSV file is empty")
    if upload.size > MAX_FILE_BYTES:
        raise InputError("Each CSV must be 20 MiB or smaller")

    try:
        upload.seek(0)
        raw = upload.read(MAX_FILE_BYTES + 1)
        if len(raw) > MAX_FILE_BYTES:
            raise InputError("Each CSV must be 20 MiB or smaller")
        text = raw.decode("utf-8-sig", errors="strict")
        if "\x00" in text:
            raise InputError("CSV contains an invalid NUL character")
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        headers = next((row for row in reader if row), None)
        if not headers:
            raise InputError("CSV header row is missing")
        if not (2 <= len(headers) <= MAX_COLUMNS):
            raise InputError("CSV must have 2 to 200 columns")
        headers = [header.strip() for header in headers]
        if any(not header for header in headers):
            raise InputError("CSV has a blank column name")
        if len({name.casefold() for name in headers}) != len(headers):
            raise InputError("CSV has duplicate column names")

        rows = []
        for line_number, row in enumerate(reader, start=2):
            if not row:
                continue
            if len(row) != len(headers):
                raise InputError(
                    f"CSV record {line_number} has {len(row)} values; "
                    f"expected {len(headers)}"
                )
            rows.append(row)
            if len(rows) > MAX_ROWS:
                raise InputError("CSV exceeds the 10,000 data-row limit")
    except UnicodeDecodeError as error:
        raise InputError("CSV must use UTF-8 encoding") from error
    except csv.Error as error:
        raise InputError(f"Malformed CSV: {error}") from error

    if not rows:
        raise InputError("CSV must contain at least one data row")
    return pd.DataFrame(rows, columns=headers, dtype="string")


def schema_info(frame):
    return {
        "columns": list(frame.columns),
        "row_count": len(frame),
        "column_count": len(frame.columns),
    }


def _column(frame, name, label):
    if not isinstance(name, str) or not name.strip():
        raise InputError(f"{label} is required")
    if name not in frame.columns:
        raise InputError(f"{label} not found: {name}")
    return name


def validate_mvp_plan(old, new, plan):
    if not isinstance(plan, dict):
        raise InputError("Comparison plan must be a JSON object")
    operation = plan.get("operation")

    if operation == "grouped_sum":
        required = {
            "operation", "aggregation", "old_category_column",
            "new_category_column", "old_value_column", "new_value_column",
        }
        if set(plan) != required:
            raise InputError("Grouped plan fields are missing or unexpected")
        if plan["aggregation"] != "sum":
            raise InputError("Only sum aggregation is allowed")
        for key, frame in (
            ("old_category_column", old),
            ("old_value_column", old),
            ("new_category_column", new),
            ("new_value_column", new),
        ):
            _column(frame, plan[key], key)
        if plan["old_category_column"] == plan["old_value_column"]:
            raise InputError("Old category and value columns must differ")
        if plan["new_category_column"] == plan["new_value_column"]:
            raise InputError("New category and value columns must differ")
        return {key: plan[key] for key in sorted(required)}

    if operation == "record_diff":
        required = {
            "operation", "old_id_column", "new_id_column", "compare_columns"
        }
        if set(plan) != required:
            raise InputError("Record plan fields are missing or unexpected")
        old_id = _column(old, plan["old_id_column"], "old_id_column")
        new_id = _column(new, plan["new_id_column"], "new_id_column")
        pairs = plan["compare_columns"]
        if not isinstance(pairs, list) or not (1 <= len(pairs) <= MAX_COMPARED_FIELDS):
            raise InputError("Choose between 1 and 30 comparison field pairs")
        seen_old, seen_new = set(), set()
        checked = []
        for pair in pairs:
            if not isinstance(pair, dict) or set(pair) != {"old", "new"}:
                raise InputError("Each compared field needs old and new names")
            old_col = _column(old, pair["old"], "old compare column")
            new_col = _column(new, pair["new"], "new compare column")
            if old_col == old_id or new_col == new_id:
                raise InputError("Compare fields cannot reuse the ID columns")
            if old_col in seen_old or new_col in seen_new:
                raise InputError("Comparison fields cannot be mapped twice")
            seen_old.add(old_col)
            seen_new.add(new_col)
            checked.append({"old": old_col, "new": new_col})
        return {
            "operation": "record_diff", "old_id_column": old_id,
            "new_id_column": new_id, "compare_columns": checked,
        }

    raise InputError("Unsupported operation: choose grouped_sum or record_diff")


def run_mvp_comparison(old, new, plan):
    """Only accepts plans from the explicit validation allowlist."""
    checked = validate_mvp_plan(old, new, plan)
    if checked["operation"] == "grouped_sum":
        # Bound precision before summing up to 10,000 amounts with Decimal.
        for frame, key in ((old, "old_value_column"), (new, "new_value_column")):
            values = frame[checked[key]].astype("string").str.strip()
            if not values.str.fullmatch(r"[+-]?(?:[0-9]{1,16}(?:\.[0-9]{0,6})?|\.[0-9]{1,6})", na=False).all():
                raise InputError("Invalid numeric amount. Use up to 16 integer and 6 fractional digits.")
        old_totals = grouped_sum(
            old, checked["old_category_column"], checked["old_value_column"]
        )
        new_totals = grouped_sum(
            new, checked["new_category_column"], checked["new_value_column"]
        )
        if set(old_totals) != set(new_totals):
            only_old = sorted(set(old_totals) - set(new_totals))
            only_new = sorted(set(new_totals) - set(old_totals))
            raise InputError(
                f"Category mismatch. Only in old: {only_old}; only in new: {only_new}. "
                "Missing category is NOT automatically zero."
            )
        rows = []
        warnings = []
        for category in sorted(old_totals):
            calc = calculate_change(old_totals[category], new_totals[category])
            if calc["old"] == 0:
                warnings.append(f"{category}: percentage N/A (zero baseline)")
            if calc["old"] < 0:
                warnings.append(f"{category}: old total is negative; interpret percentage carefully")
            rows.append({"category": category, **calc})
        summary = calculate_change(
            sum(old_totals.values(), Decimal("0")),
            sum(new_totals.values(), Decimal("0")),
        )
        if summary["old"] < 0:
            warnings.append("Overall old total is negative; interpret percentage carefully")
        if summary["old"] == 0:
            warnings.append("Overall percentage N/A (zero baseline)")
        return {
            "operation": "grouped_sum", "rows": rows, "summary": summary,
            "warnings": warnings,
            "calculation_note": "Difference = new - old; percent = difference / old × 100; old=0 means N/A",
        }

    # Map explicitly approved old/new fields to consistent temporary names.
    # This reuses the existing record comparison engine without changing it.
    old_normalized = pd.DataFrame({
        "__id__": old[checked["old_id_column"]].astype("string")
    })
    new_normalized = pd.DataFrame({
        "__id__": new[checked["new_id_column"]].astype("string")
    })
    aliases = {}
    for number, pair in enumerate(checked["compare_columns"]):
        temporary_name = f"field_{number}"
        old_normalized[temporary_name] = old[pair["old"]].astype("string")
        new_normalized[temporary_name] = new[pair["new"]].astype("string")
        aliases[temporary_name] = pair

    raw = compare_all_records(old_normalized, new_normalized, "__id__")
    modified = []
    for item in raw["modified_records"]:
        changes = []
        for change in item["changes"]:
            pair = aliases[change["field"]]
            changes.append({
                "old_column": pair["old"],
                "new_column": pair["new"],
                "old": change.get("old", change.get("old-mark")),
                "new": change.get("new", change.get("new-mark")),
            })
        modified.append({"id": item["id"], "changes": changes})
    return {
        "operation": "record_diff",
        "summary": {
            "added": len(raw["added_ids"]),
            "removed": len(raw["removed_ids"]),
            "modified": len(modified),
            "unchanged": len(raw["unchanged_ids"]),
        },
        "records": {
            "added_ids": raw["added_ids"],
            "removed_ids": raw["removed_ids"],
            "unchanged_ids": raw["unchanged_ids"],
            "modified_records": modified,
        },
        "warnings": [
            "Removed means absent from the NEW file, not proof of deletion in real life."
        ],
        "calculation_note": "Match validated unique IDs, then compare only approved field pairs.",
    }


def json_safe(value):
    """Convert Decimal/Pandas/NumPy values without inventing missing values."""
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if value is None or value is pd.NA:
        return None
    if hasattr(value, "item") and callable(value.item):
        return json_safe(value.item())
    if isinstance(value, float) and pd.isna(value):
        return None
    return value
