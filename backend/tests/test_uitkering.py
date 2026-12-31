"""Dividend en inkoop: een ontbrekende post is niet vanzelf nul en een grens wijst de goede kant op."""

import json
from contextlib import nullcontext
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from aimm.analyse.prijs import _met_dividend
from aimm.analyse.uitkering import _jaar
from aimm.brondata import Bronbestand
from aimm.normalisatie import prijs as normalisatieprijs
from aimm.normalisatie.ondernemingen.uitkering import _Opgave, _dividend, _US

INKOOP, OVERIG, SCHULD = _US["inkoop"], "us-gaap:ProceedsFromPaymentsForOtherFinancingActivities", "us-gaap:RepaymentsOfDebt"


@pytest.mark.parametrize("posten, sluit, verwacht", [
    ({INKOOP: 600, SCHULD: 500}, True, "0"),
    ({INKOOP: 600, SCHULD: 500}, False, None),
    # Een overige post kan het dividend bevatten, ook als betaling en ontvangst daarin samen nul zijn.
    ({INKOOP: 600, OVERIG: 6}, True, None),
    ({INKOOP: 600, OVERIG: 0}, True, None),
])
def test_ontbrekend_dividend_is_alleen_nul_als_geen_andere_post_het_kan_bevatten(posten, sluit, verwacht):
    opgave = _Opgave({t: {Decimal(w)} for t, w in posten.items()}, dict.fromkeys(posten, -1) if sluit else None, {}, (), [],
                     lambda begrip, bedrag, id=None: {"begrip": begrip, "naam": None}, _US, "financiering")
    assert _dividend(opgave).get("waarde") == verwacht


@pytest.mark.parametrize("kas, dividend, verschil, bewijst, aandeel", [
    ("bedrag", {"reden": "Open."}, ("40", "hoogstens"), None, ("60", "minstens")),
    ("bedrag", {"waarde": "10", "grens": "hoogstens"}, ("30", "minstens"), "overschot", ("70", "hoogstens")),
    ("bedrag", {"waarde": "90", "grens": "hoogstens"}, ("-50", "minstens"), None, ("150", "hoogstens")),
    # Een bovengrens bewijst geen positieve kas: het verschil blijft staan, het percentage niet.
    ("grens", {"waarde": "10"}, ("30", "hoogstens"), None, (None, None)),
    ("grens", {"waarde": "90"}, ("-50", "hoogstens"), "tekort", (None, None)),
])
def test_een_grens_bewijst_alleen_wat_aan_haar_kant_ligt(kas, dividend, verschil, bewijst, aandeel):
    vrij = {"bedragen": {"vrij": "100"}} if kas == "bedrag" else {"grenzen": {"vrij": {"bedrag": "100", "reden": "Bovengrens."}}}
    uit = _jaar({"jaar": 2025, "kas": {**vrij, "valuta": "EUR", "kasmaat": {}}}, {"dividend": dividend, "inkoop": {"waarde": "60"}}, {})
    assert [(u.get("waarde") and f"{Decimal(u['waarde']):.0f}", u.get("grens")) for u in (uit["verschil"], uit["van_de_kas"])] == [verschil, aandeel]
    assert uit["verschil"].get("bewijst") == bewijst


def reeks(*betalingen, dag="2026-03-03", later=(), later_dag="2026-05-03"):
    return Bronbestand(datetime(2026, 7, 1, tzinfo=UTC), json.dumps(
        [{"date": d, "value": b, "unadjustedValue": b, "currency": "EUR"}
         for d, bedragen in ((dag, betalingen), (later_dag, later)) for b in bedragen]).encode())


ANDERS, GEEN = "wijst op andere dividenden", "geen gecorrigeerde koers"
# Slotkoersen van Sligro in 2025 en 2026: het begin, vlak vóór en op beide ex-datums (0,10 en 0,30 EUR) en het einde.
SLIGRO = "9.84 12.96 12.82 9.92 9.83 9.28", "9.4688 12.4711 12.4323 9.62 9.83 9.28"


