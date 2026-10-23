"""SYNTHETIC NONFINANCIAL declarations; no real observations, truth or approval."""

from __future__ import annotations

import builtins
import copy
import hashlib
import json
import os
import socket
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest
from test_editorial_evidence import AS_OF, PROSE, _attest_fixture, _packet

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins" / "autoseo" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import content_verify  # noqa: E402
from content_verify import advise_editorial_workflow  # noqa: E402

SCOPE = "SYNTHETIC offline-export documentation only"


def _workflow(when: date = AS_OF) -> dict:
    return {
        "version": 1,
        "item": {"id": "offline-export", "platform": "naver-blog"},
        "question": {
            "reader_question": "How does the synthetic tool export offline?",
            "question_key": "offline-export", "key_reviewed": True,
            "topic": "synthetic-documentation", "scope": SCOPE,
        },
        "inventory": {
            "authorized": True, "coverage": "complete", "scope": SCOPE,
            "period": {"start": (when - timedelta(days=30)).isoformat(),
                       "end": when.isoformat()},
            "as_of": when.isoformat(), "posts": [],
        },
        "evidence": _packet(when=when),
        "next_review": {"date": (when + timedelta(days=3)).isoformat(),
                        "reason": "Synthetic documentation review chosen by the caller"},
    }


def _post(key: str = "offline-export", identifier: str = "prior-owner") -> dict:
    return {
        "id": identifier, "url": f"https://example.org/synthetic/{identifier}",
        "title": "A retitled synthetic guide", "reader_question": "How can I export without a connection?",
        "question_key": key, "key_reviewed": True, "topic": "synthetic-documentation",
        "answer_summary": "Synthetic prior answer; not real product documentation.",
        "source_as_of": "2026-10-20", "update_state": "refresh-needed",
    }


def _observation(start: str = "2026-10-11", end: str = "2026-10-20", **metrics: object) -> dict:
    return {
        "item_id": "offline-export", "scope": SCOPE, "valid_until": "2026-10-25",
        "record": {
            "period": {"start": start, "end": end}, "recorded_on": "2026-10-21",
            "source": "SYNTHETIC test declaration, NOT real Naver observations",
            "basis": "observed", "views": 0,
        } | metrics,
    }


def _run(packet: object = None, text: str = PROSE) -> dict:
    return advise_editorial_workflow(text, _workflow() if packet is None else packet, as_of=AS_OF)


def test_joined_report_preserves_identity_evidence_and_bounded_observations() -> None:
    packet = _workflow()
    packet["inventory"]["posts"] = [_post("export-format", "format-guide")]
    packet["observations"] = {
        "baseline": _observation("2026-10-01", "2026-10-10", views=12),
        "current": _observation(),
    }
    packet["editor_outcome"] = {
        "state": "draft_saved", "draft_sha256": hashlib.sha256(PROSE.encode()).hexdigest(),
        "confirmed": True, "reported_on": AS_OF.isoformat(),
    }
    result = _run(packet)
    assert result["valid"] and result["ready"] and result["review_complete"]
    assert result["item"] == packet["item"] and result["question"] == packet["question"]
    assert result["draft_sha256"] == packet["evidence"]["review"]["draft_sha256"]
    assert result["evidence_review"]["evidence_sha256"] == packet["evidence"]["review"]["evidence_sha256"]
    assert result["evidence_review"]["source_truth_checked_by_software"] is False
    assert result["inventory"]["decision"] == "new"
    assert result["inventory"]["related_links"] == packet["inventory"]["posts"]
    assert result["inventory"]["semantic_comparison_by_software"] is False
    assert result["comparison"] == {
        "comparable": True, "fields": ["views"], "limitations": [],
        "effect": "not_assessed", "automatic_action": False,
    }
    assert result["editor_outcome"]["state"] == "reported_draft_saved"
    assert result["editor_outcome"]["readback_verified"] is False
    assert result["editor_outcome"]["application_approval_verified"] is False
    assert result["editor_approval"] == "not_granted" and result["action"] == "advisory_only"
    assert result["seo_success"] == "not_assessed"


