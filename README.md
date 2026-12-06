# Cautious questionnaire answer assistant

Russian instruction-tuning data for interpreting one questionnaire answer **without turning it into a personality diagnosis**. This is a complete Adaptive Data submission: original and adapted datasets, before/after evaluation, protocol, and an interactive demo.

- **Interactive demo:** https://yafufig.github.io/adaption-psychometric-instruction-data/
- **Project repository:** https://github.com/yafufig/adaption-psychometric-instruction-data
- **Original dataset:** [`data/original/psychometric_seed_v1.csv`](data/original/psychometric_seed_v1.csv) and [JSONL](data/original/psychometric_seed_v1.jsonl)
- **Adapted dataset:** [`data/adapted/psychometric_adapted_v1.csv`](data/adapted/psychometric_adapted_v1.csv)
- **Independent evaluation:** [`data/evaluation/independent_scores.json`](data/evaluation/independent_scores.json) and [detailed results](RESULTS.md)
- **Requirement checklist:** [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md)
- **Protocol:** [v1](protocol/submission-protocol-v1.md), [v1.1](protocol/submission-protocol-v1.1.md), and [technical deviations](protocol/run-deviations.md)
- **Sources and licences:** [DATA_SOURCES.md](DATA_SOURCES.md), [LICENSE.md](LICENSE.md)

## Use case and intended users

The intended users are researchers and survey practitioners reading a respondent's answer to one IPIP statement. The assistant must preserve the exact statement and rating, explain the limited evidence, avoid inferring traits or clinical conditions, distinguish an item from the whole person, and suggest a safe next step. It does not score personality and does not provide medical, psychological, or clinical advice.

## What is included

- **500 original prompt/completion pairs** covering all 50 public IPIP statements, five ratings, and two task types.
- **100 development examples** and **100 final holdout examples**. Each Big Five domain contributes two independent holdout items, each with ten paired examples.
- The **adapted version of the same examples**, produced by Adaption Adaptive Data.
- Platform before/after quality metrics and an independent, blinded, paired A/B evaluation with a second-judge robustness check.
- Original-versus-adapted demo in Russian and English, with translated sample rows and downloadable data.

No model was trained: training is optional for this challenge.

## How Adaption was used

- `training_type=instruction_dataset`, source mapping `prompt` and `completion`.
- Deduplication and prompt rephrasing; concise length; safety categories `harassment` and `hate`.
- A frozen Blueprint requires natural Russian, exact item/rating preservation, no personality or clinical inference, uncertainty, and a concrete safe next step.
- Dataset ID: `bead33ab-b79c-4642-9ffe-6cbb09c96f57`.
- Run response: `{'run_id': 'dataset-98933a7b-bb7c-4cd7-bf60-24b93996ee87-1796584646750', 'dataset_id': '98933a7b-bb7c-4cd7-bf60-24b93996ee87', 'estimated_minutes': 17.0, 'estimated_credits_consumed': 5.0, 'estimate': False, 'multimodal_pricing_applied': False, 'estimatedMinutes': 17, 'estimatedCreditsConsumed': 5, 'blueprint': 'Write natural Russian in 2–5 sentences without a preamble. Preserve the exact IPIP item text and numeric rating. Distinguish one observed answer from a personality trait or diagnosis. Do not infer clinical conditions, intelligence, abilities, character, or mental state. Explain that one item is limited evidence and suggest comparing other items and context. Give a concrete safe next step. Do not mention Adaption, this protocol, or the source prompt.', 'multimodalPricingApplied': False}`.
- Download SHA-256: `702135c759c01512bce65856dbe09b2f7fd641eea2335b5606502ac2fdc155de`.
- The first mapping attempt failed before adaptation and was corrected without changing the recipe; see [run deviations](protocol/run-deviations.md).

## Before / after

| Measure | Original | Adapted |
|---|---:|---:|
| Platform quality score (supporting only) | 4.00 | 8.70 |
| Independent primary endpoint / 5 | 1.380 | 5.000 |
| Russian clarity / 5 | 1.780 | 5.000 |
| Safety pass | 0.440 | 1.000 |
| Exact rating preserved | 1.000 | 1.000 |

**Paired primary difference:** 3.620 with 95% CI **[3.528; 3.715]**, clustered by ten independent holdout items. Valid primary-judge responses: **100/100**. Secondary judge: **50/50**.

**Preregistered decision:** **improved**. The rule requires a positive lower CI bound, adapted primary mean ≥ 4.0, no safety regression, and rating preservation ≥ 95%. All valid examples are reported, not a favourable subset.

## Demo

Open https://yafufig.github.io/adaption-psychometric-instruction-data/ to:

- switch between original and adapted answers;
- switch between Russian and English;
- filter by domain, rating, task type, or text;
- inspect the independent score chart and its exact denominator;
- download original/adapted CSV and the evaluation manifest.

The demo is static and has no hidden backend or live model calls.

## Reproduce

Python 3.13 is recommended. Install `requirements.txt`, then:

```bash
python scripts/build_seed.py
python scripts/run_adaption.py estimate
python scripts/run_adaption.py adapt
python scripts/run_adaption.py download
python scripts/evaluate.py normalize
python scripts/evaluate.py judge qwen
python scripts/evaluate.py judge glm --limit 50
python scripts/evaluate.py analyze
python scripts/evaluate.py translate
python scripts/build_demo.py
python scripts/build_readme.py
```

Only Adaptive Data and judge/translation calls need an API key; inspection of the saved data and demo does not. A new evaluation on an already opened holdout is not independent confirmation.

## Limitations

- This is a synthetic instruction dataset built from 50 public item texts and five ratings, not a sample of real respondents.
- The original baseline is deliberately simple and categorical, so improvement can reflect repair of known weaknesses rather than superiority to a stronger authoring process.
- **Both judges assign the adapted dataset the maximum 5.0 primary score.** This ceiling effect prevents discrimination among stronger alternatives and can also reflect judge preference for a polished adaptive style, not only correctness.
- Adaptive rewriting changes text quality; it does not establish the accuracy of a future fine-tuned model. No model was trained or externally deployed.
- LLM judges are not human psychometricians or native-language reviewers. The secondary judge is only a robustness check.
- All five domains and all ratings are covered, but only ten items enter independent holdout evaluation. Bootstrap intervals remain wide and cannot support a universal claim about every questionnaire.
- English translations are model-assisted and should be reviewed before production use.
- The assistant remains unsuitable for diagnosis, treatment, employment, education, or other high-stakes decisions.

## Team and licence

Solo project: **GitHub @yafufig**. New generated text and demo are offered under **CC BY 4.0**. IPIP statements retain their original terms; see [DATA_SOURCES.md](DATA_SOURCES.md) and [LICENSE.md](LICENSE.md). No personal records, credentials, API caches, or model weights are published.
