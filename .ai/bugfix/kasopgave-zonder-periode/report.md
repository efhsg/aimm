# Een onzekere kasopgave blokkeert Verdienkracht

## Symptoom

Bij Samsung Electronics Co Ltd (SSNLF.US) toont Verdienkracht op 5026b2ed
‘Jaarcijfers laden mislukt’ en een lege kaart Jaarcijfers. Opnieuw openen
loopt op dezelfde fout. Registerlevering 2bf83ef798d2 voor LEI 9884007ER46L6N7EI764
levert in Normalisatie zes jaarregels (2020–2025) op. In elk jaar is de
operationele kasstroom open en ook de omzet onzeker, inclusief 2025.

## Oorzaak

Gereproduceerd met Broncache.levering op die registervermelding en
normalisatie.normaliseer(levering, ()). In ondernemingen/kasstroom.py geeft
kasopgave bij een onduidelijke periode, valuta of grondslag alleen een reden.
Ook bij verschillende activiteiten bestaat die vorm. herkomst.vul_aan behandelt
elke gevulde kasopgave als een opgave met periode. _kas leest start ook als
er geen posten zijn. KeyError('start') breekt werk_bij af voordat de reeks
en analyse bewaard zijn. Dit is ook de fout in het API-log voor deze LEI.

De onzekerheid heeft hier een tweede oorzaak. De ESEF-bestanden bevatten
dezelfde perioden in KRW en USD. De omzet over 2021 is in de verslagen
2021 en 2022 telkens 279.604.799 miljoen KRW, maar respectievelijk
244.388.604 en 216.555.107 duizend USD. Ook voor 2022 blijft de omzet in KRW
gelijk en verandert het USD-bedrag in het volgende verslag. In dezelfde
levering noemt EODHD voor balans, kasstromen en resultatenrekening KRW.
De keuze tussen valuta valt buiten dit herstel en krijgt een eigen specificatie.

## Gewenst gedrag

Normalisatie behoudt een kasopgave met alleen een reden zonder er bedragen,
periode of bronposten bij te verzinnen. De analyse kan worden bewaard en
Verdienkracht laat zien waarom de kasstromen open blijven. De selectie van
bedragen en de herkomst van onderbouwde kasstromen blijven intact.

## Acceptatie

Open Samsung met bovenstaande levering in de testomgeving en open opnieuw
zonder verversen. Controleer dat de analyse bewaard is, de verwerkingsfout
wegblijft en dat bij een onbesliste kasopgave de reden zichtbaar blijft.
Controleer daarnaast bij een eenduidige
kasopgave uit de broncache dat bedrag, periode en bron van de operationele
kasstroom gelijk blijven aan de startversie.
