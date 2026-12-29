# Frequency data for Swedish software text

The December 17, 2026 list measures how often Swedish word forms appear in
[Swedish FOSS Terminology](https://github.com/yeager/swedish-foss-terminology).
It describes translated software interfaces. Rankings can differ from general Swedish.

The snapshot used 325,973 rows in `termbank-flat.csv` and 110,358 project
entries in `reviewed/data`. Identical target texts count once after masking
code, links and placeholders and normalizing case. Identical source and target
texts are excluded. Words also found in the source are excluded to reduce
untranslated words, which can also exclude valid Swedish words spelled alike.

The script counts word forms, skips acronyms and three identical consecutive
letters, and checks forms against the Swedish Hunspell dictionary without a
personal dictionary. It saves the 10,000 most frequent accepted forms, breaking
ties by Unicode order. Rank alone does not establish spelling or suitability.

To reproduce the snapshot with the repositories checked out next to svlang, run

```sh
python3 scripts/build_review_frequency.py ../swedish-foss-terminology ../hunspell-sv/sv_SE
```

The Swedish FOSS translation community and Daniel Nylander maintain the term
bank. See its source references and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
