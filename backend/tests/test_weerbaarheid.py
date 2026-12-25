"""Een post die financiering kan bevatten, verhoogt alleen de bovengrens. Kas telt eenmaal en een saldo is geen betaalde rente."""

from collections import namedtuple
from decimal import Decimal

import pytest

from aimm.analyse.weerbaarheid import _kasdekking
from aimm.normalisatie import koppeltabellen
from aimm.normalisatie.ondernemingen import weerbaarheid
from aimm.normalisatie.ondernemingen.rentelast import NEGATIEF, betaalt_saldo, eigen_leaserente, rentelast
from aimm.normalisatie.ondernemingen.verplichtingen import Begrippen, band, eigen_begrippen, met_leases, opbouw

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
    # Wat naast een eigen post staat, bewijst niet wat erin zit. Haar eigen rekenrelaties wel.
    ("80", {EIGEN: 100, HANDEL: 40, DERIVAAT: 10, REST: 30}, (None, "130"), "onzeker"),
    ("80", {EIGEN: {HANDEL: 60, LENING: 40}, DERIVAAT: 10, REST: 30}, ("40", "70"), "overschot"),
])
@pytest.mark.parametrize("anker", ["ifrs-full:CurrentFinancialLiabilities", "ifrs-full:Borrowings"])
def test_alleen_bewezen_financiering_bewijst_een_tekort(kas, posten, grenzen, oordeel, anker):
    if anker == "ifrs-full:Borrowings" and posten.get(EIGEN) == 100:
        grenzen, oordeel = ("100", "130"), "tekort"  # deze verankering bewijst zelf dat de post een lening is
    delen_van = {post: w for post, w in posten.items() if isinstance(w, dict)}
    posten = {post: sum(w.values()) if post in delen_van else w for post, w in posten.items()}
    begrippen, kort = Begrippen(_TABEL), _TABEL["kortlopend"][0]
    totaal = sum(posten.values())
    feiten = {t: (Decimal(w), Decimal(0)) for t, w in {**posten, **{k: w for d in delen_van.values() for k, w in d.items()}, kort: totaal, _TABEL["passiva"]: totaal}.items()}
    staten = {"balans": ({}, {_TABEL["passiva"]: {kort: 1}, kort: dict.fromkeys(posten, 1),
                         **{post: dict.fromkeys(d, 1) for post, d in delen_van.items()}})}
    verslag = weerbaarheid.Verslag(_PUB, {}, staten, {(anker, EIGEN)}, dict, dict)
    delen, waarden = opbouw(begrippen, feiten, staten, eigen_begrippen(begrippen, [verslag])["a"], lambda _: {}, True, set())
    delen, volledig, _ = met_leases(begrippen, feiten, staten, delen, waarden, {}, True)
    uit = band(begrippen, delen, False, volledig)
    assert (uit["laag"], uit["hoog"]) == grenzen
    assert _kasdekking({"waarde": kas}, uit)["oordeel"] == oordeel


def test_een_belegging_binnen_een_getelde_belegging_telt_eenmaal():
    kas, binnen, activa = "us-gaap:CashAndCashEquivalentsAtCarryingValue", "us-gaap:AvailableForSaleSecuritiesDebtSecuritiesCurrent", "us-gaap:Assets"
    buiten, stand = "us-gaap:ShortTermInvestments", (None, "2025-12-31", "USD")
    bedragen = {t: (Decimal(w), Decimal(0)) for t, w in {kas: 40, buiten: 50, binnen: 50, activa: 90}.items()}
    verslag = weerbaarheid.Verslag(_PUB, {stand: bedragen}, {"balans": ({}, {activa: {kas: 1, buiten: 1}, buiten: {binnen: 1}})}, (), dict, dict)
    bron = namedtuple("Bron", "naam postnaam feit regel")(lambda *_: "x", None, lambda *_, **__: (None,) * 4, lambda _: None)
    assert weerbaarheid._kas(weerbaarheid._TABELLEN[False], verslag, stand, bron)["waarde"] == "90"


def test_een_negatief_jaar_met_een_andere_rentebron_maakt_betaalde_rente_overal_een_saldo():
    betaald, lease = _TABEL["betaalde_rente"][0], "x:Lease"
    eerder = {"ifrs-full:FinanceCosts": (Decimal(90), Decimal(0)), betaald: (Decimal(-71), Decimal(0))}
    later = {betaald: (Decimal(200), Decimal(0)), lease: (Decimal(50), Decimal(0))}
    verslag = weerbaarheid.Verslag(_PUB, {("2021-01-01", "2021-12-31", "EUR"): eerder, ("2025-01-01", "2025-12-31", "EUR"): later}, {}, (), dict, dict)
    assert rentelast(_TABEL, later, {}, (), lease)["soort"] == "betaald"
    assert rentelast(_TABEL, later, {}, (), lease, betaalt_saldo(_TABEL, [verslag], {"a": lease})) == {"reden": NEGATIEF}


@pytest.mark.parametrize("eerder, rente", [(30, 100), (25, 70)])
def test_een_last_naast_de_rente_telt_alleen_met_bewijs_dat_zij_leaserente_is(eerder, rente):
    tabel = koppeltabellen.us_gaap("ondernemingen")["weerbaarheid"]
    saldo, winst, bruto, lease = tabel["rentesaldo"][0], tabel["winst"][0], tabel["rentelasten"][0], tabel["leaserente"][0]
    def verslag(ref, post, bedrag):
        feiten = {t: (Decimal(w), Decimal(0)) for t, w in {bruto: 70, post: bedrag}.items()}
        staten = {"winst": ({}, {winst: {saldo: 1}, saldo: {bruto: -1, post: -1}})}
        return weerbaarheid.Verslag(_PUB._replace(referentie=ref), {("2025-01-01", "2025-12-31", "USD"): feiten}, staten, (), dict, dict)
    nu, oud = verslag("b", "x:Last", 30), verslag("a", lease, eerder)
    uit = rentelast(tabel, next(iter(nu.perioden.values())), nu.staten, (), eigen_lease=eigen_leaserente(tabel, [nu, oud]))
    assert sum(w for _, w in uit["posten"]) == rente and bool(uit["uitleg"]) == (rente == 70)
