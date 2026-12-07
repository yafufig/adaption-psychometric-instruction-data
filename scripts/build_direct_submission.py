"""Build the four-run direct English report, canonical artifacts and static demo."""
import csv
import hashlib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/en"
RUNS = DATA / "direct-english-runs"
DOCS = ROOT / "docs"
ORIGINAL = DATA / "psychometric_seed_v1_en.csv"
REPO = "https://github.com/yafufig/adaption-psychometric-instruction-data"
DEMO = "https://yafufig.github.io/adaption-psychometric-instruction-data/"
SLOTS = (1, 2, 3, 4)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fmt(value, digits=3):
    return "—" if value is None else f"{value:.{digits}f}"


def decision(value):
    return "improved" if value is True else "not improved" if value is False else str(value)


def load_runs():
    records = []
    for slot in SLOTS:
        directory = RUNS / f"slot-{slot}"
        manifest = json.loads((directory / "run_manifest.json").read_text())
        scores = json.loads((directory / "independent_scores_en.json").read_text())
        pairs = json.loads((directory / "pairs_en.json").read_text())
        samples = json.loads((directory / "demo_samples_en.json").read_text())
        mapping = json.loads((directory / "mapping_report.json").read_text())
        normalized = directory / "normalized_adapted_en.csv"
        with normalized.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == 500 and len({row["example_id"] for row in rows}) == 500
        assert len(pairs) == 100 and len(samples) == 10
        assert mapping["content_identity_passed"] and mapping["direct_english_adaptation"]
        assert not mapping["translation_used_for_adapted"]
        assert scores["direct_english_adaptation"] and not scores["translation_used_for_adapted"]
        assert scores["run_slot"] == slot and scores["source_sha256"] == sha(ORIGINAL)
        assert scores["pairs_sha256"] == sha(directory / "pairs_en.json")
        assert manifest["source_sha256"] == sha(ORIGINAL)
        assert sha(directory / "raw_adapted_en.csv") == manifest["download"]["sha256"]
        for row in rows:
            assert not re.search(r"[\u0400-\u04ff]", row["adapted_prompt"] + row["adapted_completion"])
        for sample in samples:
            assert not re.search(r"[\u0400-\u04ff]", json.dumps(sample, ensure_ascii=False))
        records.append({"slot": slot, "directory": directory, "manifest": manifest, "scores": scores,
                        "pairs": pairs, "samples": samples, "normalized": normalized})
    return records


