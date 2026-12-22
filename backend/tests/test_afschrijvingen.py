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


def vervanging(jaar, posten, blokken, taal="en"):
    """De vergelijkbare afschrijvingen in miljoenen, of None."""
    pub = Publicatie("2025-12-31", "2026-03-01", "verslag", "2026-03-01")
    sleutel = f"{jaar}-01-01", f"{jaar}-12-31", "EUR"
    kas = dict(zip(("start", "datum", "valuta"), sleutel), basis="Hele groep", bedragen={"investeringen": "9"},
               aankoop_bevestigd=["verslag"], ontbreekt={}, uitleg={}, herkomst={})
    teksten = {b: {pub: [("f", taal, blokken[b])]} if b in blokken else {} for b in afschrijvingen.TOELICHTINGEN}
    feiten = {tag: {bedrag * MILJOEN} for tag, bedrag in posten.items()}
    afschrijvingen.vergelijkbaar([{"jaar": jaar, "kas": kas}], {jaar: {(pub, sleutel): (feiten, {}, {})}}, teksten)
    bedrag = kas["bedragen"].get("vervanging")
    return bedrag and float(bedrag) / MILJOEN


def test_onderdelen_jaar_en_voetnoot():
    def lasten(terug="Impairment reversals", erna="Interest expense"):
        return tabel(("€ million", "2025", "2024"),
                     ("Depreciation, depletion and amortisation charge, of which:", "100", "120"),
                     ("Impairment losses", "10", "20"), (terug, "(1)", "(4)"), (erna, "7", "8"))

    def leases(merk="", noot=""):
        return "The right-of-use assets are as follows:" + tabel(
            ("€ million", "2025", "2024"), (f"Depreciation of right-of-use assets{merk}", "30", "25")) + noot

    def uitkomst(jaar, last=lasten(), lease=leases()):
        return vervanging(jaar, {TOTAAL: {2025: 100, 2024: 120}[jaar]}, {LAST: last, LEASES: lease})

    assert (uitkomst(2025), uitkomst(2024)) == (100 - 10 + 1 - 30, 120 - 20 + 4 - 25)
    # Een verkorte terugneming telt mee; een regel die een onderdeel kan zijn, laat het bedrag open.
    assert uitkomst(2024, lasten("Reversals")) == 79
    assert uitkomst(2024, lasten("Write-backs")) is None
    assert uitkomst(2024, lasten(erna="Other")) is None
    # Een voetnoot bij een regel met twee jaren bewijst niet bij welk jaar zij hoort.
    noot = "<div>[A] Includes impairment losses (€5 million).</div>"
    assert [uitkomst(j, lease=leases("<sup>A</sup>", noot)) for j in (2025, 2024)] == [None, None]
    een_jaar = "The right-of-use assets are as follows:" + tabel(
        ("€ million", "2025"), ("Depreciation of right-of-use assets<sup>A</sup>", "30")) + noot
    assert uitkomst(2025, lease=een_jaar) == 91 - 25
    # Het jaar staat alleen boven de eerste kolom; het groepstotaal is de som van alle kolommen.
    kolommen = "The right-of-use assets are as follows:" + tabel(
        ("€ million", "2025", "", ""), ("", "Buildings", "Vehicles", "{}"),
        ("Depreciation of right-of-use assets", "30", "25", "55"))
    assert uitkomst(2025, lease=kolommen.format("Total")) == 91 - 55
    assert uitkomst(2025, lease=kolommen.format("Other")) is None


def test_directe_post_en_franse_mutatiestaat():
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

    assert vervanging(2024, {}, staten(), "fr") == 2274.3
    # Een directe post na verrekening van subsidies wijkt voor de bruto last op dezelfde activa.
    assert vervanging(2024, {direct: 2480, lease: 239}, staten(), "fr") == 2274.3
    assert vervanging(2024, {}, staten("(2 310,0)"), "fr") is None
    assert vervanging(2024, {}, staten(recht="Autres immobilisations"), "fr") is None
    assert vervanging(2023, {}, staten(), "fr") is None
