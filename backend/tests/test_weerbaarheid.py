"""Een post die financiering kan bevatten, verhoogt alleen de bovengrens. Kas telt eenmaal en een saldo is geen betaalde rente."""

from collections import namedtuple
from decimal import Decimal

import pytest

from aimm.analyse.weerbaarheid import _dekking, _kasdekking
from aimm.normalisatie import koppeltabellen
from aimm.normalisatie.ondernemingen import weerbaarheid
from aimm.normalisatie.ondernemingen.rentelast import NEGATIEF, betaalt_saldo, rentelast
from aimm.normalisatie.ondernemingen.verplichtingen import Begrippen, band, met_leases, opbouw

_TABEL = koppeltabellen.ifrs("ondernemingen")["weerbaarheid"]
LENING, HANDEL, OVERIG, BELASTING = ("ifrs-full:CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
    "ifrs-full:TradeAndOtherCurrentPayablesToTradeSuppliers", "ifrs-full:TradeAndOtherCurrentPayables", "ifrs-full:CurrentTaxLiabilitiesCurrent")
EIGEN, DERIVAAT, REST = "x:Eigen", "ifrs-full:CurrentDerivativeFinancialLiabilities", "ifrs-full:OtherCurrentFinancialLiabilities"
_PUB = namedtuple("Pub", "referentie verslagperiode gepubliceerd bekend_op")("a", "2025-12-31", None, "2026-01-01")


@pytest.mark.parametrize("kas, posten, grenzen, oordeel", [
    ("50", {LENING: 60, OVERIG: 100}, ("60", "160"), "tekort"),
    ("80", {LENING: 60, OVERIG: 100}, ("60", "160"), "onzeker"),
    ("170", {LENING: 60, OVERIG: 100}, ("60", "160"), "overschot"),
    # Zonder zekere post is er geen ondergrens; ontbrekend is geen nul.
    ("80", {OVERIG: 100}, (None, "100"), "onzeker"),
    # Handelsschulden en belastingen tellen aan geen van beide kanten mee.
    ("80", {LENING: 60, HANDEL: 500, BELASTING: 40}, ("60", "60"), "overschot"),
    ("80", {LENING: 100, HANDEL: -40}, ("100", "100"), "tekort"),
    # Wat naast een eigen post staat, bewijst niet wat erin zit. Haar eigen rekenrelaties wel.
    ("80", {EIGEN: 100, HANDEL: 40, DERIVAAT: 10, REST: 30}, (None, "130"), "onzeker"),
    ("80", {EIGEN: {HANDEL: 60, LENING: 40}, DERIVAAT: 10, REST: 30}, ("40", "70"), "overschot"),
    ("80", {EIGEN: {LENING: 40, REST: 60}}, ("40", "100"), "onzeker"),
])
@pytest.mark.parametrize("anker", ["ifrs-full:CurrentFinancialLiabilities", "ifrs-full:Borrowings"])
def test_alleen_bewezen_financiering_bewijst_een_tekort(kas, posten, grenzen, oordeel, anker):
    if anker == "ifrs-full:Borrowings" and posten.get(EIGEN) == 100:
        grenzen, oordeel = ("100", "130"), "tekort"  # een breder anker bewijst de hele post, een smaller alleen een deel
    delen_van = {post: w for post, w in posten.items() if isinstance(w, dict)}
    posten = {post: sum(w.values()) if post in delen_van else w for post, w in posten.items()}
    begrippen, kort = Begrippen(_TABEL), _TABEL["kortlopend"][0]
    totaal = sum(posten.values())
    feiten = {t: (Decimal(w), Decimal(0)) for t, w in {**posten, **{k: w for d in delen_van.values() for k, w in d.items()}, kort: totaal, _TABEL["passiva"]: totaal}.items()}
    staten = {"balans": ({}, {_TABEL["passiva"]: {kort: 1}, kort: dict.fromkeys(posten, 1),
                         **{post: dict.fromkeys(d, 1) for post, d in delen_van.items()}})}
    delen, geteld = opbouw(begrippen, feiten, staten, {(anker, EIGEN), (EIGEN, LENING)}, lambda _: {}, True, set())
    delen, volledig, _ = met_leases(begrippen, feiten, staten, delen, geteld, {}, True)
    uit = band(begrippen, delen, False, volledig)
    assert (uit["laag"], uit["hoog"]) == grenzen
    assert _kasdekking({"waarde": kas}, uit)["oordeel"] == oordeel