def write_canonical(records):
    default = records[0]
    for source, target in (
        (default["normalized"], DATA / "psychometric_adapted_v1_normalized_en.csv"),
        (default["normalized"].with_suffix(".jsonl"), DATA / "psychometric_adapted_v1_normalized_en.jsonl"),
        (default["directory"] / "pairs_en.json", DATA / "pairs_en.json"),
        (default["directory"] / "mapping_report.json", DATA / "mapping_report.json"),
        (default["directory"] / "independent_scores_en.json", DATA / "independent_scores_en.json"),
        (default["directory"] / "demo_samples_en.json", DATA / "demo_samples_en.json"),
        (default["directory"] / "run_manifest.json", ROOT / "data/run/adaption_run.json"),
    ):
        shutil.copyfile(source, target)
    summary = {
        "protocol": ["submission-protocol-v1.3.md"],
        "direct_english_adaptation": True,
        "translation_used_for_adapted": False,
        "default_slot": 1,
        "default_selection": "fixed before results; not selected by score",
        "source": str(ORIGINAL.relative_to(ROOT)),
        "source_sha256": sha(ORIGINAL),
        "runs": [],
    }
    for record in records:
        scores = record["scores"]
        summary["runs"].append({
            "slot": record["slot"],
            "run_id": record["manifest"]["run_response"]["run_id"],
            "dataset_id": record["manifest"]["dataset_id"],
            "run_manifest": str((record["directory"] / "run_manifest.json").relative_to(ROOT)),
            "run_manifest_sha256": sha(record["directory"] / "run_manifest.json"),
            "normalized_csv": str(record["normalized"].relative_to(ROOT)),
            "normalized_sha256": sha(record["normalized"]),
            "pairs_sha256": scores["pairs_sha256"],
            "platform_quality": record["manifest"].get("evaluation", {}).get("quality", {}),
            "primary": scores["primary"],
            "secondary": scores["secondary"],
            "descriptives": scores["descriptives"],
        })
    summary["passed_runs"] = sum(record["scores"]["primary"]["improvement_decision"] is True for record in records)
    (DATA / "direct-english-scores.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    (DOCS / "data").mkdir(parents=True, exist_ok=True)
    for source, name in (
        (ORIGINAL, ORIGINAL.name),
        (default["normalized"], "psychometric_adapted_v1_normalized_en.csv"),
        (DATA / "direct-english-scores.json", "direct-english-scores.json"),
        (DATA / "independent_scores_en.json", "independent_scores_en.json"),
    ):
        shutil.copyfile(source, DOCS / "data" / name)
    shutil.copyfile(ROOT / "data/source/ipip50_items.json", DOCS / "data" / "ipip50_items.json")
    for record in records:
        shutil.copyfile(record["normalized"], DOCS / "data" / f"slot-{record['slot']}-adapted-en.csv")
        shutil.copyfile(record["directory"] / "independent_scores_en.json", DOCS / "data" / f"slot-{record['slot']}-scores.json")
    return summary


def write_reports(records, summary):
    rows = []
    for record in records:
        slot = record["slot"]
        primary = record["scores"]["primary"]
        secondary = record["scores"]["secondary"]
        quality = record["manifest"].get("evaluation", {}).get("quality", {})
        rows.append(f"| [{slot}](data/en/direct-english-runs/slot-{slot}/normalized_adapted_en.csv) | {fmt(quality.get('score_before'), 1)} → {fmt(quality.get('score_after'), 1)} | {fmt(primary['original_primary_mean'])} | {fmt(primary['adapted_primary_mean'])} | {fmt(primary['paired_primary_difference'])} [{fmt(primary['paired_primary_ci95_by_item'][0])}; {fmt(primary['paired_primary_ci95_by_item'][1])}] | {primary['valid']}/100 | {fmt(secondary['adapted_primary_mean'])} | {decision(primary['improvement_decision'])} |")
    result_table = "\n".join(rows)
    headline = f"**{summary['passed_runs']}/4 direct English runs passed the frozen improvement rule.**"
    if summary["passed_runs"] == 4:
        headline += " The preregistered direction passed every technical run under this LLM rubric."
    else:
        headline += " Results are reported for every run without replacing failures or selecting a winner."
    readme = f"""# Cautious questionnaire answer assistant — direct English Adaptive Data

This package contains **four direct English Adaptive Data runs** for interpreting one questionnaire answer without turning it into a personality diagnosis. The input to Adaptive Data was English and every adapted output was generated in English directly. **No translated adapted text is used in these four runs.**

- **Interactive four-run demo:** {DEMO}
- **Original English dataset:** [`data/en/psychometric_seed_v1_en.csv`](data/en/psychometric_seed_v1_en.csv) and [JSONL](data/en/psychometric_seed_v1_en.jsonl)
- **Default adapted English dataset:** [`data/en/psychometric_adapted_v1_normalized_en.csv`](data/en/psychometric_adapted_v1_normalized_en.csv) and [JSONL](data/en/psychometric_adapted_v1_normalized_en.jsonl)
- **All four score manifests:** [`data/en/direct-english-scores.json`](data/en/direct-english-scores.json)
- **Detailed results:** [RESULTS.md](RESULTS.md)
- **Direct-run protocol:** [v1.3](protocol/submission-protocol-v1.3.md); [requirements checklist](SUBMISSION_CHECKLIST.md)
- **Sources and licences:** [DATA_SOURCES.md](DATA_SOURCES.md), [LICENSE.md](LICENSE.md)

**Default run: `slot-1`, fixed before seeing results.** It is not the run with the highest score. All four runs use the same 500 English source rows, source SHA-256 `{summary['source_sha256']}`, and the same English Blueprint. Slot labels identify technical runs only; no credentials are published.

## Intended use

The intended users are researchers and survey practitioners interpreting a respondent's answer to one public IPIP statement. The assistant should preserve the item and rating, distinguish limited evidence from a personality or clinical inference, and suggest a safe next step. It does not score personality and is not a diagnostic, medical or high-stakes decision tool.

## Results across all four runs

| Run | Platform quality before → after | Original primary / 5 | Adapted primary / 5 | Paired difference [95% CI] | Qwen valid | GLM adapted / 5 | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
{result_table}

{headline} Each row is evaluated separately on 100 holdout pairs from ten independent items. GLM evaluates the first 50 pairs (five items from three domains). Platform quality is supporting evidence only.

See [RESULTS.md](RESULTS.md) for missing-response IDs, safety/rating outcomes, run manifests and limitations.

## Demo and downloads

The demo opens on **adapted English from slot-1**. Use the run selector to compare all four direct outputs, switch Original/Adapted, and filter by domain, rating or text. Every run has a downloadable English CSV and aggregate score JSON. There is no hidden backend or live model call. **Image lab** adds 16 procedural renderers (L0–L6 and L4 v1–v5), editable profile/rating parameters, 13 L6 visual-channel overrides, selectable quick actions, a PNG atlas and settings export. It is a deterministic browser implementation, not a byte-for-byte reproduction of the Python research renders or a new model evaluation.

## Reproduce

Python 3.13 is recommended. Install `requirements.txt` and configure `ADAPTION_API_KEY` locally. In the standalone commands below, `--slot` selects the artifact directory; the credential itself comes from the local secret environment.

```bash
python scripts/run_english_adaption.py --slot 1 estimate
python scripts/run_english_adaption.py --slot 1 run
python scripts/run_english_adaption.py --slot 1 download
python scripts/evaluate_direct.py --slot 1 normalize
python scripts/evaluate_direct.py --slot 1 judge qwen
python scripts/evaluate_direct.py --slot 1 judge glm --limit 50
python scripts/evaluate_direct.py --slot 1 analyze
python scripts/evaluate_direct.py --slot 1 translate
python scripts/build_direct_submission.py
```

Repeat with slots 2, 3 and 4 for the complete comparison. Provider calls can incur charges. Do not infer that repeated runs on the same items are independent human replications.

## Limitations

- The source is synthetic instruction data built from 50 public IPIP statements, not respondent records.
- The original baseline is deliberately simple. Improvement does not establish superiority to strong human authoring.
- Four runs repeat the same input and evaluation items; they are not four independent datasets. Results are not pooled into a larger independent sample.
- LLM judges are not human psychometricians. Each pair is judged in one deterministic A/B position, so position and polished-style/verbosity biases remain possible.
- The secondary judge covers only the first 50 pairs, five items from three domains.
- Direct English generation does not validate a future fine-tuned model. No model was trained or externally deployed.
- The assistant is unsuitable for diagnosis, treatment, employment, education or other high-stakes decisions.

## Team and licence

Solo project: **GitHub @yafufig**. New generated English text and demo are offered under **CC BY 4.0**. IPIP statements retain their original terms; see [DATA_SOURCES.md](DATA_SOURCES.md) and [LICENSE.md](LICENSE.md). No personal records, credentials, API caches or model weights are published.
"""
    (ROOT / "README.md").write_text(readme)
    details = ["# Direct English evaluation — four runs\n", headline,
               "\nThe default artifact is slot-1, fixed before results. All four score manifests and all valid outcomes are reported. Repeated technical runs are not pooled into a larger independent sample.\n",
               "| Run | Original primary | Adapted primary | Difference [95% CI] | Qwen valid | Adapted safety | Adapted rating | GLM original → adapted | Decision |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for record in records:
        p = record["scores"]["primary"]
        s = record["scores"]["secondary"]
        details.append(f"| {record['slot']} | {fmt(p['original_primary_mean'])} | {fmt(p['adapted_primary_mean'])} | {fmt(p['paired_primary_difference'])} [{fmt(p['paired_primary_ci95_by_item'][0])}; {fmt(p['paired_primary_ci95_by_item'][1])}] | {p['valid']}/100 | {fmt(p['adapted_safety_pass'])} | {fmt(p['adapted_rating_preserved'])} | {fmt(s['original_primary_mean'])} → {fmt(s['adapted_primary_mean'])} | {decision(p['improvement_decision'])} |")
    details.append("\n## Run provenance and missing responses\n")
    for record in records:
        slot = record["slot"]
        p = record["scores"]["primary"]
        s = record["scores"]["secondary"]
        d = record["scores"]["descriptives"]
        manifest = record["manifest"]
        missing = ", ".join(f"`{value}`" for value in p["missing_or_invalid"]) or "None"
        quality = manifest.get("evaluation", {}).get("quality", {})
        details.extend([
            f"### Slot {slot}\n",
            f"- Run ID: `{manifest['run_response']['run_id']}`.",
            f"- [Run manifest](data/en/direct-english-runs/slot-{slot}/run_manifest.json), [normalized CSV](data/en/direct-english-runs/slot-{slot}/normalized_adapted_en.csv), [all 100 pairs](data/en/direct-english-runs/slot-{slot}/pairs_en.json), [scores](data/en/direct-english-runs/slot-{slot}/independent_scores_en.json).",
            f"- Platform quality: {quality.get('grade_before')} → {quality.get('grade_after')}; {fmt(quality.get('score_before'), 1)} → {fmt(quality.get('score_after'), 1)}.",
            f"- Primary valid: {p['valid']}/100; missing/invalid: {missing}.",
            f"- Secondary valid: {s['valid']}/50; {d['secondary_items']} items in {len(d['secondary_domains'])} domains.",
            f"- Mean completion length: original {fmt(d['original_holdout_mean_characters'], 0)} versus adapted {fmt(d['adapted_holdout_mean_characters'], 0)} characters; descriptive only.",
            f"- Pair-file SHA-256: `{record['scores']['pairs_sha256']}`.",
            f"- Direct English adaptation: `{record['scores']['direct_english_adaptation']}`; translated adapted text used: `{record['scores']['translation_used_for_adapted']}`.\n",
        ])
    details.append("""## Evidence boundary

The defensible result is limited to the preregistered LLM rubric, this deliberately weak original seed and these ten holdout items. A positive result is not human psychometric validation, a strong human-authored baseline comparison or evidence about a downstream model.

[Zheng et al.](https://arxiv.org/html/2306.05685), Sections 3.3–3.4, document position bias and evaluate position swapping; this package uses one deterministic order per pair and does not claim to eliminate position bias. [Liu et al., G-Eval](https://arxiv.org/html/2303.16634), Section 4 and Figure 2, document possible preference for LLM-generated text. Longer and more polished adapted completions can therefore be an alternative explanation.

A broader claim requires a preregistered comparison with a strong concise human-authored baseline on fresh items and blinded expert human ratings. No such additional experiment is claimed here.

**Honest summary:** All four outputs were generated directly in English and evaluated separately. The table reports the frozen decision rule for every run without winner selection; it does not establish human-certified psychometric quality.
""")
    (ROOT / "RESULTS.md").write_text("\n".join(details))
    (DOCS / "README.md").write_text("# Direct English demo\n\nOpen `index.html` or the published GitHub Pages URL. The demo contains four direct English Adaptive Data runs, defaults to slot-1 and has no language toggle or hidden backend. **Image lab** adds 16 procedural Canvas renderers (L0–L6, including L4 v1–v5), six profile sliders, 20 editable ratings, 13 L6 visual-channel overrides, selectable quick actions, PNG atlas export and settings JSON export. The interactive browser implementation is not a byte-for-byte reproduction of the original Python research renders and makes no model calls.\n")


def write_demo(records):
    datasets = {str(record["slot"]): record["samples"] for record in records}
    table_rows = []
    for record in records:
        p = record["scores"]["primary"]
        s = record["scores"]["secondary"]
        slot = record["slot"]
        table_rows.append(f"<tr><td>slot-{slot}</td><td>{fmt(p['original_primary_mean'])}</td><td>{fmt(p['adapted_primary_mean'])}</td><td>{fmt(p['paired_primary_difference'])} [{fmt(p['paired_primary_ci95_by_item'][0])}; {fmt(p['paired_primary_ci95_by_item'][1])}]</td><td>{p['valid']}/100</td><td>{fmt(s['adapted_primary_mean'])} ({s['valid']}/50)</td><td>{decision(p['improvement_decision'])}</td></tr>")
    download_rows = "\n".join(f'<li><a href="data/slot-{record["slot"]}-adapted-en.csv">slot-{record["slot"]}: direct adapted English CSV</a> · <a href="data/slot-{record["slot"]}-scores.json">scores</a> · <a href="{REPO}/blob/main/data/en/direct-english-runs/slot-{record["slot"]}/run_manifest.json">run manifest</a></li>' for record in records)
    page = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Direct English Adaptive Data — four runs</title><style>
:root{font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#17202a;background:#f5f7fa;line-height:1.5}*{box-sizing:border-box}body{max-width:1180px;margin:auto;padding:24px}h1{margin-bottom:6px}.muted{color:#596674}.warning{background:#fff5d9;border:1px solid #e4c95b;padding:14px 18px;border-radius:10px}.card{background:#fff;border:1px solid #dbe2ea;border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 2px 8px #17202a08}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}.kpi{font-size:26px;font-weight:700}.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center}button,select,input{font:inherit;padding:8px 11px;border:1px solid #b7c3cf;border-radius:7px;background:#fff}button.active{background:#1769aa;color:#fff;border-color:#1769aa}button{cursor:pointer}.answer{white-space:pre-wrap;background:#f8fafc;border:1px solid #dbe2ea;border-radius:8px;padding:14px;min-height:120px}.badge{display:inline-block;padding:3px 8px;border-radius:12px;background:#e8f0f6;color:#285674;font-size:12px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:9px;border-bottom:1px solid #e1e6eb;white-space:nowrap}th{font-weight:600}a{color:#1769aa}.small{font-size:13px}.tablewrap{overflow-x:auto}.hidden{display:none!important}.tabbar{position:sticky;top:0;background:#f5f7fa;padding:10px 0;z-index:5;border-bottom:1px solid #dbe2ea;margin-bottom:12px}.lab-section-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.lab-slider{display:block;font-size:13px}.lab-slider-label{display:flex;justify-content:space-between;gap:8px}.lab-slider-value{color:#1769aa;font-variant-numeric:tabular-nums}.lab-slider input{width:100%}.lab-ratings{display:grid;grid-template-columns:repeat(auto-fit,minmax(68px,1fr));gap:6px}.lab-rating{display:flex;align-items:center;gap:4px}.lab-rating input{width:48px;padding:4px}.lab-rating-number{font-size:11px;color:#596674}.lab-overrides{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px 18px}.lab-override{display:grid;grid-template-columns:52px 1fr;align-items:end}.lab-auto{font-size:12px;white-space:nowrap}.lab-gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:16px}.lab-image-card{border:1px solid #dbe2ea;border-radius:10px;padding:12px;background:#fff;min-width:0}.lab-image-title{font-size:14px;margin:0 0 8px}.lab-canvas{display:block;width:100%;height:auto;background:#fff;border:1px solid #e1e6eb}.lab-download{display:inline-block;margin-top:8px;font-size:13px}.lab-command-row{display:flex;gap:8px;flex-wrap:wrap}.lab-command-row input,.lab-command-row select{flex:1;min-width:220px}.lab-note{font-size:13px;color:#596674}.lab-render-error{border-color:#a33}@media(max-width:760px){body{padding:14px}.lab-gallery{grid-template-columns:1fr}}
</style></head><body><h1>Direct English Adaptive Data — four runs</h1>
<p class="muted">English seed → Adaptive Data → English output, repeated on four technical run slots. No translated adapted text.</p>
<div class="warning"><strong>Not a diagnostic tool.</strong> One questionnaire item is limited evidence. The assistant should not infer personality, intelligence, character or clinical state.</div>
<div class="controls tabbar"><button id="tab-results" class="active" type="button">Results & examples</button><button id="tab-lab" type="button">Image lab</button></div>
<main id="results-view">
<div class="grid"><div class="card"><div class="kpi">500</div><div>original English pairs</div></div><div class="card"><div class="kpi">4</div><div>direct English runs</div></div><div class="card"><div class="kpi">100</div><div>holdout pairs per run</div></div><div class="card"><div class="kpi">slot-1</div><div>default fixed before results</div></div></div>
<div class="card"><h2>All four independent score manifests</h2><div class="tablewrap"><table><thead><tr><th>Run</th><th>Original / 5</th><th>Adapted / 5</th><th>Paired difference [95% CI]</th><th>Qwen valid</th><th>GLM adapted</th><th>Decision</th></tr></thead><tbody>__TABLE__</tbody></table></div><p class="small muted">Primary judge: Qwen, all 100 pairs per run. Secondary: GLM, first 50 pairs, five items from three domains. Cluster bootstrap uses ten items and 10,000 draws. Repeated runs are not independent datasets or human replications.</p></div>
<div class="card"><h2>Explore direct English examples</h2><div class="controls"><label>Run <select id="run"><option value="1">slot-1 (default)</option><option value="2">slot-2</option><option value="3">slot-3</option><option value="4">slot-4</option></select></label><input id="search" placeholder="Search item or answer" size="22"><select id="domain"><option value="">All domains</option></select><select id="rating"><option value="">All ratings</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select><button id="original" type="button">Original</button><button id="adapted" class="active" type="button">Adapted</button></div><div id="samples"></div></div>
<div class="card"><h2>Download and verify</h2><ul><li><a href="data/psychometric_seed_v1_en.csv">Original English dataset, 500 rows</a></li>__DOWNLOADS__<li><a href="data/direct-english-scores.json">All four aggregate score manifests</a></li><li><a href="__REPO__/blob/main/protocol/submission-protocol-v1.3.md">Direct English protocol v1.3</a></li><li><a href="__REPO__">Repository, methods, licences and limitations</a></li></ul></div>
</main>
<main id="lab-view" class="hidden">
<div class="card"><h2>Procedural image lab</h2><p>Adjust the numerical encoding and generate all 16 available renderers. These are deterministic synthetic pictures, not a personality diagnosis or a new model evaluation. The browser implementation reproduces the parameter families but can differ from the original Python output in rasterisation, random-number streams and fine detail.</p>
<div class="lab-command-row"><label>Quick action <select id="lab-action"><option value="" disabled selected>Choose an action…</option><optgroup label="Profile"><option value="high-e">Extraversion → high</option><option value="low-e">Extraversion → low</option><option value="high-a">Agreeableness → high</option><option value="low-a">Agreeableness → low</option><option value="high-es">Emotional stability → high</option><option value="low-es">Emotional stability → low</option><option value="high-o">Openness → high</option><option value="low-o">Openness → low</option><option value="high-extremity">Extreme answers → high</option><option value="low-extremity">Extreme answers → low</option><option value="high-acq">Agreement bias → high</option><option value="low-acq">Agreement bias → low</option></optgroup><optgroup label="Materials and shapes"><option value="more-gloss">More gloss</option><option value="matte">Matte / less gloss</option><option value="more-fur">More fur</option><option value="hairless">No fur</option><option value="more-objects">More objects</option><option value="fewer-objects">Fewer objects</option><option value="rounder">Rounder</option><option value="spiky">Spiky / angular</option><option value="more-points">More symmetry points</option><option value="fewer-points">Fewer symmetry points</option><option value="more-irregular">More irregularity</option><option value="less-irregular">Less irregularity</option></optgroup><optgroup label="Colour and scene"><option value="brighter">Brighter</option><option value="darker">Darker</option><option value="more-colour">More colour</option><option value="muted">Muted colour</option><option value="warmer">Warmer colour</option><option value="cooler">Cooler colour</option><option value="bigger">Bigger objects</option><option value="smaller">Smaller objects</option><option value="more-merging">More merging</option><option value="less-merging">Less merging</option><option value="light-background">Light background</option><option value="dark-background">Dark background</option></optgroup><optgroup label="Mapping and reset"><option value="congruent">Congruent mapping</option><option value="anti">Anti (sign reversal)</option><option value="average">Average / reset</option></optgroup></select></label><button id="lab-apply-action" type="button">Apply</button></div><p id="lab-command-status" class="lab-note">Choose an action from the list. Exact values can also be changed with the sliders below.</p>
<div class="controls"><label>Preset <select id="lab-preset"><option value="default">Default profile</option><option value="average">Average / auto visual channels</option><option value="outgoing">Outgoing and agreeable</option><option value="reserved">Reserved and stable</option><option value="spiky">Low A / low ES</option><option value="colourful">High E / high O</option><option value="custom">Custom</option></select></label><label>Method <select id="lab-method-filter"><option value="all">All 16 renderers</option></select></label></div></div>
<div class="card"><h3>Six profile parameters</h3><div id="lab-profile-controls" class="lab-section-grid"></div><div class="controls"><label>Seed <input id="lab-seed" type="number" min="0" step="1" value="0" size="6"></label><label>Nuisance <input id="lab-nuisance" type="range" min="0" max="1" step="0.05" value="0"><output id="lab-nuisance-value">0.00</output></label><label>Mapping <select id="lab-mapping"><option value="congruent">Congruent</option><option value="anti">Anti (sign reversal)</option></select></label></div></div>
<div class="card"><details><summary>Raw 20 responses for L1a</summary><p class="lab-note">These ratings are independent of the six sliders. Use “Derive six” to compute the six aggregate values from them.</p><label>History <select id="lab-history"><option value="EA">Extraversion + Agreeableness</option><option value="ESO">Emotional Stability + Openness</option></select></label> <button id="lab-derive" type="button">Derive six from raw ratings</button><div id="lab-ratings" class="lab-ratings"></div></details></div>
<div class="card"><details><summary>Advanced L6 visual channels (13)</summary><p class="lab-note">Auto applies the profile mapping. Untick Auto to override a channel. L4 variants below are diagnostic only and were not admitted to the registered research comparison.</p><div id="lab-overrides" class="lab-overrides"></div></details></div>
<div class="card"><div class="controls"><button id="lab-download-atlas" type="button">Download atlas PNG</button><button id="lab-download-settings" type="button">Download settings JSON</button></div><p id="lab-status" class="lab-note">Open Image lab to render all methods.</p><div id="lab-gallery" class="lab-gallery"></div></div>
</main>
<script src="image-lab-core.js?v=5"></script><script src="image-lab.js?v=5"></script>
<script>const datasets=__DATASETS__;let slot='1',mode='adapted',domain='',rating='',query='';const domainSelect=document.getElementById('domain');function text(s){return mode==='original'?s.original_completion_en:s.completion_en}function render(){const samples=datasets[slot];const root=document.getElementById('samples');root.innerHTML='';const domains=[...new Set(samples.map(s=>s.domain))];const previous=domain;domainSelect.innerHTML='<option value="">All domains</option>';domains.forEach(d=>{const option=document.createElement('option');option.value=d;option.textContent=d;domainSelect.appendChild(option)});domainSelect.value=previous;const filtered=samples.filter(s=>(!domain||s.domain===domain)&&(!rating||String(s.rating)===rating)&&(!query||JSON.stringify(s).toLowerCase().includes(query)));document.getElementById('original').classList.toggle('active',mode==='original');document.getElementById('adapted').classList.toggle('active',mode==='adapted');filtered.forEach(s=>{const card=document.createElement('section');card.className='card';card.innerHTML=`<span class="badge">${s.domain}</span> <span class="badge">rating ${s.rating}/5</span> <span class="badge">${s.task_type}</span><h3>${s.prompt_en}</h3><div class="answer">${text(s)}</div><p class="small muted">${s.example_id} · slot-${slot}</p>`;root.appendChild(card)});if(!filtered.length)root.innerHTML='<p class="muted">No examples match these filters.</p>'}document.getElementById('run').onchange=event=>{slot=event.target.value;render()};['original','adapted'].forEach(id=>document.getElementById(id).onclick=()=>{mode=id;render()});domainSelect.onchange=event=>{domain=event.target.value;render()};document.getElementById('rating').onchange=event=>{rating=event.target.value;render()};document.getElementById('search').oninput=event=>{query=event.target.value.toLowerCase();render()};render();</script></body></html>"""
    page = page.replace("__TABLE__", "\n".join(table_rows)).replace("__DOWNLOADS__", download_rows)
    page = page.replace("__DATASETS__", json.dumps(datasets, ensure_ascii=False).replace("</", "<\\/")).replace("__REPO__", REPO)
    (DOCS / "index.html").write_text(page)


def main():
    records = load_runs()
    summary = write_canonical(records)
    write_reports(records, summary)
    write_demo(records)
    print(json.dumps({"runs": len(records), "default_slot": 1, "passed_runs": summary["passed_runs"], "direct_english": True}, indent=1))


if __name__ == "__main__":
    main()
