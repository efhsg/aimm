"""De uitsplitsing van de operationele kasstroom vanaf de winst, zoals de rekenrelaties van het verslag haar geven.

Elke post telt met het teken uit de rekenrelatie, nooit op naam. De presentatie bepaalt alleen de volgorde en welk label
het verslag gebruikt. AIMM deelt de posten niet zelf in. Zonder sluitende uitsplitsing vanaf een winst staat er een reden.
"""

from decimal import Decimal

from .. import koppeltabellen
from ..lezers.xbrl import IFRS, SRT, US_GAAP, voorvoegsel
from ..publicaties import verslagmoment
from ..xbrl import bereik, controleer_bedragen, verslagnaam, zonder_pakket
from .groepsstaat import _bedrag
from .kasposten import alle_posten, stromen

_IFRS, _US = (tabel("ondernemingen") for tabel in (koppeltabellen.ifrs, koppeltabellen.us_gaap))
_STANDAARD = {IFRS, US_GAAP, SRT}
ZONDER_RELATIES = "De rekenrelaties van de operationele kasstroom ontbreken."
_DIRECT = "Het verslag meldt ontvangsten en betalingen, geen posten vanaf de winst."
_TUSSENTOTAAL = "Het verslag begint niet bij een winst, maar bij een tussentotaal dat het in die staat niet verder uitsplitst."
_SLUIT_NIET = "De posten van het verslag tellen niet op tot de operationele kasstroom of een gemeld tussentotaal."
_NIET_EENDUIDIG = "Het verslag of zijn versies geven geen eenduidige uitsplitsing van de operationele kasstroom."


def _winsten(tabel, ifrs):
    """Per winst waarmee een staat kan beginnen haar naam, en de twee delen die samen de groepswinst zijn."""
    if ifrs:
        moeder, minderheid = _IFRS["winstverdeling"]
        eigen = {_IFRS["voor_belasting"]: "winst vóór belasting"}
    else:
        moeder, minderheid = tabel["nettowinst"], tabel["minderheid"]
        eigen = {**dict.fromkeys(_US["kasbrug"]["voor_belasting"], "winst vóór belasting"),
                 _US["kasbrug"]["voortgezet_moeder"]: "winst uit voortgezette activiteiten voor aandeelhouders"}
    return {tabel["groepswinst"]: "groepswinst", moeder: "winst voor aandeelhouders",
            tabel["groepswinst_voortgezet"]: "winst uit voortgezette activiteiten",
            (_IFRS if ifrs else _US)["bedrijfsresultaat"]: "bedrijfsresultaat", **eigen}, (moeder, minderheid)


def kasbruggen(jaren, kas, ankers):
    """Leg per jaar met winst en operationele kasstroom de uitsplitsing vast, of waarom die er niet is."""
    for rij in jaren:
        opgave = rij.get("kas", {})
        if {"groepswinst", "operationeel"} <= opgave.get("bedragen", {}).keys():
            opgave["brug"] = _brug(opgave, kas[rij["jaar"]], ankers)


def _brug(opgave, opties, ankers):
    periode = opgave["start"], opgave["datum"], opgave["valuta"]
    (totaal, kasbedrag), (winst, winstbedrag) = ((begrip, Decimal(waarde)) for veld in ("operationeel", "groepswinst")
                                                 for begrip, waarde in opgave["bronnen"][veld].items())
    kandidaten = {}
    for (pub, sleutel), (posten, staten, feiten) in opties.items():
        posten = alle_posten(pub, posten, feiten)
        # Het bedrag van de kaart staat in dit verslag onder hetzelfde begrip of onder een ander begrip voor de winst.
        namen = [winst] if winst in posten else _winsten(stromen(pub), bool(pub.verslagperiode))[0]
        if sleutel == periode and _bedrag(posten, [totaal]) == kasbedrag and any(
                _bedrag(posten, [t]) == winstbedrag for t in namen):
            kandidaten[pub] = posten, staten, feiten
    # Winst en kas zijn in elke kandidaat gelijk. Het nieuwste verslag met een brug telt: het verdeelt de posten zoals het
    # bedrijf dat nu doet. Een verslag dat niet sluit of zichzelf tegenspreekt, houdt het jaar open.
    reden = None
    for moment in sorted(set(map(verslagmoment, kandidaten)), reverse=True):
        # Zonder rapportpakket is onbekend of dit verslag een brug heeft; een ander verslag vervangt haar dan niet.
        if pakketreden := next((r for pub in kandidaten if verslagmoment(pub) == moment and (r := zonder_pakket(kandidaten[pub][1]))), None):
            return {"reden": pakketreden + "."}
        uitkomst = _van_moment([{"referentie": pub.referentie, "verslag": verslagnaam(pub), **_uitsplitsing(
            pub, *kandidaten[pub], ankers.get(pub, ()), totaal, winstbedrag)}
            for pub in sorted(kandidaten, key=lambda p: p.referentie) if verslagmoment(pub) == moment])
        if "reden" not in uitkomst:
            return uitkomst
        reden = reden or uitkomst["reden"]
        if uitkomst["reden"] in (_SLUIT_NIET, _NIET_EENDUIDIG):
            break
    return {"reden": reden or ZONDER_RELATIES}


def _van_moment(uitkomsten):
    """Eén uitkomst uit de versies van hetzelfde verslag. Een versie zonder rekenrelaties spreekt een andere niet tegen."""
    eerste, *andere = [u for u in uitkomsten if u.get("reden") != ZONDER_RELATIES] or uitkomsten
    return eerste if all(_kern(u) == _kern(eerste) for u in andere) else {"reden": _NIET_EENDUIDIG}


