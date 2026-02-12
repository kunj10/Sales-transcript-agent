"""Transcript formatting helpers."""

from typing import List, Dict, Any


def format_transcript_for_analysis(entries: List[Dict[str, Any]]) -> str:
    """Turn a list of speaker/transcription dicts into a readable transcript.

    Consecutive lines from the same speaker are merged into one block
    so the LLM sees a cleaner conversation flow.
    """
    if not entries:
        return "Empty transcript."

    lines = ["Sales Call Transcript:", "=" * 50]
    prev_speaker = None
    buffer: list[str] = []

    for entry in entries:
        speaker = entry.get("speaker", "Unknown")
        text = entry.get("transcription", "").strip()
        if not text:
            continue

        if speaker == prev_speaker:
            buffer.append(text)
        else:
            if prev_speaker:
                lines.append(f"{prev_speaker}: {' '.join(buffer)}")
            prev_speaker = speaker
            buffer = [text]

    if prev_speaker and buffer:
        lines.append(f"{prev_speaker}: {' '.join(buffer)}")

    lines.append("=" * 50)
    return "\n".join(lines)
