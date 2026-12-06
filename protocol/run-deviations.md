# Technical deviations before the first completed adaptation

## 2026-12-06 — source-column mapping

The estimate returned 5 credits and 17 minutes. The first actual `datasets.run` stopped before adaptation with HTTP 422:

> Column mapping error: prompt column "instruction" and completion column "response" not found in source file.

The source CSV has columns `prompt` and `completion`. The error shows that this deployment expects source column names in `column_mapping`; the earlier semantic roles `instruction` and `response` were not accepted as source names. The estimate did not detect this mismatch.

Action: use `column_mapping={"prompt": "prompt", "completion": "completion"}`. Dataset rows, split, recipes, safety controls, Blueprint, evaluation items, metrics and decision rules are unchanged. The failed attempt produced no adapted dataset and no independent evaluation result. This is a technical schema correction, not a recipe change.
