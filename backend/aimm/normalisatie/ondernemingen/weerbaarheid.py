"""Per boekjaar de rentelast, de kas en de financiële verplichtingen, elk met grenzen, feiten en vindplaats.

Elk onderdeel komt uit één publicatie. De rente komt uit een verslag dat het gebruikte bedrijfsresultaat bevestigt, de kas en
de verplichtingen uit dezelfde balans. Wat het verslag niet bewijst, blijft open met de reden.
"""

from datetime import date
from decimal import Decimal
from typing import NamedTuple

from .. import koppeltabellen
from ..lezers.xbrl import in_woorden, lidnaam
from ..per_aandeel import _feit
from ..publicaties import verslagmoment
from ..xbrl import bereik, verslagnaam, zonder_pakket
from . import verplichtingen
from .rentelast import BETAALD, RANG, betaalde_leaserente, betaalt_saldo, rentelast, som
from .verplichtingen import AFTREK, MET_LENING, MOGELIJK, TOT_RENTELAST, UITGESLOTEN, VERSCHIL, ZEKER, Begrippen, Open

_TABELLEN = {True: koppeltabellen.ifrs("ondernemingen")["weerbaarheid"],
             False: koppeltabellen.us_gaap("ondernemingen")["weerbaarheid"]}
_BEGRIPPEN = {ifrs: Begrippen(tabel) for ifrs, tabel in _TABELLEN.items()}
# Een gelabelde toelichting op leases bewijst dat er op de verslagdatum leases zijn. AIMM leest haar tekst hier niet.
LEASETOELICHTINGEN = tuple(koppeltabellen.ifrs("ondernemingen")["vervanging"]["toelichting_leases"])
LEASEPLAATSEN = tuple(_TABELLEN[False]["leaseplaatsen"])
_GEEN_JAAR = "Geen verslag meldt dit boekjaar."
_GEEN_RESULTAAT = "Zonder bedrijfsresultaat over dit boekjaar is er geen rentelast die daarbij hoort."
# Een wekenjaar sluit elk jaar op een andere dag, binnen een week rond dezelfde datum.
_JAAR, _SPELING = 365.25, 10


class Verslag(NamedTuple):
    """Wat één publicatie bewijst."""
    pub: object
    perioden: dict       # (start of None, eind, valuta) -> begrip -> (bedrag, marge)
    staten: dict         # rol -> (presentatie, rekenrelaties)
    ankers: object       # (breder, smaller)
    plaatsen: object     # () -> (begrip, einddatum) -> balansposten waarnaar het verslag verwijst
    onderdelen: object   # () -> (einddatum, valuta, begrip) -> bedrijfsonderdeel -> bedrag
    leasedatums: frozenset = frozenset()  # de verslagdatums waarover een verslag een toelichting op leases labelt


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
    """`verslagen`: per referentie het Verslag. Eén uitkomst per boekjaar, ook als de resultaatreeks een jaar mist: de balans
    hangt daar niet van af."""
    ifrs = [v for v in _nieuwste(verslagen.values()) if v.pub.verslagperiode]
    leaserente = {v.pub.referentie: betaalde_leaserente(_TABELLEN[True], v) for v in ifrs}
    saldo = betaalt_saldo(_TABELLEN[True], ifrs, leaserente)
    per_jaar = {rij["jaar"]: rij for rij in jaren}
    rijen = [per_jaar.get(jaar, {"jaar": jaar}) for jaar in range(min(per_jaar), max(per_jaar) + 1)]
    standen = [_stand(rij, jaren, verslagen) for rij in rijen]
    rentes = [_rente(rij, kas.get(rij["jaar"], {}), verslagen, leaserente, saldo, bron) if "start" in rij else {
        "reden": rij.get("valutareden") or (_GEEN_RESULTAAT if stand else _GEEN_JAAR)} for rij, stand in zip(rijen, standen)]
    lasten, weerlegd = [_hoogste_rentelast(rente) for rente in rentes], set()
    balansen = [_balans(rij, stand, verslagen, weerlegd, bron, last) for rij, stand, last in zip(rijen, standen, lasten)]
    if weerlegd:
        # Eén tegengesproken uitsplitsing bewijst in geen enkel jaar wat er in die post zit.
        balansen = [_balans(rij, stand, verslagen, weerlegd, bron, last) for rij, stand, last in zip(rijen, standen, lasten)]
    uit = []
    for rij, stand, rente, balans in zip(rijen, standen, rentes, balansen):
        basis = {"jaar": rij["jaar"], **({"start": rij["start"]} if "start" in rij else {}),
                 **({"eind": stand[1], "valuta": stand[2]} if stand else {})}
        uit.append({**basis, "rente": rente, **balans})
    return uit


