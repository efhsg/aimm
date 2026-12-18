"""Rechtstreeks gerapporteerde geconsolideerde jaarbedragen."""

import json
import re

from .identificatie import sec_bron
from .xbrl import esef, jaarreeks, postcontext, sec

_BALANS = {
    "activa": ("us-gaap:Assets", "ifrs-full:Assets"),
    "kortlopend": ("us-gaap:LiabilitiesCurrent", "ifrs-full:CurrentLiabilities"),
}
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


def _jaar(jaar, publicatie, opties, balansperioden):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, omzet=None, resultaat=None)
    sleutel, gemeld, uniek = postcontext(opties, {"omzet": (*_OMZET, _INCLUSIEF), "resultaat": _RESULTAAT}, balansperioden)
    rij["gemeld"] = sorted(gemeld)
    if not sleutel:
        rij["reden"] = ("Periode of valuta is niet eenduidig" if gemeld
                        else "Geen passende geconsolideerde omzet of bedrijfsresultaat")
        return rij
    start, einde, valuta = sleutel
    rij.update(start=start, datum=einde, valuta=valuta)
    posten = opties[sleutel]
    omzet, tags, reden = (_omzet(posten) if "omzet" in uniek else
                          (None, [], "Netto-omzet ontbreekt of heeft geen eenduidige periode en valuta"))
    resultaat = _bedrag(posten, _RESULTAAT) if "resultaat" in uniek else None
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
    reeks = dict(model="onderneming", jaren=[], bron="EODHD (alleen identificatie)",
                 opgehaald_op=bestanden["EODHD"].opgehaald_op.isoformat())
    if "ESEF-register" in bestanden and kenmerken.lei:
        leveringen = esef(bestanden, kenmerken.lei)
        reeks.update(bron="ESEF", grondslag="IFRS")
    elif "SEC" in bestanden:
        leveringen = [(None, sec(sec_bron(bestanden["SEC"], kenmerken.cik)["facts"].get("us-gaap", {})))]
        reeks.update(bron="SEC", grondslag="10-K · US GAAP")
    else:
        return {**reeks, "reden": "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks.update(opgehaald_op=tijd.isoformat())

    try:
        jaren = jaarreeks(leveringen, tijd.date(), _RESULTATENREKENING, _jaar, "resultaat",
                           _balans, _BALANS.keys(), omzet="omzet")
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return {**reeks, "reden": "Geen bruikbare geconsolideerde XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    return {**reeks, "jaren": jaren, "reden": None}


def _balans(stand, posten, ifrs):
    for veld, (us_gaap, ifrs_full) in _BALANS.items():
        tag = ifrs_full if ifrs else us_gaap
        waarde = _bedrag(posten, [tag])
        if tag in posten and (waarde is None or waarde < 0):
            stand["onvolledig"] = True
        if waarde is not None and waarde >= 0:
            stand[veld] = stand["bronposten"][tag] = str(waarde)
