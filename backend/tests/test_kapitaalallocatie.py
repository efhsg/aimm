"""Een conclusie over het deel per aandeel of de inkoop die de bron niet draagt: een bovengrens als aantal, een marge die de richting
openlaat, bedragen die niet bij elkaar horen, of een teller die ten onrechte bewezen heet."""

from decimal import Decimal
from types import SimpleNamespace

import pytest

from aimm.analyse import gemiddeldewinst
from aimm.analyse.groei import groei
from aimm.analyse.kapitaalallocatie import _andere_activiteiten, _winst_gewoon, kapitaalallocatie
from aimm.normalisatie.lezers.sec import indiening
from aimm.normalisatie.ondernemingen import aandeelhouders


def kaart(begin, eind, munten=("EUR", "EUR"), **extra):
    """Elk jaar: (moederwinst en winst per aandeel, status en bedrag van de teller, gemeld aantal). `munten`: van de inkoop.
    `extra`: `feiten` van de teller per jaar en een resultaat uit `afgestoten` activiteiten in het laatste jaar,
    en de `aantalmarge` die het verslag opgeeft."""
    rijen, winsten, houders, inkoop = [], [], [], []
    for jaar, (moeder, per_aandeel, status, teller, aantal) in ((2021, begin), (2025, eind)):
        periode = {"start": f"{jaar}-01-01", "eind": f"{jaar}-12-31", "valuta": "EUR"}
        rijen.append({"jaar": jaar, "omzet": "9000000000", "valuta": "EUR", "start": periode["start"], "datum": periode["eind"]})
        winsten.append({"jaar": jaar, "bedragen": {"alle": {"waarde": per_aandeel, "gemeld": per_aandeel, "valuta": "EUR", "voortgezet": "afgestoten" in extra,
                        "verslag": jaar, "splitsingen": [], "breuken": [], "feit": {**periode}}}})
        houders.append({"jaar": jaar, **periode, "moederwinst": {"waarde": f"{moeder}000000"},
                        "teller": {"waarde": f"{teller}000000", "status": status, "feiten": extra.get("feiten", [{}])},
                        **({"aantal": {"waarde": f"{aantal}000000", "feit": {"marge": extra["aantalmarge"]} if "aantalmarge" in extra else {}}} if aantal else {}),
                        **({"afgestoten": extra["afgestoten"]} if "afgestoten" in extra and jaar == 2025 else {})})
        inkoop.append({"jaar": jaar, "valuta": munten[jaar == 2025], "inkoop": {"waarde": "100000000"}})
    return kapitaalallocatie(groei(rijen, winsten, ()), rijen, winsten, houders, inkoop)["perioden"]["5"]


def keten(*args, **extra):
    return kaart(*args, **extra)["keten"]


