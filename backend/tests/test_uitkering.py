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
from aimm.normalisatie.ondernemingen.uitkering import _Opgave, _dividend, _tegenbewijs, _IFRS, _US, Verloop, verloop_sec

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


def _alleen_totaal(tabel, totaal, feiten, minderheid):
    """Een verslag over 2025 met alleen het totale dividend in de kasstroom, en het verloop en de balans in `feiten`."""
    return _dividend(_Opgave({tabel["dividend_totaal"]: {Decimal(totaal)}}, None, {}, (), [], lambda begrip, bedrag, id=None, dag=None: {"waarde": str(bedrag)},
                             tabel, "financiering", None, ("2025-01-01", "2025-12-31", "USD"),
                             lambda: Verloop({k: Decimal(w) for k, w in feiten.items()}, {}, minderheid,
                                             _tegenbewijs(tabel, ((b, [lid], van, tot, w) for (b, van, tot, lid), w in feiten.items())))))


VORIG, NU = ("2024-01-01", "2024-12-31"), ("2025-01-01", "2025-12-31")


def _standen(tabel, kolom, *dagen):
    return {(tabel["standen"][0], "", dag, tabel[kolom]): 1000 for dag in dagen}


# Genuine Parts met zijn eigen post in de minderheidskolom, en een verslag waarin 2 van de beginschuld van 10 vorig jaar aan de minderheid is toegekend.
@pytest.mark.parametrize("totaal, begin, toegekend, eind, geval, grens", [
    (563842, 134355, 572778, 143291, "eigen post", None),
    (563842, 134356, 572778, 143291, "eigen post", "hoogstens"),
    (52, 10, 50, 8, "", None),
    (52, 10, 50, 8, "minderheidsdividend", "hoogstens"),
    # Van vorig jaar is alleen de winst van de moeder gemeld, of de minderheidskolom ontbreekt dan.
    (52, 10, 50, 8, "alleen moederwinst", "hoogstens"),
    (52, 10, 50, 8, "geen minderheidskolom", "hoogstens"),
])
def test_een_sluitende_som_telt_alleen_als_beide_jaarverlopen_geen_minderheidsdividend_tonen(totaal, begin, toegekend, eind, geval, grens):
    tabel = _US["dividend_verloop"]
    begrip, schuld, dagen = tabel["dividend"][-1], tabel["te_betalen"], ("2023-12-31", VORIG[1], NU[1])
    vorig = dagen[1:] if geval == "alleen moederwinst" else dagen
    feiten = {(schuld, "", VORIG[1], None): begin, (schuld, "", NU[1], None): eind, (begrip, *NU, tabel["moeder"]): toegekend,
              ("#winst" if geval == "alleen moederwinst" else begrip, *VORIG, tabel["moeder"]): toegekend,
              **_standen(tabel, "moeder", *vorig), **_standen(tabel, "minderheid", *(dagen[1:] if geval == "geen minderheidskolom" else vorig))}
    if geval in ("eigen post", "minderheidsdividend"):
        feiten["#eigen" if geval == "eigen post" else begrip, *VORIG, tabel["minderheid"]] = 2
    uit = _alleen_totaal(_US, totaal, feiten, True)
    assert (uit["waarde"], uit.get("grens")) == (str(totaal), grens)
    assert uit.get("aanname") == (None if grens else {"jaren": [2024, 2025], "beginschuld": str(begin)})
    assert ("eigen post" in uit.get("uitleg", "")) == (geval == "eigen post" and not grens)


def test_een_minderheidsdividend_per_dochter_blijft_tegenbewijs():
    begrip = _US["dividend_verloop"]["dividend_minderheid"][-1]
    instantie = f'''<x xmlns="http://www.xbrl.org/2003/instance" xmlns:us-gaap="http://fasb.org/us-gaap/2025" xmlns:srt="http://fasb.org/srt/2025"
        xmlns:eigen="urn:eigen" xmlns:iso4217="http://www.xbrl.org/2003/iso4217" xmlns:d="http://xbrl.org/2006/xbrldi">
      <context id="c"><entity><identifier>1</identifier><segment><d:explicitMember dimension="srt:OwnershipAxis">eigen:Dochter</d:explicitMember></segment>
        </entity><period><startDate>{VORIG[0]}</startDate><endDate>{VORIG[1]}</endDate></period></context>
      <unit id="u"><measure>iso4217:USD</measure></unit><{begrip} contextRef="c" unitRef="u" decimals="0">2</{begrip}></x>'''
    verloop = verloop_sec({"n_htm.xml": Bronbestand(datetime(2026, 7, 1, tzinfo=UTC), instantie.encode())}, "n", 1, "USD")
    assert (verloop.bedragen, verloop.tegenbewijs) == ({}, {VORIG})


@pytest.mark.parametrize("geval, grens", [
    ("geen minderheid", None),                    # ASML in 2025
    ("lege kolom", None),
    ("dividend in kolom", "hoogstens"),
    ("vorig dividend in kolom", "hoogstens"),     # de betaling kan die schuld bevatten
    ("eigen post in kolom", "hoogstens"),         # Walmart in 2019
    ("alleen een toelichting", "hoogstens"),      # bijvoorbeeld over een overname
])
def test_een_verdeling_telt_alleen_als_het_verloop_geen_deel_voor_de_minderheid_toont(geval, grens):
    tabel = _IFRS["dividend_verloop"]
    begrip, minderheid = tabel["dividend"][0], tabel["minderheid"]
    feiten = {(begrip, *NU, None): 25503, (begrip, *NU, tabel["onderdelen"][-2]): 25503}
    if "kolom" in geval:
        feiten |= _standen(tabel, "minderheid", VORIG[1], NU[1])
    feiten |= {"dividend in kolom": {(begrip, *NU, minderheid): 1}, "vorig dividend in kolom": {(begrip, *VORIG, minderheid): 2},
               "eigen post in kolom": {("wmt:Eigen", *NU, minderheid): 488},
               "alleen een toelichting": {(tabel["standen"][0], "", NU[1], minderheid): 5, ("ifrs-full:Winst", *NU, minderheid): 1}}.get(geval, {})
    assert _alleen_totaal(_IFRS, 25503, feiten, geval != "geen minderheid").get("grens") == grens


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
