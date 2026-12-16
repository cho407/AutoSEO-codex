# Editorial evidence for ordinary writing

Before drafting, reuse the existing `workflow-playbooks.json` judgments:
`question-reframing` (one reader question and an early answer), `article-outline`
(question dependencies and evidence), `claim-verification` (exact claim/source
support), `topical-coverage-plan` (new vs refresh vs merge and one question owner),
`supporting-page-refresh` (distinct related questions), then `article-draft`
(the shortest complete answer with proof). These are mandatory compact editorial
judgments, not an optional full SEO audit or a new workflow engine.

## Compact brief

Record the reader question, core answer, reader applicability/conditions, sources
with reference/as-of dates, cautions and uncertainty, specific added value, and
relationship to prior posts with a new/refresh/merge decision. Unknown history is
allowed only with an explicit limitation on duplicate-intent assessment. Assign one
question owner; related posts answer distinct questions instead of repeating the
same keyword everywhere. Answer the core question early.

Length must be sufficient to answer the question; honor explicit user lengths.
The body count is informational only, never a generic hard minimum. Use natural
title and first-paragraph wording, no fixed density and no repetition quota.

Insufficient inputs or evidence may be saved as an **unreviewed draft**, never
called publication-ready. Draft saving, evidence review, publication readiness,
and the editor's separate per-post approval are different states. The verifier
never grants editor approval and adds no global hard gate to editor drivers.

Reuse only a confirmed existing `writing_identity` profile's
`content_defaults.goal` and `voice.custom_instructions` for the user's allowed
topics and exclusions. One-off instructions are temporary, not a reason to save or
activate an identity/profile. Keep personal identifiers, private topic defaults,
and user-specific finance recommendations outside the distribution.

## Reader-value review

Apply these judgments to the existing compact brief and selected final text. This
is semantic editorial review, not a new score, schema or mandatory helper run.
`content_verify.py` evidence readiness covers declared claim review only; it does
not certify intent satisfaction or originality.

### Intent, title and added value

- State the reader's task and confirm that the body delivers the title's promise,
  including its limits. "Best", "latest", guaranteed results, amounts and claimed
  first-hand tests need matching evidence. Narrow an unsupported title and answer
  together; do not hide material conditions in a final disclaimer.
- Identify the contribution beyond source summaries: a reproducible calculation,
  a like-for-like comparison, an explained exception, an original observation or
  a useful decision path. Show the inputs, criteria or evidence. Copying,
  translation, synonym substitution, retitling and rearranging paragraphs alone
  do not establish originality.
- Separate sourced facts, supplied authentic experience and editorial inference.
  Never invent a visit, purchase, test, quotation, expertise or outcome to imitate
  a blogger. Without first-hand evidence, use a sourced explanation.

### Match the article type

Choose the dominant type and combine only where useful. These are choices, not a
required number of sections, images, tables or links.

| Type | Useful structure and review |
|---|---|
| Experience | Actual situation, observed process/result and limits; only supplied or verifiable first-hand material. Never adopt another author's experience as the writer's. |
| Comparison | Reader decision, explicit criteria, comparable dates/periods/costs and trade-offs; explain who each option fits and where evidence is incomplete. |
| Conditions/exceptions | Eligibility, exclusions, effective dates and actions for each reader; keep the decisive condition beside the benefit. |
| Calculation | Inputs/assumptions, formula, units/period, reproducible result and rounding; explain what the result does and does not imply. |
| Hub/overview | Scope, a useful map of distinct questions and real related resources; help navigation without cloning supporting articles. |

Retain the author's register and adapt rhythm, tables and images to that job. Do
not force every article into the same hook, checklist, FAQ, cover and conclusion
sequence merely because a style profile supplies an example.

### Sources, financial conditions and freshness

Inspect the original primary source for material changing claims. Record its
reference/effective date and the actual checked date; a snippet or nearby link is
not direct support. Today's review date does not make old information new.
Recheck a changed material source/condition before handoff.

For financial comparisons/calculations, preserve principal vs interest, base vs
maximum/promotional rate, qualifying conditions, eligibility/exclusions, caps,
fees, monthly vs annual amounts, term/holding period, pre/post-tax treatment,
percent vs percentage points, units/scales, rounding, and assumptions vs observed
values. Compare equivalent bases or explain the mismatch. An advertised annual
rate is not interest earned on every contribution for a full year; short-term and
annual products need explicit period treatment, not a rate-only winner. Do not
generalize a tax assumption or illustrative result to everyone.

### Final judgment and publication hold

Record a compact judgment with reasons and affected spans:

- **Reviewed:** reader task/title promise, concrete added value and material claim
  support reviewed on the selected text; no search guarantee or editor approval.
- **Revise:** evidence exists, but the answer, title, comparison basis or
  explanation needs a specific correction and renewed review.
