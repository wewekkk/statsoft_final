"""Compare the frozen human–AI classifier on paired AI prompt conditions."""

from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from evaluate_authorship import make_models
from evaluate_rq2_passages import read_csv
from features import extract, length
from prepare_human_120 import read_jsonl
from run import SEED, write_csv


def main():
    external = Path("results/rq3_external")
    train = read_csv(Path("results/rq3_internal/central/features_matrix.csv"))
    external_rows = read_csv(external / "features_matrix.csv")
    features = [row for row in external_rows if row["actual"] == "ai"]
    human_docs = {row["pair_id"]: row["doc_id"] for row in external_rows if row["actual"] == "human"}
    baseline = {
        row["pair_id"]: row for row in read_csv(external / "model_predictions.csv")
        if row["model"] == "random_forest" and row["actual"] == "ai"
    }
    imitation = {}
    for source in ("chatgpt", "claude", "gemini"):
        path = Path(f"data/local_matched_external/rq3_rq4_{source}_imitation.jsonl")
        for row in read_jsonl(path):
            if (row["pair_id"] in imitation or row["source"].lower() != source
                    or row["condition"] != "imitation" or not row["accepted"]
                    or not 300 <= length(row["central_text"]) == row["central_effective_characters"] <= 500):
                raise ValueError(f"Invalid imitation intake: {row['pair_id']}")
            imitation[row["pair_id"]] = row
    if (len(features) != 30 or {row["pair_id"] for row in features} != baseline.keys()
            or baseline.keys() != imitation.keys() or baseline.keys() != human_docs.keys()):
        raise ValueError("Expected 30 pairs shared with the subquestion-three external test.")

    keys = list(extract("例，文。")[1])
    forest = make_models()["random_forest"]
    forest.fit([[float(row[key]) for key in keys] for row in train],
               [row["source_type"] for row in train])
    general_matrix = [[float(row[key]) for key in keys] for row in features]
    imitation_features = [extract(imitation[row["pair_id"]]["central_text"])[1] for row in features]
    imitation_matrix = [[values[key] for key in keys] for values in imitation_features]
    general_predictions = forest.predict(general_matrix)
    general_scores = forest.predict_proba(general_matrix)[:, 0]
    imitation_predictions = forest.predict(imitation_matrix)
    imitation_probabilities = forest.predict_proba(imitation_matrix)
    if (list(forest.classes_) != ["ai", "human"] or not np.isfinite(imitation_probabilities).all()
            or not np.allclose(imitation_probabilities.sum(axis=1), 1)):
        raise ValueError("Invalid prediction probabilities.")

    pairs = []
    for index, row in enumerate(features):
        pair_id = row["pair_id"]
        original = baseline[pair_id]
        rewritten = imitation[pair_id]
        if (row["source"] != rewritten["source"] or original["source"] != row["source"]
                or rewritten["human_doc_id"] != human_docs[pair_id]
                or original["predicted"] != general_predictions[index]
                or not np.isclose(float(original["prob_ai"]), general_scores[index], rtol=0, atol=1e-12)):
            raise ValueError(f"General-condition prediction differs from subquestion three: {pair_id}")
        pairs.append(dict(
            pair_id=pair_id, source=row["source"], human_doc_id=rewritten["human_doc_id"],
            prompt_compliance=rewritten["prompt_compliance"],
            general_predicted=general_predictions[index], imitation_predicted=imitation_predictions[index],
            general_prob_ai=general_scores[index], imitation_prob_ai=imitation_probabilities[index, 0],
            general_characters=int(row["effective_characters"]),
            imitation_characters=rewritten["central_effective_characters"],
            general_mean_sentence_length=float(row["mean_sentence_length"]),
            imitation_mean_sentence_length=imitation_features[index]["mean_sentence_length"],
        ))

    without_substitution = [r for r in pairs if r["prompt_compliance"] != "explicit_refusal_with_style_substitution"]
    if len(without_substitution) != 29:
        raise ValueError("Expected one logged style substitution.")
    rng = np.random.default_rng(SEED)
    summary = []
    groups = [("all", pairs), ("without_style_substitution", without_substitution)]
    groups += [(source, [r for r in pairs if r["source"] == source])
               for source in ("ChatGPT", "Claude", "Gemini")]
    for group, rows in groups:
        general_human = np.array([r["general_predicted"] == "human" for r in rows])
        imitation_human = np.array([r["imitation_predicted"] == "human" for r in rows])
        changes = imitation_human.astype(int) - general_human
        toward_human = int((changes == 1).sum())
        toward_ai = int((changes == -1).sum())
        discordant = toward_human + toward_ai
        estimates = {}
        if group in ("all", "without_style_substitution"):
            draws = rng.integers(0, len(rows), size=(10000, len(rows)))
            lower, upper = np.quantile(changes[draws].mean(axis=1), [.025, .975])
            estimates = dict(difference_ci_lower=lower, difference_ci_upper=upper,
                             exact_mcnemar_p=binomtest(toward_human, discordant).pvalue if discordant else 1.0)
        summary.append(dict(
            group=group, pairs=len(rows), general_as_human=general_human.sum(),
            imitation_as_human=imitation_human.sum(), difference=changes.mean(),
            both_as_ai=(~general_human & ~imitation_human).sum(),
            ai_to_human=toward_human, human_to_ai=toward_ai,
            both_as_human=(general_human & imitation_human).sum(),
            difference_ci_lower=estimates.get("difference_ci_lower", ""),
            difference_ci_upper=estimates.get("difference_ci_upper", ""),
            exact_mcnemar_p=estimates.get("exact_mcnemar_p", ""),
        ))
    output = Path("results/rq4_imitation")
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "metrics.csv", summary)
    write_csv(output / "pair_predictions.csv", pairs)


if __name__ == "__main__":
    main()
