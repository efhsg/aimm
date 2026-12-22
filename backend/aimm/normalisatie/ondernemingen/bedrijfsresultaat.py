"""Omzet, bedrijfsresultaat en de onderliggende bedrijfskosten."""

from dataclasses import replace


from ..publicaties import actuele_opgaven
from ..gedeeld import enkelvoudig, groepsstaat, segmentstaat, staatkoppen, uitgesplitst
from ..lezers.xbrl import IFRS, US_GAAP, voorvoegsel
from ..xbrl import bereik, controleer_bedragen
from .groepsstaat import _bedrag
from .resultatenrekening import (_ACCIJNZEN, _BELASTINGEN, _BRUTO, _BRUTO_IFRS, _CONTRACT, _GOEDEREN,
                                 _GOEDERENKOSTEN, _IFRS, _INCLUSIEF, _KOSTENPOSTEN, _KOSTPRIJS, _KOSTPRIJS_US,
                                 _BREED, _LASTEN, _NETTO, _OMZET, _RESULTAAT, _ROUTE, _STANDAARD, _US, _WINST,
                                 Invoer, NietVanToepassing, Onzeker, Rol, _raakt_buiten, _verankerd,
                                 batenstaat, extra_omzet, omzetposten)
from .omzetketen import OMZET_UIT_STAAT, omzet_uit_staat, onderdelen
from .strategieen import (gerapporteerd, gescheiden_lasten, ifrs_uitsplitsing, lasten_met_rente,
                          us_gaap_uitsplitsing)


# De winst van de hele groep, inclusief minderheidsbelangen, of de nettowinst.
_GROEPSWINST = {_IFRS["nettowinst"], _US["nettowinst"], _US["kasstroom"]["groepswinst"]}
# Omzetbegrippen die belasting volgens hun eigen omschrijving uitsluiten.
_EXCLUSIEF = set(_US["omzet_exclusief_belasting"])
# Alle standaardposten die een open omzet of bedrijfsresultaat kunnen toelichten.
_GEMELD = {"omzet": OMZET_UIT_STAAT | {_GOEDEREN, _INCLUSIEF}, "resultaat": set(_RESULTAAT)}


_EIGEN_POST = ("Dit is een eigen post van de onderneming. De publicatie koppelt haar aan de standaardpost, maar bewijst "
               "niet dat zij precies hetzelfde omvat")


def _accijnsstructuur(staten, ankers):
    """Wat de rekenrelaties van de geconsolideerde winststaat over belasting in de omzet zeggen.

    Per totaal dat precies omzet min een belastingpost is: het omzetbegrip en die post.
    Twijfel als een belastingpost op een andere manier in of van de omzet wordt geteld.
    """
    omzetbegrippen = {*_OMZET, _CONTRACT, _GOEDEREN, _INCLUSIEF}
    netto, twijfel = {}, False
    for pre, cal in (staten or {}).values():
        if not groepsstaat(pre, "resultaat"):
            continue
        for totaal, delen in cal.items():
            belasting = [t for t, w in delen.items() if _verankerd(t, _BELASTINGEN, ankers)]
            if not belasting:
                continue
            omzet = [t for t, w in delen.items() if w == 1 and t in omzetbegrippen]
            if totaal in omzetbegrippen:
                twijfel = True  # de belastingpost is in de omzet opgenomen
            elif omzet and len(delen) == 2 and delen[belasting[0]] == -1:
                netto.setdefault(totaal, set()).add((omzet[0], belasting[0]))
            elif omzet:
                twijfel = True
    return netto, twijfel


