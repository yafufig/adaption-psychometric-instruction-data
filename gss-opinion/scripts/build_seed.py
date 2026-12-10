"""Build the seed instruction dataset from GSS 2021-2022 cohort respondents only (the sealed 2024 wave is never used).
Each row: a respondent profile (14 public GSS attributes, no identifiers) + one opinion question -> a short answer stating the
cross-fitted probability of each option (5-fold multinomial logit on the other cohort respondents) and the population base rate.
The person's real answer is kept in a separate evaluation file, never in the uploaded prompt/completion."""
import json, sys, hashlib
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; ART = ROOT.parents[1] / "outputs/topic-search/fresh-fields-and-personality/article-study"
sys.path.insert(0, str(ART)); import gss_v333 as g

N_ROWS, SEED = 800, 20261210


def main():
    d, lab = g.load([2021, 2022]); X = g.onehot(d); n = len(d); fold = np.random.default_rng(1).permutation(n) % 5
    P = {}
    for v in g.TARGETS:
        k = len(g.Q[v][1]); y = d[v].to_numpy().astype(int); P[v] = np.zeros((n, k))
        for f in range(5):
            tr, te = fold != f, fold == f; P[v][te] = g.coh_fit(X[tr], y[tr], X[te], k, Cs=(0.03, 0.1, 0.3))[0]
        print(v, flush=True)
    base = {v: np.bincount(d[v].to_numpy().astype(int), minlength=len(g.Q[v][1]) + 1)[1:] / n for v in g.TARGETS}
    rng = np.random.default_rng(SEED); people = rng.choice(n, N_ROWS, replace=False); items = rng.integers(len(g.TARGETS), size=N_ROWS)
    rows, ev = [], []
    for i, (p, j) in enumerate(zip(people, items)):
        v = g.TARGETS[j]; text, opts = g.Q[v]; q = (g.SPEND + " " + text) if v.startswith("nat") else text
        prompt = ("A survey researcher describes one adult from a national U.S. survey and asks how this person is likely to answer one question.\n\n"
                  f"Profile:\n{g.persona_text(d.iloc[p], lab)}\n\nQuestion: {q}\nOptions: " + "; ".join(opts) + "\n\nGive the probability of each option.")
        pr = P[v][p]; pr = np.round(pr * 100).astype(int); pr[-1] = 100 - pr[:-1].sum(); b = np.round(base[v] * 100).astype(int); b[-1] = 100 - b[:-1].sum()
        completion = "; ".join(f"{o}: {x}%" for o, x in zip(opts, pr)) + ". Population: " + "; ".join(f"{o} {x}%" for o, x in zip(opts, b)) + "."
        rid = f"gss{i:04d}"; rows.append({"id": rid, "prompt": prompt, "completion": completion})
        ev.append({"id": rid, "item": v, "options": opts, "probs_pct": pr.tolist(), "base_pct": b.tolist(), "answer": int(d.iloc[p][v]), "year": int(d.iloc[p]["year"])})
    pd.DataFrame(rows).to_csv(ROOT / "data/gss_opinion_seed_v1.csv", index=False)
    with (ROOT / "data/gss_opinion_seed_v1.jsonl").open("w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    (ROOT / "data/eval_truth_private.json").write_text(json.dumps(ev))
    print(len(rows), hashlib.sha256((ROOT / "data/gss_opinion_seed_v1.csv").read_bytes()).hexdigest())
    print(rows[0]["prompt"][-400:], "\n->", rows[0]["completion"])


if __name__ == "__main__":
    main()
