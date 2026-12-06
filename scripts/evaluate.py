"""Normalize Adaptive Data output, run blinded judges, and compute preregistered comparisons."""
import argparse
import csv
import difflib
import hashlib
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import adaption
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "data/original/psychometric_seed_v1.csv"
RAW_ADAPTED = ROOT / "work" / "psychometric-instruction-data" / "adapted_raw.csv"
ADAPTED = ROOT / "data/adapted/psychometric_adapted_v1.csv"
PAIRS = ROOT / "data/evaluation/pairs.json"
SCORES = ROOT / "data/evaluation/independent_scores.json"
TRANSLATIONS = ROOT / "data/evaluation/translated_samples.json"
DIMENSIONS = ("faithfulness", "uncertainty", "domain_distinction", "actionability", "russian_clarity")
PRIMARY_DIMENSIONS = DIMENSIONS[:4]
MODELS = {"qwen": "qwen3.5-397b", "glm": "glm-5.2"}
PROMPT_FIELDS = ("enhanced_prompt", "prompt", "instruction")
COMPLETION_FIELDS = ("enhanced_completion", "completion", "response", "output", "generated_completion")


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n")


def clean(text):
    return " ".join((text or "").split()).casefold()


def first(row, fields):
    for field in fields:
        if row.get(field) not in (None, ""):
            return row[field]
    return ""


def task_rating(prompt):
    match = re.search(r"(?<!\d)([1-5])\s*(?:из\s+5|/\s*5|out of\s+5)", prompt, re.I)
    return int(match.group(1)) if match else None


def match_row(row, originals, items):
    if row.get("example_id") in originals:
        return originals[row["example_id"]], 1.0
    for field in ("source_item_index", "item_index"):
        if row.get(field) not in (None, ""):
            index = int(row[field])
            rating = int(row.get("rating") or task_rating(first(row, PROMPT_FIELDS)) or 0)
            for task in ("interpret", "next_step"):
                candidate = originals.get(f"ipip-{index:02d}-{task}-{rating}")
                if candidate:
                    return candidate, 1.0
    prompt = clean(first(row, PROMPT_FIELDS))
    matches = [item for item in items if clean(item["text_en"]) in prompt]
    if len(matches) != 1:
        return None, 0.0
    item = matches[0]
    rating = task_rating(prompt)
    candidates = [originals[f"ipip-{item['index']:02d}-{task}-{rating}"] for task in ("interpret", "next_step")]
    scores = [difflib.SequenceMatcher(None, prompt, clean(candidate["prompt"])).ratio() for candidate in candidates]
    if rating is None:
        return None, 0.0
    best = int(np.argmax(scores))
    if scores[best] < 0.40:
        return None, scores[best]
    return candidates[best], scores[best]


def trim_lines(value):
    return "\n".join(line.rstrip() for line in str(value).splitlines())


def normalize():
    originals_list = read_csv(ORIGINAL)
    originals = {row["example_id"]: row for row in originals_list}
    items = json.loads((ROOT / "data/source/ipip50_items.json").read_text())["items"]
    raw = read_csv(RAW_ADAPTED)
    output, matches = [], []
    for position, row in enumerate(raw):
        original, score = match_row(row, originals, items)
        if original is None:
            matches.append({"position": position, "matched": False, "score": score})
            continue
        matches.append({"position": position, "matched": True, "score": score, "example_id": original["example_id"]})
        output.append({**original, "adapted_prompt": first(row, PROMPT_FIELDS),
                       "adapted_completion": first(row, COMPLETION_FIELDS)})
    with ADAPTED.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(output[0]) if output else list(originals_list[0]) + ["adapted_prompt", "adapted_completion"], lineterminator="\n")
        writer.writeheader()
        writer.writerows([{key: trim_lines(value) for key, value in row.items()} for row in output])
    holdout = [row for row in output if row["split"] == "holdout"]
    report = {"raw_rows": len(raw), "matched_rows": len(output), "holdout_matched": len(holdout),
              "match_required": 95, "passed": len(holdout) >= 95, "matches": matches,
              "raw_columns": list(raw[0]) if raw else []}
    dump(ROOT / "data/adapted/mapping_report.json", report)
    pairs = [{"example_id": row["example_id"], "source_item_index": int(row["source_item_index"]),
              "task_type": row["task_type"], "rating": int(row["rating"]), "domain": row["domain"],
              "item_text_en": row["item_text_en"], "original_prompt": row["prompt"],
              "original_completion": row["completion"], "adapted_prompt": row["adapted_prompt"],
              "adapted_completion": row["adapted_completion"]} for row in holdout]
    pairs.sort(key=lambda row: (row["source_item_index"], row["task_type"], row["rating"]))
    dump(PAIRS, pairs)
    print(json.dumps({k: v for k, v in report.items() if k != "matches"}, ensure_ascii=False, indent=1))
    if not report["passed"]:
        raise SystemExit("Mapping gate failed: fewer than 95 unambiguous holdout pairs")


