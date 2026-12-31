import json
from datetime import UTC, date, datetime
from decimal import Decimal
from io import BytesIO
from multiprocessing import get_context
from time import sleep
from zipfile import ZipFile

import pytest

from aimm import bronlevering, normalisatie
from aimm.brondata import Bronbestand, Levering
from aimm.normalisatie import verslagvaluta
from aimm.normalisatie.banken import _esef_jaar
from aimm.normalisatie.lezers.esef import Feit
from aimm.normalisatie.ondernemingen import bedrijfsresultaat
from aimm.normalisatie.publicaties import laatste
from aimm.normalisatie.xbrl import Onbeslist, Publicatie, onbereikbaar
from aimm.normalisatie.xbrl import esef as lees_esef
from aimm.ophalen import esef
from aimm.ophalen.web import Antwoord
from aimm.opslag import Broncache, Bronfout


def test_registratie_voor_afsluiting_volgend_boekjaar_bewijst_volgorde():
    oud = Publicatie("2023-12-31", "2024-03-05T12:16:22", "oud", None, True)
    nieuw = Publicatie("2024-12-29", "2025-02-26", "nieuw", "2025-02-26")
    assert laatste([nieuw, oud]) == [nieuw]
    assert len(laatste([oud._replace(bekend_op="2024-12-29"), nieuw])) == 2
    # Een verslag over een later jaar kan niet vóór het einde van dat jaar zijn verschenen, ook niet zonder publicatiedatum.
    for ongedateerd in (nieuw._replace(ook_ongedateerd=True), nieuw._replace(gepubliceerd=None)):
        assert laatste([oud, ongedateerd]) == [ongedateerd]
        assert len(laatste([oud._replace(bekend_op="2024-12-29"), ongedateerd])) == 2


def test_samenstelling_van_de_gerapporteerde_banktotalen():
    publicatie = Publicatie("2025-12-31", "2026-03-11", "verslag", "2026-03-11")
    inkomsten = "ifrs-full:RevenueAndOperatingIncome"
    kosten = "ifrs-full:OperatingExpense"
    verlies = "ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9"
    posten = {inkomsten: {100}, kosten: {60}}
    lasten = {kosten: 1, verlies: 1}
    staat = {
        "ifrs-full:ProfitLossBeforeTax": {inkomsten: 1, "bank_Expenses": -1},
        "bank_Expenses": lasten,
        inkomsten: {"ifrs-full:InterestRevenueExpense": 1, "ifrs-full:FeeAndCommissionIncomeExpense": 1},
        kosten: {"ifrs-full:EmployeeBenefitsExpense": 1, "bank_Depreciation": 1},
    }

    # De verankering, niet de naam, toont de afschrijving en de kredietlast.
    ankers = {("ifrs-full:DepreciationAndAmortisationExpense", "bank_Depreciation")}

    def bedragen():
        jaar = _esef_jaar(2025, publicatie, ("2025-01-01", "2025-12-31", "EUR"), posten, [staat], ankers)
        return jaar["inkomsten"], jaar["kosten"]

    oud = "ifrs-full:ImpairmentLossOnFinancialAssets"
    lasten[oud] = lasten.pop(verlies)
    assert bedragen() == ("100", "60")
    lasten[verlies] = lasten.pop(oud)
    assert bedragen() == ("100", "60")
    resultaat = staat["ifrs-full:ProfitLossBeforeTax"]
    resultaat["ifrs-full:TradingIncomeExpense"] = 1
    assert bedragen() == (None, "60")
    del resultaat["ifrs-full:TradingIncomeExpense"]

    # Een waarderesultaat onder de kosten laat een totaal met overige baten volledig, een eigen handelsbaat niet.
    vorm = dict(resultaat)
    resultaat.clear()
    resultaat.update({"bank_VoorKrediet": 1, "bank_Waardering": 1, verlies: -1})
    staat["bank_VoorKrediet"] = {inkomsten: 1, kosten: -1}
    waardering = ("ifrs-full:GainsLossesOnFinancialAssetsAtFairValueThroughProfitOrLossMandatorilyMeasuredAtFairValue",
                  "bank_Waardering")
    ankers.add(waardering)
    assert bedragen() == (None, "60")
    staat[inkomsten]["ifrs-full:OtherIncome"] = 1
    assert bedragen() == ("100", "60")
    ankers.add(("ifrs-full:TradingIncomeExpense", "bank_Waardering"))
    assert bedragen() == (None, "60")
    ankers -= {waardering, ("ifrs-full:TradingIncomeExpense", "bank_Waardering")}
    del staat[inkomsten]["ifrs-full:OtherIncome"], staat["bank_VoorKrediet"]
    resultaat.clear()
    resultaat.update(vorm)

    # Bedrijfskosten die de baten al salderen, maken inkomsten en kosten onvolledig.
    staat[inkomsten]["bank_Last"] = -1
    ankers.add((kosten, "bank_Last"))
    assert bedragen() == (None, None)
    del staat[inkomsten]["bank_Last"]

    staat[kosten]["ifrs-full:FinanceCosts"] = 1
    assert bedragen() == ("100", None)
    del staat[kosten]["ifrs-full:FinanceCosts"]

    staat[kosten]["bank_AdditionToLoanLossProvision"] = 1
    ankers.add((verlies, "bank_AdditionToLoanLossProvision"))
    assert bedragen() == ("100", None)
    del staat[kosten]["bank_AdditionToLoanLossProvision"]

    staat[kosten][verlies] = lasten.pop(verlies)
    assert bedragen() == ("100", None)


