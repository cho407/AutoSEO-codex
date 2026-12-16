"""Synthetic example.org fixtures only; no real product data or financial advice."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins" / "autoseo" / "scripts"
SKILLS = ROOT / "plugins" / "autoseo" / "skills"
sys.path.insert(0, str(SCRIPTS))

from content_quality import analyse  # noqa: E402
from content_verify import evidence_input_sha256, extract_claims, verify  # noqa: E402

AS_OF = date(2026, 10, 22)
PROSE = "Synthetic fixture: The sample tool supports offline export."
EXCERPT = "Synthetic original documentation: The sample tool supports offline export."


def _anchor(text: str, snippet: str) -> dict:
    return {"start": text.index(snippet), "text": snippet}


def _quantity(text: str, token: str, value: str, unit: str, **context: str) -> dict:
    return {
        "anchor": _anchor(text, token), "value": value, "unit": unit,
        "context": {
            axis: "not-applicable" if context.get(axis, "not-applicable") == "not-applicable"
            else _anchor(text, context[axis])
            for axis in ("period", "tax_basis", "value_basis")
        },
    }


def _attest_fixture(text: str, packet: dict) -> dict:
    """Synthetic test attestation, NOT a way to review real source truth."""
    packet["review"]["draft_sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    packet["review"]["evidence_sha256"] = evidence_input_sha256(packet["evidence"])
    return packet


def _packet(text: str = PROSE, excerpt: str = EXCERPT, when: date = AS_OF) -> dict:
    return _attest_fixture(text, {
        "evidence": {"version": 1, "claims": [{
            "id": "sample-offline-export",
            "anchor": _anchor(text, text),
            "primary_source_url": "https://example.org/synthetic-original-documentation",
            "source_kind": "primary", "excerpt": excerpt,
            "reference_date": (when - timedelta(days=2)).isoformat(),
            "effective_date": "not-applicable",
            "checked_date": (when - timedelta(days=1)).isoformat(),
            "conditions": "Synthetic sample tool only; not real product evidence.",
            "status": "supported", "quantities": [],
        }]},
        "review": {
            "reviewer": "Synthetic fixture reviewer, not a saved identity",
            "draft_sha256": "", "evidence_sha256": "",
            "reviewed_on": when.isoformat(),
            "valid_until": (when + timedelta(days=7)).isoformat(),
            "material_claim_inventory_complete": True,
            "inventory_note": "The fixture has one material claim, including non-regex prose.",
            "claims": [{
                "id": "sample-offline-export", "primary_original_source": True,
                "direct_support": True, "applicability": True, "context_and_calculations": True,
                "note": "The synthetic excerpt directly states the exact fixture claim and scope.",
            }],
        },
    })


def _numeric_packet(
    draft_token: str = "100만원", source_token: str = "100만원",
    draft_value: str = "100", source_value: str = "100",
    draft_unit: str = "만원", source_unit: str = "만원",
    draft_context: tuple[str, str, str] = ("월", "세전", "가정"),
    source_context: tuple[str, str, str] = ("월", "세전", "가정"),
) -> tuple[str, dict]:
    text = f"합성 예시: {' '.join(draft_context)} {draft_token}입니다."
    excerpt = f"합성 원문: {' '.join(source_context)} {source_token}입니다."
    packet = _packet(text, excerpt)
    axes = ("period", "tax_basis", "value_basis")
    packet["evidence"]["claims"][0]["quantities"] = [{
        "draft": _quantity(text, draft_token, draft_value, draft_unit,
                           **dict(zip(axes, draft_context, strict=True))),
        "source": _quantity(excerpt, source_token, source_value, source_unit,
                            **dict(zip(axes, source_context, strict=True))),
    }]
    return text, _attest_fixture(text, packet)


def _calculation_packet(
    operand: str = "2.675", expected: str = "2.68", formula: str = "base", mode: str = "half-up",
    places: int = 2, *, input_unit: str = "원", result_unit: str = "원",
    inputs: dict[str, tuple[str, str]] | None = None,
    source_period: str = "월", result_period: str = "월",
) -> tuple[str, dict]:
    inputs = {"base": (operand, input_unit)} if inputs is None else inputs
    text = f"합성 계산: {result_period} 세전 가정 계산 결과는 {expected}{result_unit}입니다."
    tokens = " 및 ".join(f"{number}{unit}" for number, unit in inputs.values())
    excerpt = f"합성 원문: {source_period} 세전 가정 입력은 {tokens}입니다."
    packet = _packet(text, excerpt)
    context = {"tax_basis": "세전", "value_basis": "가정"}
    packet["evidence"]["claims"][0]["calculation"] = {
        "inputs": {
            name: _quantity(excerpt, f"{number}{unit}", number, unit, period=source_period, **context)
            for name, (number, unit) in inputs.items()
        },
        "formula": formula, "expected": expected,
        "result": _quantity(text, f"{expected}{result_unit}", expected, result_unit,
                            period=result_period, **context),
        "rounding": {"places": places, "mode": mode},
        "context_note": "Synthetic units and period conversion only; applicability requires manual review.",
    }
    return text, _attest_fixture(text, packet)


def _verify(text: str, packet: object) -> dict:
    return verify(text, evidence=packet, as_of=AS_OF)


def _errors(result: dict) -> str:
    report = result["evidence_review"]
    return " | ".join(report["validation_errors"] + report["review_errors"] + report["readiness_issues"])


def test_unrelated_nearby_link_is_citation_presence_not_evidence_support() -> None:
    text = "47% of readers use a tool. [Unrelated recipe](https://example.org/recipe)"
    result = verify(text)
    assert extract_claims(text)[0]["has_citation"] is True
    assert result["claim_count"] == 1 and result["uncited_ratio"] == 0.0
    assert result["citation_check"] == "heuristic"
    assert result["factual_verification"] is False
    assert result["ready"] is False and result["review_complete"] is False
    assert result["draft_saved_permitted"] is True
    packet = _packet(text, "Synthetic recipe: boil water.")
    packet["review"]["claims"][0]["direct_support"] = False
    reviewed = _verify(text, packet)
    assert reviewed["review_complete"] is True and reviewed["ready"] is False
    assert "direct_support" in _errors(reviewed)


def test_complete_packet_records_review_not_software_truth_or_editor_approval() -> None:
    result = _verify(PROSE, _packet())
    assert result["claim_count"] == 0  # Regex cannot establish material-claim completeness.
    assert result["review_complete"] is True and result["ready"] is True
    assert result["factual_verification"] is False
    assert result["evidence_review"]["source_truth_checked_by_software"] is False
    assert result["editor_approval"] == "not_granted"
    assert result["draft_saved_permitted"] is True
    packet = _packet()
    del packet["review"]
    incomplete = _verify(PROSE, packet)
    assert incomplete["ready"] is False and incomplete["review_complete"] is False
    assert incomplete["evidence_review"]["draft_sha256"] == hashlib.sha256(PROSE.encode()).hexdigest()
    assert incomplete["evidence_review"]["evidence_sha256"] == evidence_input_sha256(packet["evidence"])


def test_changed_draft_invalidates_review_even_outside_the_exact_claim() -> None:
    result = _verify(PROSE + "\nAn editorial sentence.", _packet())
    assert result["ready"] is False
    assert "draft_sha256: hash mismatch" in _errors(result)


@pytest.mark.parametrize("field,replacement", [
    ("excerpt", EXCERPT + " Changed source context."),
    ("primary_source_url", "https://example.org/another-original"),
    ("conditions", "Changed reader applicability"),
    ("checked_date", "2026-10-22"),
])
def test_changed_evidence_invalidates_existing_review(field: str, replacement: object) -> None:
    packet = _packet()
    packet["evidence"]["claims"][0][field] = replacement
    result = _verify(PROSE, packet)
    assert result["ready"] is False
    assert "evidence_sha256: hash mismatch" in _errors(result)


def test_canonical_hash_ignores_object_key_order_not_evidence_content() -> None:
    packet = _packet()
    evidence = packet["evidence"]
    reordered = {"claims": [dict(reversed(list(evidence["claims"][0].items())))], "version": 1}
    packet["evidence"] = reordered
    assert _verify(PROSE, packet)["ready"] is True
    assert evidence_input_sha256(reordered) == hashlib.sha256(json.dumps(
        reordered, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")).hexdigest()


@pytest.mark.parametrize("value", [False, None, "true", 1])
def test_material_claim_inventory_requires_explicit_reviewer_attestation(value: object) -> None:
    packet = _packet()
    packet["review"]["material_claim_inventory_complete"] = value
    result = _verify(PROSE, packet)
    assert not result["ready"] and not result["review_complete"]
    assert "inventory completeness" in _errors(result)


def test_missing_completeness_and_omitted_review_row_fail_closed() -> None:
    packet = _packet()
    del packet["review"]["material_claim_inventory_complete"]
    assert _verify(PROSE, packet)["ready"] is False
    packet = _packet()
    packet["review"]["claims"] = []
    result = _verify(PROSE, packet)
    assert not result["ready"] and "every inventoried claim" in _errors(result)


@pytest.mark.parametrize("status", ["unsupported", "unknown", "uncertain", "stale"])
def test_completed_review_with_non_supported_status_is_not_ready(status: str) -> None:
    packet = _packet()
    packet["evidence"]["claims"][0]["status"] = status
    _attest_fixture(PROSE, packet)
    result = _verify(PROSE, packet)
    assert result["review_complete"] is True
    assert result["ready"] is False and f"status {status}" in _errors(result)


@pytest.mark.parametrize("check", [
    "primary_original_source", "direct_support", "applicability", "context_and_calculations",
])
@pytest.mark.parametrize("decision", [False, None, "yes"])
def test_semantic_support_and_applicability_are_explicit_not_inferred(check: str, decision: object) -> None:
    packet = _packet()
    packet["review"]["claims"][0][check] = decision
    result = _verify(PROSE, packet)
    assert not result["ready"]
    assert check in _errors(result)


@pytest.mark.parametrize("field,value", [
    ("id", ""), ("anchor", {"start": True, "text": PROSE}),
    ("anchor", {"start": 0, "text": "A different claim"}),
    ("anchor", {"start": -1, "text": PROSE}),
    ("excerpt", ""), ("excerpt", []), ("conditions", None),
    ("source_kind", "secondary"), ("status", []), ("status", "approved"),
    ("reference_date", "2026-02-30"), ("checked_date", "20261021"),
    ("checked_date", "2026-10-23"), ("reference_date", "2026-10-22"),
    ("effective_date", None), ("effective_date", "not applicable"),
    ("quantities", {}),
])
def test_invalid_claim_records_are_rejected(field: str, value: object) -> None:
    packet = _packet()
    packet["evidence"]["claims"][0][field] = value
    _attest_fixture(PROSE, packet)
    result = _verify(PROSE, packet)
    assert not result["ready"] and not result["review_complete"]
    assert result["evidence_review"]["validation_errors"]


@pytest.mark.parametrize("packet", [{}, [], {"evidence": None}, {"evidence": {"version": True, "claims": []}},
                                   {"evidence": {"version": 1, "claims": [None]}}])
def test_malformed_packet_records_never_grant_readiness(packet: object) -> None:
    result = _verify(PROSE, packet)
    assert not result["ready"]
    assert result["evidence_review"]["validation_errors"]


@pytest.mark.parametrize("url", [
    "file:///etc/hosts", "javascript:alert(1)", "https:///missing-host", "https://user:pass@example.org/a",
    "https://example.org:99999/a", "https://bad_host.example/a", "https://example.org/%XX",
    "https://example.org/space here", "https://[broken/a", "https://example.org\\@other.example/a",
])
def test_primary_source_url_validation_is_structural_only(url: str) -> None:
    packet = _packet()
    packet["evidence"]["claims"][0]["primary_source_url"] = url
    _attest_fixture(PROSE, packet)
    result = _verify(PROSE, packet)
    assert not result["ready"] and "primary_source_url" in _errors(result)


def test_duplicate_ids_and_stale_or_future_review_fail() -> None:
    packet = _packet()
    packet["evidence"]["claims"].append(copy.deepcopy(packet["evidence"]["claims"][0]))
    _attest_fixture(PROSE, packet)
    assert "duplicate claim id" in _errors(_verify(PROSE, packet))
    for field, value in (("valid_until", "2026-10-21"), ("reviewed_on", "2026-10-23"),
                         ("reviewed_on", "2026-10-19")):
        packet = _packet()
        packet["review"][field] = value
        result = _verify(PROSE, packet)
        assert not result["ready"] and "stale/future review" in _errors(result)


def test_exact_claim_anchor_cannot_be_replaced_by_a_nearby_source_or_other_occurrence() -> None:
    text = f"{PROSE}\nA different unsupported statement."
    packet = _packet(text)
    packet["evidence"]["claims"][0]["anchor"] = {"start": 0, "text": "A different unsupported statement."}
    _attest_fixture(text, packet)
    result = _verify(text, packet)
    assert not result["ready"] and "exact text/start anchor" in _errors(result)


@pytest.mark.parametrize("options", [
    {"source_token": "1000000원", "source_value": "1000000", "source_unit": "원"},
    {"draft_token": "1억원", "draft_value": "1", "draft_unit": "억원",
     "source_token": "10000만원", "source_value": "10000"},
])
def test_equivalent_korean_quantity_scales_are_compared_exactly(options: dict) -> None:
    text, packet = _numeric_packet(**options)
    assert _verify(text, packet)["ready"] is True


@pytest.mark.parametrize("options", [
    {"draft_unit": "억원", "draft_token": "100억원"},
    {"source_unit": "원", "source_token": "100원"},
    {"draft_unit": "%p", "draft_token": "100%p", "source_unit": "%", "source_token": "100%"},
    {"draft_context": ("연", "세전", "가정")},
    {"draft_context": ("월", "세후", "가정")},
    {"draft_context": ("월", "세전", "실제")},
])
def test_quantity_unit_period_tax_and_value_basis_mismatches_block_readiness(options: dict) -> None:
    text, packet = _numeric_packet(**options)
    result = _verify(text, packet)
    assert not result["ready"] and "mismatch" in _errors(result)


@pytest.mark.parametrize("mutate", ["value", "unit", "missing-context", "bool", "nan", "infinity", "substring"])
def test_detached_or_malformed_quantity_metadata_cannot_pass(mutate: str) -> None:
    text, packet = _numeric_packet()
    quantity = packet["evidence"]["claims"][0]["quantities"][0]["draft"]
    if mutate == "missing-context":
        del quantity["context"]["tax_basis"]
    elif mutate == "substring":
        quantity["anchor"] = {"start": quantity["anchor"]["start"] + 1, "text": "00만원"}
        quantity["value"] = "0"
    elif mutate == "unit":
        quantity["unit"] = "억원"
    else:
        quantity["value"] = {"value": "10000", "bool": True, "nan": "NaN", "infinity": "Infinity"}[mutate]
    _attest_fixture(text, packet)
    result = _verify(text, packet)
    assert not result["ready"] and result["evidence_review"]["validation_errors"]


def test_high_precision_direct_quantities_do_not_collapse_under_default_decimal_context() -> None:
    text, packet = _numeric_packet(
        draft_token="123456789012345678.123456789012원", draft_value="123456789012345678.123456789012",
        draft_unit="원", source_token="123456789012345678.123456789013원",
        source_value="123456789012345678.123456789013", source_unit="원",
    )
    result = _verify(text, packet)
    assert not result["ready"] and "mismatch" in _errors(result)


@pytest.mark.parametrize("operand,formula,expected,mode,places", [
    ("2.675", "base", "2.68", "half-up", 2),
    ("2.665", "base", "2.66", "half-even", 2),
    ("10", "base / 3", "3.33", "half-up", 2),
    ("10", "(base + 2) * 3 - 1", "35", "down", 0),
    ("2", "-base + 4.25", "2.25", "half-up", 2),
])
def test_bounded_decimal_arithmetic_and_explicit_rounding(
    operand: str, formula: str, expected: str, mode: str, places: int,
) -> None:
    text, packet = _calculation_packet(operand, expected, formula, mode, places)
    result = _verify(text, packet)
    assert result["ready"] is True
    assert result["evidence_review"]["claims"][0]["calculation_result"] == expected


@pytest.mark.parametrize("operand,input_unit", [("1", "만원"), ("1", "%")])
def test_coordinator_calculation_counterexamples_cannot_validate_one_won(
    operand: str, input_unit: str,
) -> None:
    text, packet = _calculation_packet(
        operand, "1", "base", input_unit=input_unit, result_unit="원", places=0,
    )
    result = _verify(text, packet)
    assert result["ready"] is False
    assert result["evidence_review"]["validation_errors"]


@pytest.mark.parametrize("inputs,formula,expected,result_unit", [
    ({"base": ("1", "%")}, "base", "1", "%p"),
    ({"base": ("1", "%p")}, "base", "1", "%"),
    ({"base": ("100", "원"), "rate": ("1", "%")}, "base + rate", "101", "원"),
    ({"base": ("100", "원"), "points": ("1", "%p")}, "base - points", "99", "원"),
    ({"base": ("10", "원")}, "base * base", "100", "원"),
    ({"base": ("10", "원")}, "base / base", "1", "원"),
    ({"base": ("10", "원")}, "base + base / base", "11", "원"),
    ({"base": ("10", "원"), "count": ("2", "readers")}, "base / count", "5", "원"),
    ({"base": ("10", "원"), "points": ("2", "%p")}, "base * points", "20", "원"),
])
def test_incompatible_calculation_units_and_unsupported_algebra_are_not_ready(
    inputs: dict[str, tuple[str, str]], formula: str, expected: str, result_unit: str,
) -> None:
    text, packet = _calculation_packet(
        expected=expected, formula=formula, inputs=inputs, result_unit=result_unit,
    )
    result = _verify(text, packet)
    assert result["ready"] is False
    assert "calculation" in _errors(result)


@pytest.mark.parametrize("inputs,formula,expected,result_unit,places", [
    ({"base": ("10000", "원")}, "base", "1", "만원", 0),
    ({"base": ("1", "만원")}, "base", "10000", "원", 0),
    ({"base": ("100000000", "KRW")}, "base", "1", "억원", 0),
    ({"base": ("1", "만원"), "other": ("5000", "원")}, "base + other", "1.5", "만원", 1),
    ({"base": ("10050", "원")}, "base", "1.01", "만원", 2),
    ({"part": ("1", "만원"), "whole": ("40000", "원")}, "part / whole", "25", "%", 0),
    ({"base": ("10000", "원"), "rate": ("5", "%")}, "base * rate", "500", "원", 0),
    ({"base": ("10000", "원"), "rate": ("5", "%")}, "base * (1 - rate)", "9500", "원", 0),
    ({"base": ("10", "%")}, "base / 2", "5", "%", 0),
    ({"base": ("2", "%p")}, "base * 2", "4", "%p", 0),
    ({"base": ("10", "원")}, "base + (2 * 3)", "16", "원", 0),
])
def test_calculations_normalize_units_rates_and_round_in_result_display_units(
    inputs: dict[str, tuple[str, str]], formula: str, expected: str, result_unit: str, places: int,
) -> None:
    text, packet = _calculation_packet(
        expected=expected, formula=formula, inputs=inputs, result_unit=result_unit, places=places,
    )
    result = _verify(text, packet)
    assert result["ready"] is True, _errors(result)
    assert result["evidence_review"]["claims"][0]["calculation_result"] == expected


@pytest.mark.parametrize("operand,formula,expected,source_period,result_period", [
    ("10000", "base * 12", "120000", "월", "연"),
    ("120000", "base / 12", "10000", "연", "월"),
])
def test_period_conversion_arithmetic_still_requires_manual_context_review(
    operand: str, formula: str, expected: str, source_period: str, result_period: str,
) -> None:
    text, packet = _calculation_packet(
        operand, expected, formula, places=0, source_period=source_period, result_period=result_period,
    )
    assert _verify(text, packet)["ready"] is True
    packet["review"]["claims"][0]["context_and_calculations"] = False
    result = _verify(text, packet)
    assert result["ready"] is False
    assert "context_and_calculations" in _errors(result)


@pytest.mark.parametrize("mutation", [
    "wrong-formula", "wrong-rounding", "wrong-places", "detached-result", "detached-input",
    "missing-context", "negative-tolerance", "bad-type", "too-many-inputs", "unbounded-value",
])
def test_wrong_calculation_rounding_binding_or_context_fails(mutation: str) -> None:
    text, packet = _calculation_packet()
    calculation = packet["evidence"]["claims"][0]["calculation"]
    if mutation == "wrong-formula":
        calculation["formula"] = "base * 10000"
    elif mutation == "wrong-rounding":
        calculation["rounding"]["mode"] = "down"
    elif mutation == "wrong-places":
        calculation["rounding"]["places"] = 0
    elif mutation == "detached-result":
        calculation["expected"] = "100"
        calculation["result"]["value"] = "100"
    elif mutation == "detached-input":
        calculation["inputs"]["base"]["value"] = "10000"
    elif mutation == "missing-context":
        del calculation["result"]["context"]["period"]
    elif mutation == "negative-tolerance":
        calculation["tolerance"] = "-1"
    elif mutation == "bad-type":
        calculation["rounding"]["places"] = True
    elif mutation == "too-many-inputs":
        calculation["inputs"] = {f"v{index}": calculation["inputs"]["base"] for index in range(17)}
    else:
        calculation["inputs"]["base"]["value"] = "1000000000000000000"
    _attest_fixture(text, packet)
    result = _verify(text, packet)
    assert not result["ready"] and result["evidence_review"]["validation_errors"]


@pytest.mark.parametrize("formula", [
    "base ** 2", "abs(base)", "base.__class__", "__import__('os')", "(lambda: base)()",
    "base // 2", "base % 2", "[base][0]", "True", "NaN", "1e1000", "base / 0",
    "base * 100000000000000000", "base * 0.000000000001 * 0.000000000001 * 0.01",
    "base" + " + 1" * 90, "(" * 14 + "base + 1" + ") * 1" * 14,
])
def test_unsafe_or_unbounded_arithmetic_is_rejected_without_execution(formula: str) -> None:
    text, packet = _calculation_packet()
    packet["evidence"]["claims"][0]["calculation"]["formula"] = formula
    _attest_fixture(text, packet)
    result = _verify(text, packet)
    assert not result["ready"] and "calculation" in _errors(result)


def test_evidence_input_is_bounded_and_rejects_non_json_numeric_types() -> None:
    for value in (float("nan"), float("inf"), 1.25, DecimalLike()):
        with pytest.raises(ValueError, match="JSON primitives"):
            evidence_input_sha256({"value": value})
    with pytest.raises(ValueError, match="256 KiB"):
        evidence_input_sha256({"value": "x" * (256 * 1024)})
    with pytest.raises(ValueError, match="nesting"):
        value = []
        for _ in range(18):
            value = [value]
        evidence_input_sha256(value)


class DecimalLike:
    """An arbitrary Python object must not become an accepted numeric input."""


def _cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "content_verify.py"), *args], cwd=ROOT,
        env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True,
        check=False,
    )


def test_cli_evidence_readiness_and_legacy_default_threshold(tmp_path: Path) -> None:
    draft = tmp_path / "synthetic-draft.md"
    evidence = tmp_path / "synthetic-evidence.json"
    draft.write_text(PROSE, encoding="utf-8")
    packet = _packet(when=date.today())
    evidence.write_text(json.dumps(packet), encoding="utf-8")
    passed = _cli(str(draft), "--evidence", str(evidence), "--json")
    assert passed.returncode == 0, passed.stderr
    assert json.loads(passed.stdout)["ready"] is True
    packet["review"]["claims"][0]["applicability"] = False
    evidence.write_text(json.dumps(packet), encoding="utf-8")
    rejected = _cli(str(draft), "--evidence", str(evidence), "--json")
    assert rejected.returncode == 1 and json.loads(rejected.stdout)["ready"] is False
    draft.write_text("47% of readers use this synthetic tool.", encoding="utf-8")
    legacy = _cli(str(draft), "--json")
    assert legacy.returncode == 1 and json.loads(legacy.stdout)["uncited_ratio"] == 1.0
    assert _cli(str(draft), "--threshold", "1").returncode == 0


@pytest.mark.parametrize("raw", [
    "{", "null", '{"evidence": {}, "evidence": {}}',
    '{"evidence": {"version": 1, "claims": [], "value": NaN}}',
])
def test_cli_malformed_evidence_returns_input_error(tmp_path: Path, raw: str) -> None:
    draft = tmp_path / "synthetic-draft.md"
    packet = tmp_path / "synthetic-evidence.json"
    draft.write_text(PROSE, encoding="utf-8")
    packet.write_text(raw, encoding="utf-8")
    result = _cli(str(draft), "--evidence", str(packet), "--json")
    assert result.returncode == 2 and "Error:" in result.stderr


def _doc(path: str) -> str:
    return re.sub(r"\s+", " ", (SKILLS / path).read_text(encoding="utf-8")).casefold()


def test_ordinary_workflow_requires_compact_brief_and_existing_editorial_judgments() -> None:
    paths = ("autoseo-writing/SKILL.md", "autoseo-writing/references/blog-workflow.md")
    for path in paths:
        text = _doc(path)
        assert "before drafting" in text and "compact brief" in text
        for playbook in ("article-outline", "article-draft", "question-reframing", "claim-verification",
                         "topical-coverage-plan", "supporting-page-refresh"):
            assert playbook in text
        for requirement in ("reader question", "core answer", "conditions", "reference", "cautions",
                            "added value", "prior posts", "question owner", "distinct related questions"):
            assert requirement in text
        assert "unreviewed draft" in text and "publication-ready" in text
        assert "editorial-evidence.md" in text


def test_writing_content_and_brief_agree_on_length_density_and_naver_capabilities() -> None:
    writing = _doc("autoseo-writing/SKILL.md")
    workflow = _doc("autoseo-writing/references/blog-workflow.md")
    content = _doc("autoseo-content/SKILL.md")
    brief = _doc("autoseo-content-brief/SKILL.md")
    for text in (writing, workflow, content, brief):
        assert "no fixed density" in text and "no repetition quota" in text
        assert "informational" in text
        assert not re.search(r"1[,.]?500[- ](?:character|body)|1-3%|at least.{0,20}1[,.]?500", text)
    assert "explicit user length" in writing and "explicit user length" in workflow
    assert "naver" in brief and "local inventory" in brief
    assert "not require" in brief
    for unavailable_control in ("sitemap", "canonical", "301", "robots", "json-ld", "indexnow", "meta"):
        assert unavailable_control in brief


def test_result_unit_cannot_borrow_digits_from_the_displayed_number() -> None:
    text, packet = _calculation_packet(operand="10", expected="100")
    calculation = packet["evidence"]["claims"][0]["calculation"]
    calculation["expected"] = calculation["result"]["value"] = "10"
    calculation["result"]["unit"] = "0원"
    _attest_fixture(text, packet)
    result = _verify(text, packet)
    assert not result["ready"] and "entire anchored" in _errors(result)


@pytest.mark.parametrize("draft,claim_text,source,value,unit", [
    ("1100만원", "100만원", "100만원", "100", "만원"),
    ("100%p", "100%", "100%", "100", "%"),
])
def test_claim_anchor_cannot_hide_part_of_a_number_or_percentage_point_unit(
    draft: str, claim_text: str, source: str, value: str, unit: str,
) -> None:
    packet = _packet(draft, source)
    claim = packet["evidence"]["claims"][0]
    claim["anchor"] = _anchor(draft, claim_text)
    claim["quantities"] = [{
        "draft": _quantity(claim_text, claim_text, value, unit),
        "source": _quantity(source, source, value, unit),
    }]
    _attest_fixture(draft, packet)
    result = _verify(draft, packet)
    assert not result["ready"] and "splits a numeric token" in _errors(result)


def test_nonfinancial_quantities_and_explicitly_claim_free_editorial_are_supported() -> None:
    text = "Synthetic fixture: 12 readers per batch."
    excerpt = "Synthetic original: 12 readers per batch."
    packet = _packet(text, excerpt)
    packet["evidence"]["claims"][0]["quantities"] = [{
        "draft": _quantity(text, "12 readers", "12", "readers", period="per batch"),
        "source": _quantity(excerpt, "12 readers", "12", "readers", period="per batch"),
    }]
    _attest_fixture(text, packet)
    assert _verify(text, packet)["ready"] is True
    text = "I prefer this quiet layout."
    packet = _packet(text)
    packet["evidence"]["claims"] = []
    packet["review"]["claims"] = []
    packet["review"]["inventory_note"] = "Only a subjective preference; no material factual assertions."
    _attest_fixture(text, packet)
    assert _verify(text, packet)["ready"] is True
    packet["review"]["material_claim_inventory_complete"] = False
    assert _verify(text, packet)["ready"] is False


@pytest.mark.parametrize("tag_count", [0, 2, 16])
def test_polished_layout_and_hashtag_counts_cannot_clear_unknown_evidence(tag_count: int) -> None:
    # Synthetic review control, not a model assessment of actual blogger quality.
    text = "# 합성 기능 안내\n\n" + PROSE + "\n\n## 확인할 내용\n원문과 적용 범위를 확인합니다.\n"
    text += " ".join(f"#주제{index}" for index in range(tag_count))
    packet = _packet(text, EXCERPT)
    packet["evidence"]["claims"][0]["status"] = "unknown"
    _attest_fixture(text, packet)
    assert analyse(text)["overall_quality"] >= 60  # A good style diagnostic is possible.
    result = _verify(text, packet)
    assert result["review_complete"] is True
    assert result["ready"] is False
    assert "status unknown" in _errors(result)
    assert result["editor_approval"] == "not_granted"
    assert result["draft_saved_permitted"] is True
