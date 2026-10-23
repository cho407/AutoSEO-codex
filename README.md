# AutoSEO

AutoSEO is a free, open-source Codex plugin for SEO, AEO, GEO, LLMO, and NEO.
It collects each page once, reuses the same normalized evidence across independent
readiness lanes, and includes guarded PC Naver Blog SmartEditor ONE composition.
It also exports and composes Tistory posts as Markdown or HTML and can create local
privacy derivatives that mosaic detected bystanders while preserving a clear main person.

## Status

AutoSEO 0.6.0-rc.1 is a no-subscription release candidate and a **Skills-only**
plugin. It maps 38 user-facing capability groups and the complete 41-playbook
research-to-growth library. Every shipped workflow uses Codex-native research,
public web data, local analysis, or optional no-cost data from a property the user
owns. No paid dataset or subscription API is included.

Korean writing now starts with an optional local identity and tone profile. If the
profile is missing, AutoSEO asks only a few unanswered planning questions, then can
draft or polish without translationese in friendly, professional, expert-friendly,
conversational, warm, concise, persuasive, or custom voice. Current topics use
dated, corroborated trend evidence; scores expose their measured coverage and never
stand in for Google or Naver ranking data.

The only shipped presentation profile is `balanced-editorial`; it is the
universal quality floor. Another direction requires an explicitly selected
private `BlogStyleLocalProfile` JSON outside the repository and cache, with mode
`0600`, using `blog_style.py set-file <profile.json> --confirm`. The local
selection is checksum-bound to the file and is not a ranking signal. See [the
blog presentation standard](docs/BLOG_STYLE_STANDARD.md).

Ordinary writing requires a compact brief before drafting: reader question, core
answer, applicability/conditions, sources with reference/as-of dates, cautions,
genuine added value and prior-post relation with a reviewed intent key and
new-v-refresh reason. Reuse the existing question-reframing, article-outline,
claim-verification, topical-coverage-plan, supporting-page-refresh and article-draft
playbooks. Answer directly and sufficiently; honor explicit user length
requirements. Counts are informational: no default length floor, no fixed density,
no repetition quota, no link quota or FAQ quota. Length/style scores cannot prove
thinness, readiness or ranking; FAQ/structured data has no exposure guarantee.

One linked per-item summary connects question/owner/reason → source ledger →
exact selected draft/evidence review → only known editor outcome → supplied
observations → next review date/reason. Keep draft, unreviewed, editorially-reviewed,
local-save-reported, actual editor-confirmed and publication-confirmed distinct.
Model text or supplied hashes are not real save/publish proof. Ambiguous
save/publication remains unknown and is never blindly retried; separate per-post
authorization remains. See the [blog workflow](plugins/autoseo/skills/autoseo-writing/references/blog-workflow.md)
and [canonical evidence/input contract](plugins/autoseo/skills/autoseo-writing/references/editorial-evidence.md).

Select owned website, Naver Blog or Tistory before technical gates. Naver-only use
requires no separate owned website or HTML/sitemap/robots/canonical/301/JSON-LD/
IndexNow control. Tistory control is feature/permission-dependent, not server
ownership. Public crawlability may be inspected read-only. Mark not-applicable,
unavailable/permission-required, unmeasured and failed distinctly; not-applicable
is not pass. Keep native document/source/media validation and actual fresh-save
checks. Live-account qualification remains release-candidate, not certified by
local tests.

Use existing `writing_identity.py questions/status/show/validate/save/reset` for
writer basis, audience, goal, tone, terms and platform defaults;
`content_defaults.goal` and `voice.custom_instructions` can express topic scope
and exclusions. One-off task instructions override saved defaults. Preview and
validate before explicit confirmation for save/reset; preview the exact reset
scope. Personal values and private blog-style selections stay outside
repo/cache/distribution, never as shipped topic defaults.

Backlog work separates supplied observed search terms and reader questions from
autocomplete/trend hypotheses; no invented volume, rank or verified demand. Link
roles are hub, distinct related question or original evidence, relevance-reviewed
rather than quotas. Existing inventory advice, evidence validation, snapshots/drift,
search/citation comparisons and supplied Naver metrics validation support review;
they are not automatic account collectors. Optional `views`, `search_visits`,
`search_terms` are supplied observations only, not universally available; preserve
missing/null/0 distinctly without estimation or effect guarantees. Source/condition
changes and discovered errors trigger review, not date-only freshness laundering,
a fixed schedule or automatic merge/delete/publish.

