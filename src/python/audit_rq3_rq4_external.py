"""Check whether external predictions change under the two existing length controls."""

from pathlib import Path
from urllib.parse import unquote

import numpy as np

from evaluate_authorship import make_models
from evaluate_rq1_six_authors import first_300_characters, nearest_sentence_boundary
from evaluate_rq2_passages import read_csv
from features import extract, length
from prepare_human_120 import read_jsonl
from run import write_csv


def main():
    data = Path("data")
    external = Path("results/rq3_external")
    imitation = Path("results/rq4_imitation")
    internal = Path("results/rq3_internal")
    original_ids = {row["sample_id"] for row in read_csv(internal / "central/features_matrix.csv")}
    test = read_csv(external / "features_matrix.csv")
    pair_ids = [row["pair_id"] for row in test if row["actual"] == "ai"]
    human_text = {row["sample_id"]: row["text"] for row in read_jsonl(
        data / "local_corpus_expansion/rq1_human_120_segments.jsonl")}
    ai_text = {}
    for source in ("chatgpt", "claude", "gemini"):
        for condition in ("general", "imitation"):
            path = data / f"local_matched_external/rq3_rq4_{source}_{condition}.jsonl"
            for row in read_jsonl(path):
                ai_text[row["pair_id"], condition] = row["central_text"]
    texts = [human_text[row["sample_id"]] if row["actual"] == "human"
             else ai_text[row["pair_id"], "general"] for row in test]
    texts += [ai_text[pair, "imitation"] for pair in pair_ids]
    if len(texts) != 90 or min(map(length, texts)) < 300:
        raise ValueError("Expected 90 eligible central passages.")
    keys = list(extract("例，文。")[1])
    actual = np.array([row["actual"] for row in test])
    human_mask = actual == "human"
    external_scores, imitation_scores, predictions = [], [], []
    for variant in ("fixed_300", "sentence_boundary"):
        train = [row for row in read_csv(internal / variant / "features_matrix.csv")
                 if row["sample_id"] in original_ids]
        if len(train) != 180 or {row["sample_id"] for row in train} != original_ids:
            raise ValueError(f"Development sample changed in {variant}.")
        cropped = [first_300_characters(text) if variant == "fixed_300"
                   else nearest_sentence_boundary(text)[0] for text in texts]
        feature_rows = [extract(text)[1] for text in cropped]
        matrix = [[row[key] for key in keys] for row in feature_rows]
        forest = make_models()["random_forest"]
        forest.fit([[float(row[key]) for key in keys] for row in train], [row["source_type"] for row in train])
        guessed = forest.predict(matrix)
        probs = forest.predict_proba(matrix)[:, 0]
        if list(forest.classes_) != ["ai", "human"] or not np.isfinite(probs).all():
            raise ValueError("Invalid classifier probabilities.")
        correct = guessed[:60] == actual
        general = guessed[:60][~human_mask] == "human"
        mimicked = guessed[60:] == "human"
        external_scores.append(dict(variant=variant, total_correct=correct.sum(),
                                    human_correct=correct[human_mask].sum(), ai_correct=correct[~human_mask].sum(),
                                    min_characters=min(map(length, cropped[:60])),
                                    max_characters=max(map(length, cropped[:60]))))
        imitation_scores.append(dict(variant=variant, general_as_human=general.sum(),
                                     imitation_as_human=mimicked.sum(),
                                     ai_to_human=(~general & mimicked).sum(),
                                     human_to_ai=(general & ~mimicked).sum(),
                                     min_characters=min(map(length, cropped[60:])),
                                     max_characters=max(map(length, cropped[60:]))))
        ids = [(row["pair_id"], "human" if row["actual"] == "human" else "general") for row in test]
        ids += [(pair, "imitation") for pair in pair_ids]
        predictions.extend(dict(variant=variant, pair_id=pair, condition=condition, predicted=guess,
                                prob_ai=prob, characters=length(text))
                           for (pair, condition), guess, prob, text in zip(ids, guessed, probs, cropped))

    split = read_csv(data / "human_rq1_rq3_split.csv")
    scan_by_work = {row["doc_id"]: unquote(row["scan_url"].split("/")[-1]).removeprefix("File:")
                    for row in split}
    train_scans = {scan_by_work[row["doc_id"]] for row in split if row["assignment"] == "rq1_development"}
    scans = [dict(pair_id=row["pair_id"], doc_id=row["doc_id"], scan=scan_by_work[row["doc_id"]],
                  shared_with_development=scan_by_work[row["doc_id"]] in train_scans)
             for row in test if row["actual"] == "human"]
    write_csv(external / "length_sensitivity.csv", external_scores)
    write_csv(external / "scan_overlap.csv", scans)
    write_csv(imitation / "length_sensitivity.csv", imitation_scores)
    write_csv(imitation / "length_predictions.csv", predictions)


if __name__ == "__main__":
    main()
