"""Rechtstreeks gerapporteerde geconsolideerde jaarbedragen."""

import json
import re

from .identificatie import sec_bron
from .xbrl import esef, jaarreeks, sec, sluit_aan

_CONVERTEERBAAR = {"ifrs-full:ConvertibleBonds", "ifrs-full:ConvertibleLoans",
                   "ifrs-full:ConvertibleBorrowings", "ifrs-full:ConvertibleDebt"}
_OMZET = ("ifrs-full:Revenue", "us-gaap:Revenues",
          "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax", "us-gaap:SalesRevenueNet")
_RESULTAAT = ("ifrs-full:ProfitLossFromOperatingActivities", "us-gaap:OperatingIncomeLoss")
_BELASTING = "ifrs-full:TaxExpenseOtherThanIncomeTaxExpense"
_INCLUSIEF = "us-gaap:RevenueFromContractWithCustomerIncludingAssessedTax"
_JAARPOSTEN = {*_OMZET, *_RESULTAAT, _INCLUSIEF}
_RESULTATENREKENING = _JAARPOSTEN | {
    "us-gaap:GrossProfit", "us-gaap:NetIncomeLoss", "us-gaap:ProfitLoss",
    "ifrs-full:GrossProfit", "ifrs-full:ProfitLoss",
}


def _bedrag(posten, tags):
    waarden = {v for tag in tags for v in posten.get(tag, ())}
    if len(waarden) == 1:
        return next(iter(waarden))


def _omzet(posten):
    tags = [t for t in _OMZET if t in posten]
    omzet = _bedrag(posten, tags)
    netto = [t for t in posten if re.search(r"(revenue|sales).*(less|excluding|netof)excise", t, re.I)]
    accijnzen = [t for t in posten if t not in netto and "excise" in t.split(":")[-1].lower()]
    if netto:
        # Een specifieke accijnspost gaat voor een algemene belastinglast.
        belasting = _bedrag(posten, accijnzen or [_BELASTING])
        # Alleen een expliciet gerapporteerd subtotaal dat exact aansluit.
        waarde = _bedrag(posten, netto)
        if (omzet is not None and belasting is not None and belasting > 0 and waarde is not None
                and waarde + belasting == omzet and len(netto) == 1):
            return waarde, netto, None
        return None, [], "Netto-omzet exclusief accijnzen is niet eenduidig"
    if omzet is None:
        if _INCLUSIEF in posten:
            return None, [], "Alleen omzet inclusief belasting gerapporteerd"
        return None, [], "Geconsolideerde netto-omzet ontbreekt of is tegenstrijdig"

    # Een sluitende brutowinst bewijst niet dat de omzet netto is.
    belasting = _bedrag(posten, accijnzen)
    inclusief = _bedrag(posten, [_INCLUSIEF])
    bevestigd = belasting and belasting > 0 and inclusief == omzet + belasting
    if omzet in posten.get(_INCLUSIEF, ()) or (not bevestigd and any(v for t in accijnzen for v in posten[t])):
        return None, [], "Geen eenduidige netto-omzet exclusief accijnzen en verkoopbelastingen"

    kostprijs = _bedrag(posten, ["us-gaap:CostOfGoodsAndServicesSold", "us-gaap:CostOfRevenue"])
    bruto = _bedrag(posten, ["us-gaap:GrossProfit"])
    if kostprijs is not None and bruto is not None and omzet - kostprijs - bruto > abs(omzet) / 1000:
        return None, [], ("Omzet sluit niet aan op kostprijs en brutowinst. "
                          "Netto-omzet exclusief accijnzen is niet eenduidig gerapporteerd.")
    return omzet, tags, None


def _jaar(jaar, publicatie, opties):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, omzet=None, resultaat=None)
    kandidaten = [k for k, posten in opties.items() if posten.keys() & _JAARPOSTEN]
    if len(kandidaten) != 1:
        rij["reden"] = ("Periode of valuta is niet eenduidig" if kandidaten
                        else "Geen passende geconsolideerde omzet of bedrijfsresultaat")
        return rij
    sleutel, = kandidaten
    start, einde, valuta = sleutel
    rij.update(start=start, datum=einde, valuta=valuta)
    posten = opties[sleutel]
    omzet, tags, reden = _omzet(posten)
    resultaat = _bedrag(posten, _RESULTAAT)
    redenen = [reden] if reden else []
    if omzet is not None:
        rij["omzet"] = str(omzet)
        rij["bronposten"]["omzet"] = tags
    if resultaat is not None:
        rij["resultaat"] = str(resultaat)
        rij["bronposten"]["resultaat"] = [t for t in _RESULTAAT if t in posten]
    else:
        redenen.append("Bedrijfsresultaat ontbreekt of is tegenstrijdig")
    if redenen:
        rij["reden"] = ". ".join(redenen)
    return rij


