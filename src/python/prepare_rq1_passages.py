"""Rebuild the multi-passage candidate corpus for the 90 RQ1 works."""
import csv
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from features import length
from prepare_human_120 import read_jsonl
from run import SEED, chunks, human_samples, write_csv


def sample_index(doc_id, indices):
    return min(indices, key=lambda index: sha256(
        f"{SEED}/{doc_id}/{index + 1}".encode()
    ).hexdigest())


def main():
    data = Path("data")
    local = data / "local_corpus_expansion"
    with (data / "human_rq1_rq3_split.csv").open(encoding="utf-8", newline="") as file:
        assignments = list(csv.DictReader(file))
    collated = {row["sample_id"]: row for row in read_jsonl(local / "rq1_human_120_segments.jsonl")}
    formal = read_jsonl(data / "human_classic_90.jsonl")
    originals = {row["doc_id"]: row for row in formal}
    for row in read_jsonl(local / "rq1_candidate_texts.jsonl"):
        originals.setdefault(row.get("doc_id", f"{row['author']}/{row['title']}"), row)
    reviews = {row["sample_id"]: row for row in read_jsonl(data / "human_scan_collation_verified.jsonl")}
    reviewed_passages = {}
    for row in formal:
        for index, text in enumerate(human_samples(row), 1):
            review = reviews.get(f"{row['doc_id']}#{index}")
            if review:
                reviewed_passages[row["doc_id"], text] = review

    review_path = local / "rq1_passage_scan_reviews.jsonl"
    review_rows = read_jsonl(review_path) if review_path.exists() else []
    new_reviews = {row["sample_id"]: row for row in review_rows}
    if len(new_reviews) != len(review_rows):
        raise ValueError("Duplicate publication scan review")

    output = []
    queue = []
    for assignment in assignments:
        if assignment["assignment"] != "rq1_development":
            continue
        doc_id = assignment["doc_id"]
        central = collated[assignment["sample_id"]]
        passages = list(chunks(originals[doc_id]["text"]))
        middle = len(passages) // 2
        if len(passages) != central["eligible_segments"] or middle + 1 != central["central_index"]:
            raise ValueError(f"Candidate passage boundaries changed for {doc_id}")
        selected = [middle]
        if middle:
            selected.append(sample_index(doc_id, range(middle)))
        if middle + 1 < len(passages):
            selected.append(sample_index(doc_id, range(middle + 1, len(passages))))

        for index in sorted(selected):
            original = passages[index]
            row = dict(
                doc_id=doc_id, label=central["label"], title=central["title"],
                source_type="human", source_url=central["source_url"],
                candidate_index=index + 1, eligible_segments=len(passages),
                original_segment_sha256=sha256(original.encode()).hexdigest(),
                sampling_seed=SEED, work_weight=1 / len(selected),
                position="central" if index == middle else "before" if index < middle else "after",
                scan_candidate_url=central["scan_url"],
            )
            if index == middle:
                row.update({key: central[key] for key in (
                    "sample_id", "scan_url", "scan_pdf_pages", "scan_printed_pages",
                    "review_status", "text"
                )})
            else:
                review = reviewed_passages.get((doc_id, original), {})
                row.update(
                    sample_id=f"rq1/{doc_id}#segment-{index + 1}",
                    scan_url=review.get("scan_url", ""),
                    scan_pdf_pages=review.get("pdf_pages", ""),
                    scan_printed_pages=review.get("printed_pages", ""),
                    review_status="已沿用既有出版校對" if review else "待出版頁校對",
                    text=review.get("text", original),
                )
            scan_review = new_reviews.pop(row["sample_id"], None)
            if scan_review:
                if scan_review["original_segment_sha256"] != row["original_segment_sha256"]:
                    raise ValueError(f"Reviewed passage changed: {row['sample_id']}")
                if not scan_review["scan_url"] or not scan_review["scan_pdf_pages"]:
                    raise ValueError(f"Missing publication page: {row['sample_id']}")
                row.update({key: scan_review[key] for key in (
                    "scan_url", "scan_pdf_pages", "scan_printed_pages", "text"
                )})
                row["review_status"] = "已依出版掃描逐字校對"
            row["effective_characters"] = length(row["text"])
            if not 300 <= row["effective_characters"] <= 500:
                raise ValueError(f"Passage length outside range: {row['sample_id']}")
            output.append(row)
            if row["review_status"] == "待出版頁校對":
                queue.append({key: value for key, value in row.items() if key != "text"})

    if new_reviews:
        raise ValueError(f"Unmatched publication reviews: {sorted(new_reviews)}")
    expected = {row["doc_id"] for row in assignments if row["assignment"] == "rq1_development"}
    if len(expected) != 90 or {row["doc_id"] for row in output} != expected:
        raise ValueError("Expected exactly the 90 RQ1 works")
    if len(output) != len({row["sample_id"] for row in output}):
        raise ValueError("Duplicate sample IDs")
    with (local / "rq1_passages.jsonl").open("w", encoding="utf-8") as file:
        for row in output:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
    write_csv(data / "rq1_passage_manifest.csv",
              [{key: value for key, value in row.items() if key != "text"} for row in output])
    with (data / "rq1_passage_collation_queue.csv").open(
        "w", encoding="utf-8", newline=""
    ) as file:
        fields = [key for key in output[0] if key != "text"]
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(queue)
    print("Passages by author:", dict(Counter(row["label"] for row in output)))
    print("Collation:", dict(Counter(row["review_status"] for row in output)))


if __name__ == "__main__":
    main()
