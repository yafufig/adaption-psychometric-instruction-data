---
title: "Submission protocol amendment v1.2.1 — ID-preserving English normalization"
created: 2026-12-06
status: pre-registered-before-normalized-english-translation
amends: submission-protocol-v1.2.md
---

# v1.2.1

A technical check of `datasets.translate` found that its exported columns are only `original_prompt`, `original_completion`, `enhanced_prompt`, `enhanced_completion`, `target_language`, `target_language_code`, and `translation_join_id`. The enhanced fields are empty and the original `example_id`, domain, rating, split and task metadata are not retained. That output cannot support the required original↔adapted comparison.

Therefore, for normalized English artifacts only, use a hosted LLM to translate complete normalized rows in batches of 20. The translator must:

- return `example_id`, `prompt`, `completion`, and, where present, `adapted_prompt` and `adapted_completion`;
- preserve all original metadata by joining on `example_id`, never by row position or a fluent-looking match;
- keep every one of the 500 IDs per version, with no missing or duplicate IDs;
- preserve the exact item text and rating, without choosing only good examples;
- return valid JSON with every requested field, never an empty completion.

The independent English evaluation will use only this ID-preserving normalized output. Built-in translation metadata is kept as a technical source record, not as evidence of a valid evaluation set. English judges, metrics, denominators, decision rules and the default adapted-English demo are unchanged from v1.2.