- **Hold publication:** a material fact, current source, condition, calculation,
  claimed experience or essential title promise is unsupported, uncertain or
  unreviewed. Name the missing evidence and next verification action. An explicitly
  unreviewed draft may be saved, but a warning, citation count, style score or
  attractive layout does not resolve the hold. Do not hand it off as ready to
  publish. Publication authorization cannot substitute for fact review.

After existing im-not-ai polish, review the **selected** text and renew stale
draft/evidence bindings. Reuse the pinned integration and number, condition and
uncertainty protection. Do not download another runtime or call another service
for more aggressive rewriting. Cleaner wording creates neither original evidence
nor release from a publication hold.

### Official basis and observation limits

Primary guidance checked 2026-10-23:
[SEO starter guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide?hl=ko),
[people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content?hl=ko),
and [generative AI content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content?hl=ko).
These support useful original value, honest titles and accuracy review, without
a keyword, word, heading or image count recipe. The judgments above are AutoSEO's
editorial application, not Google's ranking weights. Recheck changing guidance
when needed.

Bounded blogger samples can inform topics, questions and functional presentation.
Record scope, age and uncertainty; varied forms and observed hashtag counts do
not prove causation or a universal quota. An unobserved tag field is unknown, not
zero. Keep owner/account data out of distribution and do not copy prose or
distinctive layouts. See [keyword-density.md](../../autoseo-content-brief/references/keyword-density.md)
for separate Google meta-keyword and Naver hashtag surfaces.

## Local EVIDENCE packet (version 1)

Use the existing helper; no dependency installation, network request or source
fetch is involved:

```sh
python content_verify.py /approved/local/draft.md --evidence /approved/local/evidence.json --json
```

The runtime wrapper is also supported:
`autoseo run content_verify.py /approved/local/draft.md --evidence /approved/local/evidence.json --json`.
The ordinary `verify(text)` / `extract_claims(text)` API and no-packet CLI retain
the old fields and default citation-gap threshold `0.4`. `verify(text,
evidence=packet)` opts in. Optional `as_of=date(...)` evaluates a dated local
snapshot; the CLI uses today's local date. A historical snapshot is not proof of
current readiness.

CLI exits: `0` for evidence readiness, `1` for incomplete/failed evidence review,
`2` for unreadable/malformed JSON input. Without `--evidence`, the old threshold
determines `0`/`1`, not publication readiness. A failed check remains a failed check
even though saving an unreviewed draft is permitted.

### Evidence input

The packet is `{"evidence": {"version": 1, "claims": [...]}, "review": {...}}`.
Omit `review` until actual review; the first run reports the two observed hashes
without granting readiness. Only the documented fields are accepted.

Every inventoried material claim requires:

| Field | Meaning |
|---|---|
| `id` | Stable editorial ID, letter followed by letters/digits/`_`/`-`, at most 64 characters; unique in the article. |
| `anchor` | `{"start": 0, "text": "Exact claim text"}`; zero-based Unicode character offset into the exact draft, not bytes. No normalization, trimming or fuzzy matching. |
| `primary_source_url` | Absolute HTTP(S) original-source URL with a structurally valid host/port; no embedded credentials, whitespace or malformed escapes. No fetching, DNS lookup, reachability or SSRF claim. |
| `source_kind` | `primary`; this is a declaration the reviewer must confirm, not an automatic classification. |
| `excerpt` | Actual relevant original-source excerpt, not a link, title, paraphrase or invented summary. |
| `reference_date` | ISO `YYYY-MM-DD` source reference/as-of date. |
| `effective_date` | ISO effective date, including future-effective rules when relevant, or explicit `not-applicable`. |
| `checked_date` | ISO date the source was actually checked, no later than today and no earlier than its reference date. |
| `conditions` | Reader applicability, exclusions and limitations; explicitly state when unrestricted. |
| `status` | `supported`, `unsupported`, `unknown`, `uncertain` or `stale`; only `supported` can be ready. |
| `quantities` | List of directly sourced draft/source quantity pairs; `[]` only when none apply. |
| `calculation` | Optional single transparent derived result, described below. Split multiple material results into separately identified claims. |

Inventory all important factual, causal, comparative and eligibility claims,
including prose the regex misses. No automatic regex-to-inventory coverage claim.
A genuinely claim-free draft can have `claims: []` only with an explicit reviewer
completeness attestation explaining why. An `EvidenceBundle` or citation ledger
can supply input, but does not supply semantic approval by itself.

### Reviewer attestation, bound to both inputs

`review` requires all of:

- `reviewer`: a local reviewer label, not a request to create a writing identity.
- `draft_sha256`: SHA256 of `text.encode("utf-8")`, including all whitespace and
  newlines exactly as read. No text normalization.
- `evidence_sha256`: SHA256 of the entire `evidence` object serialized with
  `json.dumps(evidence, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
  allow_nan=False).encode("utf-8")`. The `review` object is excluded to avoid
  circularity. `evidence_input_sha256(evidence)` exposes this same bounded helper.
  Object-key order is immaterial; list order and every evidence value matter.
