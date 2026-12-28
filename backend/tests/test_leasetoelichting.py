"""Een aflossing van nul zonder kaspost telt alleen als geen enkel verslag over het boekjaar financiële leases noemt."""
import json
from decimal import Decimal
from types import SimpleNamespace

import pytest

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
LID = '<d:explicitMember dimension="us-gaap:LongtermDebtTypeAxis">us-gaap:CapitalLeaseObligationsMember</d:explicitMember>'


def schuld(datum):
    """Een schuld uit capital leases op deze datum, alleen als uitsplitsing gemeld."""
    return (f'<i:context xmlns:i="http://www.xbrl.org/2003/instance" id="b"><i:entity><i:segment>{LID}</i:segment></i:entity>'
            f'<i:period><i:instant>{datum}</i:instant></i:period></i:context><us-gaap:DebtInstrumentCarryingAmount contextRef="b"/>')


def bijlagen(nummer, inhoud="", verwijzing=None):
    """`verwijzing`: het xlink:href-attribuut van een tweede verwijzing in elke linkbase."""
    lid = "http://xbrl.org/2006/xbrldi"
    link = ('<l:linkbase xmlns:l="http://www.xbrl.org/2003/linkbase" xmlns:x="http://www.w3.org/1999/xlink"><l:{0}><l:loc '
            'x:href="http://xbrl.fasb.org/us-gaap/2023/elts/us-gaap-2023.xsd#us-gaap_LeaseCost" x:label="a"/>'
            + (f'<l:loc {verwijzing} x:label="b"/>' if verwijzing is not None else "") + '</l:{0}></l:linkbase>')
    instantie = (f'<x xmlns:us-gaap="http://fasb.org/us-gaap/2023" xmlns:d="{lid}" xmlns:i="http://www.xbrl.org/2003/instance">'
                 '<i:context id="k"><i:period><i:instant>2022-06-30</i:instant></i:period></i:context>'
                 '<us-gaap:LeaseCost contextRef="k">3425</us-gaap:LeaseCost>'
                 f'{inhoud}</x>')
    return {nummer + soort: SimpleNamespace(inhoud=tekst.encode())
            for soort, tekst in (("_htm.xml", instantie), ("_pre.xml", link.format("presentationLink")),
                                 ("_cal.xml", link.format("calculationLink")))}


