# Oogst D3 — ronde 1

Eerste ronde gesprekken met de opdrachten van [D2](../../../../.ai/features/.archive/d2-rollen-en-opdracht/spec.md),
op 24 december 2026. De werkwijze staat in het [plan](../../duiding-versie-1-plan.md#stappen):
is een vondst een vergelijking van cijfers uit het pakket, dan is zij een kandidaat
voor modus 1. Komt zij bij een tweede bedrijf terug, dan wordt zij een spec.

Dit is onderzoek. Er is niets gebouwd.

## Opzet

- **Opdrachten.** Letterlijk de tekst die AIMM op `main` (`ebbebdd`) toont in het
  venster van het cijferpakket: vijf jaar, de vaste openingsvraag.
- **Omvang.** 28 gesprekken: negen aandelen uit Mijn aandelen met de fundamentele
  belegger, de forensisch accountant en de tegenstem, en één gesprek over Alibaba,
  dat geen jaarcijfers heeft. De [antwoorden](antwoorden) staan per aandeel en rol.
- **Sessies.** Elke opdracht ging als enig bericht naar een verse AI-sessie, op één
  model en zonder web. De sessie las de opdracht uit een bestand.
- **Niet in deze ronde:** de geopolitiek duider en de sectorkenner. Hun bijdrage
  rust op kennis van de wereld en levert minder snel een regel voor modus 1.

## Hielden de gesprekken zich aan de regels?

- **Vorm.** Alle 28 antwoorden hebben de zeven vaste koppen en beide oogstregels.
  Ze tellen 234 tot 302 woorden.
- **Getallen.** Een script zocht elk getal op in de opdracht. Elk getal dat er niet
  in staat, is een eigen uitkomst met de gebruikte cijfers erbij. De achttien uitkomsten die deze oogst aanhaalt, zijn nagerekend en juist.
- **Wereld.** Geen antwoord noemt een bron; de sessies hadden geen web. Acht
  antwoorden merken vakkennis als "eigen kennis, kan verouderd zijn". Of er
  ongemerkte wereldfeiten in staan, is niet stelselmatig nagegaan.
- **Leeg pakket.** Bij Alibaba zei de specialist dat er niets te beoordelen viel.

## Kandidaten voor modus 1

Een vondst telt hier als zij cijfers uit het pakket naast elkaar zet.

| Vondst | Bij | Voorbeeld uit een gesprek | Wat het vraagt |
|---|---|---|---|
| **Groeit de winst mee met de omzet?** Omzet, bedrijfsresultaat, groepswinst en winst per aandeel groeien over dezelfde jaren heel verschillend. | Ahold, Sligro, Bank of America, Alphabet, Disney | Ahold 2021 → 2025: omzet +22,2%, bedrijfsresultaat +6,7%, groepswinst +0,8%, winst per aandeel +15,2%. Disney 2025 → 2026: bedrijfsresultaat van 13.013 naar 15.041, groepswinst van 13.431 naar 10.648. | Niets nieuws. De vier reeksen staan in het pakket. |
| **Boekjaar van 53 weken.** De groei van zo'n jaar is te hoog tegenover een jaar van 52 weken. | Disney, Micron | Disney 2026: +8,4% omzet wordt bij gelijke weken ≈ 6,3% (102.344 × 52/53 tegenover 94.425). | Niets nieuws. De begin- en einddatum staan bij elk boekjaar. |
| **Waar komt de margeverandering vandaan?** | Micron, Ahold | Micron 2025 → 2026: omzet +95.810, kostprijs +3.179 miljoen USD. Ahold: overige kosten van 23,5 naar 22,7 per 100 omzet. | Niets nieuws. De kosten per 100 omzet staan op de pagina. |
| **Hoeveel mag ontbreken voordat de conclusie omslaat?** Het onzekere bedrag naast het verschil waarop de conclusie rust. | Shell, Ahold, ASML, Sligro | Shell 2025: winst min kas 1.612, niet in te delen 2.625 miljoen USD. ASML 2024–2025: boven 2.264 miljoen EUR aan leases en rente is de kas lager dan de winst. | Niets nieuws. Modus 1 zegt al "conclusie open", maar toont de afstand niet. |
| **Welke winst per aandeel hoort bij de eigen middenwaarde?** | Alphabet, Shell | Alphabet: 289,92 / 24,1 = 12,03 USD tegenover 10,81 over 2025. Shell: ongeveer 4,01 USD tegenover 3,00. | Niets nieuws. Raakt stap 13; de eigen historie bewijst geen juiste prijs. |
| **Het gekozen tijdvak.** De uitkomst keert om met een ander beginjaar of zonder het uiterste jaar. | Ahold, Disney, Sligro, Micron, Shell | Ahold: bedrijfsresultaat vanaf 2022 −6,0%, vanaf 2023 +24,5%. Micron: gemiddelde marge 20,1%, zonder 2026 6,5%. | Niets nieuws. Vooral de tegenstem vond dit; haar rol vraagt erom. Half regel, half lezing. |
| **Twee aandelenaantallen in één tegel.** | Bank of America | Koers / winst is 12,2 op de winst per aandeel. "9,0% op de koers" komt neer op 11,1 keer de winst, op het actuele aantal aandelen. | Uitleg bij de tegel. Het verschil is de inkoop sinds het boekjaar; hoort bij stap 11. |

De eerste vondst kwam ook in de [eerdere proeven](../../verhaalmodus.md#modus-2-als-ontdekker-voor-modus-1)
voor, bij Ahold en Shell. De margebrug, de eerste kandidaat uit het plan, keert terug maar minder breed.

**Bevestigd wat modus 1 al toont.** Kas tegenover uitkering uit 07e droeg de lezing bij
Shell, Netflix en Ahold. Koers op de laatste tegenover de gemiddelde winst uit 07f deed
dat bij Micron (10,4 tegenover 45,5), Alphabet, Disney, Ahold en Sligro.

## Wat de specialisten misten

| Wat | Bij | Hoort bij |
|---|---|---|
| Een kapitaalkostenvoet of vergelijkbaar bedrijf | Acht van de negen | Stap 13 |
| Recentere cijfers dan het laatste jaarverslag | Zeven van de negen | 07c en 07d, bekend |
| Leasebetalingen en betaalde rente als gerapporteerd bedrag | ASML, Netflix, Sligro, Micron, Shell | Normalisatie, bekend |
| De posten tussen bedrijfsresultaat en groepswinst: rente, belasting, eenmalig. Bij de bank de kredietvoorzieningen | Alphabet, Disney, Bank of America | Nog geen stap. Verklaart de eerste kandidaat |
| De aansluiting van winst op operationele kasstroom, vooral werkkapitaal | ASML, Micron, Netflix, Shell | Nog geen stap |
| Aantal aandelen per jaar, dividendreeks en inkoop | Ahold, Bank of America, Shell, Sligro | Stap 11 |
| Cijfers per activiteit, prijs en volume | Disney, Micron, Shell | Nog geen stap |
| Schuld | Shell, in één gesprek | Stap 10 |

In de eerdere proeven misten alle vijf rollen de schuld. In deze ronde noemde één gesprek haar.

## Wat de ronde over AIMM zelf liet zien

- **Bank of America.** De tegel toont twee maten die op een ander aandelenaantal rusten, zonder dat te zeggen.
- **Disney en Micron.** De omzetgroei van een jaar met 53 weken staat er zonder voorbehoud.
- **Alibaba.** De melding zegt "Het ISIN ontbreekt", terwijl het pakket het ISIN toont.
  Een opdracht zonder cijfers is gewoon te kopiëren.

## Wat deze ronde niet aantoont

- Eén model van één aanbieder, zonder web, en alleen het eerste antwoord.
- Drie van de vijf rollen en alleen de periode van vijf jaar.
- De indeling in regel of lezing is het oordeel van één lezer.
- Een vondst bij twee bedrijven bewijst niet dat de regel het oordeel van de belegger verandert. Dat toetst de spec.

## Voorstel

De eerste spec wordt "Groeit de winst mee met de omzet?": zij komt bij vijf bedrijven
terug en vraagt geen nieuwe bron. Het boekjaar van 53 weken kan daarin mee als voorbehoud
bij de groei. Erwin kiest.

De conceptspec staat in [Groeit de winst mee met de omzet?](../../../../.ai/features/.archive/groei-van-omzet-tot-winst/spec.md).
