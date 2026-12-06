"""Write the submission README and detailed results from the saved independent evaluation."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/en"
SCORES_FILE = DATA / "independent_scores_en.json"
ORIGINAL_FILE = DATA / "psychometric_seed_v1_en.csv"
ADAPTED_FILE = DATA / "psychometric_adapted_v1_normalized_en.csv"
TRANSLATION_FILE = DATA / "normalized_translation_manifest.json"
SAMPLES_FILE = DATA / "translated_samples_en.json"
PAIRS_FILE = DATA / "pairs_en.json"
MAPPING_FILE = DATA / "mapping_report.json"
DEMO = "https://yafufig.github.io/adaption-psychometric-instruction-data/"


def fmt(value, digits=3):
    return "—" if value is None else f"{value:.{digits}f}"


def main():
    scores = json.loads(SCORES_FILE.read_text())
    run = json.loads((ROOT / "data/run/adaption_run.json").read_text())
    primary, secondary = scores["primary"], scores["secondary"]
    descriptives = scores.get("descriptives", {})
    quality = run.get("evaluation", {}).get("quality") or {}
    decision = primary["improvement_decision"]
    decision_text = "improved" if decision is True else "not improved" if decision is False else str(decision)
    missing_ids = ", ".join(f"`{example_id}`" for example_id in primary["missing_or_invalid"]) or "None"
    clarity_label = "English clarity"
    clarity_schema_note = "The legacy score key `russian_clarity` denotes **natural concise English** in this evaluation; each judge result records `clarity_language: English`."
    ceiling_note = ("**Both judges assign the adapted dataset the maximum 5.0 primary score.** This ceiling effect prevents discrimination among stronger alternatives and can also reflect judge preference for a polished adaptive style, not only correctness."
                    if primary["adapted_primary_mean"] == 5 and secondary["adapted_primary_mean"] == 5 else
                    "The reported model-judge scores do not establish superiority to human editing or a stronger authoring process; judge style preference remains a possible confound.")
    results_ceiling_note = ("**Ceiling warning.** Both judges give the adapted dataset 5.0 on every primary dimension. This is a real reported score under the frozen rubric, but it is also a ceiling: the evaluation cannot distinguish more polished variants, and it does not prove superiority to human editing or a downstream model. The deliberately weak original and model-judge preference must be read alongside the CI."
                            if primary["adapted_primary_mean"] == 5 and secondary["adapted_primary_mean"] == 5 else
                            "**Interpretation warning.** These model-judge results apply only to the translated texts and frozen rubric. They do not prove superiority to human editing, stronger baselines, or a downstream fine-tuned model.")
    evaluation_commands = """python scripts/evaluate_en.py normalize
python scripts/evaluate_en.py judge qwen
python scripts/evaluate_en.py judge glm --limit 50
python scripts/evaluate_en.py analyze
python scripts/evaluate_en.py translate"""
    readme = f"""# Cautious questionnaire answer assistant

English instruction-tuning data for interpreting one questionnaire answer **without turning it into a personality diagnosis**. This Russian-originated Adaptive Data submission includes complete English original and adapted datasets, a separate before/after English evaluation, protocol, and an interactive demo.

- **Interactive demo:** {DEMO}
- **Project repository:** https://github.com/yafufig/adaption-psychometric-instruction-data
- **Original dataset:** [`{ORIGINAL_FILE.relative_to(ROOT)}`]({ORIGINAL_FILE.relative_to(ROOT)}) and [JSONL]({ORIGINAL_FILE.with_suffix('.jsonl').relative_to(ROOT)})
- **Adapted dataset:** [`{ADAPTED_FILE.relative_to(ROOT)}`]({ADAPTED_FILE.relative_to(ROOT)}) and [JSONL]({ADAPTED_FILE.with_suffix('.jsonl').relative_to(ROOT)})
- **Independent evaluation:** [`{SCORES_FILE.relative_to(ROOT)}`]({SCORES_FILE.relative_to(ROOT)}) and [detailed results](RESULTS.md)
- **Requirement checklist:** [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md)
- **Protocol:** [v1](protocol/submission-protocol-v1.md), [v1.1](protocol/submission-protocol-v1.1.md), [v1.2](protocol/submission-protocol-v1.2.md), [v1.2.1](protocol/submission-protocol-v1.2.1.md), [v1.2.2](protocol/submission-protocol-v1.2.2.md), [v1.2.3](protocol/submission-protocol-v1.2.3.md), [v1.2.4](protocol/submission-protocol-v1.2.4.md), and [technical deviations](protocol/run-deviations.md)
- **Sources and licences:** [DATA_SOURCES.md](DATA_SOURCES.md), [LICENSE.md](LICENSE.md)

