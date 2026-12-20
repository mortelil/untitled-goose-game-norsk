# Untitled Goose Game på norsk – grafisk installatør v0.3.0

Vi anbefaler installatøren for å installere, oppdatere og fjerne norsk. BepInEx og oversettelsen følger med.

[Last ned for Windows](https://github.com/mortelil/untitled-goose-game-norsk/releases/download/v0.3.0/untitled-goose-game-norsk-v0.3.0-windows-x64.zip) · [Last ned for Linux / Proton](https://github.com/mortelil/untitled-goose-game-norsk/releases/download/v0.3.0/untitled-goose-game-norsk-v0.3.0-linux-x64.tar.gz)

Pakken er for Steam-bygg 6172342, Windows x64 og Windows-utgaven via Proton på Linux. Programmet installerer den samme språkmodden som v0.2.1. Vanlig spilløkt med grafikk på Windows og Steam Deck er ikke ferdig testet.

## Åpne programmet

Pakken pakkes ut til mappa `UntitledGooseGame-Norsk`.

- Windows: Pakk ut hele ZIP-pakken. Åpne Spill-pa-norsk.exe i den utpakkede mappa.
- Linux: Pakk ut hele .tar.gz-pakken og åpne Spill-pa-norsk. Hvis filbehandleren spør, velg å kjøre programmet. Krever et moderne Linux-system med glibc 2.35 eller nyere og nødvendige Qt/X11- eller Wayland-systembiblioteker. SteamOS må prøves før vi lover støtte.

Behold hele programmappa samlet. Du trenger ikke installere Python, Qt eller BepInEx selv. Installasjonen krever ikke nett. Programmet bygger norsk språkfil fra din egen engelske originalfil og kontrollerer resultatet før installasjon.

## Installer

1. Lukk spillet og åpne programmet.
2. Programmet søker i Steam-bibliotekene. Hvis det ikke finner spillet, velg mappa med Untitled.exe. I Steam: høyreklikk spillet → Behandle → Bla igjennom lokale filer.
3. Vent på filkontrollen, kryss av for at spillet er lukket og trykk Installer norsk.
4. På Linux: Følg Proton-steget i programmet. Startalternativet er `WINEDLLOVERRIDES="winhttp=n,b" %command%` når feltet er tomt. Behold egne startalternativer hvis du allerede har slike. Programmet endrer ikke Steam-konfigurasjonen.
5. Start spillet via Steam og velg Options → Language → Norsk bokmål (sist, etter nederlandsk).

## Eksisterende modder

Programmet gjenbruker BepInEx når de kontrollerte lasterfilene er identiske med den medfølgende versjonen. Andre versjoner/oppsett må vurderes manuelt og blir ikke overskrevet. Bruk pakken med kun oversettelsen hvis du allerede har et kompatibelt oppsett. Denne manuelle metoden krever Python 3.9 eller nyere; følg LESMEG.md i ZIP-en. Andre plugins og BepInEx-innstillinger beholdes.

En identisk norsk installasjon fra v0.2.1 kan overtas av installatøren. En endret norsk fil blokkerer installasjon og fjerning, slik at egne rettelser ikke går tapt.

## Oppdater og fjern

Åpne programmet igjen og kontroller spillmappa. Velg Oppdater / reparer norsk eller Fjern norsk. Programmet fjerner bare de registrerte språkfilene. BepInEx, språkinnstillingen, andre modder og lagrede spill beholdes. Velg gjerne engelsk i spillet før fjerning.

En vanlig filfeil under installasjon rulles tilbake. Ved strømbrudd eller tvungen avslutning beholdes en lås, journal og gjenopprettingskopier i .spill-pa-norsk. Kontakt prosjektet før du fjerner disse. Programmet vil ikke gjette hvordan en avbrutt installasjon skal fullføres.

## Rettigheter

Se licenses/, sources/ og THIRD-PARTY-NOTICES.txt i pakken. Bibliotekene beholder sine egne lisenser. UnityDoorstop-kildekoden følger med. Qt/PySide6-kildekode og installatørkoden tilbys i den separate nedlastingen gui-kilder.zip. Denne trengs ikke for å kjøre programmet. Installasjonsprogrammets Python-kildekode ligger også i installer/ i GitHub-prosjektet.

https://github.com/mortelil/untitled-goose-game-norsk
