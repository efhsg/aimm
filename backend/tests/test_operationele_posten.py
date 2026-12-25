"""Tegenproeven voor operationele subtotalen en de kortlopende balanspost."""

from types import SimpleNamespace

from aimm.analyse import ondernemingen
from aimm.normalisatie import koppeltabellen
from aimm.normalisatie.ondernemingen import bedrijfsresultaat as m, kostprijs, resultatenrekening as r
from aimm.normalisatie.ondernemingen.strategieen import ifrs_uitsplitsing, us_gaap_uitsplitsing as us
from aimm.normalisatie.ondernemingen.balans import _kortlopend


def test_groepslasten_en_niet_operationele_baten_blijven_gescheiden():
    omzet, kost = "us-gaap:Revenues", "us-gaap:CostOfGoodsAndServicesSold"
    rente = "us-gaap:InterestIncomeExpenseNonoperatingNet"
    afschrijving = "us-gaap:DepreciationDepletionAndAmortization"
    kop = "us-gaap:IncomeStatementAbstract"
    for voor in (r._VOOR_OUD, r._VOOR):
        regels = [omzet, kost, us._VERKOOP, afschrijving, r._KOSTEN, rente, voor]
        pre = {kop: [(t, n, None) for n, t in enumerate(regels)]}
        cal = {voor: {omzet: 1, r._KOSTEN: -1, rente: 1},
               r._KOSTEN: {kost: 1, us._VERKOOP: 1, afschrijving: 1}}
        feiten = {t: (v, 0) for t, v in zip(regels, (100, 35, 5, 10, 50, -5, 45), strict=True)}

        def resultaat():
            return m._bedrijfsresultaat({}, feiten, {"ConsolidatedStatementsOfIncome": (pre, cal)}).bedrag

        def netto_omzet():
            pub = SimpleNamespace(gepubliceerd="2026-01-01", referentie="a")
            staten = {"ConsolidatedStatementsOfIncome": (pre, cal)}
            return m._jaar(2025, pub, {omzet: {100}}, feiten, staten)["omzet"]

        # De sluitende afleiding bevestigt ook haar omzet; zonder die afleiding blijft de omzet open.
        assert resultaat() == 50 and netto_omzet() == "100"
        cal[us._VERKOOP] = {rente: -1}
        assert resultaat() is None and netto_omzet() is None
        del cal[us._VERKOOP]
        del feiten[kost]  # de kostprijs kan alleen per product zijn gerapporteerd
        assert resultaat() == 50
        feiten[voor] = (44, 0)
        assert resultaat() is None
        feiten[voor] = (45, 0)
        del feiten[rente]
        assert resultaat() is None


def test_kortlopende_verplichtingen_vergen_bevestiging_op_de_groepsbalans():
    kop = "ifrs-full:StatementOfFinancialPositionAbstract"
    groep = "ifrs-full:CurrentLiabilitiesAbstract"
    actief, passief = "ifrs-full:Assets", "ifrs-full:EquityAndLiabilities"
    eigen, lang = "ifrs-full:Equity", "ifrs-full:NoncurrentLiabilities"
    deel = "ifrs-full:CurrentLiabilitiesOtherThanLiabilitiesIncludedInDisposalGroupsClassifiedAsHeldForSale"
    verkoop = "ifrs-full:LiabilitiesIncludedInDisposalGroupsClassifiedAsHeldForSale"
    posten = {actief: {100}, passief: {100}, eigen: {40}, lang: {10}, deel: {30}, verkoop: {20}}
    pre = {kop: [(t, i, None) for i, t in enumerate((actief, passief, eigen, lang, groep))],
           groep: [(deel, 1, None), (verkoop, 2, None)]}
    cal = {passief: {eigen: 1, lang: 1, deel: 1, verkoop: 1}}

    def kort(presentatie=pre):
        stand = dict(datum="2025-12-31", valuta="EUR", activa="100", bronposten={})
        marges = {("", stand["datum"], "EUR"): dict.fromkeys(posten, 0)}
        _kortlopend(stand, posten, ({"Balans": (presentatie, cal)}, set(), marges))
        return stand.get("kortlopend")

    assert kort() == "50"
    # Het lid van de enkelvoudige jaarrekening maakt de balans geen groepsbalans; de rolnaam telt niet.
    assert kort({**pre, kop: [*pre[kop], ("ifrs-full:SeparateMember", 9, None)]}) is None
    pre[kop].pop()
    pre[kop].extend(pre[groep])
    assert kort() is None
    posten[verkoop] = {0}
    posten[lang] = {30}
    assert kort() == "30"
    del posten[verkoop]
    assert kort() is None
    direct = "ifrs-full:CurrentLiabilities"
    posten[direct] = posten.pop(deel)
    cal[passief][direct] = cal[passief].pop(deel)
    for waarden in ({20}, {20, 21}, {None}, {0}):
        posten[verkoop] = waarden
        stand = dict(datum="2025-12-31", valuta="EUR", activa="100", kortlopend="30", bronposten={})
        _kortlopend(stand, posten, ({"Balans": (pre, cal)}, set(), {}))
        assert ("kortlopend" in stand) == (waarden == {0})


