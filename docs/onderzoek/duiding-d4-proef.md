# D4 — Ahold Delhaize in één echte Codex-sessie

De [eigenaarproef](../../.ai/features/.archive/d4-geintegreerde-dialoog/spec.md#acceptatietest-eigenaar)
is voor de drie echte beurten uitgevoerd met de AIMM-applicatiecode van
`fdacd8f`, vanuit werkmap `66681d5`. De browser gebruikte de geïsoleerde
testdatabase met AD.AS uit `loop-65` nr. 2 (13 bestanden). Alleen de tijdelijke
Duiding-worker gebruikte de bestaande AIMM-aanmelding bij ChatGPT. Hij is na
de proef gestopt. Model in alle drie de antwoorden was `gpt-6.3-astra`.

## Wat de specialist antwoordde

1. **Fundamentele belegger, groeikaart.** “Waarom groeide de winst per aandeel
   harder?” De groepswinst steeg van 2.246 naar 2.264 miljoen EUR (+0,8%),
   de verwaterde winst per aandeel van 2,17 naar 2,50 EUR (+15,2%).
   De specialist wees op de afname van het geschatte gemiddelde aantal
   aandelen van ≈ 1.035,0 naar ≈ 905,6 miljoen en hield de inkoopprijs open.
2. **Tegenstem, groei en aandelen.** “Bewijst dat verschil dat de inkoop
   waarde creëerde?” De tegenstem nam de eerdere verklaring mee en plaatste
   er een andere beginperiode naast. In 2022 bedroeg de winst per aandeel
   2,54 EUR, in 2025 2,50 EUR. De aantallen bleven als schatting gemarkeerd.
   Het oordeel over waardecreatie bleef open bij gebrek aan inkoopprijzen
   en onderbouwde waarden op de inkoopmomenten.
3. **Tegenstem, zelfde kaarten.** “Wat blijft er ondanks dat voorbehoud
   overeind?” De specialist herkende het voorbehoud, hield de aantallen
   geschat en de economische meerwaarde open. De verhouding van de inkoop
   tot de kas na leases en rente is nagerekend met bedragen uit het pakket.
   4.998 / 9.940 × 100% = 50,3% over 2021–2025. De specialist liet de dekking
   van alle uitkeringen open. De kasvergelijking bewijst op zichzelf geen
   oorzakelijk verband tussen inkoop en de volledige daling van het aantal aandelen.

## Wat is gecontroleerd

- De tienjaarskaart is geweigerd toen het gesprek op vijf jaar bleef. Daarna
  is de vijfjaarskaart toegevoegd. Tijdens de tweede beurt is de pagina herladen.
  Vóór de derde beurt is het gesprek gesloten en heropend.
- De database telde drie voltooide beurten, één gesprek, één niet-lege
  sessiekoppeling, één basis en één cijferpakket. Het pakket stond ongewijzigd
  in elke modelinvoer. De drie voorvertoningen kwamen elk exact overeen met
  de opgeslagen modelinvoer onder **Gebruikte cijfers**.
- Na het stoppen van de worker zijn de drie antwoorden opnieuw geopend.
  De bedragen bleven zichtbaar. **Herkomst** bij het geschatte aantal in 2025
  liet de berekening 2.264 / 2,50 = ≈ 905,6 miljoen zien, met afrondingsbereik
  903,6–907,6 miljoen en het voorbehoud over de winst voor gewone aandeelhouders.

De proef bevestigt deze ene sessie. De proeven met uitval, stoppen en een
vervangende gegevensbasis zijn afzonderlijk uitgevoerd met de testdienst
in [AIMM #175](../../.ai/features/.archive/d4-geintegreerde-dialoog/implementation/report.md).
