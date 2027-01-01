"""De drie Nederlandse CSV-overzichten van DEGIRO: transacties, rekening en portefeuille. De waargenomen indeling staat in docs/onderzoek/degiro-csv-bronproef.md.

Elke bronregel houdt haar vindplaats, haar bronvelden en één betekenis. Getallen blijven tekst. Wat niet eenduidig te lezen is, krijgt een `gebrek`
in plaats van een waarde."""

import csv
import re
from decimal import Decimal
from itertools import product

from ...noteringen import geldig_isin
from .brokercsv import Onleesbaar, bronregel, datum, koppen, rijen, valuta

_KOPPEN = {
    "transacties": ("datum", "tijd", "product", "isin", "beurs", "uitvoeringsplaats", "aantal", "koers", "", "lokale waarde", "", "waarde eur", "wisselkoers",
                    "autofx kosten", "transactiekosten en/of kosten van derden eur", "totaal eur", "order id"),
    "rekening": ("datum", "tijd", "valutadatum", "product", "isin", "omschrijving", "fx", "mutatie", "", "saldo", "", "order id"),
}
_PORTEFEUILLE = ("product", "symbool/isin", "aantal", "slotkoers", "lokale waarde", "", "waarde in eur")
_GEVRAAGD = "Kies het transactieoverzicht, het rekeningoverzicht of het portefeuilleoverzicht van DEGIRO, als Nederlandstalige CSV."
# Alleen deze omschrijvingen zijn een dividend, een inhouding of kosten bij een uitvoering.
_VAST = {"dividend": "dividend", "dividendbelasting": "dividendbelasting",
         "degiro transactiekosten en/of kosten van derden": "transactiekosten", "degiro transactiekosten": "transactiekosten"}
_KOSTEN = re.compile(r"\b(adr/gdr|transactiebelasting|stamp duty|beurstaks)\b", re.I)
_GELD = re.compile(r"\b(valuta (creditering|debitering)|cash sweep|geldmarktfonds|storting|terugstorting|deposit|withdrawal|geldrekening|rente|interest|aansluitingskosten)\b", re.I)
_AFREKENING = re.compile(r"(?:(?P<label>[^:@]+?)\s*:\s*)?(?P<richting>koop|verkoop)\s+(?P<aantal>[\d.,]+)\b[^@]*@\s*(?P<koers>[\d.,]+)\s*(?P<valuta>[A-Z]{3})\b.*", re.I)


def _getallen(tekst):
    """Wat een getal kan betekenen. 1.500 kan anderhalf of vijftienhonderd zijn; dan zijn het er twee."""
    if re.fullmatch(r"-?\d{1,3}\.\d{3}", tekst):
        return [Decimal(tekst.replace(".", "")), Decimal(tekst)]
    if re.fullmatch(r"-?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?", tekst):
        return [Decimal(tekst.replace(".", "").replace(",", "."))]
    return [Decimal(tekst)] if re.fullmatch(r"-?\d+\.\d+", tekst) else []


def _getal(cel, wat):
    waarden = _getallen(cel)
    if len(waarden) != 1:
        raise Onleesbaar(f"{wat} ontbreekt." if not cel else f"{wat} “{cel}” is {'niet eenduidig' if waarden else 'geen leesbaar getal'}.")
    return waarden[0]


def _optioneel(cel, wat):
    return _getal(cel, wat) if cel else None


def _tijd(cel):
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", cel):
        raise Onleesbaar(f"De tijd “{cel}” is niet te lezen." if cel else "De tijd ontbreekt.")
    return cel


def _isin(cel):
    if not (isin := geldig_isin(cel)):
        raise Onleesbaar(f"Het ISIN “{cel}” klopt niet." if cel else "Het ISIN ontbreekt.")
    return isin


