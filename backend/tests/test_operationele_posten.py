"""Tegenproeven voor operationele subtotalen en de kortlopende balanspost."""

from aimm.normalisatie.ondernemingen import bedrijfsresultaat as m
from aimm.normalisatie.ondernemingen.balans import _kortlopend


def test_groepslasten_en_niet_operationele_baten_blijven_gescheiden():
    omzet, kost = "us-gaap:Revenues", "us-gaap:CostOfGoodsAndServicesSold"
    rente = "us-gaap:InterestIncomeExpenseNonoperatingNet"
    afschrijving = "us-gaap:DepreciationDepletionAndAmortization"
    kop = "us-gaap:IncomeStatementAbstract"
    for voor in (m._VOOR_OUD, m._VOOR):
        regels = [omzet, kost, m._VERKOOP, afschrijving, m._KOSTEN, rente, voor]
        pre = {kop: [(t, n, None) for n, t in enumerate(regels)]}
        cal = {voor: {omzet: 1, m._KOSTEN: -1, rente: 1},
               m._KOSTEN: {kost: 1, m._VERKOOP: 1, afschrijving: 1}}
        feiten = {t: (v, 0) for t, v in zip(regels, (100, 35, 5, 10, 50, -5, 45), strict=True)}

        def resultaat():
            return m._bedrijfsresultaat({}, feiten, {"ConsolidatedStatementsOfIncome": (pre, cal)})[0]

        assert resultaat() == 50
        cal[m._VERKOOP] = {rente: -1}
        assert resultaat() is None
        del cal[m._VERKOOP]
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
        assert m._gemengde_posten({ander: {"ifrs-full:" + tag: 1}}, [ander])
    assert not m._gemengde_posten({ander: {"ifrs-full:OtherOperatingIncomeExpense": 1}}, [ander])
    # Een eigen post telt via de verankering, nooit op naam.
    eigen = {ander: {"ext:InterestIncome": 1}}
    assert not m._gemengde_posten(eigen, [ander])
    assert m._gemengde_posten(eigen, [ander], {("ifrs-full:FinanceIncome", "ext:InterestIncome")})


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
