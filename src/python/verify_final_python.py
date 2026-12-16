"""Rebuild the formal feature tables and five-fold results in a temporary directory."""

import csv
from math import isclose
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]


def run(script, *args):
    subprocess.run([sys.executable, f"src/python/{script}", *map(str, args)],
                   cwd=ROOT, check=True)


def same_value(left, right):
    if left == right:
        return True
    try:
        return isclose(float(left), float(right), rel_tol=1e-8, abs_tol=1e-10)
    except ValueError:
        return False


def check_csv(actual, reference):
    with actual.open(encoding="utf-8", newline="") as new_file, reference.open(
        encoding="utf-8", newline=""
    ) as reference_file:
        new, expected = list(csv.reader(new_file)), list(csv.reader(reference_file))
    if len(new) != len(expected):
        raise ValueError(f"{reference.name}: row count differs")
    for number, (row, expected_row) in enumerate(zip(new, expected), 1):
        if len(row) != len(expected_row) or any(
            not same_value(left, right) for left, right in zip(row, expected_row)
        ):
            raise ValueError(f"{reference.relative_to(ROOT)}: CSV row {number} differs")
    print(f"OK {reference.relative_to(ROOT)} ({len(new) - 1} data rows)", flush=True)


def main():
    with TemporaryDirectory(prefix="stylometry-final-") as directory:
        work = Path(directory)
        features = work / "features"
        run("run.py", "data/human_classic_90.jsonl",
            "data/ai_chatgpt_essays_samples.jsonl", "data/ai_claude_essays_samples.jsonl",
            "data/ai_gemini_essays_samples.jsonl", "--human-collation",
            "data/human_scan_collation_verified.jsonl", "--features-only", "--out", features)
        for name in ("features_matrix.csv", "features_matrix_r.csv", "section_lengths.csv"):
            check_csv(features / name, ROOT / "results/collated_stylometry" / name)
        for task, reference in (
            ("authors", "collated_authorship"),
            ("llm", "final_llm_attribution"),
            ("human-ai", "collated_human_ai"),
        ):
            output = work / task
            run("evaluate_authorship.py", features / "features_matrix.csv",
                "--task", task, "--out", output)
            for name in ("metrics.csv", "fold_metrics.csv", "model_predictions.csv",
                         "confusion_matrix.csv"):
                check_csv(output / name, ROOT / "results" / reference / name)


if __name__ == "__main__":
    main()
