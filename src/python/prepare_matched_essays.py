"""Restore the matched external test corpus from its AI input and human source pages."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re

from bs4 import BeautifulSoup


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("html_directory", type=Path, help="Saved source HTML named M01.html through M03.html")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    ai_by_pair = {row["pair_id"]: row for row in read_rows(Path("data/matched_external_ai.jsonl"))}
    restored = []
    for row in read_rows(Path("data/matched_external_human.jsonl")):
        pair = row["pair_id"]
        page = (args.html_directory / f"{pair}.html").read_bytes()
        revision = re.search(rb'"wgRevisionId":(\d+)', page)
        if revision is None or revision[1].decode() != row["source_revision"]:
            parser.error(f"{pair}: source revision differs from the manifest")
        body = BeautifulSoup(page, "html.parser").select_one(".mw-parser-output")
        if body is None:
            parser.error(f"{pair}: cannot locate the source article")
        paragraphs = []
        for element in body.find_all("p", recursive=False):
            for note in element.select("sup.reference, .mw-editsection"):
                note.decompose()
            paragraph = re.sub(r"\(編註：[^()]*\)", "", element.get_text().strip())
            if paragraph and paragraph != "八月七日。":
                paragraphs.append(paragraph)
        text = "\n\n".join(paragraphs)
        if sha256(text.encode()).hexdigest() != row.pop("text_sha256"):
            parser.error(f"{pair}: extracted article differs from the original snapshot")
        restored.extend(({**row, "text": text}, ai_by_pair[pair]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in restored),
                        encoding="utf-8")


if __name__ == "__main__":
    main()
