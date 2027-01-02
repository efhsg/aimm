"""De winst per aandeel en het aantal aandelen, rechtstreeks uit de publicatie.

De verwaterde winst per aandeel van het laatste boekjaar en van het jaar ervoor komt uit dezelfde publicatie en
onder hetzelfde begrip, zodat beide jaren op dezelfde basis staan. Per jaar staat elk bedrag bij de soort aandelen
waarvoor de publicatie het meldt; `alle` betekent zonder uitsplitsing. Welke soort telt, beslist de analyse.
`verslagen` geeft daarnaast per jaarverslag wat elke versie over haar eigen en eerdere boekjaren meldt en vanaf welke dag zij
aantoonbaar bekend was (`bekend_op`, met in `bekend_soort` waar die dag vandaan komt). Bij ESEF staat erbij wanneer de jaarrekening is
goedgekeurd en welke omruil van één op één het verslag meldt; `normalisatie/wissel.py` gebruikt dat. `zonder_winst` noemt de dag
van elk ander jaarverslag dat de SEC-levering kent: het geeft geen winst, maar bewijst wel dat er een verslag was. Welk bedrag bij een boekjaar hoort, beslist `normalisatie/historie.py`, dat ook de splitsingen kent. `boekjaren` geeft de winst per aandeel van
elk getoond boekjaar op één aandelenbasis, alleen uit de jaarverslagen (`normalisatie/winstreeks.py`).

Het aantal aandelen komt bij ESEF uit XBRL als het laatste jaarverslag het op het verslageinde meldt (`_uitstaand`), en alleen anders
uit het AFM-register (`geplaatst.py`), met de reden. Een totaal van het SEC-voorblad telt alleen zolang de onderneming het nog meldt: `vervalt` noemt de dag
vanaf wanneer het niet meer telt, met de reden. Het aantal komt met het bewijs of alleen gewone aandelen uitstaan: bij SEC het voorblad en de stand van
de preferente aandelen, bij ESEF een volledig gelezen zin in het tekstblok over het aandelenkapitaal die voor het
verslageinde één soort noemt, of verklaringen elders in hetzelfde jaarverslag die samen hetzelfde bewijzen. Zonder dat bewijs blijft `enige_soort` open.
Noemt het SEC-voorblad meer soorten gewone aandelen, dan geeft `soorten` hun aantal samen en wat het 10-K erover meldt om het te toetsen (`_soorten`).
Daarnaast staat het gewogen verwaterde aantal uit de verslagen zelf erbij: `jaarcijfer` over het laatste boekjaar en bij SEC ook `controle`,
over de nieuwste periode. De analyse rekent daarmee na of het aantal compleet is.
"""

from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from ..boekjaren import MAX_BOEKJAREN
from . import geplaatst, koppeltabellen, winstreeks
from .lezers.sec import aandelenfeiten, indieningen, regels, standaardfeiten
from .lezers.toelichting import enige_soort
from .lezers.xbrl import DEI, US_GAAP, aandelensoort, beste_feit, boekjaar, per_aandeel, samengesteld, valuta, zelfde_bedrag
from .publicaties import geldend

_IFRS = koppeltabellen.ifrs("gedeeld")["per_aandeel"]
_US = koppeltabellen.us_gaap("gedeeld")["per_aandeel"]
_VERMOGENSAS = koppeltabellen.ifrs("gedeeld")["boekwaarde"]["as"]
TOELICHTING = _IFRS["toelichting_kapitaal"]
_SOORTEN = {_IFRS["gewoon"]: "gewoon", _IFRS["preferent"]: "preferent"}
# Elk SEC-begrip over preferente aandelen met de naam voor de belegger.
_PREFERENT = {_US["preferent_uitstaand"]: "Uitstaande preferente aandelen",
              _US["preferent_uitgegeven"]: "Uitgegeven preferente aandelen",
              **dict.fromkeys(_US["preferent_kapitaal"], "Preferent aandelenkapitaal")}
# Waaraan een verslagperiode te herkennen is, los van het gewogen aantal.
_RESULTAAT = {*_US["winst"], *_US["winst_voortgezet"], *_US["winst_onverwaterd"], koppeltabellen.us_gaap("gedeeld")["nettowinst"]}
_JAARVERSLAG = {"10-K", "10-K/A"}
_VERSLAG = _JAARVERSLAG | {"10-Q", "10-Q/A"}
# In een wekenjaar kan dezelfde periode een week meer tellen, en de lijst met indieningen een iets ander einde noemen.
WEEK = timedelta(days=8)


def _dag_ervoor(start):
    return (date.fromisoformat(start) - timedelta(days=1)).isoformat()


def _getal(waarde):
    try:
        getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
    except InvalidOperation:
        return None
    return getal if getal is not None and getal.is_finite() else None


def _jaarlang(start, eind):
    """Een heel boekjaar. De overgang van een wekenjaar naar een kalenderjaar duurt enkele dagen langer dan 52 weken."""
    return 363 <= (date.fromisoformat(eind) - date.fromisoformat(start)).days <= 370


def _jaren(opgaven, eind, begrippen):
    """Kies het begrip en geef het boekjaar en elk aansluitend eerder jaar, of de reden waarom dat niet kan.
    `opgaven` zijn (begrip, start, eind, valuta, soort, waarde, feit)."""
    jaar = boekjaar(date.fromisoformat(eind))
    for voortgezet, groep in enumerate((begrippen["winst"], begrippen["winst_voortgezet"])):
        for begrip in groep:
            laatste = [o for o in opgaven if o[0] == begrip and o[2] == eind]
            if not laatste:
                continue
            if len({(o[1], o[3]) for o in laatste}) > 1:
                return {"reden": f"De winst per aandeel over {jaar} staat in meer dan één periode of valuta."}
            munt, jaren, rijen = laatste[0][3], [], laatste
            while rijen:
                start, dag = rijen[0][1:3]
                jaren.append({"jaar": boekjaar(date.fromisoformat(dag)), "eind": dag, "bedragen": _per_soort(rijen)})
                rijen = [o for o in opgaven if o[0] == begrip and o[2] == _dag_ervoor(start) and o[3] == munt]
            return {"valuta": munt, "voortgezet": bool(voortgezet), "jaren": jaren}
    return {"reden": f"Het jaarverslag over {jaar} meldt geen verwaterde winst per aandeel als XBRL-bedrag."}


