# svlang

[![Version](https://img.shields.io/badge/version-0.3.7-blue)](https://github.com/yeager/svlang/releases/tag/v0.3.7)
![License](https://img.shields.io/badge/license-MIT-green)
![Python](https://img.shields.io/badge/python-3.10+-blue)

## Beskrivning

svlang är ett kommandoradsverktyg för svensk språkgranskning i
översättningsflöden. Det erbjuder ordkontroll, frekvensuppslag, skrivregler och
heuristisk kontroll av hur naturlig en mening verkar. Verktyget ger snabb
återkoppling, men ersätter inte språkgranskning i sitt sammanhang.

## [Release 0.3.7](https://github.com/yeager/svlang/releases/tag/v0.3.7) · December 29, 2026

Avoid false anglicism warnings for sprit. Build Fedora packages separately for versions 44, 45 and 46.

## [Utgåva 0.3.6](https://github.com/yeager/svlang/releases/tag/v0.3.6) · 17 december 2026

Frekvenslistan innehåller **10 000 svenska ordformer**. Underlaget omfattar
325 973 termpar och 110 358 poster i 196 projektordlistor. Varje normaliserad
måltext räknas en gång. Ordformerna har kontrollerats med
[hunspell-sv](https://github.com/yeager/hunspell-sv).

Prova `svlang freq inställningar`. Ordet har plats 53 i den här utgåvan.
Även korrekt stavade ord kan saknas i listan. Läs mer om
[urvalet och hur listan återskapas](docs/frekvensunderlag.md).

### Systempaket

Med [Debianförrådet](https://github.com/yeager/debian-repo) aktiverat kör du
`sudo apt install svlang`. På Fedora 44, 45 och 46 använder du
[RPM-förrådet](https://github.com/yeager/rpm-repo) och `sudo dnf install svlang`.

Vid manuell installation från [utgåvan](https://github.com/yeager/svlang/releases/tag/v0.3.6)
väljer du `svlang_0.3.6-2_all.deb` eller ett `svlang-*.fcNN.noarch.rpm` för din Fedora-version
och motsvarande `python3-fluent-syntax` för samma Fedora-version.

RPM byggs separat i respektive Fedora-container med systemets standard-Python.
Förrådsfilen använder `fedora/$releasever` så att Python-ABI:er inte blandas.
Befintliga användare behöver hämta den uppdaterade `yeager.repo` enligt
[RPM-förrådets instruktioner](https://github.com/yeager/rpm-repo).
Se [bygginstruktionerna](packaging/README.md).

## Funktioner

- `check` kontrollerar ord mot de medföljande svenska lexikonen och, när det
  finns, Hunspells svenska ordlista. PO-, JSON-, Fluent-, Qt TS-, TypeScript-
  och TSX-resurser granskas med måltexten utan nycklar eller kodsyntax.
- `freq` visar förekomst i frekvenslistan för svenska programtexter.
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

### pip

Installera eller uppgradera från PyPI:

```bash
python -m pip install --upgrade svlang
```

## Bygg från källkod

```bash
git clone https://github.com/yeager/svlang
cd svlang
python -m pip install -e '.[dev]'
```

Om du även ska analysera TypeScript- eller TSX-källkod installerar du
TypeScript-tillägget separat:

```bash
python -m pip install -e '.[dev,typescript]'
```

## Snabbstart

Installera paketet och kontrollera sedan en textfil:

```bash
python -m pip install --upgrade svlang
svlang check --file text.txt
```

CLI-kommandot heter `svlang`; paketet har ingen `python -m svlang`-startpunkt.
För en översättningskatalog kan samma fil granskas med flera kompletterande
kommandon:

```bash
svlang check --file translations.po
svlang svengelska --file translations.po
svlang skrivregler --file translations.po
```

Kommandona ger automatiska signaler. De avgör inte om översättningen återger
källans betydelse eller passar i gränssnittet; varje flaggad sträng behöver
bedömas i sitt sammanhang.

TypeScript-resurser kan granskas direkt. svlang läser strängar ur vanliga
översättningsfunktioner, översättningsobjekt och synlig TSX-text, och hoppar
över kommentarer, nycklar och annan kodsyntax. Qt Linguist-filer med ändelsen
`.ts` känns igen som XML-kataloger och granskas från sina översättningar.
Analys av TypeScript- och TSX-källkod kräver TypeScript-tillägget. Installera
det innan du kör exemplen på `.ts`- eller `.tsx`-källkod. Qt Linguist-`.ts`
filer behöver inte tillägget. Stavningskontrollen använder också Hunspell när
både programmet och den svenska `sv_SE`-ordlistan finns installerade; det är
ett valfritt systemberoende:

```bash
pip install 'svlang[typescript]'
# Valfritt: installera Hunspell och dess sv_SE-ordlista via systemets pakethanterare.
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
kandidater vars högsta registrerade gradvärde är minst 80. Kandidaterna sorteras
efter högsta gradvärde och därefter alfabetiskt; `--limit` tillämpas efter
filtrering och sortering. Värdet är inte en sannolikhet eller ett mått på hur
väl ordet passar i en viss mening.

Med `--json` får varje förslag källor, gradvärden och kopplade betydelse-ID:n,
vilket kan vara användbart i skript:

```bash
svlang --json synonyms glad --limit 2
```

Resultaten är direkta, betydelsekopplade kandidater från Swesaurus. Varje
kandidat visar vilka källor som stöder relationen och deras gradvärden; med
`--json` visas även betydelseparen. Verktyget utökar inte sökningen genom
synonymkedjor och ändrar aldrig text. Granska betydelse, ton och sammanhang
innan du väljer ett alternativ.

Övriga kommandon:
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

## Kommandon i korthet

| Kommando | Exempel | Användning |
| --- | --- | --- |
| `check` | `svlang check --file translations.po` | Stavningssignaler och möjliga svengelska uttryck i text eller översättningsfiler. |
| `svengelska` | `svlang svengelska --file translations.po` | Sök efter möjliga engelska uttryck i svensk text. |
| `skrivregler` | `svlang skrivregler --file translations.po` | Kontrollera mekaniska skrivregler; `--style-guide` visar hela policyn. |
| `consistency` | `svlang consistency a.po b.po` | Jämför översättningar av återkommande källsträngar. |
| `synonyms` | `svlang synonyms glad --limit 20` | Hitta betydelsekopplade synonymkandidater från Swesaurus. |
| `lookup` | `svlang lookup hus` | Slå upp svenska ord i Folkets lexikon; `--reverse` söker engelska till svenska. |
| `freq` | `svlang freq ovanligt` | Visa om ordet finns i frekvenslistan för svenska programtexter. |
| `natural` | `svlang natural --text "Det här är en mening."` | Visa heuristiska signaler om formuleringar som kan behöva ses över. |
| `compound` | `svlang compound "användar gränssnitt"` | Undersök om ett särskrivet uttryck kan vara ett sammansatt ord. |
| `lix` | `svlang lix --file text.txt` | Beräkna textens LIX-värde. |

Kommandona skriver resultat till terminalen och ändrar inte översättningsfiler.
Använd `svlang --help` eller `svlang <kommando> --help` för alla tillgängliga
flaggor och alternativ.

Synonymförslagen kommer från Swesaurus, ett svenskt semantiskt lexikon med
betydelseberoende och ibland ungefärliga samband. `degree` och källkoder visas
från datakällan; gradvärdet är inte en sannolikhet. Kontrollera alltid om ordet
passar den aktuella betydelsen, tonen och meningen. Verktyget byter aldrig ut
ord automatiskt.

Visa hjälp och alla alternativ:
```bash
svlang --help
svlang synonyms --help
man svlang
```

## Begränsningar och stavningskontroll

`check` kontrollerar båda de medföljande svenska ordlistorna innan ett ord som
saknas i frekvenslistan markeras. Om `hunspell` och dess `sv_SE`-ordlista är
installerade kontrolleras även böjda former där. Utan dem fungerar de
medföljande ordlistorna fortfarande, men den morfologiska täckningen är mindre.

För PO-, Qt TS-, JSON- och Fluent-kataloger kontrolleras översättningarna;
källsträngar och nycklar används inte som svensk måltext. TypeScript- och TSX-
stöd kräver tilläggsberoendena som installeras med `pip install
'svlang[typescript]'`. Fluent-filer kräver paketet `fluent.syntax`, som ingår i
standardinstallationens beroenden.

[Frekvenslistan](docs/frekvensunderlag.md) bygger på uppmätta förekomster i svenska
programtexter. `freq` visar ordformens placering i det underlaget.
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

## Synonymdata och terminologikällor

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
typen `syn` mellan 13 440 lexikala enheter. Det motsvarar 24 909 unika
ordpar; flera relationer kan gälla samma ordpar i olika betydelser eller från
olika källor. En lexikal enhet är ett ord i en viss betydelse, inte nödvändigtvis
ett unikt ord: samma ord kan förekomma i flera betydelser. Uppgifterna beskriver
den importerade filen, inte hela det svenska ordförrådet.
Källkod, källans gradvärde och betydelse-ID:n följer med varje förslag.
Gradvärdet är inte en sannolikhet och förslagen är kandidater, inte en garanti
att orden passar i sammanhanget. Kommandot ersätter aldrig ord automatiskt.
Materialet är en fryst källögonblicksbild, inte en löpande uppdaterad eller
fullständigt verifierad synonymordbok. Saknade ord och relationer ska därför
inte tolkas som att de saknar svenska synonymer. Kontrollera alltid kandidater
mot en aktuell ordbok eller terminologikälla innan de läggs till i en
översättning.

Det paketerade underlaget kommer från Swesaurus-ögonblicksbilden 2017-09-19.
Källfilens SHA-256 är
`0848bb8cb760654ac1953c1a792e4ebfbfd251b88dc551e06a9cff82ac67a27e4`.
Detta identifierar den importerade källfilen, inte hela Swesaurus eller alla
svenska synonymer.

Uppdatera underlaget med `python scripts/import_swesaurus.py`; skriptet hämtar
originalet från Språkbanken och skriver ut dess SHA-256 i datamaterialet. Det
behåller endast direkta relationer märkta `syn`, tar bort ömsesidiga dubbletter
och kopplar relationerna via Swesaurus betydelse-ID:n. Kontrollera diffen och
kör testerna innan en uppdaterad datafil publiceras. För att importera en redan
hämtad fil används `python scripts/import_swesaurus.py --input swesaurus.xml`.

## Utveckling

```bash
python -m pip install -e '.[dev]'
python -m pytest
```

Tester simulerar tillgänglig och otillgänglig Hunspell. Systemordlistor krävs inte för att köra sviten.

## Översättning

Översättningar hanteras på [Transifex](https://app.transifex.com/danielnylander/svlang/).

svlang granskar svensk text. Kommandoradsgränssnittet är för närvarande
översatt till svenska; projektet har ännu inte översättningar till de övriga
språken.

Bidrag välkomnas!

## Changelog

- **0.3.6** – Uppdaterade frekvensdata från granskade svenska översättningar och förbättrad granskning av upprepade bokstäver.
- **0.3.5**: Skyddar kodspann med dubbla backtickar från falska varningar om tre lika konsonanter; koden granskar fortsatt vanlig text.
- **0.3.4**: Förtydligar installation, CLI-användning och synonymdokumentation.
- **0.3.3**: Ignorerar kodplatshållare i språkgranskning av PO-filer och dokumenterar synonymkommandot även i den engelska referensen.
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
[Synonymdata och terminologikällor](#synonymdata-och-terminologikällor) for the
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
