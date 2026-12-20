# Felles installatør – v0.3.1

Kontrollert 21. desember 2026:

- Fellesmotoren har 43 automatiske tester for filkontroll, installasjon, fjerning, tilbakeføring, genererte språkfiler, varianter og GUI.
- Installert med tidligere motor, kontrollert og reinstallert med fellesmotoren, deretter fjernet i en isolert kopi av spillets kontrollerte filer. Originalfilene var uendret, og BepInEx ble beholdt.
- Felleskoden er låst som Git-submodul; spillerne får fortsatt en komplett offline-pakke og en separat ZIP med kun oversettelsen.

Tidligere testing av selve språktillegget og plattformbegrensninger er dokumentert nedenfor.

# Teststatus – Untitled Goose Game v0.3.0

Kontrollert lokalt 20. desember 2026:

- 38 automatiske tester bestått: installasjon, oppdatering, fjerning, tilbakeføring ved skrivefeil, fremmede filer, lenker, låser, generert språkfil og GUI-knappeflyt.
- Steam-søket fant Untitled Goose Game, bygg 6172342. Assembly-CSharp.dll og english.json stemmer med hashverdiene i den publiserte v0.2.1-pakken.
- I en isolert kopi av spillet er alle 332 felt kontrollert mot bokmaal.json. 315 oversettelser brukes, og 17 felt beholder originalverdien. Den genererte tabellen har samme SHA-256 som v0.2.1.
- Installert, reinstallert og fjernet med den nye motoren. Alle 247 originalfiler var uendret etterpå. BepInEx beholdes.
- En isolert oppstart uten grafikk med Wine fra Proton 11.0 og BepInEx 5.4.23.6 lastet 15 språkvalg. Bytte fra engelsk til norsk ga Begynn / Innstillinger, norske oppgaver, korrekte markører og æøåÆØÅ i alle fem testede skrifter. Testpluginen rapporterte DONE og følger ikke med utgivelsen.
- Bokmaal.dll og Sprakvalg.pyz er uendret fra v0.2.1. Ingen originale spillfiler følger med pakkene.

GitHub Actions kjører de samme testene, bygger native program og starter den ferdige installatøren uten spillendringer på Windows og Ubuntu. Resultat må være grønt før publisering.

Vanlig spilløkt via Steam med grafikk, kontrollere og fysisk Windows/Steam Deck gjenstår. Historiske tester av selve språktillegget finnes i ../sprakvalg/TEST.md.