Trend collection supports overall results and 14 editorial categories, including
travel, IT, economy, food and parenting. One public Google Trends RSS request is
reused across categories; requested category research adds inspected current web
sources through Codex. No extra provider account or API key is required. Observed
search surges and recent topics with unmeasured demand remain separate; the sample
is not an exhaustive ranking. Reports include dates, sources, category reasons,
keyword/exclusion filters and optional local JSON export.

The five lanes answer different questions:

| Lane | Measures |
|---|---|
| SEO | Discovery, crawling, indexing, presentation, and technical/content readiness |
| AEO | Direct-answer quality, intent coverage, and claim-to-source support |
| GEO | Generative-search crawler access and observed citation readiness |
| LLMO | Brand fact consistency and verifiable closed-book model knowledge |
| NEO | Korean/Naver discovery, intent, Search, and AI Briefing readiness |

Readiness scores never promise rankings, citations, or exposure. Outcome samples
remain separate, and unavailable evidence is marked `unmeasured`, not zero.

Host-level mechanics follow Codex: prompt invocation, skill discovery, authorization,
and plugin installation use Codex conventions. Outcomes that genuinely require a
commercial dataset are excluded instead of being represented by invented numbers.
This includes proprietary search-volume, traffic, authority and difficulty scores,
automated commercial AI-answer monitoring, and live geo-grid rank tracking.

The Naver editor is intentionally labeled release-candidate functionality until
the manual, user-owned-account checklist is completed against the live PC editor.
The default action is a confirmed draft save. Publish and schedule require a fresh,
document-specific approval and are never retried when the result is unclear.

The Tistory adapter follows the same publication boundary. Local Markdown/HTML
export is deterministic and account-free; browser selectors remain release-candidate
until checked against a user-owned live editor. Static attachments default to local
face privacy processing. The original image is preserved, EXIF/GPS is stripped from
the derivative, and a group with no clear main person is flagged and mosaicked
privacy-first rather than choosing one person arbitrarily.

## Install from GitHub

```bash
codex plugin marketplace add cho407/AutoSEO-codex --ref main
codex plugin add autoseo@autoseo
```

Restart the ChatGPT desktop app or start a new Codex session after installation.

## Example prompts

- `@autoseo Audit https://example.com for SEO and AI-search visibility.`
- `@autoseo 이 주제로 네이버 글을 자연스러운 전문가 말투로 써줘.`
- `@autoseo writing polish ./draft.md`
- `@autoseo writing score https://example.com/guide`
- `@autoseo search-data trending KR`
- `@autoseo 여행과 IT 카테고리별 최신 트렌드를 조사하고 수집해줘.`
- `@autoseo search-data trending KR --category 여행 --keyword 캠핑 --window 7d`
- `@autoseo search-data categories`
- `@autoseo audit all https://example.com`
- `@autoseo neo visibility "서울 성수동 카페"`
- `@autoseo naver-editor compose ./article.naver-document.json`
- `@autoseo naver-editor revise-title --expected-current-title "현재 제목" --title "새 제목"`
- `@autoseo tistory-editor export-markdown ./article.tistory-document.json`
- `@autoseo tistory-editor compose ./article.tistory-document.json`
- `@autoseo images mosaic ./people.jpg`
- `@autoseo Create a technical SEO remediation plan for this site.`
- `@autoseo Review this page's content, schema, and Core Web Vitals.`
- `@autoseo Build a topic cluster and internal-link plan for this keyword.`
- `@autoseo workflow optimize https://example.com`
- `@autoseo search-data serp "technical seo"`
- `@autoseo ai-citations citations example.com`

## Safety model

- Website analysis is read-only by default.
- User-supplied URLs pass through SSRF and redirect validation before network access.
- Credentials are never committed and should be supplied through environment variables
  or user-owned configuration files.
- Indexing submissions and other external write actions require explicit confirmation.
- Naver login, two-factor authentication, and CAPTCHA remain manual in a dedicated
  headed browser profile; cookies are never exported by AutoSEO.
- Naver publish and schedule actions require a new exact approval for every post.
- Tistory uploads, draft writes, publish, and schedule actions use separate guarded
  states; unclear upload or publication results are never retried.
