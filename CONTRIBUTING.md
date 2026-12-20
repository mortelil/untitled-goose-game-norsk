# Bidra

[Meld en feil](https://github.com/mortelil/untitled-goose-game-norsk/issues/new/choose) med sted, tekst og forslag. Du trenger ikke Git. Ikke last opp spillfiler eller personopplysninger.

For å rette selv, åpne [bokmaal.json](bokmaal.json), søk etter teksten med Ctrl+F og klikk blyanten på GitHub. Opprett en fork hvis du blir bedt om det. Endre bare den norske verdien, lagre på en ny gren og velg «Create pull request». Forklar hvor teksten vises. Følg [språkrådene](TRANSLATION_GUIDE.md). Med bidraget godtar du MIT for egen kode og CC0 for egne rettigheter i tekst og dokumentasjon, se [LICENSE](LICENSE). Send bare materiale du har rett til å dele på disse vilkårene.

## Bygg fra ren kopi

For **v0.2.0** følger du [byggestegene for språkvalget](sprakvalg/TEST.md). Stegene nedenfor gjelder den gamle patchen v0.1.0.

Pakk ut kildekoden. Opprett mappa `original` i prosjektroten og legg en kopi av spillets uendrede `english.json` der. Mappa er utelatt fra Git. Ikke legg ved originalen i en pull request.

Kjør fra prosjektroten med [Python](https://docs.python.org/3/license.html) 3.9 eller nyere. Bare standardbiblioteket brukes. Python følger ikke med.

```
python3 bygg.py original/english.json
```

På Windows bruker du `py -3` i stedet for `python3`. Skriptet sjekker versjon, ID-er, markører og kjente lengdegrenser, bygger patchen og tester installasjon og tilbakeføring på en midlertidig kopi. ZIP og kontrollsum havner i `dist`. Sammenlign også teksten i sammenheng og prøv den i spillet etter veiledningen i README.
