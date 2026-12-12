# Cautious questionnaire answer assistant — direct English Adaptive Data

This package contains **four direct English Adaptive Data runs** for interpreting one questionnaire answer without turning it into a personality diagnosis. The input to Adaptive Data was English and every adapted output was generated in English directly. **No translated adapted text is used in these four runs.**

- **Interactive four-run demo:** https://yafufig.github.io/adaption-psychometric-instruction-data/
- **Original English dataset:** [`data/en/psychometric_seed_v1_en.csv`](data/en/psychometric_seed_v1_en.csv) and [JSONL](data/en/psychometric_seed_v1_en.jsonl)
- **Default adapted English dataset:** [`data/en/psychometric_adapted_v1_normalized_en.csv`](data/en/psychometric_adapted_v1_normalized_en.csv) and [JSONL](data/en/psychometric_adapted_v1_normalized_en.jsonl)
- **All four score manifests:** [`data/en/direct-english-scores.json`](data/en/direct-english-scores.json)
- **Detailed results:** [RESULTS.md](RESULTS.md)
- **Direct-run protocol:** [v1.3](protocol/submission-protocol-v1.3.md); [requirements checklist](SUBMISSION_CHECKLIST.md)
- **Sources and licences:** [DATA_SOURCES.md](DATA_SOURCES.md), [LICENSE.md](LICENSE.md)

**Default run: `slot-1`, fixed before seeing results.** It is not the run with the highest score. All four runs use the same 500 English source rows, source SHA-256 `96fc66fa98f471bbc80ffa61d807c8ed2ef2a6b2de3ed1dca28439fdaa7d2f26`, and the same English Blueprint. Slot labels identify technical runs only; no credentials are published.

## Scientific basis: why the assistant must be cautious

