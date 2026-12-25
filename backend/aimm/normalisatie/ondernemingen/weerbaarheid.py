"""Per boekjaar de rentelast, de kas en de financiële verplichtingen, elk met grenzen, feiten en vindplaats.

Elk onderdeel komt uit één publicatie. De rente komt uit een verslag dat het gebruikte bedrijfsresultaat bevestigt, de kas en
de verplichtingen uit dezelfde balans. Wat het verslag niet bewijst, blijft open met de reden.
"""

from decimal import Decimal
from typing import NamedTuple

from .. import koppeltabellen
from ..lezers.xbrl import in_woorden, lidnaam
from ..per_aandeel import _feit
from ..publicaties import verslagmoment
from ..xbrl import bereik, verslagnaam
from . import verplichtingen
from .rentelast import NEGATIEF, RANG, betaalde_leaserente, rentelast, som
from .verplichtingen import MOGELIJK, UITGESLOTEN, ZEKER, Begrippen, Open

_TABELLEN = {True: koppeltabellen.ifrs("ondernemingen")["weerbaarheid"],
             False: koppeltabellen.us_gaap("ondernemingen")["weerbaarheid"]}
_BEGRIPPEN = {ifrs: Begrippen(tabel) for ifrs, tabel in _TABELLEN.items()}
LEASEPLAATSEN = tuple(_TABELLEN[False]["leaseplaatsen"])
_GEEN_JAAR = "Geen verslag meldt dit boekjaar."


class Verslag(NamedTuple):
    """Wat één publicatie bewijst."""
    pub: object
    perioden: dict       # (start of None, eind, valuta) -> begrip -> (bedrag, marge)
    staten: dict         # rol -> (presentatie, rekenrelaties)
    ankers: object       # (breder, smaller)
    plaatsen: object     # () -> (begrip, einddatum) -> balansposten waarnaar het verslag verwijst
    onderdelen: object   # () -> (einddatum, valuta, begrip) -> bedrijfsonderdeel -> bedrag


def _lid(leden, stroom):
    """Een stand die alleen naar bedrijfsonderdeel is uitgesplitst. Het lid voor alle bedrijfssegmenten samen voegt niets toe."""
    tabel = _TABELLEN[False]
    assen = {lid.as_: lid for lid in leden or ()}
    if stroom or len(assen) != len(leden or ()) or tabel["onderdeelas"] not in assen:
        return None
    onderdeel = assen.pop(tabel["onderdeelas"])
    samen = assen.pop(tabel["consolidatieas"], None)
    return None if assen or samen and samen.standaardlid != tabel["bedrijfssegmenten"] else onderdeel.lid


def _telt(begrip, stroom):
    return not stroom and begrip in _BEGRIPPEN[False].financieel


# De regels waarmee de SEC-lezer schuld per bedrijfsonderdeel leest.
ONDERDEELREGELS = _lid, _telt


def weerbaarheid(jaren, kas, verslagen, bron):
    """`verslagen`: per referentie het Verslag. Eén uitkomst per boekjaar."""
    ifrs = [v for v in _nieuwste(verslagen.values()) if v.pub.verslagperiode]
    uit, weerlegd, leaserente = [], set(), betaalde_leaserente(_TABELLEN[True], ifrs)
    for rij in jaren:
        if "start" not in rij:
            uit.append({"jaar": rij["jaar"], **{k: {"reden": _GEEN_JAAR} for k in ("rente", "kas", "kort", "totaal")}})
            continue
        periode = rij["start"], rij["datum"], rij["valuta"]
        rente = _rente(rij, kas.get(rij["jaar"], {}), periode, verslagen, leaserente, bron)
        uit.append({"jaar": rij["jaar"], "start": periode[0], "eind": periode[1], "valuta": periode[2], "rente": rente,
                    **_balans(rij, periode, verslagen, weerlegd, bron)})
    if weerlegd:
        # Eén tegengesproken uitsplitsing bewijst in geen enkel jaar wat er in die post zit.
        for uitkomst, rij in zip(uit, jaren):
            if "start" in rij:
                uitkomst.update(_balans(rij, (rij["start"], rij["datum"], rij["valuta"]), verslagen, weerlegd, bron))
    # Eén negatief bedrag bewijst dat de post een saldo is, in elk jaar.
    negatief = any([r["rente"].pop("negatief", False) for r in uit])
    for r in uit:
        if r["rente"].pop("betaald", False) and negatief:
            r["rente"] = {"reden": NEGATIEF}
    return uit