# Eén koers per maand. De gecorrigeerde koers verwerkt 2 EUR dividend op 3 maart, bijvoorbeeld een regulier en een bijzonder dividend op dezelfde ex-datum.
@pytest.mark.parametrize("koersen, gecorrigeerd, levering, verwacht", [
    ("20 20 18 18", "18 18 18 18", reeks(0.5, 1.5), "0"),
    ("20 20 18 18", "18 18 18 18", reeks(1.75), ANDERS),
    ("20 20 18 18", "18 18 18 18", reeks(0.5), ANDERS),
    ("20 20 18 18", "18 18 18 18", reeks(), ANDERS),
    # Zonder dividend in de koers is een lege reeks volledig.
    ("20 20 18 18", "20 20 18 18", reeks(), "-10"),
    # Vlak vóór de ex-datum ontbreekt alleen de gecorrigeerde koers; de slotkoers van die dag draagt de toets.
    ("20 16 14 14", "17.5 - 14 14", reeks(2), "-20"),
    ("20 16 14 14", "17.5 - 14 14", reeks(1.75), ANDERS),
    ("20 16 14 14", "- 14 14 14", reeks(2), GEEN),
    ("20 16 14 14", "17.5 14 14 -", reeks(2), GEEN),
    ("20 20 18 18", "18 18 18 18", reeks(None), "onleesbaar"),
    # Een dubbele betaling verhult geen ontbrekende op een andere ex-datum, ook niet als beide hetzelfde deel van de koers zijn.
    (*SLIGRO, reeks(0.1, later=[0.3]), "-1.6"),
    (*SLIGRO, reeks(later=[0.3, 0.3]), ANDERS),
    (*SLIGRO, reeks(0.1, later=[0.3, 0.3]), ANDERS),
    ("20 20 18 18 20 18", "16.2 16.2 16.2 16.2 18 18", reeks(later=[2, 2], later_dag="2026-06-03"), ANDERS),
])
def test_alleen_een_aantoonbaar_volledige_dividendreeks_telt(koersen, gecorrigeerd, levering, verwacht):
    dagen = {f"2026-0{i}-03": (Decimal(k), None if g == "-" else Decimal(g))
             for i, (k, g) in enumerate(zip(koersen.split(), gecorrigeerd.split()), 1)}
    punten = [[dag, str(k)] for dag, (k, _) in dagen.items()]
    uit = _met_dividend(normalisatieprijs._dividend(levering, punten, [], dagen), punten[0], punten[-1], "EUR")
    assert verwacht in uit["reden"] if "reden" in uit else round(Decimal(uit["verandering"]), 1) == Decimal(verwacht)


def test_een_onleesbare_of_ingekorte_levering_vervangt_de_dividendreeks_niet():
    vol = reeks(0.5, 1.5)
    # Ook een eerste levering moet leesbaar zijn.
    for vorige, nieuw in ((None, reeks(None)), (vol, reeks(None)), (vol, reeks()), (vol, reeks(0.5)), (vol, reeks(1.5))):
        with pytest.raises(ValueError):
            normalisatieprijs.controleer("dividenden", nieuw, vorige, "", "", "EUR", {})
    # Dezelfde betalingen op een bijgestelde dag, samengevoegd, een reeks die altijd leeg was, of herstel van een onleesbaar bestand.
    for vorige, nieuw in ((vol, reeks(0.5, 1.5, dag="2026-03-02")), (vol, reeks(2)), (reeks(), reeks()), (reeks(None), vol)):
        normalisatieprijs.controleer("dividenden", nieuw, vorige, "", "", "EUR", {})


# De koers verwerkt alleen 2 EUR dividend op 3 mei. Een eerder geleverde ex-datum verdwijnt uit de levering.
@pytest.mark.parametrize("vorige, nieuw, aanvaard", [
    (reeks(0.5, later=[2]), reeks(later=[2]), True),
    # Ook de betaling van mei ontbreekt of is te laag: de koers spreekt de levering tegen.
    (reeks(0.5, later=[2]), reeks(), False),
    (reeks(0.5, later=[2]), reeks(later=[1.5]), False),
    # Zo klein dat de koers niet uitwijst of de betaling er was.
    (reeks(0.0001, later=[2]), reeks(later=[2]), False),
    # Een nabije ex-datum vervangt geen betaling die de koers bevestigt door een die hij tegenspreekt.
    (reeks(later=[2]), reeks(later=[2], later_dag="2026-05-02"), True),
    (reeks(later=[2]), reeks(later=[4], later_dag="2026-05-10"), False),
    # Een verdwenen betaling van vóór de eerste koers telt niet mee: zij eist geen vervanging op en dekt geen verlies erna.
    (reeks(0.5, dag="2026-01-02", later=[2], later_dag="2026-01-03"), reeks(2, dag="2026-01-12"), True),
    (reeks(0.5, dag="2025-12-03", later=[2]), reeks(), False),
])
def test_alleen_de_koers_bewijst_dat_een_verdwenen_dividend_een_correctie_is(vorige, nieuw, aanvaard):
    koersen = [{"date": f"2026-0{i}-03", "close": k, "adjusted_close": 18} for i, k in enumerate((20, 20, 20, 20, 18, 18), 1)]
    bestanden = {normalisatieprijs.KOERS: Bronbestand(vorige.opgehaald_op, json.dumps(koersen).encode()),
                 normalisatieprijs.SPLITSINGEN: Bronbestand(vorige.opgehaald_op, b"[]")}
    with nullcontext() if aanvaard else pytest.raises(ValueError):
        normalisatieprijs.controleer("dividenden", nieuw, vorige, "", "", "EUR", bestanden)
