"""De omzet die volgens de rekenrelaties van de groepsstaat optelt in de brutowinst of het bedrijfsresultaat.

De gewone omzetkeuze gaat voor. Deze route vult alleen een open omzet in, met een rechtstreeks gemelde
standaardpost. Zij geeft het begrip, zo nodig met een voorbehoud, of de reden waarom het begrip niet volstaat.
"""

from typing import NamedTuple

from ..lezers.xbrl import voorvoegsel
from ..xbrl import controleer_bedragen
from .resultatenrekening import (_BELASTINGEN, _BRUTO, _BRUTO_IFRS, _CONTRACT, _IFRS, _KOSTEN, _LASTEN, _LASTEN_IFRS,
                                 _NIET_OPERATIONEEL, _OMZET, _OMZETBEGRIPPEN, _OPERATIONEEL, _RESULTAAT, _STANDAARD,
                                 _US, _kan_omzet_zijn, _verankerd)

OMZET_UIT_STAAT = {*_OMZET, _CONTRACT, _US["omzet_gereguleerd_en_vrij"]}
_OMZETSOORTEN = _OMZETBEGRIPPEN | OMZET_UIT_STAAT
# Bekende posten binnen en buiten het bedrijfsresultaat die zelf geen omzet zijn.
_GEEN_OMZET = (_OPERATIONEEL | _NIET_OPERATIONEEL
               | {_IFRS["vervanging"]["afschrijvingen"], _US["afschrijvingen"]}) - _OMZETSOORTEN
# Brede totalen: de naam bewijst niet dat er geen belasting in zit. Een getoonde uitsplitsing telt dan mee.
_BREDE_LASTEN = {_LASTEN, _KOSTEN, _LASTEN_IFRS}

VOORBEHOUD = ("Tussen de omzet en het bedrijfsresultaat staat een aftrek die AIMM niet als kosten kan verklaren. "
              "Die aftrek kan ook belasting zijn")


class Keuze(NamedTuple):
    begrip: str | None = None
    voorbehoud: dict | None = None
    reden: str | None = None


def omzet_uit_staat(invoer):
    """De ene keuze uit alle groepsstaten; verschillende uitkomsten houden de omzet open."""
    keuzes = [k for rol in invoer.rollen if rol.pre and (k := _uit_rol(rol, invoer))]
    if not keuzes:
        return Keuze()
    if open_ := next((k for k in keuzes if k.begrip is None), None):
        return open_
    if len({k.begrip for k in keuzes}) != 1:
        return Keuze(reden="De groepsstaten wijzen verschillende omzetposten aan")
    return next((k for k in keuzes if k.voorbehoud), keuzes[0])


def onderdelen(begrip, invoer):
    """De posten die volgens een sluitende optelling in de groepsstaat al in de omzet zitten."""
    for rol in invoer.rollen:
        if _is_som(rol.berekening, begrip, invoer):
            return list(rol.berekening[begrip])
    return []


def _is_som(staat, totaal, invoer):
    delen = staat.get(totaal)
    return bool(delen) and set(delen.values()) == {1} and not controleer_bedragen(
        {totaal: delen}, [totaal, *delen], invoer.posten, invoer.feiten)


def _uit_rol(rol, invoer):
    feiten, staat = invoer.feiten, rol.cal
    bruto = [t for t in (_BRUTO, _BRUTO_IFRS) if t in feiten and t in rol.regels]
    doelen = bruto or [t for t in _RESULTAAT if t in feiten and t in rol.regels]
    if len(doelen) != 1:
        return None
    doel, = doelen
    ketens = {t: k for t in sorted(OMZET_UIT_STAAT & rol.regels) if t in feiten and (k := _keten(staat, t, doel))}
    # Een onderdeel van een sluitend omzettotaal is nooit de volledige omzet, ook niet bij een eigen totaal.
    ketens = {t: k for t, k in ketens.items() if not _in_omzettotaal(t, k, doel, staat, invoer)}
    if not ketens:
        return None
    if len(ketens) > 1:
        return Keuze(reden=f"De groepsstaat telt {' en '.join(ketens)} los van elkaar mee. Welke de volledige "
                           "netto-omzet is, is onzeker")
    (begrip, keten), = ketens.items()
    return _toets(begrip, keten, bool(bruto), staat, invoer)


def _keten(staat, begrip, doel):
    """De totalen van de omzet tot en met het doel, of None als de post daar niet eenduidig in optelt."""
    keten, post = [], begrip
    while post != doel:
        boven = [totaal for totaal, delen in staat.items() if post in delen]
        if len(boven) != 1 or staat[boven[0]][post] != 1 or boven[0] in keten:
            return None
        post, = boven
        keten.append(post)
    return keten


