"""Leesfouten in tabellen van een tekstblok die zonder toets onopgemerkt een verkeerd bedrag geven."""
from aimm.normalisatie.ondernemingen import afschrijvingen
from aimm.normalisatie.xbrl import Publicatie

IFRS = "ifrs-full:"
TOTAAL = IFRS + "DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss"
LAST = IFRS + "DisclosureOfDepreciationAndAmortisationExpenseExplanatory"
LEASES = IFRS + "DisclosureOfLeasesExplanatory"
MILJOEN = 10 ** 6


def tabel(*rijen):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{cel}</td>" for cel in rij) + "</tr>" for rij in rijen) + "</table>"


def vervanging(jaar, posten, blokken, taal="en", bekend=None):
    """De vergelijkbare afschrijvingen in miljoenen, of None. `bekend` ontvangt de bedragen die niet meetellen."""
    pub = Publicatie("2025-12-31", "2026-03-01", "verslag", "2026-03-01")
    sleutel = f"{jaar}-01-01", f"{jaar}-12-31", "EUR"
    kas = dict(zip(("start", "datum", "valuta"), sleutel), basis="Hele groep", bedragen={"investeringen": "9"},
               aankoop_bevestigd=["verslag"], ontbreekt={}, uitleg={}, herkomst={})
    teksten = {b: {pub: [("f", taal, blokken[b])]} if b in blokken else {} for b in afschrijvingen.TOELICHTINGEN}
    feiten = {tag: {bedrag * MILJOEN} for tag, bedrag in posten.items()}
    afschrijvingen.vergelijkbaar([{"jaar": jaar, "kas": kas}], {jaar: {(pub, sleutel): (feiten, {}, {})}}, teksten)
    if bekend is not None:
        bekend += [int(extra["waarde"]) / MILJOEN for _, teken, extra in kas["herkomst"]["vervanging"]["bekend"] if not teken]
    bedrag = kas["bedragen"].get("vervanging")
    return bedrag and float(bedrag) / MILJOEN


NOOT = "<div>[A] Includes impairment losses (€5 million).</div>"


def leases(*rijen, noot=""):
    return "Right-of-use assets are included in property, plant and equipment for the following amounts:" + tabel(*rijen) + noot


def test_elke_kop_voetnoot_en_onderdeelregel_is_verklaard():
    def lasten(*onderdelen, erna="Interest expense"):
        return tabel(("€ million", "2025", "2024"),
                     ("Depreciation, depletion and amortisation charge, of which:", "100", "120"),
                     *(onderdelen or (verlies, terug)), (erna, "7", "8"))

    def uitkomst(jaar, last=None, lease=None):
        return vervanging(jaar, {TOTAAL: {2025: 100, 2024: 120}[jaar]},
                          {LAST: last or lasten(), LEASES: lease or leases(kop, rij)})

    verlies, terug = ("Impairment losses", "10", "20"), ("Impairment reversals", "(1)", "(4)")
    kop, rij = ("€ million", "2025", "2024"), ("Depreciation of right-of-use assets", "30", "25")
    assert (uitkomst(2025), uitkomst(2024)) == (91 - 30, 104 - 25)
    # Een subtotaal telt niet nog eens mee, waar het ook staat. Een regel die niet aansluit, laat het bedrag open.
    netto = "Net impairment losses", "9", "16"
    assert [uitkomst(2025, lasten(*r)) for r in (
        (verlies, ("Reversals", "(1)", "(4)")), (verlies, terug, netto), (netto, verlies, terug))] == [61, 61, 61]
    assert [uitkomst(2025, lasten(*r)) for r in (
        (verlies, ("Write-backs", "(1)", "(4)")), (verlies, terug, ("Net impairment losses", "8", "16")),
        (verlies, ("Impairment of goodwill", "4", "4")), (("Impairment losses", "10 [A]", "20"), terug)
    )] == [None] * 4
    assert uitkomst(2025, lasten(verlies, terug, erna="Other")) is None
    # Wat bij een afgewezen uitsplitsing is gelezen, blijft zichtbaar als bedrag dat niet meetelt.
    bekend, gemerkt = [], lasten(("Impairment losses", "10 [A]", "20"), terug)
    vervanging(2025, {TOTAAL: 100}, {LAST: gemerkt, LEASES: leases(kop, rij)}, bekend=bekend)
    assert bekend == [100, 10, 1, 30]

    # Een kop die een deel van de groep noemt, valt niet weg; alleen de sluitende kolom Total geldt voor de groep.
    delen = "", "Buildings", "Vehicles", "Total"
    assert uitkomst(2025, lease=leases(("€ million", "2025", "", ""), delen, (rij[0], "30", "25", "55"))) == 91 - 55
    for lease in (leases(("", "Buildings", ""), kop, rij), leases(("", "", "Buildings"), kop, rij),
                  leases(("Buildings", "2025", "2024"), ("€ million", "", ""), rij),
                  leases(kop, ("", "Depreciation including impairment losses", ""), rij),
                  leases(kop, ("Buildings", "", ""), rij), "<p>Buildings</p>" + tabel(kop, rij)):
        assert uitkomst(2025, lease=lease) is None

    # Een voetnoot telt alleen in het jaar waar het merk bij staat; elk ander merk laat het bedrag open.
    for bij_jaar in (leases(("€ million", "2025<sup>A</sup>", "2024"), rij, noot=NOOT),
                     leases(("€ million", "2025", "[A]", "2024"), (rij[0], "30", "", "25"), noot=NOOT)):
        assert (uitkomst(2025, lease=bij_jaar), uitkomst(2024, lease=bij_jaar)) == (91 - 25, 104 - 25)
    een_jaar = leases(("€ million", "2025"), (rij[0] + "<sup>A</sup>", "30"), noot=NOOT)
    assert uitkomst(2025, lease=een_jaar) == 91 - 25
    for lease in (leases(kop, (rij[0] + "<sup>A</sup>", "30", "25"), noot=NOOT),
                  leases(("€ million<sup>A</sup>", "2025", "2024"), rij, noot=NOOT),
                  leases(("€ million", "2025<sup>(1)</sup>", "2024"), rij)):
        assert uitkomst(2025, lease=lease) is None
    # Hetzelfde merk op twee plaatsen bewijst niet bij welk jaar de ene correctie hoort.
    for lease in (leases(kop, (rij[0], "30 [A]", "25 [A]"), noot=NOOT),
                  leases(("€ million", "2025 [A]", "2024 [A]"), rij, noot=NOOT)):
        assert (uitkomst(2025, lease=lease), uitkomst(2024, lease=lease)) == (None, None)


