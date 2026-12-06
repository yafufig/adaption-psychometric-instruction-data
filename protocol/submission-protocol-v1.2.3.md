---
title: "Submission protocol amendment v1.2.3 — normalized English evaluation-input correction"
created: 2026-12-06
status: recorded-before-reading-any-english-judge-scores
amends: submission-protocol-v1.2.2.md
---

# v1.2.3

A content audit after the first English normalization found a field-priority bug. The ID-preserving translated file stores `adapted_prompt` and `adapted_completion`, but the shared normalizer searched only `enhanced_prompt`/`enhanced_completion` and then fell back to `prompt`/`completion`. Consequently, its evaluation pairs incorrectly used original English completions on both sides despite the correct ID-mapping count.

The first Qwen run was interrupted and the GLM run completed before the cause was found. Neither run's score output or cached scores has been inspected or used for a verdict. Those caches remain local and are excluded from the corrected analysis. This rerun is a technical replacement of an invalid input run, not an independent replication on fresh items.

For normalized English evaluation:

- Select the explicit `adapted_prompt` and `adapted_completion` columns, never a fallback original completion for these files.
- Require exact content equality for all 500 normalized rows against the ID-preserving translated file for adapted fields and against the original English file for original fields.
- Require all 100 holdout pairs to contain exactly those verified original/adapted fields. Mapping count alone is not sufficient.
- Store corrected judge caches under a new local `v1.2.3` directory and record the SHA-256 digest of the actual evaluation-pair file in the aggregate results.

Hypotheses, all 500 examples, holdout IDs, original and adapted source text, judges, A/B assignment, dimensions, valid-response gates, cluster bootstrap and decision thresholds are unchanged. The translated source files and their manifest are unchanged. No favourable subset or quality-based replacement is permitted. The corrected English result is reported regardless of direction.