def test_afleiding_vereist_samenstelling_in_dezelfde_rekenstaat():
    publicatie = Publicatie("2025-12-31", "2026-03-11", "verslag", "2026-03-11")
    omzet = "ifrs-full:Revenue"
    lasten = "ifrs-full:OperatingExpense"
    personeel = "ifrs-full:EmployeeBenefitsExpense"
    krediet = "bank:AdditionToLoanLossProvision"
    overig = "bank:OtherOperatingExpenses"
    verlies = "ifrs-full:ImpairmentLossImpairmentGainAndReversalOfImpairmentLossDeterminedInAccordanceWithIFRS9"
    resultaat = "ifrs-full:ProfitLossBeforeTax"
    baten = {"ifrs-full:InterestRevenueExpense": 1, "ifrs-full:FeeAndCommissionIncome": 1,
             "ifrs-full:FeeAndCommissionExpense": -1}

    def jaar(posten, staat, ankers):
        waarden = {k: {v} for k, v in posten.items()}
        return _esef_jaar(2025, publicatie, ("2025-01-01", "2025-12-31", "EUR"), waarden, [staat], ankers)

    posten = {omzet: 23035, lasten: 13887, krediet: 1304}
    staat = {resultaat: {omzet: 1, lasten: -1}, omzet: baten, lasten: {personeel: 1, overig: 1, krediet: 1}}
    ankers = {(lasten, overig), (lasten, krediet), (krediet, verlies)}
    rij = jaar(posten, staat, ankers)
    assert rij["kosten"] == "12583" and rij["bronposten"]["kosten"] == [lasten, krediet]
    assert jaar(posten, staat, ankers - {(krediet, verlies)})["kosten"] is None
    gemengd = ankers | {(krediet, "ifrs-full:RestructuringExpense")}
    rij = jaar(posten, staat, gemengd)
    assert rij["inkomsten"] == "23035" and rij["kosten"] is None and "bedrijfskosten" in rij["reden"]
    posten.update({personeel: 8000, overig: 4583})
    assert jaar(posten, staat, ankers)["kosten"] == "12583"
    posten[overig] = 4683
    assert jaar(posten, staat, ankers)["kosten"] is None
    posten[overig] = 4583
    del staat[lasten]
    rij = jaar(posten, staat, ankers)
    assert rij["inkomsten"] == "23035" and rij["kosten"] is None and "bedrijfskosten" in rij["reden"]

    bruto = "ifrs-full:GrossProfit"
    beheer = "ifrs-full:AdministrativeExpense"
    afschrijving = "ifrs-full:DepreciationAndAmortisationExpense"
    ander = "bank:OtherAdministrativeExpenses"
    posten = {bruto: 58670, beheer: 21533, afschrijving: 3178}
    staat = {resultaat: {bruto: 1, beheer: -1, afschrijving: -1, verlies: -1},
             bruto: baten, beheer: {personeel: 1, ander: 1}}
    rij = jaar(posten, staat, {(beheer, ander)})
    assert (rij["inkomsten"], rij["kosten"]) == ("58670", "24711")
    # Onzekerheid over een resultaat naast de baten laat de afzonderlijk bewezen kosten staan.
    staat[resultaat]["bank:Resultaat"] = 1
    breed = {(beheer, ander), (resultaat, "bank:Resultaat")}
    rij = jaar(posten, staat, breed)
    assert (rij["inkomsten"], rij["kosten"]) == (None, "24711")
    baten["ifrs-full:OtherOperatingIncomeExpense"] = 1
    assert jaar(posten, staat, breed)["inkomsten"] == "58670"
    # Een post met eigen lasten naast de baten kan bedrijfskosten salderen.
    staat["bank:Resultaat"] = {"ifrs-full:OtherIncome": 1, "ifrs-full:OtherExpenseByNature": -1}
    rij = jaar(posten, staat, breed)
    assert (rij["inkomsten"], rij["kosten"]) == (None, None)
    del staat["bank:Resultaat"], staat[resultaat]["bank:Resultaat"], baten["ifrs-full:OtherOperatingIncomeExpense"]
    baten["bank:Last"] = -1
    rij = jaar(posten, staat, {(beheer, ander), (lasten, "bank:Last")})
    assert (rij["inkomsten"], rij["kosten"]) == (None, None)
    del baten["bank:Last"]
    baten["bank:Deterioro"] = -1
    rij = jaar(posten, staat, {(beheer, ander), ("bank:Deterioro", verlies)})
    assert rij["inkomsten"] is None and "inkomsten" in rij["reden"] and rij["kosten"] == "24711"
    del baten["bank:Deterioro"]
    posten.update({personeel: 13633, ander: 8000})
    assert jaar(posten, staat, {(beheer, ander)})["kosten"] is None
    del posten[ander]
    del staat[beheer]
    assert jaar(posten, staat, {(beheer, ander)})["kosten"] is None