- `reviewed_on` and `valid_until`: ISO dates chosen by the reviewer for this topic's
  freshness needs. Review must follow source checking; expired/future reviews fail.
  The software does not infer freshness or recheck changed source pages.
- `material_claim_inventory_complete: true` and a nonempty `inventory_note`:
  explicit attestation that all material claims and relevant numeric assertions
  were inventoried, with limitations addressed. Missing/uncertain completeness
  cannot be fixed by regex or a nearby citation.
- `claims`: exactly one review row per evidence claim ID, no omissions/duplicates.
  Each row has `id`, a substantive `note`, and explicit boolean decisions:
  `primary_original_source`, `direct_support`, `applicability`,
  `context_and_calculations`.

The reviewer must read the original material and attest that the excerpt directly
supports the **exact anchored claim**, its scope, current/effective dates, reader
conditions and limitations. The numeric checklist includes inventory completeness,
units/scales, percentage vs percentage points, periods, tax treatment, assumptions
vs observed values, formula meaning, rounding, and whether any `not-applicable`
context is justified. Uncertain decisions remain incomplete (`null`/missing);
negative decisions (`false`) can finish a review but prevent readiness. Never
stamp positive decisions automatically from citations, URLs, hashes or arithmetic.

Changed draft text **or any evidence input** invalidates the old review, even if a
claim's nearby link remains unchanged. Re-review the affected semantics and the
inventory, then record a new attestation bound to both observed hashes. Hashes
detect stale local review, not reviewer identity or honesty; these are not digital
signatures, permission tokens or proof of source truth.

### Anchored quantities and context

A `quantities` item is `{"draft": quantity, "source": quantity}`. Each quantity is:

```json
{
  "anchor": {"start": 0, "text": "100만원"},
  "value": "100",
  "unit": "만원",
  "context": {
    "period": {"start": 0, "text": "월"},
    "tax_basis": {"start": 0, "text": "세전"},
    "value_basis": {"start": 0, "text": "가정"}
  }
}
```

This fragment illustrates fields, not valid overlapping offsets. Draft quantity
and context offsets are relative to the **claim text**; source quantity and
context offsets are relative to the **excerpt**. Every anchor must match exactly.
The numeric token, its full unit and its declared decimal value must agree. Units
cannot begin with digits or numeric punctuation to borrow part of a number.
Neither claim nor quantity anchors may hide a numeric prefix or cut `%` from
`%p`; a substring of a larger number cannot stand in for the result.
Each context axis is an exact anchor or the literal `not-applicable`; missing
material context requires review and cannot be silently guessed.

Direct pairs must have equal normalized values, unit dimensions and all three
context axes. `원`/`KRW`, `만원`/`만 원` and `억원`/`억 원` normalize by 1/10,000/
100,000,000. `%`/`percent` is distinct from `%p`/`percentage points`.
Context aliases include `월`/`monthly`, `연`/`annual`, `세전`/`pre-tax`,
`세후`/`post-tax`, `가정`/`assumption`, `실제`/`actual`. Other unit/context labels
are compared literally, not interpreted. This remains usable for nonfinancial
quantities; it is not a universal financial or dimensional-analysis engine.
Conversions/derived quantities belong in an explicit calculation plus semantic
review, not a falsely equal direct pair.

### Transparent calculations

`calculation` requires:

- `inputs`: 1–16 named quantities anchored to the actual source excerpt, using
  letter-led variable names (letters/digits/underscore, at most 32 characters).
- `formula`: at most 256 characters; decimal literals, named inputs, parentheses,
  unary `+`/`-`, binary `+`, `-`, `*`, `/` only. Every input must be used; no unknown
  names, calls, attributes, subscripts, power, Python execution or arbitrary unit casts.
- `expected`: decimal string, in the displayed result's unit.
- `result`: quantity anchored inside the exact draft claim, including context.
  Its declared value must equal `expected`; metadata saying `100` cannot validate
  a draft result of `10000`.
- `rounding`: `{"places": 2, "mode": "half-up"}`; places 0–12, mode `half-up`,
  `half-even`, or `down` (toward zero). Convert to the result's display unit first,
  then round once at the end and match `expected` exactly.
  No tolerance field is supported; negative or other tolerance records fail.
- `context_note`: explicit explanation of input/output units, period/tax/value
  bases and any conversion, assumptions and remaining uncertainty.

Formula unit convention:

- Monetary inputs normalize to base KRW before arithmetic: `1만원` means `10000`,
  not `1`, and `1억원` means `100000000`. Mixed monetary display scales are
  compatible. The result converts back to its declared display scale **before**
  rounding: input `10000원`, formula `base`, result `1만원` passes; input `1만원`,
  formula `base`, result `1원` fails. Do not multiply/divide by 10000 merely to
  change the output label.