def test_het_deel_per_aandeel_krijgt_alleen_een_richting_met_bewijs():
    # Ahold Delhaize: afgeleid zonder bewijs over een vergoeding. Sligro: de afronding laat beide richtingen toe.
    ahold = keten((2246, "2.17", "onzeker", 2246, None), (2264, "2.50", "onzeker", 2264, None))
    assert round(float(ahold["deel"]["groei"]), 1) == 14.3 and ahold["deel"]["onzeker"] and "reden" not in ahold
    sligro = keten((20, "0.45", "onzeker", 20, None), (24, "0.54", "onzeker", 24, None))["deel"]
    assert sligro["onbeslist"] and [round(float(g), 1) for g in sligro["grenzen"]] == [-6.4, 6.8]
    # TotalEnergies: een bovengrens geeft geen verandering, wel het verschil in groei.
    total = keten((16032, "5.92", "hoogstens", 16032, None), (13127, "5.78", "hoogstens", 13127, None))
    assert "groei" not in total["deel"] and total["reden"] and round(float(total["verschil"]), 1) == 15.8
    # Philip Morris: de keten begint met de bewezen teller. Staat die maar in één jaar vast, dan blijft de verklaring open.
    pm = keten((9109, "5.83", "bewezen", 9083, 1559), (11348, "7.26", "bewezen", 11316, 1558))
    assert pm["soort"] == "gewoon" and "reden" not in pm
    assert keten((9109, "5.83", "onzeker", 9109, 1559), (11348, "7.26", "bewezen", 11316, 1558))["reden"]
    # Winst en gemeld aantal die niet bij de winst per aandeel horen, verklaren niets.
    assert keten((9109, "5.83", "onzeker", 9109, 1559), (11348, "7.26", "onzeker", 11348, 1558))["reden"]
    # Een passende som bewijst niet dat winst en winst per aandeel dezelfde activiteiten betreffen.
    assert "voortgezette" in keten((14, "0.01", "onzeker", 14, 1000), (14, "0.02", "onzeker", 14, 900), afgestoten={"waarde": "4000000"})["reden"]
    # Een verschil van precies de helft van een miljoen aandelen: zonder opgegeven nauwkeurigheid bewijst een ruime eenheid geen aansluiting.
    assert keten((21, "2.00", "onzeker", 21, 10), (21, "2.10", "onzeker", 21, 10))["reden"]
    # Met die opgave sluit elk jaar wel, maar gelijke winst en gelijke aantallen verklaren nog steeds geen groei per aandeel.
    assert keten((21, "2.00", "onzeker", 21, 10), (21, "2.10", "onzeker", 21, 10), aantalmarge="500000")["reden"]
    # Ook het afgetrokken bedrag is afgerond: 20 − 10 en 20 − 12 miljoen bij 2,00 per aandeel.
    aftrek = keten((20, "2.00", "bewezen", 10, None), (20, "2.00", "bewezen", 8, None), feiten=[{"marge": "500000"}, {"marge": "500000"}])["deel"]
    assert aftrek["onbeslist"] and float(aftrek["grenzen"][0]) < 0 < float(aftrek["grenzen"][1])


def test_inkoop_in_verschillende_valuta_wordt_niet_opgeteld():
    p = kaart((2246, "2.17", "onzeker", 2246, None), (2264, "2.50", "onzeker", 2264, None), ("EUR", "USD"))
    assert [j["inkoop"]["valuta"] for j in p["jaren"]] == ["EUR", "USD"]
    assert "waarde" not in p["totaal"]["inkoop"] and "waarde" not in p["totaal"]["maat"] and "waarde" not in p["jaren"][-1]["maat"]


def test_de_sec_lezer_behoudt_de_nauwkeurigheid_van_eenheden_zonder_voorvoegsel():
    instantie = """<xbrl xmlns="http://www.xbrl.org/2003/instance" xmlns:g="http://fasb.org/us-gaap/2025" xmlns:m="http://www.xbrl.org/2003/iso4217">
      <context id="c"><entity><identifier scheme="http://www.sec.gov/CIK">320187</identifier></entity>
        <period><startDate>2025-06-01</startDate><endDate>2026-05-31</endDate></period></context>
      <unit id="s"><measure>shares</measure></unit>
      <unit id="p"><divide><unitNumerator><measure>m:USD</measure></unitNumerator><unitDenominator><measure>shares</measure></unitDenominator></divide></unit>
      <g:Aantal contextRef="c" unitRef="s" decimals="-5">1481000000</g:Aantal>
      <g:Winst contextRef="c" unitRef="p" decimals="2">2.10</g:Winst></xbrl>"""
    feiten, _ = indiening({"n_htm.xml": SimpleNamespace(inhoud=instantie.encode())}, "n", 320187)
    jaar = "2025-06-01", "2026-05-31"
    assert feiten[*jaar, "shares"]["us-gaap:Aantal"] == (1481000000, 50000)
    assert feiten[*jaar, "USD/shares"]["us-gaap:Winst"] == (Decimal("2.10"), Decimal("0.005"))


