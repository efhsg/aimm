# Stap 09f — Van bruto kasinvesteringen naar vrije kasstroom

**Status:** draft · Na [09e](../.archive/09e-herkomst/spec.md) en vóór [09](../09-groei-en-herinvestering/spec.md).

## Resultaat

**Hoeveel kas blijft er per euro groepswinst over na investeringen, leases en rente?**

In **Verdienkracht → Van winst naar kas** kan ik beoordelen hoeveel van de winst
in kas terugkomt. Bij Ahold zie ik nu over 2021–2025 een operationele kasstroom
van **292,3%** van de groepswinst. De betalingen zijn al ingelezen. Toch ontbreekt
sinds [09d](../.archive/09d-naamregels/implementation/report.md#veldverschillen-en-hun-reden)
het vervolg. Omgerekend blijft na investeringen **178,6%** van de groepswinst
over en na leases en rente **86,4%**.

Ik vergelijk elk bedrag met de groepswinst over dezelfde jaren, activiteiten en
valuta. Ik zie welke jaren meetellen. Via **Bekijk bedragen → Herkomst** kan ik de
betalingen terugvinden in de publicatie, ook als het totaal onzeker blijft.

09f herstelt de [berekening uit stap 06](../.archive/06-winstkwaliteit/spec.md#bewezen-oplossing).
De vrije kasstroom is de operationele kasstroom min de bruto betalingen voor
bedrijfsmiddelen uit ESEF- of SEC-XBRL. Rechtstreeks gerapporteerde materiële en
afzonderlijk gemelde immateriële aankopen tellen elk één keer mee.
Voor de aanvullende vergelijking gaan alleen leases en rente er nog af
die buiten de operationele kasstroom zijn betaald.

Een algemeen saldo van overige investeringskasstromen telt niet mee en
blokkeert de vergelijking evenmin. De [bronproef](../../../docs/onderzoek/bruto-kasinvesteringen.md#bronproef-ahold-delhaize)
bevestigt dat de getagde aankoop bij Ahold voor alle zes jaren volstaat.
Als een andere gerapporteerde betaling het totaal onzeker maakt, zie ik de
bekende bedragen en begrijp ik waarom de uitkomst een tussenstand is.

[Bestaande testverwachtingen](../../../docs/onderzoek/bruto-kasinvesteringen.md#waar-het-misging)
die de vergelijking alleen vanwege een algemeen restsaldo blokkeren, mogen vervallen.

## Acceptatietest eigenaar

1. Open **Ahold Delhaize → Verdienkracht → Van winst naar kas** met de bestaande
   levering. Over **2021–2025** vergelijk ik in miljoenen euro **31.257** operationeel,
   **19.099** vrij en **9.244** na leases en rente met **10.694** groepswinst.
   Kies **10 jaar**. De [zes beschikbare jaren](../../../docs/onderzoek/bruto-kasinvesteringen.md#jaarbedragen-ahold)
   tellen mee, met **22.783** vrij en **11.195** na leases en rente.
2. Volg in **Herkomst** de [aankoop van 2025](../../../docs/onderzoek/bruto-kasinvesteringen.md#hoe-de-proef-van-2025-te-herhalen)
   naar XBRL-feit f-317. Ik kan **6.989 − 2.564 = 4.425** en
   **4.425 − 1.944 − 261 = 2.220** narekenen.
3. Open dezelfde vergelijking voor [Alphabet in 2025](../../../docs/onderzoek/xbrl-aansluiting.md#bronproef-alphabet).
   Na materiële aankopen resteert in miljoenen USD **164.713 − 91.447 = 73.266**.
   Ik zie dat dit een tussenstand is omdat de totale kasinvesteringen onzeker zijn.