- Face detection and mosaicing run locally through an optional free image profile;
  image pixels are not sent to a hosted recognition provider.
- Runtime dependencies are installed only when the user explicitly requests setup.
- AutoSEO never routes a workflow to a separately billable data endpoint.
- Writing identity preferences stay in an owner-only local file and are saved or
  replaced only after confirmation; article bodies are not stored in that profile.

See [SECURITY.md](SECURITY.md) and [PRIVACY.md](PRIVACY.md) for details.

## Documentation

- [Installation](docs/INSTALLATION.md)
- [Command guide](docs/COMMANDS.md)
- [Blog presentation standard](docs/BLOG_STYLE_STANDARD.md)
- [Feature coverage](docs/FEATURE_COVERAGE.md)
- [Naver editor compatibility](plugins/autoseo/skills/autoseo-naver-editor/references/feature-compatibility.md)
- [Tistory editor compatibility](plugins/autoseo/skills/autoseo-tistory-editor/references/feature-compatibility.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Security model](docs/SECURITY_MODEL.md)

## Repository layout

```text
.agents/plugins/marketplace.json   Repository marketplace
plugins/autoseo/                   Distributable plugin
  .codex-plugin/plugin.json        Plugin manifest
  skills/                          AutoSEO workflows
  scripts/                         Deterministic analysis helpers
  assets/                          Plugin brand assets
submission/                        Public-listing and review materials
tests/                             Validation and security regression tests
```

## Development

```bash
python3 -m pytest
python3 /path/to/plugin-creator/scripts/validate_plugin.py plugins/autoseo
```

The managed analysis runtime is optional during repository validation:

```bash
plugins/autoseo/scripts/autoseo doctor --json
plugins/autoseo/scripts/autoseo setup --profile standard
```

Setup creates an isolated environment outside the repository. It does not install
packages globally. Use `--profile lite` for browser-free analysis and add
`--with google`, `--with image`, or `--with report` only when those optional
workflows are needed.

Run the reproducible collection benchmark with:

```bash
plugins/autoseo/scripts/autoseo run benchmark_evidence.py
```

The benchmark uses a local 20-page fixture to measure architecture overhead. It is
not a prediction of internet, browser, ranking, or traffic performance.

## Acknowledgement

The initial feature inventory and workflow coverage were developed with reference
to [claude-seo by AgricIDaniel](https://github.com/AgricIDaniel/claude-seo),
with functional coverage checked against release 2.2.5.
That project is distributed under the MIT License. Portions adapted from that
work retain the following notice:

> Copyright (c) 2026 agricidaniel
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
> of the Software, and to permit persons to whom the Software is furnished to do
> so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

### Question/evidence operating-loop inspiration

[`fire-your-seo-agency`](https://github.com/leopard627/fire-your-seo-agency) was a
generation basis and conceptual inspiration for reader-question briefs, evidence
ledgers, backlog new-vs-refresh decisions, refresh triggers and bounded measurement.
Reviewed upstream SHA: `5f7249f7eff119703f2a509d0dc5e21b7b3ccc4c`; see
[`references/content.md`](https://github.com/leopard627/fire-your-seo-agency/blob/5f7249f7eff119703f2a509d0dc5e21b7b3ccc4c/references/content.md)
and [`references/measure.md`](https://github.com/leopard627/fire-your-seo-agency/blob/5f7249f7eff119703f2a509d0dc5e21b7b3ccc4c/references/measure.md).
Exact code ancestry was not established; this attribution does not claim copied or
forked code, or adoption of the full upstream infrastructure/runtime.

### Narrow editorial-reference adaptation

The existing [`im-not-ai` adaptation](plugins/autoseo/third_party/im-not-ai/README.md)
is pinned to upstream commit `b37e0206d31fffd9149bf57168d4d62eb2086bee`. Its
[full MIT LICENSE](plugins/autoseo/third_party/im-not-ai/LICENSE) and
[pinned rules](plugins/autoseo/third_party/im-not-ai/rules.json) ship as portable
files. This is a narrow model-guided-reference/local safety adaptation, not the
full upstream runtime, an installation script or AI detection.
The [polish contract](plugins/autoseo/skills/autoseo-writing/references/im-not-ai-polish.md)
requires protected claims and independent semantic re-review; it does not prove
source truth, publication approval, rankings or visibility.

## License

[MIT](LICENSE) © 2026 cho407.
