"""Evaluate the Chinese MVP on human-authored English sentences from Kaggle."""

import argparse
import csv
from io import BytesIO, TextIOWrapper
from pathlib import Path
import random
from statistics import median
from zipfile import ZipFile

from evaluate_authorship import make_models
from features import english_word_count, extract
from run import SEED, write_csv

AUTHORS = ("EAP", "HPL", "MWS")
PER_AUTHOR = 100


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("competition_zip", type=Path)
    parser.add_argument("--features", type=Path,
                        default=Path("results/collated_stylometry/features_matrix.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/mvp_external_spooky"))
    args = parser.parse_args()

    with ZipFile(args.competition_zip) as archive:
        train_zip = archive.read("train.zip")
    with ZipFile(BytesIO(train_zip)) as archive:
        with TextIOWrapper(archive.open("train.csv"), encoding="utf-8", newline="") as source:
            candidates = list(csv.DictReader(source))
    if len({row["id"] for row in candidates}) != len(candidates):
        parser.error("Expected unique sentence IDs.")
    if {row["author"] for row in candidates} != set(AUTHORS):
        parser.error("Expected labeled sentences for EAP, HPL and MWS.")

    rng = random.Random(SEED)
    samples = []
    for author in AUTHORS:
        pool = sorted((row for row in candidates if row["author"] == author),
                      key=lambda row: row["id"])
        samples.extend(rng.sample(pool, PER_AUTHOR))

    keys = list(extract("例，文。")[1])
    with args.features.open(encoding="utf-8", newline="") as source:
        training = list(csv.DictReader(source))
    model = make_models()["random_forest"].fit(
        [[float(row[key]) for key in keys] for row in training],
        [row["source_type"] for row in training],
    )
    vectors = [list(extract(row["text"], english=True)[1].values()) for row in samples]
    predictions = []
    for row, guess, scores in zip(samples, model.predict(vectors), model.predict_proba(vectors)):
        words = english_word_count(row["text"])
        predictions.append(dict(
            sample_id=row["id"], author=row["author"], word_count=words,
            actual="human", predicted=guess,
            **{f"prob_{label}": score for label, score in zip(model.classes_, scores)},
        ))

    subsets = {"all": predictions}
    subsets.update({author: [row for row in predictions if row["author"] == author]
                    for author in AUTHORS})
    metrics = []
    for subset, rows in subsets.items():
        false_positives = sum(row["predicted"] == "ai" for row in rows)
        word_counts = [row["word_count"] for row in rows]
        metrics.append(dict(subset=subset, samples=len(rows), min_words=min(word_counts),
                            median_words=median(word_counts), max_words=max(word_counts),
                            predicted_human=len(rows)-false_positives,
                            predicted_ai=false_positives,
                            human_recall=(len(rows)-false_positives)/len(rows) if rows else None,
                            false_positive_rate=false_positives/len(rows) if rows else None))
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "predictions.csv", predictions)
    write_csv(args.out / "metrics.csv", metrics)


if __name__ == "__main__":
    main()
