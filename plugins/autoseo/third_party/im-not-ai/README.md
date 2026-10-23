# im-not-ai: conservative AutoSEO adaptation

Source: [epoko77-ai/im-not-ai](https://github.com/epoko77-ai/im-not-ai), pinned
commit `b37e0206d31fffd9149bf57168d4d62eb2086bee`.
Copyright (c) 2026 epoko77-ai; MIT. The complete, unmodified notice is in
[LICENSE](LICENSE), SHA-256
`4cc7e8c439fe42f09d98457599c129ea6df9e5d0e622750d75952b441a38343f`.

`rules.json` is an AutoSEO-maintained, deliberately narrower adaptation of
quick-rules A-3 (awkward locatives) and A-8 (listed double-passive forms), together
with the upstream skill/monolith/finalizer preservation principles. It contains
exact upstream commit, attribution and reviewed source SHA-256 values. Rule
version: `autoseo-im-not-ai-1`; exact artifact SHA-256:
`738c44a85bbfbba4c43ded1ae0707efc4116a509960a91fb4605be2a4cd63380`.
The six locally read reviewed sources were hash-checked; the additional
`scripts/checks.py` hash is coordinator-supplied reviewed provenance, not a copied
runtime dependency. No upstream executable or dependency tree is vendored.

The upstream workflow is model-guided diagnosis, finding-linked rewriting and
finalization, not a standalone Python semantic rewriter. AutoSEO's existing
`content_humanize.py` is **not** that full runtime. It makes no model calls and
registers no global skill. The current authorized host may propose a local
candidate under these rules; a separate semantic reviewer and the local adoption
gate must accept it before it is selected. Without independent review, retain the
original. Self-review is not an independent attestation.

Intentional restrictions relative to upstream:

- No general heading, list, table, emphasis or useful hedge removal; preserve
  educational/financial caution, genre, register and the user's living voice.
- No change-rate target, minimum edits or low-change-rate auto-acceptance. Already
  natural text stays unchanged. Unsupported edits are held, not guessed.
- Sensitive lines and explicitly protected spans are frozen, including additions,
  multiplicity, source bindings and clause/line locations, rather than checking a
  set of numbers alone. Unreliably discoverable names require an explicit inventory.
- Upstream P4 numeric deletion is **report-only**, and uncertain low-similarity P5
  modality comparisons can also be report-only. An upstream exit 0 does not prove
  preservation and never authorizes adoption here. The upstream gate is not run.
- Independent semantic checks complement deterministic restrictions; neither a
  matching hash nor a reviewer declaration proves factual truth, authenticates a
  reviewer, grants publication approval, or guarantees authorship detection,
  search rankings, traffic or visibility.

See the [polish contract](../../skills/autoseo-writing/references/im-not-ai-polish.md)
for exact protection/review fields, CLI usage and reversible audit behavior.
