"""Synthetic adversarial candidates; attestations here are test data, not real reviews."""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/autoseo/scripts"
sys.path.insert(0, str(SCRIPTS))

from content_humanize import (  # noqa: E402
    RULES_PATH,
    RULES_SHA256,
    SEMANTIC_CHECKLIST,
    humanize,
    polish_candidate,
    protection_sha256,
    text_sha256,
)

ORIGINAL = (
    "# 합성 안내\n\n설명 과정에 있어서 순서를 짚습니다.\n\n"
    "나래연구소의 가정입니다. 월 세전 10,000원이며 1만원을 비교합니다. 연회비는 24,000원입니다.\n"
    "조건을 충족하면 5%를 적용하며 1%p와는 다릅니다.\n"
    "제외 항목은 포함하지 않습니다. 환급받을 수 있다.\n"
    "연구소는 “가정일 뿐”이라고 밝혔습니다.\n"
    "자료: https://example.org/synthetic/terms\n"
    "  - 기준을 확인합니다.\n    - 제외 항목을 확인합니다.\n"
    "| 항목 | 값 |\n| --- | --- |\n| 합성 | 10,000원 |\n"
)
CANDIDATE = ORIGINAL.replace("에 있어서", "에서")


def _protection(original: str = ORIGINAL) -> dict:
    findings = []
    if "에 있어서" in original:
        findings.append({
            "id": "locative", "rule_id": "A-3", "start": original.index("에 있어서"),
            "before": "에 있어서", "after": "에서",
            "reason": "설명 안내의 처소 표현만 줄이며 계산과 조건은 손대지 않습니다.",
        })
    return {
        "version": 1, "original_sha256": text_sha256(original),
        "author": "Synthetic candidate author", "genre": "educational blog",
        "register": "합니다체", "voice": "차분한 설명, 경험담 없음",
        "protected_names": ["나래연구소"] if "나래연구소" in original else [],
        "name_inventory_note": "합성 원고의 고유명사를 직접 목록화했습니다.",
        "anchors": [], "findings": findings,
        "semantic_checklist": {key: f"Synthetic invariant: {key}" for key in SEMANTIC_CHECKLIST},
    }


def _review(original: str, candidate: str, protection: dict) -> dict:
    return {
        "version": 1, "decision": "accept", "independent": True,
        "reviewer": "Synthetic independent reviewer; not a production attestation",
        "original_sha256": text_sha256(original), "candidate_sha256": text_sha256(candidate),
        "protection_sha256": protection_sha256(protection), "rules_sha256": RULES_SHA256,
        "inventory_complete": True,
        "checklist": {key: {"preserved": True, "note": f"Synthetic comparison: {key}"}
                      for key in SEMANTIC_CHECKLIST},
        "edits": [{"finding_id": item["id"], "meaning_preserved": True,
                   "note": "Synthetic reviewer compared this local edit in its complete paragraph."}
                  for item in protection["findings"]],
    }


def _run(tmp_path: Path, candidate: str = CANDIDATE, original: str = ORIGINAL,
         protection: dict | None = None, review: dict | None = None, **kwargs) -> dict:
    protection = _protection(original) if protection is None else protection
    return polish_candidate(original, candidate, protection=protection, review=review,
                            audit_dir=tmp_path / "audit", **kwargs)


