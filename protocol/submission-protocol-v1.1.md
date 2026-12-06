---
title: "Submission protocol amendment v1.1 — mapping and valid-response gates"
created: 2026-12-06
status: pre-registered-before-judge-calls
amends: submission-protocol-v1.md
---

# v1.1

Before inspecting any independent score, the following rules are added:

1. Adapted rows are matched to original examples by `example_id` where platform metadata permits; otherwise by the exact public item text, rating, and task type. Fuzzy prompt matching is only a fallback and records its score. Any missing or ambiguous mapping is counted. No unmatched row is silently assigned to a different item.
2. At least 95 of the 100 final holdout pairs must have an unambiguous original↔adapted mapping, otherwise the independent evaluation is **not evaluated**.
3. At least 95 of the 100 primary-judge responses must be valid JSON with A/B scores, otherwise the independent evaluation is **not evaluated**. Missing and invalid responses are reported in the denominator and are never replaced by favourable scores.
4. All valid pairs are reported, not only favourable examples. Platform quality, development results, and the independent holdout are kept in separate files.
5. No change to recipes, prompts, model, decision thresholds, or holdout rows is allowed after seeing the primary result. Any further test requires a new version and fresh items, not redefinition of v1/v1.1.
