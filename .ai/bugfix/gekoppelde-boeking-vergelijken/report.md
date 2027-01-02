# Een eerdere boeking vergelijken met de gekoppelde bronregels

## Symptoom

Bij **Portefeuille bijwerken** meldt AIMM ten onrechte ‘Geen open vragen.’
Gereproduceerd met fictieve gegevens op de vergelijkingscode van `113a6aac`
uit [#384](../.archive/actuele-afwijkingen-tonen/report.md).

Importeer via DEGIRO op 5 januari 2026 tien aandelen Barrick tegen 31 USD.
Verplaats de koop onder Transacties naar een ING-rekening met behoud van het
boekingsnummer. Bied dezelfde DEGIRO-transacties en rekeningmutaties aan zonder
standbestand. De stand bij DEGIRO is nu nul, maar het aandeel blijft ingeklapt
met nul waarschuwingen. Ook wanneer twee gekoppelde verkopen van 20 en 30 stuks
samen niet meer in de eigen verkoop passen, blijft de afwijking verborgen.

## Oorzaak

In [Analyse](../../../backend/aimm/analyse/bronimport.py) beoordeelt
`_al_verwerkt` de koppeling per losse regel. Daarbij ontbreekt de oorspronkelijke
rekening en blijft het gezamenlijke beslag op een eigen boeking buiten beeld.
Daardoor krijgt de rapportage geen afwijking om te tonen. Zie ook de afspraak
over correcties bij [herimport](../../features/.archive/mijn-aandelen-degiro-csv/spec.md).

## Gewenst gedrag

Bij Portefeuille bijwerken toont AIMM direct bij het aandeel wanneer de actuele
boeking niet meer past bij de eerder gekoppelde brongegevens. Analyse toetst
voor beide brokers de bestaande koppeling in haar geheel, inclusief rekening,
boekingssoort en de samenhang van deeluitvoeringen voor zover de bron dat bewijst.
Behoud de toegestane verschillen bij bewust gekoppelde eigen invoer. De controle
verandert geen boekingen en maakt geen dubbele boeking aan. Na herstel verdwijnt
de waarschuwing. Dit betreft opnieuw aangeboden bronregels, ook zonder standbestand.

## Acceptatie

1. Herhaal de proef met Barrick. De rekeningafwijking is zonder openklappen
   zichtbaar en de koop blijft bij ING. Na terugzetten bij DEGIRO is de melding weg.
2. Gebruik de proef uit `backend/tests/test_bronimport.py` met 100 stuks Shell
   op 2 januari 2026 en een eigen verkoop van 50 op 6 januari. Koppel daaraan
   twee verkoopregels van 20 en 30 tegen 31 EUR (620 en 930 EUR, orders o1 en o2).
   Bied dezelfde regels opnieuw aan na wijziging van de eigen verkoop naar 35.
   Alleen bij 35 zie ik de afwijking direct, bij de oorspronkelijke en herstelde
   50 niet. Er blijft één verkoop.

## Reparatie

**Foute aanname:** een koppeling is per bronregel te beoordelen, los van de rekening en van wat er verder aan de boeking hangt.

**Herstel** in [bronimport.py](../../../backend/aimm/analyse/bronimport.py): `_verschil` beoordeelt een boeking met alle
koppelingen van die rekening samen.

- **Door de import gemaakt:** rekening, soort, datum, aantal, bedrag en valuta zijn gelijk aan de bron. Rekening en soort ontbraken.
- **Eigen invoer:** zij past zolang dezelfde bronregels er nu nog samen aan te koppelen zijn. Koppelen en achteraf toetsen
  gebruiken daarvoor één regel, `_verklaart`. Een andere prijs en, bij één regel voor de hele boeking, tot drie dagen verschil
  blijven dus toegestaan.

`_toets_koppelingen` doet dit na het hele voorstel, met de koppelingen zoals zij na de import zijn. Ook een deeluitvoering
die nu niet is aangeboden, telt mee in de som. De toets vervangt de vergelijking per regel in `_al_verwerkt` en boekt niets.

**Bereik:** Portefeuille bijwerken en CSV importeren, voor DEGIRO en ING, ook bij kosten en dividend en bij een regel die in
hetzelfde voorstel verhuist. De bronvermelding bij Transacties gebruikt dezelfde beslissing en noemt nu ook de rekening.
Het scherm is niet gewijzigd: het toont deze waarschuwing al buiten de inklapper.

### Bewijs

Proef met fictieve exports via de API-functies van Portefeuille bijwerken en Transacties, op een eigen PostgreSQL-schema.

| Geval | Uitkomst bij dezelfde bestanden, zonder standbestand |
|---|---|
| 10 Barrick, 5 januari 2026, 31 USD | Ingeklapt, geen waarschuwing |
| Koop naar ING | Aandeel open, waarschuwing direct, stand DEGIRO 0, koop blijft bij ING, niets nieuws |
| Koop terug naar DEGIRO | Waarschuwing weg, ingeklapt |
| Shell, eigen verkoop 50 met regels van 20 en 30 | Geen waarschuwing |
| Eigen verkoop naar 35 | Waarschuwing direct, één verkoop, niets nieuws |
| Eigen verkoop terug naar 50 | Waarschuwing weg |

Losse proeven op Analyse gaven ook een waarschuwing bij een gewijzigde soort, bij een ING-koop op een andere rekening en als
alleen de regel van 20 opnieuw is aangeboden. Een andere eigen prijs en één gekoppelde regel met twee dagen verschil gaven er
geen. Kosten, dividend en verhuizen volgen uit de code en zijn niet apart nagespeeld. De bestaande test over een gelijke stand
bewaakt nu de som en de rekening. `test_bronimport.py`, `test_bijwerken.py`, `test_bezit.py`, `test_isinwissel.py` en de
architectuurcontrole slagen. De volledige testreeks en een browserproef zijn niet gedraaid.

### Open

- Maakt de belegger een gekoppelde eigen boeking groter dan haar bronregels, dan volgt geen waarschuwing. Een deels verklaarde
  boeking is bij het koppelen toegestaan, en de bron bewijst niet dat er geen uitvoering ontbreekt.
- Verdeelt de belegger gelijke regels zonder ISIN over verschillende aandelen en biedt hij er minder aan dan eerder, dan is niet
  bekend welke boeking erbij hoort. AIMM vergelijkt die dan niet en houdt de regel zichtbaar open.

### Herstel van R1-F1

**Gevolg:** verwijderde de belegger alleen de koop en vervielen de kosten in een nieuwe export, dan gaf ‘Dezelfde boeking, nu
gewijzigd’ een `IndexError` en geen voorstel.

**Foute aanname:** heeft een regel in het voorstel geen koppeling, dan gelden de eerdere. Bij een gewijzigde bronregel betekent
leeg juist dat zij niets overnam. De toets zocht daardoor een kostenpost op die in de nieuwe versie niet bestaat.

**Herstel:** `_toets_koppelingen` neemt bij een gewijzigde versie alleen de koppelingen die zij zelf overnam. Andere regels houden
hun eerdere koppelingen, zoals Opslag die bewaart. Dit geldt voor elke vervallen post en beide brokers, bij CSV importeren en
Portefeuille bijwerken.

**Bewijs:** dezelfde proef op Analyse met de startversie `cab4af5c`, de vorige versie en deze versie. Vijf Shell, € 2 kosten,
beide DEGIRO-exports opnieuw aangeboden en gekozen voor de gewijzigde versie.

| Verwijderd | Gewijzigde regel | Uitkomst |
|---|---|---|
| Koop | Zonder kosten | Voorstel met waarschuwing, kosten blijven staan. De vorige versie gaf `IndexError` |
| Niets, alleen de kosten, of beide | Zonder kosten | Voorstel met waarschuwing, niets dubbel |
| Koop | Kosten € 3 | Voorstel. Daarna blijft zichtbaar dat de koop weg is en de kosten afwijken |
| Niets | Kosten erbij | Voorstel. Daarna zichtbaar dat de kosten ontbreken |

In al deze gevallen zijn de boekingen, statussen en meldingen gelijk aan de startversie. `test_kosten_houden_hun_eigen_koppeling`
bewaakt de eerste rij. `test_bronimport.py` en de architectuurcontrole slagen; de databasetests zijn na dit herstel niet
opnieuw gedraaid.

**Open, ook in de startversie:** blijft er geen enkele koppeling over, dan bewaart AIMM de keuze ‘nu gewijzigd’ niet en stelt zij de
vraag bij een volgende import opnieuw. Er komt geen boeking bij.
