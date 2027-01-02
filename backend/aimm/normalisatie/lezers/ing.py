"""De Nederlandse CSV-exports van een ING-beleggingsrekening: Beleggingstransacties, Geldtransacties en het portefeuilleoverzicht. De waargenomen
indeling staat in docs/onderzoek/ing-csv-bronproef.md.

Geen van beide transactie-exports noemt een ISIN of de eigen rekening. Een regel houdt daarom de naam zoals ING die schrijft (`product`) en `zonder_isin`; welk aandeel
het is, beslist de belegger. `afrekening` zijn de velden die een boeking in beide exports gemeen heeft. `richting` is koop of verkoop zoals een
geldregel die noemt; een regel met een aantal heeft haar richting in het teken daarvan."""

import csv
import re
from decimal import Decimal

from ...noteringen import geldig_isin
from .brokercsv import Onbekend, Onleesbaar, bronregel, datum, koppen, rijen, valuta

_BEGIN = ("datum", "naam", "aantal", "type", "waarde valuta", "waarde", "gerealiseerd rendement valuta", "gerealiseerd rendement", "koers valuta", "koers", "wisselkoers", "nummer", "via",
          "transactiedatum", "valutadatum", "boekdatum", "afwikkelingsdatum", "orderbedrag valuta", "orderbedrag", "ing kosten valuta", "ing kosten", "belasting valuta", "belasting")
_EIND = ("notabedrag valuta", "notabedrag", "rente methode", "rentedagen", "opgelopen rente valuta", "opgelopen rente")
_GELDKOPPEN = ("datum", "omschrijving", "rekeningtype", "valuta", "bedrag", "tegenrekening", "transactienummer", "waarderingsdatum", "ing kosten valuta", "ing kosten", "belasting valuta", "belasting")
# Per kop het overzicht en de namen van de velden. Het tweede belastingpaar heeft in de bron dezelfde valutakop als het eerste.
_TWEEDE = ("bronbelasting valuta", "bronbelasting")
_INDELINGEN = {(*_BEGIN, *_EIND): ("beleggingen", (*_BEGIN, *_EIND)), _GELDKOPPEN: ("geld", _GELDKOPPEN),
               **{(*_BEGIN, "belasting valuta", kop, *_EIND): ("beleggingen", (*_BEGIN, *_TWEEDE, *_EIND)) for kop in ("bronbelasting", "bronbelasting american")}}
_GEVRAAGD = "Kies de export Beleggingen of Geld uit het transactieoverzicht, of het portefeuilleoverzicht van je ING-beleggingsrekening, als Nederlandstalige CSV."
# De kop van de posities staat onder een inleiding met persoonlijke gegevens. Alleen wat eronder staat, wordt gelezen.
_POSITIEKOP = re.compile(r"\ufeff?\s*naam\s*;\s*isin\s*;\s*type\s*;\s*aantal\s*\(.*", re.I)

# Alleen deze soorten zijn bewezen. Een andere soort met een aantal kan stukken wijzigen en blijft open.
_SOORTEN = {"effecten koop": "uitvoering", "effecten verkoop": "uitvoering", "deponering effecten": "stukmutatie", "overboeking effecten buiten ing": "stukmutatie",
            "uitkeren": "uitkering", "toekennen uitkering": "recht"}
_MUTATIES = {"deponering effecten": "deponering", "overboeking effecten buiten ing": "overboeking"}
_MET_GELD = {"effecten koop": "afrekening", "effecten verkoop": "afrekening", "uitkeren": "nettobijschrijving"}
_ALGEMEEN = re.compile(r"\b(kosten|rente|storting|opname|overboeking|overschrijving|tarief|fee)\b", re.I)
_OVER_EFFECTEN = re.compile(r"\b(effecten|dividend\w*|uitkering\w*|belasting|claim\w*|coupon\w*)\b", re.I)

# Wat ING in een geldregel na het type en de naam zet: een bedrag met zijn munt, en bij een uitkering een vaste toelichting. Alleen deze vorm is waargenomen.
_SLOT = re.compile(r"\s+\d+\.\d+ (EUR|USD)( CA: Toekennen/Uitkeren Coupon/ ?Dividenden)?$", re.I)


def _datum(cel, wat):
    if dag := re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", cel):
        cel = f"{int(dag[1]):02}-{int(dag[2]):02}-{dag[3]}"
    return datum(cel, wat)


