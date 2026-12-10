# svlang

[![Version](https://img.shields.io/badge/version-0.3.2-blue)](https://github.com/yeager/svlang/releases/tag/v0.3.2)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.10+-blue)

## Beskrivning

svlang är ett kommandoradsverktyg för svensk språkgranskning i
översättningsflöden. Det erbjuder ordkontroll, frekvensuppslag, skrivregler och
heuristisk kontroll av hur naturlig en mening verkar. Verktyget ger snabb
återkoppling, men ersätter inte språkgranskning i sitt sammanhang.

## Funktioner

- `check` kontrollerar ord mot de medföljande svenska lexikonen och, när det
  finns, Hunspells svenska ordlista. PO-, JSON-, Fluent-, Qt TS-, TypeScript-
  och TSX-resurser granskas med måltexten utan nycklar eller kodsyntax.
- `freq` visar förekomst i den uppskattade frekvenslistan.
- `skrivregler` hittar vanliga formella skrivregelavvikelser.
- `natural` ger heuristiska signaler om formuleringar som kan behöva ses över.
- `synonyms` söker i den medföljande Swesaurus-datan och visar källbelagda
  synonymkandidater med betydelser och gradvärden.
- `svengelska` (även `sv`) och `check` hittar möjliga svengelska uttryck.
- `consistency` jämför återkommande översättningar i PO- och Qt TS-kataloger.
- `compound` föreslår möjliga särskrivningar av sammansatta ord.
- `lookup` söker svenska uppslagsord i Folkets lexikon (svenska–engelska).
- `lix` räknar ut LIX-värdet för en text.

## Installation

### Debian/Ubuntu

Installera Debianpaketet från den senaste
[GitHub-utgåvan](https://github.com/yeager/svlang/releases/latest). För version
0.3.2:

```bash
curl -LO https://github.com/yeager/svlang/releases/download/v0.3.2/svlang_0.3.2-1_all.deb
sudo apt install ./svlang_0.3.2-1_all.deb
```

### Fedora/RHEL
```bash
sudo dnf config-manager addrepo --from-repofile=https://yeager.github.io/rpm-repo/yeager.repo
sudo dnf makecache
sudo dnf install svlang
```

### Senaste utgåva

[svlang 0.3.2](https://github.com/yeager/svlang/releases/tag/v0.3.2) är den
senaste utgåvan. Den lägger bland annat till Swesaurus-baserad synonymuppslagning
och förbättrar stavnings- och svengelskkontrollerna. GitHub-utgåvan innehåller
också Debianpaketet
[`svlang_0.3.2-1_all.deb`](https://github.com/yeager/svlang/releases/download/v0.3.2/svlang_0.3.2-1_all.deb).

PyPI och GitHub-utgåvan uppdateras när en version släpps. APT- och RPM-förråden
publiceras separat och kan därför ha en äldre version. Kontrollera paketversionen
i respektive förråd om du installerar med `apt` eller `dnf`.

### pip
```bash
pip install svlang
```

Uppgradera en befintlig installation med `pip install --upgrade svlang`.

## Bygg från källkod

```bash
git clone https://github.com/yeager/svlang
cd svlang
pip install -e .
```

## Användning

Kontrollera svensk text:
```bash
svlang check --file text.txt
```

TypeScript-resurser kan granskas direkt. svlang läser strängar ur vanliga
översättningsfunktioner, översättningsobjekt och synlig TSX-text, och hoppar
över kommentarer, nycklar och annan kodsyntax. Qt Linguist-filer med ändelsen
`.ts` känns igen som XML-kataloger och granskas från sina översättningar.
Installera TypeScript-tillägget när du behöver analysera TypeScript- eller
TSX-källkod:

```bash
pip install 'svlang[typescript]'
svlang skrivregler --file src/locales/sv.ts
svlang check --file src/components/Settings.tsx
```

Kontrollera svenska skrivregler:
```bash
svlang skrivregler --file file.txt

# Visa hela stilpolicyn och manuella granskningspunkter
svlang skrivregler --style-guide
```

Kontrollera språklig naturlighet (heuristik, inte en fullständig grammatikkontroll):
```bash
svlang natural --text "Det här är en svensk mening."
```

Hitta synonymer och alternativa ord:
```bash
svlang synonyms glad
svlang synonyms glad --limit 50 --min-degree 80
svlang --json synonyms glad
```

`synonyms` kan också köras som `syn` eller `synonymer`. `--limit` begränsar
antalet förslag (standard: 20), och `--min-degree` filtrerar på Swesaurus
källans gradvärde (standard: 0). Exempelvis ger `--min-degree 80` bara
kandidater vars högsta registrerade gradvärde är minst 80. Värdet är inte en
sannolikhet eller ett mått på hur väl ordet passar i en viss mening.

Med `--json` får varje förslag källor, gradvärden och kopplade betydelse-ID:n,
vilket kan vara användbart i skript:

```bash
svlang --json synonyms glad --limit 2
```

Resultaten är direkta, betydelsekopplade kandidater från Swesaurus; verktyget
utökar inte automatiskt sökningen genom kedjor av synonymer och ändrar aldrig
text. Granska betydelse, ton och sammanhang innan du väljer ett alternativ.

Fler kommandon:
```bash
svlang svengelska --file translations.po
svlang consistency translations.po other-translations.po
svlang compound "användar gränssnitt"
svlang lookup hus
svlang lookup --reverse computer
svlang lookup --search över --limit 50
svlang lix --file text.txt
```

`consistency` jämför återkommande källsträngar i flera PO- eller Qt TS-filer.
`lookup` söker i Folkets lexikon; använd `--reverse` för engelska till svenska
och `--search` för prefixsökning. `compound` undersöker om ett särskrivet
uttryck kan vara ett sammansatt ord.

Synonymförslagen kommer från Swesaurus, ett svenskt semantiskt lexikon med
betydelseberoende och ibland ungefärliga samband. `degree` och källkoder visas
från datakällan; gradvärdet är inte en sannolikhet. Kontrollera alltid om ordet
passar den aktuella betydelsen, tonen och meningen. Verktyget byter aldrig ut
ord automatiskt.

Visa hjälp och alla alternativ:
```bash
svlang --help
man svlang
```

## Frekvens och stavningskontroll

`check` kontrollerar båda de medföljande svenska lexikonen innan ett ord som
saknas i frekvenslistan markeras. Om `hunspell` och dess `sv_SE`-ordlista är
installerade kontrolleras även böjda former där. Utan dem fungerar de
medföljande lexikonen fortfarande, men den morfologiska täckningen är mindre.

För PO-, Qt TS-, JSON- och Fluent-kataloger kontrolleras översättningarna;
källsträngar och nycklar används inte som svensk måltext. TypeScript- och TSX-
stöd kräver tilläggsberoendena som installeras med `pip install
'svlang[typescript]'`. Fluent-filer kräver paketet `fluent.syntax`, som ingår i
standardinstallationens beroenden.

Frekvenslistan är en uppskattning byggd av vanliga ord och en ordlista, inte
uppmätta korpusfrekvenser. `freq` visar bara förekomst i den listan;
`found: false` betyder inte att ordet är felstavat. Frekvensförslag är råd och
gör inte ensamma att `check` avslutas med status 1.

## Gemensam språkgranskning

Använd `svlang` tillsammans med [l10n-lint](https://github.com/yeager/l10n-lint),
[hunspell-sv](https://github.com/yeager/hunspell-sv),
[swedish-foss-terminology](https://github.com/yeager/swedish-foss-terminology) och
[swedish-tm](https://github.com/yeager/swedish-tm). Kör först katalog- och
platshållarkontroller, sedan stavning och skrivregler. Kontrollera därefter
varje varning mot källtext, gränssnittskontext och projektets terminologi.

`skrivregler` kontrollerar mekaniskt sådant som kan avgöras utan sammanhang:
komma omedelbart före `och` enligt projektets policy, mellanslag före svensk
skiljeteckning, svenska citattecken, utelämningstecknet `…`, mellanrum före
procenttecken, tusentalsgruppering, tankstreck i talintervall och tankstreck
i löpande svensk text. Använd normalt kolon, komma eller parentes i stället
för tankstreck. Behåll det bara när originalets syntax eller layout måste
bevaras och kontrollera då alltid källsträngen.
[Stilpolicyn](docs/swedish-style-guide.md) beskriver kontrollerna och de
regler som alltid måste granskas manuellt, exempelvis tilltal, betydelse,
register och tvetydiga termer. En text före `|` i en Crowdin-nyckel är
kontextmetadata och får inte läcka in i den synliga svenska översättningen.

## Terminologikällor

För IT-terminologi använder svlangs projektriktlinjer [Computer Swedens
IT-ord](https://it-ord.computersweden.se/) som första referenskälla. För annan
terminologi och allmän svenska används [SAOL, SO och
SAOB](https://svenska.se/), [TEPA](https://termipankki.fi/tepa/sv/),
[IATE](https://iate.europa.eu/home), [Rikstermbanken](https://www.rikstermbanken.se/)
och [ISOF:s vägledning om fackspråk och terminologi](https://www.isof.se/svenska-spraket/facksprak-och-terminologi).
De används som referenskällor. svlang samlar inte in eller återdistribuerar deras innehåll.

Synonymdata bygger på [Swesaurus från Språkbanken](https://spraakbanken.se/en/resources/swesaurus),
utgiven under [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/).
Den medföljande datamängden är importerad från Swesaurus-versionen
2017-09-19. Den innehåller 26 413 direkta, betydelsekopplade relationer av
typen `syn` mellan 13 440 lexikala enheter. En enhet är ett uppslagsord, inte
nödvändigtvis ett unikt ord: samma ord kan förekomma i flera betydelser.
Källkod, källans gradvärde och betydelse-ID:n följer med varje förslag.
Gradvärdet är inte en sannolikhet och förslagen är kandidater, inte en garanti
att orden passar i sammanhanget. Kommandot ersätter aldrig ord automatiskt.

Uppdatera ordlistan med `python scripts/import_swesaurus.py`; skriptet hämtar
originalet från Språkbanken och skriver ut dess SHA-256 i datamaterialet.

## Utveckling

```bash
python -m pip install -e '.[dev]'
python -m pytest
```

Tester simulerar tillgänglig och otillgänglig Hunspell. Systemordlistor krävs inte för att köra sviten.

## Översättning

Översättningar hanteras på Transifex: https://app.transifex.com/danielnylander/svlang/

Språk som stöds: svenska, danska, tyska, spanska, finska, franska, italienska, norskt bokmål, nederländska, polska och portugisiska (Brasilien)

Bidrag välkomnas!

## Changelog

- **0.3.2**: Lägger till Swesaurus-baserad synonymuppslagning med källor,
  betydelse-ID:n och gradvärden; förbättrar svengelska- och stavningsregler.
- **0.3.1**: Markerar `plugin` som svengelska och föreslår `insticksmodul`.
- **0.3.0**: Läser svenska målsträngar ur TypeScript och TSX samt Qt Linguist.

- **0.2.9**: Tolkar den dokumenterade CLI-metavariabeln `?` utan falsk interpunktionsvarning.

- **0.2.8**: Markerar tankstreck i löpande svensk text och dokumenterar när
  originalets struktur måste bevaras.
- **0.2.7**: Lägger till den dokumenterade svenska stilpolicyn och typografikontroller.
- **0.2.6**: Markerar felaktiga mellanslag vid skiljetecken och tre ASCII-punkter.
- **0.2.5**: Markerar kommatecken omedelbart före `och` i svenska översättningar.
- **0.2.2**: Accepterar både `iväg` och `i väg` i skrivregelkontroller enligt Svensk ordbok.
- **0.2.1**: Dokumenterar Computer Swedens IT-ord som första terminologikälla för IT-termer.
- **0.2.0**: Stabil version med utökat stöd för svenska.
- **0.1.x**: Första utveckling och grundläggande NLP-funktioner.

## Licens

MIT

## Upphovsperson

Daniel Nylander (daniel@danielnylander.se)

## English reference

svlang is a command-line helper for Swedish localization review. Use `check` for
word-list and Hunspell-backed spelling signals, `freq` for frequency lookups,
`skrivregler` for mechanical style checks, and `natural` for heuristic wording
signals. PO, Qt TS, JSON, Fluent, TypeScript and TSX resources are analyzed
using translated or user-visible text, excluding identifiers and code syntax.
Run `svlang skrivregler --style-guide` for the complete policy.

Other commands include `svengelska` for possible anglicisms, `consistency` for
repeated translations in PO and Qt TS catalogs, `compound` for possible split
compound words, `lookup` for Swedish-English dictionary entries, and `lix` for
the LIX readability index. TypeScript and TSX parsing needs the optional
`typescript` extra. Fluent support uses the `fluent.syntax` dependency.

Use it with l10n-lint, hunspell-sv, swedish-foss-terminology and swedish-tm.
Automatic checks cover punctuation spacing, Swedish quotation marks,
percentages, digit grouping and numeric ranges. A single ellipsis character is
an optional typographic alternative to three dots. Commas before `och` and
dashes are assessed in context. Meaning, tone, register and context-specific
terminology remain manual review tasks. A Crowdin
prefix before `|` is metadata and must not appear in the visible Swedish translation.