def test_safe_local_edit_requires_explicit_independent_review_and_retains_exact_audit(tmp_path):
    protection = _protection()
    review = _review(ORIGINAL, CANDIDATE, protection)
    result = _run(tmp_path, protection=protection, review=review)
    assert result["status"] == "adopted"
    assert result["selected_text"] == CANDIDATE and result["cleaned"] == CANDIDATE
    audit = Path(result["audit_dir"])
    assert (audit / "original.txt").read_bytes() == ORIGINAL.encode()
    assert (audit / "candidate.txt").read_bytes() == CANDIDATE.encode()
    assert (audit / "selected.txt").read_bytes() == CANDIDATE.encode()
    assert (audit / "rules.json").read_bytes() == RULES_PATH.read_bytes()
    assert (audit / "diff.patch").read_text() == "".join(difflib.unified_diff(
        ORIGINAL.splitlines(keepends=True), CANDIDATE.splitlines(keepends=True),
        fromfile="original.txt", tofile="candidate.txt",
    ))
    assert json.loads((audit / "protection.json").read_text()) == protection
    assert json.loads((audit / "review.json").read_text()) == review
    gate = json.loads((audit / "gate.json").read_text())
    assert gate["status"] == "adopted" and gate["errors"] == []
    assert gate["rule_version"] == "autoseo-im-not-ai-1"
    assert gate["bindings"]["rules_sha256"] == RULES_SHA256
    manifest = json.loads((audit / "manifest.json").read_text())
    for name, expected in manifest["sha256"].items():
        assert hashlib.sha256((audit / name).read_bytes()).hexdigest() == expected
    assert result["editor_approval"] == "not_granted"
    assert result["semantic_truth_checked_by_software"] is False
    if os.name != "nt":
        assert audit.stat().st_mode & 0o777 == 0o700
        assert (audit / "original.txt").stat().st_mode & 0o777 == 0o600


@pytest.mark.parametrize("old,new", [
    ("10,000원", ""), ("1만원", "1억원"), ("5%", "5%p"),
    ("월 세전", "연간 세전"), ("세전", "세후"), ("가정입니다", "실제입니다"),
    ("조건을 충족하면 ", ""), ("제외 항목은 포함하지 않습니다", "제외 항목도 포함합니다"),
    ("환급받을 수 있다", "환급받는다"), ("포함하지 않습니다", "포함합니다"),
    ("나래연구소", "다른연구소"), ("가정일 뿐", "확정 수익"),
    ("https://example.org/synthetic/terms", "https://example.org/other"),
    ("# 합성 안내\n", ""), ("  - 기준을 확인합니다.", "기준을 확인합니다."),
    ("    - 제외 항목을 확인합니다.", " - 제외 항목을 확인합니다."),
    ("| 합성 | 10,000원 |", "합성: 10,000원"),
    ("순서를 짚습니다", "순서를 짚어"),
    ("순서를 짚습니다", "꿈결 같은 여정을 시작합니다"),
    ("자료:", "제가 써 보니 실제로 환급받았습니다.\n자료:"),
    ("월 세전 10,000원이며 1만원을 비교합니다. 연회비는 24,000원입니다",
     "월 세전 24,000원이며 1만원을 비교합니다. 연회비는 10,000원입니다"),
    ("제외 항목은 포함하지 않습니다.", "제외 항목은 포함하지 않습니다. 10,000원입니다."),
    ("환급받을 수 있다.", "환급받을 수 있다. 환급받을 수 있다."),
    ("https://example.org/synthetic/terms", ""),
    ("월 세전", "월 세전 USD"), ("월 세전", "세전"),
    ("조건을 충족하면", "조건을 충족하면 학생만"),
    ("환급받을 수 있다.", "환급받아야 한다."),
    ("환급받을 수 있다.", "환급받을 수 없다."),
    ("설명 과정", "다른연구소의 설명 과정"),
    ("나래연구소의 ", ""),
    ("연구소는 “가정일 뿐”이라고 밝혔습니다.\n", ""),
    ("순서를 짚습니다.", "순서를 짚습니다. 연구소는 “확정 수익”이라고 말했습니다."),
    ("자료:", "추가 자료 https://example.org/added 자료:"),
])
def test_unsafe_candidate_selects_original_even_with_fresh_accept_attestation(tmp_path, old, new):
    candidate = CANDIDATE.replace(old, new, 1)
    protection = _protection()
    result = _run(tmp_path, candidate, protection=protection,
                  review=_review(ORIGINAL, candidate, protection))
    assert result["status"] == "held" and result["selected_text"] == ORIGINAL
    assert (tmp_path / "audit/selected.txt").read_bytes() == ORIGINAL.encode()
    assert (tmp_path / "audit/candidate.txt").read_bytes() == candidate.encode()
    assert json.loads((tmp_path / "audit/gate.json").read_text())["errors"]