def test_onderliggende_financiering_is_geen_bedrijfspost():
    ander = "ifrs-full:OtherIncome"
    for tag in ("FinanceIncome", "InterestExpense", "RevenueFromInterest"):
        assert ifrs_uitsplitsing._gemengde_posten({ander: {"ifrs-full:" + tag: 1}}, [ander])
    assert not ifrs_uitsplitsing._gemengde_posten({ander: {"ifrs-full:OtherOperatingIncomeExpense": 1}}, [ander])
    # Een eigen post telt via de verankering, nooit op naam.
    eigen = {ander: {"ext:InterestIncome": 1}}
    assert not ifrs_uitsplitsing._gemengde_posten(eigen, [ander])
    assert ifrs_uitsplitsing._gemengde_posten(eigen, [ander], {("ifrs-full:FinanceIncome", "ext:InterestIncome")})


def test_contractomzet_vergt_aansluiting_met_afzonderlijke_accijns():
    # De rekenrelatie van de groepsstaat en de verankering van de accijns bepalen het nettobedrag.
    netto, accijns = "ext:Netto", "ext:Heffing"
    posten = {m._CONTRACT: {100}, netto: {90}, accijns: {10}}
    pre = {"ifrs-full:IncomeStatementAbstract": [(netto, 1, None)]}
    staten = {"winst": (pre, {netto: {m._CONTRACT: 1, accijns: -1}})}
    ankers = {("ifrs-full:TaxExpenseOtherThanIncomeTaxExpense", accijns)}
    assert m._omzet(posten, staten, ankers, contract=True)[0] == 90
    posten[accijns] = {9}
    assert m._omzet(posten, staten, ankers, contract=True)[0] is None
    # Een belastingpost die in de omzet zelf is opgenomen, laat de omzet open.
    posten[accijns] = {10}
    staten["winst"] = (pre, {m._CONTRACT: {netto: 1, accijns: 1}})
    assert m._omzet(posten, staten, ankers, contract=True)[0] is None


