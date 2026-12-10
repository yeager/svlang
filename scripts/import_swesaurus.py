#!/usr/bin/env python3
"""Import direct Swedish synonym relations from Språkbanken's Swesaurus.

The output is derived from the upstream CC-BY-4.0 resource. Only relations
explicitly labelled ``syn`` are retained; relation source, degree and both
sense IDs are preserved so consumers can show provenance and ambiguity.
"""

from __future__ import annotations

import argparse
import hashlib
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path


SOURCE_URL = "https://svn.spraakbanken.gu.se/sb-arkiv/pub/lmf/swesaurus/swesaurus.xml"
OUTPUT = Path(__file__).parents[1] / "src/svlang/data/swedish_synonyms.tsv"


def _word(sense_id: str) -> str:
    return sense_id.rsplit("..", 1)[0].strip().lower()


def parse_swesaurus(xml_data: bytes) -> tuple[list[tuple[str, str, str, str, str, str]], str]:
    root = ET.fromstring(xml_data)
    sense_ids = {
        sense.attrib["id"]
        for sense in root.findall(".//LexicalEntry/Sense")
        if "id" in sense.attrib
    }
    rows: set[tuple[str, str, str, str, str, str]] = set()
    for sense in root.findall(".//LexicalEntry/Sense"):
        source_id = sense.attrib.get("id", "")
        source_word = _word(source_id)
        if not source_word:
            continue
        for relation in sense.findall("SenseRelation"):
            features = {
                feature.attrib.get("att"): feature.attrib.get("val", "")
                for feature in relation.findall("feat")
            }
            if features.get("label") != "syn":
                continue
            target_id = relation.attrib.get("targets", "")
            target_word = _word(target_id)
            if not target_word or target_id not in sense_ids or source_word == target_word:
                continue
            # Canonicalize the endpoints to de-duplicate reciprocal edges.
            left, right = sorted(((source_word, source_id), (target_word, target_id)))
            rows.add((left[0], right[0], features.get("source", "unknown"),
                      features.get("degree", ""), left[1], right[1]))
    return sorted(rows), hashlib.sha256(xml_data).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--input", type=Path, help="Use a previously downloaded Swesaurus XML file")
    args = parser.parse_args()
    if args.input:
        xml_data = args.input.read_bytes()
    else:
        request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "svlang synonym importer"})
        with urllib.request.urlopen(request, timeout=90) as response:
            xml_data = response.read()
    rows, digest = parse_swesaurus(xml_data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        stream.write("# Derived from Swesaurus, Språkbanken, CC-BY-4.0.\n")
        stream.write("# Citation: Språkbanken (2017), https://doi.org/10.23695/w5ww-x964\n")
        stream.write(f"# Source: {SOURCE_URL}\n# SHA-256: {digest}\n")
        stream.write("# Changes: kept direct relations labelled 'syn'; canonicalized reciprocal endpoints.\n")
        stream.write("word\tsynonym\tsource\tdegree\tword_sense\tsynonym_sense\n")
        for row in rows:
            stream.write("\t".join(row) + "\n")
    print(f"Wrote {len(rows):,} direct synonym-sense relations to {args.output}")
    print(f"Source SHA-256: {digest}")
    print(f"Distinct words: {len({word for row in rows for word in row[:2]}):,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