def _stand(rij, jaren, verslagen):
    """De balansdatum van een boekjaar. Mist de resultaatreeks het jaar, dan de gemelde balans hele jaren van een bekend jaareinde."""
    if "start" in rij:
        return None, rij["datum"], rij["valuta"]
    bekend = [r for r in jaren if "start" in r]
    if not bekend or "valutareden" in rij:
        return None
    buur = min(bekend, key=lambda r: (abs(r["jaar"] - rij["jaar"]), -r["jaar"]))

    def afstand(eind):
        dagen = (date.fromisoformat(buur["datum"]) - date.fromisoformat(eind)).days
        return abs(dagen - _JAAR * (buur["jaar"] - rij["jaar"]))

    einden = {stand[1] for v in verslagen.values() for stand in v.perioden
              if stand[0] is None and stand[2] == buur["valuta"] and _meldt_balans(v, stand) and afstand(stand[1]) <= _SPELING}
    return (None, min(einden, key=afstand), buur["valuta"]) if einden else None


def _nieuwste(verslagen):
    return sorted(verslagen, key=lambda v: (verslagmoment(v.pub), v.pub.referentie), reverse=True)


def _post(bron, verslag, periode, begrip, bedrag, bronnen=None, **extra):
    """Een bedrag waarmee AIMM rekent, met in `feiten` de oorspronkelijke feiten. `bewerking` zegt hoe het bedrag daaruit volgt."""
    pub, (start, eind, valuta), balans = verslag.pub, periode, bronnen is not None
    bronnen = bronnen or ((begrip, None, verslag.perioden[periode][begrip][0], 1),)
    feiten = [{**_feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start or "", eind), t, gemeld, valuta),
               "naam": _naam(bron, verslag, t), "teken": 1 if gewicht > 0 else -1,
               **({"onderdeel": lidnaam(lid[1])} if lid else {})} for t, lid, gemeld, gewicht in bronnen]
    bewerking = ("rest" if extra.pop("rest", None) else "verschil" if extra.pop("verschil", None) else "onderdelen" if any(lid for _, lid, *_ in bronnen)
                 else "som" if len(bronnen) > 1 or bronnen[0][0] != begrip
                 else None if bronnen[0][2] == bedrag else "teken" if not balans
                 # Een negatief gemelde balanspost: het gewicht zegt of zij het totaal verhoogt of verlaagt.
                 else "erbij" if bronnen[0][3] < 0 else "eraf")
    return {"begrip": begrip, "naam": _naam(bron, verslag, begrip), "waarde": str(bedrag), "eenheid": valuta, "feiten": feiten,
            **({"bewerking": bewerking} if bewerking else {}), **extra}


def _rente(rij, opgaven, verslagen, leaserente, saldo, bron):
    periode = rij["start"], rij["datum"], rij["valuta"]
    # Alleen een verslag dat het gebruikte resultaat bevestigt, meldt de rente die erbij hoort.
    bevestigd = rij.get("bronnen", {}).get("resultaat") or [p.referentie for p, sleutel in opgaven if sleutel == periode]
    # Een opgave zonder rapportpakket bevestigt geen resultaat, maar kan de rente anders melden.
    bevestigd = {*bevestigd, *(p.referentie for p, sleutel in opgaven if sleutel == periode and zonder_pakket(opgaven[p, sleutel][1]))}
    uitkomsten = [(v, rentelast(_TABELLEN[bool(v.pub.verslagperiode)], v.perioden.get(periode, {}), v.staten, v.ankers,
                                leaserente.get(v.pub.referentie), saldo))
                  for v in _nieuwste(verslagen[r] for r in bevestigd if r in verslagen)]
    if not uitkomsten:
        return {"reden": _GEEN_JAAR}
    if zonder := next((u for _, u in uitkomsten if "zonder_pakket" in u), None):
        return zonder
    verslag, keuze = min(uitkomsten, key=lambda vu: (RANG.index(vu[1]["soort"]) if "soort" in vu[1] else len(RANG), "onbewezen" in vu[1]))
    if "reden" in keuze:
        return {"reden": keuze["reden"]}
    if keuze["soort"] == BETAALD and (pakketreden := next((r for v in verslagen.values() if (r := zonder_pakket(v.staten))), None)):
        # Of de betaalde rente een saldo is, moet uit de verankering van elk verslag blijken.
        return {"reden": pakketreden + ".", "zonder_pakket": pakketreden}
    return {"waarde": str(som(keuze["posten"])), "soort": keuze["soort"], "verslag": verslagnaam(verslag.pub),
            "posten": [_post(bron, verslag, periode, b, w) for b, w in keuze["posten"]],
            **({"onbewezen": [_post(bron, verslag, periode, b, w) for b, w in keuze["onbewezen"]]} if "onbewezen" in keuze else {}),
            **({"uitleg": keuze["uitleg"]} if keuze["uitleg"] else {})}


