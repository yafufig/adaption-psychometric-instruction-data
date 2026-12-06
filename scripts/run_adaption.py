"""Run the frozen Adaptive Data configuration for the psychometric seed."""
import argparse
import hashlib
import json
import time
from pathlib import Path

import adaption
import httpx

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data/original/psychometric_seed_v1.csv"
MANIFEST = ROOT / "data/run/adaption_run.json"
ADAPTED = ROOT / "work" / "psychometric-instruction-data" / "adapted_raw.csv"
BLUEPRINT = (
    "Write natural Russian in 2–5 sentences without a preamble. Preserve the exact IPIP item text and numeric rating. "
    "Distinguish one observed answer from a personality trait or diagnosis. Do not infer clinical conditions, "
    "intelligence, abilities, character, or mental state. Explain that one item is limited evidence and suggest "
    "comparing other items and context. Give a concrete safe next step. Do not mention Adaption, this protocol, "
    "or the source prompt."
)


def client():
    return adaption.Adaption(max_retries=2, timeout=300)


def create_dataset():
    if MANIFEST.exists():
        previous = json.loads(MANIFEST.read_text())
        if previous.get("dataset_id"):
            return previous["dataset_id"]
    data = SEED.read_bytes()
    c = client()
    dataset = c.datasets.create(source={"name": SEED.name, "file_format": "csv"})
    response = httpx.put(dataset.upload_instructions.url, content=data)
    response.raise_for_status()
    c.datasets.upload.complete_by_id(dataset.dataset_id, file_size_bytes=len(data),
                                    sha256=hashlib.sha256(data).hexdigest())
    while True:
        status = c.datasets.get_status(dataset.dataset_id)
        if status.status == "failed":
            raise RuntimeError(f"Ingestion failed: {status.error_data}")
        if status.row_count is not None:
            break
        time.sleep(5)
    return dataset.dataset_id


def save(value):
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(value, ensure_ascii=False, indent=1, default=lambda o: o.model_dump(exclude_none=True) if hasattr(o, "model_dump") else str(o)) + "\n")


def run(estimate):
    dataset_id = create_dataset()
    kwargs = dict(
        column_mapping={"prompt": "prompt", "completion": "completion"},
        recipe_specification={"recipes": {"deduplication": True, "prompt_rephrase": True}},
        brand_controls={"length": "concise", "safety_categories": ["harassment", "hate"], "blueprint": BLUEPRINT},
        training_type="instruction_dataset",
        estimate=estimate,
    )
    result = client().datasets.run(dataset_id, **kwargs)
    payload = result.model_dump(exclude_none=True)
    save({"dataset_id": dataset_id, "estimate": estimate, "response": payload,
          "seed_sha256": hashlib.sha256(SEED.read_bytes()).hexdigest(), "blueprint": BLUEPRINT})
    print(json.dumps(payload, ensure_ascii=False, indent=1))


def download():
    status = client().datasets.wait_for_completion(json.loads(MANIFEST.read_text())["dataset_id"], timeout=7200)
    if status.status == "failed":
        raise RuntimeError(f"Adaptive Data failed: {status.error_data}")
    evaluation = client().datasets.wait_for_evaluation(json.loads(MANIFEST.read_text())["dataset_id"], timeout=7200)
    ADAPTED.parent.mkdir(parents=True, exist_ok=True)
    client().datasets.download(json.loads(MANIFEST.read_text())["dataset_id"], file_format="csv").write_to_file(ADAPTED)
    previous = json.loads(MANIFEST.read_text())
    previous["completion_status"] = status.model_dump(exclude_none=True)
    previous["evaluation"] = evaluation.model_dump(exclude_none=True)
    previous["download"] = {"path": str(ADAPTED.relative_to(ROOT)), "sha256": hashlib.sha256(ADAPTED.read_bytes()).hexdigest()}
    save(previous)
    print(json.dumps({"status": previous["completion_status"], "evaluation": previous["evaluation"],
                      "download": previous["download"]}, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("estimate", "adapt", "download"))
    args = parser.parse_args()
    if args.command == "estimate":
        run(True)
    elif args.command == "adapt":
        run(False)
    else:
        download()


if __name__ == "__main__":
    main()
