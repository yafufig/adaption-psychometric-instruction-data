# Technical deviations before the first completed adaptation

## 2026-12-06 — source-column mapping

The estimate returned 5 credits and 17 minutes. The first actual `datasets.run` stopped before adaptation with HTTP 422:

> Column mapping error: prompt column "instruction" and completion column "response" not found in source file.

The source CSV has columns `prompt` and `completion`. The error shows that this deployment expects source column names in `column_mapping`; the earlier semantic roles `instruction` and `response` were not accepted as source names. The estimate did not detect this mismatch.

Action: use `column_mapping={"prompt": "prompt", "completion": "completion"}`. Dataset rows, split, recipes, safety controls, Blueprint, evaluation items, metrics and decision rules are unchanged. The failed attempt produced no adapted dataset and no independent evaluation result. This is a technical schema correction, not a recipe change.

## 2026-12-06 — English normalization and clarity implementation

Recorded before any English judge call. The built-in translation export lacked IDs and required metadata and had empty enhanced fields; protocol v1.2.1 therefore pre-registered the separate ID-preserving translation used by the English evaluation. Its output and the earlier built-in run are distinct artifacts.

The English judge implementation now explicitly requests natural concise English for the clarity dimension, as required by the complete-English protocol v1.2. The legacy score key `russian_clarity` remains unchanged for schema compatibility, but English result files record `clarity_language: English` and the human-readable reports label it English clarity. No English scores existed when this implementation correction was recorded.

The translation validator initially assumed that every adapted prompt writes the rating as `N out of 5`. Inspection found source-equivalent forms such as `Response (1–5 scale): 1` and a standalone final score. The validator therefore retains the strict rating-pattern check for original English prompts and, for adapted prompts, requires the complete numeric sequence to equal the source adapted prompt, including its metadata-confirmed rating. This recognizes equivalent notation without accepting a changed rating. No English judge calls had been made when this check was corrected.

A later content audit found that the shared normalizer fell back to original completions because its field list did not include `adapted_completion`. The affected Qwen run was interrupted and the affected GLM run completed; neither score output was inspected or accepted. Protocol v1.2.3 records the correction and invalidation. Corrected normalization now requires exact content equality against the explicit original and adapted source fields for every row and every holdout pair. Only the new, separately cached evaluation is eligible for the English report; it is not presented as a fresh independent replication.

## 2026-12-07 — English-only publication

After the English scores were computed, the user requested English-only materials. Protocol v1.2.4 removes source-language rows, earlier source-language scores, bilingual demo content and source-generation scripts from the public tree. They remain in a local ignored archive. The English datasets and all 100 evaluated pairs are unchanged, as are the judge caches, pair-file digest, valid denominators and numerical results. No examples are selected or removed on the basis of quality and no judges are rerun for this publication change. Ordered numeric fingerprints without source-language text preserve the adapted-prompt rating check.

## 2026-12-07 — direct English raw whitespace

Recorded before any direct-English judge call. Some direct platform CSV fields contain trailing spaces at line ends. The existing normalizer removes those spaces with `trim_lines`. The direct-run content gate therefore compares normalized text with `trim_lines(raw_field)` and records the number of affected fields. All 500 IDs, item texts, ratings, words and completion content remain unchanged; no rows are dropped and no direct judge scores existed when this check was corrected.
