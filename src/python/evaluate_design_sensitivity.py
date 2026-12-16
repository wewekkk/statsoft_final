"""Check source-linked folds and a common one-central-passage-per-document policy."""

import csv
import json
from pathlib import Path

import numpy as np

from evaluate_authorship import classification_scores, make_models
from features import extract, length
from run import select_folds, write_csv


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def read_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def main():
    out = Path("results/design_sensitivity")
    out.mkdir(parents=True, exist_ok=True)
    rows = read_csv("results/collated_stylometry/features_matrix.csv")
    saved = read_csv("results/collated_human_ai/model_predictions.csv")
    fold_by_group = {r["group_id"]: r["fold"] for r in saved if r["model"] == "random_forest"}
    sources = read_jsonl("data/human_classic_90.jsonl")
    titles = {r["title"]: r["doc_id"] for r in sources}
    if len(titles) != len(sources):
        raise ValueError("Human titles must be unique for prompt matching.")
    prompts = json.loads(Path("data/prompts_human_ai_essays.json").read_text(encoding="utf-8"))
    links = []
    mapping = {}
    for prompt in prompts:
        title = prompt["human_reference"]
        doc_id = titles.get(title)
        if doc_id is None:
            continue
        ai_group, human_group = "prompt/" + prompt["prompt_id"], "work/" + doc_id
        mapping[ai_group] = human_group
        a, h = fold_by_group[ai_group], fold_by_group[human_group]
        links.append(dict(prompt_id=prompt["prompt_id"], human_doc_id=doc_id,
                          official_ai_fold=a, official_human_fold=h, crossed=a != h))
    write_csv(out / "links.csv", links)
    by_work = {}
    for row in rows:
        if row["source_type"] == "human":
            by_work.setdefault(row["doc_id"], []).append(row)
    central = {items[len(items) // 2]["sample_id"] for items in by_work.values()}
    central_rows = [r for r in rows if r["source_type"] == "ai" or r["sample_id"] in central]
    texts = {r["sample_id"]: r["text"] for r in read_jsonl("data/human_scan_collation_verified.jsonl")}
    for source in ("chatgpt", "claude", "gemini"):
        texts.update({r["sample_id"]: r["text"] for r in
                      read_jsonl(f"data/ai_{source}_essays_samples.jsonl")})
    lengths, predictions, summaries = [], [], []
    keys = list(extract("例，文。")[1])
    for name, subset in (("linked_full", rows), ("linked_central", central_rows)):
        y = np.array([r["source_type"] for r in subset])
        groups = np.array([mapping.get(r["group_id"], r["group_id"]) for r in subset])
        x = np.array([[float(r[key]) for key in keys] for r in subset])
        guesses = np.empty_like(y)
        splits = select_folds(x, y, groups, 5, set(y))
        if not splits or len(splits) != 5:
            raise RuntimeError("Five usable folds were not found.")
        for fold, (train, test) in enumerate(splits, start=1):
            if set(groups[train]) & set(groups[test]):
                raise RuntimeError("A linked group crossed the fold boundary.")
            guesses[test] = make_models()["random_forest"].fit(x[train], y[train]).predict(x[test])
            for i in test:
                predictions.append(dict(experiment=name, fold=fold, sample_id=subset[i]["sample_id"],
                                        linked_group=groups[i], actual=y[i], predicted=guesses[i]))
        summaries.append(dict(experiment=name, samples=len(y), groups=len(set(groups)),
                              correct=int(sum(y == guesses)), **classification_scores(y, guesses, True),
                              balanced_accuracy=float(np.mean([np.mean(guesses[y == k] == k) for k in set(y)]))))
        for kind in ("human", "ai"):
            values = [length(texts[r["sample_id"]]) for r in subset if r["source_type"] == kind]
            lengths.append(dict(experiment=name, label=kind, n=len(values), minimum=min(values),
                                q1=np.percentile(values, 25), median=np.median(values),
                                q3=np.percentile(values, 75), maximum=max(values)))
    write_csv(out / "metrics.csv", summaries)
    write_csv(out / "predictions.csv", predictions)
    write_csv(out / "lengths.csv", lengths)


if __name__ == "__main__":
    main()
