"""Build features and evaluate the revised six-author corpus by original work."""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
import sys

import numpy as np

from features import SENTENCES, extract, length
from prepare_human_120 import read_jsonl
from run import write_csv


def first_300_characters(text):
    count = 0
    for index, char in enumerate(text):
        if char.isalnum():
            count += 1
            if count == 300:
                return text[:index + 1]
    raise ValueError("Expected at least 300 effective characters")


def nearest_sentence_boundary(text):
    ends = [mark.end() for mark in SENTENCES.finditer(text)
            if length(text[:mark.start()]) > 0]
    if not ends:
        return text, "no_sentence_boundary"
    end = min(ends, key=lambda position: (abs(length(text[:position]) - 300), position))
    return text[:end], "sentence_boundary"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument("--fixed-length", action="store_true", help="Use the first 300 effective characters.")
    variants.add_argument("--sentence-boundary", action="store_true",
                          help="End at the sentence boundary closest to 300 effective characters.")
    args = parser.parse_args()
    data = Path("data")
    main_out = Path("results/rq1_six_authors")
    variant = "fixed_300" if args.fixed_length else "sentence_boundary" if args.sentence_boundary else None
    out = main_out / variant if variant else main_out
    rows = read_jsonl(data / "local_corpus_expansion/rq1_passages.jsonl")
    assignments = list(csv.DictReader((data / "human_rq1_rq3_split.csv").open(encoding="utf-8")))
    works = {r["doc_id"]: r for r in assignments if r["assignment"] == "rq1_development"}
    if (len(rows) != 253 or len({r["sample_id"] for r in rows}) != len(rows)
            or {r["doc_id"] for r in rows} != works.keys()
            or Counter(r["label"] for r in works.values()) != dict.fromkeys(
                {r["label"] for r in rows}, 15)
            or any(r["label"] != works[r["doc_id"]]["label"]
                   or r["review_status"] == "待出版頁校對" for r in rows)):
        raise ValueError("Expected the complete collated corpus with 15 development works per author.")
    out.mkdir(parents=True, exist_ok=True)
    features = out / "features_matrix.csv"
    if variant:
        audit = []
        for row in rows:
            original_length = length(row["text"])
            if original_length < 300:
                raise ValueError(f"Fewer than 300 effective characters: {row['sample_id']}")
            if args.fixed_length:
                row["text"], status = first_300_characters(row["text"]), "fixed_300"
            else:
                row["text"], status = nearest_sentence_boundary(row["text"])
            audit.append(dict(sample_id=row["sample_id"], original_length=original_length,
                              truncated_length=length(row["text"]), status=status))
        if args.fixed_length and any(r["truncated_length"] != 300 for r in audit):
            raise ValueError("Expected exactly 300 effective characters per segment.")
        write_csv(out / "length_audit.csv", audit)
    write_csv(features, [
        {**{key: r[key] for key in ("sample_id", "doc_id", "label", "source_type")},
         **extract(r["text"])[1]} for r in rows
    ])
    subprocess.run([
        sys.executable, str(Path(__file__).with_name("evaluate_authorship.py")),
        str(features), "--out", str(out), "--author-count", "6", "--sentence-length-baseline",
        "--save-coefficients",
    ], check=True)
    predictions = list(csv.DictReader((out / "model_predictions.csv").open(encoding="utf-8")))
    if variant:
        with (main_out / "model_predictions.csv").open(encoding="utf-8", newline="") as source:
            original = list(csv.DictReader(source))
        fields = ("model", "sample_id", "doc_id", "actual", "fold")
        current_folds = {tuple(r[key] for key in fields) for r in predictions}
        original_folds = {tuple(r[key] for key in fields) for r in original}
        if len(predictions) != len(original) or current_folds != original_folds:
            raise ValueError("Length sensitivity analysis must use the original samples and folds.")
    labels = sorted({r["label"] for r in rows})
    per_author = []
    work_predictions = []
    for model in dict.fromkeys(r["model"] for r in predictions):
        selected = [r for r in predictions if r["model"] == model]
        by_work = defaultdict(list)
        for r in selected:
            by_work[r["doc_id"]].append(r)
        model_works = []
        for doc_id, entries in sorted(by_work.items()):
            if len({r["fold"] for r in entries}) != 1:
                raise ValueError(f"Work spans multiple folds: {doc_id}")
            probs = np.mean([[float(r[f"prob_{label}"]) for label in labels] for r in entries], axis=0)
            model_works.append(dict(model=model, doc_id=doc_id, fold=entries[0]["fold"],
                                    actual=entries[0]["actual"], predicted=labels[int(np.argmax(probs))],
                                    segments=len(entries)))
        work_predictions.extend(model_works)
        for author in labels:
            actual = [r for r in selected if r["actual"] == author]
            predicted = [r for r in selected if r["predicted"] == author]
            author_works = [r for r in model_works if r["actual"] == author]
            correct = sum(r["predicted"] == author for r in actual)
            per_author.append(dict(model=model, author=author, segments=len(actual),
                                   correct_segments=correct, recall=correct / len(actual),
                                   precision=correct / len(predicted) if predicted else 0,
                                   f1=2 * correct / (len(actual) + len(predicted)),
                                   works=len(author_works),
                                   correct_works=sum(r["predicted"] == author for r in author_works)))
    write_csv(out / "per_author.csv", per_author)
    write_csv(out / "work_predictions.csv", work_predictions)


if __name__ == "__main__":
    main()
