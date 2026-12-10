"""Final dataset with a numeric-fidelity gate (v3 runs). Default slot: 1, fixed before its results were seen.
Gate for an adapted row: (1) every person-level percentage of the profile appears in the answer; (2) every number in the
answer is either a given percentage (profile or population) or the absolute difference of two given percentages.
Rows that fail keep the seed completion and are flagged. Writes data/final/ and data/final/gate_report.json."""
import json, re, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; DEFAULT = 1


def nums(t): return [int(x) for x in re.findall(r"(?<![\d.])(\d{1,3})(?![\d.])", str(t))]


def gate(answer, e):
    if not isinstance(answer, str): return False
    given = set(e["probs_pct"]) | set(e["base_pct"]); diffs = {abs(a - b) for a, b in combinations(list(e["probs_pct"]) + list(e["base_pct"]), 2)}
    got = nums(answer); pc = [int(x) for x in re.findall(r"(\d{1,3})\s?(?:%|per ?cent)", answer)]
    return all(p in pc for p in e["probs_pct"]) and all(n in given or n in diffs for n in got)


def main():
    ev = {e["id"]: e for e in json.loads((ROOT / "data/eval_truth_private.json").read_text())}; rep = {}
    for s in (1, 2, 3, 4):
        f = ROOT / "data/runs-v3" / f"slot-{s}" / "normalized.csv"
        if not f.exists(): continue
        m = pd.read_csv(f); ok = np.array([gate(r.adapted, ev[r.id]) for r in m.itertuples()]); rep[s] = {"rows": int(len(m)), "pass": int(ok.sum()), "pass_share": float(ok.mean())}
        if s == DEFAULT:
            out = ROOT / "data/final"; out.mkdir(exist_ok=True)
            fin = pd.DataFrame({"id": m.id, "prompt": m.prompt, "original_completion": m.completion, "adapted_completion": m.adapted,
                                "final_completion": np.where(ok, m.adapted, m.completion), "passed_numeric_gate": ok})
            fin.to_csv(out / "gss_opinion_final_v3.csv", index=False); fin.to_json(out / "gss_opinion_final_v3.jsonl", orient="records", lines=True)
    (ROOT / "data/final").mkdir(exist_ok=True); (ROOT / "data/final/gate_report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
