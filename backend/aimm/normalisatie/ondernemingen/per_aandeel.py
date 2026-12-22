"""De winst per aandeel en het aantal aandelen, rechtstreeks uit de publicatie.

De verwaterde winst per aandeel van het laatste boekjaar en van het jaar ervoor komt uit dezelfde publicatie en
onder hetzelfde begrip, zodat beide jaren op dezelfde basis staan. Per jaar staat elk bedrag bij de soort aandelen
waarvoor de publicatie het meldt; `alle` betekent zonder uitsplitsing. Welke soort telt, beslist de analyse.

Het aantal aandelen komt met het bewijs of alleen gewone aandelen uitstaan: bij SEC het voorblad en de stand van
de preferente aandelen, bij ESEF een volledig gelezen zin in het tekstblok over het aandelenkapitaal. Zonder dat
bewijs blijft `enige_soort` open.
"""

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from .. import koppeltabellen
from ..lezers import identificatie as eodhd_lezer
from ..lezers.sec import regels, voorblad
from ..lezers.toelichting import enige_soort
from ..lezers.xbrl import DEI, US_GAAP, boekjaar, lokale_naam, per_aandeel, samengesteld, valuta
from ..xbrl import jaarperiode

_IFRS = koppeltabellen.ifrs("ondernemingen")["per_aandeel"]
_US = koppeltabellen.us_gaap("ondernemingen")["per_aandeel"]
TOELICHTING = _IFRS["aandelenkapitaal"]
_SOORTEN = {_IFRS["gewoon"]: "gewoon", _IFRS["preferent"]: "preferent"}
_JAARVERSLAG = {"10-K", "10-K/A"}
_VERSLAG = _JAARVERSLAG | {"10-Q", "10-Q/A"}


def _dag_ervoor(start):
    return (date.fromisoformat(start) - timedelta(days=1)).isoformat()


def _getal(waarde):
    try:
        getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
    except InvalidOperation:
        return None
    return getal if getal is not None and getal.is_finite() else None


def _winst(opgaven, eind, begrippen, controle):
    """Kies het begrip en beide jaren. `opgaven` zijn (begrip, start, eind, valuta, soort, waarde, feit)."""
    jaar = boekjaar(date.fromisoformat(eind))
    open_ = {"boekjaar": jaar, "eind": eind}
    for voortgezet, groep in enumerate((begrippen["winst"], begrippen["winst_voortgezet"])):
        for begrip in groep:
            laatste = [o for o in opgaven if o[0] == begrip and o[2] == eind]
            if not laatste:
                continue
            if len({(o[1], o[3]) for o in laatste}) > 1:
                return {**open_, "reden": f"De winst per aandeel over {jaar} staat in meer dan één periode of valuta."}
            start, munt = laatste[0][1], laatste[0][3]
            vorige = [o for o in opgaven if o[0] == begrip and o[2] == _dag_ervoor(start) and o[3] == munt]
            jaren = [{"jaar": jaar, "bedragen": _per_soort(laatste)}]
            if vorige:
                jaren.append({"jaar": boekjaar(date.fromisoformat(vorige[0][2])), "bedragen": _per_soort(vorige)})
            return {**open_, "valuta": munt, "voortgezet": bool(voortgezet), "jaren": jaren, **controle(laatste)}
    return {**open_, "reden": f"Het jaarverslag over {jaar} meldt geen verwaterde winst per aandeel als XBRL-bedrag."}


def _per_soort(opgaven):
    uit = {}
    for *_, soort, waarde, feit in opgaven:
        uit.setdefault(soort, []).append((waarde, feit))
    return {soort: {"waarde": str(waarden[0][0]), "feit": waarden[0][1]}
            if len({w for w, _ in waarden}) == 1 and waarden[0][0] is not None
            else {"waarde": None, "reden": "De publicatie meldt tegenstrijdige bedragen per aandeel."}
            for soort, waarden in uit.items()}


def _feit(bron, referentie, publicatie, bekend_op, periode, begrip, waarde, eenheid, id=None):
    start, eind = periode
    _, _, link, reden = bron.feit(referentie, start, eind, eenheid, begrip, blok=id)
    feit = {"begrip": begrip, "naam": bron.naam(referentie, begrip), "start": start or None, "eind": eind,
            "eenheid": eenheid, "waarde": str(waarde), "referentie": referentie, "publicatie": publicatie,
            "bekend_op": bekend_op, "link": link, "link_reden": reden}
    if regel := bron.regel(begrip):
        feit["regel"] = regel
    return feit


# ---------------------------------------------------------------- ESEF