def _eerder_bekend(uitkomst, vervangen):
    """Welke jaren uit een geldende indiening een vervangen indiening al gelijk meldde, met de dag waarop die bekend was. Alleen die dag
    telt nog: de bedragen en hun bron komen uit de geldende indiening. `vervangen`: per publicatie haar opgaven, zoals voor `_jaren`."""
    uit = []
    for pub, opgaven in vervangen.items():
        gemeld = {}
        for *post, waarde, _ in opgaven:
            gemeld.setdefault(tuple(post), set()).add(waarde)

        def gelijk(soort, bedrag):
            f = bedrag.get("feit")
            return f and gemeld.get((f["begrip"], f["start"], f["eind"], f["eenheid"], soort)) == {Decimal(bedrag["waarde"])}

        if jaren := [j["jaar"] for j in uitkomst.get("jaren", ()) if all(gelijk(s, b) for s, b in j["bedragen"].items())]:
            uit.append({"bekend_op": pub.bekend_op[:10], "bekend_soort": _bekend_soort(pub), "jaren": jaren})
    return {"eerder_bekend": uit} if uit else {}


def _winst(jaren, eind, controle):
    """Het laatste boekjaar en het jaar ervoor uit de uitkomst van `_jaren`, met hun controleperiode."""
    open_ = {"boekjaar": boekjaar(date.fromisoformat(eind)), "eind": eind}
    if "reden" in jaren:
        return {**open_, **jaren}
    twee = [{k: v for k, v in j.items() if k != "eind"} for j in jaren["jaren"][:2]]
    return {**open_, **jaren, "jaren": twee, **controle}


def _verslag(eind, versies):
    return {"boekjaar": boekjaar(date.fromisoformat(eind)), "eind": eind, "versies": versies}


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
    if keuze := bron.valuta_uitleg(referentie, eind, eenheid):
        feit["valutakeuze"] = keuze
    return feit


# ---------------------------------------------------------------- ESEF


def esef(feiten, toelichtingen, bron, bestanden):
    """Uit de publicatie(s) over het laatste boekjaar. `feiten`: per publicatie de feiten in valuta per aandeel en in aandelen, ook van een
    indiening die een latere heeft vervangen."""
    # Naast de getoonde boekjaren het verslag ervoor: dat laat zien op welke aandelenbasis het oudste jaar staat.
    einden = sorted({p.verslagperiode for p in feiten})[-MAX_BOEKJAREN - 1:]
    eind = einden[-1]
    per_eind = {e: sorted((p for p in feiten if p.verslagperiode == e), key=lambda p: p.referentie) for e in einden}
    opgaven = {pub: _opgaven(pub, feiten[pub], bron) for pubs in per_eind.values() for pub in pubs}
    # Eén keuze per verslagjaar, voor de actuele winst en elke historische reeks. Een vervangen indiening is nergens de bron van een bedrag;
    # zij staat achteraan in het verslag, zodat vaststaat wanneer het boekjaar voor het eerst bekend was.
    jaren = {}
    for e, pubs in per_eind.items():
        geldig, reden = geldend(pubs, bron)
        actueel = {pub: {"reden": reden} if reden else _jaren(opgaven[pub], e, _IFRS) for pub in geldig}
        vervangen = {pub: opgaven[pub] for pub in pubs if pub not in actueel}
        jaren[e] = {**{pub: {**o, **_eerder_bekend(o, vervangen)} for pub, o in actueel.items()},
                    **dict.fromkeys(vervangen, {"reden": "Een latere indiening over hetzelfde boekjaar heeft deze vervangen."})}
        if e == eind:
            recent, winst = geldig, _uit_een_indiening([_winst(o, eind, _controle(pub, eind, bestanden)) for pub, o in actueel.items()])
    verklaard = {pub: v for e, per_pub in jaren.items() for pub in per_pub if (v := bron.verklaringen(pub.referentie, e))}

    def omruil(pub):
        """Wat het verslag over een omruil van aandelen zegt en wanneer zijn jaarrekening is goedgekeurd."""
        if (v := verklaard.get(pub)) is None:
            return {}
        return {"goedgekeurd": v.goedgekeurd, "een_op_een": v.een_op_een, "link": bron.feit(pub.referentie, None, pub.verslagperiode, None, None)[2]}

    verslagen = [_verslag(e, [{**o, **omruil(pub), "referentie": pub.referentie, "soort": "ESEF",
                               "bekend_op": _controle(pub, e, bestanden)["bekend_op"], "bekend_soort": _bekend_soort(pub)} for pub, o in per_pub.items()])
                 for e, per_pub in jaren.items()]
    soorten = {soort for pub in recent for _, _, dag, _, soort, *_ in opgaven[pub] if dag == eind}
    omgeruild = [{**v.vervanging, "referentie": pub.referentie, "link": bron.feit(pub.referentie, None, eind, None, None)[2]}
                 for pub, v in verklaard.items() if pub in recent and v.vervanging]
    # IFRS kent geen standaardbegrip voor de verhouding van een splitsing; dan tellen alleen gelijke vergelijkende cijfers.
    return {"winst": winst, "verslagen": verslagen, "boekjaren": winstreeks.boekjaren(verslagen),
            "vervanging": max(omgeruild, key=lambda v: v["datum"], default=None),
            "aantal": actueel_aantal({**_uitstaand(recent, feiten, bron), "enige_soort": _enige_soort(
                recent, toelichtingen, bron, boekjaar(date.fromisoformat(eind)), soorten,
                [(pub, v.klassen) for pub, v in verklaard.items() if pub in recent and v.klassen])}, bestanden)}


def begrens(aandeel, onbereikbaar):
    """Laat open wat op een onbereikbaar bestand rust. Bij een nieuwer jaarverslag zijn dat de winst en het bewijs voor
    één soort aandelen. Over hetzelfde boekjaar is het alleen dat bewijs: elke indiening van het verslag telt daarvoor mee.
    Met `onbereikbaar` weet de analyse dat ook narekenen het ongelezen verslag niet vervangt."""
    eind, aantal = aandeel["winst"]["eind"], aandeel["aantal"]
    if nieuwer := next((b for b in onbereikbaar if b["soort"] == "jaarverslag" and b["eind"] > eind), None):
        reden = f"Het jaarverslag over {nieuwer['boekjaar']} is gepubliceerd, maar was niet op te halen."
        return {**aandeel, "winst": {"boekjaar": nieuwer["boekjaar"], "eind": nieuwer["eind"], "reden": reden},
                "verslagen": [*aandeel["verslagen"], _verslag(nieuwer["eind"], [{"reden": reden}])],
                "aantal": {**aantal, "enige_soort": {"stand": "open", "onbereikbaar": True, "reden": reden, "bronnen": []}}}
    gemist = next((b for b in onbereikbaar if b["eind"] == eind), None)
    if gemist and aantal["enige_soort"]["stand"] != "meer":
        landen = f" ({', '.join(gemist['landen'])})" if gemist["landen"] else ""
        reden = (f"Het {gemist['soort']} over {gemist['boekjaar']}{landen} was niet {'te lezen' if gemist.get('onleesbaar') else 'op te halen'}. Dit bewijs geldt pas als elke "
                 "indiening van het verslag is gelezen.")
        return {**aandeel, "aantal": {**aantal, "enige_soort": {**aantal["enige_soort"], "stand": "open", "onbereikbaar": True, "reden": reden}}}
    return aandeel


