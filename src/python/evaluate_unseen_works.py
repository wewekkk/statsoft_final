"""Evaluate the MVP human/AI classifier on locally collected, unseen works."""

import argparse
import csv
import json
from pathlib import Path

from evaluate_authorship import make_models
from features import extract, length
from run import chunks, write_csv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("works", type=Path)
    parser.add_argument("--features", type=Path,
                        default=Path("results/collated_stylometry/features_matrix.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/mvp_unseen_works"))
    parser.add_argument("--one-per-work", action="store_true",
                        help="Use the middle eligible passage of each work.")
    args = parser.parse_args()

    keys = list(extract("例，文。")[1])
    with args.features.open(encoding="utf-8", newline="") as source:
        training = list(csv.DictReader(source))
    training_works = {row["doc_id"] for row in training if row["source_type"] == "human"}
    model = make_models()["random_forest"].fit(
        [[float(row[key]) for key in keys] for row in training],
        [row["source_type"] for row in training],
    )

    samples = []
    for line in args.works.read_text(encoding="utf-8").splitlines():
        work = json.loads(line)
        if work["source_type"] != "human":
            continue
        if work["doc_id"] in training_works:
            continue
        passages = list(enumerate(chunks(work["text"]), 1))
        if args.one_per_work and passages:
            passages = [passages[len(passages) // 2]]
        for index, passage in passages:
            samples.append(dict(
                sample_id=f"{work['doc_id']}#unseen-{index}", doc_id=work["doc_id"],
                author=work["label"], title=work["title"], source_url=work["source_url"],
                effective_characters=length(passage), actual="human", text=passage,
            ))
    if not samples:
        parser.error("No eligible passages from unseen works.")
    assert len({row["sample_id"] for row in samples}) == len(samples)
    vectors = [list(extract(row["text"])[1].values()) for row in samples]
    predictions = model.predict(vectors)
    scores = model.predict_proba(vectors)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "samples.jsonl").open("w", encoding="utf-8") as output:
        for row in samples:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
    write_csv(args.out / "predictions.csv", [
        dict(sample_id=row["sample_id"], doc_id=row["doc_id"], actual=row["actual"],
             predicted=prediction, **{f"prob_{label}": score
             for label, score in zip(model.classes_, probabilities)})
        for row, prediction, probabilities in zip(samples, predictions, scores)
    ])


if __name__ == "__main__":
    main()