- `%`/`percent` inputs are typed fractional rates: `5%` means `0.05` in a formula.
  `amount * rate` applies that rate without another `/ 100`. Dividing equal-unit
  quantities produces a dimensionless ratio: `part / whole` with inputs `1만원`
  and `40000원` yields `0.25`, displayed as `25%`. Do not add `* 100` for a percent
  result; conversion to displayed percent already multiplies by 100.
- `%p`/`percentage points` remain a separate dimension, in displayed points:
  `2%p * 2` yields `4%p`, not `4%`. Neither percentages nor percentage points
  can become currency by relabeling a result. Rate subtraction does not
  automatically become a percentage-point result.
- Other anchored unit labels are literal dimensions with scale 1. Addition and
  subtraction require matching dimensions. A literal-only constant expression
  may take its other operand's unit at that addition/subtraction, in the formula's
  normalized convention: `amount + 2` adds 2 KRW even if `amount` was in 만원;
  `1 - rate` subtracts a fractional rate from 1 (100%). A ratio derived from
  quantities is **not** such a constant and cannot be added to currency.
- Multiplication/division by dimensionless constants or derived ratios preserves
  the quantity's dimension. Fractional percentage rates can scale other rates
  and non-point quantities. Dividing matching dimensions produces a ratio.
  Products of two other dimensional quantities, inverse units, incompatible
  division, and rate/percentage-point mixing are unsupported and block readiness,
  even if later operations could cancel their units. Ratios can be scalar factors
  or percent results, not arbitrary dimensional results.

Explicit monthly/annual factors such as `monthly_amount * 12` or
`annual_amount / 12` are allowed. Period/tax/value bases are anchored and must be
explained in `context_note` and explicitly reviewed; arithmetic does not establish
that a rate, tax rule or annualization is applicable. The checklist is separate
from arithmetic results. Use a sourced direct pair for non-derived values rather
than detached calculations.

Bounds: decimal **strings**, no booleans/floats/NaN/Infinity/exponent notation;
at most 18 integer and 12 fractional digits. Arithmetic uses a local 40-digit
Decimal context, at most 64 AST nodes and 12 nested evaluation nodes; nonzero
intermediates must stay within `1e-24`–`1e24`. The 256 KiB JSON input is bounded to
128 claims, 32 direct quantity pairs per claim, 16 nesting levels and 8,192 values.
Malformed records, invalid dates/URLs, duplicate JSON fields and unsafe expressions
fail closed.

### Results and limitations

- Existing `claims`, `claim_count`, `uncited_count`, `uncited_ratio` remain.
  `has_citation` only reports nearby marker presence; `citation_check: "heuristic"`.
- `factual_verification: false` and `source_truth_checked_by_software: false` always:
  software validates local structure/arithmetic and recorded attestations, not
  source truth. No network freshness, excerpt authenticity or coverage guarantee.
- `evidence_review` separates `validation_errors`, `review_errors`,
  `readiness_issues`, observed hashes and per-claim calculation results.
- `review_complete` requires valid inputs, complete bound attestations and current
  dates; a completed negative/unsupported review can still have `ready: false`.
- `ready` means this local editorial packet has no unresolved blockers. Missing,
  uncertain, stale or unsupported evidence cannot be ready. It is neither an
  automatic publishing action nor proof of correctness.
- `draft_saved_permitted: true` permits an explicitly unreviewed draft independently.
  `editor_approval: "not_granted"` always; obtain fresh, separate per-post approval
  through existing editor rules. No global hard gate is added to editor drivers.

### Synthetic first-run example

Not real product data. For the exact draft `Synthetic tool supports offline export.`
(no trailing newline), this unreviewed packet is runnable and intentionally returns
exit `1`, observed hashes, `review_complete: false` and `ready: false`:

```json
{
  "evidence": {
    "version": 1,
    "claims": [{
      "id": "synthetic-export",
      "anchor": {"start": 0, "text": "Synthetic tool supports offline export."},
      "primary_source_url": "https://example.org/synthetic-original-documentation",
      "source_kind": "primary",
      "excerpt": "Synthetic tool supports offline export.",
      "reference_date": "2026-10-20",
      "effective_date": "not-applicable",
      "checked_date": "2026-10-21",
      "conditions": "Synthetic illustration only; not real product evidence.",
      "status": "unknown",
      "quantities": []
    }]
  }
}
```

Only after actual source/inventory/applicability review may an editor record
supported status and a fully populated, hash-bound `review`. The example.org URL
and excerpt are fixtures, not a real verification or a publication recommendation.

## Authorized LOCAL question inventory

Opt in only with a supplied local inventory of posts the user permits you to
compare. No collection, scraping, account access, URL fetching, publication,
privacy change, deletion or merge is performed. Authorization is a declaration,
not a permission token or containment boundary. Do not substitute recent titles,
title similarity, or same-document bigrams for question/answer history.