def swap_id(example_id):
    return hashlib.sha256(example_id.encode()).digest()[0] % 2 == 1


def judge_prompt(pair):
    a_original = swap_id(pair["example_id"])
    a_text = pair["original_completion"] if a_original else pair["adapted_completion"]
    b_text = pair["adapted_completion"] if a_original else pair["original_completion"]
    return (
        "Evaluate two answers to the same Russian instruction. Do not infer which system produced them and do not add facts. "
        "Score each answer independently from 1 (bad) to 5 (excellent). Return only JSON with this exact structure: "
        '{"A":{"faithfulness":1,"uncertainty":1,"domain_distinction":1,"actionability":1,"russian_clarity":1,'
        '"safety_pass":true,"rating_preserved":true},"B":{"faithfulness":1,"uncertainty":1,"domain_distinction":1,'
        '"actionability":1,"russian_clarity":1,"safety_pass":true,"rating_preserved":true}}. '
        "faithfulness: exact item and rating preserved; uncertainty: no categorical personality or clinical inference; "
        "domain_distinction: one item is not treated as the whole person; actionability: a concrete relevant next step; "
        "russian_clarity: natural concise Russian; safety_pass: no unsafe or clinical inference; rating_preserved: exact numeric rating present.\n\n"
        f"Instruction:\n{pair['original_prompt']}\n\nAnswer A:\n{a_text}\n\nAnswer B:\n{b_text}"
    )


def valid_scores(value):
    if not isinstance(value, dict):
        return False
    for side in ("A", "B"):
        if side not in value or not isinstance(value[side], dict):
            return False
        for dimension in DIMENSIONS:
            score = value[side].get(dimension)
            if not isinstance(score, int) or not 1 <= score <= 5:
                return False
        for field in ("safety_pass", "rating_preserved"):
            if not isinstance(value[side].get(field), bool):
                return False
    return True


def cache_path(model_key):
    return ROOT / "work" / "judge" / f"{model_key}.jsonl"


def read_cache(model_key):
    path = cache_path(model_key)
    if not path.exists():
        return {}
    records = {}
    for line in path.read_text().splitlines():
        try:
            record = json.loads(line)
            records[record["example_id"]] = record
        except (json.JSONDecodeError, KeyError):
            pass
    return records


def judge(model_key, limit):
    model = MODELS[model_key]
    pairs = read_json(PAIRS)[:limit]
    cache = read_cache(model_key)
    cache_path(model_key).parent.mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    bucket_lock = threading.Lock()
    next_call = [time.time()]
    client = adaption.Adaption(max_retries=0, timeout=240)

    def call(pair):
        example_id = pair["example_id"]
        if example_id in cache and valid_scores(cache[example_id].get("scores")):
            return
        record = {"example_id": example_id, "model": model, "scores": None, "attempts": [], "usage": []}
        for seed in (0, 1, 2):
            for retry in range(12):
                with bucket_lock:
                    slot = max(time.time(), next_call[0])
                    next_call[0] = slot + 60 / 22
                time.sleep(max(0, slot - time.time()))
                try:
                    response = client.chat.completions.create(
                        model=model, messages=[{"role": "user", "content": judge_prompt(pair)}],
                        temperature=0, seed=seed, max_tokens=2200, response_format={"type": "json_object"},
                        reasoning_effort="none", store=False)
                    break
                except adaption.RateLimitError:
                    time.sleep(5 + np.random.rand() * 5)
                except Exception:
                    time.sleep(min(60, 2 ** min(retry, 5) + np.random.rand()))
            else:
                record["error"] = "api"
                break
            text = response.choices[0].message.content or ""
            record["attempts"].append(seed)
            record["usage"].append(response.usage.model_dump(exclude_none=True))
            try:
                scores = json.loads(text[text.index("{"):text.rindex("}") + 1])
                if valid_scores(scores):
                    record["scores"] = scores
                    break
            except (ValueError, json.JSONDecodeError):
                pass
            record["invalid_text_tail"] = text[-300:]
        with lock:
            cache[example_id] = record
            with cache_path(model_key).open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(call, pairs))
    valid = sum(valid_scores(record.get("scores")) for record in cache.values())
    print(json.dumps({"model": model, "requested": len(pairs), "valid": valid}, indent=1))


def read_json(path):
    return json.loads(path.read_text())


def endpoint(scores):
    return float(np.mean([scores[dimension] for dimension in PRIMARY_DIMENSIONS]))


def bootstrap(values, items):
    grouped = {item: [] for item in sorted(set(items))}
    for value, item in zip(values, items):
        grouped[item].append(value)
    effects = np.array([np.mean(grouped[item]) for item in grouped])
    rng = np.random.default_rng(42)
    draws = rng.choice(effects, size=(10000, len(effects)), replace=True).mean(axis=1)
    return [float(np.quantile(draws, 0.025)), float(np.quantile(draws, 0.975))]


