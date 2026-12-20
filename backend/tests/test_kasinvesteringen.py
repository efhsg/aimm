"""Tegenproeven voor de gedeelde investeringspost van de praktijkproef."""
from aimm.normalisatie.ondernemingen.kasstroom import kasopgave
from aimm.normalisatie.xbrl import Publicatie


def test_segmenten_bevestigen_de_betaling_voor_hetzelfde_jaar():
    jaar = ("2024-01-01", "2024-12-31", "USD")
    pub = Publicatie("", "2025-03-01", "jaar", "2025-03-01")
    aankoop = "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment"
    saldo = "us-gaap:NetCashProvidedByUsedInInvestingActivities"
    belegging = "us-gaap:PaymentsForProceedsFromInvestments"
    posten = {"us-gaap:NetCashProvidedByUsedInOperatingActivities": {100},
              aankoop: {30}, belegging: {20}, saldo: {-50}}
    # De segmentas in de presentatie maakt de toelichting een staat per segment; de rolnaam niet.
    pre = {"groep": [("us-gaap:StatementBusinessSegmentsAxis", 1, None), (aankoop, 2, None),
                     ("us-gaap:Depreciation", 3, None)]}
    staten = {"kas": ({}, {saldo: {aankoop: -1, belegging: -1}}), "toelichting": (pre, {})}

    def uitkomst(delen, periode=jaar):
        bewijs = {(periode, aankoop): delen}
        return kasopgave({(pub, jaar): (posten, staten, {})}, {}, lambda p: bewijs)["bedragen"].get("investeringen")

    segmenten = {("a",): 10, ("b", "oost"): 5, ("b", "west"): 15}
    assert uitkomst(segmenten) == "30"
    assert uitkomst({}) is None
    assert uitkomst(segmenten, (*jaar[:2], "EUR")) is None
    assert uitkomst({**segmenten, ("a",): 11}) is None
    assert uitkomst({("a",): 15, ("a", "oost"): 5, ("b",): 10}) is None


def test_twee_namen_een_gecombineerde_aankoop():
    jaar = ("2024-01-01", "2024-12-31", "EUR")
    breed = ("ifrs-full:PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwill"
             "InvestmentPropertyAndOtherNoncurrentAssets")
    fysiek = "ifrs-full:PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities"
    recht = "ifrs-full:PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"
    financieel = "ifrs-full:PurchaseOfFinancialInstrumentsClassifiedAsInvestingActivities"
    saldo = "ifrs-full:CashFlowsFromUsedInInvestingActivities"
    opties, ankers = {}, {}
    for naam in ("ext:Achats", "ext:Purchases"):
        pub = Publicatie(jaar[1], "2025-03-01", naam, "2025-03-01")
        posten = {naam: {30}, "ext:Effecten": {5}, saldo: {-35},
                  "ifrs-full:CashFlowsFromUsedInOperatingActivities": {100}}
        staat = {saldo: {naam: -1, "ext:Effecten": -1}}
        opties[pub, jaar] = posten, {"kas": ({}, staat)}, {}
        ankers[pub] = {(breed, naam), (naam, fysiek), (naam, recht),
                       (saldo, "ext:Effecten"), ("ext:Effecten", financieel)}
    rij = kasopgave(opties, ankers)
    assert rij["bedragen"]["investeringen"] == "30"
    assert set(rij["bronnen"]["investeringen"]) == {"ext:Achats", "ext:Purchases"}
    assert "één keer" in rij["uitleg"]["investeringen"]
    # Eén begrip telt eenmaal; het andere bevestigt alleen. Elk houdt de publicatie die het meldt.
    herkomst = rij["herkomst"]["investeringen"]
    assert herkomst["begrippen"] == {"ext:Achats": "ext:Achats", "ext:Purchases": "ext:Purchases"}
    assert sorted(herkomst["termen"], key=str) == [["ext:Achats", 1], ["ext:Purchases", None]]
    for conflict in ((breed, "ext:Effecten"), (naam, financieel)):
        ankers[pub].add(conflict)
        assert "investeringen" not in kasopgave(opties, ankers)["bedragen"]
        ankers[pub].remove(conflict)
    posten.update({naam: {31}, saldo: {-36}})
    assert "investeringen" not in kasopgave(opties, ankers)["bedragen"]


def test_voortgezette_aankopen_blijven_los_van_groepskasstroom():
    jaar = ("2024-01-01", "2024-12-31", "EUR")
    pub = Publicatie(jaar[1], "2025-03-01", "jaar", "2025-03-01")
    aankoop = ("ifrs-full:PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwill"
               "InvestmentPropertyAndOtherNoncurrentAssets")
    saldo = "ifrs-full:CashFlowsFromUsedInInvestingActivities"
    deel = saldo + "ContinuingOperations"
    posten = {aankoop: {30}, saldo: {-40}, deel: {-30},
              "ifrs-full:CashFlowsFromUsedInOperatingActivities": {100}}
    rij = kasopgave({(pub, jaar): (posten, {"kas": ({}, {deel: {aankoop: -1}})}, {})})
    assert "investeringen" not in rij["bedragen"]
    assert rij["bronnen"]["investeringen"] == {aankoop: "30"}
    assert "voortgezette" in rij["ontbreekt"]["investeringen"]