```sh
python plugins/autoseo/scripts/content_verify.py --inventory /approved/local/inventory.json --question /approved/local/question.json --json
```

The runtime equivalent is
`autoseo run content_verify.py --inventory /approved/local/inventory.json --question /approved/local/question.json --json`.
These advisory modes do not read a draft or combine with `--evidence`. They always
emit JSON; `--json` is accepted for consistency. Inputs are bounded local UTF-8
JSON files (256 KiB each); duplicate JSON fields and nonstandard numeric constants
are rejected. All fields below are required; unknown fields fail validation.

`question.json` (synthetic illustration, not a real blog record):

```json
{
  "reader_question": "카드 총사용액이 기준을 넘었는데 왜 전월 실적은 부족한가요?",
  "question_key": "recognized-spend",
  "key_reviewed": true,
  "topic": "synthetic-card-terms",
  "scope": "permitted synthetic posts"
}
```

`inventory.json`:

```json
{
  "authorized": true,
  "coverage": "complete",
  "scope": "permitted synthetic posts",
  "period": {"start": "2026-01-01", "end": "2026-10-21"},
  "as_of": "2026-10-21",
  "posts": [{
    "id": "spend-owner",
    "url": "https://example.org/synthetic/posts/spend-owner",
    "title": "인정 실적과 사용액의 차이",
    "reader_question": "결제는 많이 했는데 인정 실적이 왜 모자라죠?",
    "answer_summary": "총사용액에서 실적 제외 항목을 차감하여 판단합니다.",
    "topic": "synthetic-card-terms",
    "question_key": "recognized-spend",
    "key_reviewed": true,
    "source_as_of": "2026-10-20",
    "update_state": "refresh-needed"
  }]
}
```

In production, supply the actual authorized post URLs and source dates, never
fabricated example.org links. URL validation is structural only; software cannot
establish reachability, ownership, source authenticity or permission.

- `coverage`: `complete`, `partial`, or `unknown`, explicitly declared for the
  stated `scope` and inclusive post-coverage `period`. `as_of` is the inventory
  snapshot date, not the oldest/latest source date. Dates use `YYYY-MM-DD`, with
  `period.start <= period.end <= as_of <= today`. Unknown period endpoints or
  `as_of` may be `null`; comparison then remains limited/uncertain.
- `scope`: a reviewer-chosen scope label, matched exactly to the proposal, not a
  software interpretation of account/site coverage. `new` is bounded to that
  supplied scope, coverage period and snapshot, never a global “no duplication”.
  An older snapshot is not automatically current; the reviewer must decide
  whether its time coverage is sufficient before using the advice.
- `posts`: at most 256, with unique stable `id`s. Each has a supplied URL, title,
  reader question, answer summary and topic. IDs/question keys use the same
  letter-led, at-most-64-character format as evidence claim IDs.
- `question_key` and `key_reviewed`: a human-reviewed stable intent key and an
  explicit boolean. A key may be `null` only when unreviewed. Review the actual
  question, answer scope and distinctions; do not generate keys from titles.
- `source_as_of`: source reference date, or `null` when unavailable.
  `update_state`: `current`, `refresh-needed`, or `unknown`. Known source dates
  cannot follow the inventory snapshot. No freshness interval is inferred.

`advise_question_inventory(question, inventory=None, as_of=date(...))` returns:

- `refresh`: prioritize reusing the supplied existing question owner when both
  keys are reviewed and equal within the same scope, even after retitling or
  paraphrasing. Known-owner
  advice may coexist with incomplete history; inspect `uncertainty` and
  `comparison_complete`, not just the decision.
- `new`: only for a distinct reviewed key against a complete, same-scope, dated
  inventory with reviewed post keys and known source dates/update states.
  `related_links` contains only supplied distinct-key posts with the same supplied
  topic label; manually confirm their relevance before linking.
- `uncertain`: absent/malformed inventory, unreviewed keys, unknown coverage,
  scope/time/source gaps, conflicting keys for the same normalized question, or
  multiple existing owners. `owners` may identify candidates needing review.
  Normalization is NFKC, case-folding, whitespace folding and trailing question/
  exclamation punctuation removal, never semantic similarity.
- `owners` and `related_links` include supplied URLs, answer summaries,
  `source_as_of` and `update_state` so the advisory exposes refresh needs.
  `validation_errors` identifies malformed inputs; `uncertainty` records known
  limits. `semantic_comparison_by_software: false`, `action: "advisory_only"`.

CLI exits: `0` for `new`/`refresh` advisory (not publication readiness), `1` for
uncertain comparison, `2` for malformed/unreadable input. A known-owner `0` does
not imply complete coverage. No mode deletes, merges or selects a publication
action; any merge judgment needs separate review and authorization.

