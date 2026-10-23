# Blog article workflow

Use for a new blog article. The user's specific topic, format, language, and existing
authorization take precedence over these defaults.

Identify owned website, Naver Blog or Tistory before applying gates. Naver-only
writing requires no separate website or HTML/sitemap/robots/canonical/301/JSON-LD/
IndexNow control. Tistory control is feature/permission-dependent, not ownership
of the server. Public crawlability can still be inspected read-only; platform
rules do not grant technical control. Distinguish `not-applicable`,
`unavailable/permission-required`, `unmeasured`, and `failed`; not-applicable is not
pass. Preserve native document/source/media validation and actual fresh-save checks.

Reuse `writing_identity.py questions`, `status`, `show`, `validate`, `save` and
`reset`, not a second profile manager. Writer basis, audience, goal, voice,
preferred/avoided terms, CTA, market/language and platform defaults are configurable.
`content_defaults.goal` and `voice.custom_instructions` can express topic scope and
exclusions. One-off task instructions override saved defaults without saving them.
Preview and validate proposed settings before explicit confirmation for save/reset;
for reset, preview the exact local preference-removal scope. Private blog-style
selection stays separate via existing `blog_style.py status/show/set-file/reset`.
Personal values stay outside repo/cache/distribution; no personal topic policy is
shipped as a product default.

## Topic and category before drafting

1. Reuse the known blog URL, writer preferences, categories, and recent-post context.
   When needed, inspect at most 10–20 recent public titles/category labels in one
   read-only pass. Retain only topic/category summaries; do not copy article bodies
   or unrelated account data. If this context is accessible only after login, open
   the one visible editor session early, let the user log in, then keep it open
   while completing research and assets. Never launch a second session for compose.
2. A supplied topic controls the article, even when a dashboard or public trend
   appears more popular. A URL supplied for improvement is not automatically a
   no-topic request: retain the page's established subject and intent. Only when
   there is no supplied or established topic, identify the blog's dominant subject
   and intended audience from those titles/categories. Compare candidates within
   that scope; if no stable subject is observable, compare across the target market
   and language. Reuse an owner-supplied topic taxonomy when present, but never ship
   a private taxonomy as defaults for other owners. Never force an unrelated trend
   into the blog or target page. Reuse only a confirmed existing writing identity's
   `content_defaults.goal` and `voice.custom_instructions` for allowed topics and
   exclusions; one-off instructions stay temporary and do not save/activate a profile.
3. For a requested Naver blog article or topic discovery with no supplied or
   established topic, a relevant, current Creator Advisor topic may be a
   high-priority shortlist signal when the owner has authorized that blog's account
   view. Do not require a second topic-discovery request for an open-topic article.
   Inspect it only from an owner-provided export/screenshot or a visible read-only
   page after the owner supplies the exact target blog URL (or current Creator
   Advisor URL), or authorizes discovery for the current blog, and completes login
   themselves. The no-scraping rule prohibits automated extraction, private
   endpoints, cookies, and login automation; it does not prohibit bounded visible
   inspection. Never use API keys or billing for Creator Advisor, and keep account
   identifiers and URLs outside the repository and distributable output.
4. After shortlisting a candidate, begin a separate topic-to-public-research step
   using `autoseo-search-data`'s public category trend collection for current trends
   in that subject. Its `trend_collect.py` helper reuses one public RSS fetch across
   categories; supplement the short global feed with actual category web research.
   A sparse RSS feed shows only what that feed exposed, not real search demand or
   absence of demand.
   A Creator Advisor candidate may seed a public keyword query, but its account URL,
   export, screenshot, label/rank, order, or window must not enter `TrendCollection
   v1`, numeric demand, velocity, or aggregate ordering.
   Distinguish `observed-surge-single-provider` from current topics with `unmeasured`
   demand. An empty category is not permission to substitute unrelated headlines.
   Record market, language, source URLs,
   comparable trend signals, and observation/publication times as `TrendEvidence v1`;
   run `trend_evidence.py analyze <trend-evidence.json>` once. Default freshness is
   24 hours for breaking topics and 7 days for sustained interest. Require at least
   two independent source groups. Prefer the strongest corroborated current demand
   or growth among observed candidates when comparable demand data exists; otherwise
   select by topic relevance and verified freshness and disclose unmeasured demand.
   Do not present incomparable metrics or a small sample as an absolute global #1.
   Creator Advisor cannot satisfy this gate or appear in the evidence/metrics: use
   fresh primary facts plus at least one independent public source. Keep any label,
   rank, window, capture time, and verified blog scope only in an owner-approved
   working note as provenance, never as exact demand, Naver-wide rank, traffic,
   velocity, readiness, or observed visibility. If the account signal is inaccessible
   or its scope is unverifiable, continue with dated public evidence and mark only
   Creator Advisor unavailable; an unauthenticated SPA shell is not trend evidence.
