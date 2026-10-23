# Finding-linked local polish

## Order and authority

Research/evidence → draft → protection → finding-linked local polish → independent
semantic/fact re-review → Naver/platform output. Preserve the original throughout.
Only the **selected** text goes to platform formatting; a held candidate never
replaces the original. An original retained on hold may still be an unreviewed
draft; selection is not factual verification or publication readiness.

The small MIT adaptation in `third_party/im-not-ai/rules.json` pins official
im-not-ai commit `b37e0206d31fffd9149bf57168d4d62eb2086bee`, reviewed source hashes,
and upstream A-3/A-8 rule IDs. The full notice and adaptation history are beside
it. This is not the upstream runtime, a new provider, or an authorship detector.
No model, network, installation or global registration is performed by the helper.
The existing authorized host supplies an optional candidate only for diagnosed
awkward spans. Never rewrite a whole manuscript to satisfy a style quota.

## Two distinct paths

`content_humanize.py <draft> --language ko --tone professional --json` retains the
existing `humanize(text, language=..., tone=...)` result/API. Small Korean
morphological replacements run outside URLs, direct quotes, inline/fenced/indented
code, HTML code/pre blocks, headings, blockquotes, lists and tables. No global
space normalization occurs. Existing English `delve into` → `explore` cleanup
remains outside protected or sensitive lines. Broader English substitutions are **suggestions**
(`suggestions`, `automatic: false`), not automatic rewrites. Existing result keys
remain; diagnostics do not establish semantic quality or factual truth.

Optional candidate mode, using the existing runtime wrapper:

```text
<plugin-root>/scripts/autoseo run content_humanize.py draft.md --candidate candidate.md --protection protection.json --review review.json --audit-dir /approved/work/new-polish-audit --json
```

All files must be UTF-8. Candidate-mode file input preserves exact newline bytes;
use a file, rather than terminal stdin, when byte-exact CRLF retention matters.
The audit's parent must already exist and its path must contain no symlinks or
`..`. Choose a **new** leaf directory for every attempt. Keep personal drafts and
audits outside the distribution repository in owner-approved working storage.
Audit retention requires POSIX no-follow, directory-relative file operations;
unsupported platforms fail closed before adoption, rather than weakening guards.
`--rules FILE` accepts only the exact pinned rule artifact, not arbitrary rules.
`--output FILE` writes selected text using the helper's existing no-overwrite
default. `--json` emits the full decision instead of writing `--output`.

Exit codes: **0** adopted/unchanged; **1** held (selected original still returned
and audited); **2** input/audit I/O or command error (no adoption result).
Missing/unreadable review JSON holds. A candidate without protection/audit arguments
is a command error. Audit failures are errors, never permission to skip retention.

## Protection packet, version 1

Create this inventory **before** generating a candidate. Offsets are Python
Unicode character offsets in the exact original, not UTF-8 byte offsets. Hashes
are SHA-256 of exact UTF-8 text. Reuse P0 evidence claim IDs/source ledger bindings;
do not confuse a protected draft fact with a verified real-world fact.

| Field | Required value |
| --- | --- |
| `version` | Integer `1` |
| `original_sha256` | Exact original text hash |
| `author` | Candidate author's nonempty identifier, not a private saved identity |
| `genre`, `register`, `voice` | Explicit nonempty invariants for this draft |
| `protected_names` | Explicit list of exact product/person/organization/technical names; `[]` only after direct inventory |
| `name_inventory_note` | How names were inventoried, including any uncertainty |
| `anchors` | List of `{start, text, source}` exact protected spans; `source` binds a P0 claim/source, synthetic evidence, or explicit author-voice constraint |
| `semantic_checklist` | Nonempty draft-specific invariant notes under **every** key below |
| `findings` | Only proposed edits, each `{id, rule_id, start, before, after, reason}` |

Finding IDs must be unique; spans must match and not overlap. Each `before/after`
pair must be an exact substitution from its pinned rule ID. A-3 permits only
`에 있어서` → `에서`; A-8 permits only `되어집니다` → `됩니다` or `되어지는` → `되는`.
These forms are **not automatically appropriate**: the contextual reason and
independent semantic review must justify each use. The candidate must equal an
exact replay of all listed edits. No unlinked additions, removals, reordering,
whole-sentence rewriting or arbitrary replacement can pass.

The gate also freezes sensitive **whole lines**, in both original and candidate:
numbers/units/dates; recognized negation, conditional, exclusion, modality and
certainty markers; explicit names; URL/quote/code/Markdown structures. It compares
a location-bound multiset, not a set: duplicate occurrences, added facts and
numbers swapped between clauses cannot be disguised by equal token inventories.
An edit outside a line may shift a later exact anchor by only the replayed edit
length delta. An edit intersecting a protected anchor is held regardless of review.
Automatic discovery is incomplete, especially for proper nouns and implicit
conditions. Inventory those explicitly; if uncertain, do not propose an edit.