def _opgaven(pub, feiten, bron):
    uit = []
    for f in feiten:
        if not f.valuta_per_aandeel or not valuta(f.valuta_per_aandeel) or f.periode is None or not f.uitsplitsing.keys() <= {_IFRS["soortas"]}:
            continue
        start, dag = f.periode
        if not start or not _jaarlang(start, dag.isoformat()):
            continue
        lid = next(iter(f.uitsplitsing.values()), None)
        soort = "alle" if not f.uitsplitsing else _SOORTEN.get(lid, "onbekend")
        dag = dag.isoformat()
        uit.append((f.begrip, start, dag, f.valuta_per_aandeel, soort, _getal(f.waarde),
                    _feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start, dag), f.begrip, f.waarde,
                          f.valuta_per_aandeel, f.id)))
    return uit


def _uitstaand(publicaties, feiten, bron):
    """Het aantal uitstaande aandelen op het verslageinde volgens alle indieningen van het jaarverslag samen: rechtstreeks gemeld en
    anders uitgegeven min ingekocht. Meldt XBRL het niet eenduidig, dan levert het AFM-register het uitgegeven aantal, met de reden.
    `methode` zegt hoe het aantal is vastgesteld. Bij `afgeleid` is het de som van de `bijdrage` van elke post, met haar `rol`."""
    eind = publicaties[0].verslagperiode
    verslag = f"jaarverslag over {boekjaar(date.fromisoformat(eind))}"
    gelezen = [_standen(pub, feiten.get(pub, ()), bron) for pub in publicaties]
    klassen = {(f["lid"], f["waarde"]): f for _, soorten, _ in gelezen for f in soorten}
    per_soort = {"per_soort": list(klassen.values())} if klassen else {}
    if standen := [s for s, *_ in gelezen if s]:
        waarde, _ = beste_feit([s[:2] for s in standen])
        if waarde is None:
            anders = sorted({f"{s[0]:f}" for s in standen if s[0] is not None})
            return {"bron": "ESEF", "opgaven": [], **per_soort, "reden": (
                f"Meer indieningen van het {verslag} melden een verschillend aantal aandelen: {' en '.join(anders)}."
                if len(anders) > 1 else f"Het {verslag} meldt tegenstrijdige aantallen aandelen.")}
        waarde, _, bewijs = min(standen, key=lambda s: (s[2]["methode"] == "afgeleid", s[1]))
        return {"bron": "ESEF", "opgaven": [{"waarde": f"{waarde:f}", "peildatum": eind, **bewijs}], **per_soort}
    if per_soort:
        return {"bron": "ESEF", "opgaven": [], **per_soort, "reden": f"Het {verslag} meldt het aantal per soort aandelen, zonder totaal."}
    return {"bron": geplaatst.BRON, "begrip": _IFRS["uitgegeven"], "eenheid": "aandelen", "verslageinde": eind, "ontbreekt": " ".join(
        [f"Het {verslag} meldt het aantal uitstaande aandelen niet eenduidig in XBRL." if any("uitstaand" in g for *_, g in gelezen)
         else f"Het {verslag} meldt het aantal uitstaande aandelen niet in XBRL.",
         *(["Het meldt wel uitgegeven aandelen, maar geen ingekochte aandelen die er eenduidig bij horen."]
           if any("uitgegeven" in g for *_, g in gelezen) else [])])}


def _standen(pub, feiten, bron):
    """(stand, per soort, gemeld) uit één indiening. `stand`: (aantal, afronding, bewijs), met None als aantal bij tegenspraak, of None.
    `gemeld`: van welke begrippen er een aantal op het verslageinde staat."""
    eind, kapitaal, ingekocht = pub.verslagperiode, _IFRS["geplaatst_lid"], _IFRS["ingekocht_lid"]
    standen, onderdelen = {"uitstaand": {}, "uitgegeven": {}}, {"uitstaand": set(), "uitgegeven": set()}
    for f in feiten:
        soort = next((s for s in standen if f.begrip == _IFRS[s]), None)
        if (soort is None or not f.in_aandelen or f.periode is None or f.periode[0] or (waarde := _getal(f.waarde)) is None
                or not f.uitsplitsing.keys() <= {_VERMOGENSAS, _IFRS["soortas"]}):
            continue
        # Ook een onderdeel dat alleen bij een eerder jaar staat, zegt dat een ander onderdeel niet het geheel is.
        onderdelen[soort].add(onderdeel := f.uitsplitsing.get(_VERMOGENSAS))
        if f.periode[1].isoformat() == eind:
            standen[soort].setdefault((onderdeel, f.uitsplitsing.get(_IFRS["soortas"])), []).append((waarde, f.marge, f.id))

    def lees(soort, onderdeel, klasse=None):
        """(aantal, afronding, feit) van één post."""
        opgaven = standen[soort][onderdeel, klasse]
        waarde, marge = beste_feit([o[:2] for o in opgaven])
        if waarde is None:
            return None, None, None
        # Een heel getal zonder de decimalen die de omzetting naar JSON soms toevoegt.
        waarde = waarde.quantize(Decimal(1)) if waarde == waarde.to_integral_value() else waarde
        feit = _feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (None, eind), _IFRS[soort], f"{waarde:f}", "aandelen",
                     next(id for w, m, id in opgaven if (w, m) == (waarde, marge)))
        return waarde, marge, {**feit, "lid": klasse or onderdeel} if klasse or onderdeel else feit

    uitstaand, uitgegeven = standen["uitstaand"], standen["uitgegeven"]
    gemeld = {soort for soort, posten in standen.items() if posten}
    plek = None if (None, None) in uitstaand or onderdelen["uitstaand"] - {None} != {kapitaal} else kapitaal
    per_soort = [f for k in uitstaand if k[1] and k[0] in (None, kapitaal) and (f := lees("uitstaand", *k)[2])]
    if (plek, None) in uitstaand:
        waarde, marge, feit = lees("uitstaand", plek)
        return (waarde, marge, {"methode": "gerapporteerd", "feit": feit}) if waarde is None or waarde > 0 else None, per_soort, gemeld
    if per_soort:
        return None, per_soort, gemeld
    if onderdelen["uitgegeven"] - {None} == {kapitaal, ingekocht} and {(kapitaal, None), (ingekocht, None)} <= uitgegeven.keys():
        (geheel, marge, plus), (eigen, ruimte, min_) = lees("uitgegeven", kapitaal), lees("uitgegeven", ingekocht)
        if geheel is None or eigen is None:
            return (None, None, {}), [], gemeld
        # De kolom zegt al dat het ingekochte aandelen zijn; een verslag kan ze met of zonder minteken melden.
        posten = [{"rol": "uitgegeven", "bijdrage": geheel, "feit": plus}, {"rol": "ingekocht", "bijdrage": -abs(eigen), "feit": min_}]
        saldo = sum(p["bijdrage"] for p in posten)
        totaal = {w for w, *_ in uitgegeven.get((None, None), ())}
        if saldo > 0 and totaal <= {geheel, saldo}:
            return (saldo, marge + ruimte, {"methode": "afgeleid", "posten": [{**p, "bijdrage": f"{p['bijdrage']:f}"} for p in posten]}), [], gemeld
    return None, [], gemeld


