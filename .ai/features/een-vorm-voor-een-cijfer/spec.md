# Eén vorm voor een getoond cijfer

**Status:** concept · [roadmap](../../../docs/roadmap.md#architectuur-bekende-afwijkingen) ·
herstelt de klasse "Rapportage legt betekenis vast" uit de [architectuur](../../../CLAUDE.md#architectuur) bij de bron ·
schermen volgens [design.md](../../../docs/ontwerp/design.md)

## Resultaat

**Zegt elk scherm hetzelfde over hetzelfde cijfer?**

Nu levert Analyse per kaart een eigen bouwsel van bedragen, codes en losse velden. De kaart maakt
daar zelf een cijfer van: zij kiest de naam, de status, het merk voor een schatting, de formule en
het voorbehoud. Het cijfer met zijn betekenis bestaat daardoor pas ná het tekenen. Het cijferpakket
en het gesprek lezen het terug uit de weergave van het scherm. De openingsvraag bij een kaart stelt
het een derde keer samen.

Zo beslissen per kaart drie plekken over hetzelfde cijfer. Drie herstelstappen vonden steeds nieuwe
plekken: 52 regels in 31 bestanden na deel 1, en in stap 2a bij elke review een andere variant. Er
kwamen ook bestaande verschillen boven. Op de kaart Aandelen en winst per aandeel staat hetzelfde
bedrag met `≈` in de bedragenlijst en zonder in het verloop.

Straks levert Analyse elk getoond cijfer één keer, in één vorm, met zijn betekenis erbij. Het scherm
toont het. Het cijferpakket, het gesprek en de openingsvraag lezen datzelfde cijfer. Geen kaart kan
dan nog een naam, status of merk kiezen, want zij geeft het cijfer alleen door.

Deze stap legt de vorm vast en bewijst haar op één kaart: **Herinvestering**. De andere kaarten
volgen elk in een eigen stap met dezelfde proef.

Dit berust op de [bronproef](bronproef.md). De vorm bestaat al: het scherm leest nu per aandeel
honderden cijfers terug uit zijn eigen weergave, elk met dezelfde zes gegevens. Bij de twaalf
aandelen zijn dat 7.455 cijfers over 5 jaar en 9.716 over 10 jaar, op 16 kaarten. Die meting is de
maat: Analyse levert straks dezelfde cijfers, en elk cijfer blijft gelijk.

## Wat ik zie

- **Op de kaart Herinvestering verandert niets.** Bedragen, grenzen, status, `≈`, formule,
  voorbehoud en herkomst staan er zoals nu, bij elk aandeel en ook op 375 pixels breed.
- **In het cijferpakket en in een gesprek staan dezelfde cijfers van die kaart**, met dezelfde tekst
  en dezelfde toelichting als nu.
- **De openingsvraag bij de kaart noemt hetzelfde gemiddelde verschil** als de kaart zelf.
- **Zonder kleur leesbaar.** Periode, eenheid, grens en status staan in woorden.

## Afspraken

- **Analyse is eigenaar van een getoond cijfer.** De opgeslagen uitkomst levert het met: het begrip,
  de periode of peildatum, de waarde, de eenheid, een grens (minstens, hoogstens of open) met haar
  reden, de status, of het geschat is, de berekening met de cijfers waaruit het volgt, het voorbehoud
  en de bronposten. Ontbreekt iets, dan ontbreekt het in de uitkomst en vult het scherm het niet aan.
- **Rapportage toont.** Zij kiest indeling, volgorde, grafiekvorm en afronding voor weergave, en mag
  vaste uitleg tonen. Zij kiest geen naam, status, merk, grens, formule of voorbehoud.
- **Eén cijfer, alle lezers.** Kaart, grafiek, cijferpakket, gesprek en openingsvraag lezen hetzelfde
  cijfer uit de uitkomst. Voor de kaart Herinvestering leest het scherm geen cijfer meer terug uit
  zijn eigen weergave.
- **De vorm is voor elk rekenmodel gelijk.** Welke cijfers een model levert, beslist dat model. Een
  bank heeft geen kaart Herinvestering; dat blijft zo.
- **De vorm past op elke kaart.** De bouwer toetst de vorm vóór het bouwen aan de meting in de
  bronproef, ook voor een kaart met een verhouding, een groei over een periode en een cijfer van
  Prijs. Past zij ergens niet, dan meldt hij dat en past hij de vorm aan, niet de kaart.
- **De status en het merk komen uit stap 2a.** Die stap laat één plek in Analyse beslissen hoe een
  bedrag is vastgesteld. Deze stap bouwt daarop voort en begint na de oplevering ervan.
- **Opgeslagen gegevens zijn vervangbaar.** Een hoger versienummer laat de uitkomsten opnieuw
  berekenen. Een overgang voor eerdere gesprekken is niet nodig.
- **Bewijs met een proef, niet met een lijst.** De soort is dicht als de proef in twee richtingen
  slaagt, over de kaart, het cijferpakket en de openingsvraag:
  - *weg*: haal naam, status, merk, grens, formule en voorbehoud uit de uitkomst; dan toont de kaart
    ze nergens meer, op vaste uitleg na;
  - *erbij*: geef elk cijfer in de uitkomst een herkenbare naam, status en een merk; dan toont elke
    weergave van dat cijfer ze.
- Er komt geen regel per onderneming en geen nieuwe test tenzij een ernstig risico anders onopgemerkt
  blijft. De bouwer beslist welke bewerking nodig is.

## Bronproef

De volledige [bronproef](bronproef.md) van 29 december 2026 gebruikt de twaalf aandelen in de app en
een wegwerpkopie van de database.

| Vraag | Uitkomst |
|---|---|
| Bestaat er al één vorm voor een getoond cijfer? | Ja, aan de schermkant: begrip, periode, kaart, tekst, toelichting en het merk voor een schatting. Het scherm leest haar terug uit zijn eigen weergave. |
| Hoeveel cijfers gaat het om? | 7.455 over 5 jaar en 9.716 over 10 jaar, op 16 kaarten. Herinvestering: 165 en 276, bij 11 van de 12 aandelen. |
| Dekt Herinvestering de moeilijke gevallen? | Ja: gerapporteerd, afgeleid uit meerdere posten, afgeleid uit tabel met `≈`, een onder- en een bovengrens, open met reden, en een berekening uit twee andere cijfers. |
| Is de meting herhaalbaar? | Ja. Twee metingen met dezelfde versie geven per veld dezelfde 17.171 cijfers. |

## Acceptatietest eigenaar

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache. De
startversie is `main` na de oplevering van stap 2a. Elke proef toont dat ik hetzelfde zie als nu.

1. Open **Verdienkracht** van Ahold Delhaize (`AD.AS`) en de kaart Herinvestering. Over 2025 staan er
   de bruto kasinvesteringen met "2.564 miljoen EUR · gerapporteerd", de geschatte vervangingsbehoefte
   met "2.186 miljoen EUR · afgeleid uit tabel · geschat" en het verschil met
   "378 miljoen EUR · afgeleid uit tabel · geschat", zoals op de startversie.
2. Een bovengrens: bij Disney (`DIS.US`) staat over 2026 de geschatte vervangingsbehoefte met
   "hoogstens 4.419 miljoen USD · geschat" en het verschil met "minstens 4.279 miljoen USD · geschat".
3. Het geval dat het eerst misgaat, een open bedrag: bij Sligro (`SLIGR.AS`) staan over 2024 de bruto
   kasinvesteringen met "minstens 52 miljoen EUR · afgeleid uit meerdere posten". De geschatte
   vervangingsbehoefte en het verschil zijn open, met de reden dat de publicatie geen eenduidig
   XBRL-totaal aan afschrijvingen meldt.
4. Een bank: Bank of America (`BAC.US`) heeft geen kaart Herinvestering, zoals nu.
5. Kopieer het cijferpakket van **Verdienkracht** van Ahold Delhaize en van Shell (`SHELL.AS`), over
   5 en 10 jaar. Elk cijfer van de kaart Herinvestering heeft dezelfde tekst en dezelfde toelichting
   als op de startversie. Alle andere cijfers zijn ook gelijk.
6. Open een gesprek bij Ahold Delhaize met de kaart Herinvestering. De openingsvraag noemt hetzelfde
   gemiddelde verschil als de kaart.
7. Op 375 pixels breed ziet de kaart Herinvestering van Ahold Delhaize eruit als op de startversie.
8. De proef in twee richtingen uit de afspraken slaagt voor de kaart Herinvestering bij Ahold
   Delhaize, Shell, Disney en Sligro. Het bouwverslag noemt per richting het aantal getoetste cijfers.

## Buiten deze stap

- **De andere 15 kaarten.** Elke kaart of groep kaarten volgt in een eigen stap, met dezelfde meting
  en dezelfde proef. Deze stappen vervangen de eerder geplande stappen 2b en 2c.
- **Bewaking door de architectuurcontrole.** Zodra alle kaarten de vorm gebruiken, kan A1 bewaken dat
  een kaart geen cijfer uit losse velden samenstelt. Dat is de laatste stap.
- **Waardering en Beslissing.** Die kaarten vult de belegger zelf in en staan niet in het
  cijferpakket.
