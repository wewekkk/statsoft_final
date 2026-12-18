"""Audit RQ2 provenance and compare feature groups on the saved prompt folds."""
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from evaluate_authorship import classification_scores, make_models
from evaluate_rq2_passages import read_csv
from features import length
from prepare_human_120 import read_jsonl
from run import write_csv


def effective_text(text):
    return "".join(char for char in text if char.isalnum())


def main():
    data = Path("data")
    out = Path("results/rq2_passages")
    modes = {
        "batched": "batch", "five_prompts_one_message": "batch",
        "single_prompt_new_chat": "single",
    }
    evidence = defaultdict(list)
    for path in sorted(data.glob("rq2*.jsonl")):
        for row in read_jsonl(path):
            if row.get("generation_mode") in modes and row.get("text"):
                evidence[row["label"], effective_text(row["text"])].append(
                    (modes[row["generation_mode"]], f"{path.name}:{row['doc_id']}"))
    central = {r["doc_id"]: r for r in read_csv(out / "central/features_matrix.csv")}
    segments = read_csv(out / "up_to_three/features_matrix.csv")
    lengths = defaultdict(list)
    for row in segments:
        lengths[row["doc_id"]].append(float(row["mean_sentence_length"]))
    audit = []
    correlations = []
    for label in ("ChatGPT", "Claude", "Gemini"):
        records = []
        for row in read_jsonl(data / f"ai_{label.lower()}_essays_raw.jsonl"):
            doc_id = row["doc_id"]
            matches = evidence[label, effective_text(row["text"])]
            matched_modes = {mode for mode, _ in matches}
            records.append(dict(source=label, doc_id=doc_id, prompt_id=row["prompt_id"],
                                generation_mode=next(iter(matched_modes)) if len(matched_modes) == 1 else "unknown",
                                evidence=" | ".join(ref for _, ref in matches),
                                original_length=length(row["text"]),
                                central_mean_sentence_length=float(central[doc_id]["mean_sentence_length"]),
                                mean_of_segment_sentence_lengths=float(np.mean(lengths[doc_id]))))
        audit.extend(records)
        for measure in ("central_mean_sentence_length", "mean_of_segment_sentence_lengths"):
            rho = spearmanr([r["original_length"] for r in records],
                            [r[measure] for r in records]).statistic
            correlations.append(dict(source=label, documents=len(records), measure=measure,
                                     original_length_median=np.median([r["original_length"] for r in records]),
                                     spearman_rho=rho))
    write_csv(out / "generation_mode_audit.csv", audit)
    write_csv(out / "length_correlations.csv", correlations)

    fold_map = {r["group_id"]: int(r["fold"]) for r in read_csv(out / "prompt_folds.csv")}
    y = np.array([r["label"] for r in segments])
    folds = np.array([fold_map[r["group_id"]] for r in segments])
    keys = list(segments[0])[5:]
    feature_groups = {
        "punctuation": [key for key in keys if key.startswith("punct_")],
        "length_and_rhythm": [key for key in keys if key.startswith("section_")
                              or key in {"mean_section_length", "mean_sentence_length", "burstiness"}],
        "function_words": [key for key in keys if key.startswith("func_")],
        "lexical_diversity": ["ttr", "hapax_ratio"],
        "full": keys,
    }
    assert sum(len(cols) for name, cols in feature_groups.items() if name != "full") == len(keys) == 33
    scores = []
    for name, columns in feature_groups.items():
        X = np.array([[float(r[key]) for key in columns] for r in segments])
        models = make_models()
        for model_name in ("logistic", "random_forest"):
            model = models[model_name]
            predicted = np.empty_like(y)
            for fold in range(1, 6):
                train, test = folds != fold, folds == fold
                model.fit(X[train], y[train])
                predicted[test] = model.predict(X[test])
            scores.append(dict(feature_group=name, features=len(columns), model=model_name,
                               **classification_scores(y, predicted, binary=False)))
    write_csv(out / "feature_group_comparison.csv", scores)


if __name__ == "__main__":
    main()
