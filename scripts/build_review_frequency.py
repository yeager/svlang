"""Rank Swedish word forms by occurrence across distinct reviewed targets."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import re
import subprocess
import unicodedata

DATA = Path(__file__).resolve().parents[1] / "src/svlang/data"
TOKEN = re.compile(r"(?<![\w-])[a-zåäöé]+(?![\w-])", re.I)
MASK = re.compile(r"https?://\S+|<[^>]*>|\{[^{}]*\}|`[^`]*`|%\S+|\S+@\S+|&\w+;")


def targets(root):
    with (root / "termbank-flat.csv").open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            yield row["source"], row["canonical"]
    for path in sorted((root / "reviewed/data").glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            yield row["source"], row["canonical"]


def corpus_counts(root):
    seen = set()
    counts = Counter()
    for source, target in targets(root):
        text = unicodedata.normalize("NFC", MASK.sub(" ", target))
        if text.casefold() in seen or source.casefold() == target.casefold():
            continue
        seen.add(text.casefold())
        unchanged = {word.lower() for word in TOKEN.findall(source)}
        for form in TOKEN.findall(text):
            word = form.lower()
            if word in unchanged or re.search(r"(.)\1\1", word):
                continue
            if len(word) == 1 and word not in {"i", "å", "ö"}:
                continue
            if not (form.islower() or form.istitle()):
                continue
            counts[word] += 1
    return counts


def rank(counts, dictionary):
    # Validate in lowercase, without the operator's personal dictionary.
    candidates = sorted((w for w in counts if counts[w] >= 2), key=lambda w: (-counts[w], w))
    result = []
    for pos in range(0, len(candidates), 5000):
        batch = candidates[pos:pos+5000]
        proc = subprocess.run(
            ["hunspell", "-d", str(dictionary.resolve()), "-p", "/dev/null", "-i", "UTF-8", "-l"],
            input="\n".join(batch)+"\n", text=True, capture_output=True, check=True,
        )
        if proc.stderr.strip():
            raise RuntimeError(proc.stderr)
        rejected = set(proc.stdout.splitlines())
        result.extend(word for word in batch if word not in rejected)
        if len(result) >= 10000:
            return result[:10000]
    raise ValueError("Färre än 10 000 belagda ordformer")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("termbank", type=Path)
    parser.add_argument("dictionary", type=Path)
    parser.add_argument("--output", type=Path, default=DATA / "sv_frequency_10k.txt")
    args = parser.parse_args()
    counts = corpus_counts(args.termbank)
    words = rank(counts, args.dictionary)
    args.output.write_text(
        "# Svenska ordformer i översatta programtexter, 2026-12-17\n"
        "# Fallande antal förekomster. Se docs/frekvensunderlag.md.\n"
        + "\n".join(words) + "\n", encoding="utf-8",
    )
    print(len(words), counts[words[0]], counts[words[-1]])


if __name__ == "__main__":
    main()
