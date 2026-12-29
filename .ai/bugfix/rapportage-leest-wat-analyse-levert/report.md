# Rapportage schrijft zelf wat de analyse-uitkomst al levert

## Symptoom

Afwijking van de [Architectuur](../../../CLAUDE.md#architectuur). De afspraak: "Rapportage toont de
opgeslagen analyse-uitkomst in gedeelde grafieken en tabellen met de betekenis en eenheden uit de
analyse."

De architectuuraudits van 28 en 29 december 2026 vonden de klasse "Rapportage legt betekenis vast".
Een inventaris van `frontend/app` op `main` (`7034c71`) telde 52 gevallen in 31 bestanden. Er is geen
fout bedrag gevonden en niets afwijkends op het scherm gezien.

Dit rapport is **deel 1** van het herstel: de gevallen waarin de analyse-uitkomst de naam, formule,
status of het voorbehoud al bevat en het scherm die toch zelf schrijft of afleidt. Deel 2 volgt apart:
wat het scherm zelf uitrekent, indeelt, per model kiest of uit tekst afleidt.

Voorbeelden, nagelezen in de code:

| Schermcode | Wat zij zelf schrijft of afleidt | Waar de uitkomst het al levert |
|---|---|---|
| [vergelijking.tsx](../../../frontend/app/vergelijking.tsx) | plakt bij een bank "vóór belasting" achter de naam van de maat | `RENDEMENT` in [banken.py](../../../backend/aimm/analyse/banken.py) |
| [rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx) | stelt de titel "Rendement op … vóór belasting" samen als de kaart geen titel heeft | dezelfde naam in de uitkomst |
| [rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx) | de formule van de operationele marge als vaste zin | `uitleg` in [ondernemingen.py](../../../backend/aimm/analyse/ondernemingen.py) |
| [kerncijfers.tsx](../../../frontend/app/verdienkracht/kerncijfers.tsx) | de namen "Operationele marge" en "Rendement op aangewend kapitaal" | `maat` en de maten van het kapitaal |
| [winstkwaliteit.tsx](../../../frontend/app/verdienkracht/winstkwaliteit.tsx) | de staaf "Rente en dividend" | "Saldo van rente en dividend" in [kasstroom.py](../../../backend/aimm/analyse/kasstroom.py) |
| [herinvestering.tsx](../../../frontend/app/verdienkracht/herinvestering.tsx) | een eigen lijst met "gerapporteerd" en "geschat uit afschrijvingen" | `status` in [herinvestering.py](../../../backend/aimm/analyse/herinvestering.py) |
| [index.tsx](../../../frontend/app/verdienkracht/index.tsx) | een eigen voorbehoud voor een eerder opgeslagen uitkomst | `voorbehoud` per periode in de kerncijfers |
| [vergelijking.tsx](../../../frontend/app/vergelijking.tsx) | de maatstaven per rekenmodel | `toetscijfers` geeft per model naam en formule |
| [dialoog/cijfers.tsx](../../../frontend/app/dialoog/cijfers.tsx) | leest uit de schermtekst of een cijfer geschat is | de markering en status per cijfer in de uitkomst |

## Oorzaak

Analyse levert getallen en codes, en bij een deel van de maten ook naam, formule of uitleg. Elke kaart
heeft eigen woordenlijsten en zinnen. Waar de uitkomst het gegeven later ook ging leveren, bleef de
tekst in de kaart staan. Een eerder herstel
([rapportage-beslist-zelf](../.archive/rapportage-beslist-zelf/report.md)) behandelde vijf gevallen en
liet de rest staan. De architectuurcontrole ziet `frontend/app` niet.

## Gevolg

Een naam, formule of voorbehoud kan in Analyse wijzigen en op het scherm blijven staan. De belegger
leest dan een andere formule dan waarmee is gerekend. Het cijferpakket van de dialoog leest het scherm
terug, dus dezelfde tekst wordt ook invoer voor het model.

## Gewenst gedrag

Geen bedrag wijzigt. De bouwer kiest de bewerking.

1. **Het scherm leest wat de uitkomst al levert.** Bevat de opgeslagen uitkomst de naam, formule,
   status of het voorbehoud, dan toont het scherm die en schrijft het geen eigen versie. Dat geldt voor
   de voorbeelden hierboven en voor elk verwant geval dat de bouwer vindt.
2. **Geen nieuw veld.** Levert de uitkomst het gegeven niet, dan hoort het geval bij deel 2. Meld het
   in het bouwrapport en laat het staan.
3. **Vaste uitleg mag blijven.** `CLAUDE.md` staat vaste uitleg in Rapportage toe zolang zij niet
   afhangt van cijfers, rekenmodel, grondslag of brontekst. Verplaats zulke tekst niet.
4. **Zichtbare wijzigingen alleen waar de naam nu verschilt.** Bekend is één geval: de staaf
   "Rente en dividend" krijgt de naam uit de uitkomst. Noem elk ander geval in het bouwrapport. Op
   375 pixels breed breekt een naam alleen tussen woorden af.
5. **Het cijferpakket blijft gelijk**, op dezelfde gewijzigde namen na.

De klasse van dit deel is weg als de schermcode geen naam, formule, status of voorbehoud meer bevat
die de opgeslagen uitkomst voor dezelfde maat ook levert.

## Acceptatie

Te bewijzen met de twaalf aandelen in de app en de leveringen in de gedeelde broncache.

1. Open **Verdienkracht** van Ahold Delhaize (`AD.AS`). De tegels, de titel van de rendementskaart en
   de formule onder de marge tonen dezelfde tekst als op de startversie.
2. In de kaswaterval van Ahold Delhaize heet de staaf "Saldo van rente en dividend". Het bedrag is
   gelijk aan de startversie. Op 375 pixels breed loopt niets over.
3. Het lastigste geval, een bank: open **Verdienkracht** van Bank of America (`BAC.US`). De
   rendementskaart heet "Rendement op eigen vermogen vóór belasting", zoals op de startversie.
4. Vergelijk Bank of America met Ahold Delhaize. Namen, maatstaven en de melding over andere
   maatstaven zijn gelijk aan de startversie.
5. Open de herinvestering van Shell (`SHELL.AS`). `≈` en "geschat uit afschrijvingen" staan bij
   dezelfde jaren als op de startversie.
6. Kopieer het cijferpakket van **Verdienkracht** van Ahold Delhaize. Het is gelijk aan dat van de
   startversie, op de naam van de staaf uit stap 2 na.
