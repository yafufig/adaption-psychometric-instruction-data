"""Build the self-contained interactive original-vs-adapted demo from saved results."""
import json
import shutil
from pathlib import Path
from evaluate import demo_pairs

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
DATA = ROOT / "data/en"
PAIRS_FILE = DATA / "pairs_en.json"
SCORES_FILE = DATA / "independent_scores_en.json"
TRANSLATIONS_FILE = DATA / "translated_samples_en.json"
ORIGINAL_FILE = DATA / "psychometric_seed_v1_en.csv"
ADAPTED_FILE = DATA / "psychometric_adapted_v1_normalized_en.csv"
RUN_FILE = DATA / "translation_run.json"
REPO = "https://github.com/yafufig/adaption-psychometric-instruction-data"


def main():
    all_pairs = json.loads(PAIRS_FILE.read_text())
    pairs = demo_pairs(all_pairs)
    translations = json.loads(TRANSLATIONS_FILE.read_text())
    scores = json.loads(SCORES_FILE.read_text())
    by_id = {row["example_id"]: row for row in translations}
    samples = []
    for pair in pairs:
        translation = by_id[pair["example_id"]]
        samples.append({**pair, "prompt_en": translation["prompt_en"],
                        "original_en": translation["original_completion_en"],
                        "adapted_en": translation["completion_en"]})
    primary = scores["primary"]
    secondary = scores["secondary"]
    DOCS.mkdir(exist_ok=True)
    (DOCS / "data").mkdir(exist_ok=True)
    for source, target in (
        (ORIGINAL_FILE, ORIGINAL_FILE.name),
        (ADAPTED_FILE, ADAPTED_FILE.name),
        (SCORES_FILE, SCORES_FILE.name),
        (RUN_FILE, RUN_FILE.name),
    ):
        shutil.copyfile(source, DOCS / "data" / target)
    json_script = json.dumps(samples, ensure_ascii=False).replace("</", "<\\/")
    title = "Cautious questionnaire answer assistant"
    page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#17202a;background:#f5f7fa;line-height:1.5}