@pytest.mark.parametrize("weg, gemist", [
    ((), []),
    (("NL25.zip",), []),                    # hetzelfde pakket komt via de Britse indiening binnen
    (("NL25.json", "GB25.zip"), []),        # feiten en pakket uit verschillende indieningen van hetzelfde pakket
    (("NL25.zip", "GB25.zip"), [("rapportpakket", 2025)]),
    (("NL24.json",), [("jaarverslag", 2024)]),
    (("NL15.json",), []),                   # buiten de getoonde tien boekjaren
])
def test_alleen_een_nodig_onbereikbaar_bestand_telt(weg, gemist, monkeypatch, tmp_path):
    nu = datetime(2026, 12, 22, tzinfo=UTC)
    register = json.dumps({"data": [{"attributes": {
        "period_end": f"20{naam[2:]}-12-31", "sha256": naam[2:], "date_added": f"20{naam[2:]}-12-31", "country": naam[:2],
        "json_url": f"/LEI/{naam}.json", "package_url": f"/LEI/{naam}.zip"}} for naam in ("NL25", "GB25", "NL24", "NL15")]}).encode()
    monkeypatch.setattr(esef, "jaarverslag", lambda pad: Antwoord(nu, None if pad.endswith(weg) else b"x", "HTTP 502"))
    bestanden = {"ESEF-register": Bronbestand(nu, register), **dict(esef.levering("LEI", register, {}, Broncache(tmp_path).verzoeksloten()))}
    assert [(b["soort"], b["boekjaar"]) for b in onbereikbaar(bestanden, pakketten=True)] == gemist


def pakket_zonder_rekenbestand():
    inhoud = BytesIO()
    with ZipFile(inhoud, "w") as pakket:
        pakket.writestr("a.xsd", '<schema xmlns:l="http://www.xbrl.org/2003/linkbase" xmlns:x="http://www.w3.org/1999/xlink"><l:linkbaseRef x:href="a_cal.xml"/></schema>')
        pakket.writestr("a_cal.xmm", "<linkbase/>")
    return inhoud.getvalue()