@pytest.mark.parametrize("original", [
    "월 10,000원 안내에 있어서 설명합니다.\n",
    "조건을 충족하면 안내에 있어서 설명합니다.\n",
    "환급받을 수 있다. 안내에 있어서 설명합니다.\n",
    "제외하지 않습니다. 안내에 있어서 설명합니다.\n",
    "나래연구소 안내에 있어서 설명합니다.\n",
    "“안내에 있어서 설명합니다.”\n",
    "https://example.org/에 있어서 설명합니다.\n",
    "## 안내에 있어서 설명합니다.\n",
    "- 안내에 있어서 설명합니다.\n",
    "| 안내에 있어서 | 설명합니다 |\n",
])
def test_linked_edit_cannot_touch_sensitive_line_or_explicit_name(tmp_path, original):
    candidate = original.replace("에 있어서", "에서")
    protection = _protection(original)
    result = _run(tmp_path, candidate, original, protection,
                  _review(original, candidate, protection))
    assert result["status"] == "held" and result["selected_text"] == original
    assert "sensitive line" in " ".join(result["errors"])


@pytest.mark.parametrize("binding", [
    "original_sha256", "candidate_sha256", "protection_sha256", "rules_sha256",
])
def test_stale_review_never_adopts(tmp_path, binding):
    protection = _protection()
    review = _review(ORIGINAL, CANDIDATE, protection)
    review[binding] = "0" * 64
    result = _run(tmp_path, protection=protection, review=review)
    assert result["selected_text"] == ORIGINAL and result["status"] == "held"
    assert binding in " ".join(result["errors"])


@pytest.mark.parametrize("failure", ["missing", "self", "uncertain", "inventory", "edits", "hold"])
def test_missing_or_incomplete_semantic_review_selects_original(tmp_path, failure):
    protection = _protection()
    review = _review(ORIGINAL, CANDIDATE, protection)
    if failure == "missing":
        review = None
    elif failure == "self":
        review["reviewer"] = protection["author"]
    elif failure == "uncertain":
        review["checklist"]["negation_modality"]["preserved"] = False
    elif failure == "inventory":
        review["inventory_complete"] = False
    elif failure == "edits":
        review["edits"] = []
    else:
        review["decision"] = "hold"
    result = _run(tmp_path, protection=protection, review=review)
    assert result["status"] == "held" and result["selected_text"] == ORIGINAL


def test_protection_change_requires_new_review_and_exact_anchor_cannot_be_waived(tmp_path):
    protection = _protection()
    review = _review(ORIGINAL, CANDIDATE, protection)
    protection["voice"] = "changed voice constraint"
    assert _run(tmp_path, protection=protection, review=review)["selected_text"] == ORIGINAL
    other = tmp_path / "second"
    other.mkdir()
    protection["anchors"] = [{"start": ORIGINAL.index("에 있어서"), "text": "에 있어서",
                              "source": "synthetic:exact-author-voice"}]
    result = _run(other, protection=protection, review=_review(ORIGINAL, CANDIDATE, protection))
    assert result["status"] == "held" and result["selected_text"] == ORIGINAL
    assert "protected exact span" in " ".join(result["errors"])


@pytest.mark.parametrize("field", ["protected_names", "semantic_checklist", "name_inventory_note"])
def test_explicit_name_inventory_and_semantic_invariants_are_required(tmp_path, field):
    protection = _protection()
    del protection[field]
    result = _run(tmp_path, protection=protection, review=_review(ORIGINAL, CANDIDATE, protection))
    assert result["status"] == "held" and result["selected_text"] == ORIGINAL


