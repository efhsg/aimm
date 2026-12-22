"""Kies de kasopgave en bevestig de bijbehorende groepswinst over publicaties heen."""

from decimal import Decimal

from ..publicaties import actuele_opgaven
from ..gedeeld import VOOR_BELASTING, VOOR_BELASTING_OUD, groepsstaten
from ..xbrl import controleer_bedragen
from .kasposten import _IFRS_BRUTO, _IFRS_KAS, _US_KAS, _gecombineerd, _kas, _uitsplitsing, vaste_aankoop

_NETTO = _US_KAS["nettowinst"]
_MINDERHEID = _US_KAS["minderheid"]
_KASPOSTEN = {s[t] for s in (_IFRS_KAS, _US_KAS) for t in ("operationeel", "operationeel_voortgezet")}

# Per grondslag de groepswinst en die van de voortgezette activiteiten; True is IFRS.
_WINST = {ifrs: (s["groepswinst"], s["groepswinst_voortgezet"]) for ifrs, s in ((True, _IFRS_KAS), (False, _US_KAS))}
KAS_EN_WINST = _KASPOSTEN.union(*_WINST.values())


# Wat een kasopgave per veld vastlegt.
_PER_VELD = ("bronnen", "bedragen", "grenzen", "ontbreekt", "uitleg", "herkomst")


def kasopgaven(jaren, kas, ankers, segmentgegevens):
    """Stel per jaar de kasopgave vast. Alleen SEC-dossiers leveren segmentfeiten."""
    def bron(publicatie):
        return {} if publicatie.verslagperiode else segmentgegevens(publicatie)

    for rij in jaren:
        if any(f.keys() & KAS_EN_WINST for f, _, _ in kas[rij["jaar"]].values()):
            rij["kas"] = kasopgave(kas[rij["jaar"]], ankers, bron)