@pytest.mark.parametrize("pakket, oorzaak", [({}, "ontbreekt"), ({"/LEI/a.zip": b"PK half"}, "is onleesbaar"),
                                             ({"/LEI/a.zip": pakket_zonder_rekenbestand()}, "is onleesbaar")])
def test_zonder_bruikbaar_rapportpakket_blijft_een_bedrag_open_met_reden(pakket, oorzaak):
    """De omzet kan accijns bevatten; alleen de rekenrelaties uit het pakket kunnen dat tonen."""
    nu = datetime(2026, 12, 22, tzinfo=UTC)
    opgave = {"period_end": "2025-12-31", "date_added": "2026-03-01", "fxo_id": "a", "json_url": "/LEI/a.json", "package_url": "/LEI/a.zip"}
    feiten = json.dumps({"documentInfo": {"namespaces": {"ifrs-full": "https://xbrl.ifrs.org/taxonomy/2024-03-27/ifrs-full", "l": "http://standards.iso.org/iso/17442",
                                                         "iso4217": "http://www.xbrl.org/2003/iso4217"}},
                         "facts": {"f": {"value": "36375", "decimals": 0, "dimensions": {
                             "concept": "ifrs-full:Revenue", "entity": "l:LEI", "period": "2025-01-01T00:00:00/2026-01-01T00:00:00", "unit": "iso4217:EUR"}}}}).encode()
    bestanden = {naam: Bronbestand(nu, inhoud) for naam, inhoud in {
        "ESEF-register": json.dumps({"data": [{"attributes": opgave}]}).encode(), "/LEI/a.json": feiten, **pakket}.items()}
    onderbouwing = {}
    (publicatie, *periode, tag, waarde), = [f for _, uit in lees_esef(bestanden, "LEI", {}, onderbouwing, per_rol=True) for f in uit]
    staten, ankers, _ = onderbouwing[publicatie]
    rij = bedrijfsresultaat._jaar(2025, publicatie, {tag: {Decimal(waarde)}}, {tag: (Decimal(waarde), Decimal(0))}, staten, ankers)
    assert rij["omzet"] is None and "omzet" in rij["gemeld"]
    assert rij["zonder_pakket"]["omzet"] == f"Het rapportpakket bij het jaarverslag over 2025 {oorzaak}"


@pytest.mark.parametrize("eodhd, genoemd, in_2025", [
    ({"2024-12-31": 300, "2025-12-31": 330}, None, "KRW"),    # EODHD noemt de bedragen in KRW, ook als zijn label USD zegt
    ({"2024-12-31": 300, "2025-12-31": 330}, "USD", "USD"),   # het verslag zelf gaat voor, ook bij een ongewijzigd vergelijkingsjaar
    ({"2024-12-31": 300}, None, None)])                       # een ander boekjaar beslist niet over dit jaar
