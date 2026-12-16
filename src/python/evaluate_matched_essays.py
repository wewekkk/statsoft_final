"""Evaluate the frozen human/AI recipe on topic-matched unseen essays."""

from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from evaluate_authorship import classification_scores, make_models
from features import extract, length
from run import chunks, write_csv


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("works", type=Path)
    parser.add_argument("--features", type=Path,
                        default=Path("results/collated_stylometry/features_matrix.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/mvp_matched_essays"))
    args = parser.parse_args()
    with args.features.open(encoding="utf-8", newline="") as source:
        training = list(csv.DictReader(source))
    works = [json.loads(line) for line in args.works.read_text(encoding="utf-8").splitlines()]
    ids = [row["doc_id"] for row in works]
    if not ids or len(set(ids)) != len(ids) or set(ids) & {row["doc_id"] for row in training}:
        parser.error("Expected unique test work IDs disjoint from the training IDs.")
    pairs = Counter((row["pair_id"], row["source_type"]) for row in works)
    if any(pairs[pair, label] != 1 for pair in {row["pair_id"] for row in works}
           for label in ("human", "ai")) or len(pairs) != len(works):
        parser.error("Expected one human essay and one AI essay per pair.")

    keys = list(extract("例，文。")[1])
    samples, vectors = [], []
    for work in works:
        passages = list(chunks(work["text"]))
        if not passages:
            parser.error(f"No eligible passage for {work['doc_id']}.")
        index = len(passages) // 2
        passage = passages[index]
        vectors.append(list(extract(passage)[1].values()))
        samples.append({
            "pair_id": work["pair_id"], "doc_id": work["doc_id"], "title": work["title"],
            "label": work["label"], "actual": work["source_type"],
            "source_url": work.get("source_url", ""), "source_revision": work.get("source_revision", ""),
            "effective_characters": length(passage), "full_effective_characters": length(work["text"]),
            "selected_segment": index + 1, "eligible_segments": len(passages),
            "text_sha256": sha256(passage.encode()).hexdigest(),
        })

    model = make_models()["random_forest"].fit(
        [[float(row[key]) for key in keys] for row in training],
        [row["source_type"] for row in training],
    )
    predicted = model.predict(vectors)
    actual = [row["actual"] for row in samples]
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "sample_manifest.csv", samples)
    write_csv(args.out / "predictions.csv", [
        {"pair_id": row["pair_id"], "doc_id": row["doc_id"], "actual": row["actual"],
         "predicted": guess, **{f"score_{k}": p for k, p in zip(model.classes_, probs)}}
        for row, guess, probs in zip(samples, predicted, model.predict_proba(vectors))
    ])
    write_csv(args.out / "metrics.csv", [{
        "samples": len(samples),
        "human_correct": sum(a == p == "human" for a, p in zip(actual, predicted)),
        "ai_correct": sum(a == p == "ai" for a, p in zip(actual, predicted)),
        **classification_scores(actual, predicted, True),
    }])


if __name__ == "__main__":
    main()