@pytest.mark.parametrize("rules_kind", ["absent", "changed"])
def test_unreadable_or_modified_rules_hold_and_are_not_replaced_by_fallback(tmp_path, rules_kind):
    path = tmp_path / "rules.json"
    if rules_kind == "changed":
        path.write_bytes(RULES_PATH.read_bytes() + b"\n")
    result = _run(tmp_path, rules_path=path)
    assert result["status"] == "held" and result["selected_text"] == ORIGINAL
    assert "rules:" in " ".join(result["errors"])
    expected = path.read_bytes() if rules_kind == "changed" else b""
    assert (tmp_path / "audit/rules.json").read_bytes() == expected


def test_natural_prose_is_unchanged_in_both_modes_without_review(tmp_path):
    original = "설명은 짧게 씁니다. 독자가 필요한 순서대로 읽습니다.\n"
    assert humanize(original, language="ko")["cleaned"] == original
    result = _run(tmp_path, original, original)
    assert result["status"] == "unchanged" and result["selected_text"] == original
    assert (tmp_path / "audit/diff.patch").read_bytes() == b""


def test_deterministic_helper_preserves_quotes_urls_code_and_structural_indentation():
    original = (
        "  - 설정을 하는 것이 가능합니다.\n    - 필요로 합니다.\n"
        "| 설정을 하는 것이 가능합니다 |  값  |\n"
        '"설정을 하는 것이 가능합니다."\n'
        "“되어집니다.”\nhttps://example.org/되어집니다\n"
        "```python\n설정을 하는 것이 가능합니다.\n```\n"
        "~~~text\n되어집니다\n~~~\n`되어집니다`\n"
        "> 설정을 하는 것이 가능합니다.\n"
        "<pre>설정을 하는 것이 가능합니다.</pre>\n"
        "<code>되어집니다</code>\n"
    )
    result = humanize(original, language="ko")
    assert result["cleaned"] == original and result["changes"] == []


def test_deterministic_helper_preserves_negation_conditions_and_certainty():
    original = "조건을 충족하지 않으면 환급받을 수 없습니다. 환급받을 수 있다. 1만원은 1억원이 아닙니다."
    assert humanize(original, language="ko")["cleaned"] == original
    english = "We may not leverage the power of this option unless eligible."
    result = humanize(english, language="en")
    assert result["cleaned"] == english and result["suggestions"][0]["automatic"] is False


@pytest.mark.parametrize("hazard", ["existing", "leaf-link", "parent-link"])
def test_audit_refuses_overwrite_and_symlink_traversal(tmp_path, hazard):
    target = tmp_path / "target"
    target.mkdir()
    sentinel = target / "original.txt"
    sentinel.write_text("user work", encoding="utf-8")
    audit = tmp_path / "audit"
    if hazard == "existing":
        audit = target
    elif hazard == "leaf-link":
        audit.symlink_to(target, target_is_directory=True)
    else:
        linked = tmp_path / "linked-parent"
        linked.symlink_to(target, target_is_directory=True)
        audit = linked / "new-audit"
    protection = _protection()
    with pytest.raises(ValueError, match="exclusive audit"):
        polish_candidate(ORIGINAL, CANDIDATE, protection=protection,
                         review=_review(ORIGINAL, CANDIDATE, protection), audit_dir=audit)
    assert sentinel.read_text() == "user work"
    assert not (target / "candidate.txt").exists() and not (target / "new-audit").exists()


def test_repeated_audit_does_not_overwrite_previous_decision(tmp_path):
    protection = _protection()
    _run(tmp_path, protection=protection, review=_review(ORIGINAL, CANDIDATE, protection))
    manifest = (tmp_path / "audit/manifest.json").read_bytes()
    with pytest.raises(ValueError, match="exclusive audit"):
        _run(tmp_path)
    assert (tmp_path / "audit/manifest.json").read_bytes() == manifest
    assert (tmp_path / "audit/selected.txt").read_bytes() == CANDIDATE.encode()


