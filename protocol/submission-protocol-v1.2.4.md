---
title: "Submission protocol amendment v1.2.4 — English-only public package"
created: 2026-12-07
status: publication-scope-amendment-after-english-evaluation
amends: submission-protocol-v1.2.3.md
---

# v1.2.4

At the user's explicit direction after the English evaluation, publish only English-language submission materials. The public demo has Original and Adapted controls only and embeds no source-language examples. Public datasets, evaluation pairs, sample rows, narrative documentation and reported results are English-only.

Source-language datasets, earlier source-language evaluation artifacts and source-generation scripts are moved to a local ignored archive for provenance. They are not part of the public package. The public platform-run manifest and English protocol history remain English-language records of the work actually performed.

The evaluated English files, all 500 original↔adapted ID relationships, all 100 holdout pairs, pair-file SHA-256, judge caches, metrics, denominators, missing-response disclosure, decision rule and numerical results are unchanged. No example is removed from the evaluated English dataset and no new judge call is made for this presentation amendment. This is not a fresh independent replication.

To preserve numeric validation without publishing source-language text, `data/en/source_numeric_fingerprints.json` stores ordered numeric tokens per example ID, the source row count and source SHA-256. It contains no source-language prompt or completion text. English normalization validates against these fingerprints.

Earlier protocol versions remain historical records. Where they describe bilingual or source-language publication, this amendment governs the final public presentation.
