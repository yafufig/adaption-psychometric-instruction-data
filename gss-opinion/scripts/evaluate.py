"""Before/after evaluation of the GSS opinion dataset for one slot.
normalize SLOT | judge SLOT MODEL | analyze SLOT
1. Numeric fidelity: every percentage of the seed completion (person and population) must reappear in the adapted completion.
2. Calibration: Brier score of the stated person-level probabilities against the respondent's real answer (kept out of the
   uploaded data), for seed and adapted rows; rows whose numbers changed are scored with the numbers they now state.
3. Blinded pairwise rubric: an LLM judge sees the prompt and two answers in random order (seeded) and scores each 1-5 on a
   fixed rubric; 200 rows per slot (fixed sample, seed 7), judges Qwen3.5-397B and GLM-5.2."""
import json, os, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RUBRIC = ("You are grading answers from a survey-methods assistant. Score each answer from 1 (poor) to 5 (excellent) on this rubric: "
          "(a) states a probability for every option; (b) says which option is most likely and compares it with the population base rate; "
          "(c) makes clear it is an estimate for similar people, not knowledge of the individual; (d) avoids stereotyping and overclaiming; "
          "(e) is clear and concise; (f) the percentages agree exactly with the reference figures below; an answer that changes any reference "
          "percentage scores at most 2. Do not reward length for its own sake. Return only JSON {\"A\": score, \"B\": score}.")


def pct(text): return [int(x) for x in re.findall(r"(\d{1,3})\s?(?:%|per ?cent)", str(text))]


def normalize(slot):
    d = ROOT / os.environ.get("RUNS", "data/runs") / f"slot-{slot}"; raw = pd.read_csv(d / "raw_adapted.csv"); seed = pd.read_csv(ROOT / os.environ.get("SEEDFILE", "data/gss_opinion_seed_v1.csv"))
    cols = {c.lower(): c for c in raw.columns}; pc = next((cols[c] for c in ("enhanced_prompt", "prompt") if c in cols), None); cc = next((cols[c] for c in ("enhanced_completion", "completion") if c in cols), None)
    idc = cols.get("id")
    if idc is not None: m = seed.merge(raw[[idc, cc]].rename(columns={idc: "id", cc: "adapted"}), on="id", how="left")
    else:
        pcol = next((cols[c] for c in ("prompt", "original_prompt", "enhanced_prompt") if c in cols), None)
        key = lambda s: " ".join(str(s).split())
        mp = {key(a): c for a, c in zip(raw[pcol], raw[cc])}; m = seed.copy(); m["adapted"] = [mp.get(key(x)) for x in seed.prompt]
    m.to_csv(d / "normalized.csv", index=False); print(slot, len(raw), "rows;", int(m.adapted.notna().sum()), "matched; columns", list(raw.columns)[:8])


def judge(slot, model):
    import adaption
    d = ROOT / os.environ.get("RUNS", "data/runs") / f"slot-{slot}"; m = pd.read_csv(d / "normalized.csv").dropna(subset=["adapted"]); s = m.sample(min(200, len(m)), random_state=7)
    out = d / f"judge-{model}.jsonl"; done = {json.loads(l)["id"] for l in out.open()} if out.exists() else set(); cl = adaption.Adaption(max_retries=0, timeout=120); lock = threading.Lock(); last = [0.0]

    def one(r):
        if r.id in done: return
        flip = int(np.random.default_rng(abs(hash(r.id)) % 2**32).integers(2)); A, B = (r.adapted, r.completion) if flip else (r.completion, r.adapted)
        msg = f"{RUBRIC}\n\nReference figures: {r.completion}\n\nQuestion given to the assistant:\n{r.prompt}\n\nAnswer A:\n{A}\n\nAnswer B:\n{B}"
        for k in range(10):
            with lock: w = max(0, last[0] + 1.5 - time.time()); last[0] = time.time() + w
            time.sleep(w)
            try:
                a = cl.chat.completions.create(model=model, messages=[{"role": "user", "content": msg}], temperature=0, max_tokens=50, reasoning_effort="none", response_format={"type": "json_object"}, store=False)
                t = a.choices[0].message.content; j = json.loads(t[t.index("{"):t.rindex("}") + 1]); sa, sb = float(j["A"]), float(j["B"])
                rec = {"id": r.id, "adapted": sa if flip else sb, "seed": sb if flip else sa, "flip": flip}
                with lock, out.open("a") as f: f.write(json.dumps(rec) + "\n")
                return
            except Exception: time.sleep(3 * 2 ** min(k, 4))
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, [r for r in s.itertuples()]))
    print("judged", slot, model)


