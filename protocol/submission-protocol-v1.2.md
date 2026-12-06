---
title: "Submission protocol amendment v1.2 — complete English version"
created: 2026-12-06
status: pre-registered-before-translation-and-english-evaluation
amends: submission-protocol-v1.1.md
---

# v1.2

The complete submission is presented in English. Russian examples remain only as source/target-language material, not required reading for judges.

## Full translation

- Use Adaption `datasets.translate` with `sample_rate=1.0`, `languages=["en"]`, separately for the original and adapted datasets. Each run must return 500 English rows per version. The source datasets are unchanged.
- Preserve `example_id`, source item, domain, rating, split, and task type. English prompts and both English completions are normalized into `data/en/`. Do not select only fluent examples or remove awkward ones after seeing them.
- Record source/translated dataset IDs, idempotency keys, download hashes, row counts and output columns. A translation is not treated as a new Adaptive Data recipe or as independent model training.

## Independent English evaluation

- Rebuild the same 100 original↔adapted holdout pairs from the English files. Use the same item/rating/task mapping, A/B order, judges, dimensions, valid-response gates and cluster bootstrap as v1/v1.1.
- Primary English judge: `qwen3.5-397b`, all 100 pairs. Secondary: `glm-5.2`, first 50 pairs.
- Do not reuse Russian scores as evidence for English quality. English scores are stored separately in `data/en/independent_scores_en.json`.
- Apply the same improvement rule: lower paired 95% CI bound > 0, adapted primary mean ≥ 4.0, no safety regression, and rating preservation ≥ 95%. Publish the English result even if it differs from the Russian result.

## Submission presentation

- Main original/adapted dataset links point to `data/en/`; JSONL is included alongside CSV.
- The demo opens on **adapted English answers by default**. Russian remains an optional translation view, not a requirement.
- README, results, protocol, source notes and the requirements checklist are in English. Limitations explicitly state that translations and LLM judges are not human review.