def teller(mutaties, vast=False):
    """De teller van een jaar waarin gewoon kapitaal van 100 naar 110 en de winstreserve van 50 naar 70 gaat. Met `vast` blijven de
    standen gelijk en meldt het verslag alleen `mutaties`."""
    gewoon, reserve, stand = "ifrs-full:OrdinarySharesMember", "ifrs-full:RetainedEarningsMember", "ifrs-full:Equity"
    begin, jaar = ("", "2024-12-31", "EUR"), ("2025-01-01", "2025-12-31", "EUR")
    eind = "", *jaar[1:]
    feiten = {("ifrs-full:EquityAttributableToOwnersOfParent", *begin, None): 150, ("ifrs-full:EquityAttributableToOwnersOfParent", *eind, None): 180,
              ("ifrs-full:ProfitLossAttributableToOwnersOfParent", *jaar, None): 25,
              (stand, *begin, gewoon): 100, (stand, *eind, gewoon): 110, (stand, *begin, reserve): 50, (stand, *eind, reserve): 70,
              ("ifrs-full:IssueOfEquity", *jaar, gewoon): 10, ("ifrs-full:ProfitLoss", *jaar, reserve): 25,
              **{(begrip, *jaar, lid or reserve): w for (begrip, lid), w in mutaties.items()}}
    if vast:
        feiten |= {("ifrs-full:EquityAttributableToOwnersOfParent", *eind, None): 150, (stand, *eind, gewoon): 100, (stand, *eind, reserve): 50}
        for sleutel in (("ifrs-full:IssueOfEquity", *jaar, gewoon), ("ifrs-full:ProfitLoss", *jaar, reserve)):
            del feiten[sleutel]
    pub = aandeelhouders._Publicatie("verslag", None, "2026-02-01", jaar[1], {k: (Decimal(w), None) for k, w in feiten.items()}, aandeelhouders._ESEF,
                                     lambda *_: None, lambda: {k: Decimal(w) for k, w in feiten.items() if k[-1]})
    return aandeelhouders._boekjaar(pub, *jaar, lambda *_: {})["teller"]["status"]


def test_de_moederwinst_is_alleen_bewezen_met_een_sluitend_verloop():
    dividend = {("ifrs-full:DividendsPaid", None): 5}
    assert teller(dividend) == "bewezen"
    # Een eigen mutatie die sluit, een open verschil en een instrument dat binnen het jaar kwam en ging bewijzen niets.
    assert teller({("eigen:Vergoeding", None): -5}) == "onzeker"
    assert teller({}) == "onzeker"
    # Gelijke balansstanden zonder gemeld verloop: ontbrekend is geen nul.
    assert teller({}, vast=True) == "onzeker"
    assert teller({**dividend, ("ifrs-full:IssueOfEquity", "ifrs-full:OtherEquityInterestMember"): 40}) == "onzeker"


@pytest.mark.parametrize("posten, bewezen", [
    # Shell: de winst vóór belasting min de belasting is de hele winst.
    ({"ProfitLossBeforeTax": 130, "IncomeTaxExpenseContinuingOperations": 30}, True),
    # Een verkoopwinst van 200 onder een eigen begrip: dat een herkenbare post ontbreekt, bewijst niets.
    ({"ProfitLoss": 300, "ProfitLossBeforeTax": 130, "IncomeTaxExpenseContinuingOperations": 30}, False),
    ({"ProfitLoss": 300, "ProfitLossFromContinuingOperations": 100}, False),
    ({}, False),
])
def test_de_winst_omvat_alleen_voortgezette_activiteiten_met_bewijs(posten, bewezen):
    jaar = "2025-01-01", "2025-12-31", "EUR"
    feiten = {("ifrs-full:" + b, *jaar, None): (Decimal(w), None) for b, w in {"ProfitLoss": 100, **posten}.items()}
    pub = aandeelhouders._Publicatie("verslag", None, "2026-02-01", jaar[1], feiten, aandeelhouders._ESEF, lambda *_: None, dict)
    uit = aandeelhouders._boekjaar(pub, *jaar, lambda *_: {}, voortgezet=True)
    assert ("voortgezet" in uit, _andere_activiteiten(uit) is None) == (bewezen, bewezen)


