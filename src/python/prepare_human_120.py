"""Prepare a candidate set with one central passage per original work."""
import argparse
from collections import Counter
import csv
import json
from hashlib import sha256
from pathlib import Path
import re

from features import length
from run import chunks, human_samples


AUTHORS = ("魯迅", "朱自清", "徐志摩", "郁達夫", "周作人", "夏丏尊")
PER_AUTHOR = 20


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def work_key(row):
    author = row.get("author") or row.get("label")
    return author, re.sub(r"[\W_]+", "", row["title"])


def prepare(data):
    local = data / "local_corpus_expansion"
    formal = read_jsonl(data / "human_classic_90.jsonl")
    candidates = read_jsonl(local / "rq1_candidate_texts.jsonl")
    held_out = {
        work_key(row)
        for path in (
            data / "matched_external_human.jsonl",
            data / "matched_external_round2_human.jsonl",
            local / "rq3_holdout_human.jsonl",
        )
        for row in read_jsonl(path)
    }
    with (data.parent / "results/mvp_unseen_authors/sample_manifest.csv").open(encoding="utf-8") as file:
        held_out.update(work_key(row) for row in csv.DictReader(file))

    corrections = {row["sample_id"]: row for row in read_jsonl(data / "human_scan_collation_verified.jsonl")}
    old_passages = {}
    for row in formal:
        for index, passage in enumerate(human_samples(row), start=1):
            correction = corrections.get(f"{row['doc_id']}#{index}")
            if correction:
                old_passages[(row["doc_id"], passage)] = correction

    review_path = local / "rq1_human_120_collation.jsonl"
    reviews = {}
    if review_path.exists():
        for review in read_jsonl(review_path):
            review_id = review["sample_id"]
            if review_id in reviews:
                raise ValueError(f"Duplicate central passage review: {review_id}")
            reviews[review_id] = review

    output = []
    used = set()
    for author in AUTHORS:
        count = 0
        for row in formal + candidates:
            key = work_key(row)
            if key[0] != author or key in used or key in held_out:
                continue
            passages = list(chunks(row["text"]))
            if not passages:
                continue
            index = len(passages) // 2
            passage = passages[index]
            doc_id = row.get("doc_id", f"{author}/{row['title']}")
            correction = old_passages.get((doc_id, passage))
            if correction:
                passage = correction["text"]
            sample_id = f"rq1-120/{doc_id}#central"
            review = reviews.pop(sample_id, None)
            if review:
                if sha256(passage.encode()).hexdigest() != review["original_segment_sha256"]:
                    raise ValueError(f"Original segment changed: {sample_id}")
                passage = review["text"]
                correction = {**review, "status": "已依出版掃描逐字校對"}
            if not 300 <= length(passage) <= 500:
                raise ValueError(f"Central passage outside range for {doc_id}")
            output.append(dict(
                sample_id=sample_id,
                doc_id=doc_id,
                label=author,
                source_type="human",
                title=row["title"],
                source_url=row["source_url"],
                source_revision=row.get("source_revision", ""),
                source_text_sha256=row.get("text_sha256", ""),
                scan_url=(correction or {}).get("scan_url", row.get("source_scan_url", "")),
                scan_pdf_pages=(correction or {}).get("pdf_pages", ""),
                scan_printed_start_page=row.get("source_scan_printed_start_page", ""),
                scan_printed_pages=(review or {}).get("printed_pages", ""),
                review_notes=(review or {}).get("review_notes", ""),
                central_index=index + 1,
                eligible_segments=len(passages),
                effective_characters=length(passage),
                review_status=correction["status"] if correction else
                    "中央段未沿用已校對段，待覆核" if "doc_id" in row else row["review_status"],
                text=passage,
            ))
            used.add(key)
            count += 1
            if count == PER_AUTHOR:
                break
        if count != PER_AUTHOR:
            raise ValueError(f"{author} has only {count} eligible works")
    if reviews:
        raise ValueError(f"Unmatched central passage reviews: {sorted(reviews)}")
    if len({row["text"] for row in output}) != len(output):
        raise ValueError("Duplicate passage text")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args()
    rows = prepare(args.data)
    out = args.data / "local_corpus_expansion"
    with (out / "rq1_human_120_segments.jsonl").open("w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")
    fields = [key for key in rows[0] if key != "text"]
    with (out / "rq1_human_120_manifest.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(dict(Counter(row["label"] for row in rows)))
    print("Characters:", min(row["effective_characters"] for row in rows),
          "to", max(row["effective_characters"] for row in rows))
    print("Publication-collated passages:", sum(bool(row["scan_pdf_pages"]) for row in rows))


if __name__ == "__main__":
    main()
