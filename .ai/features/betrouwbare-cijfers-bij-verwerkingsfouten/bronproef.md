# Veiligheidsproef met Ahold Delhaize en Nike

**Uitslag op 3df12a4 · onvoldoende** · 30 december 2026 · PromptManager, project 36, AI-run 31768.
[Reproductie en opgeslagen versies](../../bugfix/.archive/bewaarde-cijfers-bij-opslagfout/report.md#bewijs-en-reproductie).

De proef gebruikte de browser, de API en een eigen PostgreSQL-database. De leveringen van AD.AS en
NKE.US kwamen uit de alleen-lezen lijst `loop-65`. Alleen het proefproces kreeg de historische fout
uit [AIMM #79](../.archive/06a-kas-na-leases/implementation/report.md#L68). Een teken in de herkomst
van bronfeit `f-329` was als `Decimal` niet als JSON op te slaan. Destijds raakte dit zes van twintig
leveringen. In deze proef is de fout uitsluitend bij Ahold aangebracht.

| Stap | Publicatiekeuze van reeks en analyse in de database | Verdienkracht bij openen |
|---|---|---|
| Begin | 164 en 164 | Kaart Herinvestering zichtbaar |
| Bewaren jaarreeks mislukt | 164 en 164 | Verbindingsmelding, kaart weg |
| Herstel | 165 en 165 | Kaart terug |
| Bewaren analyse mislukt | 164 en 165 | Verbindingsmelding, kaart weg |
| Herstel | 164 en 164 | Kaart en herkomst terug |

[De referentie](../.archive/een-vorm-voor-een-cijfer/report.md#L55) voor Ahold 2025 in miljoenen EUR
geeft 2.564 − circa 2.186 = circa 378. Het gerapporteerde bedrag staat in de grafiek en bij de herkomst.
De ophaaldatum was 20 december 2026. Nike bleef over 2022–2026 bruikbaar.

Bij beide fouten gaf [openen](../../../backend/aimm/app.py#L489) drie keer HTTP 500.
[Alleen lezen](../../../backend/aimm/app.py#L437) gaf HTTP 200 met de oude analyse en zonder waarschuwing.
[De server](../../../backend/aimm/app.py#L305) kan de jaarreeks al hebben vastgelegd vóór het bewaren
van de analyse mislukt. [Het scherm](../../../frontend/app/verdienkracht/jaarcijfers.ts#L53) behandelt
de fout als verbindingsverlies en probeert het [na twee seconden opnieuw](../../../frontend/app/verdienkracht/jaarcijfers.ts#L90).

De proef toonde geen gegevensverlies, verkeerd bedrag of incident op de liveversie aan.
Een eerste mislukte verwerking zonder eerdere analyse en de presentatie na reparatie zijn nog onbewezen.
