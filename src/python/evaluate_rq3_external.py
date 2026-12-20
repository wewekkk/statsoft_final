"""Evaluate the revised human–AI classifiers on 30 held-out topic pairs."""

from collections import Counter
from pathlib import Path
import json

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from evaluate_authorship import classification_scores, make_models
from evaluate_rq2_passages import read_csv
from features import extract, length
from prepare_human_120 import read_jsonl
from run import SEED, write_csv


def build_external_rows(data):
    prompts = json.loads((data / "rq3_rq4_paired_prompts.json").read_text(encoding="utf-8"))
    split = read_csv(data / "human_rq1_rq3_split.csv")
    held_out = {r["doc_id"]: r for r in split if r["assignment"] == "rq3_external"}
    human = {r["sample_id"]: r for r in read_jsonl(
        data / "local_corpus_expansion/rq1_human_120_segments.jsonl")}
    ai = {}
    for source in ("chatgpt", "claude", "gemini"):
        corpus = data / f"local_matched_external/rq3_rq4_{source}_general.jsonl"
        for row in read_jsonl(corpus):
            if (row["pair_id"] in ai or row["condition"] != "general"
                    or row["source"].lower() != source or not row["accepted"]):
                raise ValueError(f"Invalid AI intake record: {row['pair_id']}")
            ai[row["pair_id"]] = row
    if (len(prompts) != 30 or len(held_out) != 30 or len(ai) != 30
            or {p["pair_id"] for p in prompts} != ai.keys()
            or {p["human_doc_id"] for p in prompts} != held_out.keys()
            or Counter(p["ai_source"] for p in prompts) != {"ChatGPT": 10, "Claude": 10, "Gemini": 10}
            or sorted(Counter(p["author"] for p in prompts).values()) != [5] * 6):
        raise ValueError("Expected 30 unique matched pairs from the locked split.")

    rows = []
    for prompt in prompts:
        pair = prompt["pair_id"]
        manifest = held_out[prompt["human_doc_id"]]
        original = human[manifest["sample_id"]]
        generated = ai[pair]
        if (original["doc_id"] != manifest["doc_id"] or original["label"] != prompt["author"]
                or generated["human_doc_id"] != manifest["doc_id"]
                or generated["source"] != prompt["ai_source"]):
            raise ValueError(f"Prompt sources do not match the intake: {pair}")
        for actual, source, doc_id, sample_id, text, recorded_length in (
            ("human", original["label"], original["doc_id"], original["sample_id"],
             original["text"], int(manifest["effective_characters"])),
            ("ai", generated["source"], f"external/{pair}/{generated['source']}",
             f"external/{pair}/{generated['source']}#central", generated["central_text"],
             generated["central_effective_characters"]),
        ):
            count = length(text)
            if not 300 <= count == recorded_length <= 500:
                raise ValueError(f"Invalid central passage length: {sample_id}")
            rows.append(dict(pair_id=pair, sample_id=sample_id, doc_id=doc_id,
                             actual=actual, source=source, effective_characters=count,
                             **extract(text)[1]))
    return rows


def main():
    data = Path("data")
    train = read_csv(Path("results/rq3_internal/central/features_matrix.csv"))
    test = build_external_rows(data)
    split = read_csv(data / "human_rq1_rq3_split.csv")
    expected_train = {r["doc_id"] for r in split if r["assignment"] == "rq1_development"}
    if (Counter(r["source_type"] for r in train) != {"ai": 90, "human": 90}
            or {r["doc_id"] for r in train if r["source_type"] == "human"} != expected_train
            or len({r["doc_id"] for r in train}) != 180
            or {r["doc_id"] for r in train} & {r["doc_id"] for r in test}):
        raise ValueError("Expected the 180 development passages, disjoint from the external test.")

    keys = list(extract("例，文。")[1])
    x_train = np.array([[float(r[k]) for k in keys] for r in train])
    x_test = np.array([[r[k] for k in keys] for r in test])
    y_train = np.array([r["source_type"] for r in train])
    y_test = np.array([r["actual"] for r in test])
    if not np.isfinite(x_train).all() or not np.isfinite(x_test).all():
        raise ValueError("Features must be finite.")
    sentence_length = [keys.index("mean_sentence_length")]
    models = make_models()
    models["mean_sentence_length"] = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))

    predictions, metrics, pairs, confusion, breakdown = [], [], [], [], []
    rng = np.random.default_rng(SEED)
    bootstrap = rng.integers(0, 30, size=(10000, 30))
    for name, model in models.items():
        columns = sentence_length if name == "mean_sentence_length" else slice(None)
        model.fit(x_train[:, columns], y_train)
        predicted = model.predict(x_test[:, columns])
        probability = model.predict_proba(x_test[:, columns])
        if (list(model.classes_) != ["ai", "human"] or not np.isfinite(probability).all()
                or not np.allclose(probability.sum(axis=1), 1)):
            raise ValueError(f"Invalid probabilities from {name}.")
        correct = predicted == y_test
        pair_counts = correct.reshape(-1, 2).sum(axis=1)
        lower, upper = np.quantile(pair_counts[bootstrap].mean(axis=1) / 2, [.025, .975])
        human_recall = correct[y_test == "human"].mean()
        ai_recall = correct[y_test == "ai"].mean()
        metrics.append(dict(model=name, correct=correct.sum(), total=len(test),
                            **classification_scores(y_test, predicted, binary=True),
                            human_recall=human_recall, balanced_accuracy=(human_recall + ai_recall) / 2,
                            macro_f1=f1_score(y_test, predicted, average="macro"),
                            roc_auc=roc_auc_score(y_test == "ai", probability[:, 0]),
                            pair_bootstrap_accuracy_lower=lower, pair_bootstrap_accuracy_upper=upper,
                            pairs_both_correct=(pair_counts == 2).sum(),
                            pairs_one_correct=(pair_counts == 1).sum(),
                            pairs_both_wrong=(pair_counts == 0).sum()))
        for actual, counts in zip(model.classes_, confusion_matrix(y_test, predicted, labels=model.classes_)):
            confusion.extend(dict(model=name, actual=actual, predicted=guess, count=count)
                             for guess, count in zip(model.classes_, counts))
        for source in sorted({r["source"] for r in test}):
            group = [i for i, row in enumerate(test) if row["source"] == source]
            breakdown.append(dict(model=name, actual=y_test[group[0]], source=source,
                                  correct=correct[group].sum(), total=len(group), recall=correct[group].mean()))
        for row, guess, probs in zip(test, predicted, probability):
            predictions.append(dict(model=name, **{k: v for k, v in row.items() if k not in keys},
                                    predicted=guess, prob_ai=probs[0], prob_human=probs[1]))
        for index, count in enumerate(pair_counts):
            human_index = 2 * index
            ai_index = human_index + 1
            pairs.append(dict(model=name, pair_id=test[human_index]["pair_id"],
                              human_predicted=predicted[human_index], ai_predicted=predicted[ai_index],
                              human_prob_ai=probability[human_index, 0], ai_prob_ai=probability[ai_index, 0],
                              correct=count))

    output = Path("results/rq3_external")
    output.mkdir(parents=True, exist_ok=True)
    for filename, rows in (
        ("features_matrix.csv", test), ("metrics.csv", metrics), ("confusion_matrix.csv", confusion),
        ("source_scores.csv", breakdown), ("model_predictions.csv", predictions), ("pair_predictions.csv", pairs),
    ):
        write_csv(output / filename, rows)


if __name__ == "__main__":
    main()
