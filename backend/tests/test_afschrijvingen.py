"""Leesfouten in tabellen van een tekstblok die zonder toets onopgemerkt een verkeerd bedrag geven."""
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from aimm.normalisatie import herkomst
from aimm.normalisatie.ondernemingen import afschrijvingen
from aimm.normalisatie.xbrl import Publicatie, Vindplaats

IFRS = "ifrs-full:"
TOTAAL = IFRS + "DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss"
LAST = IFRS + "DisclosureOfDepreciationAndAmortisationExpenseExplanatory"
LEASES = IFRS + "DisclosureOfLeasesExplanatory"
MILJOEN = 10 ** 6


def tabel(*rijen):
    return "<table>" + "".join(
        "<tr>" + "".join(f"<td>{cel}</td>" for cel in rij) + "</tr>" for rij in rijen) + "</table>"


def kasopgave(jaar, publicaties, taal="en"):
    """De kasopgave na het vullen. `publicaties`: referentie -> (publicatiedatum, posten in miljoenen, tekstblokken),
    waarbij een post ook (miljoenen, XBRL-decimals) kan zijn; zonder decimals is zij exact. Een lijst noemt herhalingen van hetzelfde feit."""
    sleutel = f"{jaar}-01-01", f"{jaar}-12-31", "EUR"
    kas = dict(zip(("start", "datum", "valuta"), sleutel), basis="Hele groep", bedragen={"investeringen": "9"},
               aankoop_bevestigd=list(publicaties), ontbreekt={}, uitleg={}, herkomst={})
    teksten, opties, herhalingen = {b: {} for b in afschrijvingen.TOELICHTINGEN}, {}, {}
    for referentie, (datum, posten, blokken) in publicaties.items():
        pub = Publicatie("2025-12-31", datum or "2026-03-01", referentie, datum)
        herhalingen[pub] = feiten = []
        for tag, post in posten.items():
            for bedrag, decimalen in [p if isinstance(p, tuple) else (p, None) for p in (post if isinstance(post, list) else [post])]:
                marge = Decimal(0) if decimalen is None else Decimal("0.5").scaleb(-decimalen)
                feiten.append(SimpleNamespace(begrip=tag, periode=(sleutel[0], date.fromisoformat(sleutel[1])), valuta="EUR",
                                              waarde=str(Decimal(str(bedrag)) * MILJOEN), marge=marge))
        opties[pub, sleutel] = ({tag: {Decimal(f.waarde) for f in feiten if f.begrip == tag} for tag in posten}, {},
                                {tag: (None, min(f.marge for f in feiten if f.begrip == tag)) for tag in posten})
        for blok, html in blokken.items():
            teksten[blok][pub] = [("f", taal, html)]
    afschrijvingen.vergelijkbaar([{"jaar": jaar, "kas": kas}], {jaar: opties}, teksten, herhalingen)
    return kas


def vervanging(jaar, posten, blokken, taal="en", bekend=None):
    """De vergelijkbare afschrijvingen in miljoenen, of None. `bekend` ontvangt de bedragen die niet meetellen."""
    kas = kasopgave(jaar, {"verslag": ("2026-03-01", posten, blokken)}, taal)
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
    # Een afgerond totaal vlak naast een nauwkeuriger directe post wekt die twijfel niet.
    assert vervanging(2024, {direct: (89.8, -5), TOTAAL: (90, -6), lease: 25}, {}) == 64.8

    # Nagebouwd met de totalen van Air Liquide 2024; de overige bedragen zijn bedacht.
    kop = ("En millions d’euros", "Au 1er janvier 2024", "Amortissements de la période", "Pertes de valeur",
           "Cessions", "Au 31 décembre 2024")

    def staten(totaal="(2 310,9)", recht="Droits d’utilisation", lasten=("(2 071,2)", "(239,7)"),
               begin=("(1 000,0)", "(1 500,0)")):
        materieel = tabel(kop, ("Constructions", begin[0], lasten[0], "(10,0)", "50,0", "(3 031,2)"),
                          (recht, "(500,0)", lasten[1], "-", "20,0", "(719,7)"),
                          ("Total immobilisations corporelles", begin[1], totaal, "(10,0)", "70,0", "(3 750,9)"))
        immaterieel = tabel(kop, ("Logiciels", "(100,0)", "(150,1)", "-", "5,0", "(245,1)"),
                            ("Autres", "(50,0)", "(53,0)", "-", "-", "(103,0)"),
                            ("Total immobilisations incorporelles", "(150,0)", "(203,1)", "-", "5,0", "(348,1)"))
        return {IFRS + "DisclosureOfPropertyPlantAndEquipmentExplanatory": materieel,
                IFRS + "DisclosureOfIntangibleAssetsExplanatory": immaterieel}

    def frans(posten=(), **anders):
        return vervanging(2024, dict(posten), staten(**anders), "fr")

    # Een staat die een directe post tegenspreekt, vervangt haar nooit. De opgegeven nauwkeurigheid van het feit en de
    # gedrukte eenheid van de gebruikte regels bepalen wat afronding is; de eindnullen doen dat niet, ook niet bij nul.
    assert (frans(), frans({direct: (2514, -6), lease: (240, -6)})) == (2274.3, 2274)
    assert [frans({direct: 2514, lease: 240}), frans({direct: (2514, -6), lease: 240}),
            frans({direct: (2480, -6), lease: (240, -6)}), frans({direct: (2514, -6), lease: (220, -6)})] == [None] * 4
    assert [frans({direct: (2514.4, d), lease: (240, -6)}) for d in (-6, -5)] == [2274.4, None]
    # Herhalingen van één feit tellen elk met hun eigen nauwkeurigheid.
    assert [frans({direct: (2514, -6), lease: [(240, -6), (ander, d)]}) for ander, d in ((239.7, -5), (220, -6))] == [2274.3, None]
    # Twee staten die elkaar tegenspreken, schakelen de tegenproef met een directe post niet uit.
    tweede = {"totaal": "(2 340,9)", "lasten": ("(2 101,2)", "(239,7)"), "begin": ("(970,0)", "(1 470,0)")}
    assert frans(**tweede) == 2304.3
    dubbel = {blok: html + staten(**tweede)[blok] for blok, html in staten().items()}
    assert vervanging(2024, {direct: 2000, lease: 100}, dubbel, "fr") is None
    klein = {"lasten": ("(2 310,5)", "(0,4)")}
    assert [frans({direct: 2514, lease: nul}, **klein) for nul in ((0, -6), 0)] == [2514, None]
    assert [frans(totaal="(2 310,0)"), frans(recht="Autres immobilisations")] == [None] * 2