5. If no candidate is confirmed, state the evidence limit and use the best-supported
   current topic; ask only if no defensible candidate exists. Research the selected
   topic's claims and reuse the same sources for prose and diagram labels.
6. Choose an existing matching category; if history is unavailable, use the closest
   existing general category. Store the choice in the document's category field.
   The current drivers apply categories in the final publication settings dialog;
   do not open that dialog merely to make a draft appear categorized or claim the
   remote category is set. Never create categories automatically.

## Before drafting: mandatory compact brief

Apply the existing `workflow-playbooks.json` judgments in ordinary writing:
`question-reframing` identifies the reader task; `article-outline` orders the
questions and evidence needs; `claim-verification` checks exact claim-source
support; `topical-coverage-plan` chooses new vs refresh vs merge and one question
owner; `supporting-page-refresh` preserves distinct supporting intents; then
`article-draft` produces the shortest complete answer with proof. These are
mandatory judgments before drafting, not an optional full SEO audit.

The compact brief records the reader question, core answer, reader
applicability/conditions, sources with reference/as-of dates, cautions and
uncertainty, specific added value, and relationship to prior posts. Record the
new/refresh/merge decision and reason. If prior posts or inventory are unknown,
state the duplicate-intent limitation explicitly instead of claiming a new gap.
Assign one question owner and distinct related questions to supporting posts; do
not repeat the same keyword everywhere. Put the answer early and attach source
needs to the outline before composing prose.
Review a stable intent key against the actual prior question/answer scope, not title
similarity. Known same-key owners favor refresh; any merge needs separate review
and authorization, never automatic deletion or rewriting.

Backlog entries distinguish supplied observed search terms and reader questions
from autocomplete/trend hypotheses. Never invent volume, rank or verified demand.
Link roles are hub, distinct related question, or original evidence, each
relevance-reviewed rather than quota-driven. There is no default length floor,
link quota or FAQ quota; never infer thinness, readiness or ranking from length or
style scores. FAQ/structured data does not guarantee search exposure.

Use [editorial-evidence.md](editorial-evidence.md) for the claim ledger and optional
local `content_verify.py --evidence FILE` review. Nearby citations are heuristic,
not evidence of direct support. Missing or insufficient evidence permits an
**unreviewed draft**, never a publication-ready claim. Review completion and
publication readiness do not grant the editor's separate per-post approval.

Optional bounded local advisory command:

```text
<plugin-root>/scripts/autoseo run content_verify.py <draft.md> --workflow <approved-local-workflow.json> --json
```

Use [editorial-evidence.md](editorial-evidence.md) as the canonical **input contract**;
do not invent workflow fields or output fixtures. Local report validation is
separate from actual editor confirmation.
It is not permission, editor readback, save/publish proof, mandatory JSON ceremony
or a full-site audit for ordinary writing.

## Bounded result and owner-style sample

When asked to analyze successful, high-visibility or power-blogger style for a
specific blog, use one small read-only sample instead of inferring a platform-wide
ranking formula:

1. Define the target query, platform, language/market, device or result surface and
   observation time. Inspect **3–5 relevant public results** visible in that bounded
   result set and **3–5 relevant prior posts** from the owner's public blog or an
   owner-provided export. Prefer comparable intent and recent-enough articles; do
   not collect unrelated account data. If either side has fewer usable items, keep
   the smaller sample and state the limitation rather than broadening it silently.
2. For each public result, record its position only as `observed_position` within
   that exact query/device/surface/time, plus publication or update date and article
   age. Never call it a global Naver rank, durable exposure or causal success. For
   every sampled item, note answer/body rhythm, heading rhythm, image role and
   placement, whether material sources are visible, and uncertainty such as unknown
   personalization, promotion, history, exposure or update state.
3. Compare patterns under **KEEP / AVOID / UNCERTAIN**. KEEP only useful patterns
   supported by the bounded sample and editorial judgment, such as an answer-first
   opening, a concrete reader-benefit question, misconception correction, short
   mobile paragraphs, or images beside the section they explain. AVOID unsupported
   blanket claims, generic slide grids, hidden sources and decorative image padding.
   Put apparent performance effects, sample-age effects and exposure correlations
   in UNCERTAIN; an owner's recent view sample may inform relevance but cannot prove
   that a topic or layout caused visibility.
4. Produce a distinct, source-backed angle, outline and visual plan for this article.
   Abstract rhythm and functional image roles only. Do not copy competitor prose,
   titles, headings, art direction, photographs, screenshots or distinctive layout;
   do not retain competitor URLs or private/account metrics in distributable output.
   Creator Advisor remains an account-scoped shortlist signal under the rules above,
   never a public trend metric or a substitute for this public-result sample.