def _controle(pub, eind, bestanden):
    """Vanaf en tot wanneer een splitsing de basis van deze indiening kan raken. Is de publicatiedag onzeker, dan ligt
    die tussen het boekjaareinde en de dag waarop het register of de levering de indiening kende."""
    if pub.gepubliceerd and not pub.ook_ongedateerd:
        dag = pub.gepubliceerd[:10]
        return {"controle_vanaf": dag, "controle_soort": "publicatie", "bekend_op": dag}
    bekend = pub.bekend_op or bestanden["ESEF-register"].opgehaald_op.isoformat()
    return {"controle_vanaf": eind, "controle_soort": "boekjaareinde", "bekend_op": bekend[:10]}


def _bekend_soort(pub):
    """Of de eerste aantoonbare dag van dit pakket zijn gemelde publicatiedatum is of zijn eerste registratie."""
    return "publicatie" if pub.gepubliceerd and pub.gepubliceerd[:10] == pub.bekend_op[:10] else "register"


def _uit_een_indiening(winsten):
    """Beide jaren uit dezelfde indiening, bij voorkeur een met het vorige jaar. Spreken indieningen over hetzelfde
    boekjaar elkaar tegen, dan blijft dat jaar open: welke aandelenbasis geldt, staat dan niet vast."""
    bruikbaar = [w for w in winsten if "jaren" in w]
    if not bruikbaar:
        return winsten[0]

    def bedragen(w, i):
        return {soort: b["waarde"] and Decimal(b["waarde"]) for soort, b in w["jaren"][i]["bedragen"].items()}

    volledig = [w for w in bruikbaar if len(w["jaren"]) > 1]
    keuze = (volledig or bruikbaar)[0]
    reden = "Meer indieningen over boekjaar {} melden verschillende bedragen per aandeel."
    if any((w["valuta"], w["voortgezet"], bedragen(w, 0)) != (keuze["valuta"], keuze["voortgezet"], bedragen(keuze, 0))
           for w in bruikbaar):
        return {"boekjaar": keuze["boekjaar"], "eind": keuze["eind"], "reden": reden.format(keuze["boekjaar"])}
    if any(bedragen(w, 1) != bedragen(keuze, 1) for w in volledig):
        jaar, vorige = keuze["jaren"]
        open_ = {"waarde": None, "reden": reden.format(keuze["boekjaar"])}
        return {**keuze, "jaren": [jaar, {**vorige, "bedragen": {soort: open_ for soort in vorige["bedragen"]}}]}
    return keuze


def _enige_soort(publicaties, toelichtingen, bron, jaar, soorten, oordelen):
    if "preferent" in soorten or len(soorten - {"alle"}) > 1:
        # `gemeld`: XBRL zelf meldt meer soorten. Dat weerlegt ook een register dat er één noemt.
        return {"stand": "meer", "gemeld": True, "reden": f"Het jaarverslag over {jaar} meldt winst per aandeel voor meer soorten aandelen.",
                "bronnen": []}
    if "onbekend" in soorten:
        return {"stand": "open", "bronnen": [],
                "reden": f"Het jaarverslag over {jaar} meldt winst per aandeel voor een onbekende soort aandelen."}
    gelezen = []
    for pub in publicaties:
        for blok, _, html in toelichtingen.get(pub, ()):
            _, _, link, _ = bron.feit(pub.referentie, None, pub.verslagperiode, None, TOELICHTING, blok=blok)
            gelezen.append({"naam": "Tekstblok over het aandelenkapitaal", "begrip": TOELICHTING,
                            "referentie": pub.referentie, "datum": pub.verslagperiode, "link": link})
            if zin := enige_soort(html, pub.verslagperiode):
                return {"stand": "bewezen", "bronnen": [{**gelezen[-1], "citaat": zin}]}
    # Elke indiening van hetzelfde verslag telt mee: spreekt er een tegen, dan is er geen bewijs.
    if oordelen:
        pub, oordeel = min(oordelen, key=lambda o: ("meer", "open", "bewezen").index(o[1].stand))
        _, _, link, _ = bron.feit(pub.referentie, None, pub.verslagperiode, None, None)
        passages = [{"naam": naam, "begrip": bestand, "onder": kop, "citaat": citaat, "referentie": pub.referentie,
                     "datum": pub.verslagperiode, "link": link} for naam, bestand, kop, citaat in oordeel.passages]
        return {"stand": oordeel.stand, "bronnen": passages, **({"reden": oordeel.reden} if oordeel.reden else {})}
    return {"stand": "open", "bronnen": gelezen, "reden": (
        f"Het tekstblok over het aandelenkapitaal in het jaarverslag over {jaar} zegt niet uitdrukkelijk dat er op het "
        "verslageinde één soort aandelen is. Ook elders in het verslag staat geen herkende verklaring over één klasse. Gewone "
        "aandelen kunnen verschillende rechten hebben."
        if gelezen else f"Het jaarverslag over {jaar} bevat geen tekstblok over het aandelenkapitaal.")}