def _handel(aantal, koers, waarde):
    """Aantal en koers die samen op het bedrag uitkomen. Zo beslist de regel zelf wat een dubbelzinnig getal betekent."""
    for cel, wat in ((aantal, "Het aantal"), (koers, "De koers"), (waarde, "De lokale waarde")):
        if not _getallen(cel):
            _getal(cel, wat)
    # De koers is afgerond op vier decimalen en het bedrag op twee.
    past = {(q, k) for q, k, w in product(*map(_getallen, (aantal, koers, waarde))) if abs(q * k + w) <= abs(q) * Decimal("0.0001") + Decimal("0.02")}
    if not past:
        raise Onleesbaar("Aantal maal koers komt niet uit op de lokale waarde.")
    if len(past) > 1:
        raise Onleesbaar("Aantal en koers zijn niet eenduidig te lezen.")
    (q, k), = past
    if q == 0 or k < 0:
        raise Onleesbaar("Het aantal is nul." if q == 0 else "De koers is negatief.")
    return q, k


def _transactie(cel, regel):
    """Een uitvoering heeft een order of een plaats van uitvoering. Zonder dat bewijs wijzigen de stukken door iets anders dan handel."""
    if not cel["isin"] and not any(cel[k] for k in ("aantal", "koers", "lokale waarde", "order id")):
        return regel.update(betekenis="geld", omschrijving="Regel zonder aandeel en zonder aantal")
    regel["betekenis"] = "uitvoering" if cel["order id"] or cel["uitvoeringsplaats"] else "stukmutatie"
    # Wat wel vaststaat, blijft staan als een volgend veld niet te lezen is.
    regel["isin"] = _isin(cel["isin"])
    regel["datum"], regel["tijd"] = datum(cel["datum"]), _tijd(cel["tijd"])
    aantal, koers = _handel(cel["aantal"], cel["koers"], cel["lokale waarde"])
    regel.update(aantal=str(aantal), koers=str(koers), valuta=valuta(cel["koersvaluta"]))
    if cel["waardevaluta"] != cel["koersvaluta"]:
        raise Onleesbaar("De koers en de lokale waarde hebben niet dezelfde valuta.")
    delen = {wat: _optioneel(cel[wat], f"Het bedrag bij {kop}") for wat, kop in
             (("waarde eur", "Waarde EUR"), ("transactiekosten en/of kosten van derden eur", "Transactiekosten"), ("autofx kosten", "AutoFX Kosten"), ("totaal eur", "Totaal EUR"))}
    waarde, transactie, autofx, totaal = delen.values()
    if None not in (waarde, totaal) and abs(waarde + (transactie or 0) + (autofx or 0) - totaal) > Decimal("0.02"):
        raise Onleesbaar("Waarde, kosten en totaal in euro sluiten niet op elkaar aan.")
    regel["kosten"] = [{"naam": naam, "bedrag": str(-bedrag), "valuta": "EUR"} for naam, bedrag in (("Transactiekosten", transactie), ("AutoFX Kosten", autofx)) if bedrag]
    if regel["betekenis"] == "stukmutatie":
        lokaal = _optioneel(cel["lokale waarde"], "De lokale waarde")
        regel.update(mutatiesoort="zonder order", geld=[{"naam": naam, "bedrag": str(bedrag), "valuta": munt} for naam, bedrag, munt in (
            ("Lokale waarde", lokaal, regel["valuta"]), ("Waarde EUR", waarde, "EUR"), ("Totaal EUR", totaal, "EUR")) if bedrag is not None])


