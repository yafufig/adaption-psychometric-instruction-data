---
title: "Submission protocol v1.3 — four direct English Adaptive Data runs"
created: 2026-12-07
status: pre-registered-before-direct-english-results
amends: submission-protocol-v1.2.4.md
---

# v1.3

## Scope and provenance

The user explicitly requested direct English adaptation on four configured API credentials. Run four separate pipelines, labelled `slot-1` through `slot-4`, with no credential values in artifacts. A slot is a technical run label, not an independent dataset, participant group or human replication.

- Canonical input for every run: `data/en/psychometric_seed_v1_en.csv`, 500 rows, SHA-256 `96fc66fa98f471bbc80ffa61d807c8ed2ef2a6b2de3ed1dca28439fdaa7d2f26`.
- Input to Adaptive Data and requested output are English. No translation step is used to obtain the new adapted text.
- Each run uses `training_type=instruction_dataset`, source mapping `prompt`/`completion`, deduplication, prompt rephrasing, concise length and safety categories `harassment` and `hate`.
- The Blueprint is the English-language rendering of the prior requirements: natural English in 2–5 sentences, exact item/rating preservation, one item rather than a personality trait or diagnosis, no inference about clinical conditions, intelligence, abilities, character or mental state, comparison with other items and context, and a concrete safe next step.
- Request an estimate before each actual run. Record dataset/run IDs, estimates, source and download hashes, completion status and platform evaluation. Avoid duplicate actual runs on retries.

The existing translated-adapted artifacts are not evidence for the new direct runs. They remain untouched until all direct outputs are obtained and validated. New direct claims use only the new outputs.

## Evaluation and unit

Evaluate every run separately against the same original English examples. Require all 500 unique source IDs and all 100 holdout pairs with exact original/adapted content mapping. Publish any failure rather than silently dropping rows.

- Independent unit: the questionnaire item; ten holdout items, two per Big Five domain, with ten paired examples per item.
- Primary judge: `qwen3.5-397b`, all 100 pairs per run. Secondary: `glm-5.2`, first 50 pairs per run.
- Preserve deterministic A/B assignment, frozen dimensions, integer 1–5 scoring, English clarity, safety/rating booleans, valid-response schema and retry settings. Use new local caches; do not reuse scores from the translated-adapted evaluation.
- Primary endpoint: mean of faithfulness, uncertainty, domain distinction and actionability. Cluster bootstrap by item, 10,000 draws, seed 42.
- A run passes only with at least 95 valid primary responses, positive lower 95% paired CI bound, adapted primary mean ≥4.0, no safety regression and rating preservation ≥95%. Report missing/invalid IDs without replacing them with favourable scores.

The cross-run statement is directional only: if all four runs pass, say that the preregistered improvement direction passed all four platform runs under this rubric. Otherwise report exactly which runs pass or fail. Do not pool repeated observations into a larger independent sample and do not select a winning run for the headline.

## Presentation and limits

The direct-run demo will expose all four runs and default to `slot-1`, fixed before seeing results, not to the highest-scoring output. Every run's data and aggregate scores will be downloadable. Platform quality is supporting evidence, not the independent endpoint.

The original baseline is deliberately weak. Four technical repeats, two LLM judges and a positive rubric result do not establish human psychometric validity, superiority to human authoring or downstream fine-tuned model quality. No model training is requested or performed.
