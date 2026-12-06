"""Run one direct English Adaptive Data pipeline for a selected credential slot."""
import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import adaption
import httpx

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/en/psychometric_seed_v1_en.csv"
BLUEPRINT = (
    "Write natural English in 2–5 sentences without a preamble. Preserve the exact IPIP item text and numeric rating. "
    "Distinguish one observed answer from a personality trait or diagnosis. Do not infer clinical conditions, "
    "intelligence, abilities, character, or mental state. Explain that one item is limited evidence and suggest "
    "comparing other items and context. Give a concrete safe next step. Do not mention Adaption, this protocol, "
    "or the source prompt."
)


def payload(value):
    return value.model_dump(exclude_none=True) if hasattr(value, "model_dump") else value


class DirectRun:
    def __init__(self, slot):
        self.slot = slot
        self.directory = ROOT / "data/en/direct-english-runs" / f"slot-{slot}"
        self.manifest_path = self.directory / "run_manifest.json"
        self.raw_path = self.directory / "raw_adapted_en.csv"
        self.directory.mkdir(parents=True, exist_ok=True)
        self.manifest = json.loads(self.manifest_path.read_text()) if self.manifest_path.exists() else {
            "slot": slot,
            "source": str(SOURCE.relative_to(ROOT)),
            "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "blueprint": BLUEPRINT,
        }
        self.client = adaption.Adaption(max_retries=2, timeout=300)

    def save(self):
        self.manifest["updated_utc"] = datetime.now(timezone.utc).isoformat()
        self.manifest_path.write_text(json.dumps(self.manifest, ensure_ascii=False, indent=1, default=payload) + "\n")

    def create_dataset(self):
        if self.manifest.get("dataset_id"):
            return self.manifest["dataset_id"]
        data = SOURCE.read_bytes()
        dataset = self.client.datasets.create(source={"name": f"psychometric_seed_v1_en_slot_{self.slot}.csv", "file_format": "csv"})
        response = httpx.put(dataset.upload_instructions.url, content=data, timeout=120)
        response.raise_for_status()
        self.client.datasets.upload.complete_by_id(dataset.dataset_id, file_size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        while True:
            status = self.client.datasets.get_status(dataset.dataset_id)
            if status.status == "failed":
                raise RuntimeError(f"Ingestion failed: {status.error_data}")
            if status.row_count is not None:
                break
            time.sleep(5)
        self.manifest["dataset_id"] = dataset.dataset_id
        self.manifest["ingestion_status"] = payload(status)
        self.save()
        return dataset.dataset_id

    def parameters(self, estimate):
        return dict(
            column_mapping={"prompt": "prompt", "completion": "completion"},
            recipe_specification={"recipes": {"deduplication": True, "prompt_rephrase": True}},
            brand_controls={"length": "concise", "safety_categories": ["harassment", "hate"], "blueprint": BLUEPRINT},
            training_type="instruction_dataset",
            estimate=estimate,
        )

    def estimate(self):
        dataset_id = self.create_dataset()
        if not self.manifest.get("estimate_response"):
            result = self.client.datasets.run(dataset_id, **self.parameters(True))
            self.manifest["estimate_response"] = payload(result)
            self.save()
        print(json.dumps(self.manifest["estimate_response"], ensure_ascii=False, indent=1))

    def run(self):
        if not self.manifest.get("estimate_response"):
            raise RuntimeError("Estimate must be recorded before the actual run")
        dataset_id = self.create_dataset()
        if not self.manifest.get("run_response"):
            result = self.client.datasets.run(dataset_id, **self.parameters(False))
            self.manifest["run_response"] = payload(result)
            self.save()
        print(json.dumps(self.manifest["run_response"], ensure_ascii=False, indent=1))

    def download(self):
        if not self.manifest.get("run_response"):
            raise RuntimeError("No actual direct English run is recorded")
        dataset_id = self.manifest["dataset_id"]
        status = self.client.datasets.wait_for_completion(dataset_id, timeout=7200)
        if status.status == "failed":
            raise RuntimeError(f"Adaptive Data failed: {status.error_data}")
        evaluation = self.client.datasets.wait_for_evaluation(dataset_id, timeout=7200)
        self.client.datasets.download(dataset_id, file_format="csv").write_to_file(self.raw_path)
        self.manifest["completion_status"] = payload(status)
        self.manifest["evaluation"] = payload(evaluation)
        self.manifest["download"] = {
            "path": str(self.raw_path.relative_to(ROOT)),
            "sha256": hashlib.sha256(self.raw_path.read_bytes()).hexdigest(),
        }
        self.save()
        print(json.dumps({"slot": self.slot, "status": self.manifest["completion_status"], "evaluation": self.manifest["evaluation"], "download": self.manifest["download"]}, ensure_ascii=False, indent=1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slot", type=int, required=True, choices=(1, 2, 3, 4))
    parser.add_argument("command", choices=("estimate", "run", "download"))
    args = parser.parse_args()
    run = DirectRun(args.slot)
    {"estimate": run.estimate, "run": run.run, "download": run.download}[args.command]()


if __name__ == "__main__":
    main()
