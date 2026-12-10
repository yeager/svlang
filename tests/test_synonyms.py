"""Tests for the Swesaurus-backed synonym suggestions."""

import importlib.util
import json
from pathlib import Path

from svlang.cli import main
from svlang.checkers.synonyms import SwedishSynonyms


def test_lookup_preserves_sources_and_sense_pairs(tmp_path):
    data = tmp_path / "synonyms.tsv"
    data.write_text(
        "# test fixture\n"
        "word\tsynonym\tsource\tdegree\tword_sense\tsynonym_sense\n"
        "hund\tjycke\twiktionary\t100\thund..1\tjycke..1\n"
        "hund\tvoffsing\tfsl\t80\thund..1\tvoffsing..1\n",
        encoding="utf-8",
    )
    lexicon = SwedishSynonyms(data)

    results = lexicon.lookup("Hund")

    assert [item.word for item in results] == ["jycke", "voffsing"]
    assert results[0].degrees == (100,)
    assert results[0].sources == ("wiktionary",)
    assert results[0].sense_pairs == (("hund..1", "jycke..1"),)
    assert [item.word for item in lexicon.lookup("voffsing")] == ["hund"]
    assert [item.word for item in lexicon.lookup("hund", min_degree=90)] == ["jycke"]


def test_bundled_synonym_resource_has_expected_coverage():
    lexicon = SwedishSynonyms()

    assert lexicon.word_count >= 13_000
    assert lexicon.relation_count >= 49_000
    assert any(item.word == "munter" for item in lexicon.lookup("glad", limit=100))


def test_cli_json_exposes_relation_evidence_and_senses(capsys):
    assert main(["--json", "synonyms", "glad", "--limit", "1"]) == 0
    result = json.loads(capsys.readouterr().out)

    assert result["source"] == "Swesaurus / Språkbanken (CC-BY-4.0)"
    assert result["results"][0]["evidence"]
    assert len(result["results"][0]["sense_pairs"][0]) == 2


def test_importer_keeps_only_direct_synonym_relations():
    script = Path(__file__).parents[1] / "scripts/import_swesaurus.py"
    spec = importlib.util.spec_from_file_location("import_swesaurus", script)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    xml = b'''<LexicalResource><Lexicon>
      <LexicalEntry><Lemma/><Sense id="hund..1">
        <SenseRelation targets="jycke..1"><feat att="label" val="syn"/><feat att="source" val="test"/><feat att="degree" val="100"/></SenseRelation>
        <SenseRelation targets="katt..1"><feat att="label" val="iu"/><feat att="source" val="test"/><feat att="degree" val="100"/></SenseRelation>
      </Sense></LexicalEntry>
      <LexicalEntry><Lemma/><Sense id="jycke..1"/></LexicalEntry>
      <LexicalEntry><Lemma/><Sense id="katt..1"/></LexicalEntry>
    </Lexicon></LexicalResource>'''

    rows, digest = module.parse_swesaurus(xml)

    assert rows == [("hund", "jycke", "test", "100", "hund..1", "jycke..1")]
    assert len(digest) == 64