def _hoogste_rentelast(rente):
    """De volledige rentelast of een bovengrens daarvan. Een ondergrens of betaalde rente begrenst niets."""
    return Decimal(rente["waarde"]) if "waarde" in rente and rente["soort"] != BETAALD and "onbewezen" not in rente else None


def _balans(rij, stand, verslagen, weerlegd, bron, rentelast):
    """Kas en verplichtingen uit het verslag van de gekozen eindbalans, en anders uit het nieuwste verslag dat de stand bewijst."""
    if stand is None:
        return {k: {"reden": rij.get("valutareden", _GEEN_JAAR)} for k in ("kas", "kort", "totaal")}
    gekozen = (rij.get("eind") or {}).get("referentie")
    opties = sorted((v for v in _nieuwste(verslagen.values()) if _meldt_balans(v, stand)),
                    key=lambda v: v.pub.referentie != gekozen)
    if not opties:
        reden = {"reden": "Geen opgeslagen verslag meldt de balans aan het eind van dit boekjaar."}
        return {"kas": reden, "kort": reden, "totaal": reden}
    uitkomsten = []
    for verslag in opties:
        if pakketreden := zonder_pakket(verslag.staten):
            return _zonder_pakket(pakketreden, opties, stand, bron)
        uitkomsten.append(_uit_verslag(verslag, stand, weerlegd, bron, rentelast))
        if not any(_open(uitkomsten[-1])):
            break
    return min(uitkomsten, key=_open)


def _zonder_pakket(pakketreden, opties, stand, bron):
    """Kas en verplichtingen als een verslag met deze balans geen rapportpakket heeft: alleen de geldmiddelen kunnen vaststaan, als geen
    verslag een kastotaal of beleggingen meldt en alle verslagen hetzelfde bedrag geven."""
    reden = {"reden": pakketreden + "."}
    kas = [_kas(_TABELLEN[True], v, stand, bron) for v in opties]
    ruimer = {*_TABELLEN[True].get("kas_totaal", ()), *_TABELLEN[True]["beleggingen"]}
    zeker = all("waarde" in k for k in kas) and len({Decimal(k["waarde"]) for k in kas}) == 1 and not any(
        v.perioden[stand].get(t, (None,))[0] for v in opties for t in ruimer)
    return {"kas": kas[0] if zeker else reden, "verslag": verslagnaam(opties[0].pub), "kort": reden, "totaal": reden}


def _open(uitkomst):
    """Hoeveel er open blijft; wat binnen een jaar vervalt en de kas gaan voor het totaal. Een kasbedrag gaat voor een kasmaximum."""
    return ["reden" in uitkomst["kort"], "reden" in uitkomst["kas"], "grens" in uitkomst["kas"], "reden" in uitkomst["totaal"]]


def _meldt_balans(verslag, stand):
    return _TABELLEN[bool(verslag.pub.verslagperiode)]["activa"] in verslag.perioden.get(stand, {})


def _uit_verslag(verslag, stand, weerlegd, bron, rentelast):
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
    leasebewijs = stand[1] in verslag.leasedatums or any((posten.get(t, (None,))[0] or 0) > 0 for (_, eind, valuta), posten in verslag.perioden.items()
                      if (eind, valuta) == stand[1:]
                      for t in (*begrippen.leases, *begrippen.tabel["leaserente"], begrippen.tabel.get("leaseaflossing")))
    for veld in ("totaal", "kort"):
        try:
            delen, posten = verplichtingen.opbouw(
                begrippen, feiten, verslag.staten, verslag.ankers, per_onderdeel, veld == "kort", weerlegd)
        except Open as fout:
            uit[veld] = {"reden": str(fout)}
            continue
        delen, volledig, tegen = verplichtingen.met_leases(begrippen, feiten, verslag.staten, delen, posten, plaatsen, veld == "kort")
        weerlegd |= tegen
        grenzen = verplichtingen.band(begrippen, delen, leasebewijs, volledig, rentelast)
        per_soort = {soort: [_post(bron, verslag, stand, d.begrip, d.bedrag, d.bronnen, **_toelichting(d, verslag, bron),
                                   **_telling(d, grenzen, rentelast))
                             for d in sorted(delen, key=lambda d: -d.bedrag) if d.soort == soort]
            for soort in (ZEKER, MOGELIJK, UITGESLOTEN, AFTREK, VERSCHIL)}
        uit[veld] = {**grenzen, "zeker": per_soort[ZEKER],
                     "mogelijk": per_soort[MOGELIJK], "niet_geteld": per_soort[UITGESLOTEN],
                     **{soort: per_soort[soort] for soort in (AFTREK, VERSCHIL) if per_soort[soort]}}
        if any(lid for d in delen for _, lid, *_ in d.bronnen):
            uit["per_onderdeel"] = True
        if veld == "totaal" and (verkoop := [d.bedrag for d in delen if d.begrip in begrippen.verkoopgroep]):
            uit["verkoopgroep"] = str(sum(verkoop))
    return uit