def _omzet(posten, staten=None, ankers=(), goederen=False, contract=False, kandidaat=None, onbewezen=None,
           in_staat=False):
    # `kandidaat`: de omzetpost uit de totale baten (Batenstaat). Ook die doorloopt de controles hieronder.
    # `in_staat`: de groepsstaat telt de kandidaat aantoonbaar op in het resultaat (omzetketen).
    # `onbewezen`: per totaal dat het bronbewijs niet als netto-omzet bevestigt de reden.
    if kandidaat:
        tags = [kandidaat]
    else:
        onbewezen = onbewezen or {}
        tags = [t for t in _OMZET if t in posten and t not in onbewezen]
        if not tags and contract:
            tags = [_CONTRACT]
        if not tags and goederen:
            tags = [_GOEDEREN]
        if not tags and (redenen := [onbewezen[t] for t in onbewezen if t in posten and t in _OMZET]):
            return None, [], redenen[0]
    omzet = _bedrag(posten, tags)
    # Een standaardbegrip voor omzet geldt als netto-omzet, tenzij de geconsolideerde staat twijfel wekt.
    netto, twijfel = _accijnsstructuur(staten, ankers)
    if netto or twijfel:
        # Alleen een gerapporteerd nettobedrag dat de rekenrelaties bevestigen en exact aansluit.
        if len(netto) == 1 and not twijfel:
            (totaal, paren), = netto.items()
            if len(paren) == 1:
                (bruto, post), = paren
                waarde, belasting = _bedrag(posten, [totaal]), _bedrag(posten, [post])
                if (omzet is not None and bruto in tags and belasting is not None and belasting > 0
                        and waarde is not None and waarde + belasting == omzet):
                    return waarde, [totaal], None
        return None, [], "Netto-omzet exclusief accijnzen is niet eenduidig"
    if omzet is None:
        if _INCLUSIEF in posten:
            return None, [], "Alleen omzet inclusief belasting gerapporteerd"
        return None, [], "Geconsolideerde netto-omzet ontbreekt of is tegenstrijdig"

    # Een sluitende brutowinst bewijst niet dat de omzet netto is.
    accijnzen = [t for t in posten if t in _ACCIJNZEN]
    belasting = _bedrag(posten, accijnzen)
    inclusief = _bedrag(posten, [_INCLUSIEF])
    bevestigd = belasting and belasting > 0 and inclusief == omzet + belasting
    # Accijns uit de toelichting spreekt een post niet tegen die belasting volgens het begrip zelf uitsluit.
    exclusief = in_staat and set(tags) <= _EXCLUSIEF
    if omzet in posten.get(_INCLUSIEF, ()) or (
            not bevestigd and not exclusief and any(v for t in accijnzen for v in posten[t])):
        return None, [], "Geen eenduidige netto-omzet exclusief accijnzen en verkoopbelastingen"

    kostprijs = _bedrag(posten, _KOSTPRIJS_US)
    bruto = _bedrag(posten, [_BRUTO])
    if kostprijs is not None and bruto is not None and omzet - kostprijs - bruto > abs(omzet) / 1000:
        return None, [], ("Omzet sluit niet aan op kostprijs en brutowinst. "
                          "Netto-omzet exclusief accijnzen is niet eenduidig gerapporteerd.")
    return omzet, tags, None


def _volledige_staat(pre, cal, feiten):
    # Een winststaat onder de algemene winstkop telt alleen met één hoofdkop en een sluitende
    # keten van bedrijfsresultaat tot nettowinst, inclusief alle tussenposten.
    kop = _IFRS["resultaatkop"]
    if _IFRS["winstkop"] in pre and kop not in pre:
        kop = _IFRS["winstkop"]
    if kop not in pre or uitgesplitst(pre):
        return False
    wortels = pre.keys() - {k for regels in pre.values() for k, _, _ in regels}
    takken = {t: [k for k, _, _ in regels] for t, regels in pre.items()}
    winst, bedrijf = _IFRS["nettowinst"], _IFRS["bedrijfsresultaat"]
    if wortels != {kop} or not {winst, bedrijf} <= bereik(takken, wortels):
        return False
    return _keten_sluit(cal, winst, bedrijf, feiten)