def test_parallelle_valuta_geeft_alleen_bedragen_in_de_bewezen_verslaggevingsvaluta(eodhd, genoemd, in_2025):
    nu = datetime(2026, 12, 31, tzinfo=UTC)
    omzet, kas = "ifrs-full:Revenue", "ifrs-full:CashFlowsFromUsedInOperatingActivities"

    def verslag(*bedragen, tekst=None):
        feiten = [(b, f"{jaar}-01-01T00:00:00/{jaar + 1}-01-01T00:00:00", {"unit": f"iso4217:{munt}"}, waarde + i)
                  for jaar, munt, waarde in bedragen for i, b in enumerate((omzet, kas))]
        # Deze post ontbreekt in KRW.
        feiten.append(("ifrs-full:GrossProfit", "2025-01-01T00:00:00/2026-01-01T00:00:00", {"unit": "iso4217:USD"}, 9))
        if tekst:
            feiten.append(("ifrs-full:DescriptionOfPresentationCurrency", "2025-01-01T00:00:00/2026-01-01T00:00:00", {"language": "en"}, tekst))
        return {"documentInfo": {"namespaces": {"ifrs-full": "https://xbrl.ifrs.org/taxonomy/2024-03-27/ifrs-full", "l": "http://standards.iso.org/iso/17442",
                                                "iso4217": "http://www.xbrl.org/2003/iso4217"}},
                "facts": {str(n): {"value": str(waarde), "dimensions": {"concept": b, "entity": "l:LEI", "period": periode, **rest}}
                          for n, (b, periode, rest, waarde) in enumerate(feiten)}}

    staten = {staat: {"yearly": {dag: {veld: str(waarde + i), "currency_symbol": "USD"} for dag, waarde in eodhd.items()}}
              for i, (staat, veld) in enumerate((("Income_Statement", "totalRevenue"), ("Cash_Flow", "totalCashFromOperatingActivities")))}
    bestanden = {naam: Bronbestand(nu, json.dumps(inhoud).encode()) for naam, inhoud in {
        "ESEF-register": {"data": [{"attributes": {"period_end": f"{jaar}-12-31", "date_added": f"{jaar + 1}-03-01", "fxo_id": str(jaar), "json_url": f"/LEI/{jaar}.json"}}
                                   for jaar in (2024, 2025)]},
        "/LEI/2024.json": verslag((2024, "KRW", 300), (2024, "USD", 22)),
        "/LEI/2025.json": verslag((2024, "USD", 20), (2024, "KRW", 300), (2025, "USD", 24), (2025, "KRW", 330), tekst=genoemd),
        "EODHD": {"Financials": staten}}.items()}
    feiten = [(eind[:4], valuta) for _, uit in lees_esef(bestanden, "LEI", {}) for _, _, eind, valuta, *_ in uit]
    assert {valuta for jaar, valuta in feiten if jaar == "2024"} == {"KRW"}
    over_2025 = [valuta for jaar, valuta in feiten if jaar == "2025"]
    if in_2025:
        assert set(over_2025) == {in_2025}
    else:
        assert len(over_2025) == 1 and isinstance(over_2025[0], Onbeslist)


def test_valutakeuze_geldt_per_pakket_en_alleen_op_een_aantoonbaar_verschil():
    namen = {"ifrs-full": "https://xbrl.ifrs.org/taxonomy/2024-03-27/ifrs-full", "iso4217": "http://www.xbrl.org/2003/iso4217"}
    posten = "Revenue", "CashFlowsFromUsedInOperatingActivities", "ProfitLossBeforeTax"

    def feiten(jaar, tekst=None, decimalen=None, **per_munt):
        def feit(begrip, waarde, **meer):
            return Feit("f", {"value": str(waarde), "decimals": decimalen, "dimensions": {
                "concept": f"ifrs-full:{begrip}", "entity": "l:LEI", "period": f"{jaar}-01-01T00:00:00/{jaar + 1}-01-01T00:00:00", **meer}}, namen)

        return [feit(b, w, unit=f"iso4217:{munt}") for munt, waarden in per_munt.items() for b, w in zip(posten, waarden) if w] + (
            [feit("DescriptionOfPresentationCurrency", tekst)] if tekst else [])

    def valuta(verslagen, eodhd):
        uit = verslagvaluta.keuzes(verslagen, lambda: eodhd)
        return {pub: [k.valuta for k in keuzes if k.eind == "2024-12-31"] for pub, keuzes in uit.items()}

    eind, bedragen = date(2024, 12, 31), dict(KRW=(300_000, 70_000), USD=(220_400, 51_400))
    # Een gecorrigeerd pakket over hetzelfde jaar houdt zijn eigen keuze.
    assert valuta({"eerst": (eind, feiten(2024, **bedragen)), "correctie": (eind, feiten(2024, "USD", **bedragen))},
                  {eind: {"omzet": Decimal(300_000), "operationeel": Decimal(70_000)}}) == {"eerst": ["KRW"], "correctie": ["USD"]}
    # Herhaalde bedragen bewijzen alleen iets als de andere valuta dezelfde posten aantoonbaar anders geeft.
    for herhaald, keuze in ((feiten(2024, KRW=(300_000, 70_000), USD=(211_500, 49_000)), "KRW"),
                            (feiten(2024, KRW=(300_000, 70_000, 9), USD=(None, None, 7)), None),              # ontbreekt in USD
                            (feiten(2024, KRW=(300_000, 70_000), USD=(220_000, 51_000), decimalen=-3), None)):  # alleen afgerond
        assert valuta({"eigen": (eind, feiten(2024, **bedragen)), "later": (date(2025, 12, 31), herhaald)}, {})["eigen"] == [keuze]