Required semantic checklist keys:

- `answer_sufficiency`: same reader question, direct answer and evidence scope.
- `facts_units_dates`: quantities, units, dates, formulas, rounding and source support.
- `clause_bindings`: which entity/condition/period each value or claim belongs to.
- `conditions_exclusions`: applicability, exclusions, tax/time/hypothetical basis.
- `negation_modality`: polarity, obligations, possibility and certainty unchanged.
- `names_quotes_urls`: exact named entities, citations, direct quotes and links.
- `no_invented_experience`: no new firsthand use, receipt, outcome or authority claim.
- `genre_register_voice`: genre, honorific level and author voice in both directions.
- `structure`: needed headings, lists, tables, indentation and paragraph function.
- `naturalness`: the diagnosed local awkwardness is improved; already-natural prose remains.

## Independent review packet, version 1

The reviewer reads the **complete original and candidate**, evidence, protection
and pinned rules, not just a diff or automated pass. Do not turn finance hedges
into promises, a hypothetical example into an actual outcome, or annual pretax
into monthly aftertax. Check important nonnumeric claims and implicit scope too.

Required fields:

- `version: 1`, `decision: "accept"`, `independent: true`, nonempty `reviewer`.
  Reviewer must differ from `author`; a changed label does not make self-review
  independent. No independent review available → hold, retain original.
- `original_sha256`, `candidate_sha256`, `rules_sha256`: exact text hashes.
- `protection_sha256`: canonical JSON hash using UTF-8,
  `ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False`.
  Helpers `text_sha256` and `protection_sha256` implement these bindings.
- `inventory_complete: true`: explicit semantic inventory review declaration.
- `checklist`: every key above maps to `{preserved: true, note: <specific comparison>}`.
  Missing/false/uncertain entries hold; do not fill true by copying a gate result.
- `edits`: each finding ID exactly once as
  `{finding_id, meaning_preserved: true, note: <contextual semantic comparison>}`.

Re-review after **any** original/candidate/protection/rules change. Hashes detect
stale material, not reviewer identity or truth. Software checks declarations;
it cannot provide semantic independence by itself. Diagnostician and candidate
author may overlap. Source-context review and final semantic review may share an
independent reviewer, but arithmetic checks, upstream self-checks and the author's
own finalizer do not substitute for that review. No separate agent/provider is
required or automatically launched.

P0 evidence review remains separate. If a P0 review was bound to the original,
review/rebind the selected candidate's claim inventory, applicability and
calculations before calling it reviewed. A local adoption result never overrides
P0 readiness or the editor's separate per-post approval. Preserve needed Naver
headings/list/table content during the subsequent platform-format step and run
the existing platform document validation; this helper does not operate an editor.

## Audit, rollback and limits

Each successful audit operation creates an exclusive owner-only directory and
nine owner-only artifacts: exact `original.txt`, `candidate.txt`, `selected.txt`,
`diff.patch`, exact read `rules.json`, `protection.json`, `review.json`, `gate.json`,
and a final `manifest.json` of artifact hashes/status. Structured packets are
serialized snapshots; their binding uses canonical JSON, not input whitespace.
A hold also retains the rejected candidate and diff. Unreadable rules are retained
as an empty snapshot with an explicit rules error, never an assumed fallback.
The complete original makes rollback independent of whether a diff applies.

No existing directory/file is overwritten; symlink components are refused using
directory-relative no-follow operations. A write failure may leave a partial
audit; without the final manifest it is not complete and cannot authorize
adoption. Keep it for diagnosis, choose a new directory for the next attempt.
This is accident-resistant local audit, **not** an OS sandbox or tamper-proof
storage against the same account. The code does not delete audits or originals.

Upstream `verify_gates.py` P4 numeric deletion is report-only; low-similarity P5
modality comparisons can also be report-only. Upstream exit 0 and a low change
rate do not prove preservation, and neither is an adoption bypass here. No useful
headings, hedges, lists or formatting are removed to imitate a perceived human
style. No authorship-detection, ranking, query-traffic or visibility guarantee.

`tests/fixtures/editorial_manuscripts.json` contains two complete **synthetic**
matched educational drafts: card net benefit and dividend/ETF concepts. They keep
the same question/evidence, formulas, conditions, caution, date and fictional
example.org links; one rule-linked local edit per pair. Author comparison notes
are not an independent review. Coordinator whole-manuscript semantic assessment
is separate from deterministic mutation tests and must not be claimed from a
passing test suite. The fixtures are not real product evidence or publishable
recommendations.