def kasopgave(opties, ankers_per_publicatie=None, segmenten_per_publicatie=None):
    # Companyfacts bevat geen eigen begrippen. Gebruik voor alle controles
    # dezelfde bijlage van dit dossier, deze periode en deze munt. Vervang
    # nooit een al gemeld (ook tegenstrijdig) bedrag.
    opties = {k: (posten if k[0].verslagperiode else
                  {**posten, **{t: {v} for t, (v, _) in feiten.items() if t not in posten}}, staten, feiten)
              for k, (posten, staten, feiten) in opties.items()}
    # Meng geen herzien resultaat met betalingen uit een oudere publicatie.
    kasopties = [k for k, (posten, _, _) in opties.items() if posten.keys() & _KASPOSTEN]
    if not kasopties:
        kasopties = [k for k, (f, _, _) in opties.items() if f.keys() & KAS_EN_WINST]
    kandidaten = actuele_opgaven(kasopties)
    if len({(sleutel, bool(pub.verslagperiode)) for pub, sleutel in kandidaten}) != 1:
        return {"reden": "Geen eenduidige periode, valuta of grondslag voor de kasstromen."}
    opgaven = {k: _kas(*k, opties, ankers_per_publicatie, segmenten_per_publicatie)
               for k in opties}
    kas = [opgaven[k] for k in kandidaten]
    rij = kas[0].copy()
    del rij["gemeld"]
    for naam in _PER_VELD:
        rij[naam] = rij[naam].copy()
    if any(r["basis"] != rij["basis"] for r in kas):
        return {"reden": "De kasopgaven betreffen verschillende activiteiten."}

    rij.update(_herkomst(kandidaten))
    # De publicatie waaruit elk kasbedrag komt.
    bron = dict.fromkeys(rij["bronnen"], kandidaten[0][0].referentie)
    bron["groepswinst"] = _groepswinst(rij, opties, kandidaten)
    # Een deelopgave kan een aftrek tegenspreken, maar bewijst op zichzelf
    # niet dat die aftrek bij de operationele kasstroom hoort.
    kasbronnen = set(kandidaten)
    gezamenlijk = kasbronnen
    for veld in ("operationeel", "investeringen", "materieel", "leases", "rente", "beloning",
                 "rente_ontvangen", "dividend_ontvangen"):
        gemeld = [k for k, r in opgaven.items() if veld in r["gemeld"]]
        actueel = actuele_opgaven(gemeld)
        if not actueel:
            continue
        bevestigd = kasbronnen.intersection(gemeld)
        extra = [k for k in actueel if k not in kandidaten]
        sleutels = [k for k in kandidaten if k in bevestigd] + extra
        if sleutels == kandidaten and len(kandidaten) == 1:
            continue
        rijen = [opgaven[k] for k in sleutels]
        bron[veld] = sleutels[0][0].referentie
        for naam in _PER_VELD:
            rij[naam].pop(veld, None)
            if veld in rijen[0][naam]:
                rij[naam][veld] = rijen[0][naam][veld]
        bronnen = [{t: Decimal(v) for t, v in r["bronnen"].get(veld, {}).items()} for r in rijen]
        passend = all(s == kandidaten[0][1] and bool(p.verslagperiode) == bool(kandidaten[0][0].verslagperiode)
                      and opgaven[p, s]["basis"] == rij["basis"] for p, s in extra)
        gelijk = passend and all(b == bronnen[0] for b in bronnen)
        waarden = {Decimal(r["bedragen"][veld]) if veld in r["bedragen"] else None for r in rijen}
        # Twee volledige opgaven kunnen hetzelfde gecombineerde IFRS-begrip
        # in verschillende talen benoemen. Bewaar de vindplaats van beide.
        andere_naam = (veld == "investeringen" and passend and not gelijk and len(waarden) == 1 and None not in waarden
                and all(len(b) == 1 and _gecombineerd(next(iter(b)), _IFRS_BRUTO, (ankers_per_publicatie or {}).get(p, ()))
                        for (p, _), b in zip(sleutels, bronnen)))
        if andere_naam:
            gelijk = True
            rij["bronnen"][veld], rij["uitleg"][veld], plaatsen = _aankoopbronnen(sleutels, bronnen, opties)
            rij["uitleg"][veld] += " Dezelfde aankoop onder verschillende namen, één keer meegeteld."
            # Het begrip uit de gekozen opgave telt; de andere namen bevestigen hetzelfde bedrag,
            # elk uit zijn eigen publicatie.
            gebruikt = next(iter(bronnen[0]))
            rij["herkomst"][veld] = {"strategie": "zelfde_aankoop_andere_naam", "begrippen": plaatsen,
                                     "termen": [[t, 1 if t == gebruikt else None] for t in rij["bronnen"][veld]]}
        # Een grens geldt alleen als elke actuele opgave haar bevestigt.
        if not gelijk or any(r["grenzen"].get(veld) != rij["grenzen"].get(veld) for r in rijen):
            rij["grenzen"].pop(veld, None)
        samen = gezamenlijk & bevestigd
        if not gelijk or len(waarden) > 1 or not samen:
            rij["bedragen"].pop(veld, None)
            rij["grenzen"].pop(veld, None)
            onderwerp = "De volledige investeringsuitgaven" if veld == "investeringen" else "De bedragen"
            reden = (f"{onderwerp} staan bij onzekere publicatievolgorde niet vast" if len(actueel) > 1 and samen
                     else "Geen gezamenlijke bevestiging met de operationele kasstroom")
            rij["ontbreekt"][veld] = reden
            rij["uitleg"].pop(veld, None)
        else:
            if veld in rij["bedragen"] and veld not in ("beloning", "materieel"):
                gezamenlijk = samen
            if not andere_naam and any(r["uitleg"].get(veld) != rij["uitleg"].get(veld) for r in rijen):
                rij["uitleg"].pop(veld, None)
        if not gelijk:
            if veld == "investeringen" and passend:
                rij["bronnen"][veld], rij["uitleg"][veld], _ = _aankoopbronnen(sleutels, bronnen, opties)
                continue
            rij["bronnen"][veld] = {}
        if extra or bevestigd != kasbronnen:
            refs = _herkomst(sleutels)["referentie"]
            eerder = rij["uitleg"].get(veld)
            rij["uitleg"][veld] = f"{eerder} Gemeld in {refs}." if eerder else f"Gemeld in {refs}."
    # Ontvangsten die een opgave zelf afleidt of indeelt, gelden alleen als elke actuele opgave
    # hetzelfde vaststelt; anders hangt het bedrag af van een onzekere publicatievolgorde.
    for veld in ("rente_ontvangen", "dividend_ontvangen", "overige_ontvangsten"):
        if len({(Decimal(r["bedragen"][veld]) if veld in r["bedragen"] else None, veld in r["verwerkt"])
                for r in kas}) > 1:
            rij["bedragen"].pop(veld, None)
            rij["uitleg"].pop(veld, None)
            rij["herkomst"].pop(veld, None)
            rij["verwerkt"] = [v for v in rij["verwerkt"] if v != veld]
            rij["ontbreekt"][veld] = "De actuele opgaven delen dit bedrag verschillend in; de volgorde staat niet vast"
    # Geen deeluitkomst uit een selectie van de actuele kasopgaven.
    if (vaste_aankoop(rij) is not None or "materieel" not in rij["bedragen"]
            or not all("materieel" in opgaven[k]["bedragen"] for k in kandidaten)):
        for naam in _PER_VELD:
            rij[naam].pop("materieel", None)
    rij["herkomst"] = {veld: {**rij["herkomst"].get(veld, {}), **({"referentie": bron[veld]} if bron.get(veld) else {})}
                       for veld in rij["bronnen"].keys() | rij["herkomst"].keys()}
    if "investeringen" in rij["ontbreekt"] and "investeringen" not in rij["grenzen"]:
        _open_aankoop(rij)
    # Elke publicatie die voor dezelfde groep en periode dezelfde bruto aankoop of dezelfde ondergrens meldt.
    if (aankoop := vaste_aankoop(rij)) is not None:
        rij["aankoop_bevestigd"] = sorted({
            p.referentie for (p, sleutel), r in opgaven.items() if sleutel == kandidaten[0][1]
            and r["basis"] == rij["basis"] and vaste_aankoop(r) == aankoop})
    return rij