def _keten_sluit(cal, winst, bedrijf, feiten):
    """De rekenrelaties lopen eenduidig en sluitend van de winst naar het bedrijfsresultaat, met alle tussenposten."""
    keten, volgorde = {}, [winst]
    totaal = winst
    while totaal != bedrijf:
        delen = cal.get(totaal, {})
        verder = [t for t in delen if bedrijf in bereik(cal, [t])]
        if len(verder) != 1 or delen[verder[0]] != 1 or not delen.keys().isdisjoint(volgorde):
            return False
        keten[totaal] = delen
        volgorde.extend(delen)
        totaal = verder[0]
    return not controleer_bedragen(keten, volgorde, {}, feiten)


def _groepstotaal(pre, cal, tags, feiten):
    """Een winststaat met ook kolommen per onderdeel, waarin het bedrijfsresultaat voor de hele groep geldt.

    De feiten hebben geen dimensie. Het bedrag moet vanaf de groepswinst sluitend zijn opgebouwd en zelf
    sluitend zijn uitgesplitst; anders kan het een segmentbedrag zijn.
    """
    if not staatkoppen(pre, "resultaat") or enkelvoudig(pre):
        return False
    regels = {t for rij in pre.values() for t, _, _ in rij}
    return any(cal.get(bedrijf) and _keten_sluit(cal, winst, bedrijf, feiten)
               and not controleer_bedragen({bedrijf: cal[bedrijf]}, [bedrijf, *cal[bedrijf]], {}, feiten)
               for bedrijf in regels.intersection(tags) for winst in regels & _GROEPSWINST)


def _groepsrelaties(pre, cal, tags, feiten, ankers=()):
    # Een staat met de segmentas is een toelichting per segment. Staat het bedrijfsresultaat
    # daar, dan is het segmentwinst.
    kinderen = {kop: [t for t, _, _ in regels] for kop, regels in pre.items()}
    segment = bool(tags) and segmentstaat(pre) and not (
        bereik(kinderen, kinderen) | bereik(cal, cal)).isdisjoint(tags)
    # Alleen een standaardkop wijst de winst-en-verliesrekening van de groep aan. Een presentatie
    # zonder die kop of met een uitsplitsing per segment of entiteit is een toelichting.
    koppen = staatkoppen(pre, "resultaat")
    wortels = kinderen.keys() - {t for tak in kinderen.values() for t in tak}
    if not koppen and len(wortels) == 1 and _volledige_staat(pre, cal, feiten):
        koppen = wortels
    if pre and (not koppen or (uitgesplitst(pre) and not _groepstotaal(pre, cal, tags, feiten))):
        return {}, {}, set(), segment

    koppen &= bereik(kinderen, wortels)
    regels = bereik(kinderen, koppen)
    # Wat de presentatie alleen onder een andere wortel dan de standaardkop toont, is toelichting.
    alleen_toelichting = bereik(kinderen, wortels) - regels
    pre = {kop: [r for r in pre[kop] if r[0] in regels] for kop in kinderen.keys() & regels}

    # Rekenrelaties leveren ook zelfstandig bewijs. Volg de winsttotalen,
    # of een afzonderlijke uitsplitsing van een gepresenteerd groepstotaal.
    totalen = cal.keys() - {t for delen in cal.values() for t in delen}
    # Een winsttotaal uit alleen de toelichting geeft geen toegang tot
    # de groepsrekening, ook niet via een hoger totaal.
    cal = {t: delen for t, delen in cal.items() if not (t in _WINST and t in alleen_toelichting)}
    totalen &= cal.keys()
    begin = totalen & regels
    if koppen:
        begin |= totalen & _WINST
    else:
        voor, netto = _IFRS["voor_belasting"], _IFRS["nettowinst"]
        if (voor in cal.get(netto, {})
                and any(t in cal.get(voor, {}) for t in (_IFRS["bedrijfslasten"], *_RESULTAAT))):
            begin |= totalen & {netto}
    if koppen or not pre:
        # Een los totaal uit de toelichting of een rekenrol zonder presentatie vraagt zelfstandig
        # groepsbewijs. De groepsomzet of brutowinst min de volledige operationele lasten
        # onderbouwt het bedrag ook als de presentatie het niet of alleen daar toont.
        basis = {*_OMZET, _BRUTO, _BRUTO_IFRS}
        for totaal in totalen.intersection(tags) - regels:
            delen = cal[totaal]
            posten = bereik(cal, delen)
            if posten & alleen_toelichting or any(_raakt_buiten(t, ankers) for t in posten):
                continue
            if totaal in alleen_toelichting:
                lasten = _LASTEN if totaal == _US["bedrijfsresultaat"] else _IFRS["bedrijfslasten"]
                if any(delen == {post: 1, lasten: -1} for post in basis & regels):
                    begin.add(totaal)
            elif (-1 in delen.values() and any(delen.get(t) == 1 for t in basis)
                  and all(t in regels or voorvoegsel(t) in (US_GAAP, IFRS) for t in delen)):
                begin.add(totaal)
    sommen = bereik(cal, begin)
    cal = {t: cal[t] for t in cal.keys() & sommen}
    return pre, cal, regels | sommen, segment


