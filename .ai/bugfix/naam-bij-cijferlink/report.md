# Een juiste cijferlink krijgt de waarschuwing ‘ander begrip’

Vervangt [Cijfercontrole bij kaartnaam en kaspost](../.archive/cijfercontrole-bij-kaart-en-kaspost/report.md).

## Symptoom

Shell PLC, SHELL.AS, Euronext Amsterdam, 2021–2025. De Sectorkenner legt uit hoeveel belasting Shell betaalt.
AIMM zet *niet te controleren* bij juiste bedragen, met als reden ‘hier staat een ander begrip’.
Dit zijn drie opgeslagen fragmenten. De sleutels horen bij deze levering; neem bij naspelen die van het eigen pakket.

```md
De daadwerkelijk betaalde operationele winstbelasting bedroeg [−11.638 miljoen USD](aimm:31c8-285) in 2025, tegenover 6.589 miljoen bij BP en 9.622 miljoen bij TotalEnergies.

| Daadwerkelijk betaald in 2025 | Bedrag |
|---|---|
| Winstbelasting op operationele activiteiten | [−11.638 miljoen USD](aimm:31c8-285) |

Op de kaart [Van bedrijfsresultaat naar groepswinst](aimm:winstbrug) staat voor 2025 een geboekte winstbelasting van [−11.637 miljoen USD](aimm:31c8-40).
```

De links zijn juist. In Shells ESEF 2025 is −11.637 de belastinglast (f-40) en −11.638 het operationele deel van
de betaling (f-402), zie de [bronproef van D9](../../features/.archive/d9-actieve-beurt/spec.md#bronproef).

**Het gebeurt vaker, en de controle ving niets.** Op 31 december 2026 zijn alle 291 cijferlinks in de opgeslagen
antwoorden nagerekend met `uitspraak.ts` van `166853b3` en de cijfers die bij elk antwoord horen. Tien links
sneuvelden op het begrip. Alle tien waren juist. Het gaat ook om Ahold Delhaize (kostprijs 73,46 per 100 omzet
in 2025) en bij Shell om *Overig*, winst per aandeel in euro en koers / gemiddelde winst. De controle op jaar
wees er negen af, die op waarde, eenheid of status vijftien. Die 24 zijn hier niet beoordeeld.

## Oorzaak

Rapportage leidt uit de zin af welk begrip de specialist bedoelt. `anderBegrip` in
`frontend/app/dialoog/uitspraak.ts` zoekt namen uit het pakket in de tekst en leest een andere naam als tegenspraak.
Een kaartnaam, een Nederlandse omschrijving van een Engelse post of een kortere naam telt dan als een ander begrip.
Betekenis is zo niet vast te stellen. Lus #337 breidde de woordregels in acht rondes uit.
Alle negen reviews keurden de uitkomst af.

De belegger kan het zelf ook niet zien. De naam van de bronpost staat alleen in de aanwijzer en achter een klik.
Op de telefoon ontbreekt zij bij het getal.

## Gewenst gedrag

Bij elk bevestigd cijfer in een antwoord lees ik zonder klik of aanwijzer welke bronpost en periode het is,
bijvoorbeeld *Winstbelasting 2025*. De naam komt uit het vastgelegde cijfer en is herkenbaar als toevoeging van AIMM.
Zij staat bij haar eigen getal, ook als er meer getallen in een zin of tabel staan, en gaat mee in de kopie.
In een citaat uit het antwoord hoort zij niet.

AIMM oordeelt niet meer of de zin het juiste begrip noemt. De uitleg onder het antwoord zegt dat: AIMM bevestigt
het getal en noemt de post, en of de zin die post goed omschrijft, beoordeel ik zelf. Noemt de specialist de
belastinglast ‘groepswinst’, dan volgt dus geen waarschuwing (akkoord Erwin, 31 december 2026).

De controles op waarde, teken, jaar, eenheid en status houden hun huidige uitkomst. Opgeslagen antwoorden,
jaarcijfers en berekeningen veranderen niet. Code die alleen het begrip beoordeelde, vervalt,
ook in de beschrijving in de README.

## Acceptatie

Speel in de testomgeving één antwoord na met de Shell-cijfers uit de gedeelde levering.

1. De drie fragmenten uit het symptoom geven geen waarschuwing. Bij −11.637 miljoen USD staat *Winstbelasting 2025*.
   Bij −11.638 miljoen USD staat in zin en tabel *Income taxes paid, classified as operating activities 2025*.
2. Noem −11.637 miljoen USD in een zin de groepswinst van 2025. Er komt geen waarschuwing en bij het getal staat
   *Winstbelasting 2025*.
3. Zet −11.637 miljoen USD in een zin bij 2024 en schrijf in een andere zin −11.673 miljoen USD met dezelfde link.
   Beide getallen houden het teken *niet te controleren* met hun reden.
4. Op 375 px zijn de namen in zin en tabel volledig te lezen en blijft zichtbaar bij welk getal ze horen.
   In de gekopieerde tekst staan dezelfde namen bij dezelfde getallen.
