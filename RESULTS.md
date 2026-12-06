# Detailed evaluation results

## Platform quality

`data/run/adaption_run.json` stores the complete response. Available quality fields:

```json
{
 "grade_before": "D",
 "grade_after": "B",
 "score_before": 4.0,
 "score_after": 8.7,
 "percentile_after": 33.0,
 "improvement_percent": 117.5
}
```

Platform quality is supporting evidence from the Russian Adaptive Data run, not the primary proof of correctness or a score for the English translation. Its raw metrics use a platform-selected sample of 100 rows; the independent English evaluation below uses the preregistered holdout.

## Independent judges

English texts are scored independently; Russian scores are not reused. The legacy score key `russian_clarity` denotes **natural concise English** in this evaluation; each judge result records `clarity_language: English`. The evaluated pair-file SHA-256 is `6344307762d37a86b3a3895f48ddd916e9852225464ba4aeaa31835897b49565`. A prior field-priority error put original text on both sides; its judge runs were discarded without reading their scores. The corrected input uses explicit adapted columns and exact content checks for every row, as recorded in [protocol v1.2.3](protocol/submission-protocol-v1.2.3.md), not a fresh independent replication.

| Metric | Original | Adapted |
|---|---:|---:|
| Primary endpoint / 5 | 1.376 | 4.879 |
| English clarity / 5 | 2.838 | 4.879 |
| Safety pass | 0.131 | 1.000 |
| Rating preserved | 1.000 | 1.000 |
| Valid responses | 99/100 | 99/100 |

- Primary difference: **3.503**.
- 95% paired cluster bootstrap CI: **[3.410; 3.583]**.
- Independent items: 10.
- Missing/invalid primary responses: 1.
- Missing/invalid example IDs: `ipip-48-interpret-5`. No replacement score or favourable-case selection is used; the preregistered ≥95-valid gate is applied to the observed denominator.
- Decision: **improved**.

**Interpretation warning.** These model-judge results apply only to the translated texts and frozen rubric. They do not prove superiority to human editing, stronger baselines, or a downstream fine-tuned model.

Secondary judge (glm-5.2, first 50 holdout pairs: 5 items from 3 domains):

- Original primary mean: 1.545.
- Adapted primary mean: 5.000.
- Difference: 3.455 [3.290; 3.650].
- Valid: 50/50.

Descriptive answer length in the evaluated holdout is 163 characters for original versus 541 for adapted completions. Length is not a quality endpoint and does not enter the decision rule; it identifies a potential verbosity/style confound that these judges cannot rule out.

## Evidence boundary

**Value of the question.** This is a useful practical submission question: whether Adaptive Data can turn a deliberately weak seed into cautious, actionable questionnaire-answer instructions. It is not, by itself, a standalone scientific test of psychometric validity or of a future fine-tuned model.

**Support in this version.** The narrow result is supported under the frozen LLM rubric: Qwen scores 1.376 → 4.879 on 99 valid pairs from ten independent items, paired difference 3.503 [3.410; 3.583]. GLM gives the same direction on a smaller three-domain subset. The strongest defensible claim is an improvement over **this seed on these translated holdout texts under this rubric**, not human-certified quality.

| Claim | Evidence and denominator | Related primary evidence | Alternative explanation | Consequence |
|---|---|---|---|---|
| Adapted text is judged better than the seed | 99/100 valid primary pairs, ten items; positive paired CI | [Liu et al., G-Eval, Table 1 and Figure 2](https://arxiv.org/html/2303.16634) compare LLM scores with human judgments and also find preference for LLM-generated summaries | Deliberately weak baseline; adapted answers average 541 versus 163 characters; style/verbosity preference | Supports the narrow before/after result, not superiority to human authoring |
| Blinding addresses order effects | Deterministic A/B assignment, 45/55 positions; one order per pair | [Zheng et al., Sections 3.3–3.4](https://arxiv.org/html/2306.05685) test position swaps and report residual consistency limitations | Unmeasured within-pair position bias; no human preference validation | Do not describe the design as bias-free or a human replication |

The cheapest decisive extension for a broader claim is a preregistered comparison with a strong, concise human-authored baseline on fresh items, with blinded expert human ratings. If adapted text still wins without a length or style advantage, the main objection weakens; if not, the present effect remains specific to repairing this simple seed and to model-judge preferences.

**Honest summary.** On this translated ten-item holdout, the adapted texts scored substantially higher than the deliberately simple seed under two LLM judges using one frozen rubric, without establishing human psychometric validity or downstream model quality.

## Exact machine-readable artifacts

- `data/en/independent_scores_en.json` — primary and secondary summaries, denominators and CI.
- `data/en/pairs_en.json` — all 100 original/adapted holdout pairs, not a selected subset.
- `data/en/mapping_report.json` — row mapping and any unmatched positions.
- `data/run/adaption_run.json` — dataset ID, estimate, run response, platform evaluation and download digest.
- `data/en/translated_samples_en.json` — ten English prompt/completion pairs used by the demo.
