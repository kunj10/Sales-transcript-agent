"""Analyse a single transcript from the CSV and print the result."""

import os
import csv
import json
import argparse
from dotenv import load_dotenv

from src.agent import agent
from src.utils import format_transcript_for_analysis

load_dotenv()

TARGET_CSV = "input/renewl_dataset.csv"

def analyze_transcript(segments_json: str) -> dict:
    """Parse segments JSON, run through the agent, return the analysis dict."""
    entries = json.loads(segments_json)
    formatted = format_transcript_for_analysis(entries)

    result = agent.invoke({
        "messages": [{"role": "user",
                      "content": f"Analyze this sales transcript:\n\n{formatted}"}]
    })

    resp = result.get("structured_response")
    if not resp:
        raise ValueError("Agent returned no structured response")

    data = resp.model_dump() if hasattr(resp, "model_dump") else resp

    # display
    intent = data.get("intent_score", 0)
    label = "Low" if intent <= 3 else "Medium" if intent <= 6 else "High"

    print("=" * 60)
    print("SALES TRANSCRIPT ANALYSIS REPORT")
    print("=" * 60)
    print(f"\nSummary:\n{data['summary']}\n")
    print(f"Purchase Intent: {intent}/10 — {label}")
    print(f"\nKey Takeaways:")
    for i, t in enumerate(data["key_takeaways"], 1):
        print(f"  {i}. {t}")
    print(f"\nRecommendation:\n{data.get('recommendation', 'N/A')}")
    if data.get("notes"):
        print(f"\nNotes:\n{data['notes']}")
    print("=" * 60)
    print(json.dumps(data, indent=2, ensure_ascii=False))
    print("=" * 60)

    return data


def main():
    if not os.getenv("GOOGLE_API_KEY"):
        print("GOOGLE_API_KEY not set — add it to .env")
        return

    parser = argparse.ArgumentParser(description="Analyse a single row from the CSV")
    parser.add_argument("--row", type=int, default=1, help="Row number to analyse (1-based)")
    args = parser.parse_args()

    with open(TARGET_CSV, "r", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    idx = args.row - 1
    if idx < 0 or idx >= len(rows):
        print(f"Row {args.row} out of range (CSV has {len(rows)} rows)")
        return

    row = {k.lstrip("\ufeff"): v for k, v in rows[idx].items()}
    print(f"Analysing row {args.row} of {len(rows)}...\n")
    analyze_transcript(row["segments"])

if __name__ == "__main__":
    main()