def _getal(cel, wat):
    """ING schrijft een decimale komma; een punt groepeert duizendtallen."""
    if not re.fullmatch(r"[-+]?(\d+|\d{1,3}(\.\d{3})+)(,\d+)?", cel):
        raise Onleesbaar(f"{wat} “{cel}” is geen leesbaar getal." if cel else f"{wat} ontbreekt.")
    return Decimal(cel.replace(".", "").replace(",", "."))


def _bedrag(cel, kop):
    """Het bedrag en zijn valuta, of None als de bron er geen noemt."""
    if not cel[kop] or not (bedrag := _getal(cel[kop], f"Het bedrag bij {kop.capitalize()}")):
        return None
    return bedrag, valuta(cel[f"{kop} valuta"])


def _inhoudingen(cel):
    """De belasting en de kosten, elk eenmaal. De bron kan dezelfde belasting in twee paren noemen."""
    belasting, tweede = _bedrag(cel, "belasting"), _bedrag(cel, "bronbelasting") if "bronbelasting" in cel else None
    if belasting and tweede and (abs(belasting[0]), belasting[1]) != (abs(tweede[0]), tweede[1]):
        raise Onleesbaar("De twee belastingbedragen zijn niet gelijk.")
    return belasting or tweede, _bedrag(cel, "ing kosten")


def _post(naam, bedrag, soort="kosten", teken=1):
    return {"naam": naam, "soort": soort, "bedrag": str(teken * abs(bedrag[0])), "valuta": bedrag[1]}


def _afrekening(soort, boekdatum, valutadatum, bedrag, cel):
    """Waaraan de twee kanten van één boeking elkaar herkennen, of None als dat niet te lezen is."""
    try:
        if not bedrag:
            return None
        inhoudingen = [b and [str(abs(b[0]).normalize()), b[1]] for b in _inhoudingen(cel)]
        return {"soort": soort, "boekdatum": _datum(boekdatum, "De boekdatum"), "valutadatum": _datum(valutadatum, "De valutadatum"), "bedrag": str(bedrag[0]), "valuta": bedrag[1], "inhoudingen": inhoudingen}
    except Onleesbaar:
        return None


def _lees(lees):
    try:
        return lees()
    except Onleesbaar:
        return None


# De bedragen van een regel zoals zij in het detail heten.
_BEDRAGEN = {"waarde": "Waarde", "notabedrag": "Notabedrag", "orderbedrag": "Orderbedrag", "opgelopen rente": "Opgelopen rente", "ing kosten": "ING kosten", "belasting": "Belasting",
             "bronbelasting": "Bronbelasting"}
_AFWIKKELING = ("waarde", "notabedrag", "orderbedrag", "opgelopen rente")


def _geldcomponent(cel):
    """Elk bedrag dat de regel naast de stukken of het geld noemt, of None als er een niet te lezen is. Een lege cel ontbreekt; een nul staat erbij,
    ook zonder valuta. ING schrijft nota en order zonder teken. Zij horen bij de waarde en noemen die in `hoort_bij`. Het gerealiseerd rendement is
    een uitkomst en geen bedrag van de afwikkeling."""
    def deel(kop, naam):
        bedrag = _getal(cel[kop], f"Het bedrag bij {naam}")
        munt = valuta(cel[f"{kop} valuta"]) if bedrag or cel[f"{kop} valuta"] else None
        return {"naam": naam, "bedrag": str(bedrag if kop in _AFWIKKELING else -abs(bedrag)), "valuta": munt, "hoort_bij": "Waarde" if kop in ("notabedrag", "orderbedrag") else None}
    return _lees(lambda: [deel(kop, naam) for kop, naam in _BEDRAGEN.items() if cel.get(kop)])


