# Bygg og test av eget språkvalg

## Grunnlag

Steam 837470, bygg 6172342, versjon 1.1.4 fra lokal versjonshistorikk. Windows x64, Unity 2018.4.1, Mono. Lokal publiseringsmappe og siste GitHub-utgivelse [v0.1.0](https://github.com/mortelil/untitled-goose-game-norsk/releases/tag/v0.1.0) pekte begge til 260571d3085e383db2d6aeabab84fd14e1ff3131. Ingen aktive endringer i english.json før test.

[Den ukrainske guiden](https://steamcommunity.com/sharedfiles/filedetails/?id=3255447483) beskriver en installasjonsløsning. [Honk Menu](https://github.com/xZeko-SRC/Honk-Menu) er en modmeny. [Archipelago](https://archipelago.skillysue.nl/tutorial/Untitled%20Goose%20Game/setup_en) beskriver bruk av BepInEx for dette spillet. Jeg fant ingen dokumentert metode i disse for å legge til språk ved automatisk filoppdagelse. Denne løsningen bruker en egen [BepInEx-forhåndslaster](https://docs.bepinex.dev/articles/dev_guide/preloader_patchers.html) som endrer kode i minnet ved oppstart.

## Virkemåte

data.json inneholder kategorier. LanguageSetting oppretter 14 etiketter og en separat fast optionOrder. Lokal test med norwegian.json alene bekreftet 14 valg. LocalizationManager.GetLanguageFilePath bruker GetNameOfLangugae (stavet slik i spillet) og StringTables, uten katalogskanning. Vi føyer til indeks 14 og språkverdi 15 i minnet. IntToLanguage og LanguageToInt bruker den utvidede tabellen. Ingen gamle verdier flyttes. Visningsnavnet kommer fra en egen nøkkel som besvares uansett aktiv tabell. Engelsk beholder sitt vanlige oversatte navn, «Engelsk» på norsk.

Spillets egen Apply og SetLanguage laster tabellen og sender endringshendelsen. Systemets språk følger uendret StandaloneLanguageMapper og standardverdien -1. Norsk er et manuelt valg. Save skriver ordinær engelsk indeks 0 for norsk og et separat PlayerPrefs-flagg mortelil.nb.enabled. Load tolker bare kombinasjonen 0 og aktivt flagg som norsk. Et annet språkvalg i tillegget nullstiller flagget. Manglende eller endrede filer gir vanlige 14 valg ved neste oppstart. Ved bygg beholdes engelske verdier for null-felt. Manglende kilde-ID avvises av validatoren.

## Gjenta bygget

Bruk Python 3.11 og Mono mcs 6.8 med BepInEx 5.4.23.2 i en separat kopi av spillet. Kjør fra denne mappa. Erstatt lab/game med stien til kopien ved behov.

```sh
python3 bygg.py lab/game
python3 test.py lab/game
```

Byggeren kjører ../bygg.py i en midlertidig mappe med samme bokmaal.json som v0.1.0. Den bruker bare endringene og kontrollsummene fra den gamle patchen. Begge metodene ga samme norske tabell med SHA-256 e98a998b1fd89b2e3c5430e61bee2fa11d74d966b375120caa3ad7f929fa00f3. ZIP-fila i dist inneholder installasjonsprogram, egne endringer og kode, veiledning og lisenser. BepInEx, originalressurser, testplugin og spill følger ikke med. Del aldri lab.

## Testkjøring

Spillet kjørte uten grafikk i separat Wine-prefiks og hjemmemappe med Wine fra Proton 11.0. Steam-integrasjon var deaktivert i testprosessen. Probe.cs er kun for isolert testing. Den endrer testprefiksets PlayerPrefs og avslutter spillet. Den ble fjernet fra spillkopien etter testen.

Den automatiske filtesten ovenfor er uavhengig av Probe.cs. For å gjenta kjøretidstesten kan du kompilere Probe.cs som et separat bibliotek mot BepInEx.dll og spillets Managed-biblioteker (Assembly-CSharp, UnityEngine, UnityEngine.CoreModule, UnityEngine.UI, Unity.TextMeshPro og netstandard). Bare i et isolert testmiljø med egen brukerprofil og uten Steam-synkronisering, legg Probe.dll i BepInEx/plugins. Start fra spillmappa med plan.txt som inneholder 0,14. Gjenta med 0,2,14 og etter avinstallasjon med 0. Les probe.log og fjern Probe.dll etterpå. Testprogrammet avslutter spillet automatisk.

Testresultater fra lab/initial.log og lab/game/probe.log:

- Uten tillegg med separat tabell forble antallet 14. Med tillegget gikk spillet fra Begin / Options til Begynn / Innstillinger. Allerede lastede TMP-objekter skiftet uten omstart.
- Den pakkede versjonen ble testet med spillets faktiske SettingsWardrobe.Language. Alle 15 språk lastet. Ny prosess startet med indeks 14 og norsk. Engelsk, fransk og norsk fungerte i samme prosess. Etter avinstallasjon fra norsk startet en ny prosess med 14 valg og indeks 0.
- Kontrolltekst, knappemarkør, hageoppgave, æøå og kortliste ble lest i Unity. Spillets AllIndexesOf fant 14 markører for sju deloppgaver. På et isolert gjennomstrekingsobjekt endret Unaward og Award aktiv status. Stilkoden valgte latinsk gren. Learning Curve Bold, SelectMono-Italic og tre TransportNew-varianter rapporterte alle seks norske tegn.
- test.py sjekket alle 332 felt, linjeskift, koder, fremmed fil, dobbel installasjon og avinstallasjon. Ved simulert manglende norsk verdi i endringslisten ble TITLE_BEGIN til Begin.
- SHA-256 før og etter for english.json var f398bb15c3557e506b111346bbea64c04eadf6a22ae9dc8ac685b890c1f8f77d og for Assembly-CSharp.dll e7aad4ecc9734838f0627424fc7e95dc35a8542b913a90fa58ecc4b758f4fc3b. Alle 247 originalfiler i kopien samsvarte med Steam etter avinstallasjon.

## Gjenstående visuell prøve

Test manuelt med kontroller eller tastatur i språkmenyen, lagre via den vanlige menyflyten og start på nytt. Åpne lista i begge skrifter og fullfør en deloppgave. Kontroller strekens plassering, linjebryting, språkvalgets bredde og at kontrollsymbolene tegnes. Disse piksel- og inndatatestene, ordinær Steam-oppstart og fysisk Windows/Steam Deck er ikke prøvd. Ingen test av andre modder samtidig.
