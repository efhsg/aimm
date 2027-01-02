"""De kaart Prijsmaatstaven in de vorm van `cijfer.py`: elke rij van de tabel met haar naam, bedrag, reden, status, berekening en bronnen, en de
zinnen van de tegels. Het gewone rekenmodel en dat van een bank of verzekeraar hebben elk hun eigen rijen.

Rekent niets uit: leest de voltooide uitkomst van `prijs.py` en zegt haar in woorden. Wie een gegeven leverde, komt uit dat gegeven.
"""

from datetime import datetime
from decimal import Decimal
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from .cijfer import cijfer
from .herkomst import bron
from .kasvoorbehoud import betalingen, vastgesteld, voorbehouden
from .kerncijfers import MAANDEN
from .kerncijfers import dagtekst as dag
from .koerskaart import splitsstappen
from .nietzinvol import woorden
from .notatie import getal, groot, jarenreeks, klein, miljoen, opsomming, per_aandeel, per_tekst, winst_per_aandeel, zonder_punt
from .uitkeringskaart import deelredenen, tegenover_kas, uitgekeerd
from .vaststelling import GESCHAT

_TIJDZONE = ZoneInfo("Europe/Amsterdam")
WINST = "Verwaterde winst per aandeel"
_BEURSWAARDE = "Beurswaarde voor het kas- en uitkeringsrendement"
_EFFECT = {"gewoon": "gewoon aandeel", "preferent": "preferent aandeel", "certificaat": "certificaat"}
_ZEKERHEID = {"onzeker": "Een vergoeding op andere instrumenten is niet uitgesloten.",
              "hoogstens": "Bovengrens: het verslag wijst op andere eigenvermogensinstrumenten."}
