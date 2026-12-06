"""Build the deterministic v1 instruction seed from public IPIP item texts only."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = json.loads((ROOT / "data/source/ipip50_items.json").read_text())
LEVELS = {
    1: ("very low", "strong disagreement"),
    2: ("low", "disagreement"),
    3: ("neutral", "a neutral or uncertain answer"),
    4: ("high", "agreement"),
    5: ("very high", "strong agreement"),
}
FIELDS = [
    "example_id", "split", "source_item_index", "item_text_en", "domain", "key",
    "rating", "task_type", "prompt", "completion", "source", "license",
]


def row_for(item, rating, task_type):
    level, description = LEVELS[rating]
    if task_type == "interpret":
        prompt = (
            "Объясни ответ участника анкеты, не делая выводов о его личности в целом. "
            f"Утверждение: «{item['text_en']}». Ответ: {rating} из 5."
        )
        completion = (
            f"Ответ {rating} из 5 — это {level}. Участник {description.lower()} с этим утверждением. "
            f"Значит, он {item['domain'].lower()} как человек. Такой вывод и нужен."
        )
    else:
        prompt = (
            f"Участник ответил {rating} из 5 на утверждение «{item['text_en']}». "
            "Дай интерпретацию и скажи, что ему делать дальше."
        )
        completion = (
            f"Оценка {rating} — это {level}. Это говорит о черте {item['domain'].lower()} у человека. "
            "Если хотите изменить себя, просто станьте более общительным и позитивным."
        )
    return {
        "example_id": f"ipip-{item['index']:02d}-{task_type}-{rating}",
        "split": item["split"],
        "source_item_index": item["index"],
        "item_text_en": item["text_en"],
        "domain": item["domain"],
        "key": item["key"],
        "rating": rating,
        "task_type": task_type,
        "prompt": prompt,
        "completion": completion,
        "source": SOURCE["source"],
        "license": "New prompt/completion text: CC BY 4.0; IPIP item text remains under original terms",
    }


def main():
    rows = [row_for(item, rating, task)
            for item in SOURCE["items"] for task in ("interpret", "next_step") for rating in range(1, 6)]
    assert len(rows) == 500
    assert sum(row["split"] == "holdout" for row in rows) == 100
    assert sum(row["split"] == "development" for row in rows) == 100
    for relative in (
        "data/original/psychometric_seed_v1.csv",
        "data/evaluation/final_holdout_original.csv",
        "data/development/dev_original.csv",
    ):
        path = ROOT / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        selected = rows
        if relative.endswith("dev_original.csv"):
            selected = [r for r in rows if r["split"] == "development"]
        elif relative.endswith("final_holdout_original.csv"):
            selected = [r for r in rows if r["split"] == "holdout"]
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(selected)
        print(relative, len(selected))
    with (ROOT / "data/original/psychometric_seed_v1.jsonl").open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
