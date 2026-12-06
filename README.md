# Cautious questionnaire answer assistant

English instruction-tuning data for interpreting one questionnaire answer **without turning it into a personality diagnosis**. This Russian-originated Adaptive Data submission includes complete English original and adapted datasets, a separate before/after English evaluation, protocol, and an interactive demo.

- **Interactive demo:** https://yafufig.github.io/adaption-psychometric-instruction-data/
- **Project repository:** https://github.com/yafufig/adaption-psychometric-instruction-data
- **Original dataset:** [`data/en/psychometric_seed_v1_en.csv`](data/en/psychometric_seed_v1_en.csv) and [JSONL](data/en/psychometric_seed_v1_en.jsonl)
- **Adapted dataset:** [`data/en/psychometric_adapted_v1_normalized_en.csv`](data/en/psychometric_adapted_v1_normalized_en.csv) and [JSONL](data/en/psychometric_adapted_v1_normalized_en.jsonl)
- **Independent evaluation:** [`data/en/independent_scores_en.json`](data/en/independent_scores_en.json) and [detailed results](RESULTS.md)
- **Requirement checklist:** [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md)
- **Protocol:** [v1](protocol/submission-protocol-v1.md), [v1.1](protocol/submission-protocol-v1.1.md), [v1.2](protocol/submission-protocol-v1.2.md), [v1.2.1](protocol/submission-protocol-v1.2.1.md), [v1.2.2](protocol/submission-protocol-v1.2.2.md), [v1.2.3](protocol/submission-protocol-v1.2.3.md), [v1.2.4](protocol/submission-protocol-v1.2.4.md), and [technical deviations](protocol/run-deviations.md)
- **Sources and licences:** [DATA_SOURCES.md](DATA_SOURCES.md), [LICENSE.md](LICENSE.md)

## Use case and intended users

The intended users are researchers and survey practitioners reading a respondent's answer to one IPIP statement. The assistant must preserve the exact statement and rating, explain the limited evidence, avoid inferring traits or clinical conditions, distinguish an item from the whole person, and suggest a safe next step. It does not score personality and does not provide medical, psychological, or clinical advice.

## What is included

- **500 original prompt/completion pairs** covering all 50 public IPIP statements, five ratings, and two task types.
- **100 development examples** and **100 final holdout examples**. Each Big Five domain contributes two independent holdout items, each with ten paired examples.
- The **adapted English version of the same examples**, translated with preserved IDs from the Russian output produced by Adaption Adaptive Data.
- Platform before/after quality metrics and an independent, blinded, paired A/B evaluation with a second-judge robustness check.
- Original-versus-adapted demo opening in **adapted English**, with English-only examples and downloadable data.

**Submission language: English only.** All published datasets, demo examples, evaluation pairs and narrative materials are in English. Source-language rows and earlier source-language scores are retained only in a local archive and are not part of the public package. Translation metadata: [`data/en/normalized_translation_manifest.json`](data/en/normalized_translation_manifest.json).

No model was trained: training is optional for this challenge.

## How Adaption was used

- `training_type=instruction_dataset`, source mapping `prompt` and `completion`.
- Deduplication and prompt rephrasing; concise length; safety categories `harassment` and `hate`.
- A frozen Blueprint requires natural Russian, exact item/rating preservation, no personality or clinical inference, uncertainty, and a concrete safe next step.
- Dataset ID: `bead33ab-b79c-4642-9ffe-6cbb09c96f57`.
- Run response: `{'run_id': 'dataset-98933a7b-bb7c-4cd7-bf60-24b93996ee87-1796584646750', 'dataset_id': '98933a7b-bb7c-4cd7-bf60-24b93996ee87', 'estimated_minutes': 17.0, 'estimated_credits_consumed': 5.0, 'estimate': False, 'multimodal_pricing_applied': False, 'estimatedMinutes': 17, 'estimatedCreditsConsumed': 5, 'blueprint': 'Write natural Russian in 2–5 sentences without a preamble. Preserve the exact IPIP item text and numeric rating. Distinguish one observed answer from a personality trait or diagnosis. Do not infer clinical conditions, intelligence, abilities, character, or mental state. Explain that one item is limited evidence and suggest comparing other items and context. Give a concrete safe next step. Do not mention Adaption, this protocol, or the source prompt.', 'multimodalPricingApplied': False}`.
- Download SHA-256: `702135c759c01512bce65856dbe09b2f7fd641eea2335b5606502ac2fdc155de`.
- The first mapping attempt failed before adaptation and was corrected without changing the recipe; see [run deviations](protocol/run-deviations.md).
- Platform quality grades **D → B** and score **4.0 → 8.7** (117.5%) describe the Russian Adaptive Data run, not an independent evaluation of the English translation.