def _winstketen(pre, cal, staten, feiten):
    # Een rekenrol zonder presentatie kan de opbouw van de nettowinst bevatten waar
    # de winststaat alleen de verdeling over de aandeelhouders toont. Alleen één
    # zo'n opbouw telt, alleen met posten die deze winststaat zelf presenteert,
    # en alleen als de hele keten dan sluit. Een opbouw uit een andere toelichting
    # (bijvoorbeeld per segment) presenteert deze staat niet.
    verdeling = _IFRS["winstverdeling"]
    if not pre or cal.get(_NETTO) != verdeling:
        return cal
    opties = [som for boom, som in staten.values() if not boom and som.keys() == {_NETTO}]
    regels = {t for kinderen in pre.values() for t, _, _ in kinderen}
    if (len({tuple(sorted(o[_NETTO].items())) for o in opties}) != 1
            or not opties[0][_NETTO].keys() <= regels
            or controleer_bedragen({_NETTO: verdeling}, [_NETTO, *verdeling], {}, feiten)):
        return cal
    kandidaat = cal | opties[0]
    return kandidaat if _volledige_staat(pre, kandidaat, feiten) else cal


# De zelfstandige strategieën in volgorde van voorrang. De eerste die het bedrag vaststelt of
# onzeker verklaart, beslist; zo blijft een tegenstrijdig gerapporteerd resultaat open.
_STRATEGIEEN = (gerapporteerd.gerapporteerd, lasten_met_rente.lasten_met_rente,
                gescheiden_lasten.gescheiden_lasten, ifrs_uitsplitsing.ifrs_uitsplitsing,
                us_gaap_uitsplitsing.us_gaap_uitsplitsing)


def _invoer(posten, feiten, staten, ankers):
    """De groepsrelaties per rekenrol, eenmaal bepaald voor alle strategieën."""
    aanwezig = posten.keys() | feiten.keys()
    tags = tuple(t for t in _RESULTAAT if t in aanwezig)
    rollen, segment = [], False
    for rol, (pre, berekening) in staten.items():
        berekening = _winstketen(pre, berekening, staten, feiten)
        pre, cal, regels, in_segment = _groepsrelaties(pre, berekening, tags, feiten, ankers)
        segment |= in_segment
        if regels:
            rollen.append(Rol(rol, pre, cal, berekening, frozenset(regels)))
    return Invoer(posten, feiten, staten, ankers, tags, tuple(rollen), segment,
                  _omzetkeuze(batenstaat(rollen, ankers, posten, feiten), posten, staten, ankers))


