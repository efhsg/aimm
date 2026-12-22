"""Een te hoge omzet of een grens die als volledig bedrag telt, valt in het rapport niet op."""

from decimal import Decimal
from types import SimpleNamespace

import pytest

from aimm.analyse.kasstroom import winstkwaliteit
from aimm.normalisatie.ondernemingen.omzetketen import omzet_uit_staat

CONTRACT = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
ANDER, TOTAAL = "us-gaap:OtherIncome", "ext:TotalRevenues"
VERKOOP = "us-gaap:SalesRevenueGoodsNet"
BRUTO, RESULTAAT, KERN = "us-gaap:GrossProfit", "us-gaap:OperatingIncomeLoss", "ext:CoreOperatingProfit"
KOSTPRIJS, ONBEKEND, ACCIJNS = "us-gaap:CostOfRevenue", "ext:Levy", "us-gaap:ExciseAndSalesTaxes"


@pytest.mark.parametrize("staat, bedragen, omzet, voorbehoud", [
    ({RESULTAAT: {CONTRACT: 1, KOSTPRIJS: -1}}, {CONTRACT: 100, KOSTPRIJS: 60, RESULTAAT: 40}, CONTRACT, False),
    # Een onderdeel van een sluitend eigen omzettotaal is niet de volledige omzet.
    ({RESULTAAT: {TOTAAL: 1, KOSTPRIJS: -1}, TOTAAL: {CONTRACT: 1, "ext:RentalRevenue": 1}},
     {TOTAAL: 120, CONTRACT: 100, "ext:RentalRevenue": 20, KOSTPRIJS: 60, RESULTAAT: 60}, None, False),
    ({RESULTAAT: {CONTRACT: 1, ACCIJNS: -1, KOSTPRIJS: -1}},
     {CONTRACT: 100, ACCIJNS: 10, KOSTPRIJS: 50, RESULTAAT: 40}, None, False),
    # Een onverklaarde aftrek: vóór de brutowinst tegenspraak, anders een voorbehoud.
    ({BRUTO: {CONTRACT: 1, ONBEKEND: -1}}, {CONTRACT: 100, ONBEKEND: 60, BRUTO: 40}, None, False),
    # Afzonderlijke omzet telt mee tot en met het gemelde resultaat, ook na de brutowinst en een eigen tussentotaal
    # dat aan het resultaat is verankerd, en ook als onderdeel van bekende overige baten. Een onverklaarde last na de brutowinst is geen tegenspraak.
    ({BRUTO: {CONTRACT: 1, KOSTPRIJS: -1}, KERN: {BRUTO: 1, ONBEKEND: -1}, RESULTAAT: {KERN: 1, ANDER: 1},
      ANDER: {VERKOOP: 1}},
     {CONTRACT: 100, KOSTPRIJS: 60, BRUTO: 40, ONBEKEND: 30, KERN: 10, ANDER: 10, VERKOOP: 10, RESULTAAT: 20},
     None, False),
    ({BRUTO: {CONTRACT: 1, KOSTPRIJS: -1}, RESULTAAT: {BRUTO: 1, ONBEKEND: -1}},
     {CONTRACT: 100, KOSTPRIJS: 60, BRUTO: 40, ONBEKEND: 20, RESULTAAT: 20}, CONTRACT, False),
    ({RESULTAAT: {CONTRACT: 1, ONBEKEND: -1}}, {CONTRACT: 100, ONBEKEND: 60, RESULTAAT: 40}, CONTRACT, True),
])
def test_omzet_alleen_als_de_groepsstaat_haar_bevestigt(staat, bedragen, omzet, voorbehoud):
    rol = SimpleNamespace(pre={"staat": []}, cal=staat, berekening=staat, regels=frozenset(bedragen))
    keuze = omzet_uit_staat(SimpleNamespace(rollen=(rol,), ankers={(RESULTAAT, KERN)},
                                            posten={t: {v} for t, v in bedragen.items()},
                                            feiten={t: (v, 0) for t, v in bedragen.items()}))
    assert (keuze.begrip, bool(keuze.voorbehoud)) == (omzet, voorbehoud)


def _jaar(jaar, winst, grens):
    bedragen = {"operationeel": Decimal(100), "groepswinst": Decimal(winst), "leases": Decimal(0),
                **dict.fromkeys(("overige_ontvangsten", "rente", "rente_ontvangen", "dividend_ontvangen"), Decimal(0))}
    if not grens:
        bedragen["investeringen"] = Decimal(30)
    zijde = {"start": f"{jaar}-01-01", "datum": f"{jaar}-12-31", "valuta": "USD", "referentie": str(jaar)}
    return {"jaar": jaar, "kas": {
        **zijde, "bedragen": {k: str(v) for k, v in bedragen.items()}, "bronnen": {}, "herkomst": {}, "uitleg": {},
        "ontbreekt": {"investeringen": "Onbekende post"} if grens else {}, "basis": "Groep", "winstbasis": "Groep",
        "verwerkt": ["rente", "rente_ontvangen", "dividend_ontvangen"],
        "grenzen": {"investeringen": {"soort": "minstens", "bedrag": "30", "posten": [], "reden": "Onbekende post"}} if grens else {}}}


@pytest.mark.parametrize("winst, conclusie", [(80, "minder"), (60, "open")])
def test_een_bovengrens_bewijst_nooit_een_overschot_en_telt_niet_als_volledig_jaar(winst, conclusie):
    jaren = [_jaar(j, winst, grens) for j, grens in ((2022, False), (2023, False), (2024, True))]
    periode = winstkwaliteit(jaren)["perioden"]["5"]
    assert "vrij" not in jaren[2]["kas"]["bedragen"]
    assert jaren[2]["kas"]["kasmaat"]["conclusie"] == conclusie
    # Met twee volledige jaren staat het grensjaar apart; anders is de som zelf een bovengrens.
    assert sorted(periode["jaren"]) == [2022, 2023] and list(periode["grensjaren"]) == ["2024"] and "grens" not in periode
    begrensd = winstkwaliteit([_jaar(j, winst, j > 2022) for j in (2022, 2023, 2024)])["perioden"]["5"]
    assert sorted(begrensd["jaren"]) == [2022, 2023, 2024] and begrensd["grens"]["soort"] == "hoogstens"
    assert begrensd["kasmaat"]["conclusie"] == conclusie
