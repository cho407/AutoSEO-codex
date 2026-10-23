<!-- Updated: 2026-02-07 -->
# Generic Business SEO Strategy Template

## Overview

This template applies to businesses that don't fit neatly into SaaS, local service, e-commerce, publisher, or agency categories. Customize based on your specific business model.

Identify owned website, Naver Blog or Tistory first. The architecture and technical
checklists below apply only to available controls: Naver-only use requires no
separate website or HTML/sitemap/robots/canonical/301/JSON-LD/IndexNow control.
Tistory control is feature/permission-dependent, not server ownership. Public
crawlability may be inspected read-only. Distinguish `not-applicable`,
`unavailable/permission-required`, `unmeasured`, and `failed`; not-applicable is not
pass. Preserve native document/source/media validation, fresh-save checks and
separate per-post publication approval.

## Recommended Site Architecture

```
/
├── Home
├── /products (or /services)
│   ├── /product-1
│   ├── /product-2
│   └── ...
├── /solutions (if applicable)
│   ├── /solution-1
│   └── ...
├── /about
│   ├── /team
│   ├── /history
│   └── /values
├── /resources
│   ├── /blog
│   ├── /guides
│   ├── /faq
│   └── /glossary
├── /contact
├── /support
└── /legal
    ├── /privacy
    └── /terms
```

## Universal SEO Principles

### Every Page Should Have
- Descriptive title faithful to the answer, where editable; preview display
- Accurate useful summary where meta controls exist; counts are informational
- Single H1 matching page intent
- Logical heading hierarchy (H1→H2→H3)
- Internal links to related content
- Clear call-to-action

### Schema where applicable and controllable (no exposure guarantee)
| Page Type | Schema Types |
|-----------|-------------|
| Homepage | Organization, WebSite |
| About | Organization, AboutPage |
| Contact | ContactPage |
| Blog | Article, BlogPosting |
| FAQ | QAPage for genuine Q&A; FAQPage no longer yields rich results (retired May 2026); keep FAQPage only when useful for on-page content structure |
| Product/Service | Product or Service |

## Content Quality Standards

### Reader-task sufficiency
Use the mandatory compact brief and existing question/evidence/new-vs-refresh
judgments in [editorial-evidence.md](../../autoseo-writing/references/editorial-evidence.md).
Answer reader intent directly with sufficient support, applicability/conditions,
author context and genuine added value. Honor explicit user length requirements.
Counts are informational or user-chosen planning estimates: no default length
floor, no fixed density, no repetition quota, no link quota or FAQ quota.
Never infer thinness, readiness or ranking from length or style scores.

Link roles are hub, distinct related question, or original evidence; review
relevance rather than hitting a count. Add FAQ only for unresolved reader questions.
Neither FAQ nor structured data guarantees rankings or citations.

### E-E-A-T Essentials
1. **Experience**: Share real examples and case studies
2. **Expertise**: Display credentials and qualifications
3. **Authoritativeness**: Earn mentions and citations
4. **Trustworthiness**: Full contact info, policies visible

## Technical Foundations

### Owned-site checks (only when applicable; access may require permission)
- [ ] HTTPS enabled
- [ ] Mobile-responsive design
- [ ] robots.txt configured
- [ ] XML sitemap submitted
- [ ] Google Search Console verified
- [ ] Core Web Vitals passing (LCP <2.5s, INP <200ms, CLS <0.1)

### Should-Haves
- [ ] Structured data on key pages
- [ ] Internal linking strategy
- [ ] 404 error page optimized
- [ ] Redirect chains eliminated
- [ ] Image optimization (WebP, lazy loading)

## Content Priorities

The phases below are planning examples, not a publishing cadence or automatic
scheduler. Choose scope from reader needs, source readiness and owner capacity.
Separate supplied observed search terms/reader questions from autocomplete and
trend hypotheses; do not invent volume, rank or verified demand. Reuse inventory,
evidence validation and snapshot/drift/search/citation comparisons. Review on
source/condition changes or discovered errors; choose a next review date/reason,
never a date-only freshness update or automatic merge/delete/publish.

### Phase 1: Foundation (weeks 1-4)
1. Homepage optimization
2. Core product/service pages
3. About and contact pages
4. Basic schema implementation

### Phase 2: Expansion (weeks 5-12)
1. Blog work on distinct reviewed reader questions, or refresh existing owners
2. FAQ only when unresolved questions warrant it
3. Additional product/service pages
4. Internal linking audit

### Phase 3: Growth (weeks 13-24)
1. Consistent content publishing
2. Link building outreach
3. GEO optimization
4. Performance optimization

### Phase 4: Authority (months 7-12)
1. Thought leadership content
2. Original research
3. PR and media mentions
4. Advanced schema

## Key Metrics to Track

- Organic traffic (overall and by section)
- Keyword rankings (branded and non-branded)
- Conversion rate from organic
- Pages indexed
- Core Web Vitals scores
- Backlinks acquired

## Customization Points

Adjust this template based on:

1. **Business Model**: B2B vs B2C vs D2C
2. **Geographic Scope**: Local, national, or international
3. **Content Type**: Product-focused vs content-heavy
4. **Competition Level**: Niche vs competitive market
5. **Resources**: Budget and team capacity

## Generative Engine Optimization (GEO) Checklist

- [ ] Include clear, quotable facts and statistics that AI systems can extract and cite
- [ ] Use structured data (Schema.org) to help AI systems understand content
- [ ] Build topical authority through comprehensive content clusters
- [ ] Provide original data, research, or unique perspectives AI cannot find elsewhere
- [ ] Maintain consistent entity information (brand, people, products) across the web
- [ ] Structure content with clear headings, definitions, and step-by-step formats
- [ ] Consider adding an `llms.txt` file at site root (emerging convention for AI crawlers: Google treats it as a regular text file)
- [ ] Monitor AI citation across Google AI Overviews, ChatGPT, Perplexity, and Bing Copilot
