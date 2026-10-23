# AutoSEO Architecture

AutoSEO is a Skills-only Codex plugin. Codex selects focused workflows while
deterministic helpers collect bounded evidence, normalize it once, and run pure
analysis over versioned contracts.

## Components

| Layer | Responsibility | Location |
|---|---|---|
| Plugin metadata | Identity, listing metadata, assets, skill discovery | `plugins/autoseo/.codex-plugin/` |
| Orchestration | Intent routing, audit policy, evidence and consent rules | `plugins/autoseo/skills/autoseo/` |
| Focused skills | Technical, content, GEO, local, commerce, and integration workflows | `plugins/autoseo/skills/` |
| Runtime boundary | Explicit setup, isolated environment, script allowlist | `plugins/autoseo/scripts/runtime.py` |
| Deterministic helpers | URL safety, crawling, parsing, API clients, scoring, exports | `plugins/autoseo/scripts/` |
| Static knowledge | Schemas, templates, update records, and skill references | `plugins/autoseo/schema/`, `data/`, and skill-local folders |
| Naver editor boundary | Versioned document, local feature map, checkpointed Playwright adapter | `naver_document.py`, `naver_editor.py`, `data/naver-editor-features.json` |
| Tistory editor boundary | Markdown/HTML document, privacy derivatives, hosted-media map, checkpointed Playwright adapter | `tistory_document.py`, `tistory_editor.py`, `privacy_mosaic.py` |
| Writing identity boundary | Confirmed writer basis, audience, tone, and terms without draft storage | `writing_identity.py`, `schema/writing-identity.schema.json` |
| Current-topic evidence | Dated, deduplicated, corroborated relative trend observations | `trend_evidence.py`, `schema/trend-evidence.schema.json` |
| Category trend collection | One public RSS fetch plus validated native-web observations; transparent category grouping | `trend_collect.py`, `data/trend-categories.json`, `schema/trend-{collection,research}.schema.json` |

## Request flow

1. Codex routes the request and selects SEO by default for a URL, then adds AEO,
   GEO, LLMO, or NEO from topic, brand, market, language, and explicit intent.
2. The collector performs low-cost HTTP first, decides whether the response is a
   sparse application shell, and renders only when required.
3. One audit permits one raw request and at most one render per canonical URL.
   A single Chromium instance is reused across rendered pages.
4. The collector emits `EvidenceBundle v1`; all selected lanes analyze that same
   bounded record without another page request.
5. Each lane emits `LaneReport v1` with pass/fail/unmeasured checks, coverage,
   readiness, observations, confidence, and limitations.
6. Scoreable lane reports are combined as `OptimizationReport v1`; observed outcomes
   remain outside readiness points.
7. Findings include evidence, severity, impact, recommendation, and confidence.
   Existing files and external systems are not changed without explicit approval.

```text
URL(s) -> safe HTTP -> SPA decision -> optional shared render -> EvidenceBundle v1
                                                        |-> SEO LaneReport v1
                                                        |-> AEO LaneReport v1
                                                        |-> GEO LaneReport v1
                                                        |-> LLMO LaneReport v1
                                                        `-> NEO LaneReport v1
                                                               |
                                                               `-> OptimizationReport v1
```

Readiness and observed outcomes are separate. A lane shows a 0-100 score only
when required eligibility was measured and at least 70% of applicable evidence is
available. Missing evidence stays `unmeasured` rather than becoming a failure.

## Runtime lifecycle

The repository itself has no import-time installer. `autoseo doctor` is read-only.
Only an explicit `autoseo setup` creates an isolated Python environment in a dedicated
AutoSEO data directory and installs a reviewed profile:

- `lite`: core analysis without a browser;
- `standard`: core analysis plus Playwright;
- `google`: optional Google integrations;
- `image`: optional local Pillow/OpenCV privacy processing;
- `report`: optional PDF and spreadsheet tooling.