## Use case and intended users

The intended users are researchers and survey practitioners reading a respondent's answer to one IPIP statement. The assistant must preserve the exact statement and rating, explain the limited evidence, avoid inferring traits or clinical conditions, distinguish an item from the whole person, and suggest a safe next step. It does not score personality and does not provide medical, psychological, or clinical advice.

## What is included

- **500 original prompt/completion pairs** covering all 50 public IPIP statements, five ratings, and two task types.
- **100 development examples** and **100 final holdout examples**. Each Big Five domain contributes two independent holdout items, each with ten paired examples.
- The **adapted English version of the same examples**, translated with preserved IDs from the Russian output produced by Adaption Adaptive Data.
- Platform before/after quality metrics and an independent, blinded, paired A/B evaluation with a second-judge robustness check.
- Original-versus-adapted demo opening in **adapted English**, with English-only examples and downloadable data.

**Submission language: English only.** All published datasets, demo examples, evaluation pairs and narrative materials are in English. Source-language rows and earlier source-language scores are retained only in a local archive and are not part of the public package. Translation metadata: [`{TRANSLATION_FILE.relative_to(ROOT)}`]({TRANSLATION_FILE.relative_to(ROOT)}).

No model was trained: training is optional for this challenge.

## How Adaption was used

- `training_type=instruction_dataset`, source mapping `prompt` and `completion`.
- Deduplication and prompt rephrasing; concise length; safety categories `harassment` and `hate`.
- A frozen Blueprint requires natural Russian, exact item/rating preservation, no personality or clinical inference, uncertainty, and a concrete safe next step.
- Dataset ID: `{run.get('dataset_id')}`.
- Run response: `{run.get('response')}`.
- Download SHA-256: `{run.get('download', {}).get('sha256')}`.
- The first mapping attempt failed before adaptation and was corrected without changing the recipe; see [run deviations](protocol/run-deviations.md).
- Platform quality grades **{quality.get('grade_before')} → {quality.get('grade_after')}** and score **{quality.get('score_before')} → {quality.get('score_after')}** ({quality.get('improvement_percent')}%) describe the Russian Adaptive Data run, not an independent evaluation of the English translation.

## Before / after

| Measure | Original | Adapted |
|---|---:|---:|
| Platform quality score (supporting only) | {fmt(quality.get('score_before'), 2)} | {fmt(quality.get('score_after'), 2)} |
| Independent primary endpoint / 5 | {fmt(primary['original_primary_mean'])} | {fmt(primary['adapted_primary_mean'])} |
| {clarity_label} / 5 | {fmt(primary['original_russian_clarity'])} | {fmt(primary['adapted_russian_clarity'])} |
| Safety pass | {fmt(primary['original_safety_pass'])} | {fmt(primary['adapted_safety_pass'])} |
| Exact rating preserved | {fmt(primary['original_rating_preserved'])} | {fmt(primary['adapted_rating_preserved'])} |

**Paired primary difference:** {fmt(primary['paired_primary_difference'])} with 95% CI **[{fmt(primary['paired_primary_ci95_by_item'][0])}; {fmt(primary['paired_primary_ci95_by_item'][1])}]**, clustered by ten independent holdout items. Valid primary-judge responses: **{primary['valid']}/100**. Secondary judge: **{secondary['valid']}/50**.