def _nieuwste(verslagen):
    return sorted(verslagen, key=lambda v: (verslagmoment(v.pub), v.pub.referentie), reverse=True)


def _feiten(bron, verslag, periode, posten):
    pub, (start, eind, valuta) = verslag.pub, periode
    return [{**_feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start or "", eind), begrip, bedrag, valuta),
             "naam": _naam(bron, verslag, begrip), **extra}
            for begrip, bedrag, extra in posten]


def _rente(rij, opgaven, periode, verslagen, leaserente, bron):
    # Alleen een verslag dat het gebruikte resultaat bevestigt, meldt de rente die erbij hoort.
    bevestigd = rij.get("bronnen", {}).get("resultaat") or [p.referentie for p, sleutel in opgaven if sleutel == periode]
    uitkomsten = [(v, rentelast(_TABELLEN[bool(v.pub.verslagperiode)], v.perioden.get(periode, {}), v.staten, v.ankers,
                                leaserente.get(v.pub.referentie)))
                  for v in _nieuwste(verslagen[r] for r in set(bevestigd) if r in verslagen)]
    if not uitkomsten:
        return {"reden": _GEEN_JAAR}
    negatief = any(u.get("negatief") for _, u in uitkomsten)
    verslag, keuze = min(uitkomsten, key=lambda vu: RANG.index(vu[1]["soort"]) if "soort" in vu[1] else len(RANG))
    basis = {"negatief": negatief, "betaald": keuze.get("betaald", False)}
    if "reden" in keuze:
        return {**basis, "reden": keuze["reden"]}
    return {**basis, "waarde": str(som(keuze["posten"])), "soort": keuze["soort"], "verslag": verslagnaam(verslag.pub),
            "feiten": _feiten(bron, verslag, periode, [(b, w, {}) for b, w in keuze["posten"]]),
            **({"uitleg": keuze["uitleg"]} if keuze["uitleg"] else {})}


def _balans(rij, periode, verslagen, weerlegd, bron):
    """Kas en verplichtingen uit het verslag van de gekozen eindbalans, en anders uit het nieuwste verslag dat de stand bewijst."""
    stand = None, periode[1], periode[2]
    gekozen = (rij.get("eind") or {}).get("referentie")
    opties = sorted((v for v in _nieuwste(verslagen.values()) if _meldt_balans(v, stand)),
                    key=lambda v: v.pub.referentie != gekozen)
    if not opties:
        reden = {"reden": "Geen opgeslagen verslag meldt de balans aan het eind van dit boekjaar."}
        return {"kas": reden, "kort": reden, "totaal": reden}
    uitkomsten = []
    for verslag in opties:
        uitkomsten.append(_uit_verslag(verslag, stand, weerlegd, bron))
        if not any(_open(uitkomsten[-1])):
            break
    return min(uitkomsten, key=_open)


def _open(uitkomst):
    """Hoeveel er open blijft; wat binnen een jaar vervalt en de kas gaan voor het totaal."""
    return ["reden" in uitkomst["kort"], "reden" in uitkomst["kas"], "reden" in uitkomst["totaal"]]


def _meldt_balans(verslag, stand):
    return _TABELLEN[bool(verslag.pub.verslagperiode)]["activa"] in verslag.perioden.get(stand, {})


