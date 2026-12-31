"""Tegenproeven voor ontbrekende, gewijzigde en anders ingedeelde SEC-feiten."""
from aimm.normalisatie.ondernemingen.kasstroom import kasopgave
from aimm.normalisatie.ondernemingen.herzieningen import _verplaatste_last
from aimm.normalisatie.xbrl import Publicatie
from aimm.analyse.kasstroom import na_aankopen, winstkwaliteit

_JAAR = ("2023-01-01", "2023-12-31", "USD")
_OUD = Publicatie(None, "2024-02-01", "oud", "2024-02-01")
_NIEUW = Publicatie(None, "2025-02-01", "nieuw", "2025-02-01")
_VOOR = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"
_NETTO = "us-gaap:NetIncomeLoss"
_TAX = "us-gaap:IncomeTaxExpenseBenefit"
_KAS = "us-gaap:NetCashProvidedByUsedInOperatingActivities"
# Een standaardkop maakt een rol een primaire staat; een segmentas of het lid van de
# enkelvoudige jaarrekening maakt haar een uitsplitsing. De rolnaam telt niet.
_STAAT = {"us-gaap:IncomeStatementAbstract": [(_NETTO, 1, None)]}
_ENKELVOUDIG = {**_STAAT, "us-gaap:IncomeStatementAbstract": [(_NETTO, 1, None), ("srt:ParentCompanyMember", 2, None)]}
_SEGMENT = {**_STAAT, "us-gaap:IncomeStatementAbstract": [(_NETTO, 1, None),
                                                          ("us-gaap:StatementBusinessSegmentsAxis", 2, None)]}


def test_eigen_kaspost_alleen_uit_dezelfde_opgave():
    bedragen = {_VOOR: 12, _TAX: 2, _NETTO: 10, _KAS: 14}
    posten = {t: {v} for t, v in bedragen.items()}
    feiten = {t: (v, 0) for t, v in bedragen.items()}
    kosten = "ext:Kosten"
    staat = {_NETTO: {_VOOR: 1, _TAX: -1}, _KAS: {_NETTO: 1, kosten: 1}}
    opties = {(_OUD, _JAAR): (posten, {"staat": (_STAAT, staat)}, feiten)}

    def winst():
        return kasopgave(opties)["bedragen"].get("groepswinst")

    assert winst() is None
    feiten[kosten] = (4, 0)
    assert winst() == "10"
    opties[_NIEUW, _JAAR] = ({_NETTO: {60}}, {}, {})
    assert winst() is None
    later = Publicatie(None, "2025-03-01", "later", "2025-03-01")
    opties[later, _JAAR] = ({"us-gaap:NetIncomeLossAttributableToNoncontrollingInterest": {0}}, {}, {})
    assert winst() is None
    del opties[later, _JAAR]
    opties[_NIEUW, _JAAR] = ({_NETTO: {10}, "us-gaap:NetIncomeLossAttributableToNoncontrollingInterest": {4}}, {}, {})
    assert winst() is None
    del opties[_NIEUW, _JAAR]
    rollen = opties[_OUD, _JAAR][1]
    rollen["staat"] = (_ENKELVOUDIG, staat)
    assert winst() is None
    rollen["staat"] = (_STAAT, staat)
    rollen["andereStaat"] = (_STAAT, {_NETTO: {"ext:AndereGrondslag": 1}})
    assert winst() is None
    del rollen["andereStaat"]
    posten[kosten] = {6}
    assert winst() is None
    del posten[kosten]
    feiten[kosten] = (None, None)
    assert winst() is None


def test_resultaat_uit_deelnemingen_telt_alleen_als_de_optelling_sluit():
    deel = "us-gaap:IncomeLossFromEquityMethodInvestments"
    staat = {_NETTO: {_VOOR: 1, _TAX: -1, deel: 1}, _KAS: {_NETTO: 1}}

    def winst(uit_deelnemingen):
        bedragen = {_VOOR: 99_671, _TAX: 14_761, deel: uit_deelnemingen, _NETTO: 84_969, _KAS: 84_969}
        opgave = {t: {v} for t, v in bedragen.items()}, {"staat": (_STAAT, staat)}, {t: (v, 0) for t, v in bedragen.items()}
        return kasopgave({(_NIEUW, _JAAR): opgave})["bedragen"].get("groepswinst")

    assert winst(59) == "84969"
    assert winst(1_059) is None


