# Hub-and-Spoke Content Architecture

## Structure Overview

A hub-and-spoke cluster connects an overview (hub) with pages answering distinct
related questions. Choose the number of pages from reader needs and reviewed
inventory, not a required cluster size. Refresh an existing question owner before
proposing a duplicate.

Use the mandatory compact brief and reviewed intent keys in
[editorial-evidence.md](../../autoseo-writing/references/editorial-evidence.md).
Answer reader intent with sufficient evidence, applicability/conditions and genuine
added value. Honor explicit user length requirements. Counts are informational or
user-chosen estimates: no default length floor, no fixed density, no repetition
quota, no link quota and no FAQ quota. Do not infer thinness, readiness or ranking
from length or style scores.

Apply [shared quality gates](../../autoseo/references/quality-gates.md) by surface:
owned website, Naver Blog or Tistory. Naver-only use requires no separate website
or HTML/sitemap/robots/canonical/301/JSON-LD/IndexNow control. Tistory control depends
on feature/permission. Public crawlability remains read-only inspectable.
Distinguish `not-applicable`, `unavailable/permission-required`, `unmeasured`, and
`failed`; not-applicable is not pass. Retain native document/source/media checks,
fresh-save acknowledgement and separate per-post publication approval.

```
                    [Spoke 1a] --- [Spoke 1b]
                         \       /
                      [Cluster 1]
                           |
[Spoke 2a] -- [Cluster 2] -- [PILLAR] -- [Cluster 3] -- [Spoke 3a]
[Spoke 2b] /                                        \ [Spoke 3b]
                           |
                      [Cluster 4]
                         /       \
                    [Spoke 4a] --- [Spoke 4b]
```

## Pillar Page Specifications

| Attribute | Requirement |
|-----------|-------------|
| Length | Sufficient overview and navigation; counts informational, no floor |
| Topic | Broad reader task supported by actual evidence, not assumed highest volume |
| Content type | Overview of relevant distinct questions |
| Template | Choose for the reader task; `ultimate-guide` only when useful |
| Internal links | Relevance-reviewed hub navigation to real distinct question owners |
| Structure | Table of contents, section per cluster, summary per subtopic |
| Schema | Article + BreadcrumbList + ItemList only where applicable and controllable; no exposure guarantee |
| Review | Source/condition changes, discovered errors or relevant new questions; choose next date/reason |

## Spoke Page Specifications

| Attribute | Requirement |
|-----------|-------------|
| Length | Sufficient direct answer and necessary detail, no floor |
| Topic | Distinct reviewed reader intent; shared vocabulary is not duplication |
| Content type | Deep-dive into a single subtopic |
| Template | Selected by intent (see template mapping below) |
| Internal links | Useful hub, distinct related question and original evidence targets, no quotas |
| Schema | Article + BreadcrumbList only where applicable and controllable |
| Depth | More detailed than the pillar's coverage of the same subtopic |

## Cluster Scope

Choose an owner-approved set of useful questions, available evidence and maintainable
pages. Any word-count or page-count estimates must be explicitly user-chosen planning
estimates, not completeness or ranking gates. Unknown volume stays unknown, not zero.
Separate supplied observed search terms and reader questions from autocomplete and
trend hypotheses; none imply verified demand without the relevant observations.

## Template Auto-Selection by Intent

| Intent Pattern | Template | Description |
|---------------|----------|-------------|
| Informational (broad) | `ultimate-guide` | Comprehensive topic overview |
| Informational (how) | `how-to` | Step-by-step instructions |
| Informational (list) | `listicle` | Numbered list of items/tips |
| Informational (concept) | `explainer` | Deep explanation of a concept |
| Commercial (compare) | `comparison` | Side-by-side product/service comparison |
| Commercial (evaluate) | `review` | In-depth review of a single product/service |
| Commercial (rank) | `best-of` | Ranked list of top options |
| Transactional | `landing-page` | Conversion-focused page |

**Selection logic:**
1. Match the keyword's classified intent to the table above
2. If multiple templates match, prefer the one whose SERP results show the most
   similar content format (e.g., if top results are all listicles, use `listicle`)
3. Avoid duplicate templates within the same cluster unless justified by intent

## Internal Link Rules

### Link roles, reviewed for relevance
- **Hub:** useful overview/navigation for the current reader task.
- **Distinct related question:** a real supplied or verified page with a different
  reviewed intent key and useful answer.
- **Original evidence:** the source supporting the exact claim and conditions.

Use descriptive natural anchors and place links where readers need them. Review
navigation gaps, but do not force every possible cross-link, incoming-link minimum,
anchor distribution or links-per-post target. Neither link counts nor FAQ or
structured data guarantee search exposure.

## Cannibalization Prevention

1. Review actual reader questions, answer scopes and stable intent keys, not keywords alone.
2. Reuse the existing authorized local inventory advice; equal reviewed keys favor refresh.
3. Treat SERP overlap and title similarity as review hints, not semantic proof.
4. Propose new vs refresh with a reason and explicit inventory limitations. Any
   merge/deletion needs separate owner review and authorization; never automate it.

## JSON-LD Schema Templates

### Pillar Page
```json
[
  { "@type": "Article", "headline": "...", "author": {...}, "datePublished": "..." },
  { "@type": "BreadcrumbList", "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "..." },
    { "@type": "ListItem", "position": 2, "name": "Pillar Title", "item": "..." }
  ]},
  { "@type": "ItemList", "name": "Topic Cluster", "itemListElement": [
    { "@type": "ListItem", "position": 1, "url": "spoke-1-url" }
  ]}
]
```

### Spoke Page
```json
[
  { "@type": "Article", "headline": "...", "author": {...}, "isPartOf": { "@id": "pillar-url" } },
  { "@type": "BreadcrumbList", "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Home", "item": "..." },
    { "@type": "ListItem", "position": 2, "name": "Pillar Title", "item": "pillar-url" },
    { "@type": "ListItem", "position": 3, "name": "Spoke Title", "item": "..." }
  ]}
]
```

## cluster-plan.json illustration

This is a planning illustration, not a workflow input contract or save/publish
receipt. Optional `wordCount` values, when supplied, are user-chosen estimates only;
`volume` requires an actual supplied observation and is omitted when unknown.
`written` means a local draft exists, not reviewed, editor-confirmed or published.

```json
{
  "version": "2.2.5",
  "seed_keyword": "string",
  "created_at": "ISO-8601",
  "pillar": {
    "title": "string",
    "keyword": "string",
    "template": "ultimate-guide",
    "url": "string",
    "status": "planned|written"
  },
  "clusters": [
    {
      "name": "Cluster Name",
      "posts": [
        {
          "title": "string",
          "keyword": "string",
          "template": "string",
          "url": "string",
          "status": "planned|written"
        }
      ]
    }
  ],
  "links": [
    { "from": "pillar", "to": "cluster-0-post-0", "type": "recommended", "anchor": "related question" }
  ],
  "serp_matrix": {
    "keywords": ["string"],
    "scores": [[0]]
  },
  "scorecard": {
    "coverage": 0.0,
    "linkDensity": 0.0,
    "orphanPages": 0,
    "cannibalization": 0,
    "contentGaps": 0
  }
}
```
