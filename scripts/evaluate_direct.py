"""Normalize and evaluate direct English Adaptive Data outputs by run slot."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import evaluate as base

ROOT = Path(__file__).resolve().parents[1]
SLOT = None


def configure(slot):
    global SLOT
    SLOT = slot
    directory = ROOT / "data/en/direct-english-runs" / f"slot-{slot}"
    base.ORIGINAL = ROOT / "data/en/psychometric_seed_v1_en.csv"
    base.RAW_ADAPTED = directory / "raw_adapted_en.csv"
    base.ADAPTED = directory / "normalized_adapted_en.csv"
    base.PAIRS = directory / "pairs_en.json"
    base.SCORES = directory / "independent_scores_en.json"
    base.TRANSLATIONS = directory / "demo_samples_en.json"
    base.MAPPING_REPORT = directory / "mapping_report.json"
    base.JUDGE_LANGUAGE = "English"
    base.PROMPT_FIELDS = ("enhanced_prompt", "prompt", "instruction")
    base.COMPLETION_FIELDS = ("enhanced_completion", "completion", "response", "output", "generated_completion")
    base.cache_path = lambda model_key: ROOT / "work" / "judge" / "direct-english" / f"slot-{slot}" / f"{model_key}.jsonl"


def rating_matches(text, expected):
    parsed = base.task_rating(text)
    if parsed is not None:
        return parsed == expected
    labelled = re.findall(r"(?:response|rating|score)[^\d\n]{0,40}([1-5])(?!\d)", text, re.I)
    if labelled:
        return labelled[-1] == str(expected)
    values = re.findall(r"(?<!\d)([1-5])(?!\d)", text)
    return bool(values) and values[-1] == str(expected)


def normalize():
    originals = base.read_csv(base.ORIGINAL)
    original_by_id = {row["example_id"]: row for row in originals}
    raw = base.read_csv(base.RAW_ADAPTED)
    required = {"example_id", "enhanced_prompt", "enhanced_completion"}
    if len(originals) != 500 or len(raw) != 500 or not raw or not required <= set(raw[0]):
        raise ValueError(f"slot-{SLOT}: expected 500 original rows and 500 direct rows with {sorted(required)}")
    raw_by_id = {row["example_id"]: row for row in raw}
    if len(raw_by_id) != 500 or set(raw_by_id) != set(original_by_id):
        raise ValueError(f"slot-{SLOT}: direct output must preserve all 500 unique example IDs")
    errors = []
    for example_id, original in original_by_id.items():
        row = raw_by_id[example_id]
        for field in ("enhanced_prompt", "enhanced_completion"):
            text = row[field]
            if not text.strip() or re.search(r"[\u0400-\u04ff]", text):
                errors.append(f"{example_id}: empty or non-English {field}")
        if base.clean(original["item_text_en"]) not in base.clean(row["enhanced_prompt"]):
            errors.append(f"{example_id}: item changed in enhanced_prompt")
        if not rating_matches(row["enhanced_prompt"], int(original["rating"])):
            errors.append(f"{example_id}: rating changed in enhanced_prompt")
    if errors:
        raise ValueError(f"slot-{SLOT} direct-output validation failed:\n" + "\n".join(errors[:30]))
    base.normalize()
    normalized = {row["example_id"]: row for row in base.read_csv(base.ADAPTED)}
    assert len(normalized) == 500 and set(normalized) == set(original_by_id)
    for example_id, row in normalized.items():
        for field in ("prompt", "completion"):
            assert row[field] == original_by_id[example_id][field], (example_id, field)
        assert row["adapted_prompt"] == base.trim_lines(raw_by_id[example_id]["enhanced_prompt"]), example_id
        assert row["adapted_completion"] == base.trim_lines(raw_by_id[example_id]["enhanced_completion"]), example_id
    pairs = base.read_json(base.PAIRS)
    assert len(pairs) == 100 and len({pair["example_id"] for pair in pairs}) == 100
    assert len({pair["source_item_index"] for pair in pairs}) == 10
    for pair in pairs:
        row = normalized[pair["example_id"]]
        assert pair["original_prompt"] == row["prompt"]
        assert pair["original_completion"] == row["completion"]
        assert pair["adapted_prompt"] == row["adapted_prompt"]
        assert pair["adapted_completion"] == row["adapted_completion"]
    report = base.read_json(base.MAPPING_REPORT)
    report.update({
        "slot": SLOT,
        "direct_english_adaptation": True,
        "translation_used_for_adapted": False,
        "content_identity_passed": True,
        "enhanced_fields_nonempty": 500,
        "trailing_whitespace_normalized_rows": sum(
            base.trim_lines(raw_by_id[example_id][field]) != raw_by_id[example_id][field]
            for example_id in normalized for field in ("enhanced_prompt", "enhanced_completion")
        ),
    })
    base.dump(base.MAPPING_REPORT, report)
    print(json.dumps({"slot": SLOT, "normalized_rows": 500, "holdout_pairs": 100, "direct_english": True, "content_identity_passed": True}, indent=1))


def analyze():
    base.analyze()
    result = base.read_json(base.SCORES)
    result["protocol"] = ["submission-protocol-v1.md", "submission-protocol-v1.1.md", "submission-protocol-v1.2.4.md", "submission-protocol-v1.3.md"]
    result["run_slot"] = SLOT
    result["direct_english_adaptation"] = True
    result["translation_used_for_adapted"] = False
    result["evaluation_language"] = "English"
    result["legacy_field_names"] = {"russian_clarity": "natural English clarity"}
    result["source_sha256"] = hashlib.sha256(base.ORIGINAL.read_bytes()).hexdigest()
    result["run_manifest_sha256"] = hashlib.sha256((base.ADAPTED.parent / "run_manifest.json").read_bytes()).hexdigest()
    pairs = base.read_json(base.PAIRS)
    result["descriptives"] = {
        "secondary_items": len({pair["source_item_index"] for pair in pairs[:50]}),
        "secondary_domains": sorted({pair["domain"] for pair in pairs[:50]}),
        "original_holdout_mean_characters": sum(len(pair["original_completion"]) for pair in pairs) / len(pairs),
        "adapted_holdout_mean_characters": sum(len(pair["adapted_completion"]) for pair in pairs) / len(pairs),
        "note": "Length and secondary-scope descriptions are not preregistered quality endpoints and do not enter the decision rule.",
    }
    base.dump(base.SCORES, result)
    print(json.dumps(result, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot", type=int, required=True, choices=(1, 2, 3, 4))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("normalize")
    judge_parser = sub.add_parser("judge")
    judge_parser.add_argument("model", choices=tuple(base.MODELS))
    judge_parser.add_argument("--limit", type=int, default=100)
    sub.add_parser("analyze")
    sub.add_parser("translate")
    args = parser.parse_args()
    configure(args.slot)
    {"normalize": normalize, "judge": lambda: base.judge(args.model, args.limit),
     "analyze": analyze, "translate": base.translate}[args.command]()


if __name__ == "__main__":
    main()
