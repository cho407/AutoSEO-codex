"""Authorized local synthetic inventory and supplied metric boundaries; no collection."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins" / "autoseo" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from content_verify import advise_question_inventory, validate_naver_metrics  # noqa: E402

AS_OF = date(2026, 10, 22)


def _question(**changes: object) -> dict:
    return {
        "reader_question": "전월 실적이 부족한 이유는 무엇인가요?", "question_key": "recognized-spend",
        "key_reviewed": True, "topic": "synthetic-card-terms", "scope": "authorized synthetic posts",
    } | changes


def _inventory() -> dict:
    return {
        "authorized": True, "coverage": "complete", "scope": "authorized synthetic posts",
        "period": {"start": "2026-01-01", "end": "2026-10-21"}, "as_of": "2026-10-21",
        "posts": [{
            "id": "prior-owner", "url": "https://example.org/synthetic/posts/owner",
            "title": "기존 제목", "reader_question": "전월 실적이 부족한 이유는 무엇인가요?",
            "answer_summary": "실적 제외 후 인정액이 기준에 미달하는 이유를 설명합니다.",
            "topic": "synthetic-card-terms", "question_key": "recognized-spend", "key_reviewed": True,
            "source_as_of": "2026-09-01", "update_state": "refresh-needed",
        }],
    }


def _advise(question: object = None, inventory: object = None) -> dict:
    return advise_question_inventory(
        _question() if question is None else question,
        _inventory() if inventory is None else inventory, as_of=AS_OF,
    )


def test_retitled_same_question_reuses_supplied_owner_and_reports_source_age() -> None:
    inventory = _inventory()
    inventory["posts"][0]["title"] = "혜택을 놓치는 뜻밖의 이유"
    result = _advise(inventory=inventory)
    assert result["decision"] == "refresh"
    assert [(post["id"], post["url"], post["source_as_of"], post["update_state"])
            for post in result["owners"]] == [(
                "prior-owner", "https://example.org/synthetic/posts/owner", "2026-09-01", "refresh-needed",
            )]
    assert result["action"] == "advisory_only"


def test_paraphrase_uses_reviewed_key_not_title_or_document_bigrams() -> None:
    result = _advise(_question(reader_question="결제는 많이 했는데 인정 금액이 왜 모자라죠?"))
    assert result["decision"] == "refresh"
    assert result["owners"][0]["id"] == "prior-owner"
    assert result["semantic_comparison_by_software"] is False


def test_normalization_detects_same_question_but_conflicting_reviewed_keys_need_review() -> None:
    result = _advise(_question(reader_question="  전월  실적이 부족한 이유는 무엇인가요？！  "))
    assert result["decision"] == "refresh"
    conflict = _advise(_question(question_key="different-reviewed-key"))
    assert conflict["decision"] == "uncertain"
    assert conflict["owners"][0]["id"] == "prior-owner"
    assert "conflicting keys" in " ".join(conflict["uncertainty"])


def test_distinct_reviewed_question_uses_real_supplied_related_url_with_bounded_scope() -> None:
    inventory = _inventory()
    before = copy.deepcopy(inventory)
    question = _question(reader_question="연회비를 반영한 순혜택은 얼마인가요?", question_key="net-benefit")
    result = _advise(question, inventory)
    assert result["decision"] == "new" and result["comparison_complete"] is True
    assert result["owners"] == []
    assert [post["url"] for post in result["related_links"]] == [inventory["posts"][0]["url"]]
    assert (result["scope"], result["period"], result["as_of"]) == (
        inventory["scope"], inventory["period"], inventory["as_of"],
    )
    assert inventory == before  # Advisory never rewrites/deletes/merges posts.


def test_unrelated_topic_does_not_produce_a_fabricated_link() -> None:
    result = _advise(_question(reader_question="오프라인 내보내기는 어떻게 하나요?",
                              question_key="offline-export", topic="software"))
    assert result["decision"] == "new" and result["related_links"] == []


@pytest.mark.parametrize("change", [
    {"coverage": "partial"}, {"coverage": "unknown"}, {"as_of": None},
    {"period": {"start": None, "end": "2026-10-21"}}, {"scope": "a different permitted subset"},
])
def test_incomplete_scope_or_time_never_establishes_new_question(change: dict) -> None:
    inventory = _inventory() | change
    result = _advise(_question(reader_question="별도 질문인가요?", question_key="distinct"), inventory)
    assert result["decision"] == "uncertain" and result["comparison_complete"] is False
    assert result["uncertainty"] and not result["validation_errors"]


def test_same_reviewed_key_in_another_scope_cannot_select_an_owner_to_refresh() -> None:
    result = _advise(inventory=_inventory() | {"scope": "another permitted subset"})
    assert result["decision"] == "uncertain" and result["comparison_complete"] is False
    assert result["owners"][0]["id"] == "prior-owner"  # Candidate for manual scope review only.
    assert "scopes differ" in " ".join(result["uncertainty"])


def test_missing_inventory_is_uncertain_not_no_duplication() -> None:
    result = advise_question_inventory(_question(), as_of=AS_OF)
    assert result["decision"] == "uncertain" and result["comparison_complete"] is False
    assert "No authorized local inventory" in result["uncertainty"][0]


@pytest.mark.parametrize("target", ["query", "post"])
def test_unreviewed_keys_cannot_establish_distinctness(target: str) -> None:
    question = _question(reader_question="새 질문인가요?", question_key="distinct")
    inventory = _inventory()
    value = question if target == "query" else inventory["posts"][0]
    value.update(question_key=None, key_reviewed=False)
    result = _advise(question, inventory)
    assert result["decision"] == "uncertain"
    assert "unreviewed" in " ".join(result["uncertainty"])


def test_known_owner_is_prioritized_even_with_partial_history() -> None:
    result = _advise(inventory=_inventory() | {"coverage": "partial"})
    assert result["decision"] == "refresh" and result["comparison_complete"] is False
    assert "not complete" in result["uncertainty"][0]


@pytest.mark.parametrize("field,value", [("source_as_of", None), ("update_state", "unknown")])
def test_absent_source_date_or_refresh_status_leaves_distinctness_uncertain(field: str, value: object) -> None:
    inventory = _inventory()
    inventory["posts"][0][field] = value
    result = _advise(_question(reader_question="다른 질문인가요?", question_key="distinct"), inventory)
    assert result["decision"] == "uncertain" and result["uncertainty"]


@pytest.mark.parametrize("field,value", [
    ("url", None), ("url", ""), ("url", "https://user:pass@example.org/post"),
    ("source_as_of", "2026-02-30"), ("source_as_of", "2026-10-22"),
    ("question_key", []), ("key_reviewed", "yes"), ("update_state", "fresh-ish"),
    ("reader_question", "?!"), ("answer_summary", ""),
])
def test_malformed_or_missing_post_sources_never_fabricate_an_owner(field: str, value: object) -> None:
    inventory = _inventory()
    inventory["posts"][0][field] = value
    result = _advise(inventory=inventory)
    assert result["decision"] == "uncertain" and result["validation_errors"]
    assert result["owners"] == [] and result["related_links"] == []


@pytest.mark.parametrize("inventory", [
    {}, [], {"authorized": False},
    _inventory() | {"authorized": False}, _inventory() | {"coverage": []},
    _inventory() | {"period": {"start": "2026-10-22", "end": "2026-01-01"}},
    _inventory() | {"as_of": "2027-01-01"}, _inventory() | {"posts": [None]},
])
def test_malformed_inventory_fails_closed(inventory: object) -> None:
    result = _advise(inventory=inventory)
    assert result["decision"] == "uncertain" and result["validation_errors"]


def test_duplicate_owner_candidates_need_explicit_owner_review_not_merge() -> None:
    inventory = _inventory()
    inventory["posts"].append(inventory["posts"][0] | {
        "id": "second-owner", "url": "https://example.org/synthetic/posts/second",
    })
    result = _advise(inventory=inventory)
    assert result["decision"] == "uncertain"
    assert {post["id"] for post in result["owners"]} == {"prior-owner", "second-owner"}
    assert "Multiple existing question owners" in " ".join(result["uncertainty"])


def _metrics(**values: object) -> dict:
    return {
        "period": {"start": "2026-10-01", "end": "2026-10-20"},
        "source": "Supplied synthetic Naver analytics record; no collection",
        "recorded_on": "2026-10-21", "basis": "observed",
    } | values


def test_metric_zero_null_and_missing_are_distinct_without_imputation() -> None:
    result = validate_naver_metrics(_metrics(views=0, search_visits=None), as_of=AS_OF)
    assert result["valid"] is True
    assert result["metrics"] == {"views": 0, "search_visits": None}
    assert result["availability"] == {
        "views": "available", "search_visits": "null", "search_terms": "missing",
    }
    assert "ctr" not in result["metrics"] and "impressions" not in result["metrics"]
    assert result["provenance_verified_by_software"] is False


def test_supplied_search_terms_are_preserved_without_demand_or_ranking_claims() -> None:
    record = _metrics(views=12, search_visits=0, search_terms=["합성 검색어"])
    result = validate_naver_metrics(record, as_of=AS_OF)
    assert result["valid"] is True
    assert result["metrics"] == {"views": 12, "search_visits": 0, "search_terms": ["합성 검색어"]}
    assert (result["period"], result["source"]) == (record["period"], record["source"])


@pytest.mark.parametrize("values", [
    {"views": -1}, {"views": True}, {"views": 1.5}, {"views": "0"},
    {"search_visits": -1}, {"search_visits": False}, {"search_visits": float("nan")},
    {"search_terms": "term"}, {"search_terms": [None]}, {"search_terms": [""]},
    {"search_terms": [{"term": "합성", "impressions": 3}]},
    {"basis": "imputed", "views": 0}, {"basis": "inferred"},
    {"ctr": 0}, {"impressions": 100}, {"rank": 1}, {"search_demand": 200},
    {"source": ""}, {"recorded_on": "2026-10-19"},
    {"period": {"start": "2026-10-20", "end": "2026-10-01"}},
])
def test_imputed_out_of_scope_or_malformed_metrics_are_rejected(values: dict) -> None:
    result = validate_naver_metrics(_metrics(**values), as_of=AS_OF)
    assert result["valid"] is False and result["validation_errors"]
    assert result["metrics"] == {}  # No partially accepted or synthesized observations.


@pytest.mark.parametrize("record", [None, {}, [], _metrics() | {"recorded_on": "2027-01-01"}])
def test_missing_record_or_invalid_provenance_does_not_claim_metric_success(record: object) -> None:
    result = validate_naver_metrics(record, as_of=AS_OF)
    assert result["valid"] is False and result["validation_errors"]


def _cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "content_verify.py"), *args], cwd=ROOT,
        env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, check=False,
    )


def test_inventory_cli_reports_refresh_uncertainty_and_input_errors(tmp_path: Path) -> None:
    question_path = tmp_path / "question.json"
    inventory_path = tmp_path / "inventory.json"
    question_path.write_text(json.dumps(_question()), encoding="utf-8")
    inventory_path.write_text(json.dumps(_inventory()), encoding="utf-8")
    refreshed = _cli("--question", str(question_path), "--inventory", str(inventory_path), "--json")
    assert refreshed.returncode == 0, refreshed.stderr
    assert json.loads(refreshed.stdout)["decision"] == "refresh"
    question_path.write_text(json.dumps(_question(reader_question="다른 질문?", question_key="distinct")),
                             encoding="utf-8")
    inventory_path = tmp_path / "partial-inventory.json"
    inventory_path.write_text(json.dumps(_inventory() | {"coverage": "partial"}), encoding="utf-8")
    uncertain = _cli("--question", str(question_path), "--inventory", str(inventory_path))
    assert uncertain.returncode == 1 and json.loads(uncertain.stdout)["decision"] == "uncertain"
    inventory_path = tmp_path / "invalid-inventory.json"
    inventory_path.write_text('{"authorized":true,"authorized":true}', encoding="utf-8")
    rejected = _cli("--question", str(question_path), "--inventory", str(inventory_path))
    assert rejected.returncode == 2 and "duplicate JSON field" in rejected.stderr
    assert _cli("--inventory", str(inventory_path)).returncode == 2


def test_metrics_cli_rejects_inference_and_preserves_null(tmp_path: Path) -> None:
    path = tmp_path / "metrics.json"
    path.write_text(json.dumps(_metrics(views=0, search_visits=None)), encoding="utf-8")
    supplied = _cli("--naver-metrics", str(path), "--json")
    assert supplied.returncode == 0, supplied.stderr
    assert json.loads(supplied.stdout)["metrics"] == {"views": 0, "search_visits": None}
    path = tmp_path / "imputed-metrics.json"
    path.write_text(json.dumps(_metrics(views=0, basis="imputed")), encoding="utf-8")
    rejected = _cli("--naver-metrics", str(path))
    assert rejected.returncode == 2 and json.loads(rejected.stdout)["valid"] is False
