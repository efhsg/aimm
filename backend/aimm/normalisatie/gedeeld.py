"""Betekenisregels die voor alle financiële modellen gelijk zijn.

Dit is modelcode: de regels herkennen staten en posten nog op naam. Stap 09c vervangt
ze door koppeltabellen en strategieën. Het ontleden van de bronbestanden staat in `lezers`.
"""

import re
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal

from .lezers.sec import indiening, regels as opgaven
from .xbrl import Publicatie, bereik, jaarperiode

TOELICHTING = re.compile(r"segment|unconsolidated|parentonly|parentcompany|detail|disclosure|note|separate|proforma", re.I)
RESULTAATKOP = re.compile(r"ifrs-full:(IncomeStatement|StatementOf(ProfitOrLoss|ComprehensiveIncome).*)Abstract"
                  r"|us-gaap:(IncomeStatement|StatementOf(Income|Operations|Earnings|ComprehensiveIncome))Abstract")


def toelichtingsrol(rol):
    """Een rol voor een toelichting, segment of aparte jaarrekening, ongeacht scheidingstekens."""
    return TOELICHTING.search(re.sub("[-_ ]", "", rol))


def eigen_vermogen(stand, posten, ifrs):
    if ifrs:
        totaal = "ifrs-full:Equity"
        aandeelhouders = "ifrs-full:EquityAttributableToOwnersOfParent"
        activa, verplichtingen = "ifrs-full:Assets", "ifrs-full:Liabilities"
        passiva = "ifrs-full:EquityAndLiabilities"
        minderheid = "ifrs-full:NoncontrollingInterests"
    else:
        totaal = "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
        aandeelhouders = "us-gaap:StockholdersEquity"
        activa, verplichtingen = "us-gaap:Assets", "us-gaap:Liabilities"
        passiva = "us-gaap:LiabilitiesAndStockholdersEquity"
        minderheid = "us-gaap:MinorityInterest"

    # Een tegenstrijdig groepstotaal mag niet via de balans worden omzeild.
    if totaal in posten:
        tags = [totaal]
    else:
        tags = [aandeelhouders, activa, verplichtingen]
        tags.extend(tag for tag in (passiva, minderheid) if tag in posten)

    # Ook zonder sluitende afleiding is een gemelde balans geen lege opening.
    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if waarden:
            stand["bronposten"][tag] = ", ".join(sorted("onbekend" if v is None else str(v) for v in waarden))
        if len(waarden) == 1 and None not in waarden:
            bedragen[tag] = next(iter(waarden))
    if len(bedragen) != len(tags):
        return

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    if totaal not in posten:
        # Ook een sluitende afleiding doet een uitspraak over het groepstotaal.
        stand["afgeleid"] = {totaal: stand["vermogen"]}
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


_JAAR = {"10-K", "10-K/A"}
_BIJLAGE = {"8-K", "8-K/A"}
_WINST = {"NetIncomeLoss", "ProfitLoss"}
_KAS = {"NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"}


def dossiers(feiten, jaarverslagen):
    # Companyfacts bevat ook de indieningen buiten submissions.recent.
    nummers = set()
    for tag, _, r in opgaven(feiten):
        vorm = r.get("form")
        if ((jaarverslagen and vorm in _JAAR) or
                (vorm in _BIJLAGE and tag in _KAS and r.get("start")
                 and jaarperiode(r["start"], date.fromisoformat(r["end"])))):
            nummers.add(r["accn"])
    return sorted(nummers, reverse=True)


VOOR_BELASTING = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
VOOR_BELASTING_OUD = "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"


def groepsstaten(staten):
    return {rol: gegevens for rol, gegevens in staten.items()
            if not toelichtingsrol(rol)
            and not re.search("supplement|summary|parenthetical", rol, re.I)}


def _jaarstaten(staten):
    # De drie totalen moeten onder de kop van hun eigen groepsstaat staan.
    posten = set()
    for pre, _ in groepsstaten(staten).values():
        wortels = pre.keys() - {t for regels in pre.values() for t, _, _ in regels}
        takken = {t: [k for k, _, _ in regels] for t, regels in pre.items() if not TOELICHTING.search(t)}
        for kop in bereik(takken, wortels) & pre.keys():
            if kop == "us-gaap:StatementOfFinancialPositionAbstract":
                tags = {"Assets"}
            elif RESULTAATKOP.fullmatch(kop):
                tags = _WINST
            elif kop == "us-gaap:StatementOfCashFlowsAbstract":
                tags = _KAS
            else:
                continue
            regels = bereik(takken, [kop])
            posten.update(t for t in tags if "us-gaap:" + t in regels)
    return posten


