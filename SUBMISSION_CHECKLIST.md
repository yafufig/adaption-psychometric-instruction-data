# Submission checklist

This file maps the Participant Guide requirements to concrete artifacts in this repository.

| Requirement | Artifact / status |
|---|---|
| Original dataset | `data/original/psychometric_seed_v1.csv` and `.jsonl` — 500 prompt/completion pairs |
| Improved dataset through Adaption | `data/adapted/psychometric_adapted_v1.csv` — 500 normalized adapted pairs |
| Underserved language or domain | Russian, cautious psychometric interpretation without personality diagnosis |
| Use case and intended users | `README.md` — researchers and survey practitioners; exact required behaviour and non-goals |
| Adaption features, settings and iterations | `scripts/run_adaption.py` and `data/run/adaption_run.json`: deduplication, prompt rephrasing, concise length, safety categories, frozen Blueprint, one completed run |
| Before/after evaluation | Platform quality in `data/run/adaption_run.json`; independent blinded A/B scores in `data/evaluation/independent_scores.json` |
| Independent evaluation unit and uncertainty | Ten held-out items, two per Big Five domain; paired cluster bootstrap, 10,000 draws |
| About 10 sample rows from each version | `data/evaluation/pairs.json` — all 100 pairs, plus ten diverse demo examples in `data/evaluation/translated_samples.json` |
| English summary and translated samples | Interactive English view in `docs/index.html` and `data/evaluation/translated_samples.json` |
| README / write-up | `README.md` and `RESULTS.md`: use case, methods, results, limitations, team, reproduction |
| Source and licence | `DATA_SOURCES.md`, `LICENSE.md`; new generated text is CC BY 4.0, source-item terms are preserved |
| Demo of assistant and completed work | `docs/index.html`, published through GitHub Pages; original/adapted and Russian/English controls |
| Model training | Not run; it is optional and gives no automatic bonus |
| Public single project link | GitHub repository and GitHub Pages links in `README.md`; checked without authentication |
| Raw personal/confidential material | Not included: no respondent rows, private records, API keys, API caches, or weights |
| Account verification | Separate step: registered team email and one PDF of Adaption account screenshots are not replaced by this repository |

The pre-registered decision and every valid holdout result are reported regardless of whether they favour the adapted dataset. Platform score is not used as a substitute for independent evaluation.