def _uitkering(cel, regel):
    """Het bruto bedrag staat alleen vast als twee gegevens in de regel erop uitkomen. Alleen een inhouding bewijst dat het een dividend is."""
    belasting, kosten = _inhoudingen(cel)
    nota, order, waarde = _bedrag(cel, "notabedrag"), _bedrag(cel, "orderbedrag"), _bedrag(cel, "waarde")
    mogelijk = [(abs(order[0]), order[1], Decimal("0.01"))] if order else []
    if cel["aantal"] and cel["koers"]:
        aantal, koers = abs(_getal(cel["aantal"], "Het aantal")), _getal(cel["koers"], "De koers")
        # De uitkering per stuk is hoogstens afgerond op vier decimalen.
        mogelijk.append((aantal * koers, valuta(cel["koers valuta"]), aantal * Decimal("0.00005") + Decimal("0.01")))
    if nota and waarde and all(b[1] == nota[1] for b in (belasting, kosten) if b):
        bruto = abs(nota[0]) + sum(abs(b[0]) for b in (belasting, kosten) if b), nota[1]
        bewezen = any(munt == bruto[1] and abs(bedrag - bruto[0]) <= marge for bedrag, munt, marge in mogelijk)
    else:
        bruto, bewezen = None, False
    if not bewezen and len(mogelijk) == 2 and not (bruto and any(munt == bruto[1] for _, munt, _ in mogelijk)):
        # Een uitkering in een andere valuta dan de nota: het orderbedrag is het aantal maal de uitkering per stuk.
        (bedrag, munt, _), (product, andere, marge) = mogelijk
        bruto, bewezen = (bedrag, munt), munt == andere and abs(bedrag - product) <= marge
    if not bewezen or not waarde:
        raise Onleesbaar("Het bruto bedrag staat niet afzonderlijk vast: orderbedrag, inhouding en nota sluiten niet op elkaar aan.")
    teken = -1 if waarde[0] < 0 else 1
    regel.update(betekenis="dividend" if belasting else "uitkering", bedrag=str(teken * bruto[0]), valuta=bruto[1],
                 kosten=[*([_post("Dividendbelasting", belasting, "dividendbelasting", teken)] if belasting else []), *([_post("ING kosten", kosten)] if kosten else [])])


def _belegging(cel, regel):
    soort = " ".join(cel["type"].lower().split())
    aantal = _lees(lambda: _getal(cel["aantal"], "Het aantal"))
    regel["betekenis"] = betekenis = _SOORTEN.get(soort) or ("onbekend" if aantal == 0 or not cel["aantal"] else "stukmutatie")
    if betekenis == "recht":
        # Een recht op een uitkering is geen aandeel. Het aantal staat er alleen ter herkenning.
        regel["datum"] = _lees(lambda: _datum(cel["boekdatum"], "De boekdatum"))
        regel["omschrijving"] = f"{cel['type']} · {cel['aantal'] or 'aantal onbekend'}"
        return
    # Elke leesbare datum blijft staan, ook als een ander veld de regel onvolledig maakt.
    hoofddag = "boekdatum" if betekenis == "uitkering" else "transactiedatum"
    regel.update(datum=_lees(lambda: _datum(cel[hoofddag], "De datum")), valutadatum=_lees(lambda: _datum(cel["valutadatum"], "De valutadatum")))
    if betekenis in ("stukmutatie", "onbekend"):
        # Wat geen bewezen soort is, kan ook geld kosten of opleveren. Dat hoort zichtbaar bij de regel.
        regel.update(mutatiesoort=_MUTATIES.get(soort, "onbekend"), geld=_geldcomponent(cel), boekdatum=_lees(lambda: _datum(cel["boekdatum"], "De boekdatum")))
    if betekenis == "onbekend" and (waarde := _lees(lambda: _bedrag(cel, "waarde"))):
        regel.update(bedrag=str(waarde[0]), valuta=waarde[1])
    if soort in _MET_GELD:
        regel["afrekening"] = _afrekening(soort, cel["boekdatum"], cel["valutadatum"], _lees(lambda: _bedrag(cel, "waarde")), cel)
    if not regel["product"]:
        raise Onleesbaar("De naam ontbreekt.")
    regel["datum"] = _datum(cel[hoofddag], f"De {hoofddag}")
    if betekenis == "uitkering":
        return _uitkering(cel, regel)
    if betekenis == "onbekend":
        return
    aantal = _getal(cel["aantal"], "Het aantal")
    if not aantal:
        raise Onleesbaar("Het aantal is nul.")
    regel["aantal"] = str(aantal)
    if betekenis == "stukmutatie":
        return
    if (aantal > 0) != (soort == "effecten koop"):
        regel["aantal"] = None
        raise Onleesbaar(f"Het aantal “{cel['aantal']}” past niet bij {cel['type']}.")
    koers = _getal(cel["koers"], "De koers")
    if koers < 0:
        raise Onleesbaar("De koers is negatief.")
    regel.update(koers=str(koers), valuta=valuta(cel["koers valuta"]))
    # Onduidelijke kosten maken het aantal stukken niet onzeker.
    try:
        belasting, kosten = _inhoudingen(cel)
        regel["kosten"] = [_post(naam, bedrag) for naam, bedrag in (("ING kosten", kosten), ("Belasting", belasting)) if bedrag]
    except Onleesbaar as fout:
        regel["let_op"] = f"Zonder kosten overgenomen. {fout}"


