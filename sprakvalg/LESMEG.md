# Norsk bokmål i Untitled Goose Game

Forhåndsversjon v0.2.0 for Steam 1.1.4 (6172342), Windows x64 eller Proton. Krever Python 3.9+ og [BepInEx 5.4.23.2](https://github.com/BepInEx/BepInEx/releases/tag/v5.4.23.2). Bruk en separat spillkopi til testing. Lukk spillet før filendringer.

1. Har du installert v0.1.0, bruk den gamle patchen i Untitled_Data/StreamingAssets/StringTables først med `python3 Gaas-nb.pyz avinstaller english.json`. Behold sikkerhetskopien. Utvidelsen krever original engelsk.
2. Pakk ut **BepInEx_win_x64_5.4.23.2.zip** ved siden av Untitled.exe hvis denne versjonen ikke allerede er installert. Ikke overskriv en annen modinstallasjon. Under Proton må winhttp lastes fra spillmappa. Bruk `WINEDLLOVERRIDES="winhttp=n,b" %command%` i Steam-startalternativene dersom de er tomme. [Veiledning for Wine](https://docs.bepinex.dev/articles/advanced/proton_wine.html). Start og lukk spillet én gang.
3. Pakk ut oversettelsespakken utenfor spillet og åpne en terminal der. Kjør `python3 Sprakvalg.pyz installer "/sti/til/Untitled Goose Game"`. Bruk mappa med Untitled.exe. På Windows erstatter du python3 med py -3 og bruker din Windows-sti.
4. Start spillet. Velg **Options → Language → Norsk bokmål** (sist, etter nederlandsk). Bruk **Innstillinger → Språk → Engelsk** for å bytte tilbake. Spillet bruker sin vanlige lagring av innstillinger. Ingen omstart ved språkbytte.
5. Lukk spillet og kjør `python3 Sprakvalg.pyz avinstaller "/sti/til/Untitled Goose Game"`. Dette fjerner kun Bokmaal.dll i BepInEx/patchers og norwegian.json i StringTables. Behold pakken til avinstallasjon. BepInEx blir liggende. Ved fjerning mens norsk er valgt starter spillet på engelsk. Et separat norsk flagg kan huskes ved reinstallasjon. Velg engelsk før avinstallasjon for å nullstille det.

Mangler valget, sjekk BepInEx/LogOutput.log etter Bokmaal og kontroller versjon og språkfiler. En endret eller manglende tabell deaktiverer tillegget ved neste oppstart. Ikke flytt filer mens spillet kjører. Andre modder og grafisk visning er ikke ferdig testet. Uoffisiell utgave uten garanti. MIT gjelder egen kode, CC0 egne tekstbidrag innenfor tilgjengelige rettigheter. Se LICENSE.
