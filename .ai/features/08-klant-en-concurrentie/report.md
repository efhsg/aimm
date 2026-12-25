# Bouwverslag 08 · Klant en concurrentie

## Resultaat

Verdienkracht heeft direct onder de jaarcijfers de kaart **Klant en concurrentie**. Zij toont de kostprijs per 100 omzet per boekjaar,
met verloop, beide bedragen en Herkomst. Ontbreekt een eenduidige kostprijs, dan is alleen die maat open, met de reden.

Via **Bespreek deze kaart** gaan passages over klanten en concurrentie uit het nieuwste opgeslagen jaarverslag mee. De belegger leest ze vooraf
met pagina, kop, omliggende tekst en link. Een antwoord verwijst per waarneming naar een passage, die ook na heropenen te controleren is.

## Bewijs

Alles komt uit de gedeelde broncache, zonder nieuwe bronopvraag.

| Punt | Uitkomst |
|---|---|
| 1 · Ahold Delhaize | 2021 72,64 · 2022 73,22 · 2023 73,12 · 2024 73,36 · 2025 73,46. Bekeken in de app op 1500 px; Shell en Apple ook op 390 px, zonder horizontale verschuiving. |
| 2 · Vindplaatsen | *Growing loyalty through personalization*, p. 27 (blad 28), met 80% als doel voor 2028 en ruim een miljoen abonnees op Albert Heijn Premium. *Competitive environment › Risk trend*, p. 68 (blad 69). Beide staan volledig in beeld vóór verzending en letterlijk in de modelinvoer. |
| 2 · Beurt | Nagespeeld met de echte Codex-software en een nagebootste modeldienst (`scripts/proef_dialoog.sh`): links naar passages openen de tekst, ook na herladen. Een verzonnen vindplaats wordt als zodanig gemeld. |
| 3 · Shell | Kostprijs open: "geen afzonderlijke kostprijs als XBRL-bedrag". Twaalf passages uit 2025, waaronder p. 126 over concurrentierisico. |
| 3 · SEC | Apple: geen passage, met de reden dat de levering Item 1 en 1A niet bevat. Cijfers en gesprek blijven bruikbaar. |
| 4 · Zonder brutowinst | Netflix 2025: 23.275.329.000 / 45.183.036.000 = 51,51. LVMH 2020–2024 zonder bedrijfsresultaat: 35,54 tot 32,97. Berekend met de code op de cache; Netflix zit niet in de standaardlijst van de testomgeving en is dus niet op het scherm bekeken. |
| 5 · Roadmap | Tekstblokken alleen voor Duiding in 08; voor 12 blijft de keuze open. |

De backendtests slagen buiten de databasetests, die zonder database worden overgeslagen (354 geslaagd, 16 overgeslagen). De architectuurcontrole geeft geen schendingen.

## Wat niet is aangetoond

- **De inhoud van een echt antwoord.** De testomgeving heeft geen aanmelding bij Codex. Dat de specialist gebruik, doel en tegenbewijs goed
  scheidt, staat in de opdracht maar is niet met een echte beurt beproefd. Proef: Ahold openen, deze kaart bespreken met de Sectorkenner en `/klant`.

## Resterende risico's

- De selectie werkt met een algemene woordenlijst, hoogstens zes passages per onderwerp. Er zit soms een zwakke passage bij, zoals p. 237 bij Ahold.
  Het scherm noemt de selectie onvolledig.
- Bij SEC-leveringen vond alleen Alphabet een passage; die gaat over mededingingsrecht.
- Het lezen van het verslag maakt het verwerken van een Europese levering merkbaar langer.

## Keuzes

- Zonder brutowinst telt alleen een begrip dat volgens de taxonomie de volledige kostprijs omvat en dat het verslag van de omzet aftrekt.
  UnitedHealth en Ford blijven daarom open, met de gemelde post erbij.
- Passages gaan alleen mee als deze kaart bij de vraag hoort. Ze staan niet in de analyse-uitkomst of het kopieerbare cijferpakket.
- Elke regel verslagtekst krijgt een citaatteken en de opdracht noemt haar bronmateriaal, geen aanwijzing.
- De vraag `/klant` is toegevoegd aan de opdrachten in de editor.
- Meegenomen herstel: in nieuwe Chromium viel de pagina om bij het sluiten van *Gebruikte cijfers*. De oorzaak stond al in `bewijs.tsx`.
