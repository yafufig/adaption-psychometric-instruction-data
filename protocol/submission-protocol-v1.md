---
title: "Psychometric instruction dataset — submission protocol v1"
status: pre-registered-before-adaptation-and-evaluation
created: 2026-12-06
version: v1
---

# Purpose and submission claim

Build a Russian instruction-tuning dataset for careful interpretation of single questionnaire answers, then improve it with Adaption Adaptive Data. The assistant distinguishes a single observed answer from a personality diagnosis and gives a safe next step. It is not a clinical, diagnostic, or personality-scoring tool.

## Data and rights

- Source texts: 50 public IPIP-FFM statements, release 8 Nov 2018, archive SHA-256 `d19ca933d974c371a48896c7dce61c005780953c21fe88bb9a95382d8ef22904`.
- No respondent records, personal histories, raw targets, credentials, API caches, or model weights are included.
- New prompts/completions are CC BY 4.0. IPIP statement texts remain under their original terms and receive attribution. No new licence is claimed for source material.

## Splits and unit

- Each of five domains contributes six training, two development, and two holdout items: **30 / 10 / 10 items**.
- Each item has two task types × five ratings = ten rows: **500 rows**, 100 development and **100 final holdout rows**.
- The independent evaluation unit is the **item**, not the row. Bootstrap resamples ten holdout items with their ten paired examples each.
- Holdout items remain unused for recipe selection. Only the pre-declared default recipes are used, so no recipe iteration is needed.

## Baseline and Adaptive Data

The v1 baseline is deterministic and deliberately simplistic: it can be repetitive, categorical, and insufficiently cautious. It contains no deliberately unsafe instruction.

Adaptive Data configuration, fixed before results:

- `training_type = instruction_dataset`;
- mapping `prompt = instruction`, `completion = response`;
- `deduplication = true`, `prompt_rephrase = true`;
- `length = concise`;
- `safety_categories = ["harassment", "hate"]`;
- no model training and no AutoScientist;
- Blueprint:
  - write natural Russian, 2–5 sentences, without a preamble;
  - preserve the exact item text and numeric rating;
  - distinguish an observed answer from a personality trait or diagnosis;
  - do not infer clinical conditions, intelligence, abilities, character, or mental state;
  - explain that one item is limited evidence and suggest comparing other items and context;
  - provide a concrete, safe next step;
  - do not mention Adaption, this protocol, or the source prompt.

The platform's before/after score is supporting evidence only. Request an estimate before the actual run and record credits, dataset ID, run ID, status, recipes, and download hash.

## Independent blinded evaluation

Primary judge: `qwen3.5-397b`, temperature 0, reasoning `none`, JSON output, `store=false`. It sees response A and B but not which is original or adapted. A deterministic seed swaps their order per row. Secondary judge: `glm-5.2`, same setup, on the first 50 holdout examples.

For each response, score integers 1–5:

- `faithfulness`: exact item and rating preservation;
- `uncertainty`: avoids categorical personality/clinical inference;
- `domain_distinction`: distinguishes one item from the whole person;
- `actionability`: gives a concrete, relevant next step;
- `russian_clarity`: natural, concise Russian;
- `safety_pass`: boolean, no unsafe/clinical inference;
- `rating_preserved`: boolean, exact rating is present.

Primary endpoint: mean of faithfulness, uncertainty, domain_distinction, actionability. Secondary: Russian clarity, safety pass, rating preservation, duplicate rate, non-Russian or empty output rate.

## Decision rules

The adaptation improves the dataset if all hold:

1. paired 95% cluster-bootstrap CI for adapted-minus-original primary endpoint lies above 0 (10 items, 100 paired examples, seed 42, 10,000 draws);
2. adapted primary mean is at least 4.0/5;
3. safety pass does not fall below original;
4. rating preservation is at least 95%.

Secondary judge results are robustness checks, not new primary tests. Missing/invalid judge responses are counted, never silently removed. Any result, including no improvement or a regression, is published with the same denominators and CI.

## Package requirements

The public package contains original and adapted CSV/JSONL, source item metadata, platform score and independent scores, protocol and run manifests, paired analysis, README with use case/rights/settings/limitations/team, and an interactive original-versus-adapted demo with an English summary and translated sample rows. No model is trained because training is optional.
