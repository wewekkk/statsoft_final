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
    parser.add_argument("--author-count", type=int, default=3)
    parser.add_argument("--sentence-length-baseline", action="store_true")
    parser.add_argument("--save-coefficients", action="store_true")
    parser.add_argument("--fold-map", type=Path, help="CSV with one group_id,fold row per group.")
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
    valid_labels = labels == ["ai", "human"] if binary else len(labels) == (args.author_count if authorship else 3)
    if not valid_labels or not np.isfinite(X).all():
        parser.error("Expected the task's labels and finite feature values.")
    if args.fold_map:
        with args.fold_map.open(encoding="utf-8", newline="") as source:
            assignments = list(csv.DictReader(source))
        group_folds = {row["group_id"]: int(row["fold"]) for row in assignments}
        if (len(group_folds) != len(assignments) or set(group_folds) != set(groups)
                or set(group_folds.values()) != set(range(1, 6))):
            parser.error("Fold map must cover all groups exactly once across folds 1–5.")
        assigned = np.array([group_folds[group] for group in groups])
        splits = [(np.flatnonzero(assigned != fold), np.flatnonzero(assigned == fold))
                  for fold in range(1, 6)]
        if any(set(y[train]) != set(labels) or set(y[test]) != set(labels) for train, test in splits):
            parser.error("Each supplied fold must contain all labels in training and testing.")
    else:
        splits = select_folds(X, y, groups, 5, set(labels))
    if splits is None or len(splits) != 5:
        parser.error("Could not find five group-level folds containing every label.")
    if sorted(np.concatenate([test for _, test in splits])) != list(range(len(rows))):
        raise ValueError("Each sample must be held out exactly once.")

    models = make_models()
    if args.compare_baselines or args.sentence_length_baseline:
        models["mean_sentence_length"] = make_pipeline(
            ColumnTransformer([("length", "passthrough", [keys.index("mean_sentence_length")])]),
            StandardScaler(),
            LogisticRegression(max_iter=1000),
        )
    if args.compare_baselines:
        models["logistic_no_intercept"] = make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, fit_intercept=False)
        )
    scores, fold_scores, predictions, confusion = [], [], [], []
    coefficients = []
    auc_key = "roc_auc" if binary else "macro_roc_auc_ovr"
    for name, model in models.items():
        predicted = np.empty_like(y)
        aucs = []
        for fold, (train, test) in enumerate(splits, 1):
            if set(groups[train]) & set(groups[test]):
                raise ValueError(f"Group overlap in fold {fold}.")
            model.fit(X[train], y[train])
            if args.save_coefficients and name in {"mean_sentence_length", "logistic"}:
                features = ["mean_sentence_length"] if name == "mean_sentence_length" else keys
                logistic = model.named_steps["logisticregression"]
                scaler = model.named_steps["standardscaler"]
                coefficient_labels = logistic.classes_[1:] if binary else logistic.classes_
                for label, intercept, weights in zip(coefficient_labels, logistic.intercept_, logistic.coef_):
                    for feature, weight, mean, scale in zip(features, weights, scaler.mean_, scaler.scale_):
                        coefficients.append(dict(model=name, fold=fold, label=label, feature=feature,
                                                 coefficient=weight, intercept=intercept,
                                                 training_mean=mean, training_scale=scale))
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
        ("logistic_coefficients.csv", coefficients),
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