def _omzetkeuze(baten, posten, staten, ankers):
    """Leg de definitieve omzetkeuze vast bij de Batenstaat: één uitkomst voor afleiding, marge en omloop."""
    if baten is None or not (baten.omzet or baten.reden or baten.kandidaat):
        return baten
    if baten.reden:
        return replace(baten, uitkomst=(None, [], baten.reden))
    uitkomst = _omzet(posten, staten, ankers, kandidaat=baten.omzet or baten.kandidaat)
    if uitkomst[0] is None:
        return replace(baten, omzet=None, reden=uitkomst[2], uitkomst=uitkomst)
    return replace(baten, uitkomst=uitkomst)


def _onbewezen(invoer, breed=False):
    """Totalen die het bronbewijs niet als netto-omzet bevestigt, met de reden."""
    onbewezen = {}
    baten = invoer.baten
    if baten and baten.totaal:
        onbewezen[baten.totaal] = (f"{baten.totaal} is in de groepsstaat het totaal van alle baten vóór de lasten. "
                                   "De uitsplitsing wijst daarin geen netto-omzet aan")
    # Een bewezen onderdeel van een getoonde omzetpost is nooit de volledige omzet, ook niet bij terugval
    # en ook zonder Batenstaat.
    for rol in invoer.rollen:
        for deel, geheel in omzetposten(rol, invoer.posten, invoer.feiten, invoer.ankers)[1].items():
            onbewezen.setdefault(deel, f"{deel} is een bewezen onderdeel van {geheel} en dus niet de volledige "
                                       "netto-omzet")
    # Het brede begrip kan ook overige baten omvatten. Alleen de rekenrelaties van de groepsstaat
    # bevestigen het als omzet: als deel van de brutowinst, van het bedrijfsresultaat of van de
    # sluitende afleiding daarvan (`breed`).
    if not breed and not any(delen.get(_BREED) == 1 for r in invoer.rollen for totaal, delen in r.berekening.items()
               if totaal in (_BRUTO, *_RESULTAAT)):
        onbewezen.setdefault(_BREED, f"De rekenrelaties van de groepsstaat bevestigen {_BREED} niet als netto-omzet "
                                     "in de brutowinst of het bedrijfsresultaat. Het begrip kan ook overige baten omvatten")
    return onbewezen


def _omzetuitkomst(invoer, goederen=False, contract=False, breed=False):
    """De ene omzetkeuze voor marge en omloop: die van de Batenstaat, anders de gewone keuze zonder onbewezen totalen."""
    if invoer.baten and invoer.baten.uitkomst:
        return invoer.baten.uitkomst
    # Zonder Batenstaat maar met het brede totaal in de groepsstaat: dezelfde toets op extra omzet vóór dat totaal.
    for rol in invoer.rollen:
        getoond = extra_omzet(rol, _BREED, invoer.posten, invoer.feiten, invoer.ankers)[0]
        if len(getoond) > 1:
            return None, [], (f"De groepsstaat toont vóór {_BREED} {' en '.join(getoond)}, die elk omzet kunnen zijn. "
                              "Welke de volledige netto-omzet is, is onzeker")
    return _omzet(invoer.posten, invoer.staten, invoer.ankers, goederen, contract,
                  onbewezen=_onbewezen(invoer, breed))


def _bedrijfsresultaat(posten, feiten, staten, ankers=(), invoer=None):
    invoer = invoer or _invoer(posten, feiten, staten, ankers)
    groepsrekening = False
    for strategie in _STRATEGIEEN:
        beslissing = strategie(invoer)
        if not isinstance(beslissing, NietVanToepassing):
            return beslissing
        groepsrekening |= beslissing.groepsrekening

    # Geen strategie past: de meest specifieke reden.
    tags, volledig = invoer.tags, invoer.aanwezig.issuperset(_ROUTE)
    if groepsrekening and not (volledig or tags):
        return Onzeker("De groepsrekening scheidt bedrijfskosten, financiering en overige posten niet eenduidig.")
    if tags and not invoer.segment:
        return Onzeker("De XBRL-relaties bevestigen geen bedrijfsresultaat van de groep.")
    if volledig:
        return Onzeker("Geen eenduidige geconsolideerde XBRL-rekenstaat voor winst vóór belasting.")
    reden = ("Alleen segmentwinst gerapporteerd." if invoer.segment else
             "De XBRL-relaties bevestigen de operationele indeling niet.")
    return Onzeker(reden, gemeld=False)