def esef(publicaties, feiten, toelichtingen, bron, bestanden):
    """Uit de publicatie(s) over het laatste boekjaar. `feiten`: per publicatie de feiten in valuta per aandeel."""
    eind = max(p.verslagperiode for p in publicaties)
    recent = sorted((p for p in publicaties if p.verslagperiode == eind), key=lambda p: p.referentie)
    per_feit = {}
    opgaven = []
    for pub in recent:
        for f in feiten.get(pub, ()):
            if not valuta(f.valuta_per_aandeel) or f.periode is None or not f.uitsplitsing.keys() <= {_IFRS["soortas"]}:
                continue
            start, dag = f.periode
            if not start or not jaarperiode(start, dag):
                continue
            lid = next(iter(f.uitsplitsing.values()), None)
            soort = "alle" if not f.uitsplitsing else _SOORTEN.get(lid, "onbekend")
            waarde, dag = _getal(f.waarde), dag.isoformat()
            feit = _feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start, dag), f.begrip, f.waarde,
                         f.valuta_per_aandeel, f.id)
            per_feit[id(feit)] = pub
            opgaven.append((f.begrip, start, dag, f.valuta_per_aandeel, soort, waarde, feit))

    def controle(laatste):
        # Alleen als elke opgave gedateerd is, staat vast wanneer de publicatie verscheen.
        gebruikt = {per_feit[id(o[-1])] for o in laatste}
        if all(p.gepubliceerd and not p.ook_ongedateerd for p in gebruikt):
            return {"controle_vanaf": min(p.gepubliceerd for p in gebruikt)[:10], "controle_soort": "publicatie"}
        return {"controle_vanaf": eind, "controle_soort": "boekjaareinde"}

    winst = _winst(opgaven, eind, _IFRS, controle)
    gesplitst = {s for j in winst.get("jaren", ()) for s in j["bedragen"]} - {"alle"}
    return {"winst": winst, "aantal": {**_eodhd(bestanden["EODHD"]), "enige_soort": _uit_tekstblok(
        recent, toelichtingen, bron, boekjaar(date.fromisoformat(eind)), gesplitst)}}


def _uit_tekstblok(publicaties, toelichtingen, bron, jaar, gesplitst):
    if len(gesplitst) > 1:
        return {"stand": "meer", "reden": f"Het jaarverslag over {jaar} meldt winst per aandeel voor meer soorten aandelen.",
                "bronnen": []}
    blokken = [(pub, *blok) for pub in publicaties for blok in toelichtingen.get(pub, ())]
    gelezen = []
    for pub, blok, taal, html in blokken:
        _, _, link, _ = bron.feit(pub.referentie, None, pub.verslagperiode, None, TOELICHTING, blok=blok)
        gelezen.append({"naam": "Tekstblok over het aandelenkapitaal", "begrip": TOELICHTING,
                        "referentie": pub.referentie, "datum": pub.verslagperiode, "link": link})
        if zin := enige_soort(html, taal):
            return {"stand": "bewezen", "bronnen": [{**gelezen[-1], "citaat": zin}]}
    if not blokken:
        return {"stand": "open", "bronnen": [],
                "reden": f"Het jaarverslag over {jaar} bevat geen tekstblok over het aandelenkapitaal."}
    return {"stand": "open", "bronnen": gelezen,
            "reden": f"Het tekstblok over het aandelenkapitaal in het jaarverslag over {jaar} zegt niet uitdrukkelijk "
                     "dat er alleen gewone aandelen uitstaan."}


def _eodhd(bestand):
    """Het aantal bij EODHD met zijn controlecijfer. Het hoort bij het effect waarvoor de levering is opgehaald."""
    algemeen = eodhd_lezer.eodhd(bestand.inhoud)
    isin = algemeen and algemeen.isin
    try:
        aantal, kwartaal = eodhd_lezer.aandelen(bestand.inhoud)
    except (AttributeError, TypeError, ValueError):
        aantal = kwartaal = None
    return {"bron": "EODHD", "isin": isin if isinstance(isin, str) else None,
            "opgehaald_op": bestand.opgehaald_op.isoformat(), "waarde": aantal and str(aantal),
            "controle": kwartaal and {"datum": kwartaal[0], "waarde": str(kwartaal[1])}}


# ---------------------------------------------------------------- SEC


def sec(feiten, alle, bestanden, bron):
    """Uit het laatste 10-K. `feiten`: de us-gaap-feiten met een vastgestelde grondslag, `alle`: elke taxonomie."""
    jaarfeiten = [(tag, eenheid, r) for tag, eenheid, r in regels(feiten)
                  if r.get("form") in _JAARVERSLAG and r.get("start") and r["end"] <= r["filed"]
                  and jaarperiode(r["start"], date.fromisoformat(r["end"]))]
    if not jaarfeiten:
        return None
    eind = max(r["end"] for _, _, r in jaarfeiten)
    begrippen = {*_US["winst"], *_US["winst_voortgezet"]}
    gemeld = [(samengesteld(US_GAAP, tag), munt, r) for tag, eenheid, r in jaarfeiten
              if samengesteld(US_GAAP, tag) in begrippen and (munt := per_aandeel(eenheid))]
    nummer = max(((r["filed"], r["accn"]) for _, _, r in gemeld if r["end"] == eind), default=(None, None))[1]
    opgaven = [(begrip, r["start"], r["end"], munt, "alle", _getal(r.get("val")),
                _feit(bron, nummer, r["filed"], r["filed"], (r["start"], r["end"]), begrip, r.get("val"), munt))
               for begrip, munt, r in gemeld if r["accn"] == nummer]
    winst = _winst(opgaven, eind, _US, lambda laatste: {
        "controle_vanaf": laatste[0][-1]["publicatie"], "controle_soort": "publicatie"})
    return {"winst": winst, "aantal": _voorblad(alle, bestanden, bron)}