def aflossing(ander="", *, gemeld=(), delen=DELEN, zonder=(), later=None, foutpagina=None, kwartaal=None,
              ingediend="2022-07-20", stand="OperatingLeaseLiability", verwijzing=None, soort="_pre.xml"):
    """De aflossing over 2021 als een later verslag de kasopgave levert en een ander verslag `ander` bevat.
    Een kwartaalbericht zonder bijlagen in de cache herhaalt alleen de balansstand `stand`. `kwartaal`: de
    inhoud van een kwartaalinstantie die voor de tussentijdse winst is opgeslagen en in Companyfacts nog ontbreekt.
    `verwijzing`: een extra verwijzing in de bijlage `soort` van het andere verslag.
    `later`: de inhoud van een jaarverslag dat volgens Companyfacts niets over 2021 meldt."""
    laatst, eerst = (Publicatie("", datum, nummer, datum) for nummer, datum in (("n24", "2024-01-31"), ("n23", "2023-02-03")))
    kas = dict(zip(("start", "datum", "valuta"), SLEUTEL), referentie="n24", bedragen={}, uitleg={}, herkomst={},
               ontbreekt={"leases": "Geen post"})
    opties = {(laatst, SLEUTEL): ({}, {"leases": ({}, {KOSTEN: delen})}, FEITEN),
              (eerst, SLEUTEL): (dict.fromkeys(gemeld, {15}), {}, {})}
    bestanden = {k: v for k, v in {**bijlagen("n24"), **bijlagen("n23", ander),
                                   **(bijlagen("n26", later) if later is not None else {})}.items() if k not in zonder}
    if verwijzing is not None:
        bestanden["n23" + soort] = bijlagen("n23", verwijzing=verwijzing)["n23" + soort]
    if foutpagina:
        bestanden[foutpagina] = SimpleNamespace(inhoud=b"<html><body>Request Rate Threshold Exceeded</body></html>")
    if kwartaal is not None:
        bestanden["q2_htm.xml"] = bijlagen("q2", kwartaal)["q2_htm.xml"]
        lijst = dict(accessionNumber="q2", form="10-Q", filingDate=ingediend, reportDate="", isXBRL=1, primaryDocument="", isInlineXBRL=1)
        bestanden["SEC-indieningen"] = SimpleNamespace(
            inhoud=json.dumps({"filings": {"recent": {k: [v] for k, v in lijst.items()}}}))
    feiten = {stand: {"units": {"USD": [dict(accn="q1", filed="2022-04-27", form="10-Q", end=SLEUTEL[1], val=2086)]}}}
    verslagen = [(p.referentie, p.bekend_op, SLEUTEL[1]) for p in (laatst, eerst)]
    if later is not None:
        verslagen.append(("n26", "2026-01-23", "2025-12-31"))
    feiten["Assets"] = {"units": {"USD": [dict(accn=n, filed=d, form="10-K", end=e, val=1) for n, d, e in verslagen]}}
    jaren = leasetoelichting.vul_aan([{"jaar": 2021, "kas": kas}], {2021: opties}, feiten, bestanden, {"n24", "n23", "n26"})
    bedrag = kas["bedragen"].get("leases")
    # Eén vaststelling: de vervangingsbehoefte volgt dezelfde uitkomst, en open noemt altijd een reden.
    assert (bedrag == "0") == (jaren == {2021}) == ("leases" not in kas["ontbreekt"])
    return bedrag


def test_alleen_operationele_leasekosten_geven_nul():
    assert aflossing() == "0"
    # Een bericht over een ander jaar telt niet, en een verwachting voor na de indiening evenmin (Netflix, 10-K over 2018).
    assert aflossing(kwartaal=schuld("2022-06-30")) == "0"
    assert aflossing(later="") == aflossing(later="", zonder=["n26_cal.xml"]) == "0"
    assert aflossing(kwartaal=schuld("2021-03-31"), ingediend="2021-01-29") == "0"
    assert aflossing(verwijzing='x:href="n-2021.xsd#n_Eigen"') == "0"


@pytest.mark.parametrize("geval", [
    dict(gemeld=[AFLOSSING]),  # Philip Morris 2019: een later verslag meldt de aflossing alsnog
    dict(ander="<us-gaap:FinanceLeaseLiability>2086</us-gaap:FinanceLeaseLiability>"),  # Alphabet 2021, 0001652044-23-000016
    dict(ander=LID),
    dict(stand="FinanceLeaseLiability"),  # een verslag zonder jaarstromen
    dict(kwartaal=schuld("2021-12-31")),
    dict(zonder=["n23_cal.xml"]),
    # Een gat wist geen bewijs: de leesbare rest telt, en zonder instantie is onbekend welke jaren het verslag meldt.
    dict(later=schuld("2021-12-31"), zonder=["n26_cal.xml"]),
    dict(later=schuld("2021-12-31"), zonder=["n26_htm.xml"]),
    dict(foutpagina="n23_cal.xml"),  # leesbare XML, maar geen rekenbijlage
    # Naast geldige verwijzingen blijft een verwijzing zonder doel een gat.
    dict(verwijzing=""),
    dict(verwijzing='x:href=""', soort="_cal.xml"),
    dict(verwijzing='x:href="http://xbrl.fasb.org/us-gaap/2023/elts/us-gaap-2023.xsd#us-gaap_Foo Bar"'),
    dict(delen={**DELEN, "eigen:FinanceLeaseCost": 1}),
    dict(delen={OPERATIONEEL: 1}),
])
def test_bewijs_van_financiele_leases_of_een_gat_houdt_de_nul_tegen(geval):
    assert aflossing(**geval) is None
