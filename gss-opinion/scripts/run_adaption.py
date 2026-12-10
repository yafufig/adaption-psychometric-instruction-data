"""Adaptive Data run for one credential slot on the GSS opinion seed (estimate | run | download)."""
import argparse, hashlib, json, time
from datetime import datetime, timezone
from pathlib import Path
import adaption, httpx

ROOT = Path(__file__).resolve().parents[1]; SOURCE = ROOT / "data/gss_opinion_seed_v1.csv"; SOURCE_V3 = ROOT / "data/gss_opinion_seed_v3.csv"
BLUEPRINT = ("Answer as a careful survey-methods assistant in 3-5 plain English sentences. Keep every percentage for this person's "
             "options exactly as given and keep the population percentages exactly as given; never change, round or invent numbers. "
             "Say which option is most likely and how it compares with the population base rate. Make clear that these are estimates "
             "for people with a similar profile, not knowledge of this individual's actual view, and that individual opinions vary. "
             "Do not stereotype groups and do not mention Adaption, this protocol or the source prompt.")
BLUEPRINT_V2 = ("Begin the answer by copying the first sentence of the original answer exactly, character for character (it lists this person's "
                "percentages and the population percentages). Then add two or three plain English sentences that name the most likely option, "
                "compare it with the population base rate using only the numbers already given, and say that these are estimates for people "
                "with a similar profile, not knowledge of this individual's view. Never write any number that is not in the original answer. "
                "Do not stereotype groups and do not mention Adaption, this protocol or the source prompt.")
BLUEPRINT_V3 = ("Answer as a careful survey-methods assistant in 3-5 plain English sentences. Use only the numbers given in the question: "
                "repeat this profile's percentages and the population base rate exactly, never change, round or invent a number. Say which "
                "option is most likely for the profile and how far it is from the base rate. Make clear that this is an estimate for similar "
                "people, not knowledge of the individual, and that individual opinions vary. Do not stereotype groups and do not mention "
                "Adaption, this protocol or the source prompt.")
VERSION = "v1"
pl = lambda v: v.model_dump(exclude_none=True) if hasattr(v, "model_dump") else v


class Run:
    def __init__(self, slot):
        self.dir = ROOT / ("data/runs" if VERSION == "v1" else f"data/runs-{VERSION}") / f"slot-{slot}"; self.dir.mkdir(parents=True, exist_ok=True); self.mp = self.dir / "run_manifest.json"
        src = SOURCE_V3 if VERSION == "v3" else SOURCE; bp = {"v1": BLUEPRINT, "v2": BLUEPRINT_V2, "v3": BLUEPRINT_V3}[VERSION]; self.src = src
        self.m = json.loads(self.mp.read_text()) if self.mp.exists() else {"slot": slot, "source": str(src.relative_to(ROOT)), "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(), "blueprint": bp, "version": VERSION}
        self.c = adaption.Adaption(max_retries=2, timeout=300); self.slot = slot

    def save(self): self.m["updated_utc"] = datetime.now(timezone.utc).isoformat(); self.mp.write_text(json.dumps(self.m, indent=1, default=pl) + "\n")

    def dataset(self):
        if self.m.get("dataset_id"): return self.m["dataset_id"]
        data = self.src.read_bytes(); ds = self.c.datasets.create(source={"name": f"gss_opinion_seed_v1_{VERSION}_slot_{self.slot}.csv", "file_format": "csv"})
        httpx.put(ds.upload_instructions.url, content=data, timeout=120).raise_for_status()
        self.c.datasets.upload.complete_by_id(ds.dataset_id, file_size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        while True:
            st = self.c.datasets.get_status(ds.dataset_id)
            if st.status == "failed": raise RuntimeError(st.error_data)
            if st.row_count is not None: break
            time.sleep(5)
        self.m["dataset_id"] = ds.dataset_id; self.m["ingestion_status"] = pl(st); self.save(); return ds.dataset_id

    def params(self, est):
        return dict(column_mapping={"prompt": "prompt", "completion": "completion"}, recipe_specification={"recipes": {"deduplication": True, "prompt_rephrase": False}},
                    brand_controls={"length": "concise", "safety_categories": ["harassment", "hate"], "blueprint": self.m["blueprint"]}, training_type="instruction_dataset", estimate=est)

    def estimate(self):
        i = self.dataset()
        if not self.m.get("estimate_response"): self.m["estimate_response"] = pl(self.c.datasets.run(i, **self.params(True))); self.save()
        print(json.dumps(self.m["estimate_response"], indent=1, default=str))

    def run(self):
        assert self.m.get("estimate_response"); i = self.dataset()
        if not self.m.get("run_response"): self.m["run_response"] = pl(self.c.datasets.run(i, **self.params(False))); self.save()
        print(json.dumps(self.m["run_response"], indent=1, default=str))

    def download(self):
        i = self.m["dataset_id"]; st = self.c.datasets.wait_for_completion(i, timeout=10800)
        if st.status == "failed": raise RuntimeError(st.error_data)
        ev = self.c.datasets.wait_for_evaluation(i, timeout=10800); out = self.dir / "raw_adapted.csv"; self.c.datasets.download(i, file_format="csv").write_to_file(out)
        self.m["completion_status"] = pl(st); self.m["evaluation"] = pl(ev); self.m["download"] = {"path": str(out.relative_to(ROOT)), "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}; self.save()
        print(json.dumps({"slot": self.slot, "evaluation": self.m["evaluation"]}, indent=1, default=str))


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--slot", type=int, required=True); a.add_argument("cmd", choices=("estimate", "run", "download")); a.add_argument("--version", default="v1"); a = a.parse_args(); VERSION = a.version
    getattr(Run(a.slot), a.cmd)()