def _voorblad(alle, bestanden, bron):
    """Het totaal op het voorblad van de nieuwste verslagen, en het bewijs dat alleen die soort uitstaat."""
    def feit(begrip, r, eenheid):
        return _feit(bron, r["accn"], r["filed"], r["filed"], (None, r["end"]), begrip, r["val"], eenheid)

    verslagen = {(r["filed"], r["accn"]): r["form"] for groep in alle.values() for _, _, r in regels(groep)
                 if r.get("form") in _VERSLAG}
    nieuwste = max(verslagen)
    jaarverslag = max((v for v, vorm in verslagen.items() if vorm in _JAARVERSLAG), default=None)
    begrip = _US["uitstaand"]
    gemeld = sorted(((r["filed"], r["end"], r["accn"], r) for tag, _, r in regels(alle.get(DEI, {}))
                     if samengesteld(DEI, tag) == begrip and r.get("form") in _VERSLAG and _getal(r.get("val"))),
                    key=lambda g: g[:3])
    opgaven = [{"waarde": str(r["val"]), "peildatum": eind, "feit": feit(begrip, r, "aandelen")}
               for _, eind, _, r in gemeld[-4:]]
    uit = {"bron": "SEC", "opgaven": opgaven}

    # Het voorblad noemt het aantal van elke soort gewone aandelen. Een totaal zonder uitsplitsing is er één.
    leden = _soorten_op_voorblad(bestanden, jaarverslag)
    if leden and any(leden):
        return {**uit, "enige_soort": {"stand": "meer", "bronnen": [],
                "reden": "Het voorblad van het laatste 10-K meldt het aantal per soort aandelen."}}
    if not gemeld or gemeld[-1][0] < nieuwste[0]:
        return {**uit, "enige_soort": {"stand": "open", "bronnen": [],
                "reden": "Het voorblad van het nieuwste SEC-verslag meldt geen totaal aantal aandelen."}}
    bronnen = [{"naam": f"Voorblad {gemeld[-1][3]['form']}: één totaal, zonder uitsplitsing naar soort", **opgaven[-1]["feit"]}]
    if not leden:
        return {**uit, "enige_soort": {"stand": "open", "bronnen": bronnen,
                "reden": "Het voorblad van het laatste 10-K ontbreekt in de levering of noemt geen aantal."}}

    # Een later verslag met preferente aandelen gaat voor; zonder opgave sinds het laatste 10-K blijft het open.
    preferent = [(r["end"], r["filed"], samengesteld(US_GAAP, tag), eenheid, r)
                 for tag, eenheid, r in regels(alle.get(US_GAAP, {}))
                 if samengesteld(US_GAAP, tag) in _US["preferente_aandelen"] and r.get("form") in _VERSLAG
                 and r["filed"] >= jaarverslag[0]]
    stand = max((p[0] for p in preferent), default=None)
    laatste = [p for p in preferent if p[0] == stand]
    if not laatste:
        return {**uit, "enige_soort": {"stand": "open", "bronnen": bronnen,
                "reden": "De SEC-verslagen melden niet of er preferente aandelen uitstaan."}}
    bronnen += [{"naam": f"Stand van de preferente aandelen: {r['val']}", **feit(tag, r, eenheid)}
                for *_, tag, eenheid, r in sorted(laatste, key=lambda p: p[1:3])[-1:]]
    if any(p[-1]["val"] != 0 for p in laatste):
        return {**uit, "enige_soort": {"stand": "meer", "bronnen": bronnen,
                "reden": "De SEC-verslagen melden ook preferente aandelen."}}
    return {**uit, "enige_soort": {"stand": "bewezen", "bronnen": bronnen}}


def _soorten_op_voorblad(bestanden, jaarverslag):
    """Per aantal op het voorblad van het laatste 10-K de leden van zijn context, of leeg zonder leesbare bijlage."""
    bestand = bestanden.get(f"{jaarverslag[1]}_htm.xml") if jaarverslag else None
    if bestand is None:
        return []
    try:
        return voorblad(bestand.inhoud, lokale_naam(_US["uitstaand"]))
    except SyntaxError:  # ook elke fout van de XML-lezer
        return []