def test_retitled_same_reviewed_intent_prioritizes_existing_owner() -> None:
    packet = _workflow()
    packet["inventory"]["posts"] = [_post()]
    result = _run(packet)
    assert result["inventory"]["decision"] == "refresh"
    assert result["inventory"]["owners"] == packet["inventory"]["posts"]
    assert result["inventory"]["related_links"] == []


def test_absent_inventory_never_establishes_distinctness() -> None:
    packet = _workflow()
    del packet["inventory"]
    result = _run(packet)
    assert result["inventory"]["decision"] == "uncertain"
    assert result["inventory"]["comparison_complete"] is False
    assert result["review_needed"] and result["review_status"] == "review_needed"
    assert result["ready"]  # Evidence readiness is not proof of inventory coverage.


@pytest.mark.parametrize("mutation", [
    "changed-draft", "changed-evidence", "expired", "negative", "unknown", "stale",
    "missing-evidence", "missing-review", "unreviewed-question",
])
def test_evidence_or_review_gaps_cannot_be_ready(mutation: str) -> None:
    packet, text = _workflow(), PROSE
    if mutation == "changed-draft":
        text += "\nA changed ending."
    elif mutation == "changed-evidence":
        packet["evidence"]["evidence"]["claims"][0]["conditions"] += " Changed."
    elif mutation == "expired":
        packet["evidence"]["review"]["valid_until"] = "2026-10-21"
    elif mutation == "negative":
        packet["evidence"]["review"]["claims"][0]["direct_support"] = False
    elif mutation in {"unknown", "stale"}:
        packet["evidence"]["evidence"]["claims"][0]["status"] = mutation
        _attest_fixture(text, packet["evidence"])
    elif mutation == "missing-evidence":
        del packet["evidence"]
    elif mutation == "missing-review":
        del packet["evidence"]["review"]
    else:
        packet["question"].update(key_reviewed=False, question_key=None)
    result = _run(packet, text)
    assert result["ready"] is False and result["review_needed"] is True
    assert result["draft_saved_permitted"] is True and result["editor_approval"] == "not_granted"
    if mutation in {"negative", "unknown", "stale"}:
        assert result["review_complete"] is True
    elif mutation != "unreviewed-question":
        assert result["review_complete"] is False


@pytest.mark.parametrize("kind", ["source_change", "condition_change", "discovered_error"])
def test_unresolved_change_survives_unchanged_or_renewed_hash_bound_review(kind: str) -> None:
    packet = _workflow()
    packet["changes"] = [{"kind": kind, "reported_on": AS_OF.isoformat(),
                          "note": "SYNTHETIC unresolved documentation change/error"}]
    for renew in (False, True):
        if renew:
            packet["evidence"]["evidence"]["claims"][0]["conditions"] += " Re-reviewed fixture."
            _attest_fixture(PROSE, packet["evidence"])
        result = _run(packet)
        assert result["evidence_ready"] and result["review_complete"]
        assert not result["ready"] and result["changes"][0]["status"] == "unresolved"
        assert result["review_status"] == ("review_needed" if kind == "discovered_error" else "source_changed")


@pytest.mark.parametrize("sha,confirmed,reported,state,bound", [
    (None, True, "2026-10-22", "published", False),
    ("0" * 64, True, "2026-10-22", "published", False),
    ("exact", False, "2026-10-22", "published", False),
    ("exact", True, None, "published", False),
    ("exact", True, "2026-10-22", "unknown", False),
    ("exact", True, "2026-10-22", "published", True),
    ("exact", True, "2026-10-22", "not_saved", True),
])
def test_editor_outcome_is_only_an_exact_draft_declaration(
    sha: str | None, confirmed: bool, reported: str | None, state: str, bound: bool,
) -> None:
    packet = _workflow()
    packet["editor_outcome"] = {
        "state": state, "draft_sha256": hashlib.sha256(PROSE.encode()).hexdigest() if sha == "exact" else sha,
        "confirmed": confirmed, "reported_on": reported,
    }
    result = _run(packet)
    assert result["editor_outcome"]["state"] == (f"reported_{state}" if bound else "unknown")
    assert result["editor_outcome"]["binding"] == ("exact_draft_declaration" if bound else "unbound")
    assert result["editor_outcome"]["declaration"] == packet["editor_outcome"]
    assert result["editor_outcome"]["readback_verified"] is False
    assert result["editor_approval"] == "not_granted"
    assert result["ready"]  # Neither a publication claim nor failed save grants/denies editorial review.


