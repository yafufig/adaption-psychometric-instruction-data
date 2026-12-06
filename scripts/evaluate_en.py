"""Run the frozen evaluation pipeline on the full English dataset without reusing Russian artifacts."""
import argparse
import json
import re
from pathlib import Path

import evaluate as base

ROOT = Path(__file__).resolve().parents[1]
base.ORIGINAL = ROOT / "data/en/psychometric_seed_v1_en.csv"
base.RAW_ADAPTED = ROOT / "data/en/psychometric_adapted_v1_en.csv"
base.ADAPTED = ROOT / "data/en/psychometric_adapted_v1_normalized_en.csv"
base.PAIRS = ROOT / "data/en/pairs_en.json"
base.SCORES = ROOT / "data/en/independent_scores_en.json"
base.TRANSLATIONS = ROOT / "data/en/translated_samples_en.json"
base.MAPPING_REPORT = ROOT / "data/en/mapping_report.json"
base.JUDGE_LANGUAGE = "English"
base.PROMPT_FIELDS = ("adapted_prompt", *base.PROMPT_FIELDS)
base.COMPLETION_FIELDS = ("adapted_completion", *base.COMPLETION_FIELDS)
base.cache_path = lambda model_key: ROOT / "work" / "judge" / "en" / "v1.2.3" / f"{model_key}.jsonl"


def validate_translations():
    originals = base.read_csv(base.ORIGINAL)
    source_adapted = json.loads((ROOT / "data/en/source_numeric_fingerprints.json").read_text())["numeric_tokens_by_example_id"]
    errors = []

    def numbers(text):
        return [value.replace(",", ".") for value in re.findall(r"\d+(?:[.,]\d+)?", text)]
    for path in (base.ORIGINAL, base.RAW_ADAPTED):
        rows = base.read_csv(path)
        required = {"example_id", "prompt", "completion"}
        if path == base.RAW_ADAPTED:
            required |= {"adapted_prompt", "adapted_completion"}
        if not rows or not required <= set(rows[0]):
            raise ValueError(f"{path.name}: missing required ID-preserving fields {sorted(required)}; wait for normalized translation, not the built-in export")
        by_id = {row["example_id"]: row for row in rows}
        text_fields = ("prompt", "completion") + (("adapted_prompt", "adapted_completion") if path == base.RAW_ADAPTED else ())
        if len(rows) != 500 or len(by_id) != 500 or set(by_id) != {row["example_id"] for row in originals}:
            errors.append(f"{path.name}: expected exactly the 500 source example IDs")
        for source in originals:
            row = by_id.get(source["example_id"])
            if row is None:
                continue
            for field in source:
                if field not in ("prompt", "completion") and row.get(field) != source[field]:
                    errors.append(f"{source['example_id']}: metadata changed in {field}")
            for field in text_fields:
                text = row.get(field, "")
                if not text.strip() or any("\u0400" <= char <= "\u04ff" for char in text):
                    errors.append(f"{source['example_id']}: empty or non-English {field}")
            for field in ("prompt", "adapted_prompt"):
                if field in row and source["item_text_en"].casefold() not in row[field].casefold():
                    errors.append(f"{source['example_id']}: item changed in {field}")
            if base.task_rating(row["prompt"]) != int(source["rating"]):
                errors.append(f"{source['example_id']}: rating changed in prompt")
            if row.get("adapted_prompt"):
                source_numbers = source_adapted[source["example_id"]]
                if str(source["rating"]) not in source_numbers or numbers(row["adapted_prompt"]) != source_numbers:
                    errors.append(f"{source['example_id']}: numeric values, including rating, changed in adapted_prompt")
    if errors:
        raise ValueError("English validation failed:\n" + "\n".join(errors[:30]))
    print(json.dumps({"validated_english_rows": 500, "versions": 2, "unique_ids": 500}, indent=1))


def normalize():
    validate_translations()
    base.normalize()
    originals = {row["example_id"]: row for row in base.read_csv(base.ORIGINAL)}
    translated = {row["example_id"]: row for row in base.read_csv(base.RAW_ADAPTED)}
    normalized = {row["example_id"]: row for row in base.read_csv(base.ADAPTED)}
    assert len(normalized) == 500 and set(normalized) == set(originals)
    for example_id, row in normalized.items():
        for field in ("prompt", "completion"):
            assert row[field] == originals[example_id][field], (example_id, field)
        for field in ("adapted_prompt", "adapted_completion"):
            assert row[field] == translated[example_id][field], (example_id, field)
    pairs = base.read_json(base.PAIRS)
    assert len(pairs) == 100 and len({pair["example_id"] for pair in pairs}) == 100
    for pair in pairs:
        row = normalized[pair["example_id"]]
        for field in ("original_prompt", "original_completion", "adapted_prompt", "adapted_completion"):
            source_field = field.removeprefix("original_")
            assert pair[field] == row[source_field], (pair["example_id"], field)
    report = base.read_json(base.MAPPING_REPORT)
    report["content_identity_passed"] = True
    report["english_prompt_source"] = "adapted_prompt"
    report["english_completion_source"] = "adapted_completion"
    base.dump(base.MAPPING_REPORT, report)
    print(json.dumps({"normalized_rows": len(normalized), "holdout_pairs": len(pairs), "content_identity_passed": True}, indent=1))


def translate():
    pairs = base.demo_pairs(base.read_json(base.PAIRS))
    translations = [{"example_id": pair["example_id"], "prompt_en": pair["original_prompt"],
                     "original_completion_en": pair["original_completion"],
                     "completion_en": pair["adapted_completion"]} for pair in pairs]
    base.dump(base.TRANSLATIONS, translations)
    print(json.dumps({"english_demo_examples": len(translations)}, indent=1))


def analyze():
    base.analyze()
    result = json.loads(base.SCORES.read_text())
    for protocol in ("submission-protocol-v1.2.md", "submission-protocol-v1.2.1.md", "submission-protocol-v1.2.2.md", "submission-protocol-v1.2.3.md", "submission-protocol-v1.2.4.md"):
        if protocol not in result["protocol"]:
            result["protocol"].append(protocol)
    result["evaluation_language"] = "English"
    result["legacy_field_names"] = {"russian_clarity": "natural English clarity"}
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
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("normalize")
    judge_parser = sub.add_parser("judge")
    judge_parser.add_argument("model", choices=tuple(base.MODELS))
    judge_parser.add_argument("--limit", type=int, default=100)
    sub.add_parser("analyze")
    sub.add_parser("translate")
    args = parser.parse_args()
    {"normalize": normalize, "judge": lambda: base.judge(args.model, args.limit),
     "analyze": analyze, "translate": translate}[args.command]()


if __name__ == "__main__":
    main()
