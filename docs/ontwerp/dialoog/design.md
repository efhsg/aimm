# Dialoog bij een aandeel

Ontwerpvoorstel · 24 december 2026 · [Open de klikproef](voorbeeld.html)

## Resultaat

Bij Ahold Delhaize zie ik dat de winst per aandeel veel harder groeit dan de groepswinst.
Ik kan naast de kaart vragen wat dat verschil verklaart, de gebruikte bedragen openen
en de tegenstem vragen of inkoop daarmee ook waarde heeft gecreëerd. Als ik morgen
terugkom, zie ik welke cijfers de specialist toen gebruikte en kan ik doorvragen.

**Voorstel voor de roadmap.** Geef de geïntegreerde dialoog voorrang als D4.
D1 levert het cijferpakket en D2 de vijf rollen en spelregels. D3 blijft de
[werkwijze voor onderzoek](../../onderzoek/duiding-oogst/ronde-1/README.md).
Een vondst uit mijn gesprek gaat alleen op mijn verzoek naar die oogst.

## Zo werkt het scherm

1. **Open vanuit Verdienkracht of Prijs.** In de kop staat *Dialoog*. *Bespreek deze kaart*
   opent hetzelfde paneel met de kaart geselecteerd. Op een breed scherm blijft de
   analyse ernaast. Vergroten geeft de dialoog alle ruimte. Op de telefoon opent de
   dialoog direct groot en brengt *Toon cijfers* mij terug naar de gekozen kaart.
   Mijn concept blijft staan. Het voorbeeld toont op smalle schermen beide delen onder elkaar.
2. **Kies of hervat.** Gesprekken horen bij de gekozen notering. De lijst toont onderwerp,
   laatste activiteit en eventueel *Wacht op jou*. Per gesprek blijft de AI-dienst vast.
   De rol geldt voor de volgende beurt en blijft voorgeselecteerd. Boven elk antwoord
   staat de werkelijke rol. Een tegenstem in hetzelfde gesprek kent de eerdere lezing.
   Voor een onafhankelijke lezing start ik een nieuw gesprek met dezelfde cijfers.
3. **Stel de vraag.** De gedeelde Tiptap-editor toont mijn eigen woorden. Het
   cijferpakket en de rolinstructie vullen het schrijfvlak niet. *Wat stuur ik mee?*
   geeft vóór verzending inzage in de rol, opdracht, bronnen, peildatum, eigen context
   en de tekst die AIMM doorgeeft. Alleen *Verstuur* of Ctrl/⌘+Enter start de beurt.
   Enter maakt een alinea. Sluiten van het paneel laat een actieve beurt doorlopen.
4. **Lees en controleer.** Het antwoord verschijnt gaandeweg als veilig weergegeven
   Markdown. De kop vermeldt AI-rol en dienst. Een cijferverwijzing opent de bijbehorende
   vastgelegde analyse, met periode, eenheid, status en *Herkomst*. Alleen geldige
   verwijzingen naar meegegeven bronnen worden klikbaar. Een AI-interpretatie blijft
   herkenbaar. Ze wijzigt geen cijfers, oordeel of beslissing.
5. **Ga verder.** Citeer een geselecteerde passage, corrigeer de specialist of beantwoord
   een tegenvraag met een optie of eigen tekst. Een correctie blijft een volgende beurt.
   Bij nieuwe jaarcijfers zie ik *Nieuwere cijfers beschikbaar*. Ik kan de oude basis
   behouden of de nieuwe versie voor het vervolg kiezen. Eerdere antwoorden blijven
   aan hun oorspronkelijke gegevens gekoppeld.

## Verrijking in de editor