def test_reported_publication_does_not_escalate_missing_evidence_or_changed_draft() -> None:
    packet = _workflow()
    packet["editor_outcome"] = {
        "state": "published", "confirmed": True, "reported_on": AS_OF.isoformat(),
        "draft_sha256": hashlib.sha256(PROSE.encode()).hexdigest(),
    }
    del packet["evidence"]
    result = _run(packet, PROSE + " Changed.")
    assert not result["ready"] and not result["review_complete"]
    assert result["editor_outcome"]["state"] == "unknown"
    assert result["editor_approval"] == "not_granted"


def test_demand_categories_preserve_source_date_and_scope_without_inference() -> None:
    packet = _workflow()
    kinds = ("observed_search_term", "reader_question", "autocomplete_suggestion", "trend_hypothesis")
    packet["demand"] = [
        {"kind": kind, "text": f"SYNTHETIC offline-export {kind}",
         "source": f"SYNTHETIC supplied {kind}; not real observations",
         "date": None if kind == "trend_hypothesis" else "2026-10-20",
         "scope": "another declared scope" if kind == "autocomplete_suggestion" else SCOPE}
        for kind in kinds
    ]
    result = _run(packet)
    assert result["demand"] == {
        entry["kind"]: [entry | {"scope_matches_item": entry["scope"] == SCOPE}]
        for entry in packet["demand"]
    }
    assert result["provenance_verified_by_software"] is False


@pytest.mark.parametrize("when,status,ready,needed", [
    ("2026-10-21", "overdue", False, True), ("2026-10-22", "due", False, True),
    ("2026-12-01", "planned", True, False), (None, "unknown", True, True),
])
def test_next_review_uses_caller_date_and_explicit_unknown_reason(
    when: str | None, status: str, ready: bool, needed: bool,
) -> None:
    packet = _workflow()
    packet["next_review"] = {"date": when, "reason": None}
    result = _run(packet)
    assert result["next_review"] == {"date": when, "reason": None, "status": status, "scheduled": False}
    assert result["ready"] is ready and result["review_needed"] is needed
    assert result["seo_success"] == "not_assessed"


def test_metric_missing_null_zero_and_absent_records_remain_distinct() -> None:
    missing = _run()
    assert missing["observations"] == {"baseline": None, "current": None}
    packet = _workflow()
    packet["observations"] = {"current": _observation(search_visits=None)}
    result = _run(packet)
    record = result["observations"]["current"]["record"]
    assert record["metrics"] == {"views": 0, "search_visits": None}
    assert record["availability"] == {"views": "available", "search_visits": "null", "search_terms": "missing"}
    assert not result["comparison"]["comparable"] and result["comparison"]["fields"] == []


@pytest.mark.parametrize("mutation,limitation", [
    ("item", "matches_item"), ("scope", "matches_scope"), ("expired", "expired"),
    ("unknown-freshness", "unknown"), ("overlap", "overlapping"), ("reverse", "precede"),
    ("length", "lengths"), ("fields", "field sets"), ("null", "field sets"),
    ("no-fields", "field sets"),
])
def test_incomparable_observations_produce_limits_not_changes(mutation: str, limitation: str) -> None:
    packet = _workflow()
    baseline, current = _observation("2026-10-01", "2026-10-10", views=8), _observation()
    if mutation == "item":
        current["item_id"] = "another-item"
    elif mutation == "scope":
        current["scope"] = "another scope"
    elif mutation == "expired":
        current["valid_until"] = "2026-10-21"
    elif mutation == "unknown-freshness":
        current["valid_until"] = None
    elif mutation == "overlap":
        current["record"]["period"] = {"start": "2026-10-10", "end": "2026-10-19"}
    elif mutation == "reverse":
        baseline, current = current, baseline
    elif mutation == "length":
        baseline["record"]["period"]["start"] = "2026-10-02"
    elif mutation == "fields":
        current["record"]["search_visits"] = 0
    elif mutation == "null":
        current["record"]["views"] = None
    else:
        del baseline["record"]["views"]
        del current["record"]["views"]
    packet["observations"] = {"baseline": baseline, "current": current}
    result = _run(packet)
    assert result["valid"] and result["comparison"]["comparable"] is False
    assert limitation in " ".join(result["comparison"]["limitations"])
    assert result["comparison"]["fields"] == [] and result["comparison"]["effect"] == "not_assessed"


