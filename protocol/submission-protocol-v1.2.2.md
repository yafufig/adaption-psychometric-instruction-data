---
title: "Submission protocol amendment v1.2.2 — translation batch sizing"
created: 2026-12-06
status: recorded-before-english-normalization-and-judge-results
amends: submission-protocol-v1.2.1.md
---

# v1.2.2

The initial adapted-English translation attempt used consecutive batches of 20 rows. After 18 minutes it had persisted zero completed batches and produced no complete adapted-English file, normalized English pairs or English judge results. It was stopped without dropping its unfinished work into the dataset.

For the resumed adapted translation, partition the same 500 source rows into consecutive batches of five. The original translation retains its completed 20-row batches. The model, temperature, seed retry sequence, maximum output tokens, required JSON fields, exact ID preservation and no-selection rules remain unchanged. A batch is accepted only after every requested ID and text field passes validation.

This is a technical batch-size correction, not a recipe or evaluation change. All 500 adapted rows are still required; no example may be omitted for awkward text, missing output or an unfavourable anticipated score. The English evaluation starts only after complete translation validation and 100 matched holdout pairs. The clarity rubric is natural concise English under the legacy `russian_clarity` score key, as documented in `run-deviations.md` before English judging.
