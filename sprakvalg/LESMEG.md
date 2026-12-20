# Norsk bokmål i Untitled Goose Game – manuell installasjon

**Vi anbefaler den grafiske installatøren**, som inkluderer BepInEx og oversettelsen og ikke krever Python: [last ned og følg veiledningen](https://github.com/mortelil/untitled-goose-game-norsk/blob/main/installer/BRUK.md).

Veiledningen nedenfor gjelder ZIP-en med **kun oversettelsen**.

For Steam 1.1.4 (6172342), Windows x64 eller Proton. Krever Python 3.9+ og [BepInEx 5.4.23.6](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.6). Lukk spillet før filendringer.

1. Pakk ut **BepInEx_win_x64_5.4.23.6.zip** ved siden av Untitled.exe hvis denne versjonen ikke allerede er installert. Ikke overskriv en annen modinstallasjon. Under Proton må winhttp lastes fra spillmappa. Bruk `WINEDLLOVERRIDES="winhttp=n,b" %command%` i Steam-startalternativene dersom de er tomme. [Veiledning for Wine](https://docs.bepinex.dev/articles/advanced/proton_wine.html). Start og lukk spillet én gang.
2. Pakk ut oversettelsespakken utenfor spillet og åpne en terminal der. Kjør `python3 Sprakvalg.pyz installer "/sti/til/Untitled Goose Game"`. Bruk mappa med Untitled.exe. Finn den i Steam: høyreklikk spillet → Behandle → Bla igjennom lokale filer. På Windows erstatter du python3 med py -3 og bruker din Windows-sti.
3. Start spillet. Velg **Options → Language → Norsk bokmål** (sist, etter nederlandsk). Bruk **Innstillinger → Språk → Engelsk** for å bytte tilbake. Spillet bruker sin vanlige lagring av innstillinger. Ingen omstart ved språkbytte.
4. Lukk spillet og kjør `python3 Sprakvalg.pyz avinstaller "/sti/til/Untitled Goose Game"`. Dette fjerner kun Bokmaal.dll i BepInEx/patchers og norwegian.json i StringTables. Behold pakken til avinstallasjon. BepInEx blir liggende. Ved fjerning mens norsk er valgt starter spillet på engelsk. Et separat norsk flagg kan huskes ved reinstallasjon. Velg engelsk før avinstallasjon for å nullstille det.

Mangler valget, sjekk BepInEx/LogOutput.log etter Bokmaal og kontroller versjon og språkfiler. En endret eller manglende tabell deaktiverer tillegget ved neste oppstart. Ikke flytt filer mens spillet kjører.
