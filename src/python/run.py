import argparse
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler

from features import extract, length

SEED = 42


def chunks(text):
    start = 0
    count = 0
    candidate = None
    for stop, char in enumerate(text, 1):
        count += char.isalnum()
        if count >= 300 and char in "。！？\n":
            candidate = stop
        if (count >= 350 and candidate == stop) or count == 500:
            end = candidate or stop
            yield text[start:end].strip()
            start, count, candidate = end, length(text[end:stop]), None
    if count >= 300:
        yield text[start:].strip()


def human_samples(doc):
    samples = list(chunks(doc["text"]))
    limit = doc.get("sample_limit", len(samples))
    if type(limit) is not int or not 0 <= limit <= len(samples):
        raise ValueError(f"Invalid sample_limit: {doc['doc_id']}")
    if limit == len(samples):
        return samples
    # Take one passage from the middle of each equally sized interval.
    return [samples[(2 * i + 1) * len(samples) // (2 * limit)] for i in range(limit)]


def write_csv(path, rows):
    if rows:
        columns = list(dict.fromkeys(key for row in rows for key in row))
        with path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, columns, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def prepare(paths, out, human_collation=None):
    collated = {}
    if human_collation is not None:
        for line in human_collation.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            sample_id = record["sample_id"]
            if sample_id in collated:
                raise ValueError(f"Duplicate collated sample: {sample_id}")
            collated[sample_id] = record
    rows, sections, seen = [], [], set()
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            doc = json.loads(line)
            kind = doc["source_type"]
            if kind not in {"human", "ai"}:
                raise ValueError(f"Invalid source_type: {kind}")
            if doc["doc_id"] in seen:
                raise ValueError(f"Duplicate doc_id: {doc['doc_id']}")
            seen.add(doc["doc_id"])
            group = "work/" + doc["doc_id"] if kind == "human" else "prompt/" + doc["prompt_id"]
            samples = human_samples(doc) if kind == "human" else [doc["text"]]
            for index, sample in enumerate(samples, 1):
                sample_id = f"{doc['doc_id']}#{index}" if kind == "human" else doc.get(
                    "sample_id", f"{doc['doc_id']}#{index}")
                if kind == "human" and human_collation is not None:
                    record = collated.pop(sample_id, None)
                    if (record is None or record["doc_id"] != doc["doc_id"]
                            or record["author"] != doc["label"]):
                        raise ValueError(f"Missing or mismatched collated sample: {sample_id}")
                    sample = record["text"]
                if not 300 <= length(sample) <= 500:
                    raise ValueError(f"Sample outside 300–500 characters: {sample_id}")
                sizes, features, _ = extract(sample)
                meta = dict(sample_id=sample_id, doc_id=doc["doc_id"],
                            group_id=group, source_type=kind, label=doc["label"])
                rows.append({**meta, **features})
                sections.extend({**meta, "section_index": i, "section_length": s}
                                for i, s in enumerate(sizes, 1))
    if collated:
        raise ValueError(f"Unmatched collated samples: {sorted(collated)}")
    write_csv(out / "features_matrix.csv", rows)
    write_csv(out / "section_lengths.csv", sections)
    write_csv(out / "features_matrix_r.csv", [
        {**row, "source_type": {"human": "Human", "ai": "LLM"}[row["source_type"]],
         "author_or_model": row["label"], "mean_clause_len": row["mean_section_length"],
         "sd_clause_len": row["section_sd"], "prop_len_4": row["section_ratio_4"],
         "punct_per_100": sum(value for key, value in row.items() if key.startswith("punct_"))}
        for row in rows
    ])
    return rows


def select_folds(X, y, groups, max_folds, classes):
    # Split selection checks class coverage only, before any model is fitted.
    for folds in range(max_folds, 1, -1):
        for seed in range(SEED, SEED + 32):
            splitter = StratifiedGroupKFold(folds, shuffle=True, random_state=seed)
            splits = list(splitter.split(X, y, groups))
            if all(set(y[train]) == classes and set(y[test]) == classes for train, test in splits):
                return splits
    return None


def evaluate(rows, task, targets):
    features = list(extract("例，文。")[1])
    X = np.array([[row[key] for key in features] for row in rows])
    if not np.isfinite(X).all():
        raise ValueError(f"{task}: non-finite input features")
    y = np.array(targets)
    groups = np.array([row["group_id"] for row in rows])
    coverage = Counter(label for label, _ in set(zip(y, groups)))
    folds = min(5, min(coverage.values()))
    if len(coverage) < 2 or folds < 2:
        print(f"{task}: insufficient independent groups: {dict(coverage)}")
        return [], [], []
    classes = sorted(coverage)
    class_set = set(classes)
    splits = select_folds(X, y, groups, folds, class_set)
    if splits is None:
        print(f"{task}: no group split with every class represented in each fold")
        return [], [], []
    models = {
        "baseline": (["mean_sentence_length"], make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
        "logistic": (features, make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
        "naive_bayes": (features, make_pipeline(MinMaxScaler(clip=True), MultinomialNB())),
        "random_forest": (features, RandomForestClassifier(n_estimators=300, random_state=SEED)),
    }
    scores, predictions, importance = [], [], []
    for name, (keys, model) in models.items():
        selected = X[:, [features.index(key) for key in keys]]
        predicted = np.empty_like(y)
        for fold, (train, test) in enumerate(splits, 1):
            assert not set(groups[train]) & set(groups[test])
            model.fit(selected[train], y[train])
            predicted[test] = model.predict(selected[test])
            probabilities = model.predict_proba(selected[test])
            if not np.isfinite(probabilities).all() or not np.allclose(probabilities.sum(1), 1):
                raise ValueError(f"{task}/{name}: invalid probabilities in fold {fold}")
            for index, probability in zip(test, probabilities):
                predictions.append(dict(task=task, model=name, fold=fold,
                    sample_id=rows[index]["sample_id"], doc_id=rows[index]["doc_id"],
                    group_id=groups[index], actual=y[index], predicted=predicted[index],
                    **{f"prob_{label}": p for label, p in zip(model.classes_, probability)}))
            if name == "random_forest":
                importance.extend(dict(task=task, model=name, fold=fold, feature=key, importance=value)
                                  for key, value in zip(keys, model.feature_importances_))
        scores.append(dict(task=task, model=name, folds=len(splits), samples=len(y),
                           groups=len(set(groups)), accuracy=accuracy_score(y, predicted),
                           macro_f1=f1_score(y, predicted, average="macro")))
    return scores, predictions, importance


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--out", default=Path("results"), type=Path)
    parser.add_argument("--features-only", action="store_true",
                        help="Write feature tables without fitting classification models.")
    parser.add_argument("--human-collation", type=Path,
                        help="Replace human passages with publication-collated text by sample ID.")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rows = prepare(args.inputs, args.out, args.human_collation)
    if not rows:
        parser.error("No samples")
    if args.features_only:
        print(Counter((row["source_type"], row["label"]) for row in rows))
        return
    tasks = {
        "human_authorship": [r for r in rows if r["source_type"] == "human"],
        "llm_attribution": [r for r in rows if r["source_type"] == "ai"],
        "human_vs_ai": rows,
    }
    outputs = [[], [], []]
    for task, subset in tasks.items():
        target = "source_type" if task == "human_vs_ai" else "label"
        if subset:
            for output, values in zip(outputs, evaluate(subset, task, [r[target] for r in subset])):
                output.extend(values)
    for name, values in zip(("metrics", "model_predictions", "feature_importance"), outputs):
        path = args.out / f"{name}.csv"
        if values:
            write_csv(path, values)
        else:
            path.unlink(missing_ok=True)
    confusion = Counter((r["task"], r["model"], r["actual"], r["predicted"]) for r in outputs[1])
    if confusion:
        write_csv(args.out / "confusion_matrix.csv", [
            dict(task=task, model=model, actual=actual, predicted=predicted, count=count)
            for (task, model, actual, predicted), count in sorted(confusion.items())
        ])
    else:
        (args.out / "confusion_matrix.csv").unlink(missing_ok=True)
    print(Counter((r["source_type"], r["label"]) for r in rows))


if __name__ == "__main__":
    main()