def _open_aankoop(rij):
    """Zonder totaal en zonder grens telt geen enkele aankooppost; elk onbetwist bedrag blijft met reden vindbaar."""
    herkomst, bronnen = rij["herkomst"].get("investeringen"), rij["bronnen"].get("investeringen", {})
    if not herkomst:
        return
    reden = rij["ontbreekt"]["investeringen"]
    redenen = {t: reden for t, _ in herkomst.pop("termen", ())} | {
        t: extra["reden"] for t, _, extra in herkomst.get("niet_gebruikt", ())}
    herkomst["niet_gebruikt"] = [[t, 0, {"waarde": bronnen[t], "reden": redenen[t]}] for t in sorted(redenen)
                                 if t in bronnen]


def _aankoopbronnen(sleutels, bronnen, opties):
    """Behoud bij een onzeker totaal elke onbetwiste aankoop met de eigen vindplaatsen.

    Geeft ook per begrip de publicatie waaruit AIMM het bedrag neemt: de eerste die het meldt.
    """
    posten, uitleg, plaatsen = {}, [], {}
    for tag in sorted(set().union(*bronnen)):
        # Een ongeldige melding telt wel mee, een ontbrekende post niet.
        meldingen = {k: b.get(tag) for k, b in zip(sleutels, bronnen)
                     if tag in b or tag in opties[k][0]}
        bedragen = set(meldingen.values())
        refs = _herkomst(meldingen)["referentie"]
        if len(bedragen) == 1 and None not in bedragen:
            posten[tag] = str(bedragen.pop())
            plaatsen[tag] = next(iter(meldingen))[0].referentie
            uitleg.append(f"{tag} gemeld in {refs}.")
        else:
            uitleg.append(f"{tag} onzeker in {refs}.")
    return posten, " ".join(uitleg), plaatsen


def _herkomst(kandidaten):
    pubs = sorted({p for p, _ in kandidaten}, key=lambda p: p.referentie)
    return dict(referentie=", ".join(p.referentie for p in pubs),
                publicatie=pubs[0].gepubliceerd if len(pubs) == 1 else None)


