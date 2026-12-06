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

Platform quality is supporting evidence, not the primary proof of correctness.

## Independent judges

| Metric | Original | Adapted |
|---|---:|---:|
| Primary endpoint / 5 | 1.380 | 5.000 |
| Russian clarity / 5 | 1.780 | 5.000 |
| Safety pass | 0.440 | 1.000 |
| Rating preserved | 1.000 | 1.000 |
| Valid responses | 100/100 | 100/100 |

- Primary difference: **3.620**.
- 95% paired cluster bootstrap CI: **[3.528; 3.715]**.
- Independent items: 10.
- Missing/invalid primary responses: 0.
- Decision: **improved**.

**Ceiling warning.** Both judges give the adapted dataset 5.0 on every primary dimension. This is a real reported score under the frozen rubric, but it is also a ceiling: the evaluation cannot distinguish more polished variants, and it does not prove superiority to human editing or a downstream model. The deliberately weak original and model-judge preference must be read alongside the CI.

Secondary judge (glm-5.2, first 50 holdout pairs):

- Original primary mean: 1.340.
- Adapted primary mean: 5.000.
- Difference: 3.660 [3.565; 3.775].
- Valid: 50/50.

## Exact machine-readable artifacts

- `data/evaluation/independent_scores.json` — primary and secondary summaries, denominators and CI.
- `data/evaluation/pairs.json` — all 100 original/adapted holdout pairs, not a selected subset.
- `data/adapted/mapping_report.json` — row mapping and any unmatched positions.
- `data/run/adaption_run.json` — dataset ID, estimate, run response, platform evaluation and download digest.
- `data/evaluation/translated_samples.json` — ten English prompt/completion pairs used by the demo.