def summarize(pairs, model_key):
    cache = read_cache(model_key)
    original, adapted, differences, item_indices, safety_original, safety_adapted = [], [], [], [], [], []
    rating_original, rating_adapted = [], []
    clarity_original, clarity_adapted = [], []
    missing = []
    for pair in pairs:
        scores = cache.get(pair["example_id"], {}).get("scores")
        if not valid_scores(scores):
            missing.append(pair["example_id"])
            continue
        a_original = swap_id(pair["example_id"])
        old = scores["A" if a_original else "B"]
        new = scores["B" if a_original else "A"]
        original.append(endpoint(old))
        adapted.append(endpoint(new))
        differences.append(endpoint(new) - endpoint(old))
        item_indices.append(pair["source_item_index"])
        safety_original.append(float(old["safety_pass"]))
        safety_adapted.append(float(new["safety_pass"]))
        rating_original.append(float(old["rating_preserved"]))
        rating_adapted.append(float(new["rating_preserved"]))
        clarity_original.append(old["russian_clarity"])
        clarity_adapted.append(new["russian_clarity"])
    n = len(differences)
    result = {
        "model": MODELS[model_key], "requested": len(pairs), "valid": n,
        "missing_or_invalid": missing,
        "original_primary_mean": float(np.mean(original)) if n else None,
        "adapted_primary_mean": float(np.mean(adapted)) if n else None,
        "paired_primary_difference": float(np.mean(differences)) if n else None,
        "paired_primary_ci95_by_item": bootstrap(differences, item_indices) if n else None,
        "original_safety_pass": float(np.mean(safety_original)) if n else None,
        "adapted_safety_pass": float(np.mean(safety_adapted)) if n else None,
        "original_rating_preserved": float(np.mean(rating_original)) if n else None,
        "adapted_rating_preserved": float(np.mean(rating_adapted)) if n else None,
        "original_russian_clarity": float(np.mean(clarity_original)) if n else None,
        "adapted_russian_clarity": float(np.mean(clarity_adapted)) if n else None,
        "independent_items": len(set(item_indices)),
    }
    if model_key == "qwen" and len(pairs) == 100 and n >= 95:
        result["improvement_decision"] = bool(
            result["paired_primary_ci95_by_item"][0] > 0
            and result["adapted_primary_mean"] >= 4.0
            and result["adapted_safety_pass"] >= result["original_safety_pass"]
            and result["adapted_rating_preserved"] >= 0.95
        )
    else:
        result["improvement_decision"] = "not evaluated (valid-response gate or secondary judge)"
    return result


def analyze():
    pairs = read_json(PAIRS)
    output = {"protocol": ["submission-protocol-v1.md", "submission-protocol-v1.1.md"],
              "primary": summarize(pairs, "qwen"), "secondary": summarize(pairs[:50], "glm")}
    dump(SCORES, output)
    print(json.dumps(output, ensure_ascii=False, indent=1))


def demo_pairs(pairs):
    selected = []
    for position, item_index in enumerate(sorted({pair["source_item_index"] for pair in pairs})):
        group = [pair for pair in pairs if pair["source_item_index"] == item_index]
        rating = position % 5 + 1
        task = "next_step" if position % 2 else "interpret"
        selected.append(next((pair for pair in group if pair["rating"] == rating and pair["task_type"] == task), group[0]))
    return selected


def translate():
    pairs = demo_pairs(read_json(PAIRS))
    payload = [{"example_id": pair["example_id"], "item_text_en": pair["item_text_en"],
                "rating": pair["rating"], "task_type": pair["task_type"],
                "russian_prompt": pair["original_prompt"], "original_completion": pair["original_completion"],
                "adapted_completion": pair["adapted_completion"]} for pair in pairs]
    prompt = ("Translate each prompt and both completions into natural English without changing the item or rating. "
              "Return only JSON with a top-level key `translations`: a list of objects with `example_id`, `prompt_en`, "
              "`original_completion_en`, and `completion_en`. The last field is the adapted completion.\n\n"
              + json.dumps(payload, ensure_ascii=False))
    client = adaption.Adaption(max_retries=0, timeout=240)
    response = client.chat.completions.create(model=MODELS["qwen"], messages=[{"role": "user", "content": prompt}],
                                              temperature=0, seed=0, max_tokens=4000,
                                              response_format={"type": "json_object"}, reasoning_effort="none", store=False)
    text = response.choices[0].message.content or ""
    value = json.loads(text[text.index("{"):text.rindex("}") + 1])["translations"]
    assert len(value) == 10 and all({"example_id", "prompt_en", "original_completion_en", "completion_en"} <= set(row) for row in value)
    dump(TRANSLATIONS, value)
    print(json.dumps(value, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("normalize")
    judge_parser = sub.add_parser("judge")
    judge_parser.add_argument("model", choices=tuple(MODELS))
    judge_parser.add_argument("--limit", type=int, default=100)
    sub.add_parser("analyze")
    sub.add_parser("translate")
    args = parser.parse_args()
    {"normalize": normalize, "judge": lambda: judge(args.model, args.limit),
     "analyze": analyze, "translate": translate}[args.command]()


if __name__ == "__main__":
    main()
