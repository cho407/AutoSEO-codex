#!/usr/bin/env python3
"""Group editor-supplied topic and intent pairs for optional offline review."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from file_safety import read_text_limited
from korean_text import normalize_text

MAX_BYTES = 1024 * 1024
MAX_ROWS = 1000
KEY_FIELDS = {"topic", "intent"}
DETAILS = ("keyword", "question", "value_add")
CANDIDATE_FIELDS = KEY_FIELDS | {"id", "in_scope", "source_checked_on", "review_by", *DETAILS}
LINK_OR_HANDLE = re.compile(r"@|//|[a-zA-Z]:\S|\w[.。][^\W\d_]{2,}\b|(?:\d+\.){3}\d+")


def _day(value: object) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(value)


def _text(value: object) -> str:
    if not isinstance(value, str) or len(value) > 500:
        raise ValueError("expected short text")
    text = normalize_text(value)
    if not text.isprintable() or "\ufffd" in text or LINK_OR_HANDLE.search(text):
        raise ValueError("expected plain editorial text")
    return text


def _key(row: dict, fields: set[str]) -> tuple[str, str]:
    if not isinstance(row, dict) or row.keys() - fields:
        raise ValueError("invalid row")
    topic = _text(row.get("topic")).casefold()
    intent = _text(row.get("intent")).casefold()
    if not topic or not intent:
        raise ValueError("topic and intent are required")
    return topic, intent


def _gaps(row: dict, today: date) -> list[str]:
    gaps = [
        "missing-" + field.replace("_", "-") for field in DETAILS if not _text(row.get(field, ""))
    ]
    if row.get("source_checked_on") is None:
        gaps.append("source-not-reviewed")
    elif _day(row["source_checked_on"]) > today:
        gaps.append("future-source")
    if row.get("review_by") is None:
        gaps.append("missing-review-by")
    elif _day(row["review_by"]) < today:
        gaps.append("review-expired")
    return gaps


def build_queue(data: dict, as_of: date) -> dict:
    if not isinstance(data, dict) or data.keys() != {"schema_version", "existing", "candidates"}:
        raise ValueError("invalid queue fields")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("expected schema version 1")
    for rows in (data["existing"], data["candidates"]):
        if not isinstance(rows, list) or len(rows) > MAX_ROWS:
            raise ValueError("expected bounded lists")

    existing = {_key(row, KEY_FIELDS) for row in data["existing"]}
    topics = {topic for topic, _ in existing}
    counts = Counter()
    representatives = {}
    candidates = {}

    # Select complete representatives before resolving even the earliest duplicate.
    for row in data["candidates"]:
        key = _key(row, CANDIDATE_FIELDS)
        ident = row.get("id")
        if not isinstance(ident, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", ident):
            raise ValueError("invalid candidate id")
        if ident in candidates or not isinstance(row.get("in_scope"), bool):
            raise ValueError("expected unique ids and boolean scope")
        gaps = _gaps(row, as_of)
        candidates[ident] = (key, row["in_scope"], gaps)
        if row["in_scope"]:
            counts[key] += 1
            if not gaps:
                representatives.setdefault(key, ident)

    items = []
    for ident, (key, in_scope, reasons) in candidates.items():
        item = {"id": ident, "reasons": reasons}
        if not in_scope:
            item["action"] = "skip"
            reasons.append("out-of-scope")
        elif key in existing:
            item["action"] = "review-existing"
            reasons.append("existing-topic-intent")
        elif key not in representatives:
            item["action"] = "research"
        elif representatives[key] != ident:
            item["action"] = "combine"
            item["combine_with"] = representatives[key]
        elif key[0] in topics:
            item["action"] = "follow-up"
            reasons.append("different-intent")
        else:
            item["action"] = "new"
            reasons.append("new-topic")
            topics.add(key[0])
        if in_scope and counts[key] > 1 and representatives.get(key) != ident:
            reasons.append("duplicate-topic-intent")
        items.append(item)
    return {
        "schema_version": 1,
        "as_of": as_of.isoformat(),
        "demand_status": "unknown",
        "items": items,
    }


def _unique_fields(pairs: list[tuple]) -> dict:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON field")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("input", type=Path)
    parser.add_argument("--as-of", metavar="YYYY-MM-DD")
    args = parser.parse_args(argv)
    try:
        today = date.today() if args.as_of is None else _day(args.as_of)
        raw = read_text_limited(args.input, max_bytes=MAX_BYTES, extensions={".json"})
        data = json.loads(raw, object_pairs_hook=_unique_fields)
    except (OSError, ValueError, RuntimeError):
        parser.error("expected a readable .json file up to 1 MiB and a valid YYYY-MM-DD date")
    try:
        result = build_queue(data, today)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
