#!/usr/bin/env python3
"""Offline, text-free observations from editor-supplied blog blocks."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, urlsplit

from file_safety import read_text_limited
from korean_text import normalize_text

MAX_BYTES = 1024 * 1024
MAX_ISSUES = 50
MAX_REPEATS = 100
TEXT_ROLES = {"body", "heading", "quote", "source"}
ROLES = TEXT_ROLES | {"table", "image", "divider", "blank"}
VISIBLE_URL = re.compile(r"""https?://[^\s<>"']+""", re.I)
SUFFIX = re.compile(r"[a-zA-Z0-9%][a-zA-Z0-9._~%/?=&+#-]{0,127}")
GLUED = re.compile(
    r"(?<=\S)(?:참고 ?자료(?=[:：])|자료 ?출처|(?<!자료)출처|Sources?|sources?(?=[:：]))(?=\s|[:：|]|$)"
)


def _require(condition: bool) -> None:
    if not condition:
        raise ValueError("invalid blog review input")


def _text(value: object, limit: int, *, optional: bool = False) -> str:
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError("invalid string")
    # file_safety replaces undecodable UTF-8. Reject it and escaped lone surrogates.
    _require(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffd]", value))
    value = value.strip()
    _require(optional or bool(value))
    return value


def _path_key(path: str) -> str:
    # Encode Unicode and canonicalize hex digits only for non-ASCII bytes.
    # Never unescape path separators or interpret query values.
    return re.sub(
        r"[^\x00-\x7f]+|%[89a-fA-F][0-9a-fA-F]",
        lambda m: m[0].upper() if m[0].isascii() else quote(m[0]),
        path,
    )


def _url_key(value: str) -> str | None:
    # Only scheme and authority are case-insensitive. Never resolve a host.
    try:
        parts = urlsplit(value)
        if parts.scheme in {"http", "https"} and parts.hostname and parts.username is None:
            return parts._replace(netloc=parts.netloc.lower(), path=_path_key(parts.path) or "/").geturl()
    except ValueError:
        pass
    return None


def _issues(blocks: list[dict]) -> list[dict]:
    findings = []
    pending = None
    for i, block in enumerate(blocks):
        text = block.get("text", "").strip()
        href = block.get("href", "").strip()
        if block["role"] in {"heading", "body", "source"}:
            if GLUED.search(VISIBLE_URL.sub(" ", text)):
                findings.append({"reason": "glued-source-label", "block": i})
            if not href and any(_url_key(m[0].rstrip(".,;!)]}。")) for m in VISIBLE_URL.finditer(text)):
                findings.append({"reason": "visible-url-no-target", "block": i})
        if not href:
            if pending is not None and block["role"] in {"body", "source"}:
                index, expected = pending
                matches = (text == expected or _path_key(text) == expected) if expected else SUFFIX.fullmatch(text)
                if matches:
                    findings.append({"reason": "possible-split-url", "block": index, "suffix_block": i})
                    pending = None
            continue
        target = _url_key(href)
        if not target:
            continue
        visible = VISIBLE_URL.search(text)
        shown = _url_key(visible.group()) if visible else None
        if shown and shown != target:
            shown = shown.rstrip(".,;!)]}。")
            if shown != target:
                findings.append({"reason": "visible-url-mismatch", "block": i})
        if href.endswith("-"):
            # A longer displayed URL gives stronger evidence than a slug-shaped word.
            expected = shown[len(target):] if shown and shown.startswith(target) else ""
            pending = i, expected
    return findings


def _term_locations(post: dict, body: dict, headings: dict) -> list[dict]:
    title = normalize_text(_text(post["title"], 500)).casefold()
    terms = post["terms"]
    _require(isinstance(terms, list) and len(terms) <= 20)
    paragraphs = [text.casefold() for text in body.values()]
    labels = [text.casefold() for text in headings.values()]
    opening = paragraphs[0] if paragraphs else ""
    locations = []
    for i, term in enumerate(terms):
        key = normalize_text(_text(term, 100)).casefold()
        locations.append({
            "index": i, "title": title.count(key), "opening": opening.count(key),
            "body": sum(text.count(key) for text in paragraphs),
            "headings": sum(text.count(key) for text in labels),
        })
    return locations