Bundled helpers are addressed by basename and must appear in `ALLOWED_CORE_SCRIPTS`.
Path separators, traversal segments, unknown scripts, extension loaders, and the
runtime module itself are rejected.

## Evidence-source model

`data/free-sources.json` is the policy catalog for public, local, Codex-native, and
optional no-cost first-party evidence. `free_source_policy.py` rejects any catalog entry
that requires a subscription. Exact commercial metrics are not approximated under a
misleading label: relative signals carry their method, sample size, date, and limits.
No connector auto-installer or separately billable data integration is shipped.

## Writing and trend flow

Natural writing requests enter `autoseo-writing` without requiring command syntax.
The read-only profile check runs first. If preferences are missing, Codex asks only
the unresolved planning questions and may continue one-off without saving. A confirmed
`WritingIdentity v1` is atomically stored with owner-only permissions and never
contains a draft body.
Reuse `writing_identity.py questions/status/show/validate/save/reset` for writer
basis, audience, goal, voice, terms and platform defaults. `content_defaults.goal`
and `voice.custom_instructions` can express topic scope/exclusions. One-off task
instructions override saved defaults. Preview/validate and obtain explicit
confirmation for save/reset, including the exact local reset scope. Existing
private blog-style selection remains separate; personal values stay outside
repo/cache/distribution, with no new profile schema/manager.

Trend discovery first uses `trend_collect.py`: fixed-host DNS-pinned HTTP with no
ambient credentials/cookies/redirects, a 2 MiB RSS bound, UTF-8 XML without DTD/entities,
one fetch across all selected categories and no automatic article fetches. The
category catalog is local and versioned, not a claim about provider taxonomy.
Native Codex web research supplies dated `TrendResearch v1` rows whose URLs must
match their executed-query ledger. The helper checks scope, timestamps, fields and
public URL syntax without following imported URLs. Malformed local input fails;
provider outage retains valid research and reports partial coverage. `plan` never
claims searches have run. No subscription SDK, local scheduler or global cache is added.

`TrendCollection v1` exposes source/date/category reasons, exclusions, duplicates,
per-category candidate IDs and raw traffic buckets. No demand score combines news
mentions with search surges. A limited current feed cannot provide complete category
coverage or historical backfill; category research fills topic-discovery gaps only.

Selected-topic research records `TrendEvidence v1` before drafting. The deterministic
helper validates timezone-aware dates and finite relative metrics, canonicalizes URLs,
deduplicates same-source copies, counts independent source groups, computes refresh
status, and exposes component coverage. It fetches nothing itself; Codex-native web
research or an explicitly safe no-cost provider supplies the cited observations.

New articles load the writing skill's `references/blog-workflow.md` for the
mandatory compact brief before drafting: reader question, core answer,
applicability/conditions, sources with reference/as-of dates, cautions, added value
and prior-post relation with a reviewed intent key/new-v-refresh reason. Reuse
`question-reframing`, `article-outline`, `claim-verification`,
`topical-coverage-plan`, `supporting-page-refresh` and `article-draft`.
Answer reader intent directly and sufficiently; honor explicit user length
requirements. Counts are informational: no default length floor, no fixed density,
no repetition quota, no link quota or FAQ quota. Length/style scores cannot prove
thinness, readiness or ranking. Link roles are relevance-reviewed hub, distinct
related question or original evidence; FAQ/structured data has no exposure guarantee.
Research and useful visuals stay in the approved blog workspace, outside distribution.
Polish/tone requests load only the relevant shorter guide.

One concise linked per-item handoff connects question/owner/reason → source ledger →
exact selected draft/evidence review → only known editor outcome → supplied
observations → next review date/reason. Distinguish draft, unreviewed,
editorially-reviewed, local-save-reported, actual editor-confirmed and
publication-confirmed. Model text/supplied hashes are not real save/publish proof.
Ambiguous save/publication stays unknown and is never blindly retried; existing
separate per-post authorization remains.

