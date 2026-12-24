import re
from collections import Counter
from datetime import UTC, datetime
from types import SimpleNamespace

from aimm.app import melding, opmerking
from aimm.normalisatie import PUBLICATIEKEUZE, gegevensbasis, voorbehoud
from aimm.opslag import Bronfout


def reeks(uur, model="onderneming", jaren=True, reden=None, bevestigd=True, versie=PUBLICATIEKEUZE):
    return {"opgehaald_op": f"2026-12-01T{uur:02}:00:00+00:00", "model": model, "jaren": [{}] if jaren else [],
            "reden": reden, "bevestigd": bevestigd, "publicatiekeuze": versie}


def test_keuze_hangt_alleen_af_van_de_opgeslagen_reeksen():
    basis = {2: reeks(2), 1: reeks(1)}
    assert gegevensbasis(basis) == 2
    # Een nieuwere reeks zonder jaren, met reden, onbevestigd of van een oudere versie verdringt niets.
    onbruikbaar = {
        3: reeks(3, jaren=False, reden="Geen jaarcijfers."),
        4: reeks(4, model=None, bevestigd=False, reden="ISIN wijkt af."),
        5: reeks(5, versie=PUBLICATIEKEUZE - 1),
        6: None,
        # Leesbare jaren, maar een nodig verslag of rapportpakket was onbereikbaar.
        7: {**reeks(7), "onbereikbaar": [{"soort": "rapportpakket", "boekjaar": 2025}]},
    }
    for nummer, kandidaat in onbruikbaar.items():
        assert gegevensbasis({**basis, nummer: kandidaat}) == 2
    # Een nieuwe bevestigde indeling geldt, ook zonder jaren.
    assert gegevensbasis({**basis, 3: reeks(3, model=None, jaren=False, reden="Geen passend model.")}) == 3
    # Zonder bevestigde reeks blijft de nieuwste zichtbaar met haar reden.
    assert gegevensbasis({1: reeks(1, bevestigd=False), 2: reeks(2, bevestigd=False)}) == 2


def test_alleen_een_nieuwere_levering_verdringt_een_onleesbare_keuze():
    # Na een nieuwe publicatiekeuze zijn de cijfers van levering 2 verouderd en nu niet opnieuw te berekenen.
    onleesbaar = reeks(2, versie=PUBLICATIEKEUZE - 1)
    assert gegevensbasis({1: reeks(1), 2: onleesbaar}, 2, {2}) == 2
    assert gegevensbasis({2: onleesbaar, 3: reeks(3)}, 2, {2}) == 3


def test_een_melding_verdringt_geen_andere():
    """Toets wat herstel vraagt: soort fout, bron, bestand, verzoek en publicatie. De zinsbouw is vrij."""
    def woorden(tekst):
        return Counter(re.findall(r"\w+", tekst.casefold()))

    VERZOEK = "bevestig", "nl0011540547", "abn.as"

    def herstelplekken(tekst):
        """Elk bestand met de levering en wat het verzoek van de bevestiging aanwijst. De plek mag voor of na haar bestanden
        staan: ervoor telt de laatst genoemde levering, erna de eerste."""
        delen = re.split(r"\b([a-f]{12})\b", tekst.casefold())

        def lees(delen, welke):
            plek, uit = None, []
            for i, deel in enumerate(delen):
                if i % 2:
                    uit.append((deel[0], plek))
                elif nummers := re.findall(r"levering\D{0,9}\b(\d+)\b", deel):
                    plek = nummers[welke], *(w for w in VERZOEK if w in deel)
            return Counter(uit)
        return lees(delen, -1), lees(delen[::-1], 0)

    def tijd(uur):
        return uur and datetime(2026, 12, 1, uur, tzinfo=UTC)

    def nu(tijden, onleesbaar=None, gebreken=None, onbereikbaar=()):
        """Levering 1 is gekozen en volledig; elke andere heeft alleen een ophaaltijd. De oude opvraag begon om 3 uur."""
        opslag = SimpleNamespace(gebreken=lambda id: (gebreken or {}).get(id, []), opgehaald_op=lambda id: tijd(tijden[id]))
        reeksen = {id: None for id in tijden} | {1: {**reeks(1), "onbereikbaar": onbereikbaar}}
        return melding(opslag, reeksen, 1, "Oude fout", tijd(3), onleesbaar), opmerking(opslag, 1, onleesbaar)

    def dicht(plek, bron, digest):
        return Bronfout(plek, PermissionError(13, "Permission denied"), digest * 64, bron)

    # Alleen een aantoonbaar latere levering laat de opvraagfout vervallen, ook als zij nog geen reeks heeft.
    hoofd = dicht("levering 2", "GLEIF", "a")
    for uur, vervallen in ((2, False), (3, False), (None, False), (4, True)):
        tekst, _ = nu({1: 1, 2: uur}, {2: hoofd})
        assert ("Oude fout" not in tekst) == vervallen and "toegang" in woorden(tekst)
    # Het voorbehoud bij de getoonde cijfers blijft naast de opvraagfout en de leesfout staan.
    tekst, _ = nu({1: 1, 2: 2}, {2: hoofd}, onbereikbaar=[{"soort": "jaarverslag", "boekjaar": 2025, "landen": ["GB"]}])
    assert "Oude fout" in tekst and {"2025", "gb", "2", "gleif", "a" * 12, "toegang"} <= woorden(tekst).keys()
    # Een leesfout bij alleen een oudere levering maakt volledige cijfers niet mislukt.
    tekst, naast = nu({1: 4, 2: 2}, {2: hoofd})
    assert tekst is None and "toegang" in woorden(naast)
    # Lezen stopt bij de eerste fout; de controle vindt de rest. Hetzelfde GLEIF-bestand is op twee plekken onbereikbaar.
    verzoek = "bevestiging NL0011540547 ABN.AS van levering 2"
    gebreken = [hoofd, *(dicht("levering 2", f"verslag-{d}", d) for d in "cde"), dicht(verzoek, "EODHD", "b"), dicht(verzoek, "GLEIF", "a")]
    verwacht = Counter([(d, ("2",)) for d in "acde"] + [(d, ("2", *VERZOEK)) for d in "ab"])
    beschadigd = Bronfout("levering 2", ValueError("Beschadigd bronbestand."), "f" * 64, "rapport.zip")
    for eerste, extra in ((hoofd, []), (beschadigd, [("f", ("2",))])):
        tekst, _ = nu({1: 1, 2: 4}, {2: eerste}, {2: gebreken})
        assert verwacht + Counter(extra) in herstelplekken(tekst)
        aantal = woorden(tekst)
        assert [aantal[w] for w in ("gleif", "eodhd", "verslag")] == [2, 1, 3]
        assert "toegang" in aantal
    # Als enige fout bij de gekozen levering noemt alleen de regel zelf de levering; geen andere kop kan dat verhullen.
    _, naast = nu({1: 1}, gebreken={1: [Bronfout("levering 1", ValueError("Beschadigd bronbestand."), "f" * 64, "rapport.zip")]})
    assert Counter([("f", ("1",))]) in herstelplekken(naast) and {"rapport", "beschadigd"} <= woorden(naast).keys()
    # Twee verslagen over hetzelfde boekjaar zijn twee publicaties.
    brits, nederlands = ({"soort": "jaarverslag", "boekjaar": 2021, "landen": [land]} for land in ("GB", "NL"))
    reeksen = {1: {**reeks(1), "onbereikbaar": [brits]}, 2: {**reeks(2), "onbereikbaar": [brits, nederlands]}}
    assert {"gb", "nl"} <= woorden(voorbehoud(reeksen, 1)).keys()
