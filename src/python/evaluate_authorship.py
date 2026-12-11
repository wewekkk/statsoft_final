"""Evaluate text-source classifiers on held-out works and prompts."""

import argparse
import csv
from pathlib import Path

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, precision_score, recall_score,
    roc_auc_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from features import extract
from run import SEED, select_folds, write_csv


def make_models():
    return {
        # The intercept-only logistic maximum likelihood estimate is the
        # empirical class prior. DummyClassifier computes it without a solver.
        "intercept_only": DummyClassifier(strategy="prior"),
        "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "random_forest": RandomForestClassifier(n_estimators=300, random_state=SEED),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature_matrix", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--task", choices=("authors", "llm", "human-ai"), default="authors")
    parser.add_argument("--compare-baselines", action="store_true",
                        help="Also evaluate average sentence length and a no-intercept model.")
    args = parser.parse_args()
    source_type = {"authors": "human", "llm": "ai"}.get(args.task)
    with args.feature_matrix.open(encoding="utf-8", newline="") as source:
        rows = [row for row in csv.DictReader(source)
                if source_type is None or row["source_type"] == source_type]
    keys = list(extract("例，文。")[1])
    X = np.array([[float(row[key]) for key in keys] for row in rows])
    binary = args.task == "human-ai"
    target = "source_type" if binary else "label"
    y = np.array([row[target] for row in rows])
    authorship = args.task == "authors"
    group_column = "doc_id" if authorship else "group_id"
    group_count_key = "works" if authorship else "groups"
    groups = np.array([row[group_column] for row in rows])
    labels = sorted(set(y))
    valid_labels = labels == ["ai", "human"] if binary else len(labels) == 3
    if not valid_labels or not np.isfinite(X).all():
        parser.error("Expected the task's labels and finite feature values.")
    splits = select_folds(X, y, groups, 5, set(labels))
    if splits is None or len(splits) != 5:
        parser.error("Could not find five group-level folds containing every label.")
    if sorted(np.concatenate([test for _, test in splits])) != list(range(len(rows))):
        raise ValueError("Each sample must be held out exactly once.")

    models = make_models()
    if args.compare_baselines:
        models["mean_sentence_length"] = make_pipeline(
            ColumnTransformer([("length", "passthrough", [keys.index("mean_sentence_length")])]),
            StandardScaler(),
            LogisticRegression(max_iter=1000),
        )
        models["logistic_no_intercept"] = make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, fit_intercept=False)
        )
    scores, fold_scores, predictions, confusion = [], [], [], []
    auc_key = "roc_auc" if binary else "macro_roc_auc_ovr"
    for name, model in models.items():
        predicted = np.empty_like(y)
        aucs = []
        for fold, (train, test) in enumerate(splits, 1):
            if set(groups[train]) & set(groups[test]):
                raise ValueError(f"Group overlap in fold {fold}.")
            model.fit(X[train], y[train])
            predicted[test] = model.predict(X[test])
            probability = model.predict_proba(X[test])
            if (list(model.classes_) != labels or not np.isfinite(probability).all()
                    or not np.allclose(probability.sum(axis=1), 1)):
                raise ValueError(f"Invalid probabilities from {name} in fold {fold}.")
            if binary:
                auc = roc_auc_score(y[test] == "ai", probability[:, labels.index("ai")])
            else:
                auc = roc_auc_score(y[test], probability, labels=labels, multi_class="ovr",
                                    average="macro")
            aucs.append(auc)
            fold_scores.append(dict(model=name, fold=fold, test_samples=len(test),
                                    **{f"test_{group_count_key}": len(set(groups[test]))},
                                    **classification_scores(y[test], predicted[test], binary),
                                    **{auc_key: auc}))
            for index, probs in zip(test, probability):
                group_info = {} if authorship else {"group_id": groups[index]}
                predictions.append(dict(model=name, fold=fold, sample_id=rows[index]["sample_id"],
                                        doc_id=rows[index]["doc_id"], **group_info, actual=y[index],
                                        predicted=predicted[index],
                                        **{f"prob_{label}": p for label, p in zip(labels, probs)}))
        scores.append(dict(model=name, samples=len(y), **{group_count_key: len(set(groups))}, folds=len(splits),
                           **classification_scores(y, predicted, binary),
                           **{f"mean_fold_{auc_key}": float(np.mean(aucs))}))
        matrix = confusion_matrix(y, predicted, labels=labels)
        confusion.extend(dict(model=name, actual=actual, predicted=guess, count=matrix[r, c])
                         for r, actual in enumerate(labels) for c, guess in enumerate(labels))

    args.out.mkdir(parents=True, exist_ok=True)
    for filename, records in (
        ("metrics.csv", scores), ("fold_metrics.csv", fold_scores),
        ("model_predictions.csv", predictions), ("confusion_matrix.csv", confusion),
    ):
        write_csv(args.out / filename, records)


def classification_scores(actual, predicted, binary):
    if binary:
        return dict(
            accuracy=accuracy_score(actual, predicted),
            f1=f1_score(actual, predicted, pos_label="ai", zero_division=0),
            recall=recall_score(actual, predicted, pos_label="ai", zero_division=0),
            precision=precision_score(actual, predicted, pos_label="ai", zero_division=0),
        )
    return dict(
        accuracy=accuracy_score(actual, predicted),
        macro_f1=f1_score(actual, predicted, average="macro", zero_division=0),
        macro_recall=recall_score(actual, predicted, average="macro", zero_division=0),
        macro_precision=precision_score(actual, predicted, average="macro", zero_division=0),
    )


if __name__ == "__main__":
    main()
