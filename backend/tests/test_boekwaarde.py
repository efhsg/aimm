"""Een aannemelijk maar verkeerd getal op Prijs van een bank: een instrument dat ten onrechte of twee keer van het eigen
vermogen afgaat, een onbekende post die als gewoon telt, een tegenspraak die van de leesvolgorde afhangt, een grens die
de verkeerde kant op wijst, en een teller uit de toelichting die alleen bij de afgeronde winst per aandeel past."""

from collections import namedtuple
from datetime import date
from decimal import Decimal

from types import SimpleNamespace

import pytest

from aimm.analyse.boekwaarde import verhoudingen
from aimm.normalisatie import boekwaarde, toelichtingsbewijs
from aimm.normalisatie.lezers import banktoelichting

Publicatie = namedtuple("Publicatie", "referentie gepubliceerd bekend_op verslagperiode")
TOTAAL, PREFERENT = "us-gaap:StockholdersEquity", "us-gaap:PreferredStockValue"
GEWOON, WINSTEN = "us-gaap:CommonStockValue", "us-gaap:RetainedEarningsAccumulatedDeficit"


@pytest.mark.parametrize("staat, bedragen, kolom, aftrek, vast", [
    ({TOTAAL: {PREFERENT: 1, GEWOON: 1, WINSTEN: 1}}, {}, 20, [20], True),
    # Een subtotaal met hetzelfde instrument eronder: één aftrek.
    ({TOTAAL: {"x:Kapitaal": 1, WINSTEN: 1}, "x:Kapitaal": {PREFERENT: 1, GEWOON: 1}}, {}, 0, [20], True),
    # Gemeld, maar buiten het totaal.
    ({TOTAAL: {GEWOON: 1, WINSTEN: 1}, "x:Alles": {TOTAAL: 1, PREFERENT: 1}}, {TOTAAL: 80}, 0, [], True),
    ({TOTAAL: {"x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {}, 0, [], False),
    # De kolom bewijst het instrument; de hele rest van de opbouw is gewoon.
    ({TOTAAL: {"x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {}, 20, [20], True),
    # Een andere post van hetzelfde bedrag is geen bewijs: één aftrek en een bovengrens.
    ({TOTAAL: {PREFERENT: 1, "x:Onbekend": 1, GEWOON: 1, WINSTEN: 1}}, {WINSTEN: 30}, 20, [20], False),
    # Algemeen agio kan ook van preferente aandelen zijn.
    ({TOTAAL: {PREFERENT: 1, "us-gaap:AdditionalPaidInCapital": 1, WINSTEN: 1}}, {}, 0, [20], False),
    # Een onderdeel ontbreekt: de som sluit niet.
    ({TOTAAL: {PREFERENT: 1, WINSTEN: 1}}, {}, 0, [20], False),
    ({}, {}, 0, [], False),
])
def test_alleen_een_bewezen_ander_instrument_in_het_totaal_gaat_een_keer_af(staat, bedragen, kolom, aftrek, vast):
    waarden = {TOTAAL: 100, PREFERENT: 20, GEWOON: 30, WINSTEN: 50, "x:Kapitaal": 50, "x:Onbekend": 20,
               "us-gaap:AdditionalPaidInCapital": 30, **bedragen}
    verslag = boekwaarde._Verslag("", "USD", "", None, lambda b: Decimal(waarden[b]), lambda _: Decimal(0), [staat],
                                  lambda *_: {}, lambda _: None)
    kolommen = [boekwaarde._Aftrek(Decimal(kolom), {}, True, "", "")] if kolom else []
    posten, reden = boekwaarde._ontleed(verslag, TOTAAL, boekwaarde._US, False, [PREFERENT], True, kolommen)
    assert ([p.bedrag for p in posten], reden is None) == (aftrek, vast)


@pytest.mark.parametrize("bedragen, verwacht", [((19078, 15000), None), ((19078, 19078), 19078)])
def test_tegenstrijdige_feiten_blijven_open_in_elke_leesvolgorde(bedragen, verwacht):
    feiten = [SimpleNamespace(begrip="ifrs-full:Equity", periode=("", date(2025, 12, 31)), valuta="EUR", decimalen=-6, uitsplitsing={},
                              waarde=str(b), id=str(i)) for i, b in enumerate(bedragen)]
    for volgorde in (feiten, feiten[::-1]):
        (waarde, *_), = boekwaarde._feitenboek({None: {"verslag": volgorde}}, "verslag").values()
        assert waarde == verwacht


@pytest.mark.parametrize("boek, winst, verwacht", [
    ((100, False), (10, False), [("2", None), ("4", None), ("10", None), ("5", None)]),
    ((100, True), (10, False), [("2", "minstens"), ("4", "minstens"), ("10", "minstens"), ("5", None)]),
    ((100, True), (-10, False), [("2", "minstens"), ("4", "minstens"), ("-10", "hoogstens"), ("-5", None)]),
    ((100, True), (0, False), [("2", "minstens"), ("4", "minstens"), ("0", None), ("0", None)]),
    ((100, False), (10, True), [("2", None), ("4", None), ("10", "hoogstens"), ("5", "hoogstens")]),
    ((100, True), (10, True), [("2", "minstens"), ("4", "minstens"), (None, None), ("5", "hoogstens")]),
    # Een grens geldt alleen bij een positieve noemer, ook voor de tastbare vergelijking.
    ((40, True), (10, False), [("5", "minstens"), (None, None), ("25", "minstens"), ("5", None)]),
    ((-5, True), (10, False), [(None, None), (None, None), (None, None), ("5", None)]),
])
def test_een_grens_wijst_de_goede_kant_op(boek, winst, verwacht):
    def bedrag(paar):
        return {"waarde": str(paar[0]), **({"grens": "hoogstens", "grens_reden": "Reden."} if paar[1] else {})}

    uit = verhoudingen({**bedrag(boek), "winst": bedrag(winst), "immaterieel": {"waarde": "50"}}, {"waarde": "200"})
    assert [(v.get("waarde") and str(Decimal(v["waarde"]).normalize().__format__("f")), v.get("grens")) for v in uit.values()] == verwacht
    assert all("waarde" in v or v["reden"] for v in uit.values())


def test_zonder_boekwaarde_blijft_het_rendement_op_de_koers():
    uit = verhoudingen({"reden": "Balans ontbreekt.", "winst": {"waarde": "10"}}, {"waarde": "200"})
    assert [Decimal(v["waarde"]) if "waarde" in v else v["reden"] for v in uit.values()] == [*["Balans ontbreekt."] * 3, 5]


def _toelichting(aanpassing, *midden, per_aandeel="2.45"):
    """Een toelichting met de verklaring van de berekening en daaronder de tabel."""
    rijen = [["(in EUR million)", "2025"], ["Profit attributable to the owners of the parent company", "2,252"], *midden,
             ["Weighted average number of ordinary shares (in millions)", "832"], ["Basic earnings per ordinary share (EUR)", per_aandeel]]
    return (f"<p>Basic earnings per ordinary share is calculated by dividing the profit attributable to the owners of the parent company"
            f"{aanpassing} by the weighted average number of ordinary shares outstanding.</p>"
            f"<table>{''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in rij) + '</tr>' for rij in rijen)}</table>")


_GENOEMD = ", adjusted by the payments on AT1"
_SUBTOTAAL = _toelichting(_GENOEMD, ["Payments on AT1", "(217)"], ["", "2,035"])


@pytest.mark.parametrize("blokken, per_aandeel, verwacht", [
    # De verklaring wijst de moederwinst zelf aan, of het subtotaal na de genoemde vergoeding.
    ([_toelichting("", per_aandeel="2.71")], "2.71", 2252),
    ([_SUBTOTAAL], "2.45", 2035),
    # 2.036 past ook bij 2,45 per aandeel, maar spreekt de tabel tegen: in de tekst of in een andere versie.
    ([_SUBTOTAAL + "<p>Profit attributable to ordinary shareholders was EUR 2,036m.</p>"], "2.45", None),
    ([_SUBTOTAAL, _toelichting(_GENOEMD, ["Payments on AT1", "(216)"], ["", "2,036"])], "2.45", None),
    ([_SUBTOTAAL + "<table><tr><td>(in EUR million)</td><td>2025</td></tr>"
      "<tr><td>Profit attributable to ordinary shareholders</td><td>2,036</td></tr></table>"], "2.45", None),
    # Een andere winst zegt niets over de teller.
    ([_SUBTOTAAL + "<table><tr><td>(in EUR million)</td><td>2025</td></tr>"
      "<tr><td>Profit from continuing operations</td><td>2,036</td></tr></table>"], "2.45", 2035),
    # Het subtotaal past, maar de verklaring wijst het niet aan.
    ([_toelichting("", ["Payments on AT1", "(217)"], ["", "2,035"])], "2.45", None),
    # Aangewezen, maar de winst per aandeel sluit niet aan.
    ([_toelichting("")], "2.45", None),
])
def test_alleen_een_aangewezen_onbestreden_teller_maakt_de_winst_precies(blokken, per_aandeel, verwacht):
    pub, start, eind = Publicatie("verslag", None, None, "2025-12-31"), "2025-01-01", date(2025, 12, 31)
    feit = SimpleNamespace(begrip="ifrs-full:BasicEarningsLossPerShare", periode=(start, eind), valuta_per_aandeel="EUR", decimalen=2,
                           uitsplitsing={}, waarde=per_aandeel, id="f")
    verzameling = {"uitsplitsingen": {None: {pub: [feit]}}, "per_aandeel": {},
                   "toelichtingen": {toelichtingsbewijs.WINST: {pub: [("b", "en", html) for html in blokken]}}}
    boeken = {pub: {("ifrs-full:ProfitLossAttributableToOwnersOfParent", start, "2025-12-31", "EUR", None):
                    (Decimal("2252000000"), Decimal(500000), "f")}}
    bron = SimpleNamespace(feit=lambda *_, **__: (None, None, None, None), naam=lambda *_: "", regel=lambda _: None)
    register = {"ESEF-register": SimpleNamespace(inhoud=b'{"data": []}')}
    uit = toelichtingsbewijs.winst([pub], verzameling, boeken, "2025-12-31", bron, register)
    assert (uit.waarde, bool(uit.reden)) == ((verwacht * 10**6, False) if verwacht else (None, True))


@pytest.mark.parametrize("waarde, strijdig", [(6327, False), (6100, True)])
def test_een_afwijkend_rechtstreeks_bedrag_telt_uit_elke_indiening(waarde, strijdig):
    def boek(begrip, bedrag):
        return {(begrip, "2025-01-01", "2025-12-31", "EUR", None): (Decimal(bedrag), Decimal("0.5"), "f")}

    moeder, teller = boek("ifrs-full:ProfitLossAttributableToOwnersOfParent", 6327), banktoelichting.Bedrag(
        Decimal(6327), Decimal(1), "", "", "")
    versies = [moeder, {**moeder, **boek("ifrs-full:ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity", waarde)}]
    bewijs = toelichtingsbewijs.Winstbewijs(Decimal(6327), Decimal("0.5"), {}, genoemd=(teller,))
    for volgorde in (versies, versies[::-1]):
        assert bool(boekwaarde._strijdig(dict(enumerate(volgorde)), "2025-12-31", bewijs)) == strijdig


@pytest.mark.parametrize("eenheid, erbij, bewezen", [
    ("", "", True),
    ("USD ", "", False),
    ("", "<p>At 31 December 2025, AT1 capital securities amounted to EUR 2,000 million.</p>", False),
])
def test_een_ander_instrument_gaat_alleen_af_als_stand_en_valuta_onbestreden_zijn(eenheid, erbij, bewezen):
    pub = Publicatie("verslag", None, None, "2025-12-31")
    totaal, at1, rest = "ifrs-full:EquityAttributableToOwnersOfParent", "x:AT1", "x:Rest"
    html = (f"<table><tr><td>(in {eenheid}millions)</td><td>31 December 2025</td></tr><tr><td>Other reserves</td><td>23,807</td></tr>"
            "<tr><td>AT1 capital securities</td><td>3,233</td></tr>"
            f"<tr><td>Equity attributable to owners of the parent company</td><td>27,040</td></tr></table>{erbij}")
    verzameling = {"toelichtingen": {b: {} for b in toelichtingsbewijs.VERMOGEN}}
    verzameling["toelichtingen"][toelichtingsbewijs.VERMOGEN[0]][pub] = [("b", "en", html)]
    boeken = {pub: {(b, "", "2025-12-31", "EUR", None): (Decimal(w * 10**6), Decimal(500000), "f")
                    for b, w in ((totaal, 27040), (at1, 3233), (rest, 23807))}}
    bron = SimpleNamespace(feit=lambda *_, **__: (None, None, None, None))
    uit = toelichtingsbewijs.instrumenten([pub], verzameling, boeken, {pub: ([{totaal: {at1: 1, rest: 1}}],)}, "2025-12-31", bron)
    assert list(uit.get(pub, {})) == ([at1] if bewezen else [])