def normaliseer(kenmerken, bestanden):
    groep = kenmerken.groep
    reeks = dict(model="onderneming", jaren=[], bron="EODHD (alleen identificatie)",
                 opgehaald_op=bestanden["EODHD"].opgehaald_op.isoformat())
    if groep == "Insurance":
        return {**reeks, "model": None, "reden": "Het model geldt niet voor verzekeraars."}
    if not groep:
        return {**reeks, "model": None, "reden": "Bedrijfsgroep onbekend. Het is onzeker of het model van toepassing is."}
    relaties = {}
    if "ESEF-register" in bestanden and kenmerken.lei:
        leveringen = esef(bestanden, kenmerken.lei, relaties)
        reeks.update(bron="ESEF", grondslag="IFRS")
    elif "SEC" in bestanden:
        leveringen = [(None, sec(sec_bron(bestanden["SEC"], kenmerken.cik)["facts"].get("us-gaap", {})))]
        reeks.update(bron="SEC", grondslag="10-K · US GAAP")
    else:
        return {**reeks, "reden": "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks.update(opgehaald_op=tijd.isoformat())

    def balans(stand, posten, pub, valuta):
        staten, _, marges = relaties.get(pub, ([], set(), {}))
        _balans(stand, posten, staten, marges.get(("", stand["datum"], valuta), {}))

    try:
        jaren = jaarreeks(leveringen, tijd.date(), _RESULTATENREKENING, _jaar, "resultaat",
                           balans, extra_velden=("schuld", "kas"))
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return {**reeks, "reden": "Geen bruikbare geconsolideerde XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    return {**reeks, "jaren": jaren, "reden": None}


def _balans(stand, posten, staten, marges):
    def neem(veld, *tags):
        waarden = [_bedrag(posten, [tag]) for tag in tags]
        if all(v is not None and v >= 0 for v in waarden):
            stand[veld] = str(sum(waarden))
            stand["bronposten"].update(zip(tags, map(str, waarden)))
            return True
        return False

    if any(t.startswith("us-gaap:") for t in posten):
        totaal = "us-gaap:CashCashEquivalentsAndShortTermInvestments"
        if totaal in posten:
            neem("kas", totaal)
        else:
            neem("kas", "us-gaap:CashAndCashEquivalentsAtCarryingValue", "us-gaap:ShortTermInvestments")
        schuld = ["us-gaap:ShortTermBorrowings"]
        for looptijd in ("Current", "Noncurrent"):
            schuld.append("us-gaap:OperatingLeaseLiability" + looptijd)
            samen = "us-gaap:LongTermDebtAndFinanceLeaseObligations" + looptijd
            if samen in posten:
                schuld.append(samen)
            else:
                schuld.extend(["us-gaap:LongTermDebt" + looptijd, "us-gaap:FinanceLeaseLiability" + looptijd])
        neem("schuld", *schuld)
        return

    totaal = "ifrs-full:CashAndCashEquivalentsAndShorttermInvestments"
    if totaal in posten:
        neem("kas", totaal)
    else:
        neem("kas", "ifrs-full:CashAndCashEquivalents", "ifrs-full:ShorttermInvestments")

    # Alleen een expliciete uitsplitsing bewijst of de leases al zijn meegeteld.
    waarden = {tag: next(iter(v)) for tag, v in posten.items() if len(v) == 1 and None not in v}

    def schuldposten(leningen, leases):
        if leningen not in waarden:
            return
        opties = set()
        for staat in staten:
            for ouder, delen in staat.items():
                if delen.get(leases) != 1:
                    continue
                if ouder == leningen:
                    optie = (leningen,)
                elif delen.get(leningen) == 1:
                    # Een gezamenlijke ouder bewijst alleen dat beide posten
                    # apart meetellen. Laat onbekende nevengeschikte posten open.
                    extra = delen.keys() - {leningen, leases}
                    if extra and (ouder not in waarden or set(delen.values()) != {1}
                                  or not extra <= _CONVERTEERBAAR or not extra <= waarden.keys()):
                        return
                    optie = (leningen, leases, *sorted(extra))
                else:
                    continue
                if ouder in posten and (ouder not in waarden or not sluit_aan(staat, ouder, posten, waarden, marges)):
                    return
                opties.add(optie)
        if len(opties) == 1:
            return opties.pop()

    totaal = schuldposten("ifrs-full:Borrowings", "ifrs-full:LeaseLiabilities")
    if totaal and neem("schuld", *totaal):
        return
    kort = schuldposten("ifrs-full:CurrentBorrowings", "ifrs-full:CurrentLeaseLiabilities")
    lang = schuldposten("ifrs-full:NoncurrentBorrowings", "ifrs-full:NoncurrentLeaseLiabilities")
    if kort and lang:
        neem("schuld", *kort, *lang)
