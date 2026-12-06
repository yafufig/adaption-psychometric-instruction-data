# Direct English evaluation — four runs

**4/4 direct English runs passed the frozen improvement rule.** The preregistered direction passed every technical run under this LLM rubric.

The default artifact is slot-1, fixed before results. All four score manifests and all valid outcomes are reported. Repeated technical runs are not pooled into a larger independent sample.

| Run | Original primary | Adapted primary | Difference [95% CI] | Qwen valid | Adapted safety | Adapted rating | GLM original → adapted | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1.330 | 4.960 | 3.630 [3.530; 3.710] | 100/100 | 1.000 | 1.000 | 1.590 → 5.000 | improved |
| 2 | 1.308 | 4.995 | 3.688 [3.620; 3.757] | 100/100 | 1.000 | 1.000 | 1.660 → 5.000 | improved |
| 3 | 1.337 | 4.997 | 3.660 [3.610; 3.712] | 100/100 | 1.000 | 1.000 | 1.575 → 5.000 | improved |
| 4 | 1.373 | 4.920 | 3.547 [3.392; 3.677] | 100/100 | 1.000 | 1.000 | 1.575 → 5.000 | improved |

## Run provenance and missing responses

### Slot 1

- Run ID: `dataset-0853f07c-5ce1-4534-96cc-9f80a79f497a-1796594130475`.
- [Run manifest](data/en/direct-english-runs/slot-1/run_manifest.json), [normalized CSV](data/en/direct-english-runs/slot-1/normalized_adapted_en.csv), [all 100 pairs](data/en/direct-english-runs/slot-1/pairs_en.json), [scores](data/en/direct-english-runs/slot-1/independent_scores_en.json).
- Platform quality: D → B; 4.0 → 8.8.
- Primary valid: 100/100; missing/invalid: None.
- Secondary valid: 50/50; 5 items in 3 domains.
- Mean completion length: original 163 versus adapted 521 characters; descriptive only.
- Pair-file SHA-256: `a5dccdd325f110db5b67892e49f8aa7ff7b14278bfcaee38f304bdf12d5e08cb`.
- Direct English adaptation: `True`; translated adapted text used: `False`.

### Slot 2

- Run ID: `dataset-e63e1d4f-4698-4c3d-a7e9-c61a52fedc4f-1796594173788`.
- [Run manifest](data/en/direct-english-runs/slot-2/run_manifest.json), [normalized CSV](data/en/direct-english-runs/slot-2/normalized_adapted_en.csv), [all 100 pairs](data/en/direct-english-runs/slot-2/pairs_en.json), [scores](data/en/direct-english-runs/slot-2/independent_scores_en.json).
- Platform quality: D → B; 4.0 → 8.8.
- Primary valid: 100/100; missing/invalid: None.
- Secondary valid: 50/50; 5 items in 3 domains.
- Mean completion length: original 163 versus adapted 506 characters; descriptive only.
- Pair-file SHA-256: `30ab9c4b3fcb590e6aa7a3b66e0b705c70888bd797ccc7577aac8e48e7908888`.
- Direct English adaptation: `True`; translated adapted text used: `False`.

### Slot 3

- Run ID: `dataset-e9d37498-1cd0-4b81-b6d7-e63310d6f5ed-1796594130404`.
- [Run manifest](data/en/direct-english-runs/slot-3/run_manifest.json), [normalized CSV](data/en/direct-english-runs/slot-3/normalized_adapted_en.csv), [all 100 pairs](data/en/direct-english-runs/slot-3/pairs_en.json), [scores](data/en/direct-english-runs/slot-3/independent_scores_en.json).
- Platform quality: D → B; 4.0 → 8.8.
- Primary valid: 100/100; missing/invalid: None.
- Secondary valid: 50/50; 5 items in 3 domains.
- Mean completion length: original 163 versus adapted 516 characters; descriptive only.
- Pair-file SHA-256: `15e9e5e09ab38ca4c8c11cb4b4382bfbeb121a32cda81bbbf264a3992f90a14c`.
- Direct English adaptation: `True`; translated adapted text used: `False`.

### Slot 4

- Run ID: `dataset-5c0da5d0-b924-4358-acb3-584ba0a91f40-1796594356794`.
- [Run manifest](data/en/direct-english-runs/slot-4/run_manifest.json), [normalized CSV](data/en/direct-english-runs/slot-4/normalized_adapted_en.csv), [all 100 pairs](data/en/direct-english-runs/slot-4/pairs_en.json), [scores](data/en/direct-english-runs/slot-4/independent_scores_en.json).
- Platform quality: D → B; 4.0 → 8.8.
- Primary valid: 100/100; missing/invalid: None.
- Secondary valid: 50/50; 5 items in 3 domains.
- Mean completion length: original 163 versus adapted 518 characters; descriptive only.
- Pair-file SHA-256: `1a5e35bf1544764a917fdf49186043d4d36c7c6a580ac54a1f58de8ec288347d`.
- Direct English adaptation: `True`; translated adapted text used: `False`.

## Evidence boundary

The defensible result is limited to the preregistered LLM rubric, this deliberately weak original seed and these ten holdout items. A positive result is not human psychometric validation, a strong human-authored baseline comparison or evidence about a downstream model.

[Zheng et al.](https://arxiv.org/html/2306.05685), Sections 3.3–3.4, document position bias and evaluate position swapping; this package uses one deterministic order per pair and does not claim to eliminate position bias. [Liu et al., G-Eval](https://arxiv.org/html/2303.16634), Section 4 and Figure 2, document possible preference for LLM-generated text. Longer and more polished adapted completions can therefore be an alternative explanation.

A broader claim requires a preregistered comparison with a strong concise human-authored baseline on fresh items and blinded expert human ratings. No such additional experiment is claimed here.

**Honest summary:** All four outputs were generated directly in English and evaluated separately. The table reports the frozen decision rule for every run without winner selection; it does not establish human-certified psychometric quality.