def _uit_verslag(verslag, stand, weerlegd, bron):
    """`weerlegd` groeit met de posten waarvan de leases de uitsplitsing tegenspreken."""
    ifrs = bool(verslag.pub.verslagperiode)
    begrippen, feiten = _BEGRIPPEN[ifrs], verslag.perioden[stand]
    uit = {"kas": _kas(begrippen.tabel, verslag, stand, bron), "verslag": verslagnaam(verslag.pub)}
    if any(start is None and eind > stand[1] and begrippen.tabel["activa"] in posten for (start, eind, _), posten in verslag.perioden.items()):
        uit["vergelijkend"] = True

    def per_onderdeel(post):
        delen = verslag.onderdelen().get((*stand[1:], post), {}) if post in begrippen.financieel else {}
        return {} if None in delen.values() else delen

    plaatsen = {begrip: posten for (begrip, eind), posten in verslag.plaatsen().items() if eind == stand[1]}
    leasebewijs = any((posten.get(t, (None,))[0] or 0) > 0 for (_, eind, valuta), posten in verslag.perioden.items()
                      if (eind, valuta) == stand[1:]
                      for t in (*begrippen.leases, *begrippen.tabel["leaserente"], begrippen.tabel.get("leaseaflossing")))
    for veld in ("totaal", "kort"):
        try:
            delen, waarden = verplichtingen.opbouw(
                begrippen, feiten, verslag.staten, verslag.ankers, per_onderdeel, veld == "kort", weerlegd)
        except Open as fout:
            uit[veld] = {"reden": str(fout)}
            continue
        delen, volledig, tegen = verplichtingen.met_leases(begrippen, feiten, verslag.staten, delen, waarden, plaatsen, veld == "kort")
        weerlegd |= tegen
        per_soort = {soort: _feiten(bron, verslag, stand, [
            (d.begrip, d.bedrag, _toelichting(d, verslag, bron)) for d in sorted(delen, key=lambda d: -d.bedrag) if d.soort == soort])
            for soort in (ZEKER, MOGELIJK, UITGESLOTEN)}
        uit[veld] = {**verplichtingen.band(begrippen, delen, leasebewijs, volledig), "zeker": per_soort[ZEKER],
                     "mogelijk": per_soort[MOGELIJK], "niet_geteld": per_soort[UITGESLOTEN]}
        if any(d.onderdelen for d in delen):
            uit["per_onderdeel"] = True
        if veld == "totaal" and (verkoop := [d.bedrag for d in delen if d.begrip in begrippen.verkoopgroep]):
            uit["verkoopgroep"] = str(sum(verkoop))
    return uit


def _toelichting(deel, verslag, bron):
    extra = {}
    if deel.post != deel.begrip:
        extra["in_post"] = _naam(bron, verslag, deel.post)
    if deel.rest:
        extra["rest"] = True
    if deel.in_mogelijk:
        extra["in_mogelijk"] = True
    if deel.onderdelen:
        extra["onderdelen"] = [{"naam": lidnaam(naam), "waarde": str(w)} for (_, naam), w in deel.onderdelen]
    return extra


def _naam(bron, verslag, begrip):
    """Het label van het begrip, en zonder label het begrip in woorden."""
    referentie = verslag.pub.referentie
    return bron.naam(referentie, begrip) or bron.postnaam(referentie, begrip, None) or in_woorden(begrip)


def _kas(tabel, verslag, stand, bron):
    """Geldmiddelen plus kortlopende beleggingen met een eigen standaardpost onder de activa. Een totaal telt eenmaal."""
    feiten = verslag.perioden[stand]

    def bedrag(post):
        return feiten.get(post, (None, None))[0]

    rollen = verplichtingen.balansrollen(tabel, verslag.staten, "activa")
    cal = rollen[0] if rollen else {}
    posten = bereik(cal, [tabel["activa"]])
    onzeker = [t for t in tabel["kas_onzeker"] if t in posten and bedrag(t)]
    niet = _feiten(bron, verslag, stand, [(t, bedrag(t), {}) for t in onzeker])
    totaal = next((t for t in tabel.get("kas_totaal", ()) if t in posten and bedrag(t) is not None), None)
    if totaal:
        bevat = [t for t in cal.get(totaal, {}) if bedrag(t) is not None]
        geteld, extra = [totaal], {"bevat": _feiten(bron, verslag, stand, [(t, bedrag(t), {}) for t in bevat])} if bevat else {}
    else:
        kas = next((t for t in tabel["kas"] if bedrag(t) is not None), None)
        if kas is None:
            return {"reden": "Het verslag meldt geen eigen bedrag voor geldmiddelen en kasequivalenten.", "niet_geteld": niet}
        binnen, extra = bereik(cal, [kas]), {}
        geteld = [kas, *(t for t in tabel["beleggingen"] if t in posten - binnen and bedrag(t))]
    if any(bedrag(t) < 0 for t in geteld):
        return {"reden": "Het verslag meldt een negatief kasbedrag.", "niet_geteld": niet}
    return {"waarde": str(sum((bedrag(t) for t in geteld), Decimal(0))), "niet_geteld": niet, **extra,
            "feiten": _feiten(bron, verslag, stand, [(t, bedrag(t), {}) for t in geteld])}