Concept reference: question brief, evidence and new-vs-refresh judgments from
[`fire-your-seo-agency`, `references/content.md`](https://github.com/leopard627/fire-your-seo-agency/blob/5f7249f7eff119703f2a509d0dc5e21b7b3ccc4c/references/content.md),
reviewed SHA `5f7249f7eff119703f2a509d0dc5e21b7b3ccc4c`. This is not a transfer of
full-site infrastructure or ranking claims. For Naver, do **not require** an
owned website, sitemap, canonical, 301, robots, JSON-LD, IndexNow, meta controls,
or cross-posting. Evidence/inventory review also does not replace whole-manuscript
review and polish using a separately reviewed, pinned editorial reference.

## Optional supplied Naver metric record

Use only real observations explicitly supplied by the user, if available. This
helper never collects metrics, integrates an account, or assumes that Naver
exposes these fields for every user.

```sh
python plugins/autoseo/scripts/content_verify.py --naver-metrics /approved/local/metrics.json --json
```

API: `validate_naver_metrics(record, as_of=date(...))`. Required fields are
`period`, `source` (nonempty provenance description of the supplied Naver
analytics/export/manual record), `recorded_on`, and `basis: "observed"`.
Only optional `views`, `search_visits` and `search_terms` are accepted:

```json
{
  "period": {"start": "2026-10-01", "end": "2026-10-20"},
  "source": "Synthetic illustration of a supplied Naver analytics record; not real observations",
  "recorded_on": "2026-10-21",
  "basis": "observed",
  "views": 0,
  "search_visits": null
}
```

Replace that synthetic provenance and values with actual supplied observations
before using the format operationally. Inclusive ISO dates must satisfy
`start <= end <= recorded_on <= today`. Views/search-origin visits are
nonnegative integers or `null`; booleans, floats, numeric strings and negative
values fail. Search terms are a list of up to 256 supplied nonempty strings, or
`null`; term-level estimated demand/counts are not supported.

Output preserves provided values in `metrics`; omitted fields remain omitted.
`availability` distinguishes `available` (including `0` or an explicitly observed
empty term list), `null`, and `missing`. No missing observation becomes zero.
`valid` means the record has valid local structure/provenance declarations, not
verified analytics or a successful content outcome. `provenance_verified_by_software`
is always `false`. Missing record or malformed/imputed/inferred/out-of-scope
metrics produce `valid: false` and `validation_errors`, with no partial metrics.
Unknown fields such as impressions, CTR, rank and exact search demand are rejected,
not calculated. No demand, search visibility or content success is inferred from
views, article count, style scores, or successful record validation.
CLI exits `0` for a valid supplied record, `2` for input/validation errors.

## Optional local editorial operating report (version 1)

`advise_editorial_workflow(text, workflow, as_of=date(...))` joins the existing
`verify(text, evidence=packet)`, question-inventory advice and Naver metric
validation. This opt-in report reads supplied declarations, not accounts or
sources. The function performs no filesystem/network/process access or writes;
the CLI reads the draft and one bounded local JSON file and writes only stdout.
No collector, scheduler, persistent history, editor action or global gate is added.
The packet is neither a permission token nor semantic truth proof.

```sh
python plugins/autoseo/scripts/content_verify.py /approved/local/draft.md --workflow /approved/local/workflow.json --json
```

Runtime equivalent: `autoseo run content_verify.py <draft> --workflow FILE`.
The draft can be `-`/stdin. This mode always emits JSON; `--json` is optional.
Do not combine `--workflow` with `--evidence`, `--inventory`, `--question` or
`--naver-metrics`: their payloads belong inside the workflow instead. Existing
APIs and CLI modes retain their behavior. The CLI evaluates today's local date;
API `as_of` is a dated snapshot, not current-source verification.

### Exact input

Only the fields below are accepted. Required top-level fields: `version: 1`,
`item`, `question`, `next_review`. Optional fields: `inventory`, `evidence`,
`demand`, `changes`, `editor_outcome`, `observations`.

| Field | Version-1 shape and limits |
|---|---|
| `item` | `{"id": "offline-export", "platform": "naver-blog"}`; optional `url`, an absolute HTTP(S) URL without credentials. Stable `id` uses the existing letter-led, at-most-64-character identifier format. `platform` is exactly `website`, `naver-blog` or `tistory`. No account/ownership claim is inferred. |
| `question` | The existing five-field payload: `reader_question`, `question_key`, `key_reviewed`, `topic`, `scope`. Text fields at most 2,000 characters. The reviewed key identifies intent, not the title; an unreviewed/null key cannot be ready. The exact `scope` label also binds observations. |
| `inventory` | Existing authorized LOCAL inventory above, or absent/null. Reuses existing `new`/`refresh`/`uncertain` decisions, owners, coverage/date limits and related candidates. |
| `evidence` | Entire existing EVIDENCE packet (`evidence` plus optional `review`), or absent/null. Uses the exact supplied draft and existing hash-bound verdict without inventing review. |
| `next_review` | `{"date": "2026-11-02", "reason": "Caller-chosen source review"}`. Both fields required; each may be `null` for explicitly unknown. Non-null reason: 1–2,000 characters. Date: ISO `YYYY-MM-DD`, past/today/future accepted. No default interval or job. |
| `demand` | Optional list, at most 64 entries, each exactly `{"kind": ..., "text": ..., "source": ..., "date": ..., "scope": ...}`. Text/source/scope: nonempty, at most 2,000 characters each. Date: ISO no later than the evaluation date, or `null` for unknown. |
| `changes` | Optional list, at most 32 **unresolved** entries, each exactly `{"kind": ..., "reported_on": ..., "note": ...}`. Kind: `source_change`, `condition_change` or `discovered_error`; ISO reported date no later than evaluation; note nonempty, at most 2,000 characters. |
| `editor_outcome` | Optional object with exactly `state`, `draft_sha256`, `confirmed`, `reported_on`. State: `unknown`, `draft_saved`, `published` or `not_saved`; SHA: lowercase 64-hex or `null`; confirmed: explicit boolean; reported date: ISO no later than evaluation or `null`. This confirms only the caller's declaration. |
| `observations` | Optional object with optional `baseline` and `current`. Each supplied entry has exactly `item_id`, `scope`, `valid_until`, `record`; entries cannot be null. Item ID uses the stable-ID format, scope is nonempty text up to 2,000 characters, valid-until is ISO or explicit `null`. Record is the existing supplied Naver metric record above. |

All nested existing schemas keep their own limits. The **whole** workflow packet
is bounded to 256 KiB, 8,192 JSON values and 16 nesting levels. Duplicate JSON
fields, unknown fields, non-JSON objects, floats/NaN/Infinity and malformed types,
dates or URLs fail validation. Counts use integers, not booleans or strings.
Drafts must be nonempty and at most 20 Mi characters in the API/stdin; file reads
retain the existing 20 MiB limit. No normalization precedes draft hashing.

### Interpretation and state boundaries

- `valid` means local declarations satisfy the schema; inspect
  `validation_errors`. It never means true evidence, authenticated provenance,
  sufficient inventory coverage or SEO success. `seo_success` and comparison
  `effect` are always `not_assessed`; `action` is always `advisory_only`.
- `draft_sha256` is SHA256 of the exact UTF-8 draft. `evidence_review` retains the
  existing evidence hashes, validation/review errors and support issues.
  `review_complete` and `evidence_ready` are the existing verifier's verdict.
  `ready` additionally requires valid workflow input, reviewed question identity,
  no unresolved changes and no due/overdue next review.
- No inventory yields `inventory.decision: uncertain`, never “duplication-free”.
  Evidence readiness alone does not settle history: `review_needed` also flags
  uncertain/incomplete inventory or an unknown next-review date. These advisory
  coverage/planning limits do not erase a completed evidence review.
- `draft_saved_permitted: true` permits an unreviewed draft, not an observed save.
  `editor_approval: not_granted` always. Nothing changes existing native editor,
  formatting, fresh-save checks or separate exact per-post publication approval.
  Missing outcome gives `state: unknown`, `binding: missing`. Mismatched/missing
  SHA, unconfirmed outcome, unknown state or unknown reported date stays
  `unknown`/`unbound`. Only an exact SHA, explicit confirmation and known date
  yield `reported_draft_saved`, `reported_published` or `reported_not_saved`
  with `binding: exact_draft_declaration`. Even then `readback_verified` and
  `application_approval_verified` remain false. Never present it as actual saved/
  published success or use it to override missing/stale evidence.
- Demand output keeps separate `observed_search_term`, `reader_question`,
  `autocomplete_suggestion` and `trend_hypothesis` lists. Source/date/scope are
  preserved; `scope_matches_item` reports exact label matching, not relevance.
  A hypothesis or autocomplete suggestion is not an observed search term.
  No volume, demand estimate, ranking, prioritization or population inference
  is calculated. Metric search terms remain supplied observations, not an
  automatic keyword plan.
- Every listed change stays `unresolved`, even after renewed hash-bound evidence
  review. An unchanged URL/date/evidence hash cannot clear a declared source or
  condition change. Resolve the actual issue and re-review before the caller
  removes its declaration from a later packet; software neither observes nor
  proves resolution. Absence of a declaration does not prove unchanged sources.
- `next_review.status` is `overdue`, `due`, `planned` or `unknown`; `scheduled`
  is always false. An unknown reason remains null, not a fabricated rationale.
  `review_status: source_changed` highlights source/condition declarations;
  otherwise `review_needed`/`ready` describes local review, never performance.
- Keep each supplied owner as an existing-owner candidate, and `related_links`
  as unverified **distinct-question** candidates. Review destinations and intent
  before linking. Label intended roles in the brief: **hub** for navigation,
  **related question** for a distinct answer, **source** for direct evidence.
  One role does not prove another; no link quota is imposed.

### Observation binding and comparison limits

Each observation's `item_id` and `scope` must exactly match this item and question
scope for comparison. Mismatched records remain visibly unbound, not silently
attributed to the article. The supplied `valid_until` must not precede
`record.recorded_on`; null means unknown freshness. `within_declared_window` or
`expired` describes only that caller-chosen window, never current analytics truth.
There is no fixed freshness interval.

`record` reuses `validate_naver_metrics`: only observed views, search-origin
visits and search terms; missing/null/zero remain distinct. Absent baseline/current
records stay null; omitted metrics stay omitted. No impressions, CTR, rank,
imputed observations or unsupported fields.

`comparison.comparable` requires both valid records, exact item/scope matches,
both within their declared windows, equal nonempty sets of available non-null
fields, and equal-length inclusive dated periods with baseline ending **before**
current begins. Otherwise `limitations` names the gaps and `fields` stays empty.
The report preserves valid observations even when comparison is limited; it
derives no changes/percentages, causal effects or automatic actions.

### Platform applicability, not a technical pass

`applicability` is advisory, never a mandatory content gate. `website` controls
(robots/sitemap/canonical/301/JSON-LD/IndexNow) require confirmed authority and
actual implementation access; a URL does not establish either. For `naver-blog`
they are `not_applicable_as_content_gate`, **not pass** and not required.
For `tistory`, robots/sitemap are platform-managed; canonical/JSON-LD may depend
on theme/platform access, 301 is platform-limited, and IndexNow needs verified
support and authority. Do not promise all users can change these controls.
Supplied public crawl observations can still matter on any platform, but none
are collected here. Native Naver/Tistory editor and formatting/review rules
continue on their own platform; a website needs its actual site-specific process.

Workflow CLI exits: `0` for local `ready`, `1` for an otherwise valid report not
ready (including missing, mismatched, expired or negative evidence review),
`2` for malformed/unreadable/oversized input or validation errors. A `0` can still
have inventory/planning/comparison limitations: inspect them; it is not approval,
an external outcome or a successful performance result.

### Runnable SYNTHETIC NONFINANCIAL first run

Save this packet as an approved local `workflow.json`, not in the distribution.
It intentionally contains **no claimed real observations or source evidence**:

```json
{
  "version": 1,
  "item": {"id": "synthetic-offline-export", "platform": "naver-blog"},
  "question": {
    "reader_question": "How does the synthetic tool export offline?",
    "question_key": "offline-export",
    "key_reviewed": true,
    "topic": "synthetic-documentation",
    "scope": "SYNTHETIC NONFINANCIAL offline-export documentation only"
  },
  "next_review": {"date": null, "reason": null}
}
```

```sh
printf '%s' 'SYNTHETIC NONFINANCIAL offline-export documentation draft; unreviewed.' | python plugins/autoseo/scripts/content_verify.py - --workflow /approved/local/workflow.json --json
```

Expected exit `1`: `ready: false`, inventory uncertain, observations null, editor
outcome unknown and approval not granted. Replace only with genuinely supplied
data and actual independent editorial decisions; do not manufacture an attestation.
Reuse confirmed `writing_identity` `content_defaults.goal`/
`voice.custom_instructions` via the existing questions/show/validate/save/reset
flow when authorized. This report adds no profile manager and never saves personal
values. Keep private identities, topic/exclusion defaults, source packets, draft
files and analytics outside distributed source; the synthetic corpus is not a
product default. Running the report performs no external/account action.

## Fixed synthetic evaluation boundary

`tests/fixtures/editorial_evaluation.json` contains exactly 20 distinct Korean
reader intents: ten life-finance and ten stock-knowledge questions. Each has a
core answer, conditions/cautions, synthetic excerpt with date/example.org URL,
added value, prior-post relation and fixed mutations. Every source is explicitly
`synthetic-unsupported`; these are neither verified source excerpts nor ready
manuscripts, real product terms, actual tax rules or saved user defaults.

Corpus count/domain checks are structural only. Separate mutation tests execute
the real evidence/inventory APIs: wrong Korean units, context mismatches and
arithmetic are rejected mechanically; retitled/same-reviewed-key questions reuse
the owner. Unsupported claims, unrelated nearby sources, lost eligibility/numeric
context, hardened modality and policy drift use explicit negative semantic
reviewer decisions bound to the actual mutated draft/evidence. Those decisions
are recorded synthetic review, **not automatic semantic detection**. Old hashes/
anchors also detect stale review after deletions, but regenerated evidence still
requires material-claim completeness and context review.

Stock buy/sell/hot-stock/price-target exclusions in these cases come only from
explicit synthetic **per-article user policies**, including an implicit drift
case that lexical checks would miss. There is no universal product finance ban.
The regression set cannot establish source truth, complete semantic correctness,
natural Korean manuscript quality, actual Naver performance or whole-manuscript
publication readiness. Keep draft saving and the separate exact per-post editor
approval gate unchanged.