def gewogen_esef(feiten, bron):
    """Het gewogen gemiddelde verwaterde aantal over het laatste boekjaar volgens alle geldende indieningen van het jaarverslag samen, of None
    als het ontbreekt of niet eenduidig is. Voor een model dat dit aantal niet al per boekjaar normaliseert."""
    eind = max(p.verslagperiode for p in feiten)
    publicaties = geldend(sorted((p for p in feiten if p.verslagperiode == eind), key=lambda p: p.referentie), bron)[0]
    opgaven = [(waarde, f.marge, pub, f) for pub in publicaties for f in feiten.get(pub, ())
               if f.begrip == _IFRS["verwaterd"] and f.in_aandelen and not f.uitsplitsing and f.periode and f.periode[0]
               and f.periode[1].isoformat() == pub.verslagperiode and _jaarlang(f.periode[0], pub.verslagperiode) and (waarde := _getal(f.waarde))]
    waarde, marge = beste_feit([o[:2] for o in opgaven]) if len({o[3].periode for o in opgaven}) == 1 else (None, None)
    if not waarde:
        return None
    pub, f = next((pub, f) for w, m, pub, f in opgaven if (w, m) == (waarde, marge))
    return {"waarde": f"{waarde:f}", "feit": {**_feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (f.periode[0], pub.verslagperiode),
                                                      f.begrip, f"{waarde:f}", "aandelen", f.id), **({"marge": str(marge)} if marge else {})}}


def eerder_aantal(aantal):
    """Het aantal uit een reeks van een eerdere versie die nu niet opnieuw te normaliseren is. Wat uit Fundamentals kwam telt niet meer mee: het
    aantal zelf, en een controlecijfer, dat herkenbaar is doordat er geen verslagfeit bij staat."""
    if "opgaven" in aantal or aantal["bron"] == geplaatst.BRON:
        controles = {k: aantal[k] if (aantal[k] or {}).get("feit") else None for k in ("jaarcijfer", "controle") if k in aantal}
        if aantal["bron"] != "SEC":
            controles.pop("controle", None)  # naast een ESEF-verslag was dat altijd het kwartaalcijfer uit Fundamentals
        return {**{k: v for k, v in aantal.items() if k not in ("jaarcijfer", "controle")}, **controles}
    return actueel_aantal({"bron": geplaatst.BRON, **{k: aantal[k] for k in ("begrip", "eenheid", "ontbreekt", "enige_soort", "per_soort") if k in aantal}}, {})


def actueel_aantal(stand, bestanden):
    """De stand met wat deze levering er nu in het AFM-register over vindt. Meldt de publicatie het aantal zelf, dan verandert er niets."""
    if stand["bron"] != geplaatst.BRON:
        return stand
    return {**{k: v for k, v in stand.items() if k not in ("opgehaald_op", "vindplaats", "meldingen", "reden")}, **geplaatst.stand(bestanden)}


# ---------------------------------------------------------------- SEC


def sec(feiten, alle, bestanden, bron):
    """Uit het laatste 10-K. `feiten`: de us-gaap-feiten met een vastgestelde grondslag, `alle`: elke taxonomie."""
    jaarfeiten = _jaarfeiten(feiten)
    if not jaarfeiten:
        return None
    eind = max(r["end"] for _, _, r in jaarfeiten)
    begrippen = {*_US["winst"], *_US["winst_voortgezet"]}
    gemeld = [(samengesteld(US_GAAP, tag), munt, r) for tag, eenheid, r in jaarfeiten
              if samengesteld(US_GAAP, tag) in begrippen and (munt := per_aandeel(eenheid))]
    # Het boekjaar van een indiening is het laatste jaar waarover zij iets meldt; eerdere jaren zijn vergelijkende cijfers.
    slot, ingediend = {}, {}
    for _, _, r in jaarfeiten:
        slot[r["accn"]] = max(r["end"], slot.get(r["accn"], ""))
        ingediend[r["accn"]] = r["filed"]

    def lees(nummer):
        return _jaren([(begrip, r["start"], r["end"], munt, "alle", _getal(r.get("val")),
                        _feit(bron, nummer, r["filed"], r["filed"], (r["start"], r["end"]), begrip, r.get("val"), munt))
                       for begrip, munt, r in gemeld if r["accn"] == nummer], slot[nummer], _US)

    verslagen = []
    for e in sorted(set(slot.values())):
        nummers = sorted((ingediend[n], n) for n in slot if slot[n] == e)
        # Een aanvulling zonder jaarrekening is geen tweede versie van de winst.
        met_winst = [n for n in nummers if any(r["accn"] == n[1] and r["end"] == e for _, _, r in gemeld)]
        versies = met_winst or nummers[:1]
        verslagen.append(_verslag(e, [{**lees(n), "referentie": n, "soort": "SEC", "bekend_op": dag, "bekend_soort": "indiening"}
                                      for dag, n in versies]))
    laatste = verslagen[-1]["versies"][-1]
    dag = laatste["bekend_op"]
    winst = _winst({k: laatste[k] for k in ("valuta", "voortgezet", "jaren", "reden") if k in laatste}, eind,
                   {"controle_vanaf": dag, "controle_soort": "publicatie", "bekend_op": dag})

    def splitsingen(nummer):
        """De verhouding van een splitsing die deze indiening meldt. Companyfacts laat feiten met een uitsplitsing weg; die staan in
        de instantie."""
        instantie = bestanden.get(f"{nummer}_htm.xml")
        gevonden = [(samengesteld(US_GAAP, tag), r.get("start"), r["end"], r.get("val")) for tag, _, r in regels(feiten) if r["accn"] == nummer]
        gevonden += standaardfeiten(instantie.inhoud, _US["splitsing"]) if instantie else []
        return [_feit(bron, nummer, ingediend[nummer], ingediend[nummer], (start, dag), begrip, waarde, "verhouding")
                for begrip, start, dag, waarde in gevonden if begrip in _US["splitsing"]]

    return {"winst": winst, "verslagen": verslagen, "zonder_winst": _zonder_winst(alle, bestanden, verslagen),
            "boekjaren": winstreeks.boekjaren(verslagen[-MAX_BOEKJAREN - 1:], splitsingen),
            "aantal": _voorblad(alle, bestanden, bron)}


