"""Run the frozen evaluation pipeline on the full English dataset without reusing Russian artifacts."""
import argparse
import json
from pathlib import Path

import evaluate as base

ROOT = Path(__file__).resolve().parents[1]
base.ORIGINAL = ROOT / "data/en/psychometric_seed_v1_en.csv"
base.RAW_ADAPTED = ROOT / "data/en/psychometric_adapted_v1_en.csv"
base.ADAPTED = ROOT / "data/en/psychometric_adapted_v1_normalized_en.csv"
base.PAIRS = ROOT / "data/en/pairs_en.json"
base.SCORES = ROOT / "data/en/independent_scores_en.json"
base.TRANSLATIONS = ROOT / "data/en/translated_samples_en.json"
base.cache_path = lambda model_key: ROOT / "work" / "judge" / "en" / f"{model_key}.jsonl"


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
    result["protocol"].append("submission-protocol-v1.2.md")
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
    {"normalize": base.normalize, "judge": lambda: base.judge(args.model, args.limit),
     "analyze": analyze, "translate": translate}[args.command]()


if __name__ == "__main__":
    main()