def test_alleen_een_aantoonbaar_latere_volledige_publicatie_heft_een_tegenspraak_op():
    kop, rij = ("€ million", "2025"), ("Depreciation of right-of-use assets", "30")
    direct, lease = IFRS + "DepreciationAndAmortisationExpense", IFRS + "DepreciationRightofuseAssets"
    goed = {direct: 100, lease: 30}, {}
    # De nieuwste publicatie noemt twee jaarlasten op gebruiksrechten; de andere is volledig en sluit.
    twee = leases(kop, rij) + leases(kop, (rij[0], "40"))
    strijdig = {direct: 100}, {LEASES: twee}

    def uitkomst(dag_goed, dag_strijdig, strijdig=strijdig):
        kas = kasopgave(2025, {"goed": (dag_goed, *goed), "strijdig": (dag_strijdig, *strijdig)})
        assert kas["bedragen"]["investeringen"] == "9"
        return kas["bedragen"].get("vervanging"), kas["ontbreekt"].get("vervanging", "")

    vroeg, laat = "2026-03-01", "2026-04-01"
    assert uitkomst(laat, vroeg) == ("70000000", "")
    for dagen in ((vroeg, laat), (vroeg, vroeg), (None, laat), (laat, None)):
        bedrag, reden = uitkomst(*dagen)
        assert bedrag is None and "verschillende jaarlasten" in reden
    # Een onbruikbare regel ernaast wist de tegenspraak niet. Ook een ander totaal dan het XBRL-totaal is er een, tenzij
    # de afronding van de gebruikte cel het verklaart; hoe een ander jaar is gedrukt, telt niet.
    kort = [leases(kop, ("Depreciation charge", last)) for last in ("30", "40")]
    for bruikbaar in (twee, "".join(kort)):
        assert uitkomst(vroeg, laat, ({direct: 100}, {LEASES: bruikbaar + leases(kop, (rij[0], "35 [A]"))}))[0] is None

    def totaal(*gedrukt, xbrl=100.2):
        last = "".join(tabel(
            ("€ million", "2025", "2024"), ("Depreciation and amortisation charge, of which:", bedrag, "80.0"),
            ("Impairment losses", "10", "5"), ("Interest expense", "7", "8")) for bedrag in gedrukt)
        return uitkomst(vroeg, laat, ({TOTAAL: xbrl, lease: 30}, {LAST: last}))[0]
    assert totaal("100") == "60000000"
    # Een bron die wel aansluit, verbergt een ander groepstotaal niet.
    assert [totaal("120"), totaal("100", "120"), totaal("100", xbrl=[100, 120])] == [None] * 3


def test_de_herkomst_toont_het_herhaalde_feit_dat_telt():
    plek = "2025-01-01", "2025-12-31", "EUR", IFRS + "DepreciationRightofuseAssets"
    bron = herkomst.esef("ondernemingen", {"verslag": Vindplaats(
        None, None, {}, {plek: ("grof", "240000000")}, {plek: [("fijn", "239700000.0")]})})
    assert [bron.feit("verslag", *plek, bedrag=b)[:2] for b in ("239700000.0", "240000000", None)] == [
        ("fijn", "239700000.0"), ("grof", "240000000"), ("grof", "240000000")]
