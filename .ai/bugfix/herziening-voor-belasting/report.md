# Eerdere winst vóór belasting verdwijnt uit beeld

## Symptoom

Op 2ee4663e toont Verdienkracht bij deze banken en verzekeraars voor 2022
het bedrag uit het verslag over 2023 zonder de eerdere waarde. Bij ASR
verandert zelfs het teken. Reproductie op de gedeelde broncache via
Broncache.levering, normalisatie.normaliseer en analyse.analyseer.
Winst of resultaat vóór belasting, in miljoenen EUR.

| Aandeel en levering | 2021 | 2022 in verslag 2022 | 2022 in verslag 2023 |
|---|---:|---:|---:|
| ASRNL.AS register cea1cca4fbbf | 1.209 | 929 | −2.323 |
| NN.AS loop-65 nr. 11 | 4.010 | 1.660 | 1.747 |
| SAMPO.HE loop-65 nr. 12 | 3.171 | 1.863 | 2.744 |
| NDA-FI.HE loop-65 nr. 9 | 4.936 | 4.768 | 4.762 |

## Oorzaak

Sinds #357 kan de volgorde van deze verslagen worden vastgesteld.
Normalisatie bewaart beide waarden in de opgaven. Analyse toetst in
vergelijking.py de door het model aangemelde maatstaven, zoals rendement.
Bij alle vier ontbreekt minstens één rendement over 2021–2022 wegens een
onzekere balans. Ook een berekenbaar rendement bewijst op zichzelf niet
of de winst is herzien. Bij het jaarbedrag zelf toetst met_jaargrenzen
de kalender, maar ontbreekt de vergelijking van de gepubliceerde bedragen.
Rapportage toont wat Analyse bij het bedrag meegeeft.

## Gewenst gedrag

Bij banken en verzekeraars maakt Analyse een aantoonbare herziening van
het getoonde jaarresultaat vóór belasting in Verdienkracht herleidbaar.
Bij het bedrag zijn het boekjaar, de eerdere en geldende waarde, de eenheid
en de betrokken verslagen herkenbaar, ook als het rendement open is.
De geldende waarde en de selectie van Normalisatie blijven intact.
Vergelijk hetzelfde begrip over dezelfde periode in dezelfde valuta.
Gelijke kopieën tellen eenmaal. Een onbeslist conflict is geen herziening.

Onderscheid de eerdere opgave bij het bedrag van een waarschuwing over
het verloop. Volg voor die waarschuwing het kwaliteitskader onder
Vergelijking bij herzieningen, met de bestaande drempels en het eerdere
verloop. Een klein verschil blijft bij het bedrag na te gaan zonder het
als vertekening te presenteren.

## Acceptatie

Open de vier leveringen in de testomgeving en controleer bij 2022
de twee opgaven uit de tabel. Bij ASR en Sampo is het effect op het
verloop vanaf 2021 zichtbaar, bij NN en Nordea geeft de wijziging van
deze post geen waarschuwing over het verloop. Bij Sampo geven dubbele
pakketten geen dubbele melding. De gelijke opgaven over 2021 leveren
geen herziening op. Controleer ook dat een eerder bewaarde analyse het
herstel bij openen krijgt zonder nieuwe bronopvraag.
