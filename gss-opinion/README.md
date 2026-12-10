# GSS opinion explainer: cohort numbers, language-model words

The second dataset in this package. It applies the main finding of the companion preprint (Iarochkin, *Text vs cohort*, v2.1; [code and PDFs](https://github.com/yafufig/text-vs-cohort-clean)). In sealed tests on U.S. opinion questions (GSS 2024), a regression on earlier respondents forecast answers better than every prompted language model. The dataset therefore splits the work. **A calibrated cohort model supplies the numbers; Adaptive Data teaches an assistant to explain them without changing them.**

- **Final dataset (800 rows):** [`data/gss_opinion_final_v3.csv`](data/gss_opinion_final_v3.csv), [JSONL](data/gss_opinion_final_v3.jsonl)
- **Seeds:** [v1](data/gss_opinion_seed_v1.csv), [v3](data/gss_opinion_seed_v3.csv). **All runs:** [`data/iterations/`](data/iterations/) (3 Blueprint versions × 4 runs, manifests without credentials)
- **Scripts:** [`scripts/`](scripts/): `build_seed.py` → `run_adaption.py` → `evaluate.py` → `build_final.py`

## What a row is

The prompt describes one real GSS 2021–22 respondent. The profile has 14 public attributes and no identifiers. The prompt then asks one of six opinion questions: death penalty, gun permits, and spending on science, childcare, highways and Social Security. It also gives two sets of figures: the probability of each option from a 5-fold **cross-fitted multinomial logit** fitted on *other* respondents, and the population base rate. The completion explains what these figures say about this person, and what they do not say.

The person's real answer is never in the prompt or the completion; it is kept privately for evaluation. Against those real answers, the cohort figures in the seed have a Brier score of **0.446**, against **0.510** for the base rate. The numbers carry real information, so preserving them matters.

## Before → after, and what we changed

| Iteration | Blueprint idea | Rows passing the numeric gate (4 runs) | Platform quality before → after | Blinded judges, adapted − seed (1–5 rubric) |
|---|---|---:|---|---|
| v1 | "explain the numbers, keep them exactly" | 30–32 % | 6.0 → 9.0 (C → A) | GLM −0.89 to −1.31 (all CIs < 0); Qwen +0.04 to +0.38 |
| v2 | "copy the first sentence verbatim, then explain" | 17–21 % | 5.0 → 9.3 | not judged (gate failed) |
| **v3** | numbers moved into the prompt; "use only the numbers given" | **97.8–98.4 %** | 7.0 → 9.5 (B → A) | **GLM +0.24 to +0.28, Qwen +0.22 to +0.35; all 8 CIs > 0** |

**The negative result was the useful one.** In v1 and v2, Adaptive Data wrote better prose but *rewrote the numbers*: it rounded, recomputed or invented percentages, so 70–83 % of rows misreported the forecast. The platform's own quality score still rose to an A. Only a judge that checked the numbers (GLM-5.2) caught the damage. v3 fixed the design rather than the wording: the figures moved from the completion into the prompt, so the adapted answer can quote them but has nothing to regenerate.

**Numeric gate (applied to every row).** An adapted answer passes if (1) every one of the profile's option percentages appears in it, and (2) every number it contains is either a given percentage or the absolute difference of two given percentages. Rows that fail (2 % in v3) keep the seed answer and are flagged `passed_numeric_gate = false`. The default run (slot 1) was fixed before its results were seen.

**Judges.** Qwen3.5-397B and GLM-5.2 compared seed and adapted answers on 200 rows per run. The answers were blinded and order-randomised, and the rubric covered faithfulness to the numbers, clarity, uncertainty, absence of stereotyping and the base-rate comparison. Intervals are bootstraps over rows. The judges are language models, so this is supporting evidence, not a human evaluation.

## Intended use and limits

The dataset trains or evaluates an assistant that explains survey-model estimates to researchers. It is not meant to predict a real individual's views, and it must not be used to profile people. The estimates describe people with a similar profile, and the completions say so. The questions are U.S. opinion items from 2021–22. A model trained on these rows learns the style of explanation, not the U.S. opinion landscape of another period. The companion preprint shows that this landscape shifts: a language-model prior failed on 2024 confidence items for exactly that reason.

## Source and licence

The data come from the General Social Survey (GSS) 2021 and 2022, NORC at the University of Chicago, and are used under the GSS terms of use. Cite the GSS: Davern, M., Bautista, R., Freese, J., Herd, P., & Morgan, S. L., *General Social Survey 1972–2024* [machine-readable data file], NORC, gssdataexplorer.norc.org. GSS 2024 respondents were not used, because they form the sealed test set of the companion preprint. Generated text: see [../LICENSE.md](../LICENSE.md). Language-model and Adaptive Data access was provided by Adaption API credits.