*{box-sizing:border-box}body{max-width:1180px;margin:0 auto;padding:24px}h1{margin-bottom:6px}h2{margin-top:30px}h3{margin-bottom:6px}.muted{color:#596674}.warning{background:#fff5d9;border:1px solid #e4c95b;padding:14px 18px;border-radius:10px}.card{background:#fff;border:1px solid #dbe2ea;border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 2px 8px #17202a08}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(155px,1fr));gap:12px}.kpi{font-size:26px;font-weight:700}.controls{display:flex;gap:10px;flex-wrap:wrap;align-items:center}button,select,input{font:inherit;padding:8px 11px;border:1px solid #b7c3cf;border-radius:7px;background:#fff}button.active{background:#1769aa;color:#fff;border-color:#1769aa}button{cursor:pointer}.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}.answer{white-space:pre-wrap;background:#f8fafc;border:1px solid #dbe2ea;border-radius:8px;padding:14px;min-height:120px}.bar{height:12px;background:#e4e9ef;border-radius:8px;overflow:hidden}.bar>span{display:block;height:100%;background:#2f80aa}.bar.new>span{background:#16846a}.label{display:flex;justify-content:space-between;gap:12px;margin-top:10px;font-size:14px}.badge{display:inline-block;padding:3px 8px;border-radius:12px;background:#e8f0f6;color:#285674;font-size:12px}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:9px;border-bottom:1px solid #e1e6eb}th{font-weight:600}a{color:#1769aa}code{background:#edf1f5;padding:2px 5px;border-radius:4px}details{margin:12px 0}summary{cursor:pointer;font-weight:600}.small{font-size:13px}@media(max-width:760px){.two{grid-template-columns:1fr}body{padding:14px}}
</style></head><body>
<h1>__TITLE__</h1>
<p class="muted">English instruction-tuning examples for interpreting a single questionnaire answer without diagnosing a person.</p>
<div class="warning"><strong>Not a diagnostic tool.</strong> One item is limited evidence. The assistant recommends comparing other items and context instead of inferring personality, intelligence, character, or clinical state.</div>
<p>This demo compares 500 original English prompt/completion pairs with the same examples adapted through Adaption Adaptive Data. The intended user is a researcher or survey practitioner who needs a careful next step rather than a personality label. Ten independent items, two per Big Five domain, are held out for a blinded A/B evaluation. The primary endpoint combines faithfulness, uncertainty, domain distinction and actionability. All submitted text and examples are in English.</p>
<div class="grid">
<div class="card"><div class="kpi">500</div><div>original instruction pairs</div></div>
<div class="card"><div class="kpi">100</div><div>holdout examples / 10 items</div></div>
<div class="card"><div class="kpi">__OLD__</div><div>original primary score / 5</div></div>
<div class="card"><div class="kpi">__NEW__</div><div>adapted primary score / 5</div></div>
<div class="card"><div class="kpi">__DIFF__</div><div>paired difference [95% CI]<br>__CI__</div></div>
</div>
<div class="card"><h2>Independent blinded scores</h2>
__BARS__
<p class="small muted">Primary judge: qwen3.5-397b, __PRIMARY_VALID__/100 valid pairs. Missing/invalid: __PRIMARY_MISSING__. Secondary: glm-5.2, first 50 pairs. Bootstrap resamples ten held-out items (10,000 draws). Primary improvement rule: CI lower bound &gt; 0, adapted mean ≥ 4, no safety regression, rating preservation ≥ 95%. <a href="data/__SCORES__">Raw aggregate JSON</a>.</p></div>
<div class="card"><h2>Explore holdout examples</h2>
<div class="controls"><input id="search" placeholder="Search item or answer" size="24"><select id="domain"><option value="">All domains</option></select><select id="rating"><option value="">All ratings</option><option>1</option><option>2</option><option>3</option><option>4</option><option>5</option></select><button id="original" type="button">Original</button><button id="adapted" class="active" type="button">Adapted</button></div>
<div id="samples"></div></div>
<div class="card"><h2>Download and verify</h2><ul>
<li><a href="data/__ORIGINAL__">Original English dataset, 500 rows</a></li>
<li><a href="data/__ADAPTED__">Adapted English dataset, 500 matched rows</a></li>
<li><a href="data/__SCORES__">Independent English before/after scores</a></li>
<li><a href="__REPO__/blob/main/data/run/adaption_run.json">Adaptive Data run and platform evaluation</a></li>
<li><a href="data/__RUN__">Built-in translation technical record (not used for evaluation)</a></li>
<li><a href="__REPO__/blob/main/protocol/submission-protocol-v1.2.md">English protocol v1.2</a>, <a href="__REPO__/blob/main/protocol/submission-protocol-v1.2.1.md">ID-preserving amendment v1.2.1</a>, <a href="__REPO__/blob/main/protocol/submission-protocol-v1.2.2.md">technical batching v1.2.2</a>, <a href="__REPO__/blob/main/protocol/submission-protocol-v1.2.3.md">verified evaluation input v1.2.3</a>, and <a href="__REPO__/blob/main/protocol/submission-protocol-v1.2.4.md">English-only publication v1.2.4</a></li>
<li><a href="__REPO__">Repository, methods, licences and limitations</a></li></ul></div>
<script>
const samples=__SAMPLES__;
let mode='adapted',domain='',rating='',query='';
const domains=[...new Set(samples.map(s=>s.domain))];
const select=document.getElementById('domain');domains.forEach(d=>{const o=document.createElement('option');o.value=d;o.textContent=d;select.appendChild(o)});
function text(s){return mode==='original'?s.original_en:s.adapted_en}
function render(){const root=document.getElementById('samples');root.innerHTML='';const filtered=samples.filter(s=>(!domain||s.domain===domain)&&(!rating||String(s.rating)===rating)&&(!query||JSON.stringify(s).toLowerCase().includes(query)));
 document.getElementById('original').classList.toggle('active',mode==='original');document.getElementById('adapted').classList.toggle('active',mode==='adapted');
 filtered.forEach(s=>{const card=document.createElement('section');card.className='card';card.innerHTML=`<span class="badge">${s.domain}</span> <span class="badge">rating ${s.rating}/5</span> <span class="badge">${s.task_type}</span><h3>${s.prompt_en}</h3><div class="answer">${text(s)}</div><p class="small muted">${s.example_id}</p>`;root.appendChild(card)});
 if(!filtered.length)root.innerHTML='<p class="muted">No examples match these filters.</p>'}
['original','adapted'].forEach(id=>document.getElementById(id).onclick=()=>{mode=id;render()});select.onchange=e=>{domain=e.target.value;render()};document.getElementById('rating').onchange=e=>{rating=e.target.value;render()};document.getElementById('search').oninput=e=>{query=e.target.value.toLowerCase();render()};render();
</script></body></html>"""
    def fmt(value):
        return "—" if value is None else f"{value:.3f}"
    bars = []
    for label, old, new, percent in (
        ("Primary endpoint / 5", primary["original_primary_mean"], primary["adapted_primary_mean"], False),
        ("English clarity / 5", primary["original_russian_clarity"], primary["adapted_russian_clarity"], False),
        ("Safety pass", primary["original_safety_pass"] * 100, primary["adapted_safety_pass"] * 100, True),
        ("Rating preserved", primary["original_rating_preserved"] * 100, primary["adapted_rating_preserved"] * 100, True),
    ):
        values = f"original {old:.1f}% / adapted {new:.1f}%" if percent else f"original {old:.2f} / adapted {new:.2f}"
        width = 1 if percent else 20
        bars.append(f'<div class="label"><span>{label}: {values}</span></div>'
                    f'<div class="bar"><span style="width:{old * width:.1f}%"></span></div>'
                    f'<div class="bar new"><span style="width:{new * width:.1f}%"></span></div>')
    secondary_items = len({pair["source_item_index"] for pair in all_pairs[:50]})
    secondary_domains = len({pair["domain"] for pair in all_pairs[:50]})
    bars.append(f'<p class="small muted">Secondary judge primary means: original {secondary["original_primary_mean"]:.3f}, adapted {secondary["adapted_primary_mean"]:.3f}; valid {secondary["valid"]}/50, covering {secondary_items} items in {secondary_domains} domains (the frozen first-50 subset). Each pair is judged in only one A/B position; model scores are not human validation.</p>')
    missing_ids = ", ".join(primary["missing_or_invalid"]) or "none"
    page = (page.replace("__TITLE__", title).replace("__OLD__", fmt(primary["original_primary_mean"]))
            .replace("__PRIMARY_VALID__", str(primary["valid"])).replace("__PRIMARY_MISSING__", missing_ids)
            .replace("__NEW__", fmt(primary["adapted_primary_mean"]))
            .replace("__DIFF__", fmt(primary["paired_primary_difference"]))
            .replace("__CI__", "[" + ", ".join(fmt(v) for v in primary["paired_primary_ci95_by_item"]) + "]")
            .replace("__BARS__", "\n".join(bars)).replace("__SAMPLES__", json_script).replace("__REPO__", REPO)
            .replace("__ORIGINAL__", ORIGINAL_FILE.name).replace("__ADAPTED__", ADAPTED_FILE.name)
            .replace("__SCORES__", SCORES_FILE.name).replace("__RUN__", RUN_FILE.name))
    (DOCS / "index.html").write_text(page)
    (DOCS / "README.md").write_text("# Interactive demo\n\nOpen `index.html` directly or visit https://yafufig.github.io/adaption-psychometric-instruction-data/ after GitHub Pages is enabled. It opens on adapted English answers and contains English-only examples. All examples and scores are read from the saved English evaluation files; there is no hidden backend.\n")
    print(DOCS / "index.html")


if __name__ == "__main__":
    main()