def _observe(post: dict, patterns: dict) -> dict:
    blocks = post["blocks"]
    _require(isinstance(blocks, list) and 1 <= len(blocks) <= 500)
    roles = Counter()
    body, headings = {}, {}
    lead = None
    for i, block in enumerate(blocks):
        _require(isinstance(block, dict) and not block.keys() - {"role", "text", "href"})
        role = block.get("role")
        _require(isinstance(role, str) and role in ROLES)
        text = _text(block.get("text", ""), 8192, optional=role not in TEXT_ROLES)
        _text(block.get("href", ""), 2048, optional=True)
        roles[role] += 1
        if lead is None and role not in {"blank", "divider"}:
            lead = role
        if role == "body":
            body[i] = normalize_text(text)
        elif role == "heading":
            headings[i] = normalize_text(text)

    def record(reason: str, index: int, text: str) -> None:
        patterns[reason, text].setdefault(post["id"], []).append(index)

    if body:
        first, last = next(iter(body)), next(reversed(body))
        record("same-opening", first, body[first])
        record("same-ending", last, body[last])
    for i, text in headings.items():
        record("same-heading", i, text)

    endings = [text.rstrip(".!?…。”’\"' ") for text in body.values()]
    issues = _issues(blocks)
    return {
        "id": post["id"], "terms": _term_locations(post, body, headings),
        "structure": {
            "counts": roles, "image_only_lead": int(lead == "image"),
            "heading_indices": list(headings), "paragraph_indices": list(body),
            "paragraph_lengths": [len(text) for text in body.values()],
        },
        "voice": {
            "yo": sum(text.endswith("요") for text in endings),
            "formal": sum(text.endswith(("니다", "십시오")) for text in endings),
        },
        "issues": issues[:MAX_ISSUES], "omitted_issues": max(0, len(issues) - MAX_ISSUES),
    }


def _heading_prefix_repeats(patterns: dict) -> list[dict]:
    variants = defaultdict(list)
    for (reason, text), matches in patterns.items():
        if reason != "same-heading":
            continue
        # Only consider labels before the first URL, never inside a URL.
        label = GLUED.search(VISIBLE_URL.split(text, maxsplit=1)[0])
        if label and re.search(r"[가-힣]", text[:label.start()]):
            variants[text[:label.start()]].append(matches)

    groups = []
    for headings in variants.values():
        if len(headings) < 2:
            continue
        combined = defaultdict(list)
        for matches in headings:
            for ident, indices in matches.items():
                combined[ident].extend(indices)
        if len(combined) > 1:
            groups.append({"reason": "same-heading-prefix", "matches": {
                ident: sorted(indices) for ident, indices in combined.items()
            }})
    return groups


def review(data: dict) -> dict:
    _require(isinstance(data, dict) and data.keys() == {"schema_version", "posts"})
    _require(type(data["schema_version"]) is int and data["schema_version"] == 1)
    _require(isinstance(data["posts"], list) and 1 <= len(data["posts"]) <= 40)
    ids = set()
    patterns = defaultdict(dict)
    posts = []
    for post in data["posts"]:
        _require(isinstance(post, dict) and post.keys() == {"id", "title", "terms", "blocks"})
        ident = post["id"]
        _require(isinstance(ident, str) and bool(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", ident)))
        _require(ident not in ids)
        ids.add(ident)
        posts.append(_observe(post, patterns))
    repeats = [
        {"reason": reason, "matches": matches}
        for (reason, _), matches in patterns.items() if len(matches) > 1
    ]
    repeats.extend(_heading_prefix_repeats(patterns))
    return {
        "schema_version": 1, "posts": posts, "repeats": repeats[:MAX_REPEATS],
        "omitted_repeats": max(0, len(repeats) - MAX_REPEATS),
    }


def _unique_fields(pairs: list[tuple]) -> dict:
    result = dict(pairs)
    _require(len(result) == len(pairs))
    return result


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        _require(len(args) == 1 and not args[0].startswith(("-", "//", "\\\\")) and "://" not in args[0])
        path = Path(args[0]).expanduser()
        _require(path.suffix.lower() == ".json" and not path.is_symlink())
        raw = read_text_limited(path, max_bytes=MAX_BYTES, extensions={".json"})
        result = review(json.loads(raw, object_pairs_hook=_unique_fields))
    except (OSError, ValueError, RuntimeError):
        print('{"error":"invalid-blog-review-input"}', file=sys.stderr)
        raise SystemExit(2) from None
    print(json.dumps(result, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