def _bevestigt_netto(posten, staten, feiten):
    """NetIncomeLoss kan alleen bij aansluiting op beide groepsstaten de groepswinst vervangen."""
    staten = groepsstaten(staten)
    belasting = _US_KAS["belasting"]
    if _NETTO not in posten or (_MINDERHEID in posten and posten[_MINDERHEID] != {0}):
        return False
    if _MINDERHEID in feiten and feiten[_MINDERHEID][0] != 0:
        return False
    # Ook het oudere begrip is alleen passend als de winststaat zelf
    # rechtstreeks van dat subtotaal via belasting naar nettowinst loopt.
    routes = {t for t in (VOOR_BELASTING, VOOR_BELASTING_OUD) for _, staat in staten.values()
              if staat.get(_NETTO) == {t: 1, belasting: -1}}
    if len(routes) != 1:
        return False
    voor, = routes
    som = {voor: 1, belasting: -1}
    if any(_NETTO in cal and cal[_NETTO] != som for _, cal in staten.values()):
        return False
    if controleer_bedragen({_NETTO: som}, [_NETTO, voor, belasting], posten, feiten):
        return False
    delen, _, _ = _uitsplitsing(posten, staten, feiten, _US_KAS["operationeel"], ()) or ({}, (), {})
    return delen.get(_NETTO) == 1


def _groepswinst(rij, opties, kasbronnen):
    pub, sleutel = kasbronnen[0]
    winst, vervolg = _WINST[bool(pub.verslagperiode)]
    voorkeur = (vervolg, winst) if rij["basis"] == "Voortgezette activiteiten" else (winst, vervolg)
    tag = next((t for t in voorkeur if any(t in f for f, _, _ in opties.values())), voorkeur[0])
    rij["winstbasis"] = "Voortgezette activiteiten" if tag == vervolg else "Hele groep"
    rij["afwijking"] = rij["winstbron"] = None
    opgaven = {k: f[tag] for k, (f, _, _) in opties.items() if tag in f}
    if not opgaven and not pub.verslagperiode and rij["basis"] == "Hele groep":
        tag = _NETTO
        opgaven = {k: f[tag] for k, (f, staten, feiten) in opties.items()
                   if _bevestigt_netto(f, staten, feiten)}
    actueel = actuele_opgaven(opgaven)
    if not actueel:
        rij["ontbreekt"]["groepswinst"] = (
            "De nettowinst sluit niet aantoonbaar aan op de winststaat en de operationele kasstroom"
            if tag == _NETTO and any(tag in f for f, _, _ in opties.values()) else "Geen afzonderlijke XBRL-post")
        return None
    _, periode = actueel[0]
    waarden = opgaven[actueel[0]]
    if any(s != periode or opgaven[p, s] != waarden for p, s in actueel):
        rij["ontbreekt"]["groepswinst"] = "Geen eenduidige groepswinst, periode of valuta"
        return None
    if len(waarden) != 1 or None in waarden:
        rij["ontbreekt"]["groepswinst"] = "Tegenstrijdig of ongeldig bedrag"
        return None
    if tag == _NETTO:
        # Een latere deelopgave zonder eigen kasstaat kan wel tegenspreken.
        for post, verwacht in ((_NETTO, waarden), (_MINDERHEID, {0})):
            gemeld = [k for k, (f, _, _) in opties.items() if post in f]
            for k in actuele_opgaven(gemeld):
                f, _, feiten = opties[k]
                if (k[1] != periode or f[post] != verwacht
                        or (post in feiten and {feiten[post][0]} != verwacht)):
                    rij["ontbreekt"]["groepswinst"] = "Een andere opgave bevestigt de groepswinst niet"
                    return None
    bedrag = str(next(iter(waarden)))
    rij["bedragen"]["groepswinst"] = bedrag
    rij["bronnen"]["groepswinst"] = {tag: bedrag}
    if tag == _NETTO:
        rij["uitleg"]["groepswinst"] = ("De nettowinst sluit aan op de groepswinst vóór belasting min "
                                        "belasting en op de operationele kasstroom.")
    if set(actueel) != set(kasbronnen):
        rij["winstbron"] = dict(**_herkomst(actueel), start=periode[0], datum=periode[1], valuta=periode[2])
    referentie = actueel[0][0].referentie

    # Een losse herhaling van de kasstroom doet niets af aan een gezamenlijke
    # bevestiging. Toets iedere winst die de kasbronnen wél vermelden.
    samen = [opgaven[k] for k in kasbronnen if k in opgaven]
    if periode != sleutel:
        rij["afwijking"] = "Winst en kasstroom hebben een andere periode of valuta"
    elif not samen:
        rij["afwijking"] = "Geen gezamenlijke bevestiging van winst en kasstroom in dezelfde publicatie"
    elif any(w != waarden for w in samen):
        rij["afwijking"] = "De herziene groepswinst wijkt af van de winst in de kasopgave"
    return referentie