def _mutatie(cel, regel):
    """Een geldbeweging. Een saldo of valutawissel is nooit een bedrag bij een aandeel."""
    tekst = " ".join(cel["omschrijving"].split())
    regel["omschrijving"] = tekst

    def neem(veld, lees):
        try:
            regel[veld] = lees()
        except Onleesbaar:
            pass

    # Wat leesbaar is, blijft staan, ook als een ander veld de regel onvolledig maakt.
    neem("datum", lambda: datum(cel["datum"]))
    neem("valutadatum", lambda: datum(cel["valutadatum"], "De valutadatum"))
    afrekening = _AFREKENING.fullmatch(tekst)
    if _GELD.search((afrekening["label"] or "") if afrekening else tekst) or not cel["isin"] and not afrekening and tekst.lower() not in _VAST and not _KOSTEN.search(tekst):
        regel.update(betekenis="geld", verwijzing=cel["isin"] or None)
    else:
        regel["betekenis"] = "afrekening" if afrekening else _VAST.get(tekst.lower()) or ("kosten" if _KOSTEN.search(tekst) else "onbekend")
    if regel["betekenis"] in ("geld", "onbekend"):
        neem("valuta", lambda: valuta(cel["mutatie"]))
        neem("bedrag", lambda: str(_getal(cel["bedrag"], "Het bedrag")))
    if regel["betekenis"] == "geld":
        return     # buiten de selectie telt het bedrag niet mee; het staat er alleen ter herkenning
    neem("tijd", lambda: _tijd(cel["tijd"]))
    regel["isin"] = _isin(cel["isin"])
    regel["datum"], regel["tijd"] = datum(cel["datum"]), _tijd(cel["tijd"])
    regel["valutadatum"] = datum(cel["valutadatum"], "De valutadatum") if cel["valutadatum"] else None
    if afrekening:
        # De omschrijving noemt een verkoop met een positief aantal. Met haar richting sluit dat aan op het teken van de mutatie, zoals bij een transactie.
        regel["label"], richting = afrekening["label"], "-" if afrekening["richting"].lower() == "verkoop" else ""
        if _getallen(cel["bedrag"]) in ([], [Decimal(0)]):  # bij een omzetting kan het geldbedrag ontbreken
            aantal, koers = _getal(richting + afrekening["aantal"], "Het aantal in de omschrijving"), _getal(afrekening["koers"], "De koers in de omschrijving")
        else:
            aantal, koers = _handel(richting + afrekening["aantal"], afrekening["koers"], cel["bedrag"])
        # De koers hoort erbij: zij onderscheidt uitvoeringen van dezelfde order.
        return regel.update(aantal=str(aantal), koers=str(koers), valuta=afrekening["valuta"].upper())
    bedrag = _getal(cel["bedrag"], "Het bedrag")
    if bedrag == 0:
        raise Onleesbaar("Het bedrag is nul.")
    # Een inhouding en kosten staan als afschrijving in de bron. AIMM boekt wat is ingehouden of betaald; een bijschrijving is dan een tegenboeking.
    regel.update(bedrag=str(-bedrag if regel["betekenis"] in ("dividendbelasting", "kosten", "transactiekosten") else bedrag), valuta=valuta(cel["mutatie"]))


# De kolommen zonder kop, naar hun plaats.
_VELDEN = {
    "transacties": [k or ("koersvaluta" if i == 8 else "waardevaluta") for i, k in enumerate(_KOPPEN["transacties"])],
    "rekening": [k or ("bedrag" if i == 8 else "saldobedrag") for i, k in enumerate(_KOPPEN["rekening"])],
}
_VERVOLG = {"transacties": ("product", "order id"), "rekening": ("product", "omschrijving", "order id")}


def degiro(inhoud: bytes):
    """Het soort overzicht en zijn bronregels. ValueError met de uitleg voor de belegger als het bestand geen ondersteund overzicht is."""
    try:
        gelezen = rijen(inhoud.decode("utf-8-sig"), ",")
    except (UnicodeDecodeError, csv.Error):
        raise ValueError(f"Dit bestand is niet als CSV te lezen. {_GEVRAAGD}") from None
    kop = koppen(gelezen[0][2]) if gelezen else []
    if tuple(kop[:len(_PORTEFEUILLE)]) == _PORTEFEUILLE and not any(kop[len(_PORTEFEUILLE):]):
        if not (regels := [_positie(*rij) for rij in gelezen[1:] if any(rij[2])]):
            raise ValueError("Dit portefeuilleoverzicht bevat geen regels.")
        # Het bestand noemt zijn peildatum niet.
        return {"overzicht": "portefeuille", "kenmerk": None, "datum": None, "regels": regels}
    soort = next((naam for naam, vast in _KOPPEN.items() if tuple(kop[:len(vast)]) == vast and not any(kop[len(vast):])), None)
    if not soort:
        raise ValueError(f"AIMM herkent de kolommen van dit bestand niet als een overzicht van DEGIRO. {_GEVRAAGD}")
    velden, regels = _VELDEN[soort], []
    for van, tot, rij in gelezen[1:]:
        if not any(rij):
            continue
        cel = dict(zip(velden, [*rij[:len(velden)], *[""] * (len(velden) - len(rij))]))
        rest = "".join(rij[len(velden):])
        if rest and not cel["order id"]:  # een kop met een lege laatste kolom zet de orderreferentie daarin
            cel["order id"], rest = rest, ""
        heel = len(rij) >= len(velden) and not rest
        # DEGIRO breekt een lange naam, omschrijving of orderreferentie af op een volgende regel, die verder leeg is.
        if regels and heel and all(k in _VERVOLG[soort] for k, waarde in cel.items() if waarde):
            vorige = regels[-1]
            for k in _VERVOLG[soort]:
                vorige["cel"][k] = ("" if k == "order id" else " ").join(filter(None, (vorige["cel"][k], cel[k])))
            vorige["tot"] = tot
            continue
        regels.append({"van": van, "tot": tot, "cel": cel, "heel": heel})
    if not regels:
        raise ValueError(f"Dit overzicht bevat geen regels. {_GEVRAAGD}")
    return {"overzicht": soort, "kenmerk": None, "regels": [_regel(soort, **r) for r in regels]}


