# Feature Coverage

AutoSEO 0.6.0-rc.2 exposes 38 routable capability groups and 41 guided
research-to-growth playbooks. Every shipped workflow has a no-subscription path.
The inventory is enforced by `data/feature-parity.json`, the evidence-source policy
in `data/free-sources.json`, and regression tests.

Functional coverage is measured at the user-outcome level. Prompt syntax, skill
discovery, authorization, and installation use Codex-native structures. A workflow is
not considered supported unless its skill, command surface, helper dependencies,
safety boundary, documentation, and fallback behavior validate together.

## Core workflows

| Skill | Capability |
|---|---|
| `autoseo` | Intent routing, full-audit coordination, evidence policy, and consent boundaries |
| `autoseo-audit` | Bounded multi-page audit and prioritized roadmap |
| `autoseo-page` | Deep review of one page |
| `autoseo-technical` | Crawlability, indexation, rendering, headers, robots, and technical signals |
| `autoseo-performance` | PageSpeed, CrUX, LCP subparts, preload, and performance diagnosis |
| `autoseo-visual` | Mobile, desktop, above-the-fold, accessibility-tree, and visual review |
| `autoseo-content` | Quality, E-E-A-T, factual support, citability, and human-review checks |
| `autoseo-content-brief` | Search-focused briefs and page-type templates |
| `autoseo-writing` | First-run writing identity, selectable Korean tone, natural drafting, translationese polishing, current trend handoff, and measured scores |
| `autoseo-schema` | Structured-data detection, validation, and generation |
| `autoseo-sitemap` | Sitemap discovery, analysis, and safe generation guidance |
| `autoseo-images` | Image performance, accessibility, metadata, AI-label audits, and local face privacy mosaics |
| `autoseo-image-gen` | Host-native creation briefs and SEO-ready image assets |
| `autoseo-aeo` | Question intent, direct answers, claim/source support, and answer readiness |
| `autoseo-geo` | Generative-search access, attribution, citation readiness, and observed sources |
| `autoseo-llmo` | Brand fact ledger, entity consistency, external corroboration, and closed-book limits |
| `autoseo-neo` | Korean intent, Yeti, Naver Search, and AI Briefing readiness and observations |
| `autoseo-naver-editor` | Guarded PC SmartEditor ONE draft composition, resume, publication, and scheduling |
| `autoseo-tistory-editor` | Markdown/HTML export and guarded Tistory draft composition, image upload, resume, publication, and scheduling |
| `autoseo-plan` | SEO/GEO strategy, prioritization, roadmaps, and industry templates |
| `autoseo-workflow` | 41 playbooks across discovery, authority, optimization, conversion, and local stages |
| `autoseo-programmatic` | Template and data-quality controls for generated page collections |
| `autoseo-competitor-pages` | Comparison and alternative-page planning |
| `autoseo-hreflang` | International targeting and locale validation |
| `autoseo-local` | Website-side local signals, business-profile alignment, and local schema |
| `autoseo-maps` | Public map, review, listing, NAP, and local competitor evidence |
| `autoseo-cluster` | SERP-overlap clusters, internal-link maps, briefs, and optional drafts |
| `autoseo-sxo` | Search intent, information scent, conversion friction, and search experience |
| `autoseo-drift` | Baselines, comparisons, history, and regression reports |
| `autoseo-ecommerce` | Product, category, assortment-gap, feed, and commerce-schema readiness |

## No-subscription evidence workflows

| Skill | Capability and method |
|---|---|
| `autoseo-crawl` | Direct public pages, robots, sitemaps, Codex web research, and bounded rendering |
| `autoseo-search-data` | Dated SERP samples, intent, relative signals, Common Crawl, RDAP, and first-party rows |
| `autoseo-authority` | Observable link, content, citation, and optional first-party performance evidence |
| `autoseo-backlinks` | Common Crawl discovery, current web research, direct verification, and local snapshots |
| `autoseo-ai-citations` | Observable citations and prompts with repeatable local snapshots |
| `autoseo-ai-visibility` | Combined public search, answer, backlink, and competitor evidence |
| `autoseo-google` | PageSpeed, CrUX, Search Console, GA4, YouTube, and eligible indexing workflows |
| `autoseo-bing` | Optional site-owner link reads and consent-gated IndexNow submissions |
| `autoseo-unlighthouse` | Trusted local multi-page Lighthouse binary; no automatic package download |