This dataset is the applied side of a research preprint by the same author: **Dmitrii Iarochkin, "Poor respondents, useful priors: language models against a fair rival in sealed survey tests"** (preprint v1.9, December 2026; [short PDF](https://github.com/yafufig/text-vs-cohort-clean/releases/download/v1.9/text-vs-cohort-short-v1.9.pdf), [full PDF](https://github.com/yafufig/text-vs-cohort-clean/releases/download/v1.9/text-vs-cohort-full-v1.9.pdf), [code and data](https://github.com/yafufig/text-vs-cohort-clean)). In sealed, pre-registered tests on 5,600 respondents, hosted and fine-tuned language models predicted a person's unseen questionnaire answers worse than a regression on the same answers, and often worse than the item average. All 13 published Twin-2K-500 digital twins (GPT-4.1, Gemini-2.5-Flash and others) were less accurate than copying the person's own earlier answer. What the models do know is how questionnaire items relate: used as a prior, their judged item correlations helped small samples. This is why the assistant in this dataset interprets one answer cautiously, keeps the item and rating, and does not infer a personality profile or a diagnosis from it.

## Second dataset: GSS opinion explainer

[`gss-opinion/`](gss-opinion/README.md) holds 800 rows built from real GSS 2021–22 profiles. A cross-fitted cohort model supplies calibrated opinion probabilities, and Adaptive Data teaches an assistant to explain them. Three Blueprint iterations raised the share of answers that pass the numeric gate (every profile percentage stated, no invented numbers) from 30 % to 98 %; all profile and population percentages appear in about 60 % of v3 answers, because many compare only the most likely option with the population, and both blinded judges rated v3 better than the seed in all four runs. The first two iterations are documented as a negative result: the platform's quality score rose while the numbers were silently rewritten.

## Intended use

The intended users are researchers and survey practitioners interpreting a respondent's answer to one public IPIP statement. The assistant should preserve the item and rating, distinguish limited evidence from a personality or clinical inference, and suggest a safe next step. It does not score personality and is not a diagnostic, medical or high-stakes decision tool.

## Results across all four runs

| Run | Platform quality before → after | Original primary / 5 | Adapted primary / 5 | Paired difference [95% CI] | Qwen valid | GLM adapted / 5 | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| [1](data/en/direct-english-runs/slot-1/normalized_adapted_en.csv) | 4.0 → 8.8 | 1.330 | 4.960 | 3.630 [3.530; 3.710] | 100/100 | 5.000 | improved |
| [2](data/en/direct-english-runs/slot-2/normalized_adapted_en.csv) | 4.0 → 8.8 | 1.308 | 4.995 | 3.688 [3.620; 3.757] | 100/100 | 5.000 | improved |
| [3](data/en/direct-english-runs/slot-3/normalized_adapted_en.csv) | 4.0 → 8.8 | 1.337 | 4.997 | 3.660 [3.610; 3.712] | 100/100 | 5.000 | improved |
| [4](data/en/direct-english-runs/slot-4/normalized_adapted_en.csv) | 4.0 → 8.8 | 1.373 | 4.920 | 3.547 [3.392; 3.677] | 100/100 | 5.000 | improved |

**4/4 direct English runs passed the frozen improvement rule.** The preregistered direction passed every technical run under this LLM rubric. Each row is evaluated separately on 100 holdout pairs from ten independent items. GLM evaluates the first 50 pairs (five items from three domains). Platform quality is supporting evidence only.

See [RESULTS.md](RESULTS.md) for missing-response IDs, safety/rating outcomes, run manifests and limitations.

## Demo and downloads

The demo opens on **adapted English from slot-1**. Use the run selector to compare all four direct outputs, switch Original/Adapted, and filter by domain, rating or text. Every run has a downloadable English CSV and aggregate score JSON. There is no hidden backend or live model call. **Image lab** adds 16 procedural renderers (L0–L6 and L4 v1–v5), editable profile/rating parameters, 13 L6 visual-channel overrides, selectable quick actions, a PNG atlas and settings export. It is a deterministic browser implementation, not a byte-for-byte reproduction of the Python research renders or a new model evaluation.

## Reproduce

Python 3.13 is recommended. Install `requirements.txt` and configure `ADAPTION_API_KEY` locally. In the standalone commands below, `--slot` selects the artifact directory; the credential itself comes from the local secret environment.

```bash
python scripts/run_english_adaption.py --slot 1 estimate
python scripts/run_english_adaption.py --slot 1 run
python scripts/run_english_adaption.py --slot 1 download
python scripts/evaluate_direct.py --slot 1 normalize
python scripts/evaluate_direct.py --slot 1 judge qwen
python scripts/evaluate_direct.py --slot 1 judge glm --limit 50
python scripts/evaluate_direct.py --slot 1 analyze
python scripts/evaluate_direct.py --slot 1 translate
python scripts/build_direct_submission.py
```

Repeat with slots 2, 3 and 4 for the complete comparison. Provider calls can incur charges. Do not infer that repeated runs on the same items are independent human replications.

## Limitations

- The source is synthetic instruction data built from 50 public IPIP statements, not respondent records.
- The original baseline is deliberately simple. Improvement does not establish superiority to strong human authoring.
- Four runs repeat the same input and evaluation items; they are not four independent datasets. Results are not pooled into a larger independent sample.
- LLM judges are not human psychometricians. Each pair is judged in one deterministic A/B position, so position and polished-style/verbosity biases remain possible.
- The secondary judge covers only the first 50 pairs, five items from three domains.
- Direct English generation does not validate a future fine-tuned model. No model was trained or externally deployed.
- The assistant is unsuitable for diagnosis, treatment, employment, education or other high-stakes decisions.

## Team and licence

Solo project: **Dmitrii Iarochkin (GitHub @yafufig)**. New generated English text and demo are offered under **CC BY 4.0**. IPIP statements retain their original terms; see [DATA_SOURCES.md](DATA_SOURCES.md) and [LICENSE.md](LICENSE.md). No personal records, credentials, API caches or model weights are published.