def herzieningen(feiten, bestanden, cik, reeks):
    # Alleen eerder als boekjaar ingediende perioden van deze groep. Toets
    # de nettowinst en kasstroom in de instantie zonder dimensies aan Companyfacts.
    origineel = defaultdict(lambda: defaultdict(set))
    kandidaten = defaultdict(dict)
    totalen = _WINST | _KAS | {"Assets"}
    for tag, munt, r in opgaven(feiten):
        if tag not in totalen:
            continue
        if tag != "Assets" and not r.get("start"):
            continue
        sleutel = r.get("start"), r["end"], munt
        if r.get("form") in _JAAR and tag in _WINST:
            origineel[sleutel, tag][r["filed"]].add(r.get("val"))
        elif r.get("form") in _BIJLAGE and (tag == "Assets" or jaarperiode(r["start"], date.fromisoformat(r["end"]))):
            posten = kandidaten[r["accn"], r["filed"]].setdefault(sleutel, defaultdict(set))
            posten[tag].add(r.get("val"))

    def sluit_aan(sleutel, datum, waarden):
        # Een herindeling mag geen gecorrigeerde nettowinst terugdraaien.
        ankers = []
        for tag in _WINST & waarden.keys():
            eerder = origineel[sleutel, tag]
            laatste = max((d for d in eerder if d < datum), default=None)
            if laatste:
                ankers.append(eerder[laatste] == {waarden[tag]})
        return bool(ankers) and all(ankers)

    geldig = {}
    ontbrekend = []
    for (nummer, datum), perioden in kandidaten.items():
        instantie, staten = indiening(bestanden, nummer, cik)
        if not instantie or not any(pre for pre, _ in staten.values()):
            for sleutel, posten in perioden.items():
                start, eind, munt = sleutel
                if not start or (None, eind, munt) not in perioden or _KAS.isdisjoint(posten):
                    continue
                if any(d < datum for t in _WINST & posten.keys() for d in origineel[sleutel, t]):
                    ontbrekend.append(nummer)
                    break
            continue
        gemeld = _jaarstaten(staten)
        bevestigd = set()
        balansen = set()
        for sleutel, posten in perioden.items():
            waarden = {}
            for tag, bedragen in posten.items():
                waarde = instantie.get(sleutel, {}).get("us-gaap:" + tag, (None,))[0]
                if tag in gemeld and waarde is not None and bedragen == {waarde}:
                    waarden[tag] = waarde
            if "Assets" in waarden and not sleutel[0]:
                balansen.add(sleutel[1:])
            if not _KAS.isdisjoint(waarden) and sluit_aan(sleutel, datum, waarden):
                bevestigd.add(sleutel)
        if any(s[1:] in balansen for s in bevestigd):
            datums = {(None, dag, munt) for start, eind, munt in bevestigd
                      for dag in (eind, (date.fromisoformat(start) - timedelta(days=1)).isoformat())}
            geldig[nummer, datum] = {k: instantie.get(k, {}) for k in bevestigd | datums}
    if ontbrekend:
        reeks["waarschuwing"] = (
            "Een mogelijke herziening kon niet worden gecontroleerd. Geen bruikbare XBRL-bijlagen voor "
            + ", ".join(sorted(ontbrekend)) + ". Haal de jaarcijfers opnieuw op.")
    return geldig


def sec(feiten, herzien):
    for tag, valuta, r in opgaven(feiten):
        nummer, datum = r["accn"], r["filed"]
        waarde = r.get("val")
        if r.get("form") not in _JAAR:
            periode = r.get("start"), r["end"], valuta
            posten = herzien.get((nummer, datum), {}).get(periode)
            if r.get("form") not in _BIJLAGE or posten is None:
                continue
            if posten.get("us-gaap:" + tag, (None,))[0] != waarde:
                waarde = None
        publicatie = Publicatie("", datum, nummer, datum)
        yield publicatie, r.get("start"), r["end"], valuta, "us-gaap:" + tag, waarde
