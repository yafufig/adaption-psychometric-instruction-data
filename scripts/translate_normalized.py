"""Translate normalized rows to English while preserving every ID and metadata field."""
import argparse
import csv
import hashlib
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import adaption
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODEL = "qwen3.5-397b"
BATCH_SIZES = {"original": 20, "adapted": 5}
INPUTS = {
    "original": (ROOT / "work/source-language/original/psychometric_seed_v1.csv", ROOT / "data/en/psychometric_seed_v1_en.csv", "data/original/psychometric_seed_v1.csv"),
    "adapted": (ROOT / "work/source-language/adapted/psychometric_adapted_v1.csv", ROOT / "data/en/psychometric_adapted_v1_en.csv", "data/adapted/psychometric_adapted_v1.csv"),
}
MANIFEST = ROOT / "data/en/normalized_translation_manifest.json"


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def prompt(rows):
    payload = [{"example_id": row["example_id"], "prompt": row["prompt"], "completion": row["completion"],
                **({field: row[field] for field in ("adapted_prompt", "adapted_completion") if field in row})}
               for row in rows]
    return (
        "Translate every prompt and completion into natural English without changing the item or rating. "
        "Preserve meaning, hedging, and safety constraints; do not add facts or personality/clinical inferences. "
        "Return only JSON with a top-level `translations` list. Each object must contain `example_id`, `prompt`, "
        "`completion`, and every field present among `adapted_prompt` and `adapted_completion` in the input. "
        "Use the exact same `example_id` values; do not reorder, merge, omit, or duplicate examples.\n\n"
        + json.dumps(payload, ensure_ascii=False)
    )


def parse_response(text, rows):
    value = json.loads(text[text.index("{"):text.rindex("}") + 1])["translations"]
    expected = {row["example_id"] for row in rows}
    assert len(value) == len(rows) and {row["example_id"] for row in value} == expected
    output = []
    for source, translated in zip(rows, value):
        assert source["example_id"] == translated["example_id"]
        for field in ("prompt", "completion", "adapted_prompt", "adapted_completion"):
            if field in source:
                assert isinstance(translated.get(field), str) and translated[field].strip()
        output.append({**source, **{field: translated[field] for field in ("prompt", "completion", "adapted_prompt", "adapted_completion") if field in source}})
    return output


def translate(kind):
    source, target, recorded_source = INPUTS[kind]
    rows = read_rows(source)
    cache_dir = ROOT / "work" / "translation_batches" / kind
    cache_dir.mkdir(parents=True, exist_ok=True)
    client = adaption.Adaption(max_retries=0, timeout=300)
    lock = threading.Lock()
    bucket_lock = threading.Lock()
    next_call = [time.time()]
    batch_size = BATCH_SIZES[kind]
    batches = [rows[index:index + batch_size] for index in range(0, len(rows), batch_size)]

    def call(index_batch):
        index, batch = index_batch
        cache_file = cache_dir / f"{index:03d}.json"
        if cache_file.exists():
            return json.loads(cache_file.read_text())
        record = {"batch": index, "batch_size": batch_size, "translations": None, "attempts": []}
        for seed in (0, 1, 2):
            for retry in range(12):
                with bucket_lock:
                    slot = max(time.time(), next_call[0])
                    next_call[0] = slot + 60 / 22
                time.sleep(max(0, slot - time.time()))
                try:
                    response = client.chat.completions.create(
                        model=MODEL, messages=[{"role": "user", "content": prompt(batch)}],
                        temperature=0, seed=seed, max_tokens=12000, response_format={"type": "json_object"},
                        reasoning_effort="none", store=False)
                    break
                except adaption.RateLimitError:
                    print(json.dumps({"kind": kind, "batch": index, "error": "rate_limit", "retry": retry}), flush=True)
                    time.sleep(5 + np.random.rand() * 5)
                except Exception as error:
                    print(json.dumps({"kind": kind, "batch": index, "error": type(error).__name__, "retry": retry}), flush=True)
                    time.sleep(min(60, 2 ** min(retry, 5) + np.random.rand()))
            else:
                record["error"] = "api"
                break
            text = response.choices[0].message.content or ""
            record["attempts"].append(seed)
            try:
                translated = parse_response(text, batch)
                record["translations"] = translated
                break
            except (ValueError, AssertionError, json.JSONDecodeError) as error:
                record["error"] = str(error)
                record["invalid_text_tail"] = text[-500:]
                print(json.dumps({"kind": kind, "batch": index, "error": "invalid_json", "detail": str(error)[:200], "response_chars": len(text), "seed": seed}), flush=True)
        if record["translations"] is None:
            raise RuntimeError(f"Translation batch {index} failed: {record.get('error')}")
        cache_file.write_text(json.dumps(record, ensure_ascii=False) + "\n")
        print(json.dumps({"kind": kind, "batch": index, "rows": len(batch), "status": "saved"}), flush=True)
        return record

    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(call, enumerate(batches)))
    output = [row for record in records for row in record["translations"]]
    assert len(output) == 500 and len({row["example_id"] for row in output}) == 500
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows([{key: "\n".join(line.rstrip() for line in str(value).splitlines()) for key, value in row.items()} for row in output])
    with target.with_suffix(".jsonl").open("w", encoding="utf-8") as stream:
        for row in output:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    manifest = {
        "kind": kind, "model": MODEL, "rows": len(output), "batches": len(records), "batch_size": batch_size,
        "source": recorded_source, "archived_source": str(source.relative_to(ROOT)), "source_in_public_package": False,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "output": str(target.relative_to(ROOT)), "output_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "script": "scripts/translate_normalized.py", "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    if MANIFEST.exists():
        previous = json.loads(MANIFEST.read_text())
    else:
        previous = {}
    previous[kind] = manifest
    MANIFEST.write_text(json.dumps(previous, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(manifest, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=tuple(INPUTS))
    args = parser.parse_args()
    translate(args.kind)


if __name__ == "__main__":
    main()