_TELWOORDEN = ("", "één", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien", "elf", "twaalf")
_ONAFGEROND = "met onafgeronde bedragen."


def prijskaart(u):
    """`rijen`: de tabel van boven naar beneden, elk een `cijfer` met zijn plaats. `tegels`: per maatstaf het cijfer met de zinnen eronder.
    `voorbehoud`: wat per boekjaar bij de bedragen is voorbehouden."""
    if "boekwaarde" in u:
        return {"rijen": _bankrijen(u), "tegels": _banktegels(u), "voorbehoud": []}
    return {"rijen": [*_koersrijen(u), *_jaarrijen(u), *_koers_winstrijen(u), *_twaalfrijen(u), *_gemiddelderijen(u), _aantalrij(u), _beursrij(u), *_kasrijen(u),
                      _uitkeringsrij(u["uitkering"])],
            "tegels": _tegels(u), "voorbehoud": _per_jaar(u)}


# ---------------------------------------------------------------- de vorm


def _rij(veld, naam, bij=None, *, stappen=(), bronnen=(), uit=None, grondslag=False, ook=None, geschat=None, **vast):
    """Eén regel. `bij`: wat onder de naam staat. `grondslag`: een bedrag waarop een maatstaf rust en dat nergens anders open in beeld staat.
    `uit`: de cijfers waaruit het volgt. `ook`: hetzelfde bedrag in de eenheid van de bron."""
    if vast.get("waarde") is None and vast.get("woorden") is None:
        vast |= {"status": None, "grens": None}
        geschat = None
    herkomst = {naam_: delen for naam_, delen in (("stappen", [s for s in stappen if s]), ("bronnen", [b for b in bronnen if b])) if delen}
    return {"veld": veld, "cijfer": cijfer(begrip=naam, geschat=GESCHAT if geschat else None, herkomst=herkomst or None, **vast),
            **{k: v for k, v in (("bij", bij), ("uit", uit), ("ook", ook), ("grondslag", grondslag)) if v}}


def _tegel(naam, cijfer_=None, *, periode=None, vergelijking=None, regels=()):
    delen = {"periode": periode, "cijfer": cijfer_, "vergelijking": vergelijking}
    return {"naam": naam, **{k: v for k, v in delen.items() if v}, "regels": [r for r in regels if r]}


def _blok(*regels, kop=None, feiten=(), naam="AIMM"):
    """Een alinea bij de herkomst met de bronposten waar zij over gaat."""
    return {**bron(naam, *(r for r in regels if r), kop=kop), **({"feiten": [f for f in feiten if f]} if any(feiten) else {})}


def _feit(feit):
    return _blok(feiten=[feit]) if feit else None


def _feiten(feiten, aftrek="Daarvan afgetrokken:"):
    return [_blok(aftrek if f.get("teken") == -1 else None, feiten=[f]) for f in feiten or ()]


# ---------------------------------------------------------------- woorden


def _procent(waarde, decimalen=1):
    return getal(waarde, decimalen, decimalen)


def _groot_bedrag(waarde, valuta):
    return f"{getal(Decimal(waarde) / 10**6, 3)} miljoen {valuta}"


def _aandelen(waarde):
    return getal(waarde, 3)


def _met(deel, tekst):
    """Een bedrag met zijn grens en ongeveerteken ervoor."""
    return f"{deel['grens'] + ' ' if deel.get('grens') else ''}{'≈ ' if deel.get('geschat') else ''}{tekst}"


def _moment(iso, met_tijd=True):
    tijd = datetime.fromisoformat(iso).astimezone(_TIJDZONE)
    return dag(tijd.date().isoformat()) + (f" om {tijd:%H:%M}" if met_tijd else "")


def _dagen(start, eind):
    van = dag(start)
    return f"{van.rpartition(' ')[0] if start[:4] == eind[:4] else van} t/m {dag(eind)}"


def _in_zin(tekst):
    return klein(zonder_punt(tekst))


def _terugvalzin(datum, koersdag):
    return f"Berekend op {dag(datum)}; voor {dag(koersdag)} ontbreekt nog de wisselkoers"


def _wisseltekst(waarde, wissel):
    return f"{getal(waarde, 8)} {wissel['naar']} per {wissel['van']}"


def _splitsingnaam(splitsingen):
    """"de splitsing van tien voor één"; gelijke splitsingen staan er één keer, met hun aantal."""
    def telwoord(w):
        w = Decimal(w)
        return _TELWOORDEN[int(w)] if w == int(w) and 0 <= w < len(_TELWOORDEN) else getal(w, 6)
    soorten = dict.fromkeys(f"{telwoord(s['nieuw'])} voor {telwoord(s['oud'])}" for s in splitsingen)
    return f"{'de splitsing' if len(splitsingen) == 1 else telwoord(len(splitsingen)) + ' splitsingen'} van {opsomming(soorten)}"


def _aantalverschil(aantal):
    """Hoe ver het aantal van alle soorten samen van het gewogen aantal over de nieuwste periode ligt; een klein verschil wordt geen nul."""
    verschil, controle = aantal.get("verschil"), aantal.get("controle")
    if not verschil or not controle:
        return ""
    verschil = Decimal(verschil)
    ligt = "gelijk aan" if verschil == 0 else f"wijkt {'minder dan 0,1' if verschil < Decimal('0.05') else _procent(verschil)}% af van"
    return f"; {ligt} het gewogen verwaterde aantal over {_dagen(controle['feit']['start'], controle['feit']['eind'])}"


# ---------------------------------------------------------------- de rijen van elk rekenmodel


def _koersrijen(u):
    koers = u["koers"]
    omgerekend = koers.get("waarde") and koers.get("bronvaluta") != koers.get("valuta")
    return [_rij("koers", "Koers", f"slotkoers {dag(koers['datum'])}" if koers.get("datum") else None, peildatum=koers.get("datum"), waarde=koers.get("waarde"),
                 eenheid=koers.get("valuta"), per="aandeel", reden=koers.get("reden"),
                 ook=cijfer(waarde=koers["bronwaarde"], eenheid=koers["bronvaluta"]) if omgerekend else None, bronnen=_koersbronnen(u))]


def _koersbronnen(u):
    e, slotkoers = u["eenheid"], ((u["verloop"].get("koers") or {}).get("herkomst") or {}).get("bronnen", [])[:1]
    register = e.get("bron") or u["begin"].get("bron") or "het register"
    soort = f" · {_EFFECT[e['soort']]}" if e.get("soort") else ""
    code = f"CFI-code `{', '.join(e['cfi'])}`{soort}" if e.get("cfi") else "Geen CFI-code"
    vraag = urlencode({"q": f"isin:{e['isin']} AND latest_received_flag:1", "fl": "isin,mic,gnr_cfi_code", "wt": "json"})
    opgehaald = f", opgehaald op {_moment(e['opgehaald_op'])}" if e.get("opgehaald_op") else ""
    return [*slotkoers, bron(register, f"{code}{' · ' + e['reden'] if e.get('reden') else ''}", f"Veld `gnr_cfi_code` bij ISIN `{e['isin']}` in {register}{opgehaald}.",
                             ("", f"https://registers.esma.europa.eu/solr/esma_registers_firds/select?{vraag}", "Open de regels in FIRDS"),
                             kop="Verhandelde eenheid", opgehaald_op=e.get("opgehaald_op"))]


def _wisselrij(u, datum, waarde, terugval):
    wissel = u["wisselkoers"]
    dienst = wissel.get("bron") or u["koers"].get("bron")
    return _rij("wisselkoers", "Wisselkoers", dag(datum or wissel["datum"]) if wissel.get("datum") else None, grondslag=True, waarde=waarde,
                eenheid=f"{wissel['naar']} per {wissel['van']}" if "van" in wissel else None,
                reden=f"Die van {dag(wissel['datum'])} ontbreekt nog." if terugval and wissel.get("datum")
                else wissel.get("reden") or (None if waarde else "Niet gebruikt: de verhouding met de koers is niet berekend."),
                bronnen=[bron(dienst, f"Slotkoers van {wissel['van']}{wissel['naar']} bij {dienst}, opgehaald op {_moment(wissel['opgehaald_op'])}.",
                              opgehaald_op=wissel["opgehaald_op"])] if wissel.get("opgehaald_op") else ())


def _rekendagrij(u, deel, zin):
    return _rij("koers_rekendag", "Koers op de rekendatum", f"slotkoers {dag(deel['datum'])}", grondslag=True, peildatum=deel["datum"], waarde=deel["koers"],
                eenheid=u["koers"]["valuta"], per="aandeel", bronnen=[_blok(zin)])


def _splitsingszin(u, vanaf, tot, woord="van", bij=""):
    return f"Geen splitsing bij {u['splitsingen'].get('bron') or u['koers'].get('bron')} {woord} {dag(vanaf)}{bij} tot en met {dag(tot)}."


def _beursrij(u, grondslag=False):
    bw = u["beurswaarde"]
    wat = "aantal aandelen" if grondslag else "aantal gewone aandelen"
    return _rij("beurswaarde", "Beurswaarde van de gewone aandelen", f"laatst berekenbaar op {dag(bw['datum'])}" if bw.get("terugval") else None, grondslag=grondslag,
                waarde=bw.get("waarde"), eenheid=bw.get("valuta"), status=bw.get("status"), geschat=bw.get("geschat"), reden=bw.get("reden"),
                bronnen=[_blok(f"Koers × {wat}, {_ONAFGEROND}", _splitsingszin(u, bw["controle"]["vanaf"], bw["controle"]["tot"], "na"))] if bw.get("controle") else ())


def _aantalrij(u, grondslag=False):
    """Het aantal met zijn peildatum, hoe het is vastgesteld en waarmee het is gecontroleerd."""
    a = u["aantal"]
    posten = " ".join(f"{'− ' if p['bijdrage'].startswith('-') else '+ ' if i else ''}{_aandelen(p['bijdrage'].removeprefix('-'))} {p['rol']}"
                      for i, p in enumerate(a.get("posten") or ()))
    bij = None if not a.get("waarde") else f"per {dag(a['peildatum'])}{', ' + a['merk'] if a.get('merk') else ''}"
    return _rij("aantal", "Aantal aandelen", bij, grondslag=grondslag, peildatum=a.get("peildatum"), waarde=a.get("waarde"), eenheid="aandelen", status=a.get("status"),
                reden=a.get("reden"), stappen=[posten], bronnen=_aantalbronnen(u) if a.get("bron") else ())


def _aantalbronnen(u):
    """Het aantal met zijn controle, en wat wel of niet bewijst dat er één soort uitstaat."""
    a = u["aantal"]
    soort, nagerekend, soorten = a.get("enige_soort"), a.get("nagerekend"), a.get("soorten") or {}
    uit = [_blok(groot(f"{a.get('merk') or a.get('status') or ''} {a['uitleg']}".strip())) if a.get("uitleg") else None, _feit(a.get("feit")),
           *(_blok(f"{'Daarvan afgetrokken, ' if p['bijdrage'].startswith('-') else ''}{p['rol']}:", feiten=[p["feit"]]) for p in a.get("posten") or ()),
           _blok("Per soort aandelen in het jaarverslag:", feiten=a["per_soort"]) if a.get("per_soort") else None]
    if a["bron"] == "AFM":
        uit += _afmbronnen(a)
    elif nagerekend:
        uit += _narekening(a, nagerekend)
    elif "controles" in soorten:
        uit += _soortcontroles(a, soorten)
    else:
        uit += _gewogen(a)
    if soort:
        uit += _soortbewijs(u, soort)
    return uit


def _gewogen(a):
    """Het gewogen verwaterde aantal uit de verslagen, over het boekjaar en over de nieuwste periode. Hetzelfde verslagfeit staat er één keer."""
    nieuwste, jaar = a.get("controle"), a.get("jaarcijfer")
    feiten = [stand["feit"] for stand in (nieuwste, None if _zelfde(nieuwste, jaar) else jaar) if stand]
    if not feiten:
        return [_blok("Er is geen gewogen verwaterd aantal uit de verslagen om dit aantal mee te vergelijken.", kop="Controle", naam="jaarverslag")]
    return [_blok(*(_gewogenregel(f, a.get("waarde")) for f in feiten), "Dit gemiddelde telt ook aandelen mee die nog kunnen ontstaan, zoals uit opties. Het hoeft dus niet gelijk te zijn.",
                  kop="Controle: gewogen verwaterd aantal", feiten=feiten, naam="jaarverslag")]


def _gewogenregel(feit, waarde=None):
    """Het verslag, de periode en het gewogen aantal, zo nodig met het verschil met het gebruikte aantal."""
    ligt = f" · het gebruikte aantal {_ligt((Decimal(waarde) / Decimal(feit['waarde']) - 1) * 100, 'dit gemiddelde')}" if waarde else ""
    return f"{_dagen(feit['start'], feit['eind'])} · {_aandelen(feit['waarde'])} · uit {feit['referentie']}{ligt}"


def _ligt(verschil, wat):
    verschil = Decimal(verschil)
    return f"is gelijk aan {wat}" if verschil == 0 else f"ligt {_procent(abs(verschil))}% {'lager' if verschil < 0 else 'hoger'} dan {wat}"


def _zelfde(stand, ander):
    """Of twee gewogen aantallen op hetzelfde verslagfeit rusten."""
    return bool(stand and ander) and all(stand["feit"][k] == ander["feit"][k] for k in ("referentie", "begrip", "start", "eind"))


def _afmbronnen(a):
    """Het geplaatste aantal uit het AFM-register, met de melding, wat het telt en zo nodig de toets aan het jaarverslag."""
    melding, toets = a.get("melding"), a.get("toets")
    uit = [_blok(
        f"{a['ontbreekt']} Daarom raadpleegt AIMM het register geplaatst kapitaal van de AFM.",
        f"Melding van {dag(melding['datum'])}:" if melding else None,
        *(f"{'ISIN `' + s['isin'] + '`' if s['isin'] else 'Soort zonder ISIN'} · {_aandelen(s['waarde']) + ' aandelen' if s['waarde'] is not None else 'geen leesbaar aantal'}"
          for s in (melding or {}).get("soorten", ())),
        f"Toegewezen aan `{a['begrip']}`." if a.get("waarde") else None,
        "Dit zijn uitgegeven aandelen. Eigen aandelen die de onderneming heeft ingekocht, kunnen meetellen. De beurswaarde kan daardoor te hoog zijn." if a.get("waarde") else None,
        f"Het hele register is opgehaald op {_moment(a['opgehaald_op'])}." if a.get("opgehaald_op") else None,
        ("", a["vindplaats"], "Open het AFM-register (XML)") if a.get("vindplaats") else None, naam="AFM", kop="AFM-register geplaatst kapitaal")]
    if toets:
        uit.append(_blok("De melding is ouder dan het laatste verslageinde en telt alleen als zij hooguit 5% afwijkt.", toets.get("reden"),
                         f"{groot(toets['naam'])} · {'hoogstens ' if toets.get('grens') else ''}{_aandelen(toets['maat'])} · de melding {_ligt(toets['verschil'], 'dat aantal')}" if toets.get("maat") else None,
                         kop="Past deze melding bij het jaarverslag?", feiten=[toets.get("feit")], naam="jaarverslag"))
    return uit


def _soortcontroles(a, soorten):
    """Waarom het aantal van alle soorten gewone aandelen samen wel of niet voor de beurswaarde telt, en welke preferente aandelen erbuiten blijven."""
    winst, verwaterd, nieuwste = soorten["controles"]

    def controle(c, *regels, feiten=(), naam="jaarverslag"):
        stand = "niet geslaagd" if c.get("verschil") or c.get("winst") else "open"
        verschil = f" · {_teken(c['verschil'], _procent(abs(Decimal(c['verschil']))))}%" if c.get("verschil") else ""
        return _blok(c.get("reden"), *regels, kop=f"{c['naam']}: {stand if 'reden' in c else 'geslaagd'}{verschil}", feiten=feiten, naam=naam)

    per_soort, feiten = any("rol" in w for w in winst["winst"]), [w["feit"] for w in winst["winst"] if "feit" in w]
    gelijk = None if "reden" in winst else ("Het laatste 10-K meldt voor elke soort hetzelfde bedrag." if per_soort else "Het laatste 10-K meldt één bedrag voor alle soorten.")
    preferent, zelfde = soorten["preferent"], _zelfde(nieuwste.get("maat"), verwaterd.get("maat"))

    def gewogen(c):
        """Het gewogen aantal met zijn verslag en periode."""
        feit = (c.get("maat") or {}).get("feit")
        return controle(c, _gewogenregel(feit) if feit else None, feiten=[feit])

    return [
        _blok("AIMM gebruikt voor alle soorten gewone aandelen de koers van deze notering. Een andere soort kan een eigen koers hebben. Het aantal telt als elke soort "
              "dezelfde gewone winst per aandeel krijgt en het aantal hooguit 5% afwijkt van het gewogen verwaterde aantal in het laatste 10-K en over de nieuwste periode.", kop="Telt dit aantal voor de beurswaarde?"),
        controle(winst, gelijk, *(f"{groot(w.get('rol', 'zonder uitsplitsing'))}: {winst_per_aandeel(w['waarde'], w['valuta'])}" for w in winst["winst"] if w["waarde"] is not None),
                 feiten=[f for i, f in enumerate(feiten) if f not in feiten[:i]]),
        gewogen(verwaterd), None if zelfde else gewogen(nieuwste),
        _blok("Zij tellen niet mee in de beurswaarde van de gewone aandelen, maar kunnen vóór de gewone aandelen aanspraak maken op de kas.",
              *(f"{b['naam']}: {_aandelen(b['waarde'])}{'' if b['eenheid'] == 'aandelen' else ' ' + b['eenheid']} per {dag(b['eind'])}" for b in preferent),
              kop="Preferente aandelen", feiten=preferent, naam="jaarverslag") if preferent else None]


def _narekening(a, nagerekend):
    boekjaar, nu = nagerekend["boekjaar"], nagerekend["nu"]
    zelfde = _zelfde(boekjaar["gewogen"], nu["gewogen"])

    def controle(naam, c, tekst, toon=True):
        verschil, feit = c.get("verschil"), (c.get("gewogen") or {}).get("feit")
        stand = "open" if verschil is None else f"{_teken(verschil, _procent(abs(Decimal(verschil))))}%"
        return _blok(c.get("reden"), tekst, f"Gewogen verwaterd aantal · {_gewogenregel(feit)}" if feit and toon else None,
                     kop=f"{naam}: {stand}", feiten=[feit] if toon else (), naam="jaarverslag")

    uit_winst = f" · {_met(boekjaar, getal(boekjaar['waarde'], 0))}" if boekjaar.get("waarde") else ""
    nu_tekst = f"Het gebruikte aantal{' · ' + _aandelen(a['waarde']) if a.get('waarde') else ''}"
    if nu.get("verschil"):
        nu_tekst += f" · {_ligt(nu['verschil'], 'het gewogen verwaterde aantal ' + nu['over'])}"
    return [_blok("De controles zetten het gewogen verwaterde aantal over het boekjaar tegenover het aantal uit de winst, en het gebruikte aantal tegenover dat "
                  f"{nu['over']}. Elk verschil mag hooguit 5% zijn. Een extra soort gewone aandelen binnen die marge kan onopgemerkt blijven. Preferente aandelen "
                  "ziet de controle niet.", kop="Telt dit aantal alle gewone aandelen?"),
            controle(f"Over boekjaar {boekjaar.get('jaar') or 'onbekend'}", boekjaar, f"Winst voor aandeelhouders ÷ verwaterde winst per aandeel{uit_winst}"),
            controle(nu["naam"], nu, nu_tekst, not zelfde)]


def _soortbewijs(u, soort):
    bewezen = soort["stand"] == "bewezen"
    kop = (f"Eén soort {'gewone ' if soort.get('alleen_preferent') else ''}aandelen" if bewezen
           else "Meer dan één soort aandelen" if soort["stand"] == "meer" else "Aantal soorten onzeker")

    def bewijs(b):
        gemeld = (f" · {_aandelen(b['waarde']) if b['eenheid'] == 'aandelen' else getal(b['waarde'], 8)} {b['eenheid']} gemeld" if b.get("waarde") is not None else "")
        onder = f" · onder “{b['onder']}”" if b.get("onder") else ""
        return _blok(f"{b['naam']} · `{b['begrip']}`{onder}{gemeld}", f"“{b['citaat']}”" if b.get("citaat") else None,
                     f"Per {dag(b.get('datum') or b['eind'])} · uit {b['referentie']}", ("", b["link"], "Open de publicatie") if b.get("link") else None, naam="jaarverslag")

    register = u["eenheid"].get("bron") or u["begin"].get("bron") or "het register"
    return [_blok(soort.get("reden"), kop=kop), *(bewijs(b) for b in soort.get("bronnen") or ()),
            _blok(f"Koppeling: ISIN `{u['notering']['isin']}` is volgens {register} een gewoon aandeel. Meer beurzen voor dit ISIN zijn meer noteringen, geen extra soort.",
                  naam=register) if bewezen and u["eenheid"].get("soort") == "gewoon" else None]


def _teken(waarde, tekst):
    waarde = Decimal(waarde)
    return f"+{tekst}" if waarde > 0 else f"−{tekst}" if waarde < 0 else tekst


# ---------------------------------------------------------------- een onderneming


def _aandeelreden(gem, j):
    """Waarom de gemelde winst per aandeel ontbreekt of haar aandelenbasis onzeker is."""
    if "aandeelreden" in j:
        return j["aandeelreden"]
    if j.get("winst") or not j.get("reden"):
        return None
    return j["reden"] if j.get("gemeld") is None else f"Telt niet mee in het gemiddelde. {j['reden']}"


def _jaarrijen(u):
    """De gemelde winst per aandeel per boekjaar. Koers / winst rekent met de jaarwinst uit het laatste verslag zelf; wijkt de keuze voor de historie
    af, dan staat zij apart."""
    winst, gem = u["winst"], u["gemiddelde_winst"]
    if not gem["jaren"]:
        return [_rij("winst_per_aandeel", WINST, reden=gem.get("reden"))]
    jaar = winst.get("jaar") or {}
    laatste = next((j for j in gem["jaren"] if j["jaar"] == jaar.get("jaar")), None)
    gelijk = laatste and None not in (laatste.get("gemeld"), jaar.get("waarde")) and Decimal(laatste["gemeld"]) == Decimal(jaar["waarde"])
    apart, uit = jaar.get("waarde") is not None and not gelijk, []
    if apart:
        uit.append(_rij("winst_per_aandeel", f"{WINST} {jaar['jaar']}", f"{'voortgezette activiteiten, ' if winst.get('voortgezet') else ''}gebruikt voor koers / winst",
                        periode={"jaar": jaar["jaar"]}, waarde=jaar["waarde"], eenheid=winst["valuta"], per="aandeel", status=jaar.get("status"),
                        reden=_aandeelreden(gem, laatste) if laatste and laatste.get("gemeld") is None else None, voorbehoud=(laatste or {}).get("voorbehoud"),
                        bronnen=[_feit(jaar.get("feit"))]))
    for j in reversed(gem["jaren"]):
        if apart and j is laatste and j.get("gemeld") is None:
            continue
        omgerekend = not gem.get("basisjaar") and j.get("waarde") is not None and j.get("splitsingen")
        feit = jaar.get("feit") if j is laatste and gelijk and jaar.get("feit") else j.get("feit")
        ouder = j.get("feit") and j.get("verslag") != j["jaar"]
        uit.append(_rij(
            "winst_per_aandeel", f"{WINST} {j['jaar']}",
            ", ".join(filter(None, ("voortgezette activiteiten" if j.get("voortgezet") else None, "volgens de historie" if apart and j is laatste else None))),
            periode={"jaar": j["jaar"]}, waarde=j.get("gemeld"), eenheid=j.get("valuta"), per="aandeel", status=(j.get("status") or {}).get("gemeld"),
            reden=_aandeelreden(gem, j), voorbehoud=j.get("voorbehoud"),
            stappen=[*splitsstappen(j["splitsingen"]), f"= {per_aandeel(j['waarde'], gem['valuta'], 8)} op de aandelenbasis van de koers"] if omgerekend else (),
            bronnen=[_blok(f"Vergelijkend cijfer uit het jaarverslag over {j.get('verslag')}; dat over {j['jaar']} ontbreekt.") if ouder else None, _feit(feit)]))
    return uit


def _koers_winstrijen(u):
    kw, wissel, winst, uit = u["koers_winst"], u["wisselkoers"], u["winst"], []
    if kw.get("terugval"):
        uit.append(_rekendagrij(u, kw, "De laatste dag met een slotkoers én een wisselkoers waarop deze winst al bekend was. De nieuwste koers en de tegel Beurswaarde "
                                       "gebruiken deze dag niet."))
    if wissel:
        uit.append(_wisselrij(u, kw.get("datum"), kw.get("wisselkoers"), kw.get("terugval")))
        if kw.get("winst"):
            uit.append(_rij("winst_in_koersvaluta", f"{WINST} in {kw['valuta']}", waarde=kw["winst"], eenheid=kw["valuta"], per="aandeel", status=kw.get("status"),
                            bronnen=[_blok(f"{WINST} ÷ wisselkoers.")]))
    return [*uit, _koers_winstrij(u, f"Koers{' × wisselkoers' if wissel else ''}", " (publicatie van het jaarverslag)" if winst.get("controle_soort") == "publicatie"
                                  else " (einde van het boekjaar; de publicatiedatum is onzeker)")]


def _koers_winstrij(u, teller, bij=""):
    kw = u["koers_winst"]
    return _rij("koers_winst", "Koers / winst", f"laatst berekenbaar op {dag(kw['datum'])}" if kw.get("terugval") else None, peildatum=kw.get("datum"),
                waarde=kw.get("waarde"), woorden=woorden(kw), grens=kw.get("grens"), status=kw.get("status"), reden=kw.get("reden"),
                bronnen=[_blok(f"{teller} ÷ verwaterde winst per aandeel, {_ONAFGEROND}") if kw.get("waarde") else None,
                         _blok(_splitsingszin(u, kw["controle"]["vanaf"], kw["controle"]["tot"], bij=bij)) if kw.get("controle") else None])


def _tussentijds(t):
    """De naam van het lopende deel van het boekjaar en van dezelfde periode een jaar eerder, als beide bekend zijn."""
    termen = (t or {}).get("termen") or {}
    return t["periode"] if t and t.get("periode") and termen.get("lopend") and termen.get("vorig") else None


def _twaalfrijen(u):
    """De drie bedragen van de laatste twaalf maanden, hun som en koers / winst daarop."""
    t, winst, koers, wissel = u["twaalf_maanden"], u["winst"], u["koers"], u["wisselkoers"]
    if not t:
        return []
    naam, termen, valuta, kw, uit = _tussentijds(t), t.get("termen") or {}, t.get("valuta"), t.get("koers_winst"), []
    for welk, los in (("lopend", "lopend boekjaar"), ("vorig", "zelfde periode een jaar eerder")):
        if not (term := termen.get(welk)):
            continue
        bericht = t.get("bericht") if term.get("waarde") is not None else None
        uit.append(_rij("winst_tussentijds", f"{WINST}, {f'{naam} {term["jaar"]}' if naam else los}", _dagen(term["start"], term["eind"]),
                        periode={"start": term["start"], "eind": term["eind"]}, waarde=term.get("waarde"), eenheid=valuta, per="aandeel", status=term.get("status"),
                        stappen=[bericht and f"{bericht['soort']} van {dag(bericht['bekend_op'])}{', vergelijkend cijfer' if welk == 'vorig' else ''}"],
                        bronnen=[_feit(term.get("feit"))]))
    if k := t.get("koppeling"):
        uit.append(_rij("koppeling", "Koppeling aan de SEC", f"{k['soort']} over {k['jaar']}" if k.get("referentie") else None, woorden="Bevestigd" if k.get("bedragen") else None,
                        reden=None if k.get("bedragen") else t.get("reden"), bronnen=_koppelbewijs(k)))
    som, gezocht = t.get("waarde"), f"{_zoekdatum(t)}." if t.get("gezocht_op") else None
    uit.append(_rij("winst_twaalf_maanden", "Winst per aandeel over twaalf maanden", f"tot en met {dag(t['eind'])}" if t.get("eind") else None, peildatum=t.get("eind"),
                    waarde=som, eenheid=valuta, per="aandeel", geschat=t.get("geschat"), reden=t.get("reden"),
                    stappen=() if som is None else [
                        f"jaarwinst {winst['boekjaar']}: {per_aandeel(winst['jaar']['waarde'], winst['valuta'], 8)}", *splitsstappen(t.get("splitsingen") or ()),
                        f"+ {per_aandeel(termen['lopend']['waarde'], valuta, 8)} {naam} {termen['lopend']['jaar']}",
                        f"− {per_aandeel(termen['vorig']['waarde'], valuta, 8)} {naam} {termen['vorig']['jaar']}"],
                    bronnen=[_blok("Geschat: elke periode heeft een eigen gemiddeld aantal aandelen.") if t.get("geschat") else None, _blok(gezocht, naam="SEC") if gezocht else None]))
    if kw:
        uit.append(_rij("koers_winst_twaalf_maanden", "Koers / winst op twaalf maanden", peildatum=kw.get("datum"), waarde=kw.get("waarde"), woorden=woorden(kw),
                        geschat=kw.get("geschat"), reden=kw.get("reden"), stappen=() if not kw.get("waarde") else [
                            f"slotkoers {dag(kw['datum'])}: {per_aandeel(kw['koers'], koers['valuta'], 8)}", *splitsstappen(kw.get("splitsingen") or ()),
                            f"× wisselkoers {_wisseltekst(kw['wisselkoers'], wissel)}" if wissel and kw.get("wisselkoers") else None,
                            f"÷ winst per aandeel over twaalf maanden {_met(t, per_aandeel(som, valuta, 8))}"]))
    return uit


def _zoekdatum(t):
    return f"SEC doorzocht op {_moment(t['gezocht_op'], met_tijd=False)}"


def _koppelbewijs(k):
    """Waarmee vaststaat dat de onderneming bij de SEC dezelfde is als die in ESEF."""
    def bedrag(b, waarde):
        return per_aandeel(waarde, b["valuta"]) if b["per_aandeel"] else f"{getal(Decimal(waarde) / 10**6, 0)} miljoen {b['valuta']}"
    bedragen = k.get("bedragen") or ()
    return [_blok(f"Het {k['soort']} over {k['jaar']} bij de SEC en het jaarverslag in ESEF melden dezelfde bedragen:") if bedragen else None,
            *(_blok(f"`{b['begrip']}`", f"{b['jaar']} · ESEF {bedrag(b, b['esef'])} · SEC {bedrag(b, b['sec'])}") for b in bedragen),
            _blok(f"SEC-jaarverslag {k['referentie']}{' · bekend op ' + dag(k['bekend_op'][:10]) if k.get('bekend_op') else ''}",
                  ("", k["link"], "Open de publicatie") if k.get("link") else None, k.get("link_reden"), naam="SEC") if k.get("referentie") else None]


def _winstrij(jaar):
    return f"Winst voor gewone aandeelhouders {jaar}"


def _deelrij(jaar, basisjaar):
    return f"Winst {jaar} per aandeel van {basisjaar}"


def _eigen(*namen):
    return [["prijsmaatstaven", naam] for naam in namen]


def _gemiddelderijen(u):
    """Per boekjaar de winst voor gewone aandeelhouders, het ene aantal aandelen en hun deling, dan het gemiddelde, het verschil en koers / winst."""
    gem, koers, wissel = u["gemiddelde_winst"], u["koers"], u["wisselkoers"]
    if not (valuta := gem.get("valuta")):
        return []
    basisjaar, aantal, mee, waarde = gem.get("basisjaar"), gem.get("aantal"), gem.get("mee") or [], gem.get("waarde")
    kw, verschil, laatste = gem.get("koers_winst"), gem.get("verschil") or {}, gem["jaren"][-1] if gem["jaren"] else None
    jaren, aantalrij, uit = gem["jaren"][::-1], f"Gemiddeld aantal aandelen {basisjaar}", []
    gemiddeld = f"Gemiddelde winst per aandeel{f' van {basisjaar}' if basisjaar else ''}"
    aantaltekst = _met(aantal, getal(aantal["waarde"], 0)) if aantal and aantal.get("waarde") else None

    def teller(j):
        return f"{'≈ ' if j['winst'].get('geschat') else ''}{_groot_bedrag(j['winst']['waarde'], valuta)}"

    for j in jaren:
        if w := j.get("winst"):
            hoogstens = w.get("zekerheid") == "hoogstens"
            uit.append(_rij("winst_gewoon", _winstrij(j["jaar"]), periode={"jaar": j["jaar"]}, waarde=w.get("waarde"), eenheid=w.get("valuta"),
                            grens="hoogstens" if hoogstens else None, geschat=w.get("geschat"), status=w.get("status"), reden=w.get("reden"), voorbehoud=w.get("voorbehoud"),
                            stappen=[_ZEKERHEID.get(w.get("zekerheid")) if w.get("waarde") is not None else None], bronnen=_winstbronnen(w, j["jaar"])))
    if basisjaar and laatste and aantal:
        merk = aantal.get("merk")
        uit.append(_rij("aantal_gemiddeld", aantalrij, "gewogen gemiddelde, verwaterd", periode={"jaar": basisjaar}, waarde=aantal.get("waarde"), eenheid="aandelen",
                        grens=aantal.get("grens"), geschat=aantal.get("geschat"), status=aantal.get("status"), reden=aantal.get("reden") if not aantal.get("waarde") else None,
                        uit=_eigen(_winstrij(basisjaar), f"{WINST} {basisjaar}") if merk else None,
                        stappen=[f"{teller(laatste)} ÷ {per_aandeel(laatste['gemeld'], valuta, 8)}" if merk and laatste.get("gemeld") else None,
                                 *splitsstappen([{**s, "terug": not s.get("terug")} for s in aantal.get("splitsingen") or ()]),
                                 "Bij verlies tellen mogelijke aandelen niet mee." if aantal.get("verlies") else None],
                        bronnen=[_feit(aantal.get("feit")),
                                 _blok(f"Het verslag meldt geen totaal. {groot(merk)}: winst voor gewone aandeelhouders ÷ verwaterde winst per aandeel over {basisjaar}, "
                                       f"{_ONAFGEROND}") if merk else None]))
    for j in jaren if basisjaar else ():
        bekend = j.get("waarde") is not None
        uit.append(_rij("winst_per_basisaandeel", _deelrij(j["jaar"], basisjaar), periode={"jaar": j["jaar"]}, waarde=j.get("waarde"), eenheid=valuta, per="aandeel",
                        grens=j.get("grens"), geschat=j.get("geschat"), status=(j.get("status") or {}).get("waarde"), reden=None if bekend else "Telt niet mee in het gemiddelde.",
                        uit=_eigen(_winstrij(j["jaar"]), aantalrij) if bekend else None, stappen=[f"{teller(j)} ÷ {aantaltekst} aandelen"] if bekend else (),
                        bronnen=[_blok(f"Winst voor gewone aandeelhouders over {j['jaar']} ÷ gemiddeld aantal aandelen over {basisjaar}, {_ONAFGEROND}")] if bekend else ()))
    tellend = [j for j in gem["jaren"] if j.get("waarde") is not None]
    if waarde is None:
        stappen = ()
    else:
        delen = [_met(j, per_aandeel(j["waarde"], "", 4).strip()) for j in tellend]
        op_volgorde = [_met(j, per_aandeel(j["waarde"], valuta, 4)) for j in sorted(tellend, key=lambda j: Decimal(j["waarde"]))]
        stappen = [f"({' + '.join(f'({d})' if '−' in d else d for d in delen)}) ÷ {len(tellend)}", f"laagste {op_volgorde[0]}, hoogste {op_volgorde[-1]}"]
    uit.append(_rij("winst_gemiddeld", gemiddeld, jarenreeks(mee) if mee else None, periode={"jaren": mee}, waarde=waarde, eenheid=valuta, per="aandeel", grens=gem.get("grens"),
                    geschat=gem.get("geschat"), status=gem.get("status"), reden=gem.get("reden"),
                    uit=_eigen(*(_deelrij(j, basisjaar) for j in mee)) if waarde is not None and basisjaar else None, stappen=stappen))
    if verschil.get("waarde") is not None:
        onbeslist = verschil.get("onbeslist")
        uit.append(_rij("winstverschil", f"Winst {verschil['jaar']} tegenover het gemiddelde", jarenreeks(mee), periode={"jaar": verschil["jaar"]},
                        waarde=None if onbeslist else verschil["waarde"], eenheid="%", grens=verschil.get("grens"), geschat=verschil.get("geschat"), status=verschil.get("status"),
                        reden=verschilzin(gem) if onbeslist else None, uit=_eigen(*map(_winstrij, mee)),
                        bronnen=[_blok(f"Winst voor gewone aandeelhouders over {verschil['jaar']} ÷ gemiddelde winst over {jarenreeks(mee)} − 1. Het aantal aandelen valt weg.")]))
    if kw:
        vast = _kwstatus(gem)
        uit.append(_rij("koers_gemiddelde_winst", "Koers / gemiddelde winst", peildatum=kw.get("datum"), waarde=kw.get("waarde"), woorden=woorden(kw), grens=vast.get("grens"),
                        geschat=vast.get("geschat"), status=kw.get("status"), reden=kw.get("reden"), uit=_eigen(gemiddeld) if kw.get("waarde") else None,
                        stappen=() if not kw.get("waarde") else [
                            f"slotkoers {dag(kw['datum'])}: {per_aandeel(kw['koers'], koers['valuta'], 8)}",
                            f"× wisselkoers {_wisseltekst(kw['wisselkoers'], wissel)}" if wissel and kw.get("wisselkoers") else None,
                            f"÷ {klein(gemiddeld)} {_met(gem, per_aandeel(waarde, valuta, 4))}"]))
    return uit


def _winstbronnen(w, jaar):
    if not w.get("feiten"):
        return ()
    ander = w.get("verslag") is not None and w["verslag"] != jaar
    return [_blok(f"Vergelijkend cijfer uit het jaarverslag over {w['verslag']}.") if ander else None, *_feiten(w["feiten"]),
            _blok("Wijst op andere eigenvermogensinstrumenten:", feiten=[w["aanwijzing"]]) if w.get("aanwijzing") else None,
            *([_blok("Alleen voortgezette activiteiten, zoals de winst per aandeel. Dat volgt uit:"), *_feiten(w["voortgezet"]["feiten"])] if w.get("voortgezet") else ())]


def _kasrijen(u):
    kas, uitkering, uit = u["kasrendement"], u["uitkering"], []
    gem = kas.get("gemiddeld") or {}
    maat, gemiddelde_maat, valuta = kas.get("kasmaat") or {}, gem.get("kasmaat") or {}, kas.get("valuta")
    kasnaam, gemiddeld = f"Kas na leases en rente {kas.get('jaar')}", f"Gemiddelde kas {jarenreeks(gem['jaren'])}" if gem.get("jaren") else None
    if kas.get("bedrag"):
        uit.append(_rij("kas", kasnaam, _merken(maat), grondslag=True, periode={"jaar": kas["jaar"]}, waarde=kas["bedrag"], eenheid=valuta, grens=kas.get("grens"),
                        geschat=vastgesteld(maat)["geschat"], status=kas.get("status"), uit=[["kas", "vrij", kas["jaar"]]],
                        stappen=[*voorbehouden(maat, valuta), kas.get("grens_reden")], bronnen=[_blok("Hetzelfde bedrag als op Verdienkracht.")]))
    if gem.get("bedrag"):
        uit.append(_rij("kas_gemiddeld", gemiddeld, _merken(gemiddelde_maat), grondslag=True, periode={"jaren": gem["jaren"]}, waarde=gem["bedrag"], eenheid=valuta,
                        grens=gemiddelde_maat.get("grens"), geschat=vastgesteld(gemiddelde_maat)["geschat"], status=gem.get("status"),
                        uit=[["kas", "vrij", j] for j in gem["jaren"]], stappen=[*betalingen(gemiddelde_maat, len(gem["jaren"])), *_buiten_kas(kas)]))
    bekend = "reden" not in uitkering
    r = kas if kas.get("beurswaarde") or not bekend else uitkering["rendement"]
    if r.get("beurswaarde"):
        naar = valuta or (uitkering["jaren"][-1]["dividend"].get("eenheid") if bekend else None)
        uit.append(_rij("beurswaarde_rekendag", _BEURSWAARDE, f"slotkoers en rekendatum {dag(r['datum'])}", grondslag=True, peildatum=r["datum"], waarde=r["beurswaarde"],
                        eenheid=r["koersvaluta"], status=r.get("status"), stappen=[
                            f"slotkoers {per_aandeel(r['koers'], r['koersvaluta'], 8)}",
                            f"wisselkoers {getal(r['wisselkoers'], 8)} {naar} per {r['koersvaluta']}" if r.get("wisselkoers") else None]))
    deler = " ÷ wisselkoers" if kas.get("wisselkoers") else ""
    met_gemiddelde = f"{_met({**gem, 'grens': gemiddelde_maat.get('grens')}, _procent(gem['waarde'], 2))}% met de gemiddelde kas" if gem.get("waarde") else None
    uit.append(_rij("kasrendement", "Kasrendement", _berekend_op(kas), waarde=kas.get("waarde"), eenheid="%", grens=kas.get("grens"), geschat=kas.get("geschat"),
                    status=kas.get("status"), reden=kas.get("reden") or gem.get("reden"), uit=_eigen(kasnaam, *([gemiddeld] if gem.get("waarde") else []), _BEURSWAARDE),
                    stappen=[met_gemiddelde],
                    bronnen=[_blok(f"Kas{deler} ÷ beurswaarde × 100%, {_ONAFGEROND}")] if kas.get("waarde") else ()))
    return uit


def _merken(maat):
    return " · ".join(maat.get("markeringen") or ()) or None


def _berekend_op(deel):
    return f"berekend op {dag(deel['datum'])}" if deel.get("terugval") else None


def _buiten_kas(kas):
    """Elk jaar dat niet in de gemiddelde kas telt, met de reden."""
    return [f"{jaren} telt niet mee: {klein(reden)}" for jaren, reden in per_tekst(((kas.get("gemiddeld") or {}).get("uitgesloten") or {}).items())]


def _uitkeringsrij(uitkering):
    """De som van dividend en inkoop tegenover de beurswaarde. De bedragen zelf staan bij Uitkering en kas."""
    naam = "Uitkeringsrendement"
    if "reden" in uitkering:
        return _rij("uitkeringsrendement", naam, reden=uitkering["reden"])
    r, jaar = uitkering["rendement"], uitkering["jaren"][-1]["jaar"]

    def tekst(deel):
        return "open" if deel.get("waarde") is None else _met({"grens": deel.get("grens")}, f"{_procent(deel['waarde'], 2)}%")

    delen = [f"{soort} {tekst(r[soort])}" for soort in ("dividend", "inkoop")] if r.get("dividend") and r.get("inkoop") else []
    bekend = r.get("waarde")
    return _rij("uitkeringsrendement", naam, _berekend_op(r), periode={"jaar": jaar}, waarde=bekend, eenheid="%", grens=r.get("grens"), geschat=r.get("geschat"),
                status=r.get("status"), reden=None if bekend else r.get("reden"), uit=[["uitkering", "som", jaar], *_eigen(_BEURSWAARDE)],
                stappen=[*delen, *(uitkering["jaren"][-1]["dividend"].get("kort") or ())],
                bronnen=[_blok(f"Uitgekeerd{' ÷ wisselkoers' if r.get('wisselkoers') else ''} ÷ beurswaarde × 100%, {_ONAFGEROND}")] if bekend else ())


def _per_jaar(u):
    """Het voorbehoud van elke jaarwinst en van de laatste uitkering, per jaar elke zin één keer."""
    regels = [(j["jaar"], zin) for j in u["gemiddelde_winst"]["jaren"] for deel in (j, j.get("winst") or {}) for zin in deel.get("voorbehoud") or ()]
    if "reden" not in u["uitkering"]:
        j = u["uitkering"]["jaren"][-1]
        regels += [(j["jaar"], zin) for soort in ("dividend", "inkoop") for zin in j[soort].get("voorbehoud") or ()]
    return [list(r) for r in sorted(dict.fromkeys(regels), key=lambda r: r[0])]


# ---------------------------------------------------------------- de tegels van een onderneming


def _kwstatus(gem):
    return gem["koers_winst"] if gem.get("basisjaar") else gem


def _gemiddeldgetal(gem):
    """Een uitkomst van 100 of meer die op afronding rust, heeft geen betekenisvolle decimaal."""
    waarde, vast = Decimal(gem["koers_winst"]["waarde"]), _kwstatus(gem)
    return _procent(waarde, 0 if waarde >= 100 and vast.get("ruim", vast.get("geschat")) else 1)


def verschilzin(gem):
    """Hoeveel de winst van het laatste boekjaar van de gemiddelde winst afwijkt, in één zin."""
    if not (v := gem.get("verschil")):
        return None
    jaren = jarenreeks(gem.get("mee") or [])
    gemiddelde = f"het gemiddelde over {jaren}"
    if v.get("zonder_winst"):
        return f"Over {v['jaar']} is er {v['zonder_winst']}; gemiddeld is er winst over {jaren}."
    if v.get("onbeslist"):
        return f"Of de winst over {v['jaar']} boven of onder {gemiddelde} ligt, is door afronding niet vast te stellen."
    if not (c := v.get("conclusie")):
        return None
    slot, grens = f"{gemiddelde}{f' en kan ook {c["ook"]} liggen' if c.get('ook') else ''}.", c.get("grens")
    if c["plaats"] == "gelijk":
        return f"De winst over {v['jaar']} is {grens + ' ' if grens else ''}{'naar schatting ' if v.get('geschat') else ''}vrijwel gelijk aan {slot}"
    afstand = abs(Decimal(v["waarde"]))
    return f"De winst over {v['jaar']} ligt {_met({'grens': grens, 'geschat': v.get('geschat')}, _procent(afstand, 0 if afstand >= 100 else 1))}% {c['plaats']} {slot}"


def _onderbouwing(gem, ruim):
    """Wat het gemiddelde begrenst: het afgeleide aantal, een grove afronding en een mogelijke vergoeding."""
    aantal, basisjaar = gem.get("aantal") or {}, gem["basisjaar"]
    feiten = ", ".join(filter(None, (
        f"aantal aandelen over {basisjaar} {aantal['merk']}" if aantal.get("merk") else None,
        f"aantal aandelen omgerekend voor {_splitsingnaam(aantal['splitsingen'])}" if aantal.get("splitsingen") else None,
        f"in verliesjaar {basisjaar} tellen mogelijke aandelen niet mee" if aantal.get("verlies") else None,
        "afronding van de gemelde bedragen kan dit meer dan 1% veranderen" if ruim else None)))
    return klein(". ".join(filter(None, (feiten, *map(zonder_punt, gem.get("voorbehoud") or ())))))


def _gemiddelderegel(gem, bekend=None):
    """Wat koers / winst over de gemiddelde winst begrenst of openhoudt. `bekend`: een reden die er al staat."""
    kw, mee = gem.get("koers_winst") or {}, gem.get("mee") or []
    if kw.get("waarde"):
        uitleg = (_onderbouwing(gem, kw.get("ruim")) if gem.get("basisjaar")
                  else "afronding van de gemelde jaarwinsten kan dit meer dan 1% veranderen" if gem.get("geschat") else None)
        return f"{_met(_kwstatus(gem), _gemiddeldgetal(gem))}: {uitleg}" if uitleg else None
    if kw.get("niet_zinvol"):
        return f"gemiddelde winst niet zinvol: {_in_zin(kw['reden'])}"
    reden = kw.get("reden") or gem.get("reden")
    if not reden or reden == bekend:
        return None
    telling = "" if kw or not gem.get("valuta") or (gem.get("aantal") or {}).get("reden") else (
        f"alleen {jarenreeks(mee)} {'tellen' if len(mee) > 1 else 'telt'} mee; " if mee else "geen enkel jaar telt mee; ")
    return f"gemiddelde winst open: {telling}{_in_zin(reden)}"


def _buiten_gemiddelde(gem, met_bedrag=False):
    """Elk jaar dat niet in het gemiddelde telt, met de reden."""
    def bij(j):
        if not met_bedrag or not gem.get("basisjaar") or j.get("gemeld") is None:
            return ""
        w = Decimal(j["gemeld"])
        voor = f", vóór {_splitsingnaam(j['splitsingen'])}" if j.get("splitsingen") else ""
        return f"; {'gemeld verlies' if w < 0 else 'gemelde winst'} per aandeel {per_aandeel(abs(w), j['valuta'])}{voor}"
    return [f"{jaren} {'telt' if jaren.isdigit() else 'tellen'} niet mee: {reden}"
            for jaren, reden in per_tekst([(j["jaar"], _in_zin(j["reden"]) + bij(j)) for j in gem["jaren"] if j.get("waarde") is None])]


def _jaarregels(gem):
    """Wat het gemiddelde en de staven begrenst: het aantal aandelen, verlies, afronding en elk jaar dat niet meetelt."""
    jaren, basisjaar = gem["jaren"], gem.get("basisjaar")
    # Met één aantal aandelen voor elk jaar hoeft de gemelde winst per aandeel niet te worden omgerekend.
    splitsing = [] if basisjaar else per_tekst([(j["jaar"], f"omgerekend voor {_splitsingnaam(j['splitsingen'])}") for j in jaren if j.get("splitsingen")])
    verlies = [] if gem.get("waarde") is None else [j["jaar"] for j in jaren if j.get("waarde") is not None and Decimal(j["waarde"]) < 0]
    uitleg = (_onderbouwing(gem, gem.get("ruim") or any(j.get("ruim") for j in jaren)) if basisjaar
              else "≈: afronding van de gemelde jaarwinsten weegt zwaar" if gem.get("geschat") else None)
    return [*(f"{welke} {tekst}" for welke, tekst in splitsing), f"met het verlies van {jarenreeks(verlies)}" if verlies else None, uitleg,
            *_buiten_gemiddelde(gem, met_bedrag=True)]


def _twaalf_tot(eind):
    return f"12 maanden t/m {MAANDEN[int(eind[5:7]) - 1]} {eind[:4]}"


def _twaalfregels(t, bekend):
    """Wat koers / winst over de laatste twaalf maanden begrenst of openhoudt. `bekend`: een reden die er al staat."""
    if not t:
        return []
    kw = t.get("koers_winst") or {}
    if kw.get("waarde"):
        regel = f"{_met({'geschat': kw.get('geschat')}, _procent(kw['waarde']))}: {'geschat, ' if kw.get('geschat') else ''}som van drie gemelde perioden"
    elif kw.get("niet_zinvol"):
        regel = f"{_twaalf_tot(t['eind'])} niet zinvol: {_in_zin(kw['reden'])}"
    elif t.get("waarde") is not None:
        reden = f"; {_in_zin(kw['reden'])}" if kw.get("reden") and kw["reden"] != bekend else ""
        regel = f"{_twaalf_tot(t['eind'])}: {_met({'geschat': t.get('geschat')}, per_aandeel(t['waarde'], t['valuta']))} per aandeel{reden}"
    else:
        regel = f"{_twaalf_tot(t['eind']) + ' open: ' if t.get('eind') else ''}{zonder_punt(t['reden'])}"
    return [regel, _zoekdatum(t) if t.get("gezocht_op") else None]


def _verhouding(naam, deel, eenheid=None):
    bekend = deel.get("waarde") is not None
    return cijfer(begrip=naam, waarde=deel.get("waarde"), eenheid=eenheid, woorden=woorden(deel), grens=deel.get("grens") if bekend else None, reden=deel.get("reden"),
                  status=deel.get("status") if bekend else None, geschat=GESCHAT if bekend and deel.get("geschat") else None)


def _tegels(u):
    """De tegels, en in `naast_elkaar` elk getal apart, voor de vergelijking met een ander aandeel."""
    koers, winst, kw, gem, twaalf, aantal, bw, kas = (u[k] for k in (
        "koers", "winst", "koers_winst", "gemiddelde_winst", "twaalf_maanden", "aantal", "beurswaarde", "kasrendement"))
    open_, zin = None if kw.get("waarde") else kw.get("reden"), verschilzin(gem)
    terugval = f"De wisselkoers van {dag(koers['datum'])} ontbreekt nog" if kw.get("terugval") else None
    voortgezet = "Winst uit voortgezette activiteiten" if winst.get("voortgezet") and (winst.get("jaar") or {}).get("waarde") is not None else None
    gkw, naam, tussen = gem.get("koers_winst") or {}, _tussentijds(twaalf), []
    if naam:
        lopend, vorig = twaalf["termen"]["lopend"], twaalf["termen"]["vorig"]
        tussen = [f"{naam} {lopend['jaar']}: {per_aandeel(lopend['waarde'], '').strip()} tegen {per_aandeel(vorig['waarde'], twaalf['valuta'])}", "niet op jaarbasis"]

    def eerder(datum):
        return f"koers van {dag(datum)}" if datum and datum != koers.get("datum") else None

    leeftijd = kw.get("leeftijd")
    rendement = _kastegel(kas, koers.get("datum"))
    return {
        "koers_winst": _tegel("Koers / winst", _verhouding("Koers / winst", kw), vergelijking=zin,
                              regels=[terugval, voortgezet, *_twaalfregels(twaalf, kw.get("reden")), _gemiddelderegel(gem, kw.get("reden")), kw.get("nieuwer_verslag")]),
        "winst": _tegel("Winst per jaar", regels=[voortgezet, *_jaarregels(gem), *tussen]),
        "beurswaarde": _tegel("Beurswaarde", cijfer(begrip="Beurswaarde", waarde=bw.get("waarde"), eenheid=bw.get("valuta"), reden=bw.get("reden"), status=bw.get("status"),
                                                   geschat=GESCHAT if bw.get("geschat") else None),
                              periode=f"koers van {dag(koers['datum'])}" if bw.get("waarde") else None,
                              vergelijking=f"{per_aandeel(koers['waarde'], koers['valuta'])} × {_aandelen(aantal['waarde'])} aandelen" if bw.get("waarde") else bw.get("reden"),
                              regels=[f"Aantal per {dag(aantal['peildatum'])}{_aantalverschil(aantal)}"
                                      if bw.get("waarde") else None]),
        "kasrendement": rendement,
        "uitkeringsrendement": _uitkeringstegel(u["uitkering"], koers.get("datum")),
        "naast_elkaar": {
            "jaarwinst": _tegel("Koers / winst op de jaarwinst", _verhouding("Koers / winst", kw), periode=f"winst {winst['boekjaar']}" if winst.get("boekjaar") else None,
                                vergelijking=open_, regels=[f"winst {_oud(leeftijd)}" if kw.get("waarde") else None, eerder(kw.get("datum")), terugval, voortgezet,
                                                            kw.get("nieuwer_verslag")]),
            "gemiddelde": _tegel("Koers / winst op de gemiddelde winst", _verhouding("Koers / gemiddelde winst", {**gkw, **{k: _kwstatus(gem).get(k) for k in ("grens", "geschat")}}
                                                                                    if gkw else {"reden": gem.get("reden")}),
                                 periode=f"gemiddelde winst {jarenreeks(gem['mee'])}" if gem.get("mee") else None, vergelijking=zin,
                                 regels=[_gemiddelderegel(gem), eerder(gkw.get("datum")) if gkw.get("waarde") else None, voortgezet, *_buiten_gemiddelde(gem)]),
            "kasrendement": {**rendement, "regels": [*rendement["regels"], *(f"gemiddelde: {r}" for r in _buiten_kas(kas))]} if kas.get("waarde") is not None else rendement}}


def _oud(maanden):
    return f"{maanden} {'maand' if maanden == 1 else 'maanden'} oud" if maanden else "minder dan een maand oud"


def _kastegel(kas, koersdag):
    """De kas van het laatste boekjaar en van gemiddeld vijf jaar tegenover dezelfde beurswaarde, met elk voorbehoud van de kas."""
    bekend, gem, maat, valuta = kas.get("waarde") is not None, kas.get("gemiddeld") or {}, kas.get("kasmaat") or {}, kas.get("valuta")
    vergeleken, ander, regels = gem.get("waarde") is not None, gem.get("kasmaat") or {}, []
    if bekend:
        merken = vastgesteld({"markeringen": list(dict.fromkeys([*maat.get("markeringen", ()), *(ander.get("markeringen", ()) if vergeleken else ())]))})
        regels = [
            _terugvalzin(kas["datum"], koersdag) if kas.get("terugval") else None, "≈: geschat" if merken["geschat"] else None, merken["opbouw"],
            # Het gemiddelde bevat het laatste jaar; zijn ontbrekende betalingen noemen dus ook die van dat jaar.
            *(betalingen(ander, len(gem["jaren"])) if vergeleken else betalingen(maat)), *voorbehouden({**maat, "voor": []}, valuta),
            *(f"gemiddelde: {klein(t)}" for t in (ander.get("onzeker") or () if vergeleken else ()) if t not in (maat.get("onzeker") or ())),
            klein(kas["grens_reden"]) if kas.get("grens_reden") else None]
    met_gemiddelde = (f"{groot(ander['grens']) + ' ' if ander.get('grens') else ''}{'≈ ' if gem.get('geschat') else ''}{_procent(gem['waarde'])}% met de gemiddelde kas "
                      f"over {jarenreeks(gem['jaren'])}") if vergeleken else gem.get("reden")
    return _tegel("Kasrendement", _verhouding("Kasrendement", kas, "%"), periode=f"kas {kas['jaar']}" if kas.get("jaar") else None,
                  vergelijking=met_gemiddelde if bekend else kas.get("reden"), regels=regels)


def _uitkeringstegel(uitkering, koersdag):
    """Wat het laatste boekjaar uitkeerde tegenover de beurswaarde en tegenover de kas."""
    naam = "Uitkeringsrendement"
    if "reden" in uitkering:
        return _tegel(naam, cijfer(begrip=naam, reden=uitkering["reden"]))
    r, j = uitkering["rendement"], uitkering["jaren"][-1]
    bekend, (van_de_kas, kasregels) = r.get("waarde") is not None, tegenover_kas(j)
    if bekend:
        delen = opsomming(f"{s} open" if (deel := r.get(s) or {}).get("waarde") is None else f"{_met({'grens': deel.get('grens')}, _procent(deel['waarde']))}% {s}"
                          for s in ("dividend", "inkoop"))
    else:
        delen = uitgekeerd(j) if any(j[s].get("waarde") is not None for s in ("dividend", "inkoop")) else None
    return _tegel(naam, _verhouding(naam, r, "%"), periode=f"uitkering {j['jaar']}", vergelijking=" · ".join(filter(None, (delen, van_de_kas))),
                  regels=[_terugvalzin(r["datum"], koersdag) if bekend and r.get("terugval") else None,
                          *deelredenen(j), *(j["dividend"].get("kort") or ()), *kasregels])


# ---------------------------------------------------------------- een bank of verzekeraar


def _met_grens(deel, tekst):
    return f"{deel['grens']} {tekst}" if deel.get("grens") else tekst


def _aftreknaam(post):
    return "preferente aandelen" if post["preferent"] else "andere eigenvermogensinstrumenten"


def _banktegels(u):
    """Drie getallen die bij elkaar horen: wat de belegger voor de boekwaarde betaalt, wat zij verdient en de koers tegenover de winst."""
    koers, winst, kw, aantal, bw, b, kb, zonder, rendement, op_koers = (u[k] for k in (
        "koers", "winst", "koers_winst", "aantal", "beurswaarde", "boekwaarde", "koers_boekwaarde", "zonder_immaterieel", "rendement", "op_de_koers"))
    jaar, w = winst.get("jaar") or {}, b.get("winst") or {}

    def bedrag(waarde):
        return f"{miljoen(waarde)} miljoen {b['valuta']}"

    if kb.get("waarde") is None:
        zonder_tekst = kb.get("reden")
    elif zonder.get("waarde") is not None:
        zonder_tekst = groot(_met_grens(zonder, f"{_procent(zonder['waarde'])} zonder goodwill en immateriële activa"))
    else:
        zonder_tekst = f"Zonder goodwill en immateriële activa {'niet zinvol' if zonder.get('niet_zinvol') else 'open'}. {zonder.get('reden')}"
    if op_koers.get("waarde") is not None:
        op_tekst = groot(_met_grens(op_koers, f"{_procent(op_koers['waarde'])}% op de koers{' van ' + dag(bw['datum']) if bw.get('datum') else ''}")) + ("." if rendement.get("waarde") is None else "")
    elif op_koers.get("reden") == rendement.get("reden"):
        op_tekst = None
    else:
        op_tekst = ("Op de koers open om dezelfde reden als koers / boekwaarde." if op_koers.get("reden") == kb.get("reden") else f"Op de koers open. {op_koers.get('reden')}")
    boekgrens = f"boekwaarde {_met_grens(b, bedrag(b['waarde']))}" if b.get("grens") else None
    return {
        "koers_boekwaarde": _tegel("Koers / boekwaarde", _verhouding("Koers / boekwaarde", kb), periode=f"balans {dag(b['eind'])}" if b.get("eind") else None,
                                   vergelijking=zonder_tekst, regels=[
                                       *(f"{_aftreknaam(p)} van {bedrag(p['waarde'])} tellen niet mee" for p in b.get("aftrek") or ()),
                                       f"het aantal aandelen is van {dag(aantal['peildatum'])}{_aantalverschil(aantal)}" if kb.get("waarde") is not None else None,
                                       f"{boekgrens}. {zonder_punt(b['grens_reden'])}" if boekgrens else None,
                                       _terugvalzin(bw["datum"], koers["datum"]) if bw.get("terugval") else None]),
        "rendement": _tegel("Rendement op boekwaarde", _verhouding("Rendement op boekwaarde", rendement, "%"), periode=f"winst {b['boekjaar']}" if b.get("boekjaar") else None,
                            vergelijking=" ".join(filter(None, (rendement.get("reden"), op_tekst))), regels=[
                                "na belasting, voor gewone aandeelhouders, op de eindstand",
                                f"winst {_met_grens(w, bedrag(w['waarde']))}. {zonder_punt(w['grens_reden'])}" if w.get("grens") else None, boekgrens]),
        "koers_winst": _tegel("Koers / winst", _verhouding("Koers / winst", kw), periode=f"winst {winst['boekjaar']}" if winst.get("boekjaar") else None,
                              vergelijking=(f"Koers {per_aandeel(kw['koers'], koers['valuta'])} tegenover {per_aandeel(jaar['waarde'], winst['valuta'])} winst per aandeel"
                                            if kw.get("waarde") else kw.get("reden")),
                              regels=[_terugvalzin(kw["datum"], koers["datum"]) if kw.get("terugval") else f"koers van {dag(kw['datum'])}" if kw.get("waarde") else None,
                                      "winst uit voortgezette activiteiten" if winst.get("voortgezet") and jaar.get("waarde") is not None else None, kw.get("nieuwer_verslag")])}


def _bankrijen(u):
    kw, bw, b, kb, zonder, rendement, op_koers, winst, aantal = (u[k] for k in (
        "koers_winst", "beurswaarde", "boekwaarde", "koers_boekwaarde", "zonder_immaterieel", "rendement", "op_de_koers", "winst", "aantal"))
    valuta, ev, jaar = b.get("valuta"), b.get("eigen_vermogen"), winst.get("jaar") or {}
    omrekening = " × wisselkoers" if bw.get("wisselkoers") else ""
    rekendag = bw if bw.get("terugval") else kw if kw.get("terugval") else None

    def verhouding(veld, naam, deel, eenheid=None, **bij):
        return _rij(veld, naam, waarde=deel.get("waarde"), woorden=woorden(deel), eenheid=eenheid, grens=deel.get("grens"), status=deel.get("status"), reden=deel.get("reden"), **bij)

    uit = _koersrijen(u)
    if rekendag:
        uit.append(_rekendagrij(u, rekendag, "De laatste dag met een slotkoers én een wisselkoers waarop deze jaarcijfers al bekend waren."))
    if u["wisselkoers"]:
        uit.append(_wisselrij(u, (rekendag or {}).get("datum"), bw.get("wisselkoers") or kw.get("wisselkoers"), rekendag))
    uit += [_aantalrij(u, grondslag=True), _beursrij(u, grondslag=True)]
    minderheid = (ev or {}).get("minderheid")
    uit.append(_rij("eigen_vermogen", "Eigen vermogen van de aandeelhouders", f"balans {dag(b['eind'])}" if b.get("eind") else None, peildatum=b.get("eind"),
                    waarde=(ev or {}).get("waarde"), eenheid=valuta, status=(ev or {}).get("status"), reden=b.get("reden"), bronnen=[
                        _feit(ev["feit"]), _blok("Hiervan afgetrokken, omdat de rekenrelaties van het verslag het in dit totaal meetellen:", feiten=[minderheid["feit"]])
                        if minderheid else _blok("Zonder minderheidsbelangen.")] if ev else ()))
    if ev and not b.get("aftrek"):
        uit.append(_rij("aftrek", "Niet voor gewone aandeelhouders", reden="Geen bewezen aftrek." if b.get("grens")
                        else "Geen: elk onderdeel van de balans komt aan gewone aandeelhouders toe."))
    uit += [_rij("aftrek", "Niet voor gewone aandeelhouders", _aftreknaam(p), waarde=str(-Decimal(p["waarde"])), eenheid=valuta, bronnen=[
        _feit(p["feit"]), _blok(p["opname"], kop="Zit in het eigen vermogen"), _blok(p["bewijs"], kop="Geen gewoon aandeel")]) for p in b.get("aftrek") or ()]
    if b.get("waarde"):
        uit.append(_rij("boekwaarde", "Boekwaarde", "voor gewone aandeelhouders", grondslag=True, waarde=b["waarde"], eenheid=valuta, grens=b.get("grens"), status=b.get("status"),
                        opbouw=b.get("opbouw"), reden=b.get("grens_reden"), bronnen=[_blok("Eigen vermogen van de aandeelhouders min wat niet aan gewone aandeelhouders toekomt.")]))
    if immaterieel := b.get("immaterieel"):
        uit.append(_rij("immaterieel", "Goodwill en immateriële activa", waarde=immaterieel.get("waarde"), eenheid=valuta, status=immaterieel.get("status"),
                        reden=immaterieel.get("reden"), bronnen=_feiten(immaterieel.get("feiten"), "Hiervan afgetrokken:"),
                        stappen=[f"boekwaarde zonder deze post: {_met_grens(b, _groot_bedrag(zonder['noemer'], valuta))}" if zonder.get("noemer") else None]))
    if w := b.get("winst"):
        uit.append(_bankwinst(b, w, valuta))
    uit.append(_rij("winst_per_aandeel", f"{WINST}{f' {jaar["jaar"]}' if jaar else ''}", "voortgezette activiteiten" if winst.get("voortgezet") else None,
                    waarde=jaar.get("waarde"), eenheid=winst.get("valuta"), per="aandeel", status=jaar.get("status"), reden=winst.get("reden") or jaar.get("reden"),
                    bronnen=[_feit(jaar.get("feit"))]))
    zonder_regel = (f"{_met_grens(zonder, _procent(zonder['waarde'], 2))} zonder goodwill en immateriële activa" if zonder.get("waarde") is not None
                    else zonder.get("reden") if zonder.get("reden") != kb.get("reden") else None)
    uit.append(verhouding("koers_boekwaarde", "Koers / boekwaarde", kb, stappen=[zonder_regel],
                          bronnen=[_blok(f"Beurswaarde{omrekening} ÷ boekwaarde, {_ONAFGEROND}")] if kb.get("waarde") is not None else ()))
    uit.append(verhouding("rendement", "Rendement op boekwaarde", rendement, "%", bronnen=[
        _blok(f"Winst voor gewone aandeelhouders ÷ boekwaarde op {dag(b['eind'])} × 100%. Verdienkracht toont een ander rendement: vóór belasting en op het gemiddelde "
              "eigen vermogen van de hele groep.")] if rendement.get("waarde") is not None else ()))
    # Zelfde koers en winst, ander aantal aandelen: daardoor is dit niet het omgekeerde van koers / winst.
    omgekeerd = (f"Het omgekeerde van koers / winst is {_procent(op_koers['omgekeerd'])}%. Dat deelt door het verwaterde, gewogen gemiddelde aantal aandelen over "
                 f"{winst['boekjaar']}; dit rendement door het aantal van {dag(aantal['peildatum'])}."
                 if op_koers.get("omgekeerd") else None)
    uit.append(verhouding("rendement_op_koers", "Rendement op de koers", op_koers, "%", stappen=[omgekeerd], bronnen=[
        _blok(f"Winst voor gewone aandeelhouders ÷ beurswaarde{f' ({omrekening.strip()})' if omrekening else ''} × 100%.")] if op_koers.get("waarde") is not None else ()))
    return [*uit, _koers_winstrij(u, f"Koers{' × wisselkoers' if kw.get('wisselkoers') else ''}")]


def _bankwinst(b, w, valuta):
    """De winst voor gewone aandeelhouders. Wijst de toelichting op de winst per aandeel de teller aan, dan staat dat bewijs erbij."""
    t, stap, bewijs = w.get("toelichting"), None, []
    if t:
        verschil, eenheid = t.get("verschil"), t["aansluiting"]["eenheid"]
        stap = (f"tabelbedrag uit de toelichting op de winst per aandeel: {_groot_bedrag(w['feiten'][0]['waarde'], valuta)} min {_groot_bedrag(verschil['waarde'], valuta)}"
                if verschil else "XBRL-bedrag, door de toelichting op de winst per aandeel als teller aangewezen")
        bewijs = [
            _blok(f"`{t['begrip']}` · tabel in een tekstblok, geen XBRL-bedrag", f"Regel “{t['regel']}” · kolom “{t['kolom']}” · gedrukt {t['gedrukt']}", f"Uit {t['referentie']}",
                  ("", t["link"], "Open de toelichting") if t.get("link") else None, t.get("link_reden"), kop=t["naam"], naam="jaarverslag"),
            _blok(t["aanwijzing"], kop="Aangewezen als teller", naam="jaarverslag"),
            _blok(f"{_groot_bedrag(verschil['waarde'], eenheid)}", *(f"“{r['regel']}” · gedrukt {r['gedrukt']}" for r in verschil["regels"]),
                  f"“{verschil['verklaring']}”" if verschil["verklaring"] != t["aanwijzing"] else None, kop="Verschil met de winst van de moedermaatschappij", naam="jaarverslag")
            if verschil else None,
            _blok(f"{_groot_bedrag(t['waarde'], eenheid)} ÷ {_aandelen(t['aantal']['waarde'])} aandelen gewogen gemiddeld past binnen de afronding bij:",
                  kop="Aansluiting op de gewone winst per aandeel", feiten=[t["aansluiting"]]),
            *(_blok(f"Zelfde bedrag in {v['referentie']}: “{v['regel']}” · gedrukt {v['gedrukt']}", ("", v["link"], "Open de toelichting") if v.get("link") else None, naam="jaarverslag")
              for v in t["versies"]),
            _blok(kop="Winst van de moedermaatschappij") if w.get("feiten") else None]
    return _rij("winst_gewoon", f"Winst voor gewone aandeelhouders {b.get('boekjaar')}", "na belasting", grondslag=True, waarde=w.get("waarde"), eenheid=valuta, grens=w.get("grens"),
                status=w.get("status"), opbouw=None if t else w.get("opbouw"), reden=w.get("reden") or w.get("grens_reden"), stappen=[stap],
                bronnen=[*bewijs, *_feiten(w.get("feiten"), "Hiervan afgetrokken:")])
