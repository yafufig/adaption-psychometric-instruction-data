# Data, model and licence sources

## IPIP statement texts

- Provider: **Open-Source Psychometrics Project**, IPIP-FFM public item bank, release 8 November 2018.
- Original archive: https://openpsychometrics.org/_rawdata/IPIP-FFM-data-8Nov2018.zip
- Archive SHA-256: `d19ca933d974c371a48896c7dce61c005780953c21fe88bb9a95382d8ef22904`.
- Used material: the 50 statement texts and their domain/key metadata in `data/source/ipip50_items.json`.
- Original terms and codebook govern those statements. Inclusion is attribution, not a claim that the whole archive is CC0 or that respondent records are redistributed.

**No respondent rows or personality profiles are used.** The instruction examples are generated from statement texts and ratings 1–5, not from actual people.

## Generated prompts and completions

The source-language prompts/completions were generated deterministically before adaptation. Adapted source-language completions were produced by **Adaption Adaptive Data**, using the exact run recorded in `data/run/adaption_run.json`. Complete English versions were translated by the ID-preserving pipeline below. Only English text is published in this package; source-language rows and earlier source-language scores are retained in a local archive, not in the public repository. New English text is offered under **Creative Commons Attribution 4.0 International (CC BY 4.0)**:

https://creativecommons.org/licenses/by/4.0/

Attribution: “Psychometric instruction dataset contributors, 2026, built using public IPIP statement texts.”

## Adaption and evaluation models

- Adaptive Data run: `datasets.run` with deduplication, prompt rephrasing, concise length, safety categories `harassment` and `hate`, and the frozen Blueprint recorded in `data/run/adaption_run.json`.
- Primary independent judge: `qwen3.5-397b`, temperature 0, reasoning `none`, JSON output, `store=false`.
- Secondary judge: `glm-5.2`, same settings, first 50 holdout pairs.
- English dataset translator: `qwen3.5-397b`, temperature 0, JSON output, consecutive batches of 20 original rows and five adapted rows, `store=false`.
- English judges use the same frozen primary dimensions and decision rule as the Russian evaluation. Natural concise English replaces natural concise Russian for the clarity dimension; the legacy machine-readable key `russian_clarity` is retained for schema compatibility and explicitly labelled in the English results.

## Complete English outputs and provenance

- Main files: `data/en/psychometric_seed_v1_en.csv` and `data/en/psychometric_adapted_v1_normalized_en.csv`, each with a corresponding JSONL file.
- `data/en/normalized_translation_manifest.json` records source/output SHA-256 digests, model, row counts and the translation script digest. Source-language files are marked as local-only.
- `data/en/source_numeric_fingerprints.json` preserves ordered numeric tokens and source hashes for all 500 IDs without publishing source-language text. English normalization uses it to verify ratings and other numeric annotations.
- `scripts/translate_normalized.py` preserves every `example_id`, item, domain, rating, split and task type. It translates prompt/completion fields without selecting or dropping examples.
- `data/en/mapping_report.json` records the original↔adapted mapping and exact content-identity check; `data/en/pairs_en.json` contains all 100 holdout pairs. Protocol v1.2.3 requires explicit `adapted_prompt`/`adapted_completion` columns and forbids fallback to original text for normalized English pairs. The score manifest records the pair-file SHA-256. English scores are computed separately and saved in `data/en/independent_scores_en.json`.
- The built-in `datasets.translate` output was inspected first. It returned only `original_prompt`, `original_completion`, empty enhanced fields, target-language fields and `translation_join_id`, losing the metadata required for paired evaluation. Its responses and hashes remain in `data/en/translation_run.json` as a technical record only; those files are **not** the evaluated English datasets.
- The main English files supersede the earlier built-in output paths recorded in that technical manifest. No claim of valid evaluation is based on the built-in translation export.

## Evaluation methodology references

These primary papers motivate the controls and limitations; neither validates this particular dataset or substitutes for human review.

- [Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*](https://arxiv.org/html/2306.05685), Sections 3.3–3.4 and 4.1–4.2: examines position, verbosity and self-enhancement biases and compares LLM/human preferences using 80 MT-Bench questions, about 3K expert votes and 3K arena votes. Our A/B position is deterministically assigned by `example_id` (45/55 positions in this holdout), but we do not score every pair twice in reversed positions. The second judge is a robustness check, not a human replication.
- [Liu et al., *G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment*](https://arxiv.org/html/2303.16634), Table 1, Section 4 and Figure 2: evaluates rubric-based scoring against human judgments on summarization and dialogue benchmarks and reports a preference for LLM-generated summaries even in groups where human judges preferred human-written ones. This is directly relevant to the possibility that polished adapted text receives inflated model-judge scores here.

Provider documentation:

- [Adaptive Data quickstart](https://docs.adaptionlabs.ai/adaptive-data-quickstart/)
- [Configure Adaptive Data](https://docs.adaptionlabs.ai/adaptive-data/configure-adaptive-data/)
- [Evaluate dataset quality](https://docs.adaptionlabs.ai/adaptive-data/evaluate-dataset-quality/)

No credentials, API response caches, raw judge transcripts, model weights, or paid model training artifacts are included in the public package. Only generated dataset text and aggregate evaluation results are published.