def test_directe_post_en_mutatiestaat():
    direct, lease = IFRS + "DepreciationAndAmortisationExpense", IFRS + "DepreciationRightofuseAssets"
    assert vervanging(2024, {direct: 90, lease: 25}, {}) == 65
    # Gelijk aan het totaal met waardeverminderingen: dan bewijst het begrip niet dat die erbuiten vallen.
    assert vervanging(2024, {direct: 90, TOTAAL: 90, lease: 25}, {}) is None

    # Nagebouwd met de totalen van Air Liquide 2024; de overige bedragen zijn bedacht.
    kop = ("En millions d’euros", "Au 1er janvier 2024", "Amortissements de la période", "Pertes de valeur",
           "Cessions", "Au 31 décembre 2024")

    def staten(totaal="(2 310,9)", recht="Droits d’utilisation"):
        materieel = tabel(kop, ("Constructions", "(1 000,0)", "(2 071,2)", "(10,0)", "50,0", "(3 031,2)"),
                          (recht, "(500,0)", "(239,7)", "-", "20,0", "(719,7)"),
                          ("Total immobilisations corporelles", "(1 500,0)", totaal, "(10,0)", "70,0", "(3 750,9)"))
        immaterieel = tabel(kop, ("Logiciels", "(100,0)", "(150,1)", "-", "5,0", "(245,1)"),
                            ("Autres", "(50,0)", "(53,0)", "-", "-", "(103,0)"),
                            ("Total immobilisations incorporelles", "(150,0)", "(203,1)", "-", "5,0", "(348,1)"))
        return {IFRS + "DisclosureOfPropertyPlantAndEquipmentExplanatory": materieel,
                IFRS + "DisclosureOfIntangibleAssetsExplanatory": immaterieel}

    def frans(posten=(), **anders):
        return vervanging(2024, dict(posten), staten(**anders), "fr")

    assert (frans(), frans({direct: 2514, lease: 240})) == (2274.3, 2274)
    # Een staat die een directe post tegenspreekt, vervangt haar nooit.
    assert [frans({direct: 2480, lease: 240}), frans({direct: 2514, lease: 220})] == [None] * 2
    assert [frans(totaal="(2 310,0)"), frans(recht="Autres immobilisations")] == [None] * 2