def _stukken(aantal, koers, lokaal):
    """Het aantal in een positie. Noemt de regel ook een koers en een lokale waarde, dan moeten de drie samen kloppen; zo blijkt ook wat 1.500 betekent.
    De waarde in euro telt niet mee: bij een andere valuta hoort daar een wisselkoers bij die de bron niet noemt."""
    mogelijk, koersen, waarden = _getallen(aantal), _getallen(koers), [w for cel in lokaal for w in _getallen(cel)]
    if mogelijk and koersen and waarden:
        # De slotkoers is afgerond op minstens twee decimalen en de waarde op twee.
        mogelijk = [q for q in mogelijk if any(abs(q * k - w) <= abs(q) * Decimal("0.005") + Decimal("0.02") for k, w in product(koersen, waarden))]
        if not mogelijk:
            raise Onleesbaar(f"Het aantal “{aantal}” maal de slotkoers komt niet uit op de lokale waarde.")
    q = mogelijk[0] if len(mogelijk) == 1 else _getal(aantal, "Het aantal")
    if q <= 0:
        raise Onleesbaar(f"Het aantal “{aantal}” is geen positie in stukken.")
    return q


def _positie(van, tot, rij):
    """Wat er van één product in portefeuille is. De koers en de waarde zijn geen aankoopprijs en gaan niet mee."""
    naam, isin, aantal, koers, *lokaal = [*rij, *[""] * (len(_PORTEFEUILLE) - len(rij))]
    regel = bronregel("portefeuille", van, tot, "positie", rij, product=naam or None)
    if naam.upper().startswith("CASH & CASH FUND") and not isin and not aantal:
        return {**regel, "betekenis": "geld", "omschrijving": "Kasregel"}
    try:
        regel["isin"] = _isin(isin)
        if len(rij) < len(_PORTEFEUILLE) or any(rij[len(_PORTEFEUILLE):]):
            raise Onleesbaar("Deze regel heeft een ander aantal kolommen dan de kop.")
        regel["aantal"] = str(_stukken(aantal, koers, lokaal[:2]))
    except Onleesbaar as fout:
        regel["gebrek"] = str(fout)
    return regel


def _regel(soort, van, tot, cel, heel):
    # Productnaam en saldo horen niet bij de identiteit: DEGIRO kan een naam later wijzigen.
    regel = bronregel(soort, van, tot, "stukmutatie" if soort == "transacties" else "onbekend", [waarde for k, waarde in cel.items() if k not in ("product", "saldo", "saldobedrag")],
                      product=cel["product"] or None, beurs=cel.get("beurs") or None, uitvoeringsplaats=cel.get("uitvoeringsplaats") or None, order=cel["order id"] or None)
    try:
        if not heel:
            raise Onleesbaar("Deze regel heeft een ander aantal kolommen dan de kop.")
        (_transactie if soort == "transacties" else _mutatie)(cel, regel)
    except Onleesbaar as fout:
        regel["gebrek"] = str(fout)
    return regel
