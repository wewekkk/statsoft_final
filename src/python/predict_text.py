"""Predict the source of a Chinese passage using the final essay corpus."""

import argparse
import csv
import json
from pathlib import Path
import sys

import numpy as np

from evaluate_authorship import make_models
from features import extract, length


def predict_source(training_rows, vector, target, model_name):
    model = make_models()[model_name]
    features, labels = zip(*((values, row[target]) for row, values in training_rows))
    model.fit(features, labels)
    probabilities = model.predict_proba([vector])[0]
    return {
        "model": model_name,
        "prediction": str(model.predict([vector])[0]),
        "probabilities": {str(label): float(value)
                          for label, value in zip(model.classes_, probabilities)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text_file", nargs="?", type=Path, help="UTF-8 passage; defaults to stdin")
    parser.add_argument("--features", type=Path,
                        default=Path("results/collated_stylometry/features_matrix.csv"))
    args = parser.parse_args()

    try:
        text = args.text_file.read_text(encoding="utf-8") if args.text_file else sys.stdin.read()
        with args.features.open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    characters = length(text)
    if not characters:
        parser.error("Enter a passage containing at least one letter or number.")
    sections, features, _ = extract(text)
    vector = list(features.values())
    try:
        training = [(row, [float(row[key]) for key in features]) for row in rows]
        by_source = {kind: [(row, values) for row, values in training
                            if row["source_type"] == kind] for kind in ("human", "ai")}
        valid = (all(len({row["label"] for row, _ in subset}) == 3
                     for subset in by_source.values())
                 and sum(map(len, by_source.values())) == len(training)
                 and np.isfinite([values for _, values in training]).all())
    except (KeyError, ValueError) as error:
        parser.error(f"Invalid training feature table: {error}")
    if not valid:
        parser.error("Expected finite features for three human authors and three AI models.")

    binary = predict_source(training, vector, "source_type", "random_forest")
    binary["scope_note"] = (
        "本研究的人類訓練語料以魯迅、朱自清、徐志摩的較早期散文為主。"
        "考量當代作品的授權與公開再利用，本次未納入當代作家作品。"
        "模型用於當代文章或其他文體時，表現可能不同，預測僅供參考。"
    )
    source = binary["prediction"]
    conditional = predict_source(by_source[source], vector, "label",
                                 "logistic" if source == "human" else "random_forest")
    if source == "human":
        authors = "、".join(conditional["probabilities"])
        conditional["scope_note"] = (
            f"作家模型的候選範圍為{authors}。"
            "解讀分數前，請先確認原文是否出自這三位作家之一。"
            "若作者未知或是其他人，最高分只代表模型在這三位候選中最偏向該作家。"
        )

    comparison = {
        key: {"input": features[key],
              **{f"{kind}_median": float(np.median([values[index] for _, values in subset]))
                 for kind, subset in by_source.items()}}
        for index, key in enumerate(features)
    }
    output = {
        "effective_characters": characters,
        "within_training_length_range": 300 <= characters <= 500,
        "human_or_ai": binary,
        "conditional_attribution": {"given_source": source, **conditional},
        "section_lengths": sections,
        "feature_comparison": comparison,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
