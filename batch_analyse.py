"""Analyse every row in renewl_dataset.csv and write results back as new columns."""

import csv
import json
import time
import argparse
import os
from dotenv import load_dotenv

from src.agent import agent
from src.utils import format_transcript_for_analysis

load_dotenv()

TARGET_CSV = "input/renewl_dataset.csv"
RESULT_COLS = ["summary", "key_takeaways", "intent_score", "recommendation", "notes"]


def _analyse(segments_json: str) -> dict:
    """Run one transcript through the agent and return a flat dict of results."""
    entries = json.loads(segments_json)
    formatted = format_transcript_for_analysis(entries)

    result = agent.invoke({
        "messages": [{"role": "user",
                      "content": f"Analyze this sales transcript:\n\n{formatted}"}]
    })

    resp = result.get("structured_response")
    if resp is None:
        raise RuntimeError("No structured response from agent")

    data = resp.model_dump() if hasattr(resp, "model_dump") else resp

    return {
        "summary": data.get("summary", ""),
        "key_takeaways": " | ".join(data.get("key_takeaways", [])),
        "intent_score": str(data.get("intent_score", "")),
        "recommendation": data.get("recommendation", ""),
        "notes": data.get("notes") or "",
    }


def _save(fieldnames: list, rows: list):
    """Overwrite the CSV with current state (called after every row for crash safety)."""
    clean_rows = []
    for row in rows:
        clean = {k.lstrip("\ufeff"): v for k, v in row.items()}
        for col in RESULT_COLS:
            clean.setdefault(col, "")
        clean_rows.append(clean)

    all_fields = list(fieldnames)
    for col in RESULT_COLS:
        if col not in all_fields:
            all_fields.append(col)

    with open(TARGET_CSV, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=all_fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(clean_rows)


def run(limit: int = None, delay: float = 0.5):
    with open(TARGET_CSV, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = [col.lstrip("\ufeff") for col in reader.fieldnames]
        rows = list(reader)

    total = min(len(rows), limit) if limit else len(rows)
    already_has_results = all(c in fields for c in RESULT_COLS)

    for i, row in enumerate(rows[:total]):
        clean = {k.lstrip("\ufeff"): v for k, v in row.items()}

        if already_has_results and clean.get("summary", "").strip():
            print(f"  [{i+1}/{total}] skipped (already done)")
            continue

        try:
            results = _analyse(clean["segments"])
        except Exception as exc:
            print(f"  [{i+1}/{total}] error: {exc}")
            results = {col: "" for col in RESULT_COLS}

        for col in RESULT_COLS:
            row[col] = results[col]

        _save(fields, rows)
        print(f"  [{i+1}/{total}] done — intent {results.get('intent_score', '?')}/10")

        if delay and i < total - 1:
            time.sleep(delay)

    _save(fields, rows)
    print(f"\nResults written to {TARGET_CSV}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Batch-analyse renewal call transcripts")
    parser.add_argument("--limit", type=int, default=None, help="Process only the first N rows")
    parser.add_argument("--delay", type=float, default=0.5, help="Pause between API calls (seconds)")
    args = parser.parse_args()

    if not os.getenv("GOOGLE_API_KEY"):
        print("GOOGLE_API_KEY not set — add it to .env")
    else:
        run(limit=args.limit, delay=args.delay)