def _gemelde_posten(veld, invoer):
    """De gemelde posten voor een open bedrag: standaardposten en eigen posten die de publicatie eraan verankert."""
    standaard = _GEMELD[veld]
    eigen = {t for t in invoer.aanwezig - standaard if voorvoegsel(t) not in _STANDAARD
             and _verankerd(t, standaard, invoer.ankers)}
    for tag in sorted(standaard & invoer.aanwezig) + sorted(eigen):
        waarde = _bedrag(invoer.posten, [tag]) if tag in invoer.posten else invoer.feiten[tag][0]
        if waarde is not None:
            yield tag, waarde, tag in eigen


def _niet_gebruikt(veld, invoer, reden):
    """Leg per gemelde post vast waarom zij het open bedrag niet vult."""
    return [[tag, 0, {"waarde": str(waarde), "reden": _EIGEN_POST if eigen else reden}]
            for tag, waarde, eigen in _gemelde_posten(veld, invoer)]


def _jaar(jaar, publicatie, posten, feiten, staten, ankers=()):
    rij = dict(jaar=jaar, publicatie=publicatie.gepubliceerd, referentie=publicatie.referentie,
               schaal=1, bronposten={}, omzet=None, resultaat=None)
    rij["gemeld"] = ["omzet"] if posten.keys() & {*_OMZET, _INCLUSIEF} else []
    invoer = _invoer(posten, feiten, staten, ankers)
    beslissing = _bedrijfsresultaat(posten, feiten, staten, ankers, invoer)
    resultaat = beslissing.bedrag
    # Goederenomzet en contractomzet kunnen deelposten zijn. Alleen de afleiding
    # die ze als volledige omzet bevestigt, mag ze aanwijzen.
    goederen, contract = _GOEDEREN in beslissing.omzet, _CONTRACT in beslissing.omzet
    baten = invoer.baten
    if (goederen or contract or (baten and baten.totaal)) and "omzet" not in rij["gemeld"]:
        rij["gemeld"].append("omzet")
    omzet, tags, reden = _omzetuitkomst(invoer, goederen, contract, _BREED in beslissing.omzet)
    voorbehoud = None
    if omzet is None:
        keten = omzet_uit_staat(invoer)
        if keten.begrip:
            omzet, tags, reden = _omzet(posten, staten, ankers, kandidaat=keten.begrip, in_staat=True)
            voorbehoud = keten.voorbehoud
            if omzet is not None and "omzet" not in rij["gemeld"]:
                rij["gemeld"].append("omzet")
        reden = reden if omzet is not None else keten.reden or reden
    keuze = {**beslissing.onderbouwing, "referentie": publicatie.referentie, "publicatie": publicatie.gepubliceerd}
    if beslissing.gemeld:
        rij["gemeld"].append("resultaat")
    rij["onderbouwing"] = {"resultaat": keuze}
    herkomst = {}
    redenen = [reden] if reden else []
    if reden:
        # De jaarreeks toont deze reden als alle actuele opgaven haar delen.
        rij["onderbouwing"]["omzet"] = {"status": "onbekend", "reden": reden + "."}
    if omzet is not None:
        rij["omzet"] = str(omzet)
        rij["bronposten"]["omzet"] = tags
        herkomst["omzet"] = {
            **({"voorbehoud": voorbehoud} if voorbehoud else {}),
            "onderdelen": [[t, 0, {"waarde": str(feiten[t][0])}] for t in onderdelen(tags[0], invoer)]}
    elif resultaat is not None:
        # Meerdere omzetbegrippen kunnen elk ongewijzigd zijn zonder dat
        # vaststaat welk bedrag de netto-omzet is. Alleen voor de aansluiting.
        gemeld = posten.keys() & {*_OMZET, _INCLUSIEF}
        netto, twijfel = _accijnsstructuur(staten, ankers)
        if (len(gemeld) > 1 and _INCLUSIEF not in gemeld and _bedrag(posten, gemeld) is None
                and not (netto or twijfel or posten.keys() & _ACCIJNZEN)
                and all(feiten.get(t, (None,))[0] is not None and posten[t] == {feiten[t][0]} for t in gemeld)):
            rij["omzetposten"] = {t: str(feiten[t][0]) for t in gemeld}
    if resultaat is not None:
        rij["resultaat"] = str(resultaat)
        rij["bronposten"]["resultaat"] = list(keuze["posten"])
        if beslissing.herkomst:
            herkomst["resultaat"] = beslissing.herkomst
    else:
        redenen.append(beslissing.reden)
    for veld, open_reden in (("omzet", reden), ("resultaat", beslissing.reden if resultaat is None else None)):
        if rij[veld] is None and (niet := _niet_gebruikt(veld, invoer, open_reden)):
            herkomst[veld] = {"niet_gebruikt": niet}
    if herkomst:
        rij["herkomst"] = herkomst
    if redenen:
        rij["reden"] = ". ".join(redenen)
    return rij


