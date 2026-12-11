"""Test the final essay-trained human/AI classifier on HC3-Chinese answers."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, roc_auc_score

from evaluate_authorship import classification_scores, make_models
from features import extract, length
from run import chunks, write_csv


def middle_passage(answers):
    for answer_index, answer in enumerate(answers, 1):
        passages = list(chunks(answer))
        if passages:
            middle = len(passages) // 2
            return answer_index, middle + 1, passages[middle]
    return None


def paired_passages(input_path):
    seen = set()
    with input_path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            if not line.strip():
                continue
            record = json.loads(line)
            question = " ".join(record["question"].split())
            if question in seen:
                continue
            human = middle_passage(record["human_answers"])
            ai = middle_passage(record["chatgpt_answers"])
            if human is None or ai is None:
                continue
            seen.add(question)
            for label, (answer_index, segment_index, passage) in (("human", human), ("ai", ai)):
                yield (line_number, label, answer_index, segment_index, passage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hc3_jsonl", type=Path)
    parser.add_argument("--features", type=Path,
                        default=Path("results/collated_stylometry/features_matrix.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/collated_external_hc3"))
    args = parser.parse_args()

    keys = list(extract("例，文。")[1])
    with args.features.open(encoding="utf-8", newline="") as source:
        training_rows = list(csv.DictReader(source))
    train_x = [[float(row[key]) for key in keys] for row in training_rows]
    train_y = [row["source_type"] for row in training_rows]
    labels = ["human", "ai"]
    if set(train_y) != set(labels) or not np.isfinite(train_x).all():
        parser.error("Expected finite essay features with human and ai labels.")

    passages = list(paired_passages(args.hc3_jsonl))
    if not passages:
        parser.error("No HC3 questions contain usable passages from both sources.")
    test_features = [extract(passage)[1] for _, _, _, _, passage in passages]
    test_x = [[features[key] for key in keys] for features in test_features]
    actual = [label for _, label, _, _, _ in passages]

    model = make_models()["random_forest"].fit(train_x, train_y)
    predicted = model.predict(test_x)
    proba = model.predict_proba(test_x)
    if not np.isfinite(proba).all() or not np.allclose(proba.sum(axis=1), 1):
        raise ValueError("Invalid HC3 prediction probabilities.")
    ai_probability = proba[:, list(model.classes_).index("ai")]
    matrix = confusion_matrix(actual, predicted, labels=labels)
    metrics = dict(model="random_forest", training_segments=len(train_y),
                   questions=len(passages) // 2, test_segments=len(passages),
                   **classification_scores(actual, predicted, binary=True),
                   roc_auc=roc_auc_score(np.array(actual) == "ai", ai_probability))
    predictions = [
        dict(source_line=line, answer_index=answer_index, segment_index=segment_index,
             effective_characters=length(passage), actual=label, predicted=guess,
             **{f"prob_{kind}": value for kind, value in zip(model.classes_, probabilities)})
        for (line, label, answer_index, segment_index, passage), guess, probabilities
        in zip(passages, predicted, proba)
    ]
    counts = [dict(actual=label, predicted=guess, count=int(matrix[i, j]))
              for i, label in enumerate(labels) for j, guess in enumerate(labels)]
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "metrics.csv", [metrics])
    write_csv(args.out / "confusion_matrix.csv", counts)
    write_csv(args.out / "model_predictions.csv", predictions)


if __name__ == "__main__":
    main()