## Protection, local polish and semantic re-review

After the evidence-backed draft, follow [im-not-ai-polish.md](im-not-ai-polish.md):
research/evidence → draft → protection → finding-linked local polish → independent
semantic/fact re-review → Naver/platform output. Diagnose only concrete awkward
spans; keep already-natural prose. The existing authorized host may generate a
candidate under the small pinned im-not-ai rules; no model/API integration or
upstream runtime is invoked by `content_humanize.py`.

Record exact source-bound protected spans, an explicit proper-name inventory,
genre/register/voice and the semantic checklist before candidate generation.
Replay only finding-linked pinned substitutions. The gate freezes sensitive
lines and locations/multiplicity, not a set of numbers: units, dates, conditions,
tax/period/hypothetical basis, negation, certainty, quotations, URLs and needed
headings/lists/tables stay intact. Do not invent personal experience or remove
useful finance hedges and formatting as supposed style defects.

An independent reviewer compares the complete pair and evidence, covers every
edit/checklist item and binds original, candidate, protection and rules hashes.
The author may diagnose and draft, but an author's self-check is not independent
review. Missing/stale/uncertain review or unsupported changes hold the candidate
and select the original. Retain exact original/candidate, diff, rules and gate in
a fresh exclusive reversible local audit, without overwriting prior work.

Re-review/rebind P0 evidence for the selected text before readiness claims; the
polish gate proves neither source truth nor editor approval. Only the selected
draft enters the platform document. Upstream numeric deletion and uncertain
modality gates can be report-only; exit 0 or a low change rate never bypasses
this review. No authorship-detection, ranking or visibility guarantee.

## Body and visual deliverables

- Apply [blog-format.md](blog-format.md) once: new drafts use
  `layout_preset: "blog-centered"`, short centered prose, consistent H2/H3 styles,
  and left-aligned detail/source blocks. Explicit user styles win. Resolve the
  optional local presentation profile with `blog_style.py status`; the fallback is
  `balanced-editorial`, while a confirmed personal profile may refine the rhythm,
  image ratios and palette. Never force a personal profile onto another user or
  treat it as a ranking signal. Use `article-readable` for a requested left-aligned
  article; never force new defaults onto old drafts. Styled Tistory documents use
  `format: "auto"`/`"html"`.
- Length must be sufficient to answer the reader question; honor explicit user
  lengths. Count visible prose, headings, and lists; exclude title, markup, URLs,
  captions, alt text, and source ledger. Report the count after one final polish
  as informational only, never a generic hard minimum or a padding requirement.
  Use natural title and first-paragraph wording: no fixed density, no repetition
  quota. Headings answer distinct related questions.
- Use a specific title, an answer-first introduction, readable sections, practical
  examples/steps or evidence, and a useful ending. Attribute material claims with
  source links. Adapt the structure to the topic.
- For financial, housing, benefits or application posts, show the exact primary
  source, source/update date, checked-at date and current status. Add a compact
  action-decision grid covering `reader condition / decision / action / deadline or
  next check`; keep it left aligned. Distinguish an overall notice marked open from
  applicant-type eligibility and dates. Verify broker-, product- and applicant-type
  rules individually, refresh time-sensitive facts immediately before publication,
  and never turn one observed rule into a universal platform claim.
- Plan a representative header/hero and a supporting visual near the relevant
  prose. The latter may be an actual product/source photo or a topic-specific
  illustration; it need not be an infographic. Use a process diagram, comparison,
  timeline or decision tree only when the relationship is clearer visually. Do not
  force a summary grid or pad the image count when no useful second image exists;
  disclose an omitted required asset instead of inventing evidence.
- Load `autoseo-image-gen` only for assets being generated. Use the host's available
  image tool for a social-card hero (one short message plus a relevant visual,
  1:1 or 4:5 by default). Keep 16:9/4:3 editorial/photo options when they fit the
  purpose or user preference. Use the tool for illustrative diagrams,
  or a deterministic diagram/chart renderer when exact labels/numbers matter. Export
  diagrams as blog-supported image files; Mermaid/code alone is not an inserted
  visual. A 2:3 infographic master can be used when a vertical layout helps; adapt
  dimensions to the actual content and available output sizes.
- Prefer an image-led square cover when that is the owner's stated direction, plus
  supporting images with a clear section-level purpose and verified rights or
  provenance. Do not substitute a generic slide-grid cover, copy a public result's
  art/photo, or fabricate a platform, broker, product or application screenshot.
  Use a real, redacted screenshot only when the source and capture are authorized.
- Generate the actual assets and inspect them once before upload. Labels and numbers
  must match the sources; conceptual diagrams must match the article. Simplify or
  fix an incorrect image, and never fabricate data or treat a prompt as an image.
  If generation is unavailable, save the brief and report the missing asset.