def _kern(uitkomst):
    return uitkomst.get("reden"), {(p["begrip"], p["teken"], Decimal(p["waarde"])) for p in uitkomst.get("posten", ())}


def _uitsplitsing(pub, posten, staten, feiten, ankers, totaal, groepswinst):
    """De brug uit één verslag. Een tweede staat met dezelfde kasstroom mag haar alleen bevestigen."""
    uitkomsten = [_uit_staat(pub, posten, presentatie, staat, feiten, ankers, totaal, groepswinst)
                  for presentatie, staat in staten.values() if staat.get(totaal)]
    bruggen = [u for u in uitkomsten if "reden" not in u]
    if any(_kern(u) != _kern(bruggen[0]) for u in bruggen):
        return {"reden": _NIET_EENDUIDIG}
    return next(iter(bruggen or uitkomsten), {"reden": ZONDER_RELATIES})


def _uit_staat(pub, posten, presentatie, staat, feiten, ankers, totaal, groepswinst):
    winsten, verdeling = _winsten(stromen(pub), bool(pub.verslagperiode))
    onder = bereik(staat, [totaal])

    def als_winst(tag):
        """Een eigen begrip is alleen een winst als het verslag het daaraan verankert en er zelf geen winst onder toont."""
        return tag in winsten or (voorvoegsel(tag) not in _STANDAARD and any(
            smal == tag and breed in winsten for breed, smal in ankers) and winsten.keys().isdisjoint(bereik(staat, [tag])))

    # `gemeld` houdt elk gemeld tussentotaal vast met de posten eronder: een detail dat ontbreekt, valt daar op. In het
    # totaal alleen kunnen twee ontbrekende details tegen elkaar wegvallen.
    bladeren, gemeld, gezien = {}, {totaal: {}}, set()
    stapel = [(totaal, 1, totaal, 1)]
    while stapel:
        tag, teken, boven, gewicht = stapel.pop()
        if tag in gezien:
            return {"reden": _NIET_EENDUIDIG}  # een kring of twee routes naar dezelfde post
        gezien.add(tag)
        delen = {} if als_winst(tag) else staat.get(tag) or {}
        if bereik(staat, delen).isdisjoint(posten):
            # Wat het verslag dit jaar niet meldt, is geen post. Of iets ontbreekt, toont de aansluiting.
            if tag in posten:
                bladeren[tag] = teken
                gemeld[boven][tag] = gewicht
            continue
        if any(g not in (-1, 1) for g in delen.values()):
            return {"reden": _NIET_EENDUIDIG}
        if tag in posten and tag != totaal:
            gemeld[boven][tag] = gewicht
            gemeld[tag] = {}
            boven, gewicht = tag, 1
        stapel += [(deel, teken * int(g), boven, gewicht * int(g)) for deel, g in delen.items()]
    if bladeren.keys() <= {totaal}:
        return {"reden": ZONDER_RELATIES}
    if controleer_bedragen(gemeld, [*gemeld, *bladeren], posten, feiten):
        return {"reden": _SLUIT_NIET}

    waarde = {t: _bedrag(posten, [t]) for t in bladeren}
    start = _start(waarde, {t for t, teken in bladeren.items() if teken == 1}, winsten, verdeling, als_winst,
                   groepswinst, feiten)
    if start is None:
        direct = set((_IFRS if pub.verslagperiode else _US)["kasbrug"]["directe_methode"])
        ontvangsten = onder & direct or any(smal in onder and breed in direct for breed, smal in ankers)
        return {"reden": _DIRECT if ontvangsten else _TUSSENTOTAAL}
    volgorde, labels = _presentatie(presentatie)

    def post(tag):
        return {"begrip": tag, "teken": bladeren[tag], "waarde": str(waarde[tag]), "label": labels.get(tag)}

    begin = {} if len(start) > 1 or waarde[start[0]] == groepswinst else {
        "andere_winst": {**post(start[0]), "naam": winsten.get(start[0])}}
    return {**begin, "posten": [post(t) for t in sorted(waarde.keys() - set(start),
                                                       key=lambda t: (volgorde.get(t, len(volgorde)), t))]}


def _start(waarde, positief, winsten, verdeling, als_winst, groepswinst, feiten):
    """De begrippen van de winst waarmee de staat begint: de groepswinst, haar twee delen of één andere winst. Anders None."""
    kandidaten = [t for t in waarde if t in positief and als_winst(t)]
    gelijk = [t for t in kandidaten if waarde[t] == groepswinst]
    if len(gelijk) == 1:
        return gelijk
    if positief.issuperset(verdeling) and abs(sum(waarde[t] for t in verdeling) - groepswinst) <= sum(
            feiten[t][1] for t in verdeling):
        return list(verdeling)
    standaard = [t for t in kandidaten if t in winsten] or kandidaten
    return standaard if len(standaard) == 1 else None


def _presentatie(presentatie):
    """Per begrip de plaats in de staat en het soort label dat de staat aanwijst."""
    kinderen = {van: sorted(delen, key=lambda d: d[1]) for van, delen in presentatie.items()}
    wortels = kinderen.keys() - {naar for delen in kinderen.values() for naar, *_ in delen}
    volgorde, labels, stapel = {}, {}, [(w, None) for w in sorted(wortels, reverse=True)]
    while stapel:
        tag, label = stapel.pop()
        if tag in volgorde:
            continue
        volgorde[tag] = len(volgorde)
        labels[tag] = label
        stapel += [(naar, soort) for naar, _, soort in reversed(kinderen.get(tag, ()))]
    return volgorde, labels
