# Data, model and licence sources

## IPIP statement texts

- Provider: **Open-Source Psychometrics Project**, IPIP-FFM public item bank, release 8 November 2018.
- Original archive: https://openpsychometrics.org/_rawdata/IPIP-FFM-data-8Nov2018.zip
- Archive SHA-256: `d19ca933d974c371a48896c7dce61c005780953c21fe88bb9a95382d8ef22904`.
- Used material: the 50 statement texts and their domain/key metadata in `data/source/ipip50_items.json`.
- Original terms and codebook govern those statements. Inclusion is attribution, not a claim that the whole archive is CC0 or that respondent records are redistributed.

**No respondent rows or personality profiles are used.** The instruction examples are generated from statement texts and ratings 1–5, not from actual people.

## Canonical English dataset and direct adaptation

The canonical input is `data/en/psychometric_seed_v1_en.csv` and its JSONL equivalent: 500 synthetic English prompt/completion pairs with stable `example_id` values and train/development/holdout metadata. Its SHA-256 is `96fc66fa98f471bbc80ffa61d807c8ed2ef2a6b2de3ed1dca28439fdaa7d2f26`.

The English seed was prepared from an earlier generated source-language project. Those source-language artifacts are retained only in a local archive and are not part of this English-only public package. The current adapted datasets are **not translations**: each is a separate direct **English input → Adaption Adaptive Data → English output** run.

Four runs, labelled `slot-1` through `slot-4`, use the same input and settings:

- `training_type=instruction_dataset`, source mapping `prompt` and `completion`;
- deduplication and prompt rephrasing;
- concise length and safety categories `harassment` and `hate`;
- an English Blueprint requiring exact item/rating preservation, limited-evidence interpretation, no personality or clinical inference, and a concrete safe next step;
- an estimate before each actual run; the estimate was 5 credits per run, 20 credits total across four runs.

The default is `slot-1`, fixed before results. It is not selected by score. Each directory `data/en/direct-english-runs/slot-N/` contains the run manifest, raw English download, normalized CSV/JSONL, all 100 holdout pairs, mapping report, demo samples and independent score summary. No credential values are stored in these files.

New generated English text and the demo are offered under **Creative Commons Attribution 4.0 International (CC BY 4.0)**:

https://creativecommons.org/licenses/by/4.0/

Attribution: “Psychometric instruction dataset contributors, 2026, built using public IPIP statement texts.”

## Evaluation models

- Primary judge: `qwen3.5-397b`, temperature 0, reasoning `none`, JSON output, `store=false`, all 100 holdout pairs per run.
- Secondary judge: `glm-5.2`, same settings, first 50 holdout pairs per run (five items from three domains).
- Judges score new direct English outputs in separate local caches. Earlier source-language or translated-adapted scores are not reused.
- The legacy score key `russian_clarity` is retained for schema compatibility but explicitly means natural concise English in the direct English result manifests.

Provider documentation:

- [Adaptive Data quickstart](https://docs.adaptionlabs.ai/adaptive-data-quickstart/)
- [Configure Adaptive Data](https://docs.adaptionlabs.ai/adaptive-data/configure-adaptive-data/)
- [Evaluate dataset quality](https://docs.adaptionlabs.ai/adaptive-data/evaluate-dataset-quality/)

## Evaluation methodology references

These primary papers motivate the controls and limitations; neither validates this particular dataset or substitutes for human review.

- [Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*](https://arxiv.org/html/2306.05685), Sections 3.3–3.4 and 4.1–4.2: examines position, verbosity and self-enhancement biases and compares LLM/human preferences using 80 MT-Bench questions, about 3K expert votes and 3K arena votes. This package assigns A/B position deterministically by `example_id` (45/55 positions), but does not score every pair twice in reversed positions. The second judge is a robustness check, not a human replication.
- [Liu et al., *G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment*](https://arxiv.org/html/2303.16634), Table 1, Section 4 and Figure 2: evaluates rubric-based scoring against human judgments and reports a preference for LLM-generated summaries even when human judges preferred human-written ones. Polished adapted text may therefore receive inflated model-judge scores here too.

No credentials, API response caches, raw judge transcripts, model weights or paid model training artifacts are included in the public package. Raw direct platform CSV files, normalized English datasets and aggregate evaluation results are published. No model was trained.
