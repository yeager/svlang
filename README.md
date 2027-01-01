# svlang

[![Version](https://img.shields.io/badge/version-0.3.8-blue)](https://github.com/yeager/svlang/releases/tag/v0.3.8)

## Overview

svlang is a command-line helper for Swedish localization review. Use `check` for
word-list and Hunspell-backed spelling signals, `freq` for frequency lookups,
`skrivregler` for mechanical style checks, and `natural` for heuristic wording
signals. PO, Qt TS, JSON, Fluent, TypeScript and TSX resources are analyzed
using translated or user-visible text, excluding identifiers and code syntax.
Run `svlang skrivregler --style-guide` for the complete policy.

Other commands include `svengelska` for possible anglicisms, `consistency` for
repeated translations in PO and Qt TS catalogs, `compound` for possible split
compound words, `lookup` for Swedish-English dictionary entries, `synonyms` for
Swesaurus-based synonym candidates, and `lix` for the LIX readability index.
Synonym results retain their source, sense identifiers and source degree
values. They are context-dependent suggestions, not confidence scores, and
svlang never replaces words automatically. TypeScript and TSX parsing needs
the optional `typescript` extra. Fluent support uses the `fluent.syntax`
dependency.

The bundled synonym data is a filtered snapshot of Språkbanken's Swesaurus
from 2017-09-19. It contains 26,413 direct, sense-linked synonym relations
covering 13,440 lexical entries (24,909 unique word pairs). This describes the
snapshot only; it is not a complete inventory of Swedish synonyms. See
[Frequency data](docs/frekvensunderlag.md) for the
source, license, checksum and update procedure.
It is a frozen source snapshot, not a continuously updated or fully verified
synonym dictionary; missing entries do not mean that no Swedish synonym
exists. Check candidates against current dictionaries or terminology sources
before using them in a translation.

Use it with l10n-lint, hunspell-sv, swedish-foss-terminology and swedish-tm.
Automatic checks cover punctuation spacing, Swedish quotation marks,
percentages, digit grouping and numeric ranges. A single ellipsis character is
an optional typographic alternative to three dots. Commas before `och` and
dashes are assessed in context. Meaning, tone, register and context-specific
terminology remain manual review tasks. A Crowdin
prefix before `|` is metadata and must not appear in the visible Swedish translation.

## Installation

Install with `python -m pip install --upgrade svlang`. For TypeScript and TSX
source analysis, install `svlang[typescript]`. Qt Linguist TS catalogs do not
require that extra. Install Hunspell and its sv_SE dictionary for optional
system spelling checks.

Debian and Fedora packages are available from the
[APT repository](https://github.com/yeager/debian-repo) and
[DNF repository](https://github.com/yeager/rpm-repo). Fedora packages are built
separately for Fedora 44, 45 and 46. See the [build instructions](packaging/README.md).

## Quick start

```bash
svlang check --file text.txt
svlang check --file translations.po
svlang svengelska --file translations.po
svlang skrivregler --file translations.po
svlang skrivregler --style-guide
svlang natural --text "Det här är en svensk mening."
svlang consistency translations.po other-translations.po
svlang compound "användar gränssnitt"
svlang lookup hus
svlang lookup --reverse computer
svlang synonyms glad --limit 50 --min-degree 80
svlang --json synonyms glad --limit 2
svlang lix --file text.txt
```

The `synonyms` degree is the source's relation value, not a probability.
Candidates are sorted by degree and then alphabetically. The JSON output includes
source and sense information. The tool does not rewrite text.

## Resources

See the [frequency data](docs/frekvensunderlag.md) and
[Swedish style guide](docs/swedish-style-guide.md) for scope and sources.

## Development

Clone the repository and install it with `python -m pip install -e .`.
See [packaging](packaging/README.md) for system package builds.

## Release 0.3.8

The Debian package installs the Python module in dist-packages and provides
`python3-svlang` for Ordverk. Fedora packages are built separately for Fedora
44, 45 and 46. See the [release](https://github.com/yeager/svlang/releases/tag/v0.3.8).

## Release 0.3.7

Avoid false anglicism warnings for sprit and build Fedora packages separately
for versions 44, 45 and 46. See the [release](https://github.com/yeager/svlang/releases/tag/v0.3.7).

## License

MIT. See [LICENSE](LICENSE).
