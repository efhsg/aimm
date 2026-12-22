"""Een leasebetaling uit tekst telt alleen met bewezen inhoud en plaats en de rentelast uit hetzelfde verslag."""
from aimm.normalisatie.ondernemingen import leasebetalingen
from aimm.normalisatie.xbrl import Publicatie

IFRS = "ifrs-full:"
BETALING, RENTELAST = IFRS + "DisclosureOfLeasesExplanatory", IFRS + "DisclosureOfInterestExpenseExplanatory"
OPERATIONEEL, FINANCIERING = IFRS + "CashFlowsFromUsedInOperatingActivities", IFRS + "CashFlowsFromUsedInFinancingActivities"
AFLOSSING = IFRS + "RepaymentsOfBorrowingsClassifiedAsFinancingActivities"
RENTE = IFRS + "InterestPaidClassifiedAsFinancingActivities"
MILJOEN = 10 ** 6
ONDER_FINANCIERING = "the Consolidated Statement of Cash Flows within Cash flows from financing activities"


def zin(betaald, eerder, plaats=ONDER_FINANCIERING, inhoud="repayment of principal and payment of interest"):
    return (f"<div>The total cash outflow in respect of leases representing {inhoud} in 2022 was ${betaald} million</div>"
            f"<div>(2021: ${eerder} million), recognised in {plaats}.</div>")


def tabel(rente, eerder, extra=""):
    return ("<div>10. Interest expense</div><table><tr><td></td><td>$ million</td><td>$ million</td></tr>"
            "<tr><td></td><td>2022</td><td>2021</td></tr>"
            f"<tr><td>Interest expense related to leases</td><td>{rente}</td><td>{eerder}</td></tr>{extra}</table>")


def aflossing(*verslagen, betaalde_rente=400, eigen_post=False, boekjaar=2021):
    """De aflossing over het boekjaar in miljoenen, of None. Per verslag (boekjaar, zin, tabel); de kasopgave ligt vast."""
    sleutel = f"{boekjaar}-01-01", f"{boekjaar}-12-31", "USD"
    kas = dict(zip(("start", "datum", "valuta"), sleutel), basis="Hele groep", verwerkt=[], uitleg={}, herkomst={},
               bedragen={"operationeel": str(900 * MILJOEN), "rente": str(400 * MILJOEN)}, ontbreekt={"leases": "Geen post"})
    posten = {OPERATIONEEL: {900 * MILJOEN}, RENTE: {betaalde_rente * MILJOEN}}
    staten = {"kas": ({}, {FINANCIERING: {AFLOSSING: -1, RENTE: -1}})}
    opties, teksten = {}, {b: {} for b in leasebetalingen.TOELICHTINGEN}
    for jaar, betaling, rente in verslagen:
        pub = Publicatie(f"{jaar}-12-31", f"{jaar + 1}-03-01", str(jaar), f"{jaar + 1}-03-01")
        opties[pub, sleutel] = posten, staten, {}
        for begrip, html in ((BETALING, betaling), (RENTELAST, rente)):
            if html:
                teksten[begrip][pub] = [("f", "en", html)]
    ankers = {pub: {(RENTE, "eigen:Leaserente")} for pub, _ in opties}
    posten |= {"eigen:Leaserente": {150 * MILJOEN}} if eigen_post else {}
    leasebetalingen.vul_aan([{"jaar": boekjaar, "kas": kas}], {boekjaar: opties}, teksten, ankers)
    assert ("leases" in kas["bedragen"]) == ("leases" in kas.get("markeringen", {})) == ("leases" not in kas["ontbreekt"])
    return "leases" in kas["bedragen"] and int(kas["bedragen"]["leases"]) / MILJOEN or None


def test_leaserente_telt_een_keer_en_alleen_met_bewijs_uit_een_verslag():
    goed = 2022, zin("620", "670"), tabel("170", "190")
    # Het vergelijkende cijfer telt, ook als een later verslag met dezelfde kasopgave de toelichting niet meer heeft.
    assert aflossing(goed, (2023, None, None)) == 670 - 190
    regels = "Repayment and interest paid in the Consolidated Statement of Cash Flows"
    assert aflossing((2022, zin("620", "670", regels), goed[2])) == 670 - 190
    # Onbewezen inhoud of plaats, rente uit een ander verslag, een andere kasopgave of tegenspraak: open.
    for verslagen, rente in (
            ([(2022, zin("620", "670", "the Consolidated Statement of Cash Flows"), goed[2])], 400),
            ([(2022, zin("620", "670", inhoud="repayment of principal and short-term leases"), goed[2])], 400),
            ([(2022, goed[1], None), (2023, None, goed[2])], 400),
            ([goed], 390),
            ([goed, (2023, zin("620", "680"), None)], 400),
            ([(2022, goed[1] + zin("620", "680"), goed[2])], 400)):
        assert aflossing(*verslagen, betaalde_rente=rente) is None


def test_afzonderlijk_betaalde_leaserente_houdt_de_schatting_tegen():
    goed = 2022, zin("620", "670"), tabel("170", "190")
    betaald = "<tr><td>Interest paid on lease liabilities</td><td>{0}140</td><td>{0}150</td></tr>"
    los = "<div>Interest paid on lease liabilities was $140 million (2021: $150 million).</div>"
    # Een vergelijkend jaar tussen haakjes dateert alleen zijn eigen bedrag; het hoofdbedrag hoort bij het verslagjaar.
    for jaar, geschat in ((2022, 620 - 170), (2021, 670 - 190)):
        assert aflossing(goed, boekjaar=jaar) == geschat
        # De vermelding telt ook als de bedraglezer de cellen niet kan lezen, zelfs in een tabel zonder leesbaar bedrag.
        for verslag in (*((*goed[:2], tabel("170", "190", betaald.format(teken))) for teken in ("", "$")),
                        (2022, goed[1] + f"<table>{betaald.format('$')}</table>", goed[2]), (2022, goed[1] + los, goed[2])):
            assert aflossing(verslag, boekjaar=jaar) is None
    assert aflossing(goed, (2023, los, None)) is None
    assert aflossing(goed, eigen_post=True) is None
