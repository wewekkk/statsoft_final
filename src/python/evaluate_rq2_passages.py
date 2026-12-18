"""Compare one versus up to three segments for AI-source attribution."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import numpy as np

from evaluate_rq1_six_authors import first_300_characters, nearest_sentence_boundary
from features import extract, length
from prepare_human_120 import read_jsonl
from prepare_rq1_passages import sample_index
from run import SEED, chunks, write_csv


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def main():
    labels = ("ChatGPT", "Claude", "Gemini")
    prompts = {f"P{index:02d}" for index in range(1, 31)}
    out = Path("results/rq2_passages")
    out.mkdir(parents=True, exist_ok=True)
    original_predictions = read_csv(Path("results/final_llm_attribution/model_predictions.csv"))
    original_folds = defaultdict(set)
    for row in original_predictions:
        original_folds[row["group_id"]].add(int(row["fold"]))
    if set(original_folds) != {f"prompt/{p}" for p in prompts} or any(
        len(folds) != 1 for folds in original_folds.values()
    ):
        raise ValueError("Invalid original RQ2 prompt folds.")
    fold_map = {group: next(iter(folds)) for group, folds in original_folds.items()}
    write_csv(out / "prompt_folds.csv", [dict(group_id=g, fold=fold_map[g]) for g in sorted(fold_map)])

    manifest, features, texts = [], [], []
    for label in labels:
        raw = read_jsonl(Path(f"data/ai_{label.lower()}_essays_raw.jsonl"))
        central_rows = read_jsonl(Path(f"data/ai_{label.lower()}_essays_samples.jsonl"))
        central = {row["doc_id"]: row for row in central_rows}
        if (len(raw) != 30 or {row["prompt_id"] for row in raw} != prompts
                or len(central_rows) != 30 or len(central) != 30
                or {row["doc_id"] for row in raw} != central.keys()):
            raise ValueError(f"Expected one original and central segment per prompt for {label}.")
        for row in raw:
            doc_id = row["doc_id"]
            if row["label"] != label or length(row["text"]) < 1200:
                raise ValueError(f"Invalid source or length: {doc_id}.")
            candidates = list(chunks(row["text"]))
            middle = len(candidates) // 2
            old = central[doc_id]
            if (not candidates or candidates[middle] != old["text"]
                    or old["segment_index"] != middle + 1):
                raise ValueError(f"Original central segment changed: {doc_id}.")
            selected = [middle]
            if middle:
                selected.append(sample_index(doc_id, range(middle)))
            if middle + 1 < len(candidates):
                selected.append(sample_index(doc_id, range(middle + 1, len(candidates))))
            for index in sorted(selected):
                text = candidates[index]
                size = length(text)
                if not 300 <= size <= 500:
                    raise ValueError(f"Segment outside 300–500 characters: {doc_id}#{index + 1}")
                position = "before" if index < middle else "after" if index > middle else "central"
                meta = dict(sample_id=f"{doc_id}#{index + 1}", doc_id=doc_id,
                            group_id=f"prompt/{row['prompt_id']}", label=label, source_type="ai")
                manifest.append(dict(**meta, position=position, candidate_index=index + 1,
                                     eligible_segments=len(candidates), effective_characters=size,
                                     sampling_seed=SEED, text_sha256=sha256(text.encode()).hexdigest()))
                features.append(dict(**meta, **extract(text)[1]))
                texts.append(text)

    write_csv(out / "passage_manifest.csv", manifest)
    for variant in ("central", "up_to_three", "fixed_300", "sentence_boundary"):
        target = out / variant
        target.mkdir(exist_ok=True)
        selected = [f for f, manifest_row in zip(features, manifest)
                    if variant == "up_to_three" or manifest_row["position"] == "central"]
        if variant in {"fixed_300", "sentence_boundary"}:
            selected, audit = [], []
            for row, text in zip(manifest, texts):
                if variant == "fixed_300":
                    shortened, status = first_300_characters(text), "fixed_300"
                else:
                    shortened, status = nearest_sentence_boundary(text)
                meta = {key: row[key] for key in ("sample_id", "doc_id", "group_id", "label", "source_type")}
                selected.append(dict(**meta, **extract(shortened)[1]))
                audit.append(dict(sample_id=row["sample_id"], original_length=length(text),
                                  truncated_length=length(shortened), status=status))
            write_csv(target / "length_audit.csv", audit)
        matrix = target / "features_matrix.csv"
        write_csv(matrix, selected)
        subprocess.run([
            sys.executable, str(Path(__file__).with_name("evaluate_authorship.py")), str(matrix),
            "--out", str(target), "--task", "llm", "--sentence-length-baseline",
            "--fold-map", str(out / "prompt_folds.csv"), "--save-coefficients",
        ], check=True)
        predictions = read_csv(target / "model_predictions.csv")
        per_source, documents = [], []
        for model in dict.fromkeys(r["model"] for r in predictions):
            entries = [r for r in predictions if r["model"] == model]
            by_document = defaultdict(list)
            for row in entries:
                by_document[row["doc_id"]].append(row)
            if len(by_document) != 90:
                raise ValueError("Expected a held-out prediction for every original.")
            model_docs = []
            for doc_id, parts in sorted(by_document.items()):
                mean_probs = np.mean([[float(r[f"prob_{label}"]) for label in labels] for r in parts], axis=0)
                model_docs.append(dict(model=model, doc_id=doc_id, group_id=parts[0]["group_id"],
                                       fold=parts[0]["fold"], actual=parts[0]["actual"],
                                       predicted=labels[int(np.argmax(mean_probs))], segments=len(parts)))
            documents.extend(model_docs)
            for label in labels:
                segments = [r for r in entries if r["actual"] == label]
                docs = [r for r in model_docs if r["actual"] == label]
                correct = Counter(r["predicted"] for r in segments)[label]
                per_source.append(dict(model=model, source=label, segments=len(segments),
                                       correct_segments=correct, recall=correct / len(segments),
                                       documents=len(docs), correct_documents=sum(r["predicted"] == label for r in docs)))
        write_csv(target / "per_source.csv", per_source)
        write_csv(target / "document_predictions.csv", documents)


if __name__ == "__main__":
    main()