def _geld(cel, regel):
    tekst = regel["omschrijving"]
    # De toelichting achteraan noemt ook “Uitkeren”. Alleen het type en de naam zeggen om welke soort het gaat.
    regel["type_en_naam"] = _SLOT.sub("", tekst)
    soort = next((s for s in _MET_GELD if re.search(rf"\b{s}\b", regel["type_en_naam"], re.I)), None)
    regel["betekenis"] = _MET_GELD[soort] if soort else "onbekend" if _OVER_EFFECTEN.search(tekst) and not _ALGEMEEN.search(tekst) else "geld"
    regel["datum"] = _lees(lambda: _datum(cel["datum"], "De datum"))
    if not soort:
        regel.update(valutadatum=_lees(lambda: _datum(cel["waarderingsdatum"], "De waarderingsdatum")), geld=_geldcomponent(cel))
    bedrag = _lees(lambda: (_getal(cel["bedrag"], "Het bedrag"), valuta(cel["valuta"])))
    if bedrag:
        regel.update(bedrag=str(bedrag[0]), valuta=bedrag[1])
    if soort:
        # Een koop waarvoor geld binnenkomt, kan een tegenboeking zijn. Een verkoop kan door de kosten geld kosten en blijft een verkoop.
        regel["richting"] = "verkoop" if soort == "effecten verkoop" else "koop" if soort == "effecten koop" and bedrag and bedrag[0] < 0 else None
        regel["product"] = re.sub(rf"\b{soort}\b", " ", tekst, count=1, flags=re.I).strip(" :;,.-–") or None
        regel["afrekening"] = _afrekening(soort, cel["datum"], cel["waarderingsdatum"], bedrag, cel)
        if not regel["afrekening"]:
            raise Onleesbaar("De datum, het bedrag, de kosten of de belasting van deze afrekening zijn niet te lezen.")


def _tekst(inhoud):
    if inhoud.startswith((b"\xff\xfe", b"\xfe\xff")):
        return inhoud.decode("utf-16")
    return inhoud.decode("utf-16-le" if inhoud[1:2] == b"\0" else "utf-8-sig")


def _portefeuille(tekst):
    """Het portefeuilleoverzicht, of None als dit een ander bestand is. De tabel eindigt bij de eerste lege regel. De dag staat in de kop."""
    lijnen = tekst.splitlines()
    begin = [n for n, lijn in enumerate(lijnen) if _POSITIEKOP.fullmatch(lijn.replace('"', ""))]
    if not begin:
        return None
    if len(begin) > 1:
        raise ValueError("Dit portefeuilleoverzicht bevat meer dan één tabel met posities.")
    eind = next((n for n in range(begin[0], len(lijnen)) if not lijnen[n].strip("; \t")), len(lijnen))
    (_, _, kop), *posities = rijen("\n".join(lijnen[begin[0]:eind]), ";")
    dagen = {dag for cel in kop for dag in re.findall(r"\(\s*(\d\d-\d\d-\d{4})\s*\)", cel)}
    if len(dagen) != 1:
        raise ValueError("De kop van dit portefeuilleoverzicht noemt niet één peildatum.")
    dag = datum(dagen.pop(), "De peildatum")
    if not posities:
        raise ValueError("Dit portefeuilleoverzicht bevat geen regels.")
    return {"overzicht": "portefeuille", "kenmerk": None, "datum": dag, "regels": [_positie(begin[0] + van, begin[0] + tot, rij, len(kop)) for van, tot, rij in posities]}


