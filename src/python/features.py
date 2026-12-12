import argparse
import json
import re
from collections import Counter

import jieba
import numpy as np

PUNCTUATION = {
    "comma": r"[，,]", "period": r"。|(?<!\d)\.|\.(?!\d)",
    "exclamation": r"[！!]", "question": r"[？?]", "semicolon": r"[；;]",
    "colon": r"[：:]", "enumeration": "、", "dash": r"—+|─+|--+",
    "ellipsis": r"…+|\.{3,}",
}
MARKS = re.compile("|".join(f"(?P<{key}>{PUNCTUATION[key]})" for key in (
    "ellipsis", "dash", "comma", "period", "exclamation", "question",
    "semicolon", "colon", "enumeration"
)))
SENTENCES = re.compile(r"…+|\.{3,}|[。！？!?]|(?<!\d)\.|\.(?!\d)")
FUNCTION_WORDS = ("的", "了", "著", "而", "但", "與", "或", "然而", "因此", "此外", "總而言之")
FUNCTION_PATTERN = re.compile("|".join(sorted(FUNCTION_WORDS, key=len, reverse=True)))


def length(text):
    return sum(char.isalnum() for char in text)


def english_words(text):
    return [word for token in text.split()
            if (word := re.sub(r"^[^\w]+|[^\w]+$", "", token.lower())) and length(word)]


def english_word_count(text):
    return len(english_words(text))


def section_lengths(text, pattern=MARKS, *, count_units=length):
    start = 0
    lengths = []
    for mark in pattern.finditer(text):
        lengths.append(count_units(text[start:mark.start()]))
        start = mark.end()
    lengths.append(count_units(text[start:]))
    return [size for size in lengths if size]


def extract(text, *, english=False):
    count_units = english_word_count if english else length
    sizes = section_lengths(text, count_units=count_units)
    count = english_word_count(text) if english else sum(sizes)
    if not count:
        return sizes, {}, "沒有可計數的文字或數字"
    freq = Counter(min(size, 5) for size in sizes)
    mean = float(np.mean(sizes))
    sd = float(np.std(sizes))
    tokens = Counter(english_words(text)) if english else Counter(
        token.lower() for token in jieba.cut(text, HMM=False) if length(token)
    )
    token_count = sum(tokens.values())
    function_counts = Counter(FUNCTION_PATTERN.findall(text))
    punctuation_counts = Counter(mark.lastgroup for mark in MARKS.finditer(text))
    result = {f"section_ratio_{i}": freq[i] / len(sizes) for i in range(1, 6)}
    result.update(
        mean_section_length=mean,
        mean_sentence_length=float(np.mean(section_lengths(text, SENTENCES, count_units=count_units))),
        section_sd=sd,
        section_iqr=float(np.percentile(sizes, 75) - np.percentile(sizes, 25)),
        section_skew=float(np.mean(((np.array(sizes) - mean) / sd) ** 3)) if sd else 0.0,
        burstiness=float(np.mean(np.abs(np.diff(sizes)))) if len(sizes) > 1 else 0.0,
        ttr=len(tokens) / token_count if tokens else 0.0,
        hapax_ratio=sum(n == 1 for n in tokens.values()) / token_count if tokens else 0.0,
    )
    result.update({f"punct_{key}_per100": punctuation_counts[key] * 100 / count for key in PUNCTUATION})
    result.update({f"func_{key}_per100": function_counts[key] * 100 / count for key in FUNCTION_WORDS})
    return sizes, result, "ok" if punctuation_counts else "無切分標點，全文視為一小節"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("text")
    sizes, features, status = extract(parser.parse_args().text)
    print(json.dumps(dict(section_lengths=sizes, features=features, status=status), ensure_ascii=False, indent=2))