@pytest.mark.parametrize("nu_gemeld, op_schijf, opgevraagd", [
    ({}, b"feiten", []),
    ({"sha256": "nieuw"}, b"feiten", ["/LEI/a.json", "/LEI/a.zip"]),
    ({"processed": "later"}, b"feiten", ["/LEI/a.json"]),   # het pakket heeft nog de gemelde hash
    ({}, None, ["/LEI/a.json"]),
    ({}, b"beschadigd", None),   # een leesfout stopt de opvraag; alleen bevestigd ontbreken vraagt de bron
])
def test_verversen_haalt_alleen_op_wat_ontbreekt_of_gewijzigd_is(nu_gemeld, op_schijf, opgevraagd, monkeypatch, tmp_path):
    toen = datetime(2026, 12, 22, tzinfo=UTC)
    pakket = Bronbestand(toen, b"pakket")
    opgave = {"period_end": "2025-12-31", "sha256": pakket.digest, "processed": "eerst",
              "json_url": "/LEI/a.json", "package_url": "/LEI/a.zip"}

    def register(p):
        return json.dumps({"data": [{"attributes": p}]}).encode()

    eerder = {"ESEF-register": Bronbestand(toen, register(opgave)), "/LEI/a.json": Bronbestand(toen, b"feiten"), "/LEI/a.zip": pakket}
    cache = Broncache(tmp_path)
    verwijzingen = {naam: cache.bewaar_bestand(naam, b) for naam, b in eerder.items()}
    feiten = cache._bronpad(eerder["/LEI/a.json"].digest)
    feiten.unlink()
    if op_schijf is not None:
        feiten.write_bytes(op_schijf)

    gevraagd, verzoek = [], ("LEI", register({**opgave, **nu_gemeld}))
    monkeypatch.setattr(esef, "jaarverslag", lambda pad: gevraagd.append(pad) or Antwoord(datetime.now(UTC), b"nieuw"))
    if opgevraagd is None:
        with pytest.raises(Bronfout, match="/LEI/a.json .*Beschadigd bronbestand"):
            bronlevering._bewaard(cache, [verwijzingen], "ESEF", verzoek)
        return
    geleverd = dict(esef.levering(*verzoek, bronlevering._bewaard(cache, [verwijzingen], "ESEF", verzoek), cache.verzoeksloten()))
    assert gevraagd == opgevraagd and geleverd.keys() == {"/LEI/a.json", "/LEI/a.zip"}
    # Een hergebruikt bestand houdt zijn eigen ophaaltijd.
    assert all((b.opgehaald_op == toen) == (naam not in opgevraagd) for naam, b in geleverd.items())


