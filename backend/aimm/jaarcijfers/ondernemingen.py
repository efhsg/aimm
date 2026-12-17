"""Rechtstreeks gerapporteerde geconsolideerde jaarbedragen."""

import json
import re
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from typing import NamedTuple

from .identificatie import sec_bron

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


class _Publicatie(NamedTuple):
    verslagperiode: str
    bekend_op: str
    referentie: str
    gepubliceerd: str | None


def _sec(bestand, cik):
    bron = sec_bron(bestand, cik)
    for tag, feit in bron["facts"].get("us-gaap", {}).items():
        for valuta, regels in feit["units"].items():
            for r in regels:
                if r.get("form") not in ("10-K", "10-K/A") or not r.get("start") or not r.get("accn"):
                    continue
                publicatie = _Publicatie("", r["filed"], r["accn"], r["filed"])
                yield publicatie, r["start"], r["end"], valuta, "us-gaap:" + tag, r.get("val")


def _esef(bestanden, lei):
    register = json.loads(bestanden["ESEF-register"].inhoud)
    for item in register["data"]:
        p = item["attributes"]
        pad = p["json_url"]
        if pad not in bestanden:
            continue
        verslag = json.loads(bestanden[pad].inhoud)
        namen = verslag["documentInfo"]["namespaces"]
        datum = p.get("published")
        # Een later geïmporteerd oud verslag blijft een ouder verslag.
        datum_volgorde = datum or p["date_added"]
        publicatie = _Publicatie(p["period_end"], datum_volgorde, p["fxo_id"], datum[:10] if datum else None)
        if not pad.startswith(f"/{lei}/"):
            raise ValueError("Het verslag hoort bij een andere onderneming.")
        for feit in verslag["facts"].values():
            d = feit["dimensions"]
            # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
            if set(d) != {"entity", "period", "concept", "unit"} or "/" not in d["period"]:
                continue
            if d["entity"].split(":")[-1] != lei or not d["unit"].startswith("iso4217:"):
                continue
            start, grens = d["period"].split("/")
            if not start.endswith("T00:00:00") or not grens.endswith("T00:00:00"):
                continue
            einde = date.fromisoformat(grens[:10]) - timedelta(days=1)
            prefix, naam = d["concept"].split(":", 1)
            if re.fullmatch(r"https?://xbrl.ifrs.org/taxonomy/[^/]+/ifrs-full", namen[prefix]):
                tag = "ifrs-full:" + naam
            elif prefix in ("ifrs-full", "us-gaap"):
                continue
            else:
                tag = d["concept"]
            valuta = d["unit"].removeprefix("iso4217:")
            yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"]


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


def _jaren(feiten, peildatum):
    # Houd alle posten van een publicatie bijeen, ook de onderbouwing van de omzet.
    perioden = {}
    for publicatie, start, einde, valuta, tag, waarde in feiten:
        if not re.fullmatch("[A-Z]{3}", valuta):
            continue
        eind = date.fromisoformat(einde)
        if (eind - date.fromisoformat(start)).days not in (363, 364, 365, 370):
            continue
        if not eind <= date.fromisoformat(publicatie.bekend_op[:10]) <= peildatum:
            continue
        posten = perioden.setdefault((eind, publicatie, start, valuta), defaultdict(set))
        try:
            getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
        except InvalidOperation:
            getal = None
        posten[tag].add(getal if getal is not None and getal.is_finite() else None)

    # Een losse toelichting is geen nieuwe geconsolideerde resultatenrekening.
    relevant = {k: p for k, p in perioden.items() if p.keys() & _RESULTATENREKENING}
    if not relevant:
        return []

    # Tel boekjaren vanaf één anker. Ook rond de jaarwisseling zijn 52 en
    # 53 weken één stap, en twee jaar afstand laat een leeg jaar ertussen.
    laatste = max(eind for eind, *_ in relevant)
    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    eindjaar = laatste.year - int(laatste.month == 1 and laatste.day <= 7)
    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        jaar = eindjaar - round((laatste - eind).days / 365.25)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    jaren = []
    for jaar, verslagen in sorted(per_jaar.items()):
        if all(p.gepubliceerd for p in verslagen):
            nieuwste = max(verslagen, key=lambda p: (p.bekend_op, p.referentie))
        else:
            nieuwste = max(verslagen)
        jaren.append(_jaar(jaar, nieuwste, verslagen[nieuwste]))
    return jaren


def normaliseer(kenmerken, bestanden):
    groep = kenmerken.groep
    reeks = dict(model="onderneming", jaren=[], bron="EODHD (alleen identificatie)",
                 opgehaald_op=bestanden["EODHD"].opgehaald_op.isoformat())
    if groep == "Insurance":
        return {**reeks, "model": None, "reden": "Het model geldt niet voor verzekeraars."}
    if not groep:
        return {**reeks, "model": None, "reden": "Bedrijfsgroep onbekend. Het is onzeker of het model van toepassing is."}
    if "ESEF-register" in bestanden and kenmerken.lei:
        feiten = _esef(bestanden, kenmerken.lei)
        reeks.update(bron="ESEF", grondslag="IFRS")
    elif "SEC" in bestanden:
        feiten = _sec(bestanden["SEC"], kenmerken.cik)
        reeks.update(bron="SEC", grondslag="10-K · US GAAP")
    else:
        return {**reeks, "reden": "Geen operationele marge. Er zijn geen XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    tijd = max(b.opgehaald_op for b in bestanden.values())
    reeks.update(opgehaald_op=tijd.isoformat())
    try:
        jaren = _jaren(feiten, tijd.date())
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError) as fout:
        raise ValueError("Ongeldige XBRL-levering.") from fout
    if not jaren:
        return {**reeks, "reden": "Geen bruikbare geconsolideerde XBRL-jaarcijfers voor omzet en bedrijfsresultaat."}
    return {**reeks, "jaren": jaren, "reden": None}
