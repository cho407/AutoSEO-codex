#!/usr/bin/env python3
"""
Claim extractor + citation-gap detector.

Surfaces *claim-like spans* and reports nearby citation markers. This is a
heuristic, not factual verification. Optional local EVIDENCE packets record
explicit editorial review; no source is fetched or its truth checked by software.

What counts as a claim
======================
- Statistical:  "47% of marketers report …"
- Quantitative: "200 million users", "$3.2 billion in revenue"
- Authority:    "according to a Stanford study"
- Temporal:     "in 2025, …", "by 2030 …"
- Comparative:  "twice as effective", "3x faster"

What counts as a citation marker
================================
- A nearby (`<= 200 chars`) markdown/HTML link: `[Source](https://…)`
- A footnote-style reference: `[^1]` or `[1]`
- An inline attribution to a named source: "Forrester said", "per Gartner"
- A schema.org Citation block (rough detection of nearby `@type`:
  `"Citation"` JSON)

Output JSON::

    {
      "claims": [
        {
          "text": "…",
          "kind": "statistic|quantity|authority|temporal|comparative",
          "position": <char offset>,
          "has_citation": bool,
          "nearby_citation": "…" or None
        },
        …
      ],
      "claim_count": int,
      "uncited_count": int,
      "uncited_ratio": 0..1
    }

The script is advisory. Citation presence and evidence support are independent.
``verify(text)`` and the default CLI threshold retain the legacy citation check.
``verify(text, evidence=packet)`` / ``--evidence FILE`` additionally validate the
local packet documented in skills/autoseo-writing/references/editorial-evidence.md.
Readiness records hash-bound reviewer attestations, never editor approval.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import ipaddress
import json
import re
import sys
import unicodedata
from datetime import date
from decimal import Decimal, DecimalException, localcontext
from urllib.parse import urlsplit

from file_safety import read_stream_limited, read_text_limited

# Claim patterns. Each is (regex, label). Order matters — first match
# wins per substring so a "47% of users" doesn't double-count as both
# statistic and quantity. Trailing-word groups are restricted to
# [a-zA-Z]+ so a greedy match cannot cross a sentence boundary into the
# next claim (e.g. "47% of marketers do X. 60%" must not collapse to a
# single match).
_CLAIM_PATTERNS: tuple[tuple[re.Pattern, str], ...] = (
    (re.compile(r"\b\d+(?:\.\d+)?\s*%\s+of\s+[a-zA-Z]+(?:\s+[a-zA-Z]+){0,4}",
                re.IGNORECASE),
     "statistic"),
    (re.compile(r"\b\d+(?:\.\d+)?\s*%\b"), "statistic"),
    (re.compile(r"\$\s?\d+(?:\.\d+)?\s*(?:million|billion|trillion|k|M|B)\b",
                re.IGNORECASE), "quantity"),
    (re.compile(r"\b\d{1,3}(?:,\d{3})+(?:\.\d+)?\s+\w+", re.IGNORECASE),
     "quantity"),
    (re.compile(r"\b\d+(?:\.\d+)?\s*(?:million|billion|trillion)\b",
                re.IGNORECASE), "quantity"),
    (re.compile(
        r"\baccording\s+to\s+(?:a\s+)?(?:[A-Z][a-z]+\s+){1,4}(?:study|report|survey|analysis|paper)\b"),
     "authority"),
    (re.compile(
        r"\b(?:Forrester|Gartner|McKinsey|Pew|Nielsen|Statista|Deloitte|Edelman|MIT|Stanford|Harvard|Wharton)\s+(?:said|reports?|found|noted)",
        re.IGNORECASE), "authority"),
    (re.compile(r"\bin\s+(?:19|20)\d{2}\b"), "temporal"),
    (re.compile(r"\bby\s+20\d{2}\b"), "temporal"),
    (re.compile(r"\b\d+(?:\.\d+)?\s*(?:x|times)\s+(?:more|less|faster|slower|higher|lower|better|worse)\b",
                re.IGNORECASE), "comparative"),
    (re.compile(r"\b(?:twice|thrice|half)\s+as\s+\w+", re.IGNORECASE),
     "comparative"),
)


# Citation markers we look for in a +/-200 char window around each claim.
# Standalone "see" and "per" are NOT included as triggers because they are
# common English words that produce too many false positives ("see growth",
# "per page"). We require the attribution form ("Source:", "Per Gartner",
# "according to a Stanford study") or an explicit hyperlink / footnote.
_CITATION_PATTERNS: tuple[re.Pattern, ...] = (
    re.compile(r"\[[^\]]+\]\(https?://[^)]+\)"),  # markdown link
    re.compile(r"<a\s+[^>]*href=[\"']https?://[^\"']+[\"']"),  # HTML link
    re.compile(r"\[\^?\d+\]"),  # footnote-style [1] or [^1]
    re.compile(r"@type\s*:\s*[\"']Citation[\"']"),  # schema.org Citation
    re.compile(
        # "Source:", "Via:", "See also:", "Cited in", "Cited by", or
        # "Per/According to" followed by a Proper Noun.
        r"\b(?:source\s*:|via\s*:|see\s+also\s*:|cited\s+(?:in|by)|"
        r"according\s+to|per)\s+[A-Z]",
        re.IGNORECASE,
    ),
)


def _has_citation_near(text: str, position: int, window: int = 200) -> str | None:
    """Return the matched citation text if any citation pattern hits within
    ``window`` chars of ``position``, otherwise None."""
    start = max(0, position - window)
    end = min(len(text), position + window)
    snippet = text[start:end]
    for pattern in _CITATION_PATTERNS:
        m = pattern.search(snippet)
        if m:
            return m.group(0)[:80]
    return None


def extract_claims(text: str) -> list[dict]:
    """Find every claim-like span; mark whether each has a nearby citation."""
    found_spans: list[tuple[int, int, str]] = []
    for pattern, label in _CLAIM_PATTERNS:
        for m in pattern.finditer(text):
            # Skip if an earlier (more specific) pattern already covered
            # this span — prevents 47% double-counting as statistic + quantity.
            if any(s <= m.start() < e or s < m.end() <= e for s, e, _ in found_spans):
                continue
            found_spans.append((m.start(), m.end(), label))

    claims: list[dict] = []
    for start, end, label in sorted(found_spans):
        cite = _has_citation_near(text, start)
        claims.append({
            "text": text[start:end].strip(),
            "kind": label,
            "position": start,
            "has_citation": cite is not None,
            "nearby_citation": cite,
        })
    return claims


_MAX_PACKET_BYTES = 256 * 1024
_CONTEXT_AXES = ("period", "tax_basis", "value_basis")
_CONTEXT_NAMES = {
    "period": {"월": "monthly", "monthly": "monthly", "연": "annual", "annual": "annual"},
    "tax_basis": {
        "세전": "pre-tax", "pre-tax": "pre-tax", "세후": "post-tax", "post-tax": "post-tax",
    },
    "value_basis": {
        "가정": "assumption", "assumption": "assumption", "실제": "actual", "actual": "actual",
    },
}
_UNIT_SCALES = {
    "원": ("KRW", Decimal(1)), "KRW": ("KRW", Decimal(1)),
    "만원": ("KRW", Decimal(10000)), "만 원": ("KRW", Decimal(10000)),
    "억원": ("KRW", Decimal(100000000)), "억 원": ("KRW", Decimal(100000000)),
    "%": ("percent", Decimal(1)), "percent": ("percent", Decimal(1)),
    "%p": ("percentage-point", Decimal(1)),
    "percentage points": ("percentage-point", Decimal(1)),
}
_DECIMAL_PATTERN = re.compile(r"-?(?:0|[1-9][0-9]{0,17})(?:\.[0-9]{1,12})?")
_IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")


def _fields(value: object, required: set[str], label: str, optional: set[str] = frozenset()) -> dict:
    if type(value) is not dict or value.keys() - required - optional or required - value.keys():
        raise ValueError(f"{label}: expected fields {sorted(required)}; optional {sorted(optional)}")
    return value


def _text(value: object, label: str, maximum: int = 10000) -> str:
    if type(value) is not str or not value.strip() or len(value) > maximum:
        raise ValueError(f"{label}: expected nonempty text, at most {maximum} characters")
    return value


def _items(value: object, label: str, maximum: int) -> list:
    if type(value) is not list or len(value) > maximum:
        raise ValueError(f"{label}: expected list with at most {maximum} items")
    return value


def _identifier(value: object, label: str) -> str:
    if type(value) is not str or not _IDENTIFIER.fullmatch(value):
        raise ValueError(f"{label}: expected stable identifier")
    return value


def _date(value: object, label: str) -> date:
    if type(value) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"{label}: expected ISO YYYY-MM-DD date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{label}: invalid date") from exc


def _url(value: object) -> None:
    value = _text(value, "primary_source_url", 2048)
    if re.search(r"[\s\\\x00-\x1f\x7f]", value) or re.search(r"%(?![0-9A-Fa-f]{2})", value):
        raise ValueError("primary_source_url: invalid URL characters")
    try:
        parts = urlsplit(value)
        host = parts.hostname
        port = parts.port
        if parts.scheme not in {"http", "https"} or not host or parts.username is not None:
            raise ValueError
        if port is not None and not 1 <= port <= 65535:
            raise ValueError
        if ":" in host:
            ipaddress.IPv6Address(host)
        else:
            ascii_host = host.encode("idna").decode("ascii").rstrip(".")
            if len(ascii_host) > 253 or any(
                not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", part)
                for part in ascii_host.split(".")
            ):
                raise ValueError
    except (ValueError, UnicodeError) as exc:
        raise ValueError("primary_source_url: expected absolute HTTP(S) URL without credentials") from exc


def _anchor(container: str, value: object, label: str) -> tuple[int, str]:
    value = _fields(value, {"start", "text"}, label)
    start = value["start"]
    snippet = _text(value["text"], f"{label}.text")
    if type(start) is not int or start < 0 or container[start:start + len(snippet)] != snippet:
        raise ValueError(f"{label}: exact text/start anchor does not match")
    previous = container[start - 1:start] if start else ""
    following = container[start + len(snippet):start + len(snippet) + 1]
    if (
        (snippet[0] in "+-0123456789." and previous and previous in "0123456789.,+-")
        or (snippet[-1] in "0123456789" and following and following in "0123456789.,")
        or (snippet.endswith("%") and following == "p")
    ):
        raise ValueError(f"{label}: anchor splits a numeric token")
    return start, snippet


def _decimal(value: object, label: str) -> Decimal:
    if type(value) is not str or not _DECIMAL_PATTERN.fullmatch(value):
        raise ValueError(f"{label}: expected decimal string (18 integer / 12 fractional digits max)")
    return Decimal(value)


def _bounded(value: Decimal) -> Decimal:
    magnitude = value.copy_abs()
    if not value.is_finite() or magnitude > Decimal("1e24") or (
        value and magnitude < Decimal("1e-24")
    ):
        raise ValueError("calculation: intermediate value outside 1e-24..1e24 bounds")
    return value


def _quantity(container: str, value: object, label: str) -> tuple[Decimal, str, tuple[str, ...]]:
    value = _fields(value, {"anchor", "value", "unit", "context"}, label)
    start, snippet = _anchor(container, value["anchor"], f"{label}.anchor")
    unit = _text(value["unit"], f"{label}.unit", 32)
    number = _decimal(value["value"], f"{label}.value")
    match = re.fullmatch(
        r"(-?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?)\s*([^\d\s.,+-].{0,31})",
        snippet,
    )
    following = container[start + len(snippet):start + len(snippet) + 1]
    if (
        not match or match[2] != unit or _decimal(match[1].replace(",", ""), label) != number
        or (following and re.fullmatch(r"[A-Za-z0-9%]", following))
    ):
        raise ValueError(f"{label}: value/unit must match the entire anchored draft/source quantity")
    context = _fields(value["context"], set(_CONTEXT_AXES), f"{label}.context")
    normalized = []
    for axis in _CONTEXT_AXES:
        item = context[axis]
        if item == "not-applicable":
            normalized.append(item)
        else:
            _, wording = _anchor(container, item, f"{label}.context.{axis}")
            wording = wording.casefold()
            normalized.append(_CONTEXT_NAMES[axis].get(wording, wording))
    dimension, scale = _UNIT_SCALES.get(unit, (unit, Decimal(1)))
    with localcontext() as context:
        context.prec = 40
        normalized_number = _bounded(number * scale)
    return normalized_number, dimension, tuple(normalized)


def _arithmetic(
    formula: object, inputs: dict[str, tuple[Decimal, str]],
) -> tuple[Decimal, str | None]:
    """Evaluate bounded base-unit arithmetic; None denotes a dimensionless ratio."""
    formula = _text(formula, "calculation.formula", 256)
    try:
        tree = ast.parse(formula, mode="eval")
    except (SyntaxError, RecursionError) as exc:
        raise ValueError("calculation.formula: invalid arithmetic expression") from exc
    if sum(1 for _ in ast.walk(tree)) > 64:
        raise ValueError("calculation.formula: at most 64 AST nodes")
    if {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)} != inputs.keys():
        raise ValueError("calculation.formula: names must match all declared inputs")

    def visit(node: ast.AST, depth: int = 0) -> tuple[Decimal, str | None, bool]:
        # Only literal-only expressions may acquire an addition operand's unit.
        # A ratio derived from quantities is dimensionless, not an implicit amount.
        if depth > 12:
            raise ValueError("calculation.formula: at most 12 nested nodes")
        if isinstance(node, ast.Expression):
            return visit(node.body, depth + 1)
        if isinstance(node, ast.Name) and node.id in inputs:
            number, dimension = inputs[node.id]
            return number, dimension, False
        if isinstance(node, ast.Constant) and type(node.value) in {int, float}:
            return _decimal(ast.get_source_segment(formula, node), "calculation literal"), None, True
        if isinstance(node, ast.UnaryOp) and type(node.op) in {ast.UAdd, ast.USub}:
            number, dimension, literal = visit(node.operand, depth + 1)
            return (number if isinstance(node.op, ast.UAdd) else -number), dimension, literal
        if isinstance(node, ast.BinOp) and type(node.op) in {ast.Add, ast.Sub, ast.Mult, ast.Div}:
            left, left_unit, left_literal = visit(node.left, depth + 1)
            right, right_unit, right_literal = visit(node.right, depth + 1)
            if isinstance(node.op, (ast.Add, ast.Sub)):
                dimension = left_unit
                if left_unit != right_unit:
                    if left_unit is None and left_literal:
                        dimension = right_unit
                    elif not (right_unit is None and right_literal):
                        raise ValueError("calculation.formula: incompatible addition/subtraction units")
                result = left + right if isinstance(node.op, ast.Add) else left - right
            elif isinstance(node.op, ast.Mult):
                if left_unit is None:
                    dimension = right_unit
                elif right_unit is None:
                    dimension = left_unit
                elif left_unit == "percent" and right_unit != "percentage-point":
                    dimension = right_unit
                elif right_unit == "percent" and left_unit != "percentage-point":
                    dimension = left_unit
                else:
                    raise ValueError("calculation.formula: unsupported unit multiplication")
                result = left * right
            else:
                if right_unit is None:
                    dimension = left_unit
                elif left_unit == right_unit:
                    dimension = None
                elif right_unit == "percent" and left_unit != "percentage-point":
                    dimension = left_unit
                else:
                    raise ValueError("calculation.formula: unsupported unit division")
                result = left / right
            return _bounded(result), dimension, left_literal and right_literal
        raise ValueError("calculation.formula: only decimal literals, inputs and + - * / allowed")

    try:
        with localcontext() as context:
            context.prec = 40
            context.Emax = 24
            context.Emin = -24
            number, dimension, _ = visit(tree)
            return _bounded(number), dimension
    except DecimalException as exc:
        raise ValueError("calculation.formula: invalid or unbounded Decimal arithmetic") from exc


def _calculation(claim_text: str, excerpt: str, value: object) -> str:
    value = _fields(value, {"inputs", "formula", "expected", "result", "rounding", "context_note"},
                    "calculation")
    inputs = value["inputs"]
    if type(inputs) is not dict or not 1 <= len(inputs) <= 16:
        raise ValueError("calculation.inputs: expected 1..16 source-anchored quantities")
    numbers = {}
    for name, quantity in inputs.items():
        if type(name) is not str or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", name):
            raise ValueError("calculation.inputs: invalid variable name")
        number, dimension, _ = _quantity(excerpt, quantity, f"calculation.inputs.{name}")
        # Currency is in base KRW; percentages are fractional rates, not points.
        if dimension == "percent":
            with localcontext() as context:
                context.prec = 40
                number = _bounded(number / 100)
        numbers[name] = number, dimension
    _, result_dimension, _ = _quantity(claim_text, value["result"], "calculation.result")
    expected = _decimal(value["expected"], "calculation.expected")
    if expected != _decimal(value["result"]["value"], "calculation.result.value"):
        raise ValueError("calculation.expected: must equal exact draft result value")
    rounding = _fields(value["rounding"], {"places", "mode"}, "calculation.rounding")
    places = rounding["places"]
    modes = {"half-up": "ROUND_HALF_UP", "half-even": "ROUND_HALF_EVEN", "down": "ROUND_DOWN"}
    if type(places) is not int or not 0 <= places <= 12 or type(rounding["mode"]) is not str or rounding["mode"] not in modes:
        raise ValueError("calculation.rounding: places 0..12; mode half-up, half-even or down")
    _text(value["context_note"], "calculation.context_note")
    computed, dimension = _arithmetic(value["formula"], numbers)
    if dimension != result_dimension and not (dimension is None and result_dimension == "percent"):
        raise ValueError("calculation.result: incompatible formula/result units")
    result_scale = (
        Decimal("0.01") if result_dimension == "percent"
        else _UNIT_SCALES.get(value["result"]["unit"], (result_dimension, Decimal(1)))[1]
    )
    with localcontext() as context:
        context.prec = 40
        displayed = _bounded(computed / result_scale)
        rounded = displayed.quantize(Decimal(1).scaleb(-places), rounding=modes[rounding["mode"]])
    if rounded != expected:
        raise ValueError(f"calculation: rounded result {rounded} does not equal expected {expected}")
    return str(rounded)


def evidence_input_sha256(evidence_input: object) -> str:
    """Hash bounded JSON input, excluding the separate reviewer attestation."""
    count = 0

    def check(value: object, depth: int = 0) -> None:
        nonlocal count
        count += 1
        if count > 8192 or depth > 16:
            raise ValueError("evidence: JSON exceeds 8192 values or 16 nesting levels")
        if type(value) is dict:
            for key, child in value.items():
                if type(key) is not str:
                    raise ValueError("evidence: JSON object keys must be strings")
                check(child, depth + 1)
        elif type(value) is list:
            for child in value:
                check(child, depth + 1)
        elif type(value) not in {str, int, bool, type(None)}:
            raise ValueError("evidence: use JSON primitives; numeric values must be decimal strings")

    check(evidence_input)
    raw = json.dumps(evidence_input, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                     allow_nan=False).encode("utf-8")
    if len(raw) > _MAX_PACKET_BYTES:
        raise ValueError("evidence: input exceeds 256 KiB")
    return hashlib.sha256(raw).hexdigest()


def _claim(value: object, text: str, today: date) -> dict:
    value = _fields(
        value, {"id", "anchor", "primary_source_url", "source_kind", "excerpt", "reference_date",
                "effective_date", "checked_date", "conditions", "status", "quantities"},
        "claim", {"calculation"},
    )
    claim_id = _identifier(value["id"], "claim.id")
    _, claim_text = _anchor(text, value["anchor"], f"{claim_id}.anchor")
    _url(value["primary_source_url"])
    if value["source_kind"] != "primary":
        raise ValueError(f"{claim_id}.source_kind: must identify an original primary source")
    excerpt = _text(value["excerpt"], f"{claim_id}.excerpt")
    reference = _date(value["reference_date"], f"{claim_id}.reference_date")
    checked = _date(value["checked_date"], f"{claim_id}.checked_date")
    if reference > checked or checked > today:
        raise ValueError(f"{claim_id}: require reference_date <= checked_date <= today")
    if value["effective_date"] != "not-applicable":
        _date(value["effective_date"], f"{claim_id}.effective_date")
    _text(value["conditions"], f"{claim_id}.conditions")
    if type(value["status"]) is not str or value["status"] not in {
        "supported", "unsupported", "unknown", "uncertain", "stale",
    }:
        raise ValueError(f"{claim_id}.status: invalid support status")
    for index, pair in enumerate(_items(value["quantities"], f"{claim_id}.quantities", 32)):
        pair = _fields(pair, {"draft", "source"}, f"{claim_id}.quantities[{index}]")
        draft = _quantity(claim_text, pair["draft"], "quantity.draft")
        source = _quantity(excerpt, pair["source"], "quantity.source")
        if draft != source:
            raise ValueError(f"{claim_id}: quantity unit/value/period/tax_basis/value_basis mismatch")
    calculation_result = None
    if "calculation" in value:
        calculation_result = _calculation(claim_text, excerpt, value["calculation"])
    return {"id": claim_id, "status": value["status"], "checked_date": checked,
            "calculation_result": calculation_result}


def _review(value: object, draft_hash: str, evidence_hash: str, claims: list[dict],
            today: date) -> list[str]:
    value = _fields(
        value, {"reviewer", "draft_sha256", "evidence_sha256", "reviewed_on", "valid_until",
                "material_claim_inventory_complete", "inventory_note", "claims"}, "review",
    )
    _text(value["reviewer"], "review.reviewer", 200)
    for name, expected in (("draft_sha256", draft_hash), ("evidence_sha256", evidence_hash)):
        if type(value[name]) is not str or not re.fullmatch(r"[a-f0-9]{64}", value[name]) or value[name] != expected:
            raise ValueError(f"review.{name}: hash mismatch; explicit re-review required")
    reviewed = _date(value["reviewed_on"], "review.reviewed_on")
    expires = _date(value["valid_until"], "review.valid_until")
    if reviewed > today or expires < today or reviewed > expires or any(
        item["checked_date"] > reviewed for item in claims
    ):
        raise ValueError("review: stale/future review or source checked after review")
    if value["material_claim_inventory_complete"] is not True:
        raise ValueError("review: material-claim inventory completeness must be explicitly attested")
    _text(value["inventory_note"], "review.inventory_note")
    rows = _items(value["claims"], "review.claims", 128)
    identifiers = set()
    blockers = []
    checks = {"primary_original_source", "direct_support", "applicability", "context_and_calculations"}
    for row in rows:
        row = _fields(row, {"id", "note"} | checks, "review.claim")
        claim_id = _identifier(row["id"], "review.claim.id")
        if claim_id in identifiers:
            raise ValueError("review.claims: duplicate claim id")
        identifiers.add(claim_id)
        _text(row["note"], "review.claim.note")
        for check in sorted(checks):
            if type(row[check]) is not bool:
                raise ValueError(f"review.{claim_id}.{check}: explicit boolean decision required")
            if not row[check]:
                blockers.append(f"{claim_id}: reviewer did not affirm {check}")
    if identifiers != {item["id"] for item in claims}:
        raise ValueError("review.claims: must review every inventoried claim, no extra ids")
    return blockers


def _evidence_report(text: str, packet: object, today: date) -> dict:
    report = {
        "draft_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "evidence_sha256": None,
        "validation_errors": [], "review_errors": [], "readiness_issues": [], "claims": [],
        "source_truth_checked_by_software": False,
    }
    claims = []
    try:
        packet = _fields(packet, {"evidence"}, "packet", {"review"})
        report["evidence_sha256"] = evidence_input_sha256(packet["evidence"])
        evidence = _fields(packet["evidence"], {"version", "claims"}, "evidence")
        if type(evidence["version"]) is not int or evidence["version"] != 1:
            raise ValueError("evidence.version: expected integer 1")
        identifiers = set()
        for index, value in enumerate(_items(evidence["claims"], "evidence.claims", 128)):
            try:
                claim = _claim(value, text, today)
                if claim["id"] in identifiers:
                    raise ValueError("duplicate claim id")
                identifiers.add(claim["id"])
                claims.append(claim)
                report["claims"].append({key: item for key, item in claim.items() if key != "checked_date"})
                if claim["status"] != "supported":
                    report["readiness_issues"].append(f"{claim['id']}: status {claim['status']}")
            except ValueError as exc:
                report["validation_errors"].append(f"claims[{index}]: {exc}")
    except (ValueError, RecursionError, UnicodeError) as exc:
        report["validation_errors"].append(str(exc))
        return report
    try:
        report["readiness_issues"].extend(_review(
            packet.get("review"), report["draft_sha256"], report["evidence_sha256"], claims, today,
        ))
    except ValueError as exc:
        report["review_errors"].append(str(exc))
    return report


def verify(text: str, evidence: object = None, *, as_of: date | None = None) -> dict:
    claims = extract_claims(text)
    uncited = [c for c in claims if not c["has_citation"]]
    result = {
        "claims": claims,
        "claim_count": len(claims),
        "uncited_count": len(uncited),
        "uncited_ratio": round(len(uncited) / len(claims), 3) if claims else 0.0,
        "citation_check": "heuristic",
        "factual_verification": False,
        "draft_saved_permitted": True,
        "review_complete": False,
        "ready": False,
        "editor_approval": "not_granted",
    }
    if evidence is not None:
        report = _evidence_report(text, evidence, as_of or date.today())
        result["evidence_review"] = report
        result["review_complete"] = not report["validation_errors"] and not report["review_errors"]
        result["ready"] = result["review_complete"] and not report["readiness_issues"]
    return result


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict:
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON field: {key}")
        value[key] = item
    return value


def _invalid_json_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")



def _normalized_question(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split()).rstrip(" ?!。？！")


def _question(value: object, label: str) -> dict:
    value = _fields(value, {"reader_question", "question_key", "key_reviewed", "topic", "scope"}, label)
    for field in ("reader_question", "topic", "scope"):
        _text(value[field], f"{label}.{field}", 2000)
    if type(value["key_reviewed"]) is not bool:
        raise ValueError(f"{label}.key_reviewed: explicit boolean required")
    if value["question_key"] is not None:
        _identifier(value["question_key"], f"{label}.question_key")
    if value["key_reviewed"] and value["question_key"] is None:
        raise ValueError(f"{label}: reviewed key must be supplied")
    if not _normalized_question(value["reader_question"]):
        raise ValueError(f"{label}: empty normalized reader question")
    return value


def advise_question_inventory(
    question: object, inventory: object = None, *, as_of: date | None = None,
) -> dict:
    """Compare authorized supplied posts; never infer semantic keys or fetch URLs."""
    today = as_of or date.today()
    report = {
        "decision": "uncertain", "validation_errors": [], "uncertainty": [],
        "coverage": None, "scope": None, "period": None, "as_of": None,
        "owners": [], "related_links": [], "comparison_complete": False,
        "semantic_comparison_by_software": False, "action": "advisory_only",
    }
    try:
        question = _question(question, "question")
        if inventory is None:
            report["uncertainty"].append("No authorized local inventory supplied; comparison needed.")
            return report
        inventory = _fields(
            inventory, {"authorized", "coverage", "scope", "period", "as_of", "posts"}, "inventory",
        )
        if inventory["authorized"] is not True:
            raise ValueError("inventory.authorized: explicit permission declaration required")
        if type(inventory["coverage"]) is not str or inventory["coverage"] not in {
            "complete", "partial", "unknown",
        }:
            raise ValueError("inventory.coverage: expected complete, partial or unknown")
        _text(inventory["scope"], "inventory.scope", 2000)
        period = _fields(inventory["period"], {"start", "end"}, "inventory.period")
        dates = {}
        for field, raw in (("start", period["start"]), ("end", period["end"]),
                           ("as_of", inventory["as_of"])):
            dates[field] = None if raw is None else _date(raw, f"inventory.{field}")
        if any(item is not None and item > today for item in dates.values()):
            raise ValueError("inventory: future coverage/as-of date")
        if (
            dates["start"] and dates["end"] and dates["start"] > dates["end"]
            or dates["end"] and dates["as_of"] and dates["end"] > dates["as_of"]
        ):
            raise ValueError("inventory: require period.start <= period.end <= as_of")
        for field in ("coverage", "scope", "period", "as_of"):
            report[field] = inventory[field]
        if inventory["coverage"] != "complete":
            report["uncertainty"].append("Inventory coverage is not complete.")
        if inventory["scope"] != question["scope"]:
            report["uncertainty"].append("Question and inventory scopes differ; comparison needed.")
        if any(item is None for item in dates.values()):
            report["uncertainty"].append("Inventory coverage period/as-of is unknown.")
        if not question["key_reviewed"]:
            report["uncertainty"].append("Proposed question key is unreviewed.")
        posts = []
        identifiers = set()
        for index, raw in enumerate(_items(inventory["posts"], "inventory.posts", 256)):
            label = f"posts[{index}]"
            post = _fields(
                raw, {"id", "url", "title", "reader_question", "answer_summary", "topic",
                      "question_key", "key_reviewed", "source_as_of", "update_state"}, label,
            )
            identifier = _identifier(post["id"], f"{label}.id")
            if identifier in identifiers:
                raise ValueError("inventory.posts: duplicate stable post id")
            identifiers.add(identifier)
            _url(post["url"])
            _text(post["title"], f"{label}.title", 2000)
            _text(post["answer_summary"], f"{label}.answer_summary")
            _question({key: post[key] for key in (
                "reader_question", "question_key", "key_reviewed", "topic",
            )} | {"scope": inventory["scope"]}, label)
            if type(post["update_state"]) is not str or post["update_state"] not in {
                "current", "refresh-needed", "unknown",
            }:
                raise ValueError(f"{label}.update_state: expected current, refresh-needed or unknown")
            if post["source_as_of"] is None:
                report["uncertainty"].append(f"{identifier}: source as-of date unavailable.")
            elif _date(post["source_as_of"], f"{label}.source_as_of") > (dates["as_of"] or today):
                raise ValueError(f"{label}: source as-of follows inventory as-of")
            if post["update_state"] == "unknown":
                report["uncertainty"].append(f"{identifier}: refresh status unknown.")
            if not post["key_reviewed"]:
                report["uncertainty"].append(f"{identifier}: question key unreviewed.")
            posts.append(post)
        same = []
        for post in posts:
            exact = _normalized_question(post["reader_question"]) == _normalized_question(
                question["reader_question"],
            )
            reviewed = question["key_reviewed"] and post["key_reviewed"]
            same_key = reviewed and question["question_key"] == post["question_key"]
            if exact or same_key:
                same.append(post)
                if exact and reviewed and not same_key:
                    report["uncertainty"].append(f"{post['id']}: identical question has conflicting keys.")
            elif reviewed and post["topic"] == question["topic"]:
                report["related_links"].append(dict(post))
        report["owners"] = [dict(post) for post in same]
        if len(same) > 1:
            report["uncertainty"].append("Multiple existing question owners; explicit owner review needed.")
        # A known reviewed owner remains useful even when the rest of the inventory is partial.
        if (inventory["scope"] == question["scope"] and len(same) == 1
                and question["key_reviewed"] and same[0]["key_reviewed"]
                and question["question_key"] == same[0]["question_key"]):
            report["decision"] = "refresh"
        elif not same and not report["uncertainty"]:
            report["decision"] = "new"
        report["comparison_complete"] = not report["uncertainty"]
    except (ValueError, RecursionError, UnicodeError) as exc:
        report["decision"] = "uncertain"
        report["validation_errors"].append(str(exc))
        report["owners"] = []
        report["related_links"] = []
    return report


def validate_naver_metrics(record: object, *, as_of: date | None = None) -> dict:
    """Validate supplied observations only; absent/null metrics never become zero."""
    names = ("views", "search_visits", "search_terms")
    report = {
        "valid": False, "validation_errors": [], "metrics": {}, "period": None,
        "source": None, "recorded_on": None,
        "availability": dict.fromkeys(names, "missing"),
        "provenance_verified_by_software": False,
    }
    try:
        record = _fields(record, {"period", "source", "recorded_on", "basis"}, "metrics", set(names))
        if record["basis"] != "observed":
            raise ValueError("metrics.basis: only supplied observed data; no imputation/inference")
        _text(record["source"], "metrics.source", 2000)
        period = _fields(record["period"], {"start", "end"}, "metrics.period")
        start = _date(period["start"], "metrics.period.start")
        end = _date(period["end"], "metrics.period.end")
        recorded = _date(record["recorded_on"], "metrics.recorded_on")
        if not start <= end <= recorded <= (as_of or date.today()):
            raise ValueError("metrics: require period.start <= period.end <= recorded_on <= today")
        supplied = {}
        for name in names:
            if name not in record:
                continue
            item = record[name]
            if item is not None:
                if name == "search_terms":
                    for term in _items(item, "metrics.search_terms", 256):
                        _text(term, "metrics.search_terms.term", 1000)
                    item = list(item)
                elif type(item) is not int or item < 0:
                    raise ValueError(f"metrics.{name}: expected nonnegative integer or null")
            supplied[name] = item
        report.update(
            valid=True, metrics=supplied, period=dict(period), source=record["source"],
            recorded_on=record["recorded_on"],
            availability={
                name: "missing" if name not in supplied else "null" if supplied[name] is None
                else "available" for name in names
            },
        )
    except (ValueError, RecursionError, UnicodeError) as exc:
        report["validation_errors"].append(str(exc))
    return report


def advise_editorial_workflow(
    text: str, workflow: object, *, as_of: date | None = None,
) -> dict:
    """Join supplied local declarations; never collect, persist or grant approval."""
    today = as_of or date.today()
    result = {
        "version": 1, "valid": False, "validation_errors": [], "as_of": today.isoformat(),
        "action": "advisory_only", "editor_approval": "not_granted",
        "draft_sha256": None, "draft_saved_permitted": True,
        "review_complete": False, "evidence_ready": False, "ready": False,
        "review_needed": True, "review_status": "review_needed", "workflow_issues": [],
        "item": None, "question": None, "inventory": None, "evidence_review": None,
        "demand": {kind: [] for kind in (
            "observed_search_term", "reader_question", "autocomplete_suggestion", "trend_hypothesis",
        )},
        "changes": [], "next_review": None, "applicability": None,
        "editor_outcome": {
            "state": "unknown", "binding": "missing", "declaration": None,
            "readback_verified": False, "application_approval_verified": False,
        },
        "observations": {"baseline": None, "current": None},
        "comparison": {"comparable": False, "fields": [], "limitations": [],
                       "effect": "not_assessed", "automatic_action": False},
        "provenance_verified_by_software": False, "seo_success": "not_assessed",
    }
    try:
        # Reuse the existing whole-tree type/depth/value/byte bounds before traversal.
        evidence_input_sha256(workflow)
        _text(text, "draft", 20 * 1024 * 1024)
        result["draft_sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
        workflow = _fields(
            workflow, {"version", "item", "question", "next_review"}, "workflow",
            {"inventory", "evidence", "demand", "changes", "editor_outcome", "observations"},
        )
        if type(workflow["version"]) is not int or workflow["version"] != 1:
            raise ValueError("workflow.version: expected integer 1")
        item = _fields(workflow["item"], {"id", "platform"}, "item", {"url"})
        _identifier(item["id"], "item.id")
        if type(item["platform"]) is not str or item["platform"] not in {
            "website", "naver-blog", "tistory",
        }:
            raise ValueError("item.platform: expected website, naver-blog or tistory")
        if "url" in item:
            _url(item["url"])
        question = _question(workflow["question"], "question")
        result["item"], result["question"] = dict(item), dict(question)
        inventory = advise_question_inventory(question, workflow.get("inventory"), as_of=today)
        result["inventory"] = inventory
        result["validation_errors"].extend(f"inventory: {err}" for err in inventory["validation_errors"])
        if not question["key_reviewed"]:
            result["workflow_issues"].append("Question identity is unreviewed.")

        for raw in _items(workflow.get("demand", []), "demand", 64):
            entry = _fields(raw, {"kind", "text", "source", "date", "scope"}, "demand entry")
            kind = entry["kind"]
            if type(kind) is not str or kind not in result["demand"]:
                raise ValueError("demand.kind: unsupported provenance category")
            for field in ("text", "source", "scope"):
                _text(entry[field], f"demand.{field}", 2000)
            if entry["date"] is not None and _date(entry["date"], "demand.date") > today:
                raise ValueError("demand.date: future declaration")
            result["demand"][kind].append(dict(entry) | {
                "scope_matches_item": entry["scope"] == question["scope"],
            })

        for raw in _items(workflow.get("changes", []), "changes", 32):
            change = _fields(raw, {"kind", "reported_on", "note"}, "change")
            if type(change["kind"]) is not str or change["kind"] not in {
                "source_change", "condition_change", "discovered_error",
            }:
                raise ValueError("change.kind: expected source_change, condition_change or discovered_error")
            if _date(change["reported_on"], "change.reported_on") > today:
                raise ValueError("change.reported_on: future declaration")
            _text(change["note"], "change.note", 2000)
            result["changes"].append(dict(change) | {"status": "unresolved"})
        if result["changes"]:
            result["workflow_issues"].append("Declared unresolved changes require source/context re-review.")

        next_review = _fields(workflow["next_review"], {"date", "reason"}, "next_review")
        due = None if next_review["date"] is None else _date(next_review["date"], "next_review.date")
        if next_review["reason"] is not None:
            _text(next_review["reason"], "next_review.reason", 2000)
        status = (
            "unknown" if due is None else "overdue" if due < today
            else "due" if due == today else "planned"
        )
        result["next_review"] = dict(next_review) | {"status": status, "scheduled": False}
        if status in {"overdue", "due"}:
            result["workflow_issues"].append(f"Caller-chosen next review is {status}.")

        if "editor_outcome" in workflow:
            outcome = _fields(
                workflow["editor_outcome"], {"state", "draft_sha256", "confirmed", "reported_on"},
                "editor_outcome",
            )
            if type(outcome["state"]) is not str or outcome["state"] not in {
                "unknown", "draft_saved", "published", "not_saved",
            }:
                raise ValueError("editor_outcome.state: unsupported reported state")
            sha = outcome["draft_sha256"]
            if sha is not None and (type(sha) is not str or not re.fullmatch(r"[a-f0-9]{64}", sha)):
                raise ValueError("editor_outcome.draft_sha256: expected lowercase SHA256 or null")
            if type(outcome["confirmed"]) is not bool:
                raise ValueError("editor_outcome.confirmed: explicit boolean required")
            if outcome["reported_on"] is not None and _date(
                outcome["reported_on"], "editor_outcome.reported_on",
            ) > today:
                raise ValueError("editor_outcome.reported_on: future declaration")
            bound = (
                sha == result["draft_sha256"] and outcome["confirmed"]
                and outcome["reported_on"] is not None and outcome["state"] != "unknown"
            )
            result["editor_outcome"].update(
                declaration=dict(outcome), binding="exact_draft_declaration" if bound else "unbound",
                state=f"reported_{outcome['state']}" if bound else "unknown",
            )

        observations = _fields(workflow.get("observations", {}), set(), "observations",
                               {"baseline", "current"})
        for name, raw in observations.items():
            observation = _fields(raw, {"item_id", "scope", "valid_until", "record"}, name)
            _identifier(observation["item_id"], f"{name}.item_id")
            _text(observation["scope"], f"{name}.scope", 2000)
            expiry = (
                None if observation["valid_until"] is None
                else _date(observation["valid_until"], f"{name}.valid_until")
            )
            metrics = validate_naver_metrics(observation["record"], as_of=today)
            if metrics["valid"] and expiry and expiry < _date(metrics["recorded_on"], "recorded_on"):
                raise ValueError(f"{name}.valid_until: precedes recorded_on")
            result["validation_errors"].extend(
                f"{name}: {err}" for err in metrics["validation_errors"]
            )
            result["observations"][name] = {
                "item_id": observation["item_id"], "scope": observation["scope"],
                "matches_item": observation["item_id"] == item["id"],
                "matches_scope": observation["scope"] == question["scope"],
                "valid_until": observation["valid_until"],
                "freshness": "unknown" if expiry is None else "expired" if expiry < today
                else "within_declared_window",
                "record": metrics,
            }
        comparison = result["comparison"]
        for name, observation in result["observations"].items():
            if observation is None:
                comparison["limitations"].append(f"{name}: record missing")
                continue
            for check in ("matches_item", "matches_scope"):
                if not observation[check]:
                    comparison["limitations"].append(f"{name}: {check} is false")
            if not observation["record"]["valid"]:
                comparison["limitations"].append(f"{name}: invalid record")
            if observation["freshness"] != "within_declared_window":
                comparison["limitations"].append(f"{name}: freshness {observation['freshness']}")
        baseline, current = (result["observations"][name] for name in ("baseline", "current"))
        if baseline and current and baseline["record"]["valid"] and current["record"]["valid"]:
            available = [
                {key for key, value in observation["record"]["availability"].items() if value == "available"}
                for observation in (baseline, current)
            ]
            if not available[0] or available[0] != available[1]:
                comparison["limitations"].append("Compatible non-null observed field sets are required.")
            periods = [
                tuple(_date(observation["record"]["period"][key], key) for key in ("start", "end"))
                for observation in (baseline, current)
            ]
            if periods[0][1] >= periods[1][0]:
                comparison["limitations"].append("Baseline must precede current with no overlapping dates.")
            if periods[0][1] - periods[0][0] != periods[1][1] - periods[1][0]:
                comparison["limitations"].append("Inclusive period lengths differ.")
            if not comparison["limitations"]:
                comparison.update(comparable=True, fields=sorted(available[0]))

        platform = item["platform"]
        controls = ("robots", "sitemap", "canonical", "301", "JSON-LD", "IndexNow")
        control_status = (
            dict.fromkeys(controls, "requires_confirmed_control") if platform == "website"
            else dict.fromkeys(controls, "not_applicable_as_content_gate") if platform == "naver-blog"
            else {
                "robots": "platform_managed", "sitemap": "platform_managed",
                "canonical": "theme_or_platform_limited", "301": "platform_limited",
                "JSON-LD": "theme_or_platform_limited",
                "IndexNow": "requires_verified_support_and_authority",
            }
        )
        result["applicability"] = {
            "platform": platform, "technical_controls": control_status,
            "mandatory_content_gate": False, "not_applicable_is_pass": False,
            "public_crawl_observations": "relevant_if_supplied_not_collected",
            "editor_review": {
                "website": "site_specific", "naver-blog": "naver_native_editor",
                "tistory": "tistory_native_editor",
            }[platform],
        }
        verification = verify(text, evidence=workflow.get("evidence"), as_of=today)
        result["evidence_review"] = verification.get("evidence_review")
        result["review_complete"] = verification["review_complete"]
        result["evidence_ready"] = verification["ready"]
        if result["evidence_review"]:
            result["validation_errors"].extend(
                f"evidence: {err}" for err in result["evidence_review"]["validation_errors"]
            )
        result["valid"] = not result["validation_errors"]
        result["ready"] = result["valid"] and result["evidence_ready"] and not result["workflow_issues"]
        result["review_needed"] = (
            not result["ready"] or inventory["decision"] == "uncertain"
            or not inventory["comparison_complete"] or due is None
        )
        result["review_status"] = (
            "source_changed" if any(change["kind"] in {"source_change", "condition_change"}
                                    for change in result["changes"])
            else "review_needed" if result["review_needed"] else "ready"
        )
    except (ValueError, RecursionError, UnicodeError) as exc:
        result["validation_errors"].append(str(exc))
    return result


def _local_json(path: str) -> object:
    return json.loads(
        read_text_limited(path, max_bytes=_MAX_PACKET_BYTES),
        object_pairs_hook=_unique_json_object, parse_constant=_invalid_json_constant,
    )

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Heuristic citation gaps + optional local evidence/reviewer validation; no source fetching."
    )
    parser.add_argument("source", nargs="?", default="-",
                        help="File path or '-' for stdin (default '-').")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--evidence", metavar="FILE",
                        help="Local EVIDENCE JSON packet; exit 0 only if its editorial review is ready.")
    advisory = parser.add_mutually_exclusive_group()
    advisory.add_argument("--inventory", metavar="FILE",
                          help="Explicitly authorized local question inventory; requires --question.")
    advisory.add_argument("--naver-metrics", metavar="FILE",
                          help="Validate supplied observed Naver metrics only; no collection.")
    advisory.add_argument("--workflow", metavar="FILE",
                          help="Join local editorial declarations for the supplied draft; advisory JSON only.")
    parser.add_argument("--question", metavar="FILE", help="Reviewed local reader-question JSON.")
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.4,
        help="Exit non-zero if uncited_ratio > threshold (default 0.4).",
    )
    args = parser.parse_args()
    if args.workflow and (args.evidence or args.question):
        parser.error("--workflow includes its own evidence/question; do not combine those options")
    if args.inventory or args.naver_metrics or args.question:
        if args.source != "-" or args.evidence or bool(args.question) != bool(args.inventory):
            parser.error("use --inventory FILE --question FILE or --naver-metrics FILE without a draft/evidence")
        try:
            result = (
                advise_question_inventory(_local_json(args.question), _local_json(args.inventory))
                if args.inventory else validate_naver_metrics(_local_json(args.naver_metrics))
            )
        except (ValueError, OSError, RecursionError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        if result["validation_errors"]:
            return 2
        if args.inventory:
            return 0 if result["decision"] in {"new", "refresh"} else 1
        return 0 if result["valid"] else 1

    try:
        text = (
            read_stream_limited(sys.stdin)
            if args.source == "-"
            else read_text_limited(args.source)
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.workflow:
        try:
            result = advise_editorial_workflow(text, _local_json(args.workflow))
        except (ValueError, OSError, RecursionError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 2 if result["validation_errors"] else 0 if result["ready"] else 1
    packet = None
    if args.evidence:
        try:
            packet = json.loads(
                read_text_limited(args.evidence, max_bytes=_MAX_PACKET_BYTES),
                object_pairs_hook=_unique_json_object,
                parse_constant=_invalid_json_constant,
            )
            if type(packet) is not dict:
                raise ValueError("EVIDENCE packet must be an object")
        except (ValueError, OSError, RecursionError) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2
    result = verify(text, evidence=packet)

    if args.json:
        json.dump(result, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        print(f"Claims:          {result['claim_count']}")
        print(f"Uncited:         {result['uncited_count']}")
        print(f"Uncited ratio:   {result['uncited_ratio']:.2f}")
        print("Citation check:  heuristic; software factual verification: false")
        if args.evidence:
            print(f"Review complete: {result['review_complete']}")
            print(f"Editorial ready: {result['ready']} (editor approval not granted)")
            report = result["evidence_review"]
            print(f"Draft SHA256:    {report['draft_sha256']}")
            print(f"Evidence SHA256: {report['evidence_sha256']}")
            for issue in report["validation_errors"] + report["review_errors"] + report["readiness_issues"]:
                print(f"  {issue}")
        for c in result["claims"]:
            mark = "✓" if c["has_citation"] else "✗"
            print(f"  [{mark} {c['kind']:<11}] {c['text']!r}")

    if args.evidence:
        return 0 if result["ready"] else 1
    return 0 if result["uncited_ratio"] <= args.threshold else 1


if __name__ == "__main__":
    sys.exit(main())