def gewogen_sec(feiten, eind, bron):
    """Het gewogen verwaterde aantal over het laatste boekjaar uit het laatst ingediende 10-K daarover, of None. Voor een model dat dit aantal
    niet al per boekjaar normaliseert."""
    return _nieuwste([r for r in _gewogen(feiten, eind) if r["form"] in _JAARVERSLAG and r["end"] == eind and _jaarlang(r["start"], eind)], bron)


def _gewogen(feiten, eind):
    return [r for eenheid, r in _vanaf(feiten, eind, {_US["verwaterd"]}) if eenheid == "shares"]


def _vanaf(feiten, eind, begrippen):
    """Elke opgave van deze begrippen over een periode tot en met `eind` of later, uit een 10-Q of 10-K."""
    return [(eenheid, r) for tag, eenheid, r in regels(feiten) if samengesteld(US_GAAP, tag) in begrippen
            and r.get("form") in _VERSLAG and r.get("start") and eind <= r["end"] <= r["filed"]]


def _nieuwste(opgaven, bron):
    """Van perioden met hetzelfde einde telt de kortste, van verslagen over dezelfde periode het laatst ingediende. None bij tegenspraak."""
    laatste = max(((r["end"], r["start"], r["filed"], r["accn"]) for r in opgaven), default=None)
    waarden = {_getal(r.get("val")) for r in opgaven if (r["end"], r["start"], r["filed"], r["accn"]) == laatste}
    if len(waarden) != 1 or not (waarde := waarden.pop()) or waarde < 0:
        return None
    tot, van, ingediend, nummer = laatste
    return {"waarde": f"{waarde:f}", "feit": _feit(bron, nummer, ingediend, ingediend, (van, tot), _US["verwaterd"], f"{waarde:f}", "aandelen")}


def met_gewogen_aantal(aandeel, jaarcijfer, feiten=None, bron=None, bestanden=None):
    """De gegevens per aandeel met het ene gewogen verwaterde aantal over het laatste boekjaar, overal waar de analyse het gebruikt: als
    `jaarcijfer`, bij `soorten` als het uit hetzelfde 10-K komt, en met `feiten` van de SEC als `controle` zolang geen verslag een nieuwere
    periode meldt. De nieuwste periode volgt uit het resultaat in de feiten en uit de lijst met indieningen, want Companyfacts kan een
    verslag nog missen. Ontbreekt daarover het gewogen aantal, dan is er geen `controle`: een ouder aantal zegt niets over de nieuwste periode."""
    aantal = {**aandeel["aantal"], "jaarcijfer": jaarcijfer}
    if feiten is not None:
        eind, bekend = aandeel["winst"]["eind"], (jaarcijfer["feit"]["eind"], jaarcijfer["feit"]["start"]) if jaarcijfer else ("", "")
        nieuwste = max((r["end"], r["start"]) for _, r in [*_vanaf(feiten, eind, {*_RESULTAAT, _US["verwaterd"]}), (None, {"end": eind, "start": ""})])
        nieuwer = [r for r in _gewogen(feiten, eind) if (r["end"], r["start"]) > bekend]
        gemist = (date.fromisoformat(nieuwste[0]) + WEEK).isoformat()
        if any(periode > gemist for periode, _ in _bekend(bestanden or {}, _VERSLAG).values()):
            aantal["controle"] = None
        elif nieuwste[0] > eind:
            aantal["controle"] = _nieuwste([r for r in nieuwer if (r["end"], r["start"]) == nieuwste], bron)
        else:
            aantal["controle"] = _nieuwste(nieuwer, bron) if nieuwer else jaarcijfer
    if verslag := (aantal.get("soorten") or {}).get("verslag"):
        zelfde = jaarcijfer and (jaarcijfer["feit"]["referentie"], jaarcijfer["feit"]["eind"]) == (verslag["referentie"], verslag["eind"])
        aantal["soorten"] = {**aantal["soorten"], "verwaterd": jaarcijfer if zelfde else None}
    return {**aandeel, "aantal": aantal}


def _bekend(bestanden, vormen):
    """Per dossiernummer de periode en de indieningsdag van elk verslag in deze vormen dat de lijst met indieningen noemt.

    Een periode die niet vóór de indiening eindigt, is geen verslageinde: de lijst noemt soms de indieningsdag zelf."""
    if "SEC-indieningen" not in bestanden:
        return {}
    try:
        return {i.nummer: (i.periode, i.ingediend) for i in indieningen(bestanden["SEC-indieningen"].inhoud)
                if i.vorm in vormen and i.periode and i.periode < i.ingediend}
    except (AttributeError, KeyError, TypeError, ValueError):
        return {}  # een onleesbare lijst bewijst niets en houdt de jaarcijfers niet tegen


def _zonder_winst(alle, bestanden, verslagen):
    """Elk jaarverslag dat de levering kent en dat geen versie in `verslagen` is, met zijn boekjaar en indieningsdag.

    De lijst met indieningen kan een 10-K noemen die Companyfacts nog mist. Ook een verslag met een strijdige grondslag was bekend."""
    slot = {}
    for _, _, r in (feit for groep in alle.values() for feit in _jaarfeiten(groep)):
        slot[r["accn"]] = max((r["end"], r["filed"]), slot.get(r["accn"], ("", "")))
    gelezen = {versie["referentie"] for verslag in verslagen for versie in verslag["versies"]}
    return [{"boekjaar": boekjaar(date.fromisoformat(eind)), "eind": eind, "bekend_op": dag, "bekend_soort": "indiening"}
            for nummer, (eind, dag) in sorted({**_bekend(bestanden, _JAARVERSLAG), **slot}.items()) if nummer not in gelezen]


