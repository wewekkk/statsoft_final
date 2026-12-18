"""Evaluate human versus AI on revised corpora with source-linked prompt folds."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from evaluate_rq1_six_authors import first_300_characters, nearest_sentence_boundary
from evaluate_rq2_passages import read_csv
from features import extract, length
from prepare_human_120 import read_jsonl
from run import select_folds, write_csv


def main():
    out = Path("results/rq3_internal")
    development = [r for r in read_csv(Path("data/human_rq1_rq3_split.csv"))
                   if r["assignment"] == "rq1_development"]
    works = {r["title"]: r["doc_id"] for r in development}
    if len(development) != 90 or len(works) != 90:
        raise ValueError("Expected 90 development works with unique titles.")
    section_manifest = read_csv(Path("data/rq1_passage_manifest.csv"))
    human_central = {r["sample_id"] for r in section_manifest if r["position"] == "central"}
    ai_manifest = read_csv(Path("results/rq2_passages/passage_manifest.csv"))
    ai_central = {r["sample_id"] for r in ai_manifest if r["position"] == "central"}

    prompt_groups, human_groups, links = {}, {}, []
    for prompt in json.loads(Path("data/prompts_human_ai_essays.json").read_text(encoding="utf-8")):
        prompt_id = prompt["prompt_id"]
        group = f"prompt/{prompt_id}"
        prompt_groups[group] = group
        for title in prompt["human_reference"].split("、"):
            doc_id = works[title]
            if doc_id in human_groups:
                raise ValueError(f"Repeated reference requires merging linked prompt groups: {doc_id}")
            human_groups[doc_id] = group
            links.append(dict(prompt_id=prompt_id, title=title, human_doc_id=doc_id, group_id=group))
    if len(prompt_groups) != 30:
        raise ValueError("Expected 30 prompt groups.")

    human = read_csv(Path("results/rq1_six_authors/features_matrix.csv"))
    ai = read_csv(Path("results/rq2_passages/up_to_three/features_matrix.csv"))
    if (len(human) != 253 or len(ai) != 270
            or {r["doc_id"] for r in human} != set(works.values())
            or len({r["doc_id"] for r in ai}) != 90):
        raise ValueError("Unexpected input corpus.")
    for row in human:
        row["group_id"] = human_groups.get(row["doc_id"], f"work/{row['doc_id']}")
    if {row["group_id"] for row in ai} != prompt_groups.keys():
        raise ValueError("AI features do not cover the linked prompts.")
    full = human + ai
    central_ids = human_central | ai_central
    central = [r for r in full if r["sample_id"] in central_ids]
    if Counter(r["source_type"] for r in central) != {"human": 90, "ai": 90}:
        raise ValueError("Expected 90 central segments per class.")
    y = np.array([r["source_type"] for r in central])
    groups = np.array([r["group_id"] for r in central])
    splits = select_folds(np.zeros((len(y), 1)), y, groups, 5, set(y))
    if not splits or len(splits) != 5:
        raise ValueError("Cannot build five linked folds.")
    assignments = {}
    for fold, (_, test) in enumerate(splits, 1):
        assignments.update({g: fold for g in groups[test]})

    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "prompt_work_links.csv", links)
    write_csv(out / "linked_folds.csv", [dict(group_id=g, fold=f) for g, f in sorted(assignments.items())])
    human_texts = {
        r["sample_id"]: r["text"]
        for r in read_jsonl(Path("data/local_corpus_expansion/rq1_passages.jsonl"))
    }
    if human_texts.keys() != {r["sample_id"] for r in human}:
        raise ValueError("Human passages must match the existing feature matrix.")
    variants = {"central": central, "multi": full}
    for version in ("fixed_300", "sentence_boundary"):
        ai_path = Path("results/rq2_passages") / version
        ai_rows = read_csv(ai_path / "features_matrix.csv")
        identity = ("sample_id", "doc_id", "label", "group_id", "source_type")
        ai_keys = {tuple(r[k] for k in identity) for r in ai}
        if len(ai_rows) != len(ai) or {tuple(r[k] for k in identity) for r in ai_rows} != ai_keys:
            raise ValueError(f"AI samples changed in {version}.")
        audit = read_csv(ai_path / "length_audit.csv")
        shortened = []
        for row in human:
            text = human_texts[row["sample_id"]]
            if length(text) < 300:
                raise ValueError(f"Insufficient length: {row['sample_id']}.")
            if version == "fixed_300":
                prefix, status = first_300_characters(text), "fixed_300"
            else:
                prefix, status = nearest_sentence_boundary(text)
            shortened.append(dict(row, **extract(prefix)[1]))
            audit.append(dict(sample_id=row["sample_id"], original_length=length(text),
                              truncated_length=length(prefix), status=status))
        (out / version).mkdir(exist_ok=True)
        write_csv(out / version / "length_audit.csv", audit)
        variants[version] = shortened + ai_rows
    for version, rows in variants.items():
        target = out / version
        target.mkdir(exist_ok=True)
        matrix = target / "features_matrix.csv"
        write_csv(matrix, rows)
        subprocess.run([
            sys.executable, str(Path(__file__).with_name("evaluate_authorship.py")), str(matrix),
            "--out", str(target), "--task", "human-ai", "--sentence-length-baseline",
            "--fold-map", str(out / "linked_folds.csv"), "--save-coefficients",
        ], check=True)
        results = read_csv(target / "model_predictions.csv")
        counts, documents = [], []
        for model in dict.fromkeys(r["model"] for r in results):
            entries = [r for r in results if r["model"] == model]
            by_doc = defaultdict(list)
            for row in entries:
                by_doc[row["doc_id"]].append(row)
            model_docs = []
            for doc_id, parts in sorted(by_doc.items()):
                ai_prob = np.mean([float(row["prob_ai"]) for row in parts])
                model_docs.append(dict(model=model, doc_id=doc_id, fold=parts[0]["fold"],
                                       actual=parts[0]["actual"], predicted="ai" if ai_prob >= .5 else "human",
                                       prob_ai=ai_prob))
            documents.extend(model_docs)
            for unit, predictions in (("segment", entries), ("document", model_docs)):
                for label in ("ai", "human"):
                    actual = [row for row in predictions if row["actual"] == label]
                    correct = sum(row["predicted"] == label for row in actual)
                    counts.append(dict(model=model, unit=unit, label=label, total=len(actual),
                                       correct=correct, recall=correct / len(actual)))
        write_csv(target / "class_scores.csv", counts)
        write_csv(target / "document_predictions.csv", documents)


if __name__ == "__main__":
    main()