def test_strategieen_stoppen_bij_onzeker_en_leiden_niet_af_uit_meerdere_staten():
    from decimal import Decimal

    # IFRS-uitsplitsing: één winststaat met de keten tot de nettowinst geeft het resultaat met tegenproef.
    i = r._IFRS
    netto, voor, kop = i["nettowinst"], "ext:ResultaatVoorFinanciering", i["resultaatkop"]
    bruto, kost, functioneel = i["brutowinst"], i["kostprijs"][0], i["functionele_lasten"]
    buiten = i["buiten_bedrijf_functioneel"]
    cal = {netto: {voor: 1, i["financieel_resultaat"]: 1, i["winstbelasting"]: -1},
           voor: {bruto: 1, **functioneel, **buiten}, bruto: {r._OMZET_IFRS: 1, kost: -1}}
    bedragen = dict(zip((r._OMZET_IFRS, kost, bruto, *functioneel, *buiten, voor,
                         i["financieel_resultaat"], i["winstbelasting"], netto),
                        (100, 60, 40, 5, 4, 3, 2, 1, 3, 1, 33, -2, 6, 25), strict=True))
    feiten = {t: (Decimal(v), 0) for t, v in bedragen.items()}
    pre = {kop: [(t, n, None) for n, t in enumerate(bedragen)]}
    beslissing = m._bedrijfsresultaat({}, feiten, {"R4": (pre, cal)})
    assert beslissing.bedrag == 29 and beslissing.herkomst["tegenproef"]["uitkomst"] == "29"
    assert beslissing.herkomst["strategie"] == "uitsplitsing" and beslissing.onderbouwing["rol"] == "R4"
    # Twee passende staten: geen afleiding.
    assert m._bedrijfsresultaat({}, feiten, {"R4": (pre, cal), "R5": (pre, cal)}).bedrag is None

    # Lasten met rente: omzet min lasten plus de rente daarin, met tegenproef vanaf winst vóór belasting.
    lasten, rente, voor_ifrs = r._LASTEN_IFRS, r._RENTE, r._VOOR_IFRS
    deelnemingen, kosten, overig = i["deelnemingen"], sorted(i["bedrijfskosten"])[0], "ext:OverigeBaten"
    baten = "ext:Baten"
    staat = {voor_ifrs: {baten: 1, lasten: -1}, baten: {r._OMZET_IFRS: 1, deelnemingen: 1, overig: 1},
             lasten: {kosten: 1, rente: 1}}
    bedragen = dict(zip((r._OMZET_IFRS, deelnemingen, overig, baten, kosten, rente, lasten, voor_ifrs),
                        (100, 5, 3, 108, 80, 4, 84, 24), strict=True))
    feiten = {t: (v, 0) for t, v in bedragen.items()}
    posten = {t: {v} for t, (v, _) in feiten.items()}
    pre = {"ifrs-full:IncomeStatementAbstract": [(t, n, None) for n, t in enumerate(bedragen)]}
    ankers = {(sorted(r._NIET_OPERATIONEEL)[0], overig)}
    beslissing = m._bedrijfsresultaat(posten, feiten, {"R4": (pre, staat)}, ankers)
    assert beslissing.bedrag == 20 and beslissing.herkomst["tegenproef"]["uitkomst"] == "20"
    assert beslissing.herkomst["strategie"] == "omzet_min_lasten_exclusief_rente"
    # De volledige overige batenpost blijft buiten de berekening, ook zonder of met gemengde verankering (09g).
    assert m._bedrijfsresultaat(posten, feiten, {"R4": (pre, staat)}).bedrag == 20
    # Hoort de post volgens de verankering bij de omzet, dan is de netto-omzet onvolledig.
    beslissing = m._bedrijfsresultaat(posten, feiten, {"R4": (pre, staat)}, {(r._OMZET_IFRS, overig)})
    assert beslissing.bedrag is None and overig in beslissing.reden

    # US GAAP: omzet, deelnemingen en overige baten samen; rente en pensioenlasten buiten de diensttijd in de lasten.
    g = r._US["lasten_met_rente"]
    contract, baten, kosten = r._OMZET_US[1], r._US["omzet_totaal"], g["kosten"][0]
    rente, pensioen = r._US["rentelasten"], r._US["pensioenlasten_buiten_diensttijd"]
    staat = {r._VOOR_OUD: {baten: 1, r._KOSTEN: -1}, baten: {contract: 1, "ext:Deelnemingen": 1, "ext:Overig": 1},
             r._KOSTEN: {kosten: 1, rente: 1, pensioen: 1}}
    regels = [contract, "ext:Deelnemingen", "ext:Overig", baten, kosten, rente, pensioen, r._KOSTEN, r._VOOR_OUD]
    feiten = {t: (v, 0) for t, v in zip(regels, (100, 5, -2, 103, 80, 4, 1, 85, 18), strict=True)}
    pre = {"us-gaap:IncomeStatementAbstract": [(t, n, None) for n, t in enumerate(regels)]}

    def omzet_en_resultaat(feiten, staten):
        # Eén beslissing over de netto-omzet voor afleiding, marge en omloop.
        posten = {t: {v} for t, (v, _) in feiten.items()}
        invoer = m._invoer(posten, feiten, staten, ())
        beslissing = m._bedrijfsresultaat(posten, feiten, staten, (), invoer)
        nonlocal reden_omzet
        omzet, _, reden_omzet = m._omzetuitkomst(invoer)
        return omzet, beslissing

    reden_omzet = None

    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert (omzet, beslissing.bedrag, beslissing.herkomst["tegenproef"]["uitkomst"]) == (100, 20, "20")
    # Een onvolledige uitsplitsing (alleen de contractomzet) bewijst het brede totaal niet als omzet.
    delen, staat[baten] = staat[baten], {contract: 1}
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert omzet == 100 and beslissing.bedrag is None
    # Toont dezelfde groepsstaat nog een post die omzet kan zijn, dan blijft de omzet open, ook zonder rekenboog.
    tweede = "us-gaap:RevenueNotFromContractWithCustomerExcludingInterestIncome"
    feiten2 = {(tweede if t == "ext:Overig" else t): v for t, v in feiten.items()}
    pre2 = {kop: [(tweede if t == "ext:Overig" else t, n, x) for t, n, x in rij] for kop, rij in pre.items()}
    assert omzet_en_resultaat(feiten2, {"R4": (pre2, staat)})[0] is None
    # Een sluitende uitsplitsing van een bewezen omzetpost maakt haar directe delen ondergeschikt, ook eigen
    # posten: geen extra omzet, en een onderdeel is bij geen enkele omzetkeuze de volledige omzet. Zonder bogen
    # vanaf het batentotaal geldt het bewezen totaal van 100; zonder Batenstaat nooit het onderdeel van 90.
    goederen, diensten = r._GOEDEREN, "us-gaap:SalesRevenueServicesNet"
    for eigen in (diensten, "ext:Diensten"):
        feiten3 = {**feiten, goederen: (70, 0), eigen: (30, 0)}
        pre3 = {kop: [*rij, (goederen, 0.5, None), (eigen, 0.6, None)] for kop, rij in pre.items()}
        staat[contract] = {goederen: 1, eigen: 1}
        assert omzet_en_resultaat(feiten3, {"R4": (pre3, staat)})[0] == 100
    del staat[contract]
    for geheel in (goederen, diensten):
        for deel in (tweede, "ext:Overig10"):
            zonder = {t: d for t, d in staat.items() if t != baten} | {geheel: {contract: 1, deel: 1}}
            feiten4 = {**feiten, geheel: (100, 0), contract: (90, 0), deel: (10, 0)}
            pre4 = {kop: [(geheel, -1, None), (deel, 0.5, None), *rij] for kop, rij in pre.items()}
            assert omzet_en_resultaat(feiten4, {"R4": (pre4, zonder)})[0] == 100
            zonder.pop(r._VOOR_OUD)
            posten4 = {t: {v} for t, (v, _) in feiten4.items()}
            invoer = m._invoer(posten4, feiten4, {"R4": (pre4, zonder)}, ())
            assert invoer.baten is None and m._omzetuitkomst(invoer)[0] != 90
    # Zonder Batenstaat maar met het brede totaal getoond: een aparte omzetpost vóór dat totaal laat de omzet open.
    zonder = {t: d for t, d in staat.items() if t not in (baten, r._VOOR_OUD)} | {contract: {goederen: 1, tweede: 1}}
    for extra, verwacht in ((None, 100), (diensten, None)):
        feiten5 = {**feiten, contract: (100, 0), goederen: (90, 0), tweede: (10, 0)} | ({extra: (5, 0)} if extra else {})
        pre5 = {kop: [(goederen, -2, None), (tweede, -1, None), *([(extra, 0.5, None)] if extra else []), *rij]
                for kop, rij in pre.items()}
        posten5 = {t: {v} for t, (v, _) in feiten5.items()}
        assert m._omzetuitkomst(m._invoer(posten5, feiten5, {"R4": (pre5, zonder)}, ()))[0] == verwacht
    staat[baten] = delen
    # Een onbekende kostenpost laat alleen het resultaat open; de zelfstandig bewezen omzet blijft.
    staat[r._KOSTEN] = {"ext:Onbekend": 1, rente: 1, pensioen: 1}
    feiten["ext:Onbekend"] = feiten.pop(kosten)
    regels[regels.index(kosten)] = "ext:Onbekend"
    pre = {"us-gaap:IncomeStatementAbstract": [(t, n, None) for n, t in enumerate(regels)]}
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert omzet == 100 and beslissing.bedrag is None
    # Ook als de lasten geen erkende rentepost meer bevatten: de batenkant beslist over de omzet.
    staat[r._KOSTEN] = {"ext:Onbekend": 1, "ext:Rente": 1, pensioen: 1}
    feiten["ext:Rente"] = feiten.pop(rente)
    regels[regels.index(rente)] = "ext:Rente"
    pre = {"us-gaap:IncomeStatementAbstract": [(t, n, None) for n, t in enumerate(regels)]}
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert omzet == 100 and beslissing.bedrag is None
    # Een omzetpost diep in een overige batenpost maakt de netto-omzet onzeker.
    andere = "us-gaap:RevenueNotFromContractWithCustomerExcludingInterestIncome"
    staat["ext:Overig"] = {andere: 1, "ext:Rest": 1}
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert omzet is None and andere in beslissing.reden
    del staat["ext:Overig"]
    # Een tweede standaardpost die omzet kan zijn (buiten ASC 606): omzet en resultaat open,
    # ook als niets anders dan de contractomzet als omzetbegrip in de posten staat.
    staat[baten] = {contract: 1, "ext:Deelnemingen": 1, andere: 1}
    feiten[andere] = feiten.pop("ext:Overig")
    pre = {"us-gaap:IncomeStatementAbstract": [(andere if t == "ext:Overig" else t, n, None) for n, t in enumerate(regels)]}
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert omzet is None and beslissing.bedrag is None and andere in beslissing.reden

    # Het brede batentotaal zonder uitsplitsing bewijst geen netto-omzet (ExxonMobil, of Chevron zonder de
    # rekenrelaties onder Revenues); zonder lastenuitsplitsing blijft de levering bruikbaar.
    staat = {r._VOOR: {baten: 1, r._KOSTEN: -1}, r._KOSTEN: {kosten: 1, rente: 1}}
    regels = [baten, kosten, rente, r._KOSTEN, r._VOOR]
    feiten = {t: (v, 0) for t, v in zip(regels, (108, 80, 4, 84, 24), strict=True)}
    pre = {"us-gaap:IncomeStatementAbstract": [("ext:Regels", 0, None)],
           "ext:Regels": [(t, n, None) for n, t in enumerate(regels)]}
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert omzet is None and beslissing.bedrag is None and "baten" in reden_omzet
    del staat[r._KOSTEN]
    assert omzet_en_resultaat(feiten, {"R4": (pre, staat)})[0] is None
    # Een smal omzetbegrip als totaal is omzet, ongeacht zijn uitsplitsing.
    for diensten in ("ext:Diensten", "us-gaap:SalesRevenueServicesNet"):
        staat = {r._VOOR: {contract: 1, r._KOSTEN: -1}, contract: {r._GOEDEREN: 1, diensten: 1},
                 r._KOSTEN: {kosten: 1, rente: 1}}
        regels = [r._GOEDEREN, diensten, contract, kosten, rente, r._KOSTEN, r._VOOR]
        feiten = {t: (v, 0) for t, v in zip(regels, (70, 30, 100, 80, 4, 84, 16), strict=True)}
        pre["ext:Regels"] = [(t, n, None) for n, t in enumerate(regels)]
        assert omzet_en_resultaat(feiten, {"R4": (pre, staat)})[0] == 100
    # Rapporteert de staat de netto-omzet afzonderlijk naast de overige baten, dan maakt een eigen lid haar niet onzeker.
    totaal = "ext:TotaleBaten"
    staat = {r._VOOR: {totaal: 1, r._KOSTEN: -1}, totaal: {baten: 1, "ext:Overig": 1}, r._KOSTEN: {kosten: 1, rente: 1}}
    regels = [baten, "ext:Overig", totaal, kosten, rente, r._KOSTEN, r._VOOR]
    feiten = {t: (v, 0) for t, v in zip(regels, (100, 8, 108, 80, 4, 84, 24), strict=True)}
    pre["ext:Regels"] = [(t, n, None) for n, t in enumerate(regels)]
    omzet, beslissing = omzet_en_resultaat(feiten, {"R4": (pre, staat)})
    assert (omzet, beslissing.bedrag) == (100, 20)

    # US-GAAP-uitsplitsing: dezelfde staat in twee rollen laat het resultaat open.
    omzet, kostprijs = "us-gaap:Revenues", "us-gaap:CostOfGoodsAndServicesSold"
    rente, afschrijving = "us-gaap:InterestIncomeExpenseNonoperatingNet", "us-gaap:DepreciationDepletionAndAmortization"
    regels = [omzet, kostprijs, us._VERKOOP, afschrijving, r._KOSTEN, rente, r._VOOR]
    pre = {"us-gaap:IncomeStatementAbstract": [(t, n, None) for n, t in enumerate(regels)]}
    cal = {r._VOOR: {omzet: 1, r._KOSTEN: -1, rente: 1}, r._KOSTEN: {kostprijs: 1, us._VERKOOP: 1, afschrijving: 1}}
    feiten = {t: (v, 0) for t, v in zip(regels, (100, 35, 5, 10, 50, -5, 45), strict=True)}
    assert m._bedrijfsresultaat({}, feiten, {"R4": (pre, cal)}).bedrag == 50
    assert m._bedrijfsresultaat({}, feiten, {"R4": (pre, cal), "R5": (pre, cal)}).bedrag is None

    # Een tegenstrijdig gerapporteerd resultaat blijft open, ook al zou de uitsplitsing sluiten.
    resultaat = "us-gaap:OperatingIncomeLoss"
    pre["us-gaap:IncomeStatementAbstract"].append((resultaat, 9, None))
    beslissing = m._bedrijfsresultaat({resultaat: {50, 51}}, feiten | {resultaat: (50, 0)}, {"R4": (pre, cal)})
    assert beslissing.bedrag is None and "tegenstrijdig" in beslissing.reden