## Five readiness lanes

| Lane | Readiness scope | Outcome evidence kept separate |
|---|---|---|
| SEO | Discovery, crawling, indexing, canonicalization, structure, performance, and content | Search impressions, clicks, and positions |
| AEO | Question intent, direct answers, original contribution, and claim/source linkage | Snippet or answer-surface selection |
| GEO | Search-crawler access and citation-ready source structure | Dated prompt samples and cited competitor URLs |
| LLMO | Brand fact consistency and independent corroboration | Verifiably closed-book model answers; otherwise unmeasured |
| NEO | Korean intent, Yeti, feeds, Naver Search, and AI Briefing source readiness | Dated Naver result and AI Briefing samples |

Every lane uses `critical=4`, `high=3`, `medium=2`, and `low=1` weights. A score is
shown only after required eligibility is measured and at least 70% of applicable
evidence is present. Rankings, citations, model training, and Naver exposure are
never guaranteed.

`OptimizationReport v1` combines selected lanes only when every lane is scoreable.
It uses the same measured severity weights, publishes aggregate evidence coverage,
lists failed checks in priority order, and keeps real clicks, ranks, mentions, and
citations in a separate outcome panel.
The P0 hardening adds shared context validation, separate eligibility blockers,
excerpt-backed semantic review and current-time trend gates. See
[priority hardening](PRIORITY_HARDENING.md) for exact input contracts and remaining
live-editor limitations. Declared capability is not live-account certification.

## Writing and trend research

`WritingIdentity v1` stores only the confirmed writer basis, reader, outcome, tone,
preferred terms, and platform defaults in an owner-only local file. It never stores
draft bodies or credentials. Korean polishing changes only deterministic safe
patterns automatically; context-dependent calques and passive constructions are
flagged for semantic review.

Existing `writing_identity.py questions/status/show/validate/save/reset` configures
writer basis, reader, goal, voice, terms and platform defaults.
`content_defaults.goal` and `voice.custom_instructions` can express topic scope/
exclusions. One-off task instructions override saved defaults. Preview/validate
and obtain explicit confirmation for save/reset, including the exact reset scope.
Existing private blog-style selection remains separate; personal values stay
outside repo/cache/distribution, with no new profile manager.

Ordinary writing requires the compact brief before drafting: reader question,
core answer, applicability/conditions, sources with reference/as-of dates, cautions,
added value and prior-post relation with a reviewed intent key/new-v-refresh reason.
Reuse `question-reframing`, `article-outline`, `claim-verification`,
`topical-coverage-plan`, `supporting-page-refresh` and `article-draft`.
Answer directly and sufficiently; honor explicit user length requirements.
Counts are informational: no default length floor, no fixed density, no repetition
quota, no link quota or FAQ quota. Length/style scores cannot prove thinness,
readiness or ranking. Review link roles as hub, distinct related question or
original evidence; FAQ/structured data provides no exposure guarantee.

One linked per-item handoff connects question/owner/reason → source ledger →
exact selected draft/evidence review → only known editor outcome → supplied
observations → next review date/reason. Draft, unreviewed, editorially-reviewed,
local-save-reported, actual editor-confirmed and publication-confirmed are distinct.
Model text or supplied hashes are not real save/publish proof. Ambiguous
save/publication remains unknown and is never blindly retried; separate existing
per-post authorization still applies.

Inventory advice, evidence validation, snapshots/drift/search/citation comparisons
and supplied Naver metrics validation already exist, not automatic account collectors.
Optional `views`, `search_visits`, `search_terms` are supplied observations only,
not universally available; preserve missing/null/0 distinctly, without estimation
or effect guarantees. Separate supplied observed search terms and reader questions
from autocomplete/trend hypotheses; never invent volume, rank or verified demand.
Source/condition changes and discovered errors trigger review; choose a next
date/reason, not date-only freshness laundering, a fixed schedule or auto-merge/delete/publish.

