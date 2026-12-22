"""Twee leesfouten in tabellen van een tekstblok die zonder toets onopgemerkt blijven."""
from aimm.normalisatie.ondernemingen import afschrijvingen
from aimm.normalisatie.xbrl import Publicatie

TOTAAL = ("ifrs-full:AdjustmentsForDepreciationAndAmortisationExpense"
          "AndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss")


def tabel(*rijen):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{cel}</td>" for cel in rij) + "</tr>" for rij in rijen) + "</table>"


def kasjaar(jaar, totaal, lasten, leases):
    pub = Publicatie("2025-12-31", "2026-03-01", "verslag", "2026-03-01")
    sleutel = f"{jaar}-01-01", f"{jaar}-12-31", "USD"
    kas = dict(zip(("start", "datum", "valuta"), sleutel), basis="Hele groep", bedragen={"investeringen": "9"},
               aankoop_bevestigd=["verslag"], ontbreekt={}, uitleg={}, herkomst={})
    blokken = {b: {} for b in afschrijvingen.TOELICHTINGEN}
    blokken["ifrs-full:DisclosureOfDepreciationAndAmortisationExpenseExplanatory"] = {pub: [("a", lasten)]}
    blokken["ifrs-full:DisclosureOfLeasesExplanatory"] = {pub: [("b", leases)]}
    afschrijvingen.vergelijkbaar([{"jaar": jaar, "kas": kas}], {jaar: {(pub, sleutel): ({TOTAAL: {totaal}}, {}, {})}},
                                 blokken)
    return kas["bedragen"].get("vervanging")


def test_jaar_en_bijzondere_verliezen_in_een_tekstblok():
    lasten = tabel(
        ("", "2025", "2025", "2025", "2024", "2024", "2024"),
        ("$ million", "Oil", "Gas", "Total", "Oil", "Gas", "Total"),
        ("Depreciation, depletion and amortisation charge, of which:", "60", "40", "100", "70", "50", "120"),
        ("Impairment losses", "8", "2", "10", "5", "15", "20"),
        ("Impairment reversals", "(1)", "—", "(1)", "—", "(4)", "(4)"))
    leases = "The right-of-use assets are as follows:" + tabel(
        ("$ million", "2025", "2024"),
        ("Depreciation of right-of-use assets{}", "30", "25"))
    noot = "<div>[A] Includes impairment losses ($5 million).</div>"
    met_noot = leases.format("<sup>A</sup>") + noot
    miljoen = 10 ** 6
    # Elk jaar zijn eigen totaalkolom, zonder verliezen en met de terugneming en de voetnoot verwerkt.
    assert kasjaar(2025, 100 * miljoen, lasten, leases.format("")) == str((100 - 10 + 1 - 30) * miljoen)
    assert kasjaar(2024, 120 * miljoen, lasten, leases.format("")) == str((120 - 20 + 4 - 25) * miljoen)
    # Een voetnoot zonder leesbare tekst, of een totaal dat niet aansluit, laat het bedrag open.
    assert kasjaar(2025, 100 * miljoen, lasten, leases.format("<sup>A</sup>")) is None
    assert kasjaar(2025, 101 * miljoen, lasten, leases.format("")) is None
    assert kasjaar(2025, 100 * miljoen, lasten, met_noot) == str((91 - 25) * miljoen)
