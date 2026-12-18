"""Assign collated human works to RQ1 development or RQ3 external evaluation."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import re
import unicodedata

from prepare_human_120 import AUTHORS, read_jsonl, work_key
from run import SEED


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def normalized(text):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", text))


def identity(row):
    author, title = work_key(row)
    return author, normalized(title)


def conflicts(row, reference):
    if identity(row) == identity(reference):
        return True
    if row.get("doc_id") and row["doc_id"] == reference.get("doc_id"):
        return True
    return bool(row.get("source_url") and row["source_url"] == reference.get("source_url"))


def main():
    data = Path("data")
    results = Path("results")
    training = read_jsonl(data / "human_classic_90.jsonl")
    external = [
        row
        for path in (
            data / "matched_external_human.jsonl",
            data / "matched_external_round2_human.jsonl",
            data / "local_corpus_expansion/rq3_holdout_human.jsonl",
            results / "mvp_unseen_works/samples.jsonl",
        )
        for row in read_jsonl(path)
    ] + read_csv(results / "mvp_unseen_authors/sample_manifest.csv")
    rows = read_jsonl(data / "local_corpus_expansion/rq1_human_120_segments.jsonl")
    reference_texts = [normalized(row["text"]) for row in training + external if row.get("text")]
    for row in rows:
        known_training = any(conflicts(row, known) for known in training)
        known_external = any(conflicts(row, known) for known in external)
        passage = normalized(row["text"])
        text_overlap = any(passage in known or known in passage for known in reference_texts if len(known) >= 300)
        row["rq3_eligible"] = not (known_training or known_external or text_overlap)
        row["prior_rq3_training"] = known_training
        row["prior_external_or_reserved"] = known_external
        row["reference_text_overlap"] = text_overlap
        row["assignment"] = "rq1_development"

    for author in AUTHORS:
        candidates = [row for row in rows if row["label"] == author and row["rq3_eligible"]]
        candidates.sort(key=lambda row: sha256(f"{SEED}/{row['doc_id']}".encode()).hexdigest())
        if len(candidates) < 5:
            raise ValueError(f"{author} has only {len(candidates)} eligible external works")
        for row in candidates[:5]:
            row["assignment"] = "rq3_external"

    counts = Counter((row["label"], row["assignment"]) for row in rows)
    expected = {(author, split): count for author in AUTHORS
                for split, count in (("rq1_development", 15), ("rq3_external", 5))}
    if counts != expected or len({row["doc_id"] for row in rows}) != len(rows):
        raise ValueError("Expected 15 distinct RQ1 and 5 distinct RQ3 works per author")

    fields = ["assignment", "label", "title", "doc_id", "sample_id", "rq3_eligible",
              "prior_rq3_training", "prior_external_or_reserved", "reference_text_overlap",
              "eligible_segments", "effective_characters", "source_url", "scan_url",
              "scan_printed_pages", "scan_pdf_pages"]
    with (data / "human_rq1_rq3_split.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
