"""Een aflossing van nul zonder kaspost telt alleen als geen enkel verslag over het boekjaar financiële leases noemt."""
from decimal import Decimal
from types import SimpleNamespace

import pytest

from aimm.normalisatie.lezers.sec import gebruikte_begrippen
from aimm.normalisatie.ondernemingen import leasetoelichting
from aimm.normalisatie.xbrl import Publicatie

US = "us-gaap:"
KOSTEN, OPERATIONEEL, VARIABEL = US + "LeaseCost", US + "OperatingLeaseCost", US + "VariableLeaseCost"
AFLOSSING = US + "FinanceLeasePrincipalPayments"
SLEUTEL = "2021-01-01", "2021-12-31", "USD"
# Alphabet 2021 in miljoenen, uit 0001652044-24-000022: de leasekosten sluiten zonder financieel deel.
FEITEN = {KOSTEN: (Decimal(3425), Decimal("0.5")), OPERATIONEEL: (Decimal(2699), Decimal("0.5")),
          VARIABEL: (Decimal(726), Decimal("0.5"))}
DELEN = {OPERATIONEEL: 1, VARIABEL: 1}


def bijlagen(nummer, inhoud=""):
    lid = "http://xbrl.org/2006/xbrldi"
    link = ('<l:linkbase xmlns:l="http://www.xbrl.org/2003/linkbase" xmlns:x="http://www.w3.org/1999/xlink"><l:{0}><l:loc '
            'x:href="http://xbrl.fasb.org/us-gaap/2023/elts/us-gaap-2023.xsd#us-gaap_LeaseCost" x:label="a"/></l:{0}></l:linkbase>')
    instantie = (f'<x xmlns:us-gaap="http://fasb.org/us-gaap/2023" xmlns:d="{lid}"><us-gaap:LeaseCost>3425</us-gaap:LeaseCost>'
                 f'{inhoud}</x>')
    return {nummer + soort: SimpleNamespace(inhoud=tekst.encode())
            for soort, tekst in (("_htm.xml", instantie), ("_pre.xml", link.format("presentationLink")),
                                 ("_cal.xml", link.format("calculationLink")))}


def aflossing(ander="", *, gemeld=(), delen=DELEN, zonder=(), foutpagina=None, stand="OperatingLeaseLiability"):
    """De aflossing over 2021 als een later verslag de kasopgave levert en een ander verslag `ander` bevat.
    Een kwartaalbericht zonder bijlagen in de cache herhaalt alleen de balansstand `stand`."""
    laatst, eerst = (Publicatie("", datum, nummer, datum) for nummer, datum in (("n24", "2024-01-31"), ("n23", "2023-02-03")))
    kas = dict(zip(("start", "datum", "valuta"), SLEUTEL), referentie="n24", bedragen={}, uitleg={}, herkomst={},
               ontbreekt={"leases": "Geen post"})
    opties = {(laatst, SLEUTEL): ({}, {"leases": ({}, {KOSTEN: delen})}, FEITEN),
              (eerst, SLEUTEL): (dict.fromkeys(gemeld, {15}), {}, {})}
    bestanden = {k: v for k, v in {**bijlagen("n24"), **bijlagen("n23", ander)}.items() if k not in zonder}
    if foutpagina:
        bestanden[foutpagina] = SimpleNamespace(inhoud=b"<html><body>Request Rate Threshold Exceeded</body></html>")
    feiten = {stand: {"units": {"USD": [dict(accn="q1", filed="2022-04-27", form="10-Q", end=SLEUTEL[1], val=2086)]}}}
    jaren = leasetoelichting.vul_aan([{"jaar": 2021, "kas": kas}], {2021: opties}, feiten, {"n24", "n23"},
                                     lambda nummer: gebruikte_begrippen(bestanden, nummer))
    bedrag = kas["bedragen"].get("leases")
    # Eén vaststelling: de vervangingsbehoefte volgt dezelfde uitkomst, en open noemt altijd een reden.
    assert (bedrag == "0") == (jaren == {2021}) == ("leases" not in kas["ontbreekt"])
    return bedrag


def test_alleen_operationele_leasekosten_geven_nul():
    assert aflossing() == "0"


@pytest.mark.parametrize("geval", [
    dict(gemeld=[AFLOSSING]),  # Philip Morris 2019: een later verslag meldt de aflossing alsnog
    dict(ander="<us-gaap:FinanceLeaseLiability>2086</us-gaap:FinanceLeaseLiability>"),  # Alphabet 2021, 0001652044-23-000016
    dict(ander='<d:explicitMember dimension="us-gaap:LongtermDebtTypeAxis">us-gaap:CapitalLeaseObligationsMember</d:explicitMember>'),
    dict(stand="FinanceLeaseLiability"),  # een verslag zonder jaarstromen
    dict(zonder=["n23_cal.xml"]),
    dict(foutpagina="n23_cal.xml"),  # leesbare XML, maar geen rekenbijlage
    dict(delen={**DELEN, "eigen:FinanceLeaseCost": 1}),
    dict(delen={OPERATIONEEL: 1}),
])
def test_bewijs_van_financiele_leases_of_een_gat_houdt_de_nul_tegen(geval):
    assert aflossing(**geval) is None
