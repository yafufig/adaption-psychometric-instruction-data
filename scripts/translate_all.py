"""Translate the complete original and adapted datasets to English via Adaption."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

import adaption
import httpx

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/en/translation_run.json"
INPUTS = {
    "original": (ROOT / "data/original/psychometric_seed_v1.csv", ROOT / "data/en/psychometric_seed_v1_en.csv", "psychometric-en-original-v1"),
    "adapted": (ROOT / "data/adapted/psychometric_adapted_v1.csv", ROOT / "data/en/psychometric_adapted_v1_en.csv", "psychometric-en-adapted-v1"),
}


def client():
    return adaption.Adaption(max_retries=2, timeout=300)


def create_dataset(path):
    data = path.read_bytes()
    c = client()
    dataset = c.datasets.create(source={"name": path.name, "file_format": "csv"})
    response = httpx.put(dataset.upload_instructions.url, content=data)
    response.raise_for_status()
    c.datasets.upload.complete_by_id(dataset.dataset_id, file_size_bytes=len(data),
                                    sha256=hashlib.sha256(data).hexdigest())
    while True:
        status = c.datasets.get_status(dataset.dataset_id)
        if status.status == "failed":
            raise RuntimeError(f"Ingestion failed: {status.error_data}")
        if status.row_count is not None:
            return dataset.dataset_id
        import time
        time.sleep(5)


def save(value):
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n")


def run(estimate):
    result = {}
    for name, (source, _target, idempotency_key) in INPUTS.items():
        dataset_id = create_dataset(source)
        response = client().datasets.translate(dataset_id, sample_rate=1.0, languages=["en"],
                                               estimate=estimate, idempotency_key=idempotency_key)
        result[name] = {"source_dataset_id": dataset_id, "response": response.model_dump(exclude_none=True),
                        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest()}
        print(name, json.dumps(result[name], ensure_ascii=False, indent=1))
    save(result)


def english_row(row):
    for field in ("language", "language_code", "target_language", "lang", "locale"):
        if row.get(field):
            return row[field].lower().startswith("en")
    text = row.get("prompt", "") + " " + row.get("completion", "") + " " + row.get("enhanced_completion", "")
    return len(re.findall(r"[А-Яа-я]", text)) < 5


def download():
    previous = json.loads(MANIFEST.read_text())
    for name, (_source, target, _key) in INPUTS.items():
        response = previous[name]["response"]
        dataset_id = response["dataset_id"]
        status = client().datasets.wait_for_completion(dataset_id, timeout=7200)
        if status.status == "failed":
            raise RuntimeError(f"Translation failed: {status.error_data}")
        raw = ROOT / "work" / "translations" / f"{target.name}"
        raw.parent.mkdir(parents=True, exist_ok=True)
        client().datasets.download(dataset_id, file_format="csv").write_to_file(raw)
        with raw.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        english = [row for row in rows if english_row(row)]
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows([{key: "\n".join(line.rstrip() for line in str(value).splitlines()) for key, value in row.items()} for row in english])
        with target.with_suffix(".jsonl").open("w", encoding="utf-8") as stream:
            for row in english:
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
        previous[name]["completion_status"] = status.model_dump(exclude_none=True)
        previous[name]["translated_dataset_id"] = dataset_id
        previous[name]["raw_download"] = {"path": str(raw.relative_to(ROOT)), "sha256": hashlib.sha256(raw.read_bytes()).hexdigest()}
        previous[name]["english_download"] = {"path": str(target.relative_to(ROOT)), "rows": len(english),
                                             "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                                             "columns": list(rows[0])}
        previous[name]["english_example"] = english[0] if english else None
        print(name, json.dumps(previous[name]["english_download"], ensure_ascii=False, indent=1))
        if len(english) != 500:
            raise SystemExit(f"Expected 500 English rows for {name}, got {len(english)}")
    save(previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("estimate", "translate", "download"))
    args = parser.parse_args()
    if args.command == "estimate":
        run(True)
    elif args.command == "translate":
        run(False)
    else:
        download()


if __name__ == "__main__":
    main()