Reuse inventory advice, evidence validation, snapshots/drift/search/citation
comparisons and supplied Naver metrics validation; these are existing capabilities,
not automatic account collectors. Optional `views`, `search_visits`, `search_terms`
are supplied observations only, not universally available; preserve missing/null/0
distinctly without estimation or effect guarantees. Keep supplied observed search
terms and reader questions separate from autocomplete/trend hypotheses; do not
invent volume, rank or verified demand. Source/condition changes and discovered
errors trigger review; choose a next date/reason, never date-only freshness laundering,
a fixed schedule or automatic merge/delete/publish.

The optional bounded local advisory interface is:
`<plugin-root>/scripts/autoseo run content_verify.py <draft.md> --workflow <approved-local-workflow.json> --json`.
Use [editorial-evidence.md](../plugins/autoseo/skills/autoseo-writing/references/editorial-evidence.md)
for the canonical input contract; do not invent fields or output fixtures.
Local report validation is separate from actual editor confirmation.
It is not permission, editor readback, save/publish proof, mandatory JSON ceremony
or a full-site audit for ordinary writing.

## Platform applicability

Identify owned website, Naver Blog or Tistory before gates. Naver-only use requires
no separate owned website or HTML/sitemap/robots/canonical/301/JSON-LD/IndexNow
control. Tistory control is feature/permission-dependent, not server ownership.
Public crawlability can still be inspected read-only; platform rules grant no
technical control. Mark not-applicable, unavailable/permission-required,
unmeasured and failed distinctly; not-applicable is not pass. Preserve native
document/source/media validation, actual fresh-save checks and per-post approval.
Live-account qualification remains release-candidate, not certified by local tests.

## Naver editor boundary

Analysis and account mutation are separate skills. `NaverDocument v1` validates
the title, blocks, formatting, links, attachments, tags, and publication settings
before a visible browser opens. The editor uses a dedicated persistent profile under
`AUTOSEO_DATA_DIR`; login, two-factor authentication, and CAPTCHA stay manual.

The local feature registry labels every editor control `automatic`, `guided`, or
`unavailable`. Resolution is fixed to accessibility role/name, locale-ranked Korean
or English label, documented shortcut, then a versioned DOM fallback. A duplicate or
missing control
stops the operation. Checkpoints retain only the document hash, completed operation
IDs, verified draft URL, state, and diagnostic filenames, so resume does not duplicate
completed blocks or persist the article body.

An explicit compose request authorizes one draft save after login; its internal
document-bound token still detects source or media changes. Final publication uses a
separate approval token. Before publishing or scheduling, AutoSEO previews category,
visibility, search,
comments, sympathy, CCL, sharing, tags, and time. An unclear result enters an
`unknown` state and cannot be automatically retried.

## Tistory editor and privacy boundary

`TistoryDocument v1` is independent of the browser and deterministically renders
structured blocks as Markdown or escaped HTML. Browser composition uses a dedicated
Tistory profile and selects one source mode for the complete body. Local export
therefore remains usable even when the live editor selector map needs maintenance.

Before account access, each static attachment receives a local face plan. Frontal
and profile detections are ranked by area and prominence. One main face is retained
only when unambiguous; other faces are mosaicked, and explicit face IDs or rectangular
regions override the default. Original files are never overwritten and metadata is
stripped from private derivatives by default.

Uploads run from an empty basic editor, accept exactly one new allowlisted Kakao or
Tistory CDN URL, and persist only that URL and its state. An interrupted or ambiguous
upload enters `unknown` so resume cannot duplicate it. The final Markdown/HTML buffer,
title, tags, and draft save use checked operation hashes. Publish and schedule remain
separate one-click, per-document approval boundaries.

## Maintainer rules

- Keep each skill independently understandable and scoped to one user intent.
- Put deep reference material beside the skill that consumes it.
- Prefer deterministic helpers for security-sensitive parsing and repeatable scoring.
- Add a focused regression test with every security or data-integrity fix.
- Keep network bounds, timeouts, output paths, and confidence labels explicit.
- Avoid new infrastructure until a real workflow requires it.