@pytest.mark.parametrize("metrics", [
    {"basis": "inferred"}, {"basis": "imputed"}, {"impressions": 10}, {"ctr": 0}, {"rank": 1},
    {"views": True}, {"views": -1}, {"search_terms": [{"term": "offline export", "volume": 10}]},
])
def test_inferred_or_unsupported_metrics_fail_without_partial_observations(metrics: dict) -> None:
    packet = _workflow()
    packet["observations"] = {"current": _observation(**metrics)}
    result = _run(packet)
    assert not result["valid"] and not result["ready"] and result["validation_errors"]
    assert result["observations"]["current"]["record"]["metrics"] == {}
    assert result["comparison"]["effect"] == "not_assessed"


@pytest.mark.parametrize("platform,status,editor", [
    ("website", "requires_confirmed_control", "site_specific"),
    ("naver-blog", "not_applicable_as_content_gate", "naver_native_editor"),
    ("tistory", "platform_managed", "tistory_native_editor"),
])
def test_platform_applicability_never_turns_controls_into_content_gates(
    platform: str, status: str, editor: str,
) -> None:
    packet = _workflow()
    packet["item"]["platform"] = platform
    result = _run(packet)
    applicability = result["applicability"]
    assert applicability["technical_controls"]["robots"] == status
    assert applicability["mandatory_content_gate"] is False
    assert applicability["not_applicable_is_pass"] is False
    assert applicability["editor_review"] == editor
    assert applicability["public_crawl_observations"] == "relevant_if_supplied_not_collected"
    if platform == "tistory":
        assert applicability["technical_controls"]["canonical"] == "theme_or_platform_limited"
        assert applicability["technical_controls"]["IndexNow"] == "requires_verified_support_and_authority"
    assert result["ready"]


@pytest.mark.parametrize("field,value", [
    ("version", True), ("version", 2), ("item", {"id": "a", "platform": []}),
    ("item", {"id": "a", "platform": "naver"}),
    ("item", {"id": "a", "platform": "website", "url": "https://user:pass@example.org"}),
    ("question", {}), ("next_review", {"date": "2026-02-30", "reason": None}),
    ("next_review", {"date": None}), ("next_review", {"date": None, "reason": ""}),
    ("editor_outcome", {"state": "published", "draft_sha256": "bad", "confirmed": True, "reported_on": None}),
    ("editor_outcome", {"state": "published", "draft_sha256": None, "confirmed": 1, "reported_on": None}),
    ("changes", [{"kind": "source_change", "reported_on": "2026-10-23", "note": "future"}]),
    ("changes", [{"kind": "source_change", "reported_on": "2026-10-21", "note": "x", "resolved": True}]),
    ("observations", {"current": None}), ("observations", {"automatic_fetch": True}),
    ("inventory", {"authorized": False}), ("evidence", {}), ("unexpected", "field"),
])
def test_strict_malformed_fields_never_produce_ready_report(field: str, value: object) -> None:
    result = _run(_workflow() | {field: value})
    assert not result["valid"] and not result["ready"] and result["validation_errors"]
    assert result["editor_approval"] == "not_granted" and result["action"] == "advisory_only"


@pytest.mark.parametrize("value", [None, [], True, 1.2, {"x": float("nan")}, {"x": object()}])
def test_non_packet_and_non_json_types_fail_closed(value: object) -> None:
    result = advise_editorial_workflow(PROSE, value, as_of=AS_OF)
    assert not result["valid"] and not result["ready"] and result["validation_errors"]


