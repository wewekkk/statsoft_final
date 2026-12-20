"""Validate held-out fold assignments against a trusted corpus manifest."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--task", choices=("authors", "llm", "human-ai"), required=True)
    parser.add_argument("--model", default="random_forest")
    args = parser.parse_args()

    key = "doc_id" if args.task == "authors" else "group_id"
    source = {"authors": "human", "llm": "ai", "human-ai": None}[args.task]
    try:
        manifest = [row for row in read_csv(args.manifest)
                    if source is None or row["source_type"] == source]
        expected = {row["sample_id"]: row[key] for row in manifest}
        if not expected or len(expected) != len(manifest) or not all(expected) or not all(expected.values()):
            parser.error("Manifest must contain unique, nonempty sample IDs and group IDs.")
        selected = [row for row in read_csv(args.predictions) if row["model"] == args.model]
        assignments = defaultdict(set)
        seen = set()
        folds = set()
        errors = []
        for row in selected:
            sample = row["sample_id"]
            fold = int(row["fold"])
            group = expected.get(sample)
            folds.add(fold)
            if sample in seen:
                errors.append(f"Duplicate prediction for {sample}.")
            seen.add(sample)
            if group is None:
                errors.append(f"Unknown sample {sample}.")
                continue
            if row[key] != group:
                errors.append(f"Group mismatch for {sample}.")
            assignments[group].add(fold)
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))

    missing = sorted(set(expected) - seen)
    if missing:
        errors.append(f"Missing samples: {', '.join(missing)}.")
    if folds != set(range(1, 6)):
        errors.append(f"Expected folds 1 through 5, found {sorted(folds)}.")
    split = {group: sorted(values) for group, values in sorted(assignments.items())
             if len(values) > 1}
    passed = not errors and not split
    print(json.dumps({
        "passed": passed, "task": args.task, "model": args.model,
        "samples": len(selected), "groups": len(assignments), "folds": sorted(folds),
        "split_groups": split, "errors": errors,
    }, ensure_ascii=False, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