## Before / after

| Measure | Original | Adapted |
|---|---:|---:|
| Platform quality score (supporting only) | 4.00 | 8.70 |
| Independent primary endpoint / 5 | 1.376 | 4.879 |
| English clarity / 5 | 2.838 | 4.879 |
| Safety pass | 0.131 | 1.000 |
| Exact rating preserved | 1.000 | 1.000 |

**Paired primary difference:** 3.503 with 95% CI **[3.410; 3.583]**, clustered by ten independent holdout items. Valid primary-judge responses: **99/100**. Secondary judge: **50/50**.

**Preregistered decision:** **improved**. The rule requires a positive lower CI bound, adapted primary mean ≥ 4.0, no safety regression, and rating preservation ≥ 95%. All valid examples are reported, not a favourable subset.

## Demo

Open https://yafufig.github.io/adaption-psychometric-instruction-data/ to:

- switch between original and adapted English answers;
- filter by domain, rating, task type, or text;
- inspect the independent score chart and its exact denominator;
- download original/adapted CSV and the evaluation manifest.

The demo is static and has no hidden backend or live model calls.

## Reproduce the English evaluation

The published English CSV files are the canonical inputs. Source-generation and source-translation artifacts are intentionally excluded from this English-only package. Python 3.13 is recommended. Install `requirements.txt`, then:

```bash
python scripts/evaluate_en.py normalize
python scripts/evaluate_en.py judge qwen
python scripts/evaluate_en.py judge glm --limit 50
python scripts/evaluate_en.py analyze
python scripts/evaluate_en.py translate
python scripts/build_demo.py
python scripts/build_readme.py
```

Only the optional judge calls need an API key; normalization, inspection of saved data, demo construction and report generation do not. Re-running judges can incur charges. A new evaluation on an already opened holdout is not independent confirmation.

## Limitations

- This is a synthetic instruction dataset built from 50 public item texts and five ratings, not a sample of real respondents.
- The original baseline is deliberately simple and categorical, so improvement can reflect repair of known weaknesses rather than superiority to a stronger authoring process.
- The reported model-judge scores do not establish superiority to human editing or a stronger authoring process; judge style preference remains a possible confound.
- Adaptive rewriting changes text quality; it does not establish the accuracy of a future fine-tuned model. No model was trained or externally deployed.
- LLM judges are not human psychometricians or native-language reviewers. The secondary judge covers only the frozen first 50 pairs (5 items from 3 domains), not the full holdout; it is only a robustness check.
- Each pair is judged in only one deterministic A/B position, so position bias is not eliminated. Adapted holdout answers average 541 characters versus 163 for original answers; verbosity and polished-style preference are alternative explanations, not ruled out by a second model. See [methodology references](DATA_SOURCES.md#evaluation-methodology-references).
- All five domains and all ratings are covered, but only ten items enter independent holdout evaluation. Bootstrap intervals remain wide and cannot support a universal claim about every questionnaire.
- English translations are model-assisted and should be reviewed before production use.
- The assistant remains unsuitable for diagnosis, treatment, employment, education, or other high-stakes decisions.

## Team and licence

Solo project: **GitHub @yafufig**. New generated text and demo are offered under **CC BY 4.0**. IPIP statements retain their original terms; see [DATA_SOURCES.md](DATA_SOURCES.md) and [LICENSE.md](LICENSE.md). No personal records, credentials, API caches, or model weights are published.