Optional bounded local advisory interface:
`<plugin-root>/scripts/autoseo run content_verify.py <draft.md> --workflow <approved-local-workflow.json> --json`.
The canonical [editorial-evidence.md input contract](../plugins/autoseo/skills/autoseo-writing/references/editorial-evidence.md)
defines inputs; no fields/output fixtures are invented here. Local report validation
is separate from actual editor confirmation. It is not permission,
editor readback, save/publish proof, mandatory JSON ceremony or a full-site audit.

### Platform applicability

Identify owned website, Naver Blog or Tistory before gates. Naver-only use requires
no separate owned website or HTML/sitemap/robots/canonical/301/JSON-LD/IndexNow
control. Tistory control is feature/permission-dependent, not server ownership.
Public crawlability can still be inspected read-only. Mark not-applicable,
unavailable/permission-required, unmeasured and failed distinctly; not-applicable
is not pass. Keep native document/source/media validation and actual fresh-save
checks. Live-account qualification remains release-candidate, not certified by local tests.

`TrendEvidence v1` records market, language, time window, observation time,
publication time, source group, and optional relative trend values. The helper
removes tracking-URL duplicates, requires independent source groups for a confirmed
trend, and computes a transparent research-priority score from measured freshness,
relevance, corroboration, and relative velocity. Exact search volume remains null.
Interest level (`trend_index`) is preserved but no longer substituted for velocity.

`TrendCollection v1` collects one account-free Google RSS snapshot and combines it
with inspected Codex-native category research (`TrendResearch v1`). Fourteen local
categories, Korean aliases, multi-category selection, keyword/exclusion filters,
date bounds, deduplication, source-failure reporting and optional JSON export are
implemented. Category research is a skill-orchestrated web workflow, not a hidden
search API in the Python helper. No new dependency or provider credential is needed.
The feed is only a sample; category inference and observed demand are separate,
and news-only candidates retain unmeasured search demand. Daily scheduling,
historical demand databases and automatic daily article queues are not included.

## Naver editor compatibility

The first target is the PC Naver Blog SmartEditor ONE. Cafe, Place, Smart Store,
bulk publishing, automatic comments/sympathy/neighbors, and login bypass are out of
scope. The machine-readable source is `data/naver-editor-features.json`; the complete
human-readable status and live validation checklist are in the distributable
[feature compatibility reference](../plugins/autoseo/skills/autoseo-naver-editor/references/feature-compatibility.md).

## Tistory editor and image privacy compatibility

`TistoryDocument v1` renders locally to Markdown or HTML. Account writes use the
visible PC editor because Tistory's official posting API is discontinued. Static
attachments default to a local privacy derivative: a clearly prominent main face
is preserved and surrounding detected faces are mosaicked. Similar-sized groups are
treated as ambiguous and all detected faces are mosaicked until the user overrides
the plan. The complete live validation gate is in the distributable
[Tistory compatibility reference](../plugins/autoseo/skills/autoseo-tistory-editor/references/feature-compatibility.md).

## Deliberate exclusions

These outcomes do not have a trustworthy no-subscription equivalent and are not
shipped:

- exact proprietary search-volume, traffic, rank, difficulty, and authority metrics;
- exhaustive backlink indexes represented as complete;
- automated commercial AI-answer monitoring across third-party models;
- reliable live geo-grid rank tracking that needs a commercial service or
  user-operated infrastructure.

AutoSEO can provide bounded public samples and explicitly named relative proxies. It
always includes the method, date, sample size, confidence, and missing evidence, and
never relabels a proxy as a proprietary measurement.

## Deterministic helpers

The bundle includes helpers for SSRF-safe fetching, a shared `EvidenceBundle v1`,
single-browser rendered-page capture, five independent lane reports, Korean text and
Naver evidence, guarded Naver and Tistory editor automation, local face privacy
derivatives, HTML parsing, sitemap discovery,
structured data, performance evidence, authorized
first-party reports, Common Crawl link discovery, direct backlink verification, local
snapshot comparison, RDAP, content checks, image metadata, and report generation.

Host-specific agent files, hooks, installers, and invocation syntax are structural
implementation details and are not copied. Their relevant user-facing outcomes are
represented through Codex skills, the allowlisted runtime, validation, and consent gates.