De bediening volgt [PromptManagers contextkiezer](https://github.com/efhsg/promptmanager/blob/main/.ai/features/.archive/context-in-quill-editor/spec.md)
en de werkbalk van AI Chat. AIMM gebruikt de [eigen editorselectie](https://github.com/efhsg/aimm-archief/blob/eacf4a1c65b1392931ff3c3369dd7b20e26055f4/project/aimm_techstack.md#L322-L349).

| Handeling | Voorbeeld bij Ahold Delhaize | Wat meegaat |
|---|---|---|
| Rol kiezen of `@tegenstem` | Vraag de tegenstem | Rol-ID en instructieversie voor deze beurt |
| Opdracht kiezen of `/toets` | Wat is het sterkste tegenbewijs voor deze verklaring? | Alleen de bewerkbare vraagtekst zoals ik die verstuur |
| Context invoegen | Mijn aanname dat de inkoop waarde creëerde | Bewerkbare tekst, gemarkeerd als mijn aanname |
| Cijfer of bron invoegen | Winst per aandeel 2025, € 2,50 | Verwijzing op de cursorpositie met ID, periode, eenheid, status en revisie |
| Kaart bespreken | Groei van omzet tot winst | Geselecteerde kaart bij de beurt, met onderliggende waarden uit dezelfde analyse |
| Antwoord citeren | “De aantallen zijn afgeleid” | Geselecteerde passage en verwijzing naar het oorspronkelijke bericht |
| Later bewaren | Een passage opnemen in mijn beleggingsthese | Alleen na mijn keuze, met verwijzing naar gesprek en bronversie |

De keuzelijsten en sneltoetsen gebruiken dezelfde catalogus. Na invoegen is een
opdracht gewone vraagtekst. AIMM bewaart geen opdrachtversie en controleert de
opdracht bij verzending niet opnieuw. Een wijziging in de catalogus blokkeert mijn
vraag dus niet. De backend blijft de rol, citaten en cijferverwijzingen controleren.
De [bestaande notitie-editor](https://github.com/efhsg/aimm-archief/blob/eacf4a1c65b1392931ff3c3369dd7b20e26055f4/frontend/src/components/note-editor.tsx)
biedt een basis voor koppen, nadruk, lijsten, citaten en bronverwijzingen.
Begin in chat met een compacte werkbalk. Voeg slim plakken van Markdown en
herbruikbare context uit notities toe zodra die inhoud in AIMM beschikbaar is.

## Van ontwerp naar werkende dialoog

**Eerste oplevering.** Eén blijvend gesprek per gekozen onderwerp met Codex,
de vijf rollen, de gekozen analysekaart, doorvragen en hervatten. Inclusief
voortgang, stoppen, terugkeer na herladen, gekoppelde tegenvragen en een
zichtbare fout bij ontbrekende login. Een afgebroken antwoord blijft gemarkeerd.
Opnieuw proberen is een expliciete actie. Dubbel klikken levert één beurt op.
Een ontbrekend cijfer blijft open. Zonder bruikbaar pakket benoemt AIMM wat ontbreekt.
De specialist heeft in deze stap uitsluitend de opgeslagen gegevens en de aangeleverde
tekst. Een actualiteitsvraag toont de beperking van die bronnen.

**Volgende verrijking.** Opdrachtcatalogus, eigen contextblokken, losse
bronverwijzingen in de tekst, citaten en de snelkeuze voor de tegenstem.
Vervolgens Claude bij een nieuw gesprek, met dezelfde bediening.
Kies ik in een lopend gesprek een andere dienst, dan zegt AIMM vóór het versturen dat een nieuw gesprek begint,
wat meegaat en welk citaat eerst weg moet. Geen automatische wissel tussen abonnementen.

**Technisch uitgangspunt.** Volg de [chatarchitectuur](https://github.com/efhsg/aimm-archief/blob/eacf4a1c65b1392931ff3c3369dd7b20e26055f4/project/aimm_chat_architecture.md#L108-L146).
Rapportage toont het gesprek. Opslag bewaart geordende berichten, Tiptap-JSON
met schemaversie, afgeleide modelinvoer, gebruikte gegevensversies en voortgang.
De applicatie coördineert via REST en een aparte worker uit dezelfde backendimage.
Per gesprek is één beurt tegelijk actief. SSE hervat bij de laatst ontvangen gebeurtenis.
Duiding verzorgt het contact met Codex via `codex app-server` en met Claude via
`stream-json` en sessiehervatting. Eigen sessievolumes en abonnementen blijven
gescheiden van PM. Een ontbrekende sessie laat de historie leesbaar en vraagt
een expliciete nieuwe start.

[CLAUDE.md](../../../CLAUDE.md#architectuur) bepaalt de modulegrenzen. Duiding is de zesde
module, volgens [besluit 3 van Erwin](../../onderzoek/verhaalmodus.md). Ze stelt de opdracht op,
voert de beurt uit en levert alleen haar eigen uitkomst. De rekenkern blijft ongewijzigd.
De worker is een uitvoeringsproces van de applicatie.

## Acceptatietest eigenaar

1. Open Ahold Delhaize, vijf jaar, met de opgeslagen levering uit `loop-65`.
   Kies de groeikaart en vraag waarom de winst per aandeel harder stijgt.
2. Controleer via het antwoord de [groeiproef](../../../.ai/features/.archive/groei-van-omzet-tot-winst/spec.md#L100-L111).
   Over 2021–2025 stijgt de groepswinst van 2.246 naar 2.264 miljoen EUR (+0,8%)
   en de winst per aandeel van € 2,17 naar € 2,50 (+15,2%).
3. Voeg de [aandelenkaart](../../../.ai/features/.archive/11-kapitaalallocatie/report.md#L39-L44)
   toe. Het gewogen gemiddelde gaat van ≈ 1.035,0 naar ≈ 905,6 miljoen aandelen.
   Beide aantallen blijven herkenbaar als afgeleid. Hieruit volgt geen oordeel
   over de betaalde inkoopprijs.
4. Vraag de tegenstem naar de zwakste aanname. Herlaad tijdens het antwoorden.
   Hetzelfde gesprek gaat verder zonder dubbele beurt. Open vanuit het eerdere
   antwoord de oorspronkelijke bedragen. Controleer ook een onderbroken beurt.

De klikproef bevat vaste voorbeeldantwoorden per rol en tijdelijke geschiedenis.
Hij simuleert de bediening met een eenvoudig schrijfvlak. Tiptap, modelverkeer,
streaming, bronopvraag en herstel na herladen horen bij de bouw.