def _in_omzettotaal(begrip, keten, doel, staat, invoer):
    onder = begrip
    for totaal in keten:
        if totaal == doel or not _is_som(staat, totaal, invoer):
            return False
        # Een totaal met alleen bekende andere baten is een batentotaal; daarin blijft de omzet herkenbaar.
        if (totaal in _OMZETSOORTEN or _verankerd(totaal, _OMZETSOORTEN, invoer.ankers)
                or any(not _bekend(t, invoer.ankers) for t in staat[totaal] if t != onder)):
            return True
        onder = totaal
    return False


def _bekend(post, ankers):
    """Een post die volgens de koppeltabel of haar verankering bestaat uit iets anders dan omzet."""
    return post in _GEEN_OMZET or (_verankerd(post, _GEEN_OMZET, ankers) and not _kan_omzet_zijn(post, ankers))


def _toets(begrip, keten, tot_bruto, staat, invoer):
    volgorde = [keten[-1]]
    for totaal in reversed(keten):
        volgorde.extend(staat[totaal])
    if len(volgorde) != len(set(volgorde)) or controleer_bedragen(
            {t: staat[t] for t in keten}, volgorde, invoer.posten, invoer.feiten):
        return Keuze(reden=f"De posten tussen {begrip} en {keten[-1]} sluiten niet aan binnen de bronprecisie")
    onverklaard, onder = [], begrip
    for totaal in keten:
        for post, gewicht in staat[totaal].items():
            if post == onder:
                continue
            if any(_verankerd(t, _BELASTINGEN, invoer.ankers) for t in _getoond(post, staat)):
                return Keuze(reden="De groepsstaat trekt accijns of verkoopbelasting van de omzet af. Een eenduidige "
                                   "netto-omzet ontbreekt")
            if gewicht < 0:
                onverklaard += _onverklaard(post, staat, invoer.ankers)
        onder = totaal
    # Afzonderlijke omzet kan ook pas na de brutowinst in het resultaat meetellen.
    if los := _losse_baten(begrip, staat, invoer.ankers):
        return Keuze(reden=f"Naast {begrip} telt {los[0]} los mee in het resultaat. Die post kan ook omzet zijn")
    if not onverklaard:
        return Keuze(begrip)
    if tot_bruto:
        return Keuze(reden=f"Tussen {begrip} en de brutowinst staat een aftrek die AIMM niet als kosten kan verklaren")
    return Keuze(begrip, {"tekst": VOORBEHOUD, "posten": onverklaard})


def _losse_baten(begrip, staat, ankers):
    """De posten die naast de omzet positief meetellen in het bedrijfsresultaat en zelf omzet kunnen zijn."""
    return _tot_resultaat(begrip, (begrip,), staat, ankers)[0]


def _tot_resultaat(onder, pad, staat, ankers):
    """De losse baten boven `onder`, en of die weg het bedrijfsresultaat bereikt.

    Alleen het standaardbegrip is het eindpunt. Een eigen post die eraan is verankerd kan een tussentotaal zijn: zij
    sluit de weg alleen af als er geen later bedrijfsresultaat volgt.
    """
    if onder in _RESULTAAT:
        return [], True
    wegen = []
    for totaal, delen in staat.items():
        if onder in delen and totaal not in pad:
            los = [p for post, gewicht in delen.items() if post not in pad
                   for p in _positief(post, gewicht * delen[onder], staat, ankers)]
            verder, bereikt = _tot_resultaat(totaal, (*pad, totaal), staat, ankers)
            wegen.append((los + verder, bereikt))
    raak = [los for los, bereikt in wegen if bereikt]
    if not raak and _verankerd(onder, _RESULTAAT, ankers):
        return [], True
    return [p for los in raak or [los for los, _ in wegen] for p in los], bool(raak)


def _positief(post, teken, staat, ankers):
    """De post zelf als zij meetelt en omzet kan zijn, en anders elk zulk onderdeel. De betekenis van een totaal, zoals
    overige baten of lasten, bewijst niet waaruit het bestaat."""
    if teken > 0 and not _bekend(post, ankers):
        return [post]
    return [p for deel, gewicht in staat.get(post, {}).items() for p in _positief(deel, teken * gewicht, staat, ankers)]


def _getoond(post, staat):
    """De post zelf en alles waaruit de staat haar opbouwt."""
    gezien, stapel = [], [post]
    while stapel:
        post = stapel.pop()
        if post not in gezien:
            gezien.append(post)
            stapel.extend(staat.get(post, ()))
    return gezien


def _onverklaard(post, staat, ankers):
    if not _bekend(post, ankers):
        # Een eigen subtotaal is verklaard als elk onderdeel dat is.
        delen = staat.get(post) if voorvoegsel(post) not in _STANDAARD else None
        return [t for d in delen for t in _onverklaard(d, staat, ankers)] if delen else [post]
    if post in _BREDE_LASTEN:
        return [t for d in staat.get(post, ()) for t in _onverklaard(d, staat, ankers)]
    return []