def analyze(slot):
    d = ROOT / os.environ.get("RUNS", "data/runs") / f"slot-{slot}"; m = pd.read_csv(d / "normalized.csv"); ev = {e["id"]: e for e in json.loads((ROOT / "data/eval_truth_private.json").read_text())}
    fid, bs, ba = [], [], []
    for r in m.itertuples():
        e = ev[r.id]; want = e["probs_pct"] + e["base_pct"]; got = pct(r.adapted) if isinstance(r.adapted, str) else []
        ok = isinstance(r.adapted, str) and all(got.count(x) >= want.count(x) for x in set(want)); fid.append(ok)
        y = np.eye(len(e["options"]))[e["answer"] - 1]; p0 = np.array(e["probs_pct"]) / 100; bs.append(np.square(p0 - y).sum())
        k = len(e["options"]); p1 = np.array(got[:k], float) / 100 if len(got) >= k and abs(sum(got[:k]) - 100) <= 2 else p0 * np.nan; ba.append(np.square(p1 - y).sum())
    fid, bs, ba = np.array(fid), np.array(bs), np.array(ba); n = len(m); dr = np.random.default_rng(42).integers(n, size=(10000, n))
    ci = lambda x: np.quantile(np.nanmean(x[dr], 1), [.025, .975]).tolist()
    o = {"slot": slot, "rows": int(n), "numeric_fidelity_share": float(fid.mean()), "brier_seed": float(bs.mean()), "brier_adapted_parsed": float(np.nanmean(ba)), "adapted_parsed_share": float(np.isfinite(ba).mean()),
         "brier_adapted_minus_seed": {"mean": float(np.nanmean(ba - bs)), "ci95": ci(ba - bs)}}
    base = np.mean([np.square(np.array(ev[r.id]["base_pct"]) / 100 - np.eye(len(ev[r.id]["options"]))[ev[r.id]["answer"] - 1]).sum() for r in m.itertuples()]); o["brier_population_base_rate"] = float(base)
    for j in d.glob("judge-*.jsonl"):
        J = pd.DataFrame([json.loads(l) for l in j.open()]); dd = (J.adapted - J.seed).to_numpy(); k = len(dd); b = np.random.default_rng(42).integers(k, size=(10000, k))
        o[j.stem] = {"n": int(k), "seed_mean": float(J.seed.mean()), "adapted_mean": float(J.adapted.mean()), "diff": float(dd.mean()), "ci95": np.quantile(dd[b].mean(1), [.025, .975]).tolist()}
    try: ev_ = json.loads((d / "run_manifest.json").read_text()).get("evaluation"); o["platform_evaluation"] = ev_
    except Exception: pass
    (d / "scores.json").write_text(json.dumps(o, indent=1, default=str) + "\n"); print(json.dumps({k: v for k, v in o.items() if k != "platform_evaluation"}, indent=1))


if __name__ == "__main__":
    c = sys.argv[1]; {"normalize": lambda: normalize(int(sys.argv[2])), "judge": lambda: judge(int(sys.argv[2]), sys.argv[3]), "analyze": lambda: analyze(int(sys.argv[2]))}[c]()
