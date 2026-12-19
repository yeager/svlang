# Changelog

## Ej utgivet

- Ersätt den alfabetiska utfyllnaden i frekvenslistan med uppmätta frekvenser i svenska programtexter.
- Rätta skattefria i Folkets lexikon och tillämpa Språkrådets regel för tre lika konsonanter även på fjärresurs och dörregel. Upprepade vokaler får en separat granskningsfråga.
- Lägg till 157 svenska fackord och sammansättningar i ordlistan för frekvensanalys och sammansättningar.
- Sluta flagga den korrekta svenska ordgruppen `sprit`, `spriten`, `spritens` och `spritar` som svengelska, men fortsätt flagga `sprite` i Godot-grafiktermer.

## 0.3.5 - 2026-12-16

- Ignore triple-consonant warnings inside reStructuredText inline-code literals,
  including double-backtick code spans used in translation files.
- Ignore literal `hotkey.*` program identifiers in anglicism checks so words
  embedded in game shortcut IDs are not mistaken for Swedish prose.

## 0.3.4 - 2026-12-11

- Förtydliga README med installations-, CLI- och synonymdokumentation.

## 0.3.3 - 2026-12-11

- Mask interpolation placeholders in PO analysis so code variable names do not trigger Swedish spelling or anglicism warnings.
- Document the Swesaurus-backed synonym command in the English README reference.

## 0.3.2 - 2026-12-10

- Ignore Transifex/XLIFF code placeholders and protected URLs or technical standard names in anglicism checks.
- Apply ISOF’s rule for three identical consonants and preserve the reviewed `fjärrresurs` word family as an explicit exception.

- Treat `skipa` as established Swedish rather than an anglicism; it is valid in phrases such as `skipa rättvisa`.
- Add a Swesaurus-backed `synonyms` command with direct synonym relations,
  preserved source codes, source degree values, and sense identifiers. The
  imported data is attributed under CC-BY-4.0; output is explicitly described
  as context-dependent candidates.

- Flag Godot graphics terms such as `sprite`, `tween`, `mesh`, `lightmap`, `skinning`, and `vertex` in Swedish prose, with reviewed Swedish suggestions; preserve CamelCase engine/API identifiers.
- Flag `community`, `editor`, and `asset` as English words in Swedish prose and suggest `gemenskap`, `redigerare`, and `tillgång`.
- Add regression tests for the new vocabulary and identifier exemptions.

## 0.3.1 - 2026-11-29

- Flag `plugin`, `plugins`, `plug-in` and `plug-ins` as English in Swedish prose and suggest `insticksmodul` or `insticksmoduler`. Remove `plugin` from the built-in Swedish word list and add regression tests. Technical identifiers and code are still preserved by localization review context.

## 0.3.0 - 2026-11-16

- Exempt mixed-case technical names with uppercase acronyms, such as `PPPoE`, from the three-identical-consonant warning; add regression coverage.
- Läser svenska målsträngar ur TypeScript-översättningsobjekt,
  översättningsanrop och synlig TSX-text.
- Skiljer TypeScript från Qt Linguist-filer med ändelsen `.ts` och granskar
  Qt-katalogernas översättningar i stället för XML-strukturen.

## 0.2.24 - 2026-11-09

- Respektera att interpunktionskontrollen är valfri i CLI:t.
- Undanta källstyrd maskinsyntax som `%s : %s` och `A : -A` från svenska
  kolonregler, utan att dölja felaktiga kolon i vanlig text.

## 0.2.23 - 2026-10-29

- Do not flag every comma before *och* or every em dash as an error; punctuation depends on context.
- Accept three dots as a valid ellipsis alongside the single-character form.
- Correct the Swedish number-range guidance to allow tankstreck and spaced hyphens.
- Document the reviewed scope and limits of automated Swedish writing checks.

## 0.2.22 - 2026-10-26

- Warn about repeated consonants in Swedish compounds and suggest corrections for known misspellings.

## 0.2.21 - 2026-10-25

- Package the current Swedish review toolkit for PyPI.
- Publish releases through GitHub Actions Trusted Publishing.
