# Submission checklist

This file maps the Participant Guide requirements to concrete artifacts in the current direct-English repository.

| Requirement | Artifact / status |
|---|---|
| Original dataset | `data/en/psychometric_seed_v1_en.csv` and `.jsonl` — 500 English prompt/completion pairs |
| Improved dataset through Adaption | Four direct English outputs in `data/en/direct-english-runs/slot-1/` through `slot-4/`; each contains raw and normalized English datasets with 500 ID-matched rows |
| Default improved dataset | `data/en/psychometric_adapted_v1_normalized_en.csv` and `.jsonl` — slot-1, fixed before results rather than selected by score |
| Underserved language or domain | Cautious psychometric interpretation without personality diagnosis; all public submission content is in English |
| Use case and intended users | `README.md` — researchers and survey practitioners; exact required behaviour and non-goals |
| Adaption features, settings and iterations | Four manifests in `data/en/direct-english-runs/`: English Blueprint, deduplication, prompt rephrasing, concise length and safety categories; `scripts/run_english_adaption.py` |
| Before/after evaluation | Per-run platform quality and independent blinded A/B scores in `data/en/direct-english-scores.json` |
| Independent evaluation unit and uncertainty | Ten held-out items per run, two per Big Five domain; paired cluster bootstrap, 10,000 draws; repeated runs are not pooled into a larger independent sample |
| About 10 sample rows from each version | Ten diverse demo examples per run in `demo_samples_en.json`; all 100 pairs per run in `pairs_en.json` |
| English summary and samples | `README.md`, `RESULTS.md`, `docs/index.html` and all per-run English sample files |
| README / write-up | `README.md` and `RESULTS.md`: use case, methods, all four results, limitations, team and reproduction; scientific basis linked to the author's preprint (README, section "Scientific basis") |
| Source and licence | `DATA_SOURCES.md`, `LICENSE.md`; new generated English text is CC BY 4.0, source-item terms are preserved |
| Demo of assistant and completed work | `docs/index.html`, published through GitHub Pages; slot-1 through slot-4 selector and Original/Adapted controls; **Image lab** with 16 procedural renderers, profile/rating controls, L6 overrides, selectable quick actions, PNG atlas and settings export; no language toggle or backend |
| Model training | Not run; it is optional and gives no automatic bonus |
| Public single project link | GitHub repository and GitHub Pages links in `README.md`; checked without authentication |
| Raw personal/confidential material | Not included: no respondent rows, private records, API keys, API caches or weights |
| Account verification | Separate step: registered team email and one PDF of Adaption account screenshots are not replaced by this repository |

Protocol v1.3 pre-registers the four direct runs and fixes slot-1 as the default before results. Every run and every valid holdout outcome is reported regardless of direction. Platform score is not a substitute for independent evaluation. Earlier source-language and translated-adapted artifacts are retained only locally and are not presented as direct English adaptation results.

Deadline (extended by the organisers): **15 December 2026, 11:59 PM IST**. Submit once, on one platform (Unstop or the Hackyard app).
