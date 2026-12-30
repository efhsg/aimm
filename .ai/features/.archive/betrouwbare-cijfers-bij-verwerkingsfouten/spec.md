# Welke cijfers kan ik na een mislukte verwerking nog gebruiken?

**Vervallen · 30 december 2026**: gedekt door bugfixlus #323 · [Roadmap](../../../../docs/roadmap.md#fundament-onder-de-volgende-stappen) · [Veiligheidsproef](bronproef.md)

## Resultaat

Bij het openen van Verdienkracht kan ik na een mislukte verwerking nog beoordelen hoeveel Ahold Delhaize
in 2025 boven de geschatte vervangingsbehoefte investeerde. Ik zie 2.564 miljoen EUR aan gerapporteerde
investeringen en een geschatte behoefte van 2.186 miljoen EUR. Het verschil van 378 miljoen EUR blijft
een **schatting**. Ik zie ook dat de volgende verwerking mislukte. Ik kan uit deze cijfers dus geen
conclusie trekken over een nieuwere publicatie.

In de [veiligheidsproef](bronproef.md) bleef die analyse bewaard, maar de kaart verdween.
Het [bugfixrapport](../../../bugfix/.archive/bewaarde-cijfers-bij-opslagfout/report.md) is de herstelopdracht.
Deze spec legt vast wanneer de bescherming bij verwerking volstaat voor de
[proef met een snellere lus](../../sneller-live-met-een-controle-per-taak/spec.md). Eén herstel en één
proefverslag volstaan voor beide dossiers.

## Welke uitkomst geldt?

- **De applicatie** bepaalt bij verwerking van een nieuwe of bestaande levering welke volledige analyse
  nog bij de onderneming hoort. Een mislukking bij één onderneming laat de andere bruikbaar. Bij openen
  krijgt de belegger de laatste betrouwbare analyse en de beperking samen, ook na een herstart of in een
  nieuw venster. Een geslaagde leesactie alleen maakt die beperking niet ongedaan.
- **Opslag** bewaart de uitkomsten van de afzonderlijke stappen. **Analyse** bepaalt bedragen, status
  en herkomst. Is de jaarreeks al vernieuwd en de analyse nog oud, dan blijven de bedragen en het bewijs
  van de oude analyse bij elkaar. Als de samenhang niet vaststaat, blijft de afhankelijke uitkomst
  open met de reden. Hetzelfde geldt bij een eerste verwerking zonder eerdere analyse.
- **Rapportage** laat bij openen volgens de [huisstijl](../../../../docs/ontwerp/design.md#L101) zien
  dat bijwerken mislukte, tot welk boekjaar de getoonde cijfers lopen en wanneer ze zijn opgehaald.
  Een verwerking die al is mislukt houdt het scherm niet in een reeks verbindingspogingen.
  Bij opnieuw openen na geslaagde verwerking vervalt alleen deze waarschuwing.

Een fout bij een uitzonderlijke publicatie kan pas na livegang blijken. Een verkeerde koppeling,
verlies van eerdere uitkomsten of schijnzekerheid houdt de snelheidsproef tegen.
De [architectuur](../../../../CLAUDE.md#architectuur) blijft gelden. Geen nieuwe berekening, periodieke
controle of aparte melding aan Erwin. De bestaande luscontroles blijven tijdens het herstel actief.

## Bewezen oplossing

[Bij verversen](../../../../backend/aimm/app.py#L1316) kan de applicatie een verwerkingsfout melden.
[De bestaande melding](../../../../frontend/app/verslagmelding.tsx#L28) kan de eerdere periode en
ophaaldatum tonen. Gebruik die taakverdeling ook bij openen. De proef bewijst dat de analyse nog
leesbaar is. Of de hele route haar met de juiste beperking toont, moet het herstel nog bewijzen.

## Acceptatietest eigenaar

Gebruik het [proefverslag van het herstel](../../../bugfix/.archive/bewaarde-cijfers-bij-opslagfout/report.md#acceptatie)
zodra het beschikbaar is. Vul op dezelfde versie alleen ontbrekend bewijs aan.

1. Open Ahold tijdens elk van de twee opslagfouten in een nieuw venster. Ik zie de drie bedragen,
   de schattingsmerken en de waarschuwing met boekjaar 2025 en ophaaldatum 20 december 2026.
   Nike blijft bruikbaar. Na herstel verdwijnt de waarschuwing bij opnieuw openen.
2. Controleer tijdens de analysefout ook de herkomst en de versie van de getoonde analyse tegen
   de vorige bewaarde uitkomst. Alleen bedragen vergelijken mist hier de fout. Bij opnieuw lezen
   zonder herverwerking blijft de waarschuwing bij de eerdere analyse.
3. Gebruik voor de eerste verwerking dezelfde Ahold-levering uit de alleen-lezen cache in een lege
   proefomgeving. Mislukt het bewaren, dan zie ik waarom de bedragen open blijven. Na wegnemen van
   de fout geeft opnieuw openen de betrouwbare cijfers terug zonder nieuwe bronvraag.

Leg per fout vast wat bewaard bleef en wat de belegger zag. Ontbreekt bewijs voor een van beide,
dan blijft de vaste opslagcontrole staan.