def test_ondergrens_is_geen_volledig_bedrag_en_vervalt_bij_correctie():
    aankoop = "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment"
    totaal = "us-gaap:NetCashProvidedByUsedInInvestingActivities"
    overig = "ext:AcquisitionsAndPurchasesOfIntangibleAssets"
    feiten = {_KAS: (100, 0), aankoop: (30, 0), totaal: (-50, 0), overig: (20, 0)}
    staat = {totaal: {aankoop: -1, overig: -1}}
    posten = {t: {v} for t, (v, _) in feiten.items() if t != overig}
    opties = {(_OUD, _JAAR): (posten, {"kas": ({}, staat)}, feiten)}
    jaren = [{"jaar": 2023, "kas": kasopgave(opties)}]
    winstkwaliteit(jaren)
    kas = jaren[0]["kas"]
    assert {v: (g["soort"], g["bedrag"]) for v, g in kas["grenzen"].items()} == {
        "investeringen": ("minstens", "30"), "na_investeringen": ("hoogstens", "70"), "vrij": ("hoogstens", "70")}
    assert na_aankopen(kas)["status"] == "grens"
    assert not {"investeringen", "na_investeringen", "vrij"} & kas["bedragen"].keys()
    opties[_NIEUW, _JAAR] = ({aankoop: {60}}, {}, {})
    herzien = kasopgave(opties)
    assert "materieel" not in herzien["bedragen"] and "investeringen" not in herzien["grenzen"]


def test_herindeling_vereist_sluitende_bronnen_en_ongewijzigde_overige_posten():
    omzet, resultaat = "us-gaap:Revenues", "us-gaap:OperatingIncomeLoss"
    lasten, overig = "us-gaap:CostsAndExpenses", "us-gaap:NonoperatingIncomeExpense"
    kosten, apart = "us-gaap:GeneralAndAdministrativeExpense", "ext:Vergoeding"
    rente, baten = "us-gaap:InterestExpense", "us-gaap:InterestIncomeOther"
    opgaven, versies = {}, {}
    for pub, v in ((_OUD, 0), (_NIEUW, 2)):
        bedragen = {omzet: 100, kosten: 20-v, lasten: 20-v, resultaat: 80+v,
                    rente: 1, baten: 6, overig: 5-v, _VOOR: 85, _NETTO: 70, _TAX: 15}
        staat = {resultaat: {omzet: 1, lasten: -1}, lasten: {kosten: 1}, overig: {rente: -1, baten: 1},
                 _VOOR: {resultaat: 1, overig: 1}, _NETTO: {_VOOR: 1, _TAX: -1}}
        if v:
            bedragen[apart] = v
            staat[overig][apart] = -1
        feiten = {t: (w, 0) for t, w in bedragen.items()}
        posten = {t: {w} for t, w in bedragen.items()}
        opgaven[pub, _JAAR] = posten, {"winst": (_STAAT, staat)}, feiten
        versies[pub.referentie] = pub, feiten
    oud = {"omzet": "100", "resultaat": "80", "referentie": "oud",
           "bronposten": {"omzet": [omzet], "resultaat": [resultaat]}}
    nieuw = {**oud, "resultaat": "82", "opgaven": [], "bronnen": {"eind": ["oud"]}, "onderbouwing": {"resultaat": {"referentie": "nieuw"}}}

    nieuw["opgaven"] = [{**nieuw, "referentie": "nieuw", "start": _JAAR[0], "datum": _JAAR[1], "valuta": _JAAR[2]}]

    def bewijs():
        return _verplaatste_last(oud, nieuw, opgaven, _JAAR, versies, "nieuw")

    assert bewijs() == (kosten, apart, 2)
    rollen = opgaven[_NIEUW, _JAAR][1]
    rollen["winst"] = (_SEGMENT, rollen["winst"][1])
    assert not bewijs()
    rollen["winst"] = (_STAAT, rollen["winst"][1])
    posten[kosten] = {99}
    assert not bewijs()
    posten[kosten] = {18}
    for t in (rente, baten):
        feiten[t] = (bedragen[t]+2, 0)
        posten[t] = {bedragen[t]+2}
    assert not bewijs()
    for t in (rente, baten):
        feiten[t], posten[t] = (bedragen[t], 0), {bedragen[t]}
    assert bewijs() == (kosten, apart, 2)
    # Een extensie heeft per indiening een eigen naam en telt via haar plaats in de rekenrelatie.
    for pub in (_OUD, _NIEUW):
        p, rollen, f = opgaven[pub, _JAAR]
        naam = "ext:Baten" + pub.referentie
        rollen["winst"][1][overig][naam] = rollen["winst"][1][overig].pop(baten)
        f[naam], p[naam] = f.pop(baten), p.pop(baten)
    assert bewijs() == (kosten, apart, 2)
    # Een nulbedrag onderscheidt geen extensies. Dan bewijst de rest niets.
    for pub in (_OUD, _NIEUW):
        p, rollen, f = opgaven[pub, _JAAR]
        rollen["winst"][1][overig]["ext:Nul" + pub.referentie] = 1
        f["ext:Nul" + pub.referentie], p["ext:Nul" + pub.referentie] = (0, 0), {0}
    assert not bewijs()