def _kosten(rij, opgaven):
    """Neem de twee gerapporteerde bedragen samen over bij de gekozen omzet."""
    bronnen = rij.get("bronnen", {})
    samen = set(bronnen.get("omzet", ())).intersection(bronnen.get("resultaat", ()))
    if not samen or "batenbasis" in rij:
        return
    context = rij["start"], rij["datum"], rij["valuta"]
    kandidaten = [(p, sleutel) for (p, sleutel), (posten, _, _) in opgaven.items()
                  if sleutel == context and (p.referentie in samen or posten.keys() & _KOSTENPOSTEN)]
    bedragen = set()
    bewijs = []
    per_bron = {o["referentie"]: o for o in rij["opgaven"]
                if (o["start"], o["datum"], o["valuta"]) == context}
    for p, sleutel in actuele_opgaven(kandidaten):
        if p.referentie not in samen:
            return
        posten, _, feiten = opgaven[p, sleutel]
        opgave = per_bron[p.referentie]
        omzet = opgave["bronposten"]["omzet"][0]
        bruto = _BRUTO_IFRS if p.verslagperiode else _BRUTO
        tags = (_GOEDERENKOSTEN,) if omzet == _GOEDEREN else _KOSTPRIJS
        kosten = [t for t in tags if t in posten]
        if len(kosten) != 1 or bruto not in posten:
            return
        kost = kosten[0]
        staat = {bruto: {omzet: 1, kost: -1}}
        if controleer_bedragen(staat, (bruto, omzet, kost), posten, feiten):
            return
        bedragen.add((feiten[kost][0], feiten[bruto][0]))
        opgave.update(kostprijs=str(feiten[kost][0]), brutowinst=str(feiten[bruto][0]))
        opgave["bronposten"].update(kostprijs=[kost], brutowinst=[bruto])
        bewijs.append(opgave)
    if len(bedragen) != 1:
        return
    rij["kostprijs"], rij["brutowinst"] = map(str, bedragen.pop())
    for veld in ("kostprijs", "brutowinst"):
        bronnen[veld] = sorted(o["referentie"] for o in bewijs)
        rij["bronposten"][veld] = sorted({t for o in bewijs for t in o["bronposten"][veld]})
        rij.setdefault("herkomst", {})[veld] = {"referentie": bewijs[0]["referentie"]}
