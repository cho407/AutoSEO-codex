"""Portable routed-guidance contracts, not semantic-model or live-account evaluation."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = "plugins/autoseo/skills/"
DOCS = (
    "README.md",
    "docs/ARCHITECTURE.md",
    "docs/COMMANDS.md",
    "docs/FEATURE_COVERAGE.md",
    "docs/ROADMAP.md",
    SKILLS + "autoseo-page/SKILL.md",
    SKILLS + "autoseo-technical/SKILL.md",
    SKILLS + "autoseo-competitor-pages/SKILL.md",
    SKILLS + "autoseo/references/quality-gates.md",
    SKILLS + "autoseo-plan/assets/generic.md",
    SKILLS + "autoseo-content-brief/references/page-type-templates.md",
    SKILLS + "autoseo-cluster/references/execution-workflow.md",
    SKILLS + "autoseo-cluster/references/hub-spoke-architecture.md",
    SKILLS + "autoseo-workflow/SKILL.md",
    SKILLS + "autoseo-content/SKILL.md",
    SKILLS + "autoseo-content-brief/SKILL.md",
    SKILLS + "autoseo-content-brief/references/keyword-density.md",
    SKILLS + "autoseo-writing/references/blog-workflow.md",
)
HANDOFF_DOCS = (
    "README.md",
    "docs/ARCHITECTURE.md",
    "docs/COMMANDS.md",
    "docs/FEATURE_COVERAGE.md",
    "docs/ROADMAP.md",
    SKILLS + "autoseo-workflow/SKILL.md",
    SKILLS + "autoseo-content/SKILL.md",
    SKILLS + "autoseo-content-brief/SKILL.md",
    SKILLS + "autoseo-cluster/references/execution-workflow.md",
    SKILLS + "autoseo-writing/references/blog-workflow.md",
)
PRIVATE_DOCS = HANDOFF_DOCS[:5] + (
    SKILLS + "autoseo-workflow/SKILL.md",
    SKILLS + "autoseo-writing/references/blog-workflow.md",
)
PLAYBOOKS = (
    "question-reframing", "article-outline", "claim-verification",
    "topical-coverage-plan", "supporting-page-refresh", "article-draft",
)


def _raw(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def _text(path: str) -> str:
    return re.sub(r"\s+", " ", _raw(path).replace("`", "").replace("*", "")).casefold()


def _section(path: str, heading: str) -> str:
    text = _raw(path)
    match = re.search(rf"(?m)^#+ {re.escape(heading)}\s*$", text)
    assert match, (path, heading)
    end = re.search(r"(?m)^#+ ", text[match.end():])
    body = text[match.end():match.end() + end.start()] if end else text[match.end():]
    return re.sub(r"\s+", " ", body).casefold()


@pytest.mark.parametrize("path", DOCS)
def test_routed_reader_rules_do_not_reintroduce_editorial_quotas(path: str) -> None:
    text = _text(path)
    for guard in ("no fixed density", "no repetition quota", "no default length floor",
                  "informational", "reader", "conditions", "added value"):
        assert guard in text, (path, guard)
    assert "link quota" in text or "link-count quotas" in text, path
    assert "faq quota" in text, path
    assert "explicit user length" in text or "명시적인 사용자 분량 요청" in text, path
    # These are former prescriptions, not a blanket ban on numbers or diagnostic bounds.
    assert not re.search(r"density:\s*natural\s*\(1-3%\)|minimum 1,500 words|"
                         r"1,500-character minimum|at least 1,500 body characters|"
                         r"최소\s*1,500자|작성 스킬에 1,500자", text), path


@pytest.mark.parametrize("path", DOCS)
def test_platform_gates_do_not_require_owned_site_controls_for_native_blogs(path: str) -> None:
    text = _text(path)
    for boundary in ("naver", "tistory", "sitemap", "robots", "canonical", "301",
                     "json-ld", "indexnow", "not-applicable", "unavailable/permission-required",
                     "unmeasured", "failed", "not-applicable is not pass"):
        assert boundary in text, (path, boundary)
    assert re.search(r"feature.{0,12}permission|기능·권한별", text), path
    assert "read-only" in text or "읽기 전용" in text, path
    assert "fresh-save" in text, path
    assert "per-post" in text or "글별 별도 승인" in text, path


@pytest.mark.parametrize("path", HANDOFF_DOCS)
def test_compact_brief_and_handoff_preserve_evidence_and_actual_outcome_states(path: str) -> None:
    text = _text(path)
    for requirement in ("reader question", "core answer", "applicability/conditions",
                        "reference/as-of dates", "cautions", "added value",
                        "reviewed intent key", "new-v-refresh reason", *PLAYBOOKS,
                        "source ledger", "exact selected draft/evidence review",
                        "only known editor outcome", "supplied observations",
                        "next review date/reason", "unreviewed", "editorially-reviewed",
                        "local-save-reported", "actual editor-confirmed", "publication-confirmed"):
        assert requirement in text, (path, requirement)
    assert re.search(r"prior-post relation|relationship to prior posts", text), path
    assert "unknown" in text, path
    assert "hashes" in text or "해시" in text, path
    assert "never blindly retried" in text or "무작정 재시도하지 않는다" in text, path


@pytest.mark.parametrize("path", HANDOFF_DOCS)
def test_backlog_measurement_and_refresh_are_supplied_bounded_and_nonautomatic(path: str) -> None:
    text = _text(path)
    for requirement in ("autocomplete", "trend", "hub", "distinct related question",
                        "original evidence", "inventory", "evidence", "snapshots/drift",
                        "search/citation", "views", "search_visits", "search_terms",
                        "missing/null/0"):
        assert requirement in text, (path, requirement)
    assert "source/condition changes" in text or "출처·조건 변경" in text, path
    assert "discovered errors" in text or "발견된 오류" in text, path
    assert "date-only freshness laundering" in text or "최신성 세탁" in text, path
    assert "automatic" in text or "자동" in text, path
    assert "observed search terms" in text or "관측 검색어" in text, path


@pytest.mark.parametrize("path", PRIVATE_DOCS)
def test_existing_private_settings_are_configurable_and_require_confirmation(path: str) -> None:
    text = _text(path)
    for requirement in ("writing_identity.py", "questions", "status", "show", "validate",
                        "save", "reset", "content_defaults.goal", "voice.custom_instructions",
                        "blog-style", "repo/cache/distribution"):
        assert requirement in text, (path, requirement)
    assert "one-off task instructions override saved defaults" in text or "일회성 지시는 저장 기본값보다 우선" in text
    assert "explicit confirmation" in text or "명시 확인" in text, path
    assert "preview" in text or "미리보기" in text, path


@pytest.mark.parametrize("path", (
    "docs/COMMANDS.md", "docs/ARCHITECTURE.md", "docs/FEATURE_COVERAGE.md",
    SKILLS + "autoseo-workflow/SKILL.md", SKILLS + "autoseo-content/SKILL.md",
    SKILLS + "autoseo-writing/references/blog-workflow.md",
))
def test_optional_workflow_interface_defers_to_canonical_input_contract(path: str) -> None:
    text = _text(path)
    assert ("<plugin-root>/scripts/autoseo run content_verify.py <draft.md> "
            "--workflow <approved-local-workflow.json> --json") in text
    for boundary in ("editorial-evidence.md", "input contract", "bounded local", "advisory",
                     "not permission", "readback", "mandatory json ceremony", "full-site audit"):
        assert boundary in text, (path, boundary)
    assert "separate" in text and "--workflow" in text


def test_shared_and_cluster_gates_review_reader_sufficiency_not_counts() -> None:
    gates = SKILLS + "autoseo/references/quality-gates.md"
    assert "min words" not in _text(gates)
    assert "5-10 internal links" not in _section(gates, "Internal Linking Guidelines")
    assert "legitimate business presence" in _text(gates)
    assert "require explicit user justification" in _text(gates)
    assert "doorway" in _text(gates)
    execution = SKILLS + "autoseo-cluster/references/execution-workflow.md"
    quality = _section(execution, "Quality Gates")
    assert "direct answer" in quality and "necessary conditions" in quality
    assert "80% of target" not in quality and "3 incoming" not in quality
    assert "never recreate based on percentage" in _text(execution)
    templates = SKILLS + "autoseo-content-brief/references/page-type-templates.md"
    for heading in ("Service Page", "Blog Post", "FAQ Page", "Homepage"):
        section = _section(templates, heading)
        assert not re.search(r"\b(?:5-8|8-15|4-6) questions\b|40-60 words|first 100 words", section)
        assert "primary keyword placement" not in section


def test_readme_distinguishes_conceptual_provenance_and_narrow_licensed_adaptation() -> None:
    raw = _raw("README.md")
    text = _text("README.md")
    sha = "5f7249f7eff119703f2a509d0dc5e21b7b3ccc4c"
    base = f"https://github.com/leopard627/fire-your-seo-agency/blob/{sha}/references/"
    assert base + "content.md" in raw and base + "measure.md" in raw
    assert "generation basis and conceptual inspiration" in text
    assert "exact code ancestry was not established" in text
    assert "does not claim copied or forked code" in text
    rules_path = "plugins/autoseo/third_party/im-not-ai/rules.json"
    rules = json.loads(_raw(rules_path))
    assert rules["upstream"]["commit"] == "b37e0206d31fffd9149bf57168d4d62eb2086bee"
    for target in (rules_path, "plugins/autoseo/third_party/im-not-ai/LICENSE",
                   "plugins/autoseo/third_party/im-not-ai/README.md"):
        assert f"]({target})" in raw
        assert (ROOT / target).is_file()
    assert rules["upstream"]["commit"] in raw
    assert "narrow model-guided-reference/local safety adaptation" in text
    assert "not the full upstream runtime" in text
    # Preserve the pre-existing acknowledgement, including its complete literal MIT notice.
    upstream = "agri" + "ci" + "dan" + "iel"
    product = "clau" + "de-seo"
    assert f"[{product} by {upstream}]" in raw.casefold()
    assert "functional coverage checked against release 2.2.5" in text
    notice = raw.split(f"> Copyright (c) 2026 {upstream}\n", 1)[1].split("\n\n", 1)[0]
    notice = "\n".join(line.removeprefix("> ").removeprefix(">") for line in notice.splitlines())
    license_body = _raw("LICENSE").split("Permission is hereby granted", 1)[1]
    assert re.sub(r"\s+", " ", notice).strip() == re.sub(
        r"\s+", " ", "Permission is hereby granted" + license_body,
    ).strip()


@pytest.mark.parametrize("path", DOCS)
def test_portable_guidance_contains_no_personal_paths_or_administrative_receipts(path: str) -> None:
    raw = _raw(path)
    assert not re.search(r"/Users/|/home/|[A-Z]:\\Users\\|autoseo-release-\d+|"
                         r"doc-candidate/|BEGIN (?:RSA |OPENSSH )?PRIVATE KEY", raw), path
    assert not re.search(r"\b[0-9a-f]{64}\b", raw), path
