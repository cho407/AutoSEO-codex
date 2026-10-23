#!/usr/bin/env python3
"""
Conservative local cleanup and an optional, fail-closed candidate adoption gate.

``humanize(text, language=..., tone=...)`` retains its result contract. Korean
morphological substitutions and minimal English surface cleanup run only outside
opaque/structured spans; broader English substitutions remain suggestions.
Candidate generation belongs to the existing authorized host, not this helper.
The pinned im-not-ai adaptation is instructions/data, not its upstream runtime.

Candidate mode requires exact finding-linked edits, protected source anchors,
an independently supplied hash-bound semantic review, and a fresh local audit.
Software checks cannot authenticate the reviewer or prove semantic truth.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

from file_safety import read_text_limited, resolve_input_file, write_text_safely

# AutoSEO replacements run in order. Each entry is (pattern, replacement, label).
# Patterns are compiled with re.IGNORECASE and \b word boundaries where
# appropriate. The replacement preserves the original case of the first
# character (e.g. "Leverage X" -> "Use X", not "use X").
_REPLACEMENTS: tuple[tuple[str, str, str], ...] = (
    (r"\bdelve\s+deeper\s+into\b", "explore", "delve-deeper-into"),
    (r"\bdelve\s+into\b", "explore", "delve-into"),
    (r"\bin\s+the\s+ever-evolving\s+landscape\s+of\b", "in", "ever-evolving-landscape"),
    (r"\bin\s+the\s+ever-evolving\s+world\s+of\b", "in", "ever-evolving-world"),
    (r"\bever-evolving\b", "changing", "ever-evolving"),
    (r"\bever-changing\b", "changing", "ever-changing"),
    (r"\bnavigating\s+the\s+complexities\s+of\b", "handling", "navigating-complexities"),
    (r"\btapestry\s+of\b", "range of", "tapestry-of"),
    (r"\b(rich|intricate|complex)\s+tapestry\b", "range", "rich-tapestry"),
    (r"\bembark\s+on\s+a\s+journey\b", "begin", "embark-journey"),
    (r"\ba\s+testament\s+to\b", "evidence of", "testament-to"),
    (r"\ba\s+beacon\s+of\b", "a leader in", "beacon-of"),
    (r"\b(the\s+|a\s+)?cornerstone\s+of\b", "central to", "cornerstone-of"),
    (r"\bat\s+the\s+heart\s+of\b", "central to", "at-the-heart-of"),
    (r"\bin\s+essence,\s*", "", "in-essence"),
    (r"\bin\s+conclusion,\s*", "", "in-conclusion"),
    (r"\bultimately,\s*", "", "ultimately-comma"),
    (r"\bmoreover,\s*", "", "moreover-comma"),
    (r"\bfurthermore,\s*", "", "furthermore-comma"),
    (r"\bhowever,\s+it'?s\s+worth\s+noting\s+that\b", "however,", "worth-noting-clause"),
    (r"\bit'?s\s+worth\s+noting\s+that\b", "note:", "worth-noting"),
    (r"\bby\s+leveraging\b", "by using", "by-leveraging"),
    (r"\bleverage\s+the\s+power\s+of\b", "use", "leverage-power"),
    (r"\bleveraging\s+the\s+power\s+of\b", "using", "leveraging-power"),
    (r"\bharness\s+the\s+power\s+of\b", "use", "harness-power"),
    (r"\bunlock\s+(?:the\s+(?:full\s+)?)?potential\b", "use", "unlock-potential"),
    (r"\bopen\s+up\s+a\s+world\s+of\b", "enable", "open-world"),
    (r"\ba\s+world\s+of\s+possibilities\b", "options", "world-possibilities"),
    (r"\belevate\s+your\b", "improve your", "elevate-your"),
    (r"\btransform\s+your\b", "improve your", "transform-your"),
    (r"\brevolutionize\s+the\s+way\b", "change how", "revolutionize-the-way"),
    (r"\bgame-?changer\b", "important", "game-changer"),
    (r"\bcutting-?edge\b", "modern", "cutting-edge"),
    (r"\bstate-of-the-art\b", "modern", "state-of-the-art"),
    (r"\bin\s+summary,\s*", "", "in-summary"),
    (r"\bto\s+summarize,\s*", "", "to-summarize"),
    (r"\bto\s+put\s+it\s+simply,\s*", "", "to-put-simply"),
    (r"\bin\s+a\s+nutshell,\s*", "", "in-nutshell"),
    (r"\bit'?s\s+important\s+to\s+note\s+that\b", "note:", "important-note"),
    (r"\bin\s+today'?s\s+(fast-paced|digital|competitive)\s+(world|age|landscape)\b",
     "today", "today-cliche"),
    (r"\bneedless\s+to\s+say,?\s*", "", "needless-to-say"),
    (r"\bat\s+the\s+end\s+of\s+the\s+day\b", "ultimately", "end-of-the-day"),
    (r"\bwhen\s+it\s+comes\s+to\b", "for", "when-it-comes-to"),
    (r"\bfirst\s+and\s+foremost,?\s*", "first,", "first-and-foremost"),
    (r"\blast\s+but\s+not\s+least,?\s*", "finally,", "last-but-not-least"),
    (r"\blet'?s\s+dive\s+(in|into)\b", "starting with", "let-us-dive"),
    (r"\blet'?s\s+take\s+a\s+(closer|deeper)\s+look\b", "look at", "let-us-take-look"),
)


_ENGLISH_PATTERNS = [
    (re.compile(p, re.IGNORECASE), repl, label)
    for p, repl, label in _REPLACEMENTS
]
_AUTOMATIC_ENGLISH_LABELS = frozenset({"delve-into"})

_KOREAN_REPLACEMENTS: tuple[tuple[str, str, str], ...] = (
    (
        r"(확인|설정|사용|진행|제공|결정|고려|설명)(?:을|를)\s+하는 것이 가능합니다",
        r"\1할 수 있습니다",
        "명사화-가능합니다",
    ),
    (r"하는 것이 가능합니다", "할 수 있습니다", "가능합니다-번역투"),
    (
        r"(확인|설정|사용|진행|제공|결정|고려|설명)(?:을|를)\s+하",
        r"\1하",
        "불필요한-명사화",
    ),
    (r"되어집니다", "됩니다", "이중피동-되어집니다"),
    (r"되어지는", "되는", "이중피동-되어지는"),
    (r"되어질", "될", "이중피동-되어질"),
    (r"되어졌", "됐", "이중피동-되어졌"),
    (r"필요로 합니다", "필요합니다", "필요로-합니다"),
)
_KOREAN_PATTERNS = [
    (re.compile(pattern), replacement, label)
    for pattern, replacement, label in _KOREAN_REPLACEMENTS
]

_KOREAN_REVIEW_PATTERNS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (
        re.compile(r"에 있어서"),
        "에-있어서",
        "문맥에 따라 '에서', '에는', 또는 문장 재구성이 자연스러울 수 있습니다.",
    ),
    (
        re.compile(r"에 의해"),
        "에-의해",
        "행위 주체가 중요하면 능동문으로 바꿀 수 있지만 사실관계를 먼저 확인하세요.",
    ),
    (
        re.compile(r"(?:이것|그것)은"),
        "지시대명사",
        "무엇을 가리키는지 명사로 밝혀야 하는지 확인하세요.",
    ),
    (
        re.compile(r"라는 것을 알 수 있(?:습니다|어요)"),
        "라는-것을-알-수",
        "근거가 명확하면 결론을 직접 말하는 편이 자연스러울 수 있습니다.",
    ),
)

_TONE_ENDINGS: dict[str, str] = {
    "friendly": "haeyo",
    "expert-friendly": "haeyo",
    "conversational": "haeyo",
    "warm": "haeyo",
    "persuasive": "haeyo",
    "professional": "hamnida",
    "concise": "hamnida",
    "custom": "custom",
}


def _preserve_case(match_text: str, replacement: str) -> str:
    """If the original starts uppercase, capitalise the replacement."""
    if not replacement:
        return ""
    if match_text and match_text[0].isupper() and not replacement[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement


def _language(text: str, requested: str) -> str:
    if requested != "auto":
        return requested
    korean = sum("가" <= char <= "힣" for char in text)
    latin = sum(char.isascii() and char.isalpha() for char in text)
    return "ko" if korean > latin else "en"


def _review_findings(text: str) -> list[dict]:
    findings: list[dict] = []
    for pattern, label, guidance in _KOREAN_REVIEW_PATTERNS:
        matches = list(pattern.finditer(text))
        if matches:
            findings.append(
                {
                    "label": label,
                    "count": len(matches),
                    "examples": [match.group(0) for match in matches[:3]],
                    "guidance": guidance,
                    "automatic": False,
                }
            )
    return findings


def _tone_validation(text: str, tone: str | None) -> dict:
    requested_ending = _TONE_ENDINGS.get(tone or "")
    if not tone:
        return {
            "requested": None,
            "expected_ending": None,
            "compliant": None,
            "matching_endings": 0,
            "conflicting_endings": 0,
            "note": "No tone preset was requested.",
        }
    if requested_ending == "custom":
        return {
            "requested": tone,
            "expected_ending": "custom",
            "compliant": None,
            "matching_endings": 0,
            "conflicting_endings": 0,
            "note": "Custom tone requires semantic review against the confirmed profile.",
        }
    sentences = [
        item.strip()
        for item in re.split(r"(?<=[.!?])\s+|\n+", text)
        if item.strip()
    ]
    friendly = sum(bool(re.search(r"요[.!?]?$", item)) for item in sentences)
    formal = sum(
        bool(re.search(r"(?:니다|십시오)[.!?]?$", item))
        for item in sentences
    )
    matching = friendly if requested_ending == "haeyo" else formal
    conflicting = formal if requested_ending == "haeyo" else friendly
    compliant = matching > 0 and conflicting == 0
    note = (
        "Sentence endings match the requested preset."
        if compliant
        else "Review mixed or unmatched sentence endings before publication."
    )
    return {
        "requested": tone,
        "expected_ending": requested_ending,
        "compliant": compliant,
        "matching_endings": matching,
        "conflicting_endings": conflicting,
        "note": note,
    }


def _opaque_spans(text: str) -> list[tuple[int, int]]:
    """Freeze code, URLs, quotes and useful Markdown structure, including spacing."""
    spans = [
        match.span() for match in re.finditer(
            r"<(?:pre|code)\b[^>]*>[\s\S]*?</(?:pre|code)>|"
            r"https?://[^\s<>]+|`[^`\n]+`|\"[^\"]*\"|“[^”]*”|‘[^’]*’|'[^'\n]+'",
            text,
        )
    ]
    offset = 0
    fence = None
    for line in text.splitlines(keepends=True):
        marker = re.match(r"^[ \t]*(`{3,}|~{3,})", line)
        if fence or marker or re.match(r"^(?: {4}|\t|[ \t]*(?:#{1,6}\s|>\s?|[-*+]\s|\d+[.)]\s|\|))", line):
            spans.append((offset, offset + len(line)))
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif (token[0] == fence[0] and len(token) >= len(fence)
                  and not line[marker.end():].strip()):
                fence = None
        offset += len(line)
    return spans


def _overlaps(start: int, end: int, spans: list[tuple[int, int]]) -> bool:
    return any(start < right and end > left for left, right in spans)


def humanize(text: str, *, language: str = "auto", tone: str | None = None) -> dict:
    """Return compatible cleanup/diagnostics; never normalize global whitespace."""
    if language not in {"auto", "en", "ko"}:
        raise ValueError("language must be auto, en, or ko")
    if tone is not None and tone not in _TONE_ENDINGS:
        raise ValueError(f"unsupported tone preset: {tone}")
    changes: list[dict] = []
    cleaned = text
    detected_language = _language(text, language)
    patterns = [entry for entry in _ENGLISH_PATTERNS if entry[2] in _AUTOMATIC_ENGLISH_LABELS]
    if detected_language == "ko":
        patterns.extend(_KOREAN_PATTERNS)

    for pattern, replacement, label in patterns:
        opaque = _opaque_spans(cleaned)

        def _repl(match):
            original = match.group(0)
            if "\n" in original or "\r" in original or _overlaps(*match.span(), opaque):
                return original
            if label in _AUTOMATIC_ENGLISH_LABELS:
                start = cleaned.rfind("\n", 0, match.start()) + 1
                end = cleaned.find("\n", match.end())
                if _SENSITIVE.search(cleaned[start:end if end >= 0 else len(cleaned)]):
                    return original
            new = _preserve_case(original, match.expand(replacement))
            changes.append({"label": label, "from": original, "to": new})
            return new

        cleaned = pattern.sub(_repl, cleaned)

    suggestions = [
        {"label": label, "count": len(list(pattern.finditer(cleaned))), "automatic": False}
        for pattern, _, label in _ENGLISH_PATTERNS if pattern.search(cleaned)
    ]
    return {
        "cleaned": cleaned,
        "changes": changes,
        "change_count": len(changes),
        "suggestions": suggestions,
        "language": detected_language,
        "translationese_findings": (
            _review_findings(cleaned) if detected_language == "ko" else []
        ),
        "tone_validation": _tone_validation(cleaned, tone),
        "limitations": [
            "Only meaning-preserving deterministic replacements are automatic.",
            "Natural Korean flow and custom voice still require semantic editorial review.",
        ],
    }


RULES_PATH = Path(__file__).resolve().parents[1] / "third_party/im-not-ai/rules.json"
RULES_SHA256 = "738c44a85bbfbba4c43ded1ae0707efc4116a509960a91fb4605be2a4cd63380"
SEMANTIC_CHECKLIST = (
    "answer_sufficiency", "facts_units_dates", "clause_bindings", "conditions_exclusions",
    "negation_modality", "names_quotes_urls", "no_invented_experience",
    "genre_register_voice", "structure", "naturalness",
)
_SENSITIVE = re.compile(
    r"\d|않|없|아니|못|안\s|조건|제외|경우|만약|면(?:\s|[.,!?]|$)|"
    r"수\s*(?:있|없)|가능|반드시|보장|확실|추정|가정|예시|세전|세후|월|연간|"
    r"\b(?:not|no|never|if|unless|may|might|must|could|should|only|except|"
    r"hypothetical|actual|monthly|annual|pretax|aftertax)\b",
    re.IGNORECASE,
)


def text_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def protection_sha256(protection: object) -> str:
    """Canonical JSON binding, consistent with the existing evidence packet pattern."""
    return text_sha256(json.dumps(
        protection, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
    ))


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _read_exact(path: str | os.PathLike[str]) -> str:
    """Bounded strict UTF-8; preserve CRLF and all other original characters."""
    resolved = resolve_input_file(path)
    with resolved.open("rb") as handle:
        raw = handle.read(20 * 1024 * 1024 + 1)
    _require(len(raw) <= 20 * 1024 * 1024, "input exceeds safety limit")
    return raw.decode("utf-8")


def _validate_protection(original: str, protection: object) -> dict:
    if not isinstance(protection, dict):
        raise ValueError("protection must be an object")
    _require(type(protection.get("version")) is int and protection["version"] == 1,
             "unsupported protection version")
    _require(protection.get("original_sha256") == text_sha256(original),
             "protection original_sha256 mismatch")
    for key in ("author", "genre", "register", "voice", "name_inventory_note"):
        _require(_nonempty(protection.get(key)), f"protection requires {key}")
    names = protection.get("protected_names")
    if not isinstance(names, list) or not all(_nonempty(name) for name in names):
        raise ValueError("explicit protected_names list required (empty only after inventory)")
    checklist = protection.get("semantic_checklist")
    if not isinstance(checklist, dict):
        raise ValueError("semantic_checklist required")
    for key in SEMANTIC_CHECKLIST:
        _require(_nonempty(checklist.get(key)), f"semantic_checklist requires {key}")
    anchors = protection.get("anchors")
    if not isinstance(anchors, list):
        raise ValueError("exact protected anchors required")
    for anchor in anchors:
        _require(isinstance(anchor, dict), "protected anchor must be an object")
        start, text = anchor.get("start"), anchor.get("text")
        _require(type(start) is int and start >= 0 and _nonempty(text),
                 "protected anchor requires start/text")
        _require(original[start:start + len(text)] == text, "protected anchor location mismatch")
        _require(_nonempty(anchor.get("source")), "protected anchor requires source binding")
    _require(isinstance(protection.get("findings"), list), "findings list required")
    return protection


def _find_edits(original: str, candidate: str, protection: dict, rules: dict) -> list[dict]:
    vocabulary = {
        rule["id"]: {(item["before"], item["after"]) for item in rule["substitutions"]}
        for rule in rules["rules"]
    }
    edits = []
    ids = set()
    for finding in protection["findings"]:
        _require(isinstance(finding, dict), "finding must be an object")
        identifier, start = finding.get("id"), finding.get("start")
        _require(_nonempty(identifier) and identifier not in ids, "finding IDs must be unique")
        ids.add(identifier)
        _require(type(start) is int and start >= 0, "finding requires exact start")
        before, after = finding.get("before"), finding.get("after")
        rule_id = finding.get("rule_id")
        _require(isinstance(rule_id, str) and rule_id in vocabulary, "unknown pinned rule_id")
        _require(isinstance(before, str) and isinstance(after, str)
                 and (before, after) in vocabulary[rule_id], "unsupported rule substitution")
        _require(original[start:start + len(before)] == before, "finding original span mismatch")
        _require(_nonempty(finding.get("reason")), "finding requires contextual reason")
        edits.append(finding)
    edits.sort(key=lambda item: item["start"])
    end = 0
    parts = []
    for edit in edits:
        start, before = edit["start"], edit["before"]
        _require(start >= end, "overlapping findings")
        parts.extend((original[end:start], edit["after"]))
        end = start + len(before)
    parts.append(original[end:])
    _require("".join(parts) == candidate, "candidate contains unlinked or unsupported changes")
    return edits


def _sensitive_lines(text: str, names: list[str]) -> Counter:
    """A location-bound multiset, not a bag/set of numbers or fact strings."""
    opaque = _opaque_spans(text)
    result = Counter()
    offset = 0
    for number, line in enumerate(text.splitlines(keepends=True)):
        if (_SENSITIVE.search(line) or any(name in line for name in names)
                or _overlaps(offset, offset + len(line), opaque)):
            result[(number, line)] += 1
        offset += len(line)
    return result


def _check_protected(original: str, candidate: str, protection: dict, edits: list[dict]) -> None:
    _require(_sensitive_lines(original, protection["protected_names"])
             == _sensitive_lines(candidate, protection["protected_names"]),
             "sensitive line multiset/location changed (facts, meaning or structure)")
    for anchor in protection["anchors"]:
        start, text = anchor["start"], anchor["text"]
        spans = [(start, start + len(text))]
        _require(not any(_overlaps(edit["start"], edit["start"] + len(edit["before"]), spans)
                         for edit in edits), "edit intersects protected exact span")
        shift = sum(len(edit["after"]) - len(edit["before"]) for edit in edits
                    if edit["start"] + len(edit["before"]) <= start)
        _require(candidate[start + shift:start + shift + len(text)] == text,
                 "protected candidate span/location mismatch")


def _check_review(review: object, protection: dict, bindings: dict, edits: list[dict]) -> None:
    if not isinstance(review, dict):
        raise ValueError("missing independent semantic review")
    _require(type(review.get("version")) is int and review["version"] == 1
             and review.get("decision") == "accept",
             "semantic review did not accept")
    _require(review.get("independent") is True and _nonempty(review.get("reviewer"))
             and review["reviewer"].strip().casefold() != protection["author"].strip().casefold(),
             "review must be independent of candidate author")
    for key, expected in bindings.items():
        _require(review.get(key) == expected, f"review {key} mismatch; re-review required")
    _require(review.get("inventory_complete") is True, "semantic inventory incomplete")
    checklist = review.get("checklist")
    if not isinstance(checklist, dict):
        raise ValueError("review checklist required")
    for key in SEMANTIC_CHECKLIST:
        item = checklist.get(key)
        _require(isinstance(item, dict) and item.get("preserved") is True
                 and _nonempty(item.get("note")), f"semantic review uncertain: {key}")
    reviewed = review.get("edits")
    if not isinstance(reviewed, list):
        raise ValueError("per-edit semantic review required")
    _require(all(isinstance(item, dict) and _nonempty(item.get("finding_id")) for item in reviewed),
             "review edit requires finding_id")
    _require(Counter(item.get("finding_id") for item in reviewed if isinstance(item, dict))
             == Counter(edit["id"] for edit in edits) and len(reviewed) == len(edits),
             "semantic review must cover each edit exactly once")
    for item in reviewed:
        _require(item.get("meaning_preserved") is True and _nonempty(item.get("note")),
                 "edit meaning uncertain")


def _write_audit(audit_dir: str | os.PathLike[str], files: dict[str, str]) -> str:
    """Exclusive leaf directory; no symlink traversal, parent creation or overwrites.

    Directory descriptors bind traversal/writes even if paths are renamed. This
    is local accident resistance, not an OS sandbox against the same account.
    """
    path = Path(audit_dir).expanduser().absolute()
    _require(all(hasattr(os, name) for name in ("O_DIRECTORY", "O_NOFOLLOW"))
             and {os.open, os.mkdir} <= getattr(os, "supports_dir_fd", set()),
             "exclusive audit requires no-follow directory-relative operations; no adoption")
    _require(".." not in path.parts, "audit path must not contain '..'")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:-1]:
            child = os.open(part, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        os.mkdir(path.name, mode=0o700, dir_fd=descriptor)
        child = os.open(path.name, flags, dir_fd=descriptor)
        os.close(descriptor)
        descriptor = child
        for name, content in files.items():
            output = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=descriptor)
            with os.fdopen(output, "w", encoding="utf-8", newline="") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
    except OSError as exc:
        raise ValueError(f"exclusive audit failed (no overwrite/symlink traversal): {exc}") from exc
    finally:
        os.close(descriptor)
    return str(path)


def _audit_diff(original: str, candidate: str) -> str:
    lines = difflib.unified_diff(
        original.splitlines(keepends=True), candidate.splitlines(keepends=True),
        fromfile="original.txt", tofile="candidate.txt",
    )
    return "".join(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n"
                   for line in lines)


def polish_candidate(
    original: str, candidate: str, *, protection: object, review: object = None,
    audit_dir: str | os.PathLike[str], rules_path: str | os.PathLike[str] = RULES_PATH,
) -> dict:
    """Select candidate only after every deterministic and declared semantic gate.

    Always retain both exact texts and rule bytes, even on a hold. An audit I/O
    failure raises, never returns an adopted result. No provider calls or approval.
    """
    errors = []
    rules_text = ""
    rules = None
    try:
        rules_text = _read_exact(rules_path)
        _require(text_sha256(rules_text) == RULES_SHA256, "unreadable/unpinned rules hash")
        rules = json.loads(rules_text)
    except (ValueError, OSError) as exc:
        errors.append(f"rules: {exc}")
    bindings = {
        "original_sha256": text_sha256(original),
        "candidate_sha256": text_sha256(candidate),
        "protection_sha256": protection_sha256(protection),
        "rules_sha256": text_sha256(rules_text),
    }
    edits = []
    try:
        packet = _validate_protection(original, protection)
        if rules is not None:
            edits = _find_edits(original, candidate, packet, rules)
            _check_protected(original, candidate, packet, edits)
            if candidate != original:
                _check_review(review, packet, bindings, edits)
    except ValueError as exc:
        errors.append(str(exc))
    status = "held" if errors else ("unchanged" if candidate == original else "adopted")
    selected = candidate if status == "adopted" else original
    result = {
        "status": status, "adopted": status == "adopted", "selected_text": selected,
        "cleaned": selected, "errors": errors, "bindings": bindings,
        "rule_version": rules["version"] if rules is not None else None,
        "findings": edits, "semantic_truth_checked_by_software": False,
        "editor_approval": "not_granted",
    }
    files = {
        "original.txt": original, "candidate.txt": candidate, "selected.txt": selected,
        "diff.patch": _audit_diff(original, candidate),
        "rules.json": rules_text,
        "protection.json": json.dumps(protection, ensure_ascii=False, indent=2, allow_nan=False),
        "review.json": json.dumps(review, ensure_ascii=False, indent=2, allow_nan=False),
        "gate.json": json.dumps(result, ensure_ascii=False, indent=2),
    }
    # Completion manifest is written last. A partial audit cannot authorize adoption.
    files["manifest.json"] = json.dumps(
        {"version": 1, "status": status,
         "sha256": {name: text_sha256(content) for name, content in files.items()}},
        ensure_ascii=False, indent=2,
    )
    result["audit_dir"] = _write_audit(audit_dir, files)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Conservative draft polish and Korean tone diagnostic."
    )
    parser.add_argument(
        "source",
        nargs="?",
        help="Path to a text/markdown file, or '-' for stdin (default '-').",
        default="-",
    )
    parser.add_argument("--output", "-o", help="Write cleaned text to this path.")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacement of an existing output file",
    )
    parser.add_argument("--json", action="store_true",
                        help="Emit JSON with cleaned text + change log.")
    parser.add_argument(
        "--language",
        choices=("auto", "en", "ko"),
        default="auto",
        help="Language used for deterministic cleanup (default: auto).",
    )
    parser.add_argument(
        "--tone",
        choices=tuple(_TONE_ENDINGS),
        help="Validate Korean sentence endings against a writing tone preset.",
    )
    parser.add_argument("--candidate", help="Host-generated candidate UTF-8 file; never generated here.")
    parser.add_argument("--protection", help="Exact anchors, names, checklist and rule-linked findings JSON.")
    parser.add_argument("--review", help="Independent hash-bound semantic review JSON; missing means hold.")
    parser.add_argument("--audit-dir", help="New exclusive directory beneath an existing nonsymlink parent.")
    parser.add_argument("--rules", default=str(RULES_PATH), help="Pinned rules file (hash checked).")
    args = parser.parse_args()
    if args.candidate and not (args.protection and args.audit_dir):
        parser.error("--candidate requires --protection and --audit-dir")
    if not args.candidate and (args.protection or args.review or args.audit_dir):
        parser.error("--protection, --review and --audit-dir require --candidate")

    if args.source == "-":
        text = sys.stdin.read()
    else:
        try:
            text = _read_exact(args.source) if args.candidate else read_text_limited(args.source)
        except (ValueError, OSError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

    try:
        if args.candidate:
            def packet(path):
                if not path:
                    return None
                try:
                    return json.loads(_read_exact(path))
                except (ValueError, OSError) as exc:
                    return {"input_error": str(exc)}

            result = polish_candidate(
                text, _read_exact(args.candidate), protection=packet(args.protection),
                review=packet(args.review), audit_dir=args.audit_dir, rules_path=args.rules,
            )
        else:
            result = humanize(text, language=args.language, tone=args.tone)
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 1 if result.get("status") == "held" else 0

    if args.output:
        try:
            output_path = write_text_safely(
                args.output,
                result["cleaned"],
                overwrite=args.overwrite,
                extensions={".md", ".markdown", ".txt"},
            )
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
        print(
            f"Wrote {output_path} ({result.get('status', 'deterministic cleanup')})",
            file=sys.stderr,
        )
    else:
        sys.stdout.write(result["cleaned"])

    if result.get("change_count"):
        print(f"\n--- {result['change_count']} replacements ---", file=sys.stderr)
        seen: set[str] = set()
        for change in result["changes"]:
            key = change["label"]
            if key in seen:
                continue
            seen.add(key)
            print(f"  {change['from']!r} -> {change['to']!r}", file=sys.stderr)

    if args.candidate:
        print(f"\nCandidate {result['status']}; audit: {result['audit_dir']}", file=sys.stderr)
        for error in result["errors"]:
            print(f"  {error}", file=sys.stderr)
    return 1 if result.get("status") == "held" else 0


if __name__ == "__main__":
    sys.exit(main())