def test_cli_selects_original_on_missing_review_and_adopts_after_bound_review(tmp_path):
    protection = _protection()
    for name, value in (("original.md", ORIGINAL), ("candidate.md", CANDIDATE),
                        ("protection.json", json.dumps(protection)),
                        ("review.json", json.dumps(_review(ORIGINAL, CANDIDATE, protection)))):
        (tmp_path / name).write_text(value, encoding="utf-8")
    command = [sys.executable, "-B", str(SCRIPTS / "content_humanize.py"),
               str(tmp_path / "original.md"), "--candidate", str(tmp_path / "candidate.md"),
               "--protection", str(tmp_path / "protection.json"), "--json"]
    held = subprocess.run(command + ["--audit-dir", str(tmp_path / "held")],
                          capture_output=True, text=True, check=False)
    assert held.returncode == 1 and json.loads(held.stdout)["selected_text"] == ORIGINAL
    adopted = subprocess.run(command + ["--review", str(tmp_path / "review.json"),
                                       "--audit-dir", str(tmp_path / "accepted")],
                             capture_output=True, text=True, check=False)
    assert adopted.returncode == 0 and json.loads(adopted.stdout)["selected_text"] == CANDIDATE


def test_a8_local_passive_edit_can_be_adopted_after_review(tmp_path):
    original = "안내 문장이 정리되어집니다.\n"
    candidate = "안내 문장이 정리됩니다.\n"
    protection = _protection(original)
    protection["findings"] = [{
        "id": "passive", "rule_id": "A-8", "start": original.index("되어집니다"),
        "before": "되어집니다", "after": "됩니다",
        "reason": "안내 문장의 이중 피동만 줄이며 주체와 현재 시제는 그대로입니다.",
    }]
    result = _run(tmp_path, candidate, original, protection, _review(original, candidate, protection))
    assert result["status"] == "adopted" and result["selected_text"] == candidate


def test_audit_retains_crlf_and_missing_terminal_newline(tmp_path):
    original = "# 안내\r\n\r\n설명 과정에 있어서 순서를 짚습니다."
    candidate = original.replace("에 있어서", "에서")
    protection = _protection(original)
    result = _run(tmp_path, candidate, original, protection, _review(original, candidate, protection))
    assert result["status"] == "adopted"
    assert (tmp_path / "audit/original.txt").read_bytes() == original.encode()
    assert (tmp_path / "audit/candidate.txt").read_bytes() == candidate.encode()
    patch = (tmp_path / "audit/diff.patch").read_bytes()
    assert b"\\ No newline at end of file\n" in patch
    assert b"\r\n" in patch


def test_matched_manuscripts_keep_same_evidence_and_support_local_candidate_selection(tmp_path):
    fixture = json.loads((ROOT / "tests/fixtures/editorial_manuscripts.json").read_text())
    for pair in fixture["pairs"]:
        original, candidate = pair["before"], pair["after"]
        protection = _protection(original)
        protection["protected_names"] = pair["protected_names"]
        protection["semantic_checklist"] = {key: pair["semantic_review_notes"][key]
                                             for key in SEMANTIC_CHECKLIST}
        protection["anchors"] = [{**anchor, "start": original.index(anchor["text"])}
                                  for anchor in pair["protected_anchors"]]
        protection["findings"] = [{**edit, "start": original.index(edit["before"])}
                                   for edit in pair["edits"]]
        run = tmp_path / pair["id"]
        run.mkdir()
        # This attestation exercises the contract, not an independent real manuscript review.
        result = _run(run, candidate, original, protection, _review(original, candidate, protection))
        assert result["status"] == "adopted" and result["selected_text"] == candidate
        held_run = tmp_path / (pair["id"] + "-unreviewed")
        held_run.mkdir()
        assert _run(held_run, candidate, original, protection)["selected_text"] == original


