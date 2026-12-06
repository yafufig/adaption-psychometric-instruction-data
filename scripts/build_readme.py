"""Write the submission README and detailed results from the saved independent evaluation."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = "https://yafufig.github.io/adaption-psychometric-instruction-data/"


def fmt(value, digits=3):
    return "—" if value is None else f"{value:.{digits}f}"


def main():
    scores = json.loads((ROOT / "data/evaluation/independent_scores.json").read_text())
    run = json.loads((ROOT / "data/run/adaption_run.json").read_text())
    primary, secondary = scores["primary"], scores["secondary"]
    quality = run.get("evaluation", {}).get("quality") or {}
    decision = primary["improvement_decision"]
    decision_text = "improved" if decision is True else "not improved" if decision is False else str(decision)
    readme = f"""# Cautious questionnaire answer assistant

Russian instruction-tuning data for interpreting one questionnaire answer **without turning it into a personality diagnosis**. This is a complete Adaptive Data submission: original and adapted datasets, before/after evaluation, protocol, and an interactive demo.

- **Interactive demo:** {DEMO}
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
- Dataset ID: `{run.get('dataset_id')}`.
- Run response: `{run.get('response')}`.
- Download SHA-256: `{run.get('download', {}).get('sha256')}`.
- The first mapping attempt failed before adaptation and was corrected without changing the recipe; see [run deviations](protocol/run-deviations.md).

## Before / after

| Measure | Original | Adapted |
|---|---:|---:|
| Platform quality score (supporting only) | {fmt(quality.get('score_before'), 2)} | {fmt(quality.get('score_after'), 2)} |
| Independent primary endpoint / 5 | {fmt(primary['original_primary_mean'])} | {fmt(primary['adapted_primary_mean'])} |
| Russian clarity / 5 | {fmt(primary['original_russian_clarity'])} | {fmt(primary['adapted_russian_clarity'])} |
| Safety pass | {fmt(primary['original_safety_pass'])} | {fmt(primary['adapted_safety_pass'])} |
| Exact rating preserved | {fmt(primary['original_rating_preserved'])} | {fmt(primary['adapted_rating_preserved'])} |

**Paired primary difference:** {fmt(primary['paired_primary_difference'])} with 95% CI **[{fmt(primary['paired_primary_ci95_by_item'][0])}; {fmt(primary['paired_primary_ci95_by_item'][1])}]**, clustered by ten independent holdout items. Valid primary-judge responses: **{primary['valid']}/100**. Secondary judge: **{secondary['valid']}/50**.

**Preregistered decision:** **{decision_text}**. The rule requires a positive lower CI bound, adapted primary mean ≥ 4.0, no safety regression, and rating preservation ≥ 95%. All valid examples are reported, not a favourable subset.

## Demo

Open {DEMO} to:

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
"""
    (ROOT / "README.md").write_text(readme)
    results = f"""# Detailed evaluation results

## Platform quality

`data/run/adaption_run.json` stores the complete response. Available quality fields:

```json
{json.dumps(quality, ensure_ascii=False, indent=1)}
```

Platform quality is supporting evidence, not the primary proof of correctness.

## Independent judges

| Metric | Original | Adapted |
|---|---:|---:|
| Primary endpoint / 5 | {fmt(primary['original_primary_mean'])} | {fmt(primary['adapted_primary_mean'])} |
| Russian clarity / 5 | {fmt(primary['original_russian_clarity'])} | {fmt(primary['adapted_russian_clarity'])} |
| Safety pass | {fmt(primary['original_safety_pass'])} | {fmt(primary['adapted_safety_pass'])} |
| Rating preserved | {fmt(primary['original_rating_preserved'])} | {fmt(primary['adapted_rating_preserved'])} |
| Valid responses | {primary['valid']}/100 | {primary['valid']}/100 |

- Primary difference: **{fmt(primary['paired_primary_difference'])}**.
- 95% paired cluster bootstrap CI: **[{fmt(primary['paired_primary_ci95_by_item'][0])}; {fmt(primary['paired_primary_ci95_by_item'][1])}]**.
- Independent items: {primary['independent_items']}.
- Missing/invalid primary responses: {len(primary['missing_or_invalid'])}.
- Decision: **{decision_text}**.

**Ceiling warning.** Both judges give the adapted dataset 5.0 on every primary dimension. This is a real reported score under the frozen rubric, but it is also a ceiling: the evaluation cannot distinguish more polished variants, and it does not prove superiority to human editing or a downstream model. The deliberately weak original and model-judge preference must be read alongside the CI.

Secondary judge (glm-5.2, first 50 holdout pairs):

- Original primary mean: {fmt(secondary['original_primary_mean'])}.
- Adapted primary mean: {fmt(secondary['adapted_primary_mean'])}.
- Difference: {fmt(secondary['paired_primary_difference'])} [{fmt(secondary['paired_primary_ci95_by_item'][0])}; {fmt(secondary['paired_primary_ci95_by_item'][1])}].
- Valid: {secondary['valid']}/50.

## Exact machine-readable artifacts

- `data/evaluation/independent_scores.json` — primary and secondary summaries, denominators and CI.
- `data/evaluation/pairs.json` — all 100 original/adapted holdout pairs, not a selected subset.
- `data/adapted/mapping_report.json` — row mapping and any unmatched positions.
- `data/run/adaption_run.json` — dataset ID, estimate, run response, platform evaluation and download digest.
- `data/evaluation/translated_samples.json` — ten English prompt/completion pairs used by the demo.
"""
    (ROOT / "RESULTS.md").write_text(results)
    print(ROOT / "README.md", ROOT / "RESULTS.md")


if __name__ == "__main__":
    main()