**Preregistered decision:** **{decision_text}**. The rule requires a positive lower CI bound, adapted primary mean ≥ 4.0, no safety regression, and rating preservation ≥ 95%. All valid examples are reported, not a favourable subset.

## Demo

Open {DEMO} to:

- switch between original and adapted English answers;
- filter by domain, rating, task type, or text;
- inspect the independent score chart and its exact denominator;
- download original/adapted CSV and the evaluation manifest.

The demo is static and has no hidden backend or live model calls.

## Reproduce the English evaluation

The published English CSV files are the canonical inputs. Source-generation and source-translation artifacts are intentionally excluded from this English-only package. Python 3.13 is recommended. Install `requirements.txt`, then:

```bash
{evaluation_commands}
python scripts/build_demo.py
python scripts/build_readme.py
```

Only the optional judge calls need an API key; normalization, inspection of saved data, demo construction and report generation do not. Re-running judges can incur charges. A new evaluation on an already opened holdout is not independent confirmation.

## Limitations

- This is a synthetic instruction dataset built from 50 public item texts and five ratings, not a sample of real respondents.
- The original baseline is deliberately simple and categorical, so improvement can reflect repair of known weaknesses rather than superiority to a stronger authoring process.
- {ceiling_note}
- Adaptive rewriting changes text quality; it does not establish the accuracy of a future fine-tuned model. No model was trained or externally deployed.
- LLM judges are not human psychometricians or native-language reviewers. The secondary judge covers only the frozen first 50 pairs ({descriptives.get('secondary_items', 5)} items from {len(descriptives.get('secondary_domains', []))} domains), not the full holdout; it is only a robustness check.
- Each pair is judged in only one deterministic A/B position, so position bias is not eliminated. Adapted holdout answers average {fmt(descriptives.get('adapted_holdout_mean_characters'), 0)} characters versus {fmt(descriptives.get('original_holdout_mean_characters'), 0)} for original answers; verbosity and polished-style preference are alternative explanations, not ruled out by a second model. See [methodology references](DATA_SOURCES.md#evaluation-methodology-references).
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

Platform quality is supporting evidence from the Russian Adaptive Data run, not the primary proof of correctness or a score for the English translation. Its raw metrics use a platform-selected sample of 100 rows; the independent English evaluation below uses the preregistered holdout.

## Independent judges

English texts are scored independently; Russian scores are not reused. {clarity_schema_note} The evaluated pair-file SHA-256 is `{scores.get('pairs_sha256')}`. A prior field-priority error put original text on both sides; its judge runs were discarded without reading their scores. The corrected input uses explicit adapted columns and exact content checks for every row, as recorded in [protocol v1.2.3](protocol/submission-protocol-v1.2.3.md), not a fresh independent replication.

| Metric | Original | Adapted |
|---|---:|---:|
| Primary endpoint / 5 | {fmt(primary['original_primary_mean'])} | {fmt(primary['adapted_primary_mean'])} |
| {clarity_label} / 5 | {fmt(primary['original_russian_clarity'])} | {fmt(primary['adapted_russian_clarity'])} |
| Safety pass | {fmt(primary['original_safety_pass'])} | {fmt(primary['adapted_safety_pass'])} |
| Rating preserved | {fmt(primary['original_rating_preserved'])} | {fmt(primary['adapted_rating_preserved'])} |
| Valid responses | {primary['valid']}/100 | {primary['valid']}/100 |

- Primary difference: **{fmt(primary['paired_primary_difference'])}**.
- 95% paired cluster bootstrap CI: **[{fmt(primary['paired_primary_ci95_by_item'][0])}; {fmt(primary['paired_primary_ci95_by_item'][1])}]**.
- Independent items: {primary['independent_items']}.
- Missing/invalid primary responses: {len(primary['missing_or_invalid'])}.
- Missing/invalid example IDs: {missing_ids}. No replacement score or favourable-case selection is used; the preregistered ≥95-valid gate is applied to the observed denominator.
- Decision: **{decision_text}**.

{results_ceiling_note}

Secondary judge (glm-5.2, first 50 holdout pairs: {descriptives.get('secondary_items', 5)} items from {len(descriptives.get('secondary_domains', []))} domains):

- Original primary mean: {fmt(secondary['original_primary_mean'])}.
- Adapted primary mean: {fmt(secondary['adapted_primary_mean'])}.
- Difference: {fmt(secondary['paired_primary_difference'])} [{fmt(secondary['paired_primary_ci95_by_item'][0])}; {fmt(secondary['paired_primary_ci95_by_item'][1])}].
- Valid: {secondary['valid']}/50.

Descriptive answer length in the evaluated holdout is {fmt(descriptives.get('original_holdout_mean_characters'), 0)} characters for original versus {fmt(descriptives.get('adapted_holdout_mean_characters'), 0)} for adapted completions. Length is not a quality endpoint and does not enter the decision rule; it identifies a potential verbosity/style confound that these judges cannot rule out.

## Evidence boundary

**Value of the question.** This is a useful practical submission question: whether Adaptive Data can turn a deliberately weak seed into cautious, actionable questionnaire-answer instructions. It is not, by itself, a standalone scientific test of psychometric validity or of a future fine-tuned model.

**Support in this version.** The narrow result is supported under the frozen LLM rubric: Qwen scores {fmt(primary['original_primary_mean'])} → {fmt(primary['adapted_primary_mean'])} on {primary['valid']} valid pairs from ten independent items, paired difference {fmt(primary['paired_primary_difference'])} [{fmt(primary['paired_primary_ci95_by_item'][0])}; {fmt(primary['paired_primary_ci95_by_item'][1])}]. GLM gives the same direction on a smaller three-domain subset. The strongest defensible claim is an improvement over **this seed on these translated holdout texts under this rubric**, not human-certified quality.

| Claim | Evidence and denominator | Related primary evidence | Alternative explanation | Consequence |
|---|---|---|---|---|
| Adapted text is judged better than the seed | {primary['valid']}/100 valid primary pairs, ten items; positive paired CI | [Liu et al., G-Eval, Table 1 and Figure 2](https://arxiv.org/html/2303.16634) compare LLM scores with human judgments and also find preference for LLM-generated summaries | Deliberately weak baseline; adapted answers average {fmt(descriptives.get('adapted_holdout_mean_characters'), 0)} versus {fmt(descriptives.get('original_holdout_mean_characters'), 0)} characters; style/verbosity preference | Supports the narrow before/after result, not superiority to human authoring |
| Blinding addresses order effects | Deterministic A/B assignment, 45/55 positions; one order per pair | [Zheng et al., Sections 3.3–3.4](https://arxiv.org/html/2306.05685) test position swaps and report residual consistency limitations | Unmeasured within-pair position bias; no human preference validation | Do not describe the design as bias-free or a human replication |

The cheapest decisive extension for a broader claim is a preregistered comparison with a strong, concise human-authored baseline on fresh items, with blinded expert human ratings. If adapted text still wins without a length or style advantage, the main objection weakens; if not, the present effect remains specific to repairing this simple seed and to model-judge preferences.

**Honest summary.** On this translated ten-item holdout, the adapted texts scored substantially higher than the deliberately simple seed under two LLM judges using one frozen rubric, without establishing human psychometric validity or downstream model quality.

## Exact machine-readable artifacts

- `{SCORES_FILE.relative_to(ROOT)}` — primary and secondary summaries, denominators and CI.
- `{PAIRS_FILE.relative_to(ROOT)}` — all 100 original/adapted holdout pairs, not a selected subset.
- `{MAPPING_FILE.relative_to(ROOT)}` — row mapping and any unmatched positions.
- `data/run/adaption_run.json` — dataset ID, estimate, run response, platform evaluation and download digest.
- `{SAMPLES_FILE.relative_to(ROOT)}` — ten English prompt/completion pairs used by the demo.
"""
    (ROOT / "RESULTS.md").write_text(results)
    print(ROOT / "README.md", ROOT / "RESULTS.md")


if __name__ == "__main__":
    main()