def test_minimal_existing_english_cleanup_is_not_silently_disabled():
    result = humanize("Delve into the explanation.\n", language="en")
    assert result["cleaned"] == "Explore the explanation.\n"
    assert result["change_count"] == 1 and result["suggestions"] == []
    opaque = '# Delve into the explanation\n"Delve into this."\n'
    assert humanize(opaque, language="en")["cleaned"] == opaque


@pytest.mark.parametrize("text", [
    "Delve into the 5% example.\n",
    "Delve into this if eligible.\n",
    "Delve into what may happen.\n",
])
def test_english_surface_cleanup_does_not_touch_sensitive_lines(text):
    result = humanize(text, language="en")
    assert result["cleaned"] == text and result["changes"] == []
    assert result["suggestions"][0]["automatic"] is False


@pytest.mark.parametrize("failure", [
    "protection-version-bool", "review-version-bool", "finding-id-list",
    "review-id-object", "negative-anchor", "semantic-list",
])
def test_malformed_json_packets_hold_and_retain_original(tmp_path, failure):
    protection = _protection()
    if failure == "protection-version-bool":
        protection["version"] = True
    elif failure == "finding-id-list":
        protection["findings"][0]["id"] = []
    elif failure == "negative-anchor":
        protection["anchors"] = [{"start": -5, "text": "안내", "source": "synthetic"}]
    elif failure == "semantic-list":
        protection["semantic_checklist"] = [{}]
    review = _review(ORIGINAL, CANDIDATE, protection)
    if failure == "review-version-bool":
        review["version"] = True
    elif failure == "review-id-object":
        review["edits"][0]["finding_id"] = {}
    result = _run(tmp_path, protection=protection, review=review)
    assert result["status"] == "held" and result["selected_text"] == ORIGINAL
    assert (tmp_path / "audit/original.txt").read_bytes() == ORIGINAL.encode()


def test_unsupported_audit_platform_never_falls_back_to_unguarded_writes(tmp_path, monkeypatch):
    monkeypatch.delattr(os, "O_DIRECTORY", raising=False)
    protection = _protection()
    with pytest.raises(ValueError, match="exclusive audit requires"):
        _run(tmp_path, protection=protection, review=_review(ORIGINAL, CANDIDATE, protection))
    assert not (tmp_path / "audit").exists()


def test_synthetic_reference_arithmetic_and_context_values():
    pairs = json.loads((ROOT / "tests/fixtures/editorial_manuscripts.json").read_text())["pairs"]
    card, stock = (pair["evidence"] for pair in pairs)
    d = Decimal
    for case in card["cases"]:
        recognized = d(case["total_won"]) - d(card["excluded_from_both_bases_won"])
        gross = (min(recognized * d(card["discount_rate"]), d(card["monthly_cap_won"]))
                 if recognized >= d(card["prior_month_threshold_won"]) else d(0))
        net = gross - d(card["annual_fee_won"]) / d(12)
        assert recognized == d(case["recognized_won"])
        assert gross == d(case["gross_monthly_won"]) and net == d(case["net_monthly_won"])
        if "net_percent_of_total" in case:
            assert (net / d(case["total_won"]) * 100).quantize(d("0.0001"), rounding=ROUND_HALF_UP) == d(case["net_percent_of_total"])
        if "net_annual_won" in case:
            assert net * 12 == d(case["net_annual_won"])
    aftertax = d(stock["annual_pretax_dividend_won"]) * (1 - d(stock["assumed_withholding_percent"]) / 100)
    assert aftertax == d("253.8") == d(stock["annual_aftertax_dividend_won"])
    assert aftertax / d(stock["reference_price_won"]) * 100 == d("2.538") == d(stock["aftertax_yield_percent"])
    assert d(stock["annual_pretax_dividend_won"]) / d(stock["reference_price_won"]) * 100 == d("3") == d(stock["pretax_yield_percent"])