def test_twee_processen_halen_samen_hetzelfde_op_met_hoogstens_drie_open_verzoeken(monkeypatch, tmp_path):
    def opgave(jaar, land, hash_):
        return {"attributes": {"period_end": f"{jaar}-12-31", "sha256": hash_, "json_url": f"/LEI/{jaar}{land}.json", "package_url": f"/LEI/{jaar}{land}.zip"}}

    # 2019 is dubbel ingediend; van de eerste indiening is geen bestand bereikbaar. Van 2020 ontbreekt het enige feitenbestand.
    opgaven = [opgave(2019, "NL", "a"), opgave(2019, "GB", "a"), *(opgave(jaar, "NL", str(jaar)) for jaar in range(2020, 2026))]
    weg = {"/LEI/2019NL.json", "/LEI/2019NL.zip", "/LEI/2020NL.json"}
    proces = get_context("fork")
    open_, meeste, uitkomsten = proces.Value("i", 0), proces.Value("i", 0), proces.SimpleQueue()

    def haal(url, *_):
        pad = url.removeprefix("https://filings.xbrl.org")
        with open_.get_lock():
            open_.value += 1
            meeste.value = max(meeste.value, open_.value)
        sleep(0.01)
        with open_.get_lock():
            open_.value -= 1
        assert pad != "/LEI/2020NL.zip"  # zonder feitenbestand niet te gebruiken
        return Antwoord(datetime.now(UTC), None if pad in weg else pad.encode())

    def beurt():
        verzoek = "LEI", json.dumps({"data": opgaven}).encode(), {}, Broncache(tmp_path).verzoeksloten()
        uitkomsten.put([(pad, b.inhoud.decode()) for pad, b in esef.levering(*verzoek)])

    monkeypatch.setattr(esef, "haal", haal)
    beurten = [proces.Process(target=beurt) for _ in range(2)]
    for p in beurten:
        p.start()
    for p in beurten:
        p.join(30)
        assert p.exitcode == 0
    verwacht = {f"/LEI/{naam}.{soort}" for naam in ("2019GB", *(f"{jaar}NL" for jaar in range(2021, 2026))) for soort in ("json", "zip")}
    for _ in beurten:
        assert sorted(uitkomsten.get()) == sorted((pad, pad) for pad in verwacht)
    assert meeste.value == 3


@pytest.mark.parametrize("geleverd", [None, b"nieuw"])
def test_een_bewaard_labelbestand_geldt_alleen_als_de_taxonomie_niet_levert(geleverd, monkeypatch, tmp_path):
    toen, nu = datetime(2026, 12, 22, tzinfo=UTC), datetime(2026, 12, 24, tzinfo=UTC)
    naam, bewaard = "IFRS-labels 2024-03-27", Bronbestand(toen, b"bewaard")
    register = json.dumps({"data": [{"attributes": {"period_end": "2025-12-31", "json_url": "/LEI/a.json"}}]}).encode()
    feiten = json.dumps({"documentInfo": {"namespaces": {"i": "https://xbrl.ifrs.org/taxonomy/2024-03-27/ifrs-full"}}}).encode()

    class Opslag:
        @staticmethod
        def lees(_):
            return bewaard

    monkeypatch.setattr(esef, "jaarverslag", lambda pad: Antwoord(nu, feiten))
    monkeypatch.setattr(esef, "ifrs_labels", lambda versie: Antwoord(nu, geleverd, "HTTP 503"))
    eerdere, verzoek = [{naam: {"bron": naam, "sha256": bewaard.digest}}], ("LEI", register)
    uit = dict(esef.levering(*verzoek, bronlevering._bewaard(Opslag, eerdere, "ESEF", verzoek), Broncache(tmp_path).verzoeksloten()))
    assert uit[naam] == (Bronbestand(nu, geleverd) if geleverd else bewaard)


@pytest.mark.parametrize("groep, sector", [("Energy", "Energy"), ("Banks", "Financials"), ("Insurance", "Financials")])
def test_zonder_enig_bereikbaar_verslag_blijft_de_reden_zichtbaar(groep, sector):
    lei, isin = "0" * 19 + "1", "NL0000000001"
    bestanden = {naam: Bronbestand(datetime(2026, 12, 22, tzinfo=UTC), json.dumps(inhoud).encode()) for naam, inhoud in {
        "EODHD": {"General": {"ISIN": isin, "GicGroup": groep, "GicSector": sector}},
        "GLEIF": {"data": [{"id": lei, "attributes": {"lei": lei}}]},
        "ESEF-register": {"data": [{"attributes": {"period_end": "2025-12-31", "sha256": "a", "date_added": "2026-03-01", "country": "NL",
                                                   "json_url": f"/{lei}/a.json", "package_url": f"/{lei}/a.zip"}}]}}.items()}
    reeks = normalisatie.normaliseer(Levering(f"LEI:{lei}", isin, "A.AS", bestanden))
    assert reeks["jaren"] == [] and "jaarverslag 2025 (NL)" in reeks["reden"]
