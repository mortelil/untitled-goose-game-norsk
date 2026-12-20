# 🇳🇴 Untitled Goose Game – Norsk oversettelse

[Last ned forhåndsversjon v0.1.0](https://github.com/mortelil/untitled-goose-game-norsk/releases/tag/v0.1.0) og velg **untitled-goose-game-norsk-v0.1.0.zip**. Du får menyer, oppgaver, opplæring og rulletekst på bokmål. «Source code» er GitHubs arkiver for kildefiler.

## Før du begynner

Du trenger din egen Steam-utgave av spillet (Windows-bygg 6172342, app 837470) og [Python 3.9 eller nyere](https://www.python.org/downloads/). Samme ZIP brukes i Windows og på Linux med Proton, inkludert SteamOS og Steam Deck. Filbytte og tilbakeføring er testet på kopier i Linux. Windows, Steam Deck og selve spillet er ikke testet. Andre butikker, Mac og konsoller er ikke verifisert. Verktøyet stopper hvis språkfila avviker.

Alle 332 felt er korrekturlest. 315 er oversatt og 17 beholdt, blant annet titler, navn, symboler og tre tomme felt. Tekstbredde, skrifttyper og knappevisning må fortsatt sjekkes i spillet.

## Slik får du norsk tekst

1. Lukk spillet. På Steam Deck bruker du skrivebordsmodus. Pakk ut hele ZIP-fila og behold mappa til avinstallasjon.
2. Finn spillet i Steam-biblioteket. Bruk tannhjulet og velg **Manage → Browse local files** i engelsk Steam. Åpne `Untitled_Data/StreamingAssets/StringTables`. Ta en ekstra kopi av `english.json` utenfor spillmappa. La lagringsfilene ligge.
3. Kopier `Gaas-nb.pyz` fra den utpakkede mappa inn ved siden av `english.json`. Åpne en terminal i denne mappa (i Windows kan du skrive `powershell` i adressefeltet i Filutforsker og trykke Enter).
4. Kjør `py -3 Gaas-nb.pyz installer english.json` i Windows eller `python3 Gaas-nb.pyz installer english.json` på Linux. Behold sikkerhetskopien `english.json.nb-bak` som opprettes der.
5. Start spillet. Velg engelsk hvis et annet språk er aktivt. Norsk bruker den engelske språkplassen. Se etter «Begynn» og «Innstillinger» i hovedmenyen.

## Tilbake til engelsk eller ny versjon

Lukk spillet. Kjør samme kommando med `avinstaller` i stedet for `installer`. Den gamle patchen og sikkerhetskopien må passe sammen. Du kan deretter fjerne patchfila. Ved oppgradering avinstallerer du først med den gamle patchen og følger så trinnene med den nye. Verktøyet skriver bare til språkfila og sikkerhetskopien.

Er teksten engelsk, sjekk språkvalg og at du brukte riktig spillmappe. En spilloppdatering kan erstatte språkfila. Prøv installasjonen på nytt hvis originalen fortsatt passer. Ved versjonsfeil må du vente på en kompatibel patch. Ikke kopier en gammel fil over en oppdatert utgave. Mangler sikkerhetskopien, kan Steam kontrollere og gjenopprette spillfiler under spillets egenskaper og installerte filer. Det kan også overskrive andre modifikasjoner.

[Meld fra om manglende bokstaver eller andre feil](https://github.com/mortelil/untitled-goose-game-norsk/issues/new/choose) eller [foreslå en rettelse](CONTRIBUTING.md).

## Rettigheter

Dette er en uoffisiell fanoversettelse av [spillet fra House House, utgitt av Panic](https://goose.game/). Rettighetene til spillet og originalteksten tilhører sine respektive rettighetshavere. [MIT og CC0](LICENSE) omfatter bare egne bidrag og gir ingen ytterligere rettigheter til originalverket. Prosjektet leveres uten garanti. Ansvar fraskrives så langt gjeldende lov tillater.

Se [Steams abonnementsavtale](https://store.steampowered.com/subscriber_agreement/) og [House Houses regler for fankunst og varer](https://goose.game/fan-art/). Sistnevnte gir ingen generell tillatelse til fanoversettelser.
