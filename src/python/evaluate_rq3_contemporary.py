"""Measure human recall on the existing contemporary-text feature matrix."""

from collections import defaultdict
from pathlib import Path

import numpy as np

from evaluate_authorship import make_models
from evaluate_rq2_passages import read_csv
from features import extract
from run import write_csv


def main():
    train = read_csv(Path("results/rq3_internal/central/features_matrix.csv"))
    sample = read_csv(Path("results/human_contemporary_pilot/features_matrix.csv"))
    if (len(train) != 180 or {row["source_type"] for row in train} != {"ai", "human"}
            or len(sample) != 90 or {row["source_type"] for row in sample} != {"human"}
            or {row["doc_id"] for row in train} & {row["doc_id"] for row in sample}):
        raise ValueError("Expected the existing development and human-only contemporary corpora.")
    keys = list(extract("例，文。")[1])
    training = np.array([[float(row[key]) for key in keys] for row in train])
    testing = np.array([[float(row[key]) for key in keys] for row in sample])
    if not np.isfinite(training).all() or not np.isfinite(testing).all():
        raise ValueError("Expected finite features.")
    forest = make_models()["random_forest"].fit(training, [row["source_type"] for row in train])
    predictions = forest.predict(testing)
    scores = forest.predict_proba(testing)
    if not np.isfinite(scores).all() or not np.allclose(scores.sum(axis=1), 1):
        raise ValueError("Invalid prediction probabilities.")
    rows = [
        dict(sample_id=row["sample_id"], doc_id=row["doc_id"], author=row["label"],
             source_url=row["source_url"], actual="human", predicted=guess,
             prob_ai=probability[list(forest.classes_).index("ai")])
        for row, guess, probability in zip(sample, predictions, scores)
    ]
    groups = defaultdict(list)
    for row in rows:
        groups["all"].append(row)
        groups[row["author"]].append(row)
    summary = []
    for name, group in groups.items():
        works = defaultdict(list)
        for row in group:
            works[row["doc_id"]].append(row["predicted"] == "human")
        human_correct = sum(row["predicted"] == "human" for row in group)
        summary.append(dict(group=name, works=len(works), segments=len(group),
                            predicted_human=human_correct, predicted_ai=len(group) - human_correct,
                            segment_human_recall=human_correct / len(group),
                            work_weighted_human_recall=np.mean([np.mean(hits) for hits in works.values()])))
    output = Path("results/rq3_external_contemporary")
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "metrics.csv", summary)
    write_csv(output / "model_predictions.csv", rows)


if __name__ == "__main__":
    main()