@pytest.mark.parametrize("mutation", ["bytes", "depth", "values", "demand-count", "changes-count", "demand-volume"])
def test_bounded_input_rejects_oversize_and_extra_demand_claims(mutation: str) -> None:
    packet = _workflow()
    if mutation == "bytes":
        packet["extra"] = "x" * (256 * 1024)
    elif mutation == "depth":
        nested: object = None
        for _ in range(18):
            nested = [nested]
        packet["extra"] = nested
    elif mutation == "values":
        packet["extra"] = [None] * 8192
    elif mutation == "changes-count":
        packet["changes"] = [None] * 33
    else:
        entry = {"kind": "trend_hypothesis", "text": "SYNTHETIC offline export",
                 "source": "synthetic hypothesis", "date": None, "scope": SCOPE}
        packet["demand"] = [entry] * 65 if mutation == "demand-count" else [entry | {"volume": 0}]
    result = _run(packet)
    assert not result["valid"] and not result["ready"] and result["validation_errors"]


def test_function_has_no_io_or_input_mutation(monkeypatch: pytest.MonkeyPatch) -> None:
    packet = _workflow()
    packet["observations"] = {"current": _observation(search_terms=["SYNTHETIC offline export"])}
    before = copy.deepcopy(packet)

    def forbidden(*args: object, **kwargs: object) -> None:
        pytest.fail("Advisory function attempted filesystem/network/process access")

    for owner, names in (
        (builtins, ("open",)), (Path, ("open", "write_text", "mkdir")),
        (os, ("open", "mkdir", "unlink", "rename", "system")),
        (socket, ("socket", "create_connection")), (subprocess, ("Popen",)),
        (content_verify, ("read_text_limited", "read_stream_limited")),
    ):
        for name in names:
            monkeypatch.setattr(owner, name, forbidden)
    result = _run(packet)
    assert packet == before
    assert result["observations"]["current"]["record"]["metrics"] == {
        "views": 0, "search_terms": ["SYNTHETIC offline export"],
    }
    assert result["editor_outcome"]["state"] == "unknown"


def _cli(*args: str, text: str = PROSE) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "content_verify.py"), *args], cwd=ROOT,
        env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"}, input=text,
        capture_output=True, text=True, check=False,
    )


def test_cli_supplied_draft_and_stdin_report_readiness_not_approval(tmp_path: Path) -> None:
    packet = _workflow(date.today())
    workflow, draft = tmp_path / "synthetic-workflow.json", tmp_path / "synthetic-draft.md"
    workflow.write_text(json.dumps(packet), encoding="utf-8")
    draft.write_text(PROSE, encoding="utf-8")
    for args in ((str(draft), "--workflow", str(workflow)), ("--workflow", str(workflow), "--json")):
        completed = _cli(*args)
        assert completed.returncode == 0, completed.stderr
        result = json.loads(completed.stdout)
        assert result["ready"] and result["editor_approval"] == "not_granted"
        assert result["editor_outcome"]["state"] == "unknown"
    del packet["evidence"]
    workflow.write_text(json.dumps(packet), encoding="utf-8")
    incomplete = _cli(str(draft), "--workflow", str(workflow))
    assert incomplete.returncode == 1 and json.loads(incomplete.stdout)["ready"] is False


@pytest.mark.parametrize("raw", [
    '{"version":1,"version":1}', '{"item":{"id":"a","id":"b"}}', '{"x":NaN}',
    '[]', '{', '{"x":"' + "x" * (256 * 1024) + '"}',
])
def test_cli_malformed_duplicate_or_oversized_input_is_error(tmp_path: Path, raw: str) -> None:
    path = tmp_path / "invalid-workflow.json"
    path.write_text(raw, encoding="utf-8")
    completed = _cli("--workflow", str(path))
    assert completed.returncode == 2
    if completed.stdout:
        assert not json.loads(completed.stdout)["ready"]


@pytest.mark.parametrize("extra", ["--evidence", "--question", "--inventory", "--naver-metrics"])
def test_cli_rejects_ambiguous_modes(tmp_path: Path, extra: str) -> None:
    path = tmp_path / "synthetic-workflow.json"
    path.write_text(json.dumps(_workflow(date.today())), encoding="utf-8")
    completed = _cli("--workflow", str(path), extra, str(path))
    assert completed.returncode == 2 and "error:" in completed.stderr
