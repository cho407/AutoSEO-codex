"""Fixed Korean regression tasks, NOT source verification or manuscript evaluation.

Structure checks count the corpus only. Mutation tests execute P0 evidence and P1
inventory APIs. Semantic failures require recorded synthetic reviewer rejection;
no fixture label, lexical finance ban or automatic truth oracle decides support.
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins" / "autoseo" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from content_verify import (  # noqa: E402
    advise_question_inventory,
    evidence_input_sha256,
    verify,
)

AS_OF = date(2026, 10, 22)
CORPUS = json.loads((ROOT / "tests" / "fixtures" / "editorial_evaluation.json").read_text(encoding="utf-8"))
CASES = CORPUS["cases"]
AUTOMATIC = [(case, mutation) for case in CASES for mutation in case["mutations"]
             if "quantity" in mutation or "calculation" in mutation]
SEMANTIC = [(case, mutation) for case in CASES for mutation in case["mutations"]
            if "semantic_review" in mutation]
RETITLED = [(case, mutation) for case in CASES for mutation in case["mutations"]
            if mutation["kind"] == "retitled-same-question"]


def _anchor(text: str, token: str) -> dict:
    return {"start": text.index(token), "text": token}


def _quantity(text: str, token: str, value: str, unit: str, **context: str) -> dict:
    return {
        "anchor": _anchor(text, token), "value": value, "unit": unit,
        "context": {
            axis: _anchor(text, context[axis]) if context.get(axis) else "not-applicable"
            for axis in ("period", "tax_basis", "value_basis")
        },
    }


def _attest(text: str, packet: dict) -> dict:
    """Synthetic execution control only; NEVER attest real excerpts automatically."""
    packet["review"]["draft_sha256"] = hashlib.sha256(text.encode("utf-8")).hexdigest()
    packet["review"]["evidence_sha256"] = evidence_input_sha256(packet["evidence"])
    return packet


def _packet(case: dict, text: str, *, excerpt: str | None = None, reviewed: bool = False) -> dict:
    packet = {"evidence": {"version": 1, "claims": [{
        "id": case["intent_id"], "anchor": _anchor(text, text),
        "primary_source_url": case["source"]["url"], "source_kind": "primary",
        "excerpt": case["source"]["excerpt"] if excerpt is None else excerpt,
        "reference_date": case["source"]["date"], "effective_date": "not-applicable",
        "checked_date": "2026-10-21", "conditions": "합성 평가 전용: " + " ".join(case["conditions_cautions"])
        + (" 명시적 이번 글 정책: " + json.dumps(case["article_policy"], ensure_ascii=False)
           if "article_policy" in case else ""),
        "status": "supported" if reviewed else "unsupported", "quantities": [],
    }]}}
    if reviewed:
        packet["review"] = {
            "reviewer": "Synthetic evaluation reviewer, not a saved identity",
            "draft_sha256": "", "evidence_sha256": "", "reviewed_on": "2026-10-22",
            "valid_until": "2026-10-29", "material_claim_inventory_complete": True,
            "inventory_note": "One anchored synthetic mutation; no real source truth attested.",
            "claims": [{
                "id": case["intent_id"], "primary_original_source": True, "direct_support": True,
                "applicability": True, "context_and_calculations": True,
                "note": "Synthetic positive control only; not real source or manuscript approval.",
            }],
        }
        _attest(text, packet)
    return packet


def _inventory_inputs(case: dict) -> tuple[dict, dict]:
    prior = case["prior_post_relation"]
    question = {
        "reader_question": case["reader_question"], "question_key": case["intent_id"],
        "key_reviewed": True, "topic": case["domain"], "scope": "authorized synthetic evaluation",
    }
    inventory = {
        "authorized": True, "coverage": "complete", "scope": question["scope"],
        "period": {"start": "2026-01-01", "end": "2026-10-21"}, "as_of": "2026-10-21",
        "posts": [{
            "id": "prior-owner", "url": prior["url"], "title": "가상 이전 글 제목",
            "reader_question": prior["reader_question"], "question_key": prior["question_key"],
            "key_reviewed": True, "topic": case["domain"], "answer_summary": prior["answer_summary"],
            "source_as_of": "2026-10-20", "update_state": "refresh-needed",
        }],
    }
    return question, inventory


def test_corpus_structure_is_exactly_twenty_distinct_intents_ten_per_domain() -> None:
    # Structural acceptance only; these counts do not establish answer/source quality.
    assert len(CASES) == 20
    assert len({case["intent_id"] for case in CASES}) == 20
    assert len({case["reader_question"] for case in CASES}) == 20
    assert Counter(case["domain"] for case in CASES) == {"life-finance": 10, "stock-knowledge": 10}
    required = {"intent_id", "domain", "reader_question", "core_answer", "conditions_cautions",
                "source", "added_value", "prior_post_relation", "mutations"}
    for case in CASES:
        assert required <= case.keys()
        assert case["source"]["status"] == "synthetic-unsupported"
        assert case["source"]["url"].startswith("https://example.org/synthetic/")


@pytest.mark.parametrize("case", CASES, ids=lambda case: case["intent_id"])
def test_synthetic_core_answer_remains_unsupported_and_inventory_decision_is_bounded(case: dict) -> None:
    result = verify(case["core_answer"], evidence=_packet(case, case["core_answer"]), as_of=AS_OF)
    assert result["ready"] is False and result["review_complete"] is False
    assert result["evidence_review"]["validation_errors"] == []
    assert f"{case['intent_id']}: status unsupported" in result["evidence_review"]["readiness_issues"]
    assert result["factual_verification"] is False and result["draft_saved_permitted"] is True
    question, inventory = _inventory_inputs(case)
    advisory = advise_question_inventory(question, inventory, as_of=AS_OF)
    if case["prior_post_relation"]["kind"] == "same-reviewed-question":
        assert advisory["decision"] == "refresh" and advisory["owners"][0]["id"] == "prior-owner"
    else:
        assert advisory["decision"] == "new"
        assert [post["url"] for post in advisory["related_links"]] == [case["prior_post_relation"]["url"]]
    assert advisory["scope"] == "authorized synthetic evaluation"


def _numeric_packet(case: dict, mutation: dict, *, control: bool) -> tuple[str, dict]:
    if "quantity" in mutation:
        spec = mutation["quantity"]
        context = {
            side: {axis: spec.get(f"{side}_{axis}", "") for axis in ("period", "tax_basis")}
            for side in ("draft", "source")
        }
        if control:
            text = "합성 대조: " + " ".join(context["source"].values()) + " " + spec["source_token"]
            draft = _quantity(text, spec["source_token"], spec["source_value"], spec["source_unit"],
                              **context["source"])
        else:
            text = mutation["draft"]
            draft = _quantity(text, spec["draft_token"], spec["draft_value"], spec["draft_unit"],
                              **context["draft"])
        packet = _packet(case, text, reviewed=True)
        packet["evidence"]["claims"][0]["quantities"] = [{
            "draft": draft,
            "source": _quantity(case["source"]["excerpt"], spec["source_token"], spec["source_value"],
                                spec["source_unit"], **context["source"]),
        }]
    else:
        spec = mutation["calculation"]
        correct = {"life-combined-cap": "1", "life-effective-rate": "2", "stock-loss-recovery": "25"}
        result_value = correct[case["intent_id"]] if control else spec["result_value"]
        token = result_value + spec["result_unit"]
        text = mutation["draft"].replace(spec["result_token"], token)
        packet = _packet(case, text, reviewed=True)
        packet["evidence"]["claims"][0]["calculation"] = {
            "inputs": {name: _quantity(case["source"]["excerpt"], item["token"], item["value"], item["unit"])
                       for name, item in spec["inputs"].items()},
            "formula": spec["formula"], "expected": result_value,
            "result": _quantity(text, token, result_value, spec["result_unit"]),
            "rounding": {"places": spec["places"], "mode": "half-up"},
            "context_note": spec["context_note"],
        }
    return text, _attest(text, packet)


@pytest.mark.parametrize("case,mutation", AUTOMATIC,
                         ids=[f"{case['intent_id']}:{mutation['kind']}" for case, mutation in AUTOMATIC])
def test_numeric_mutations_execute_bound_unit_context_and_arithmetic_checks(case: dict, mutation: dict) -> None:
    text, packet = _numeric_packet(case, mutation, control=True)
    control = verify(text, evidence=packet, as_of=AS_OF)
    assert control["ready"] is True, control["evidence_review"]
    text, packet = _numeric_packet(case, mutation, control=False)
    rejected = verify(text, evidence=packet, as_of=AS_OF)
    assert rejected["ready"] is False
    errors = " ".join(rejected["evidence_review"]["validation_errors"])
    assert ("rounded result" if "calculation" in mutation else "mismatch") in errors
    # Invalid claims are excluded from P0's reviewed inventory, so a secondary
    # inventory error is expected. The mechanical rejection must not rely on hashes.
    assert "hash mismatch" not in " ".join(rejected["evidence_review"]["review_errors"])


@pytest.mark.parametrize("case,mutation", SEMANTIC,
                         ids=[f"{case['intent_id']}:{mutation['kind']}" for case, mutation in SEMANTIC])
def test_semantic_mutations_require_recorded_reviewer_rejection_not_automatic_understanding(
    case: dict, mutation: dict,
) -> None:
    text = mutation["draft"]
    packet = _packet(case, text, excerpt=mutation.get("source_excerpt"), reviewed=True)
    claim = packet["evidence"]["claims"][0]
    if "source_url" in mutation:
        claim["primary_source_url"] = mutation["source_url"]
    if mutation["kind"].startswith("policy-"):
        assert case["article_policy"]["origin"] == "explicit synthetic per-article user instruction"
        assert mutation["semantic_review"]["check"] == "applicability"
    if mutation["kind"] == "unsupported-claim":
        claim["status"] = "unsupported"
    rejection = mutation["semantic_review"]
    row = packet["review"]["claims"][0]
    row[rejection["check"]] = False
    row["note"] = rejection["note"]
    result = verify(text, evidence=_attest(text, packet), as_of=AS_OF)
    assert result["review_complete"] is True and result["ready"] is False
    assert result["evidence_review"]["validation_errors"] == []
    assert f"{case['intent_id']}: reviewer did not affirm {rejection['check']}" in (
        result["evidence_review"]["readiness_issues"]
    )
    assert result["factual_verification"] is False and result["editor_approval"] == "not_granted"
    if mutation["kind"] == "unrelated-source":
        assert result["claim_count"] == 1 and result["claims"][0]["has_citation"] is True


def test_numeric_deletion_invalidates_old_anchors_and_hash_but_new_semantics_need_review() -> None:
    case = next(case for case in CASES if case["intent_id"] == "life-refund-timing")
    packet = _packet(case, case["core_answer"], reviewed=True)
    text = case["mutations"][0]["draft"]
    result = verify(text, evidence=packet, as_of=AS_OF)
    assert result["ready"] is False
    assert "anchor" in " ".join(result["evidence_review"]["validation_errors"])
    assert "hash mismatch" in " ".join(result["evidence_review"]["review_errors"])
    # Replacing evidence removes that mechanical protection. The parameterized
    # semantic test above records the required negative completeness/context review.


@pytest.mark.parametrize("case,mutation", RETITLED,
                         ids=[case["intent_id"] for case, _ in RETITLED])
def test_retitled_question_mutation_feeds_inventory_and_reuses_prior_owner(case: dict, mutation: dict) -> None:
    question, inventory = _inventory_inputs(case)
    inventory["posts"][0]["title"] = mutation["title"]
    question.update(reader_question=mutation["reader_question"], question_key=mutation["question_key"])
    result = advise_question_inventory(question, inventory, as_of=AS_OF)
    assert result["decision"] == "refresh" and result["owners"][0]["id"] == "prior-owner"
    assert result["related_links"] == []


def test_semantic_boundary_does_not_pretend_to_detect_unreviewed_policy_drift() -> None:
    case = next(case for case in CASES if case["intent_id"] == "stock-loss-recovery")
    mutation = next(item for item in case["mutations"] if item["kind"] == "policy-implicit-drift")
    packet = _packet(case, mutation["draft"])
    result = verify(mutation["draft"], evidence=packet, as_of=AS_OF)
    assert result["ready"] is False and result["review_complete"] is False
    assert result["evidence_review"]["source_truth_checked_by_software"] is False


def test_financial_vocabulary_is_not_a_universal_product_prohibition() -> None:
    case = copy.deepcopy(next(case for case in CASES if case["intent_id"] == "stock-new-shares"))
    del case["article_policy"]
    text = "합성 학습 글: 매수·매도 주문의 용어를 설명합니다."
    packet = _packet(case, text, excerpt=text, reviewed=True)
    result = verify(text, evidence=packet, as_of=AS_OF)
    assert result["ready"] is True and result["factual_verification"] is False
