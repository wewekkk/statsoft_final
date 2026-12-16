"""Compare punctuation features and validate the two-stage MVP on shared folds."""

from argparse import ArgumentParser
import csv
from pathlib import Path

import numpy as np

from evaluate_authorship import classification_scores, make_models
from features import extract
from run import write_csv


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/final_diagnostics"))
    args = parser.parse_args()
    with Path("results/collated_stylometry/features_matrix.csv").open() as source:
        rows = list(csv.DictReader(source))
    with Path("results/collated_human_ai/model_predictions.csv").open() as source:
        saved = {r["sample_id"]: r for r in csv.DictReader(source)
                 if r["model"] == "random_forest"}
    keys = list(extract("例，文。")[1])
    ids = [r["sample_id"] for r in rows]
    if len(set(ids)) != len(ids) or set(saved) != set(ids):
        raise ValueError("Features and saved predictions must cover the same unique samples.")
    x = np.array([[float(r[k]) for k in keys] for r in rows])
    source_labels = np.array([r["source_type"] for r in rows])
    fine_labels = np.array([r["label"] for r in rows])
    groups = np.array([r["group_id"] for r in rows])
    folds = np.array([int(saved[i]["fold"]) for i in ids])
    feature_sets = {
        "all": list(range(len(keys))),
        "punctuation_only": [i for i, k in enumerate(keys) if k.startswith("punct_")],
        "without_punctuation_frequency": [
            i for i, k in enumerate(keys) if not k.startswith("punct_")],
        "without_punctuation_and_rhythm": [
            i for i, k in enumerate(keys) if k.startswith("func_") or k in ("ttr", "hapax_ratio")],
    }
    predictions = {name: np.empty_like(source_labels) for name in feature_sets}
    cascade = np.empty_like(fine_labels)
    for fold in sorted(set(folds)):
        train, test = folds != fold, folds == fold
        if set(groups[train]) & set(groups[test]):
            raise ValueError(f"Shared group across train and test in fold {fold}.")
        for name, columns in feature_sets.items():
            model = make_models()["random_forest"]
            model.fit(x[train][:, columns], source_labels[train])
            predictions[name][test] = model.predict(x[test][:, columns])
        for label, model_name in (("human", "logistic"), ("ai", "random_forest")):
            subset = train & (source_labels == label)
            routed = test & (predictions["all"] == label)
            model = make_models()[model_name]
            model.fit(x[subset], fine_labels[subset])
            if routed.any():
                cascade[routed] = model.predict(x[routed])
    if any(saved[i]["actual"] != a or saved[i]["predicted"] != p
           for i, a, p in zip(ids, source_labels, predictions["all"])):
        raise ValueError("All-feature predictions differ from the official result.")
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "feature_comparison.csv", [
        {"feature_set": name, "features": len(feature_sets[name]), "samples": len(ids),
         **classification_scores(source_labels, pred, True)}
        for name, pred in predictions.items()
    ])
    write_csv(args.out / "mvp_predictions.csv", [
        {"sample_id": ident, "fold": fold, "actual_source": actual, "predicted_source": pred,
         "actual_candidate": truth, "predicted_candidate": guess}
        for ident, fold, actual, pred, truth, guess in
        zip(ids, folds, source_labels, predictions["all"], fine_labels, cascade)
    ])
    write_csv(args.out / "mvp_summary.csv", [
        {"source": label, "samples": int(mask.sum()),
         "first_stage_correct": int(((source_labels == predictions["all"]) & mask).sum()),
         "both_stages_correct": int(((source_labels == predictions["all"]) &
                                      (fine_labels == cascade) & mask).sum())}
        for label, mask in (("all", np.ones(len(ids), dtype=bool)),
                            ("human", source_labels == "human"), ("ai", source_labels == "ai"))
    ])


if __name__ == "__main__":
    main()