def _positie(van, tot, rij, breedte):
    """Wat er van één product in portefeuille is. De koers en de waarde zijn geen aankoopprijs en gaan niet mee."""
    naam, isin, soort, aantal = [*rij, *[""] * 4][:4]
    regel = bronregel("portefeuille", van, tot, "positie", rij, product=naam or None, omschrijving=soort or None)
    # Een recht en een regel met dividend of coupons zijn geen stukken, ook als zij naar het aandeel heten.
    if isin == soort == "-" or soort.lower() == "dividenden en coupons":
        return {**regel, "betekenis": "recht"}
    try:
        if not geldig_isin(isin):
            raise Onleesbaar(f"Het ISIN “{isin}” klopt niet." if isin else "Het ISIN ontbreekt.")
        regel["isin"] = geldig_isin(isin)
        # De laatste kop is leeg; een regel zonder puntkomma aan het eind is dan nog volledig.
        if len(rij) < breedte - 1 or any(rij[breedte:]):
            raise Onleesbaar("Deze regel heeft een ander aantal kolommen dan de kop.")
        if soort.lower() != "aandelen":
            raise Onleesbaar(f"AIMM neemt alleen regels met type Aandelen over, niet “{soort}”.")
        if (q := _getal(aantal, "Het aantal")) <= 0:
            raise Onleesbaar(f"Het aantal “{aantal}” is geen positie in stukken.")
        regel["aantal"] = str(q)
    except Onleesbaar as fout:
        regel["gebrek"] = str(fout)
    return regel


def ing(inhoud: bytes):
    """Het soort overzicht en zijn bronregels. ValueError met de uitleg voor de belegger als het bestand geen ondersteunde export is."""
    try:
        tekst = _tekst(inhoud)
        if portefeuille := _portefeuille(tekst):
            return portefeuille
        kopregel = tekst.partition("\n")[0]
        gelezen = rijen(tekst, ";" if ";" in kopregel else ",")
    except (UnicodeDecodeError, csv.Error):
        raise Onbekend(f"Dit bestand is niet als CSV te lezen. {_GEVRAAGD}") from None
    kop = koppen(gelezen[0][2]) if gelezen else []
    while kop and not kop[-1]:
        kop.pop()
    if tuple(kop) not in _INDELINGEN:
        if "af bij" in kop:
            raise ValueError(f"Dit is een overzicht van een betaalrekening. Dat noemt geen aantallen of aandelen. {_GEVRAAGD}")
        raise Onbekend(f"AIMM herkent de kolommen van dit bestand niet als een export van ING. {_GEVRAAGD}")
    overzicht, velden = _INDELINGEN[tuple(kop)]
    return {"overzicht": overzicht, "kenmerk": None, "regels": [_regel(overzicht, velden, *rij) for rij in gelezen[1:] if any(rij[2])]}


def _regel(overzicht, velden, van, tot, rij):
    cel = dict(zip(velden, [*rij[:len(velden)], *[""] * (len(velden) - len(rij))]))
    # Een kortere export mist het tweede belastingpaar. Het hoort alleen bij de identiteit als het iets anders zegt dan het eerste.
    extra = [cel.get(k, "") for k in _TWEEDE]
    identiteit = [waarde for k, waarde in cel.items() if k not in _TWEEDE] + (extra if extra[1] and extra != [cel["belasting valuta"], cel["belasting"]] else [])
    regel = bronregel(overzicht, van, tot, "stukmutatie" if overzicht == "beleggingen" else "onbekend", identiteit, zonder_isin=True, afrekening=None, richting=None, let_op=None,
                      product=cel.get("naam") or None, omschrijving=cel["type" if overzicht == "beleggingen" else "omschrijving"] or None,
                      nummer=cel["nummer" if overzicht == "beleggingen" else "transactienummer"] or None)
    regel["omschrijving"] = " ".join((regel["omschrijving"] or "").split())
    # ING kiest de regels van een export op deze kolom. De transactiedatum kan in een eerdere periode vallen.
    regel["boekingsdag"] = _lees(lambda: _datum(cel["datum"], "De datum"))
    try:
        if len(rij) < len(velden) or any(rij[len(velden):]):
            raise Onleesbaar("Deze regel heeft een ander aantal kolommen dan de kop.")
        (_belegging if overzicht == "beleggingen" else _geld)(cel, regel)
    except Onleesbaar as fout:
        regel["gebrek"] = str(fout)
    return regel