- For default hero/explainer/OG assets, follow `autoseo-image-gen`'s
  `references/blog-quality.md`: one concise JSON brief with subject, visual direction
  and article context; visual-led social-card defaults, full-size/mobile
  inspection and six hash-bound visual checks. Clean does not mean a presentation
  slide. Preserve purposeful reference traits such as tactile covers or actual
  source photos without imposing them on every post. After one failed regeneration
  or an unavailable host tool, do not automatically replace imagery with a card.
  Local templates require an explicit card/steps choice. If a presentation profile
  is selected, copy its profile name into each brief's `style_profile`; otherwise
  use `balanced-editorial`. Declare all generated assets in `generated_images` with
  brief/review before editor handoff.
- Save images under the approved blog directory with descriptive filenames,
  dimensions, concise alt text, captions, and source/AI provenance where required.
  Preserve originals. Use local privacy derivatives for user photos as supported;
  do not send private pixels to an unapproved service.
- For Naver, use the hero as the first `photo` block with background `none`, followed
  by supporting image blocks near their related prose, not a stack of cards before
  the introduction. For Tistory, use local
  `media` entries with `image` blocks. Avoid guided title backgrounds, decorative
  choosers, and image-edit dialogs in the normal login-only flow. Use an explicit
  thumbnail selector only when supported; an in-body hero is not proof of a separately
  selected representative thumbnail. Upload each asset once and report placement.

## One visible session through save

Research, write, and prepare media before opening Playwright whenever public/context
information suffices. Reuse an early session if login was needed for author context.
Load only the matching `autoseo-naver-editor` or `autoseo-tistory-editor` skill.
For a ready document, use its compose helper. If a session is already open, continue
with that session's guarded driver/automation; do not call a second CLI that opens
another profile. Do not run `learn` as a separate prerequisite.

Serialize the finished article once. The driver consumes JSON and shipped decision
rules without per-click model calls. Use `plan <document>` only for a needed preview
and `capabilities` only for unfamiliar features. Do not reread the full document,
catalog, checkpoint, DOM or screenshots for each operation. Normal results are
compact JSON; unknown UI/guided choices return to the user.

The user handles login, 2FA, and CAPTCHA. Continue automatically when the editor is
ready. Detect control language from page/browser metadata; English UI never changes
Korean title/body language. Use Unicode `fill`/`insert_text` instead of physical key
spelling. Check the exact title once, with one scoped replacement if needed; preserve
body line breaks and tags. Never change the user's OS keyboard layout.

Validate the final document, show the compact article/media scope, compose, and save
once in the same session. Use only required media/text operations and the existing
content-integrity checks. Retain the fresh save acknowledgement and fingerprints,
report the result promptly, and leave the editor open for review. Do not close/reopen,
reload, repeatedly resave, or navigate elsewhere to test persistence. An unclear
upload/save stops for reconciliation; a local fixture pass cannot certify live UI.

Return actual save status, available draft link, character count, media placement,
chosen category (including whether applied or planned), and source ledger. Drafting
does not publish. If publication is later requested, resolve incomplete evidence
review, refresh expired facts, and obtain the exact per-post final-settings approval
required by the editor. Do not add a global hard gate to editor drivers; a saved
draft may remain explicitly unreviewed.

## One linked per-item handoff and review

Return one concise summary linking **question / owner / reviewed intent key /
new-v-refresh reason → source ledger → exact selected draft/evidence review →
only known editor outcome → supplied observations → next review date/reason**.
Include the actual media/category details above without duplicating a full audit.

Keep `draft`, `unreviewed`, `editorially-reviewed`, `local-save-reported`,
`actual editor-confirmed`, and `publication-confirmed` distinct. Model text and
supplied hashes are not proof of a real save or publication. Use actual fresh
editor acknowledgement only for editor-confirmed status and actual publication
confirmation only for publication-confirmed status. Ambiguous save/publication
remains `unknown`, never blindly retried; separate existing per-post authorization
still applies. Live-account qualification remains release-candidate, not certified
by local tests.

Reuse existing inventory advice, evidence validation, snapshots/drift,
search/citation comparisons and supplied Naver metrics validation. These are
available tools, not automatic account collectors. Optional `views`,
`search_visits`, `search_terms` are only supplied observations, not assumed
universally available. Preserve missing/null/0 distinctly; no estimates or effect
guarantees. Match scope/period/surface when comparing actual supplied observations.

Review on source/condition changes, discovered errors or newly unanswered reader
questions. Choose the next review date/reason for this topic; no date-only freshness
laundering, hard-coded review interval, scheduler, account collection or automatic
merge/delete/publish. A changed selected draft/evidence invalidates its prior review.