@pytest.mark.parametrize("anker", ["ifrs-full:CurrentFinancialLiabilities", "ifrs-full:Borrowings"])
@pytest.mark.parametrize("toelichting", [False, True])
@pytest.mark.parametrize("posten, grenzen, oordelen", [
    ({LENING: 100}, ("60", "60"), {"50": "tekort", "60": "genoeg", "80": "overschot"}),
    # Het gemelde saldo wijkt binnen de afronding af van 100 min 40: geen van beide bewijst een tekort of overschot.
    ({LENING: 100, "gemeld": 59}, ("59", "60"), {"50": "tekort", "59": "onzeker", "80": "overschot"}),
    ({LENING: 100, "gemeld": 61}, ("60", "61"), {"50": "tekort", "61": "genoeg", "80": "overschot"}),
    # Ook een saldo rond nul: er kan iets vervallen.
    ({LENING: 40, "gemeld": 1}, (None, "1"), {"0": "onzeker", "1": "genoeg"}),
    ({LENING: 41, "gemeld": 0}, (None, "1"), {"0": "onzeker", "1": "genoeg"}),
    # De aftrek kan ook de handelsschuld of de overige post verkleinen.
    ({LENING: 100, HANDEL: 50}, ("60", "100"), {"50": "tekort", "80": "onzeker", "105": "overschot"}),
    ({LENING: 30, OVERIG: 70}, (None, "60"), {"50": "onzeker", "80": "overschot"}),
])
def test_een_aftrek_laat_alleen_het_zekere_deel_over(anker, toelichting, posten, grenzen, oordelen):
    kort, passiva, activa = _TABEL["kortlopend"][0], _TABEL["passiva"], "ifrs-full:CurrentFinancialAssets"
    posten = dict(posten)
    netto = posten.pop("gemeld", sum(posten.values()) - 40)
    feiten = {t: (Decimal(w), Decimal("0.5")) for t, w in {passiva: netto, kort: netto, EIGEN: netto, activa: 40, **posten}.items()}
    balans, saldo = {passiva: {kort: 1}, kort: {EIGEN: 1}}, {EIGEN: {**dict.fromkeys(posten, 1), activa: -1}}
    staten = {"balans": ({}, balans), "toelichting": ({}, saldo)} if toelichting else {"balans": ({}, balans | saldo)}
    delen, _ = opbouw(Begrippen(_TABEL), feiten, staten, {(anker, EIGEN)}, lambda _: {}, True, set())
    uit = band(Begrippen(_TABEL), delen, False, True)
    assert (uit["laag"], uit["hoog"]) == grenzen
    assert {kas: _kasdekking({"waarde": kas}, uit)["oordeel"] for kas in oordelen} == oordelen


def test_opgelopen_rente_in_een_post_bewijst_niet_dat_de_lease_daar_al_telt():
    tabel = koppeltabellen.us_gaap("ondernemingen")["weerbaarheid"]
    kort, passiva, (lijst, lease) = tabel["kortlopend"][0], tabel["passiva"], next(iter(tabel["leaseplaatsen"].items()))
    lening, overig, rente = "us-gaap:LongTermDebtCurrent", "us-gaap:OtherLiabilitiesCurrent", "us-gaap:InterestPayableCurrent"
    feiten = {t: (Decimal(w), Decimal(0)) for t, w in {passiva: 160, kort: 160, lening: 60, overig: 100, rente: 5, lease: 30}.items()}
    staten = {"balans": ({}, {passiva: {kort: 1}, kort: {lening: 1, overig: 1}}), "toelichting": ({}, {overig: {rente: 1}})}
    delen, geteld = opbouw(Begrippen(tabel), feiten, staten, (), lambda _: {}, True, set())
    delen, volledig, _ = met_leases(Begrippen(tabel), feiten, staten, delen, geteld, {lijst: {overig}}, True)
    uit = band(Begrippen(tabel), delen, True, volledig)
    assert (uit["laag"], uit["hoog"]) == ("95", "160")


def test_een_belegging_binnen_een_getelde_belegging_telt_eenmaal():
    kas, binnen, activa = "us-gaap:CashAndCashEquivalentsAtCarryingValue", "us-gaap:AvailableForSaleSecuritiesDebtSecuritiesCurrent", "us-gaap:Assets"
    buiten, stand = "us-gaap:ShortTermInvestments", (None, "2025-12-31", "USD")
    bedragen = {t: (Decimal(w), Decimal(0)) for t, w in {kas: 40, buiten: 50, binnen: 50, activa: 90}.items()}
    verslag = weerbaarheid.Verslag(_PUB, {stand: bedragen}, {"balans": ({}, {activa: {kas: 1, buiten: 1}, buiten: {binnen: 1}})}, (), dict, dict)
    bron = namedtuple("Bron", "naam postnaam feit regel valuta_uitleg")(
        lambda *_: "x", None, lambda *_, **__: (None,) * 4, lambda _: None, lambda *_: None)
    assert weerbaarheid._kas(weerbaarheid._TABELLEN[False], verslag, stand, bron)["waarde"] == "90"


def test_een_negatief_jaar_met_een_andere_rentebron_maakt_betaalde_rente_overal_een_saldo():
    betaald, lease = _TABEL["betaalde_rente"][0], "x:Lease"
    eerder = {"ifrs-full:FinanceCosts": (Decimal(90), Decimal(0)), betaald: (Decimal(-71), Decimal(0))}
    later = {betaald: (Decimal(200), Decimal(0)), lease: (Decimal(50), Decimal(0))}
    verslag = weerbaarheid.Verslag(_PUB, {("2021-01-01", "2021-12-31", "EUR"): eerder, ("2025-01-01", "2025-12-31", "EUR"): later}, {}, (), dict, dict)
    assert rentelast(_TABEL, later, {}, (), lease)["soort"] == "betaald"
    assert rentelast(_TABEL, later, {}, (), lease, betaalt_saldo(_TABEL, [verslag], {"a": lease})) == {"reden": NEGATIEF}


