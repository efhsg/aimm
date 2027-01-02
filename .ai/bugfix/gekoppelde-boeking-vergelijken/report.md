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