def test_kostprijs_zonder_brutowinst_vergt_een_volledig_begrip_en_geen_kostentotaal():
    omzet, volledig, deel = "us-gaap:Revenues", "us-gaap:CostOfRevenue", "us-gaap:CostOfGoodsAndServicesSold"

    def kies(kost, cal, **opgave):
        feiten = {omzet: (100, 0), kost: (60, 0)}
        staten = {"R4": ({"us-gaap:IncomeStatementAbstract": [(t, n, None) for n, t in enumerate((omzet, kost, r._VOOR))]}, cal)}
        return kostprijs._kies({"bronposten": {"omzet": [omzet]}, **opgave}, {t: {w} for t, (w, _) in feiten.items()}, staten, feiten, (), False)[0]

    assert kies(volledig, {r._VOOR: {omzet: 1, volledig: -1, us._VERKOOP: -1}}) == volledig
    # Kosten van een deel van de verkopen, een breder kostentotaal en kosten die de omzet precies tot het resultaat brengen tellen niet.
    assert kies(deel, {r._VOOR: {omzet: 1, deel: -1, us._VERKOOP: -1}}) is None
    assert kies(volledig, {r._VOOR: {omzet: 1, volledig: -1}, volledig: {deel: 1, us._VERKOOP: 1}}) is None
    assert kies(volledig, {r._VOOR: {omzet: 1, volledig: -1}}, resultaat="40") is None


def test_koppeltabellen_noemen_deelnemingen_zoals_analyse_ze_herkent():
    # Wijkt deze naam af, dan verdwijnt het voorbehoud bij het rendement zonder foutmelding.
    for bestand, tabel in (("ifrs.json", r._IFRS), ("us-gaap.json", r._US)):
        assert koppeltabellen.regel(bestand, "ondernemingen", tabel["deelnemingen"])["pad"] == ondernemingen._DEELNEMINGEN