@pytest.mark.parametrize("post, bedrag, gewicht, rente, dekking", [
    ("leaserente", 5, -1, 75, {}),
    # Een eigen last kan rente zijn of iets anders: de rente is dan minstens, de dekking hoogstens.
    ("x:Last", 30, -1, 70, {"grens": "hoogstens"}),
    # Een eigen bate is geen rente, ook niet bij hetzelfde bedrag als de leaserente ernaast.
    ("x:Bate", 5, 1, 75, {}),
])
def test_naast_de_brutorente_telt_alleen_bewezen_leaserente(post, bedrag, gewicht, rente, dekking):
    tabel = koppeltabellen.us_gaap("ondernemingen")["weerbaarheid"]
    saldo, winst, bruto, lease = tabel["rentesaldo"][0], tabel["winst"][0], tabel["rentelasten"][0], tabel["leaserente"][0]
    som = {bruto: (70, -1), **({lease: (5, -1)} if post != "x:Last" else {}), **({post: (bedrag, gewicht)} if post != "leaserente" else {})}
    feiten = {t: (Decimal(w), Decimal(0)) for t, (w, _) in som.items()}
    uit = rentelast(tabel, feiten, {"winst": ({}, {winst: {saldo: 1}, saldo: {t: g for t, (_, g) in som.items()}})}, ())
    assert sum(w for _, w in uit["posten"]) == rente
    assert _dekking({"waarde": "77"}, {**uit, "waarde": str(rente)}, False) == {"waarde": str(Decimal(77) / rente), **dekking}


_EIGEN_HANDEL = {(OVERIG, EIGEN)}


@pytest.mark.parametrize("posten, ankers, rente, leasebewijs, grenzen", [
    ({LENING: 60, OVERIG: 100}, (), 10, False, ("60", "70")),
    # De rentelast telt eenmaal over alle posten samen, en nooit voor meer dan de posten zelf.
    ({LENING: 60, OVERIG: 100, EIGEN: 30}, _EIGEN_HANDEL, 10, False, ("60", "70")),
    ({LENING: 60, OVERIG: 4}, (), 10, False, ("60", "64")),
    # Zonder volledige rentelast, met een ander breder begrip of met een lening zonder eigen bedrag telt de hele post.
    ({LENING: 60, OVERIG: 100}, (), None, False, ("60", "160")),
    ({EIGEN: 100}, _EIGEN_HANDEL | {("ifrs-full:CurrentLiabilities", EIGEN)}, 10, False, (None, "100")),
    ({EIGEN: 100}, _EIGEN_HANDEL | {(EIGEN, LENING)}, 10, True, (None, "100")),
    # Een bewezen uitsplitsing gaat voor; alleen de rest van de post valt onder de rentelast.
    ({EIGEN: {LENING: 40, HANDEL: 30}}, _EIGEN_HANDEL | {(EIGEN, LENING)}, 10, False, ("40", "50")),
    # Zijn er leases, dan zitten zij niet in de begrensde post. Zonder andere plaats blijft de bovengrens open.
    ({OVERIG: 100}, (), 10, True, (None, None)),
])
def test_handelsschulden_tellen_tot_de_rentelast_tenzij_er_een_lening_in_zit(posten, ankers, rente, leasebewijs, grenzen):
    begrippen, kort, passiva = Begrippen(_TABEL), _TABEL["kortlopend"][0], _TABEL["passiva"]
    delen_van = {post: w for post, w in posten.items() if isinstance(w, dict)}
    posten = {post: 100 if post in delen_van else w for post, w in posten.items()}
    bedragen = {**posten, **{k: w for d in delen_van.values() for k, w in d.items()}, kort: sum(posten.values()), passiva: sum(posten.values())}
    staten = {"balans": ({}, {passiva: {kort: 1}, kort: dict.fromkeys(posten, 1)}),
              "toelichting": ({}, {post: dict.fromkeys(d, 1) for post, d in delen_van.items()})}
    delen, _ = opbouw(begrippen, {t: (Decimal(w), Decimal(0)) for t, w in bedragen.items()}, staten, ankers, lambda _: {}, True, set())
    uit = band(begrippen, delen, leasebewijs, True, None if rente is None else Decimal(rente))
    assert (uit["laag"], uit["hoog"]) == grenzen


def test_een_kasmaximum_bewijst_alleen_een_tekort():
    maximum = {"waarde": "80", "grens": "hoogstens"}
    assert _kasdekking(maximum, {"laag": "100", "hoog": "200"}) == {"oordeel": "tekort", "laag": None, "hoog": "0.8"}
    assert _kasdekking(maximum, {"laag": "40", "hoog": "50"}) == {"oordeel": "onzeker", "laag": None, "hoog": "2"}
    assert "reden" in _kasdekking(maximum, {"laag": None, "hoog": "50"})
