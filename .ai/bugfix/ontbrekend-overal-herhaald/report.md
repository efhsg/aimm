# Een ontbrekend bedrag herhaalt zijn technische reden op elke plek

## Symptoom

Bij Shell ontbreekt het bedrijfsresultaat voor 2021–2025. **Verdienkracht** toont
daarom geen marge en geen rendement op kapitaal. Dat is op zichzelf juist.
Maar de pagina van 1.135 woorden toont dezelfde reden 21 keer:

- vier keer in de kerncijfers voor marge en rendement, ook bij "Vergelijking niet vast te stellen";
- één keer onder **Waar blijft elke 100 USD omzet?**;
- tien keer in **Bekijk bedragen**, dat bij een ontbrekende marge vanzelf opengaat;
- zes keer onder **Rendement op aangewend kapitaal**.

De reden is geschreven voor de bouwer, niet voor de belegger: "De post
shel:InterestAndOtherIncome omvat volgens de ESEF-verankering baten binnen én
buiten de bedrijfsvoering … (in 2 versies van het jaarverslag over 2025)".
De belegger moet zoeken naar wat wél vaststaat. Dat zijn de omzet, de omloop
en de kasstromen. Twee grafieken blijven half leeg. **Waar blijft elke 100 USD
omzet?** toont alleen omzet. **Welke factor draagt het rendement?** toont alleen
de omloop, tot index 142.

Gezien op 20 december 2026 op `main` (`65032b2`) via
http://aimm-dev.localhost:8504/?verdienkracht=26, opgehaald op dezelfde dag.

## Oorzaak

- Normalisatie legt per bedrag één technische reden vast. Die is bedoeld voor
  **Herkomst**. Analyse geeft die reden ongewijzigd door aan elke afgeleide maat
  en elk jaar.
- Rapportage toont elke ontvangen reden ter plekke:
  [kerncijfers.tsx](../../../frontend/app/verdienkracht/kerncijfers.tsx#L14),
  [rendement.tsx](../../../frontend/app/verdienkracht/rendement.tsx#L105),
  [rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx#L16) en
  de tabel, die bij een ontbrekende marge vanzelf opengaat
  ([rapport.tsx](../../../frontend/app/verdienkracht/rapport.tsx#L43)).
- Niemand beslist welke ontbrekende gegevens één gezamenlijke oorzaak hebben.
  Niemand vertaalt die oorzaak naar wat de belegger ermee moet.

[Conceptspec 09g](../../features/09g-bedrijfsresultaat/spec.md) lost de oorzaak
bij Shell zelf op. Het herhalingspatroon blijft dan bestaan voor elke onderneming
waarvan een bedrag open blijft, zoals volgens 09g ExxonMobil.

## Gewenst gedrag

**Eén melding per oorzaak, in beleggerstaal.**

1. Analyse groepeert ontbrekende maten naar hun gemeenschappelijke oorzaak.
   Per oorzaak levert ze één korte zin: wat ontbreekt, waarom in gewone woorden,
   en welke maten en jaren erdoor wegvallen.
   Voorbeeld: "Shell vermeldt geen bedrijfsresultaat. Daardoor ontbreken marge
   en rendement op kapitaal voor 2021–2025. Omzet, omloop en kas staan vast."
2. Rapportage toont die zin één keer, bij het eerste onderdeel dat erdoor
   wegvalt. Elk ander leeg getal toont **Ontbreekt** met een korte verwijzing.
   Status en periode blijven zonder kleur leesbaar.
3. De technische reden met begrip, publicatie en versies blijft in **Herkomst**.
4. Een grafiek toont alleen wat haar vraag beantwoordt. Ontbreekt de kern,
   dan vervalt de grafiek of krijgt ze een titel die past bij wat overblijft.
   De bouwer kiest welke van de twee.
5. **Bekijk bedragen** opent niet vanzelf om ontbrekende waarden te tonen.

Verander geen uitkomsten. Wat vaststaat, blijft staan.

## Acceptatie

Open **Verdienkracht** voor een onderneming waarvan het bedrijfsresultaat open
blijft: Shell zolang 09g niet is uitgevoerd, anders ExxonMobil.

1. De oorzaak staat één keer in gewone taal op het scherm. Er staan geen
   XBRL-begrippen of versie-aantallen buiten **Herkomst**.
2. Marge en rendement tonen **Ontbreekt** met een verwijzing, in kerncijfers,
   grafieken en tabel.
3. Omzet, omloop en kasstromen staan ongewijzigd. Bij Shell 2025 is dat
   266.886 omzet, 91,9 omloop en 42.863 − 18.947 = 23.916 kas na investeringen.
4. Geen grafiek stelt een vraag die ze niet beantwoordt.
5. Bij Ahold Delhaize verandert niets aan de pagina.