def _jaarfeiten(feiten):
    return [(tag, eenheid, r) for tag, eenheid, r in regels(feiten)
            if r.get("form") in _JAARVERSLAG and r.get("start") and r["end"] <= r["filed"]
            and _jaarlang(r["start"], r["end"])]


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
    # Het voorblad noemt het aantal van elke soort gewone aandelen. Een totaal zonder uitsplitsing is er één.
    feiten = _aandelenfeiten(bestanden, jaarverslag)
    op_voorblad = [f for f in feiten if f.begrip == begrip]
    per_soort = "Het voorblad van het laatste 10-K meldt het aantal per soort aandelen." if any(f.leden for f in op_voorblad) else None
    eind = max((r["end"] for _, _, r in _jaarfeiten(alle.get(US_GAAP, {}))), default=jaarverslag[0])
    gestopt = ("Het voorblad van het nieuwste SEC-verslag meldt geen totaal aantal aandelen."
               if not gemeld or gemeld[-1][0] < nieuwste[0] else None)
    zonder_totaal = sorted({dag for dag, _ in verslagen} - {dag for dag, *_ in gemeld})

    def vervalt(ingediend):
        """Een totaal telt niet meer vanaf het eerste latere verslag zonder totaal, en ook niet vanaf een laatste 10-K dat per soort meldt."""
        stop = next((dag for dag in zonder_totaal if dag > ingediend), None)
        if stop and stop < gemeld[-1][0]:  # een onderbreking: een later verslag meldt weer een totaal
            return {"vervalt": {"vanaf": stop, "reden": "Het SEC-voorblad meldde op de koersdatum geen totaal aantal aandelen meer."}}
        if per_soort:
            return {"vervalt": {"vanaf": min(stop or jaarverslag[0], jaarverslag[0]), "reden": per_soort}}
        return {"vervalt": {"vanaf": stop, "reden": gestopt}} if stop else {}

    opgaven = [{"waarde": str(r["val"]), "peildatum": eind, "feit": feit(begrip, r, "aandelen"), **vervalt(ingediend)}
               for ingediend, eind, _, r in gemeld[-4:]]
    uit = {"bron": "SEC", "opgaven": opgaven}
    if per_soort:
        soorten = _soorten(feiten, alle, jaarverslag, bron)
        if soorten and "reden" not in soorten:
            soorten["preferent"] = _preferent(alle, eind, feit, _per_serie(feiten, jaarverslag, eind))[1]
        return {**uit, **({"soorten": soorten} if soorten else {}), "enige_soort": {"stand": "meer", "bronnen": [], "reden": per_soort}}
    if gestopt:
        return {**uit, "enige_soort": {"stand": "open", "bronnen": [], "reden": gestopt}}
    bronnen = [{**opgaven[-1]["feit"], "naam": f"Voorblad {gemeld[-1][3]['form']}: één totaal, zonder uitsplitsing naar soort"}]
    if not op_voorblad:
        return {**uit, "enige_soort": {"stand": "open", "bronnen": bronnen,
                "reden": "Het voorblad van het laatste 10-K ontbreekt in de levering of noemt geen aantal."}}

    nul, andere = _preferent(alle, eind, feit)
    if andere:
        # Alleen de preferente aandelen staan dan het bewijs voor één soort gewone aandelen in de weg.
        return {**uit, "enige_soort": {"stand": "meer", "alleen_preferent": True, "bronnen": bronnen + andere,
                "reden": "De SEC-verslagen melden ook preferente aandelen."}}
    if not nul:
        return {**uit, "enige_soort": {"stand": "open", "bronnen": bronnen,
                "reden": "De SEC-verslagen melden geen aantal preferente aandelen op of na het einde van boekjaar "
                         f"{boekjaar(date.fromisoformat(eind))}."}}
    return {**uit, "enige_soort": {"stand": "bewezen", "bronnen": bronnen + nul[:1]}}


def _preferent(alle, eind, feit, series=()):
    """(nul, andere): de standen van preferente aandelen vanaf `eind` die nul aandelen melden, en die boven nul.

    Per begrip telt de nieuwste stand op haar eigen peildatum. Alleen een aantal van nul aandelen bewijst dat er geen
    uitstaan; een kapitaal van nul dollar kan afgerond zijn. Elke stand boven nul wijst wel op een tweede soort.

    `series` zijn de standen boven nul per serie (`_per_serie`). Zij tellen alleen als het begrip geen totaal boven nul op dezelfde dag en geen
    later totaal heeft. Elke serie blijft een eigen feit en wordt niet opgeteld, want een lid kan ook meer series omvatten."""
    standen = {}
    for tag, eenheid, r in regels(alle.get(US_GAAP, {})):
        begrip = samengesteld(US_GAAP, tag)
        if (begrip in _PREFERENT and r.get("form") in _VERSLAG
                and (begrip in _US["preferent_kapitaal"] or eenheid == "shares")):
            standen.setdefault(begrip, []).append((r["end"], r["filed"], r["val"], eenheid, r))
    nul, andere = [], []
    for begrip, naam in _PREFERENT.items():
        if begrip in standen:
            dag = max(s[0] for s in standen[begrip])
            # Tegenstrijdige opgaven op dezelfde dag: een stand boven nul gaat voor.
            *_, waarde, eenheid, r = max((s for s in standen[begrip] if s[0] == dag), key=lambda s: (s[2] != 0, s[1]))
            bewijs = {**feit(begrip, r, "aandelen" if eenheid == "shares" else eenheid), "naam": naam}
            if waarde:
                andere.append(bewijs)
            elif eenheid == "shares":
                nul.append(bewijs)
        else:
            dag = waarde = None
        for (serie, eind_), eenheid, r in series:
            if serie == begrip and (dag is None or eind_ > dag or eind_ == dag and not waarde):
                andere.append({**feit(begrip, r, "aandelen" if eenheid == "shares" else eenheid), "naam": f"{naam} · {aandelensoort(r['lid'])}", "lid": r["lid"]})
    # Alleen een stand op of na het verslageinde telt; een vergelijkend cijfer van eerder zegt niets over nu.
    return tuple([b for b in lijst if b["eind"] >= eind] for lijst in (nul, andere))


def _aandelenfeiten(bestanden, jaarverslag):
    """De feiten over aandelen en winst per aandeel in het laatste 10-K, of leeg zonder leesbare bijlage."""
    bestand = bestanden.get(f"{jaarverslag[1]}_htm.xml") if jaarverslag else None
    if bestand is None:
        return []
    try:
        return aandelenfeiten(bestand.inhoud, {_US["uitstaand"], *_US["winst_onverwaterd"], *_PREFERENT})
    except SyntaxError:  # ook elke fout van de XML-lezer
        return []


