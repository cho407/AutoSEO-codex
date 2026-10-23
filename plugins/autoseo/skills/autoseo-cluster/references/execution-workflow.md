# Execution Workflow

## Overview

The execution phase transforms a `cluster-plan.json` into actual content. It handles
priority ordering, context injection for the blog writer, backward link updates,
resume capability, and post-execution quality scoring.

## Priority Algorithm

Choose an owner-reviewed order from reader need, source readiness, dependencies and
known refresh needs. Establish a useful hub before promising links to it; reuse
existing question owners instead of creating duplicate spokes. Break ties by plan
index for repeatability, not invented search volume or assumed traffic effects.
Separate supplied observed search terms and reader questions from autocomplete
and trend hypotheses. Never invent volume, rank or verified demand.

Before drafting each item, use the mandatory compact brief and existing
`question-reframing`, `article-outline`, `claim-verification`,
`topical-coverage-plan`, `supporting-page-refresh`, and `article-draft` judgments in
[editorial-evidence.md](../../autoseo-writing/references/editorial-evidence.md).
Record reader question, core answer, applicability/conditions, sources with
reference/as-of dates, cautions, added value, prior-post relation, reviewed intent
key and new-v-refresh reason.
Honor explicit user length requirements. Counts are informational or user-chosen
planning estimates: no default length floor, no fixed density, no repetition quota,
no link quota and no FAQ quota. Length/style scores cannot establish thinness,
readiness or ranking.

Apply [shared quality gates](../../autoseo/references/quality-gates.md) by surface:
owned website, Naver Blog or Tistory. Naver-only work requires no separate website
or HTML/sitemap/robots/canonical/301/JSON-LD/IndexNow control. Tistory is
feature/permission-dependent. Inspect public crawlability read-only; distinguish
`not-applicable`, `unavailable/permission-required`, `unmeasured`, and `failed`.
Not-applicable is not pass. Keep native document/source/media checks, fresh-save
acknowledgement and separate per-post publication approval.

## Cluster Context Injection

When invoking `blog-write` for each post, pass a structured context block:

```json
{
  "cluster_context": {
    "role": "pillar|spoke",
    "pillar_title": "The Complete Guide to ...",
    "pillar_url": "/guide/...",
    "cluster_name": "Cluster Name",
    "cluster_index": 0,
    "post_index": 0,
    "primary_keyword": "target keyword",
    "secondary_keywords": ["variant 1", "variant 2"],
    "template": "how-to",
    "outgoing_links": [
      { "url": "/pillar-url", "anchor": "main topic guide", "type": "recommended" },
      { "url": "/sibling-post", "anchor": "related subtopic", "type": "recommended" }
    ],
    "incoming_link_placeholder": "<!-- cluster-link:cluster-0-post-1 -->",
    "differentiation_note": "This post should focus on X, while sibling post covers Y"
  }
}
```

### Context Fields Explained

| Field | Purpose |
|-------|---------|
| `role` | Whether this is the pillar or a spoke (affects depth and breadth) |
| `pillar_title` / `pillar_url` | So spokes can link back to the pillar |
| `cluster_name` / `cluster_index` | For organizing and labeling |
| `post_index` | Position within the cluster |
| `primary_keyword` | The main target keyword for this post |
| `secondary_keywords` | Additional keywords to naturally incorporate |
| `template` | Content template to follow (how-to, listicle, comparison, etc.) |
| `word_count_target` | Optional explicitly user-chosen planning estimate, never a completion gate |
| `outgoing_links` | Suggested real targets, each reviewed for relevance before use |
| `incoming_link_placeholder` | HTML comment marker for future backward link injection |
| `differentiation_note` | How this post differs from siblings targeting similar topics |

## Backward Link Injection

Propose backward links only when the target answers a useful distinct question.
Show the exact existing-post changes and obtain authorization before overwriting.
No automatic remote update, merge, deletion or publication follows a link plan.

### Process

1. Read the link matrix from `cluster-plan.json`
2. Identify all posts that should link TO the newly written post
3. For each of those posts (that is already written):
   a. Open the post file
   b. Search for the placeholder comment: `<!-- cluster-link:POST_ID -->`
   c. Replace the placeholder with an actual contextual link
   d. If no placeholder exists, propose a relevant insertion; never append a link merely to meet a quota
