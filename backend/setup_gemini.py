"""Configure a personal development machine without putting secrets in shell history."""
import getpass
import json
import os
import re
import sys

from google import genai
from google.genai import types
from data_comparison.services.ai_planner_v2 import LOCAL_CONFIG, suggest_plan


def main():
    if LOCAL_CONFIG.exists() or any(k in os.environ for k in ("GEMINI_API_KEY", "GEMINI_MODEL")):
        raise SystemExit("Existing configuration detected. No changes made.")
    if not sys.stdin.isatty():
        raise SystemExit("Run this command in an interactive terminal.")
    key = getpass.getpass("Personal Gemini API key (hidden): ").strip()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
        raise SystemExit("Invalid key format.")
    with genai.Client(api_key=key, http_options=types.HttpOptions(timeout=15000)) as client:
        models = sorted({
            item.name.removeprefix("models/") for item in client.models.list()
            if item.name and item.name.startswith("models/gemini-")
            and "generateContent" in (item.supported_actions or [])
        })
    if not models:
        raise SystemExit("No Gemini generation models available for this key.")
    for index, name in enumerate(models, 1):
        print(index, name)
    choice = input("Model number for one test request (provider fees may apply), Enter to cancel: ")
    if not choice.isdecimal() or not 1 <= int(choice) <= len(models):
        raise SystemExit("Cancelled. Nothing saved.")
    config = {"GEMINI_API_KEY": key, "GEMINI_MODEL": models[int(choice)-1]}
    columns = ["Category", "Amount"]
    plan = suggest_plan(config=config, question="Sum Amount by Category in both files.",
                            old_columns=columns, new_columns=columns)
    if plan != dict(operation="grouped_sum", aggregation="sum",
                    old_category_column="Category", new_category_column="Category",
                    old_value_column="Amount", new_value_column="Amount"):
        raise SystemExit("Unexpected suggestion. Nothing saved.")
    with open(LOCAL_CONFIG, "x", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)) as file:
        for name, value in config.items():
            print(name, "=", json.dumps(value), sep="", file=file)
    print("Gemini test passed. Saved backend/.env.gemini locally. Restart Django.")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Setup failed. Check your API key, quota, model and connection.") from None