def _per_serie(feiten, jaarverslag, vanaf):
    """((begrip, dag), eenheid, opgave) van elke preferente serie boven nul in het laatste 10-K, op de nieuwste dag van haar begrip vanaf
    `vanaf`. Companyfacts laat feiten met een uitsplitsing weg; een totaal zonder uitsplitsing komt daar juist vandaan en telt hier niet."""
    ingediend, nummer = jaarverslag
    per_serie = {}
    for f in feiten:
        if (f.begrip in _PREFERENT and f.leden and _naar_soort(f) and not f.start and f.eind and f.eind >= vanaf and f.eenheid
                and (f.begrip in _US["preferent_kapitaal"] or f.eenheid == "shares")):
            per_serie.setdefault((f.begrip, f.eind, f.eenheid, _lid(f)), []).append((f.bedrag, f.marge))
    laatste = {}
    for begrip, dag, *_ in per_serie:
        laatste[begrip] = max(dag, laatste.get(begrip, dag))
    uit = []
    for (begrip, dag, eenheid, lid), opgaven in per_serie.items():
        # Bij tegenstrijdige opgaven gaat een stand boven nul voor, zoals bij de totalen.
        waarde = beste_feit(opgaven)[0] or max((w for w, _ in opgaven if w is not None), default=None)
        if waarde and dag == laatste[begrip]:
            uit.append(((begrip, dag), eenheid, {"accn": nummer, "filed": ingediend, "end": dag, "val": f"{waarde:f}", "lid": lid}))
    return uit


def _soorten(feiten, alle, jaarverslag, bron):
    """Bij meer soorten gewone aandelen het aantal van alle soorten samen, met wat het laatste 10-K erover meldt om het te toetsen, of de
    reden waarom er geen aantal is. None als het voorblad geen twee soorten noemt. Of het aantal telt, beslist de analyse.

    `opgaven`, van oud naar nieuw: de som van het voorblad en elk totaal dat een balans sindsdien rechtstreeks meldt. `winst`: elke gewone
    winst per aandeel over het boekjaar, met `lid` als zij voor één soort geldt. Een bedrag zonder uitsplitsing komt uit Companyfacts, een bedrag
    per soort uit de instantie, want daar laat Companyfacts het weg. `verwaterd` vult `met_gewogen_aantal` voor het boekjaar van `verslag`."""
    ingediend, nummer = jaarverslag

    def feit(begrip, start, eind, waarde, eenheid):
        return _feit(bron, nummer, ingediend, ingediend, (start, eind), begrip, f"{waarde:f}", eenheid)

    voorblad = [f for f in feiten if f.begrip == _US["uitstaand"]]
    if len({f.onderneming for f in voorblad}) > 1 or not all(_naar_soort(f) for f in voorblad):
        return {"reden": "Het voorblad van het laatste 10-K splitst het aantal niet alleen naar aandelensoort uit, maar bijvoorbeeld ook naar rechtspersoon. "
                         "Die aantallen telt AIMM niet op."}
    per_lid = {}
    for f in voorblad:
        per_lid.setdefault(_lid(f), []).append((f.bedrag, f.marge))
    per_lid = {lid: beste_feit(opgaven) for lid, opgaven in per_lid.items()}
    totaal, dagen = per_lid.pop(None, None), {f.eind for f in voorblad}
    if len(per_lid) < 2:
        return None
    if len(dagen) > 1 or None in dagen:
        return {"reden": "Het voorblad van het laatste 10-K meldt de soorten aandelen niet op één peildatum."}
    som, marge = (sum(w[i] or 0 for w in per_lid.values()) for i in (0, 1))
    if any(w is None for w, _ in per_lid.values()) or totaal and (totaal[0] is None or not zelfde_bedrag(som, marge, *totaal)):
        return {"reden": "Het voorblad van het laatste 10-K spreekt zichzelf tegen over het aantal aandelen."}
    dag, = dagen
    opgaven = [{"waarde": f"{som:f}", "peildatum": dag, "methode": "opgeteld", "posten": [
        {"lid": lid, "rol": aandelensoort(lid), "bijdrage": f"{w:f}", "feit": feit(_US["uitstaand"], None, dag, w, "aandelen")} for lid, (w, _) in per_lid.items()]}]

    balansen = {}
    for tag, eenheid, r in regels(alle.get(US_GAAP, {})):
        if samengesteld(US_GAAP, tag) == _US["totaal_balans"] and eenheid == "shares" and r.get("form") in _VERSLAG and dag <= r["end"] <= r["filed"]:
            balansen.setdefault(r["end"], {}).setdefault((r["filed"], r["accn"]), set()).add(_getal(r.get("val")))
    for eind, indieningen_ in sorted(balansen.items()):
        (bekend_op, referentie), waarden = max(indieningen_.items())
        waarde = next(iter(waarden)) if len(waarden) == 1 else None
        opgaven.append({"peildatum": eind, **({"waarde": None, "reden": "De laatste balans meldt tegenstrijdige aantallen aandelen."} if waarde is None else {
            "waarde": f"{waarde:f}", "feit": _feit(bron, referentie, bekend_op, bekend_op, (None, eind), _US["totaal_balans"], f"{waarde:f}", "aandelen")})})

    slot = max((r["end"] for _, _, r in _jaarfeiten(alle.get(US_GAAP, {})) if r["accn"] == nummer), default=None)
    jaar = {}
    for tag, eenheid, r in _jaarfeiten(alle.get(US_GAAP, {})):
        if r["accn"] == nummer and r["end"] == slot and (begrip := samengesteld(US_GAAP, tag)) in _US["winst_onverwaterd"]:
            jaar.setdefault((begrip, r["start"], eenheid, None), []).append((_getal(r.get("val")), Decimal(0)))
    for f in feiten:
        if f.begrip in _US["winst_onverwaterd"] and f.leden and _naar_soort(f) and f.start and f.eind == slot and _jaarlang(f.start, slot) and f.eenheid:
            jaar.setdefault((f.begrip, f.start, f.eenheid, _lid(f)), []).append((f.bedrag, f.marge))
    winst = []
    for (begrip, start, eenheid, lid), gemeld in jaar.items():
        waarde, _ = beste_feit(gemeld)
        munt = per_aandeel(eenheid)
        if munt:
            winst.append({"begrip": begrip, "start": start, "valuta": munt, "waarde": None if waarde is None else f"{waarde:f}",
                          **({"lid": lid, "rol": aandelensoort(lid)} if lid else {}),
                          **({} if waarde is None else {"feit": feit(begrip, start, slot, waarde, munt)})})
    return {"opgaven": opgaven, "winst": winst, "verslag": {"referentie": nummer, "eind": slot}, "verwaterd": None}


def _naar_soort(f):
    """Of dit feit geen uitsplitsing heeft, of alleen een naar aandelensoort."""
    return not f.leden or len(f.leden) == 1 and f.leden[0][0] == _US["soortas"]


def _lid(f):
    return f.leden[0][1] if f.leden else None