def _toelichting(deel, verslag, bron):
    extra = {}
    if (houder := deel.post if deel.post != deel.begrip else deel.saldo):
        extra["in_post"] = _naam(bron, verslag, houder)
    if deel.rest:
        extra["rest"] = True
    if deel.soort == VERSCHIL:
        extra["verschil"] = True
    if deel.in_mogelijk:
        extra["in_mogelijk"] = True
    if deel.soort == MOGELIJK and (breder := sorted(breed for breed, smal in verslag.ankers if smal == deel.begrip)):
        extra["ankers"] = [_naam(bron, verslag, t) for t in breder]
        if smaller := sorted(smal for breed, smal in verslag.ankers if breed == deel.begrip):
            extra["bevat"] = [_naam(bron, verslag, t) for t in smaller]
    return extra


def _telling(deel, grenzen, rentelast):
    """Hoe een post met handels- en overige schulden in de bovengrens telt, als die er is."""
    if not deel.handel or grenzen["hoog"] is None:
        return {}
    return {"telling": deel.handel if deel.handel == MET_LENING else "zonder_rentelast" if rentelast is None
            else TOT_RENTELAST if "rentegrens" in grenzen else "binnen_rentelast"}


def _naam(bron, verslag, begrip):
    """Het label van het begrip, en zonder label het begrip in woorden."""
    referentie = verslag.pub.referentie
    return bron.naam(referentie, begrip) or bron.postnaam(referentie, begrip, None) or in_woorden(begrip)


def _kas(tabel, verslag, stand, bron):
    """Geldmiddelen plus kortlopende beleggingen met een eigen standaardpost onder de activa. Een totaal telt eenmaal. Meldt het verslag
    geen eigen bedrag voor geldmiddelen maar de balans wel de kas met geblokkeerde kas samen, dan is de kas hoogstens dat bedrag."""
    feiten = verslag.perioden[stand]

    def bedrag(post):
        return feiten.get(post, (None, None))[0]

    def lijst(gekozen):
        return [_post(bron, verslag, stand, t, bedrag(t)) for t in gekozen]

    rollen = verplichtingen.balansrollen(tabel, verslag.staten, "activa")
    cal = verplichtingen.opgeteld(rollen[0]) if rollen else {}
    posten = bereik(cal, [tabel["activa"]])
    ruimer = [t for t in tabel.get("kas_met_geblokkeerd", ()) if t in posten and bedrag(t) is not None]
    totaal = next((t for t in tabel.get("kas_totaal", ()) if t in posten and bedrag(t) is not None), None)
    kas = totaal or next((t for t in tabel["kas"] if bedrag(t) is not None), None)
    maximum = kas is None and bool(ruimer)
    kas = ruimer[0] if maximum else kas
    niet = lijst(t for t in (*ruimer, *tabel["kas_onzeker"]) if t in posten and bedrag(t) and t != kas)
    if kas is None:
        return {"reden": "Het verslag meldt geen eigen bedrag voor geldmiddelen en kasequivalenten.", "niet_geteld": niet}
    opties = [kas, *(t for t in tabel["beleggingen"] if t in posten and t != kas and bedrag(t))]
    # Een post die in een andere getelde post zit, telt niet nog eens mee.
    geteld = [t for t in opties if not any(t in bereik(cal, [ander]) for ander in opties if ander != t)]
    if any(bedrag(t) < 0 for t in geteld):
        return {"reden": "Het verslag meldt een negatief kasbedrag.", "niet_geteld": niet}
    bevat = [t for post in geteld for t in cal.get(post, {}) if bedrag(t) is not None]
    return {"waarde": str(sum((bedrag(t) for t in geteld), Decimal(0))), **({"grens": "hoogstens"} if maximum else {}), "niet_geteld": niet, "posten": lijst(geteld),
            **({"bevat": lijst(bevat)} if bevat else {})}