4. Log all backward links added

### Placeholder Format

```html
<!-- cluster-link:cluster-0-post-1 -->
```

This is inserted during content creation at a contextually appropriate location.
When the target post is later written, the placeholder is replaced with:

```html
For a deeper dive, see our guide on <a href="/target-url">anchor text</a>.
```

## Resume Capability

Execution can be interrupted and resumed. The resume algorithm:

### Detection

1. Read `cluster-plan.json` from the current directory
2. Scan the output directory for existing post files
3. Match found files against the plan using:
   - Filename patterns (slug derived from title or keyword)
   - Content inspection (check for `primary_keyword` in frontmatter or first H1)
4. Record a matched file as a draft candidate only; inspect content and preserve intervening edits before updating plan status. A filename or model-generated text is not save/publish proof.

### Resume Logic

1. Load the plan with updated statuses
2. Filter to `"status": "planned"` posts only
3. Apply the priority algorithm to the remaining posts
4. Continue execution from the next unwritten post
5. Run backward link injection for any links between newly written and
   previously written posts

### Edge Cases

- If the pillar is missing but spokes exist, write the pillar first and then
  inject backward links into existing spokes
- If a spoke file exists but leaves reader questions or evidence unresolved,
  preserve it and propose targeted revision; never recreate based on percentage of a word target
- If `cluster-plan.json` has been modified since last execution, re-validate
  the plan before resuming

## Scorecard Metrics

After execution completes (or on demand), generate `cluster-scorecard.md`:

### Metric Definitions

| Metric | Observation | Interpretation |
|--------|-------------|----------------|
| Planned coverage | Drafted items and remaining reader questions | Work progress, not publication readiness |
| Link roles | Hub / distinct related question / original evidence | Review each target for relevance |
| Navigation gaps | Useful pages not reachable through relevant navigation | Propose contextual access, not link quotas |
| Intent overlap | Reviewed question keys, answer scopes and candidate owners | Review new vs refresh; no keyword-only merge |
| Evidence gaps | Unsupported, uncertain or changed claims/conditions | Re-review exact selected text and evidence |
| Words/images/links | Actual counts and any user-chosen estimates | Informational only, not pass/fail or ranking |

### Scorecard Output Format

```markdown
# Cluster Scorecard: [Seed Keyword]

## Summary
- Items: [draft/unreviewed/editorially-reviewed and remaining questions]
- Counts: [informational words, useful images and links]
- Handoff: [one linked per-item summary under the guidance below]

## Metrics
| Item | Reader/evidence issue | Review state |
|------|-----------------------|--------------|
| [Question owner] | [Actual finding and source] | [Known state or explicit unknown] |

## Issues Found
- [List any FAIL or WARN metrics with remediation steps]

## Next Steps
- [Reader/evidence remediation, owner, next review date and reason]
```

## Quality Gates

Before marking execution as complete, verify:

1. The direct answer, necessary conditions and genuine added value are present.
2. Every selected link has a relevance-reviewed hub, distinct-question or evidence role.
3. Prior-post relation uses reviewed intent keys; unknown inventory limits remain explicit.
4. The exact selected draft and source ledger have the required evidence review.
5. Native document/source/media validation and actual save/publication states remain separate.

If any gate fails, flag it in the scorecard and provide specific remediation
instructions. Do NOT silently pass a failing cluster.

## Per-item operational handoff

Return one concise linked summary per item:
**question / owner / reviewed intent key / new-v-refresh reason → source ledger →
exact selected draft/evidence review → only known editor outcome → supplied
observations → next review date/reason**. Keep `draft`, `unreviewed`,
`editorially-reviewed`, `local-save-reported`, `actual editor-confirmed`, and
`publication-confirmed` distinct. Model text and supplied hashes are not real
save/publish proof. Ambiguous save/publication remains `unknown`, never blindly
retried; publication still needs separate existing per-post authorization.

Reuse inventory advice, evidence validation, snapshots/drift/search/citation
comparisons and supplied Naver metrics validation, not new collectors. Optional
`views`, `search_visits`, `search_terms` are supplied observations only, not
universally available fields; preserve missing/null/0 distinctly. Do not estimate
demand or promise effects. Review on source/condition changes or discovered errors,
not date-only freshness laundering or a fixed schedule.
