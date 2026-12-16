# Frekvenser i svenska programtexter

Listan för 2026-12-16 mäter hur ofta svenska ordformer förekommer i [Swedish FOSS Terminology](https://github.com/yeager/swedish-foss-terminology). Den beskriver språkbruk i program och översatta gränssnitt. Rangordningen kan skilja sig från allmän svenska.

Underlaget består av 325 973 rader i termbank-flat.csv och 107 363 projektposter i reviewed/data. Exakt lika måltexter räknas en gång efter maskning av bland annat kod, länkar och platshållare samt normalisering av skiftläge. Identiska käll- och måltexter räknas inte. Ord som också förekommer i källan sorteras bort för att minska inslaget av oöversatta ord. Det kan även utesluta svenska ord med samma stavning som i källtexten.

Skriptet räknar förekomster per ordform. Det hoppar över bland annat akronymer och tre lika bokstäver i följd. Ordformerna kontrolleras med projektets svenska Hunspell-ordlista utan användarordlista. De 10 000 vanligaste godtagna formerna sparas, med Unicode-ordning vid lika antal. Resultatet visar en relativ placering. Stavning och ordval behöver fortfarande bedömas i sitt sammanhang.

För att återskapa listan från syskonkatalogerna för den här granskningen kör du följande från svlang.

```sh
python3 scripts/build_review_frequency.py ../swedish-foss-terminology ../hunspell-sv/sv_SE
```

Svenska FOSS-översättningsgemenskapen och Daniel Nylander står bakom termbanken. Se termbankens källhänvisningar och [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