@pytest.mark.parametrize("uit_2023, uit_2024, uit_2025, verwacht", [
    # Het eigen verslag gaat voor, ook als alleen dat over 2025 een vergelijkbare winst per aandeel over 2023 meldt.
    (100, 90, -200, "100"),
    (None, 90, -200, "90"),
    # Een herzien bedrag uit een nog later verslag vult niets aan.
    (None, None, -200, None),
])
def test_een_later_verslag_verdringt_de_winst_van_een_jaar_niet(uit_2023, uit_2024, uit_2025, verwacht):
    def verslag(jaar, winst):
        feiten = {("ifrs-full:ProfitLoss", f"{j}-01-01", f"{j}-12-31", "EUR", None): (Decimal(w), None) for j, w in {jaar: 100, 2023: winst}.items() if w}
        return aandeelhouders._Publicatie(str(jaar), None, f"{jaar + 1}-02-01", f"{jaar}-12-31", feiten, aandeelhouders._ESEF, lambda *_: None, dict)

    aandeel = {"start": "2023-01-01", "eind": "2023-12-31", "eenheid": "EUR", "referentie": "2025", "begrip": "eps", "waarde": "-2"}
    jaren = aandeelhouders.boekjaren([{"jaar": 2023}], [{"jaar": 2023, "bedragen": {"alle": {"feit": aandeel}}}], (
        {str(j): verslag(j, w) for j, w in ((2023, uit_2023), (2024, uit_2024), (2025, uit_2025))}, lambda *_: {}))
    # De kaart houdt winst en winst per aandeel uit één verslag.
    assert jaren[0]["teller"]["waarde"] == "-200"
    assert _winst_gewoon({}, jaren[0]).get("waarde") == verwacht


@pytest.mark.parametrize("marges, onbeslist", [
    # Het verslag over 2025 meldt over 2023 hetzelfde bedrag op duizenden. De afronding van het eigen verslag geldt, anders die van het volgende.
    ({2023: 500000, 2024: 500, 2025: 500}, True),
    ({2024: 500000, 2025: 500}, True),
    ({2023: 500, 2024: 500000, 2025: 500000}, False),
])
def test_een_nauwkeuriger_later_verslag_maakt_een_onzekere_richting_niet_zeker(marges, onbeslist):
    periode = "2023-01-01", "2023-12-31", "EUR"
    feiten = {("ifrs-full:ProfitLoss", *periode, None): (Decimal(100_000_000), None)}
    publicaties = {str(j): aandeelhouders._Publicatie(str(j), None, f"{j + 1}-02-01", f"{j}-12-31", feiten, aandeelhouders._ESEF, lambda *_, m=m: Decimal(m), dict)
                   for j, m in marges.items()}
    aandeel = {**dict(zip(("start", "eind", "eenheid"), periode)), "referentie": "2025", "begrip": "eps", "waarde": "1"}
    jaar, = aandeelhouders.boekjaren([{"jaar": 2023}], [{"jaar": 2023, "bedragen": {"alle": {"feit": aandeel}}}], (publicaties, lambda *_: {}))
    winst = _winst_gewoon({}, jaar)
    winsten = {2023: gemiddeldewinst.Winst(Decimal(winst["waarde"]), Decimal(winst["marge"]), "bewezen"),
               **dict.fromkeys((2024, 2025), gemiddeldewinst.Winst(Decimal(100_300_000), Decimal(500), "bewezen"))}
    uit = gemiddeldewinst.verschil(winsten, [2023, 2024, 2025], 2025)
    assert (f"{float(uit['waarde']):.4f}", uit.get("onbeslist", False)) == ("0.0998", onbeslist)
