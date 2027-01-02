"""Prijs: het koersverloop met de jaarwinst en koers / winst per dag, hoeveel keer de winst per aandeel van het laatste jaar, van de laatste twaalf maanden en gemiddeld
over de laatste boekjaren de belegger betaalt, ook aan het eind van eerdere boekjaren, de beurswaarde, het kasrendement en
het uitkeringsrendement.

De koers hoort bij de notering, de winst per aandeel bij de onderneming en de soort aandelen. Beide uitkomsten
hebben hun eigen voorwaarden: blijft de ene open, dan blijft de andere staan. Een bank of verzekeraar krijgt naast koers / winst
de koers tegenover de boekwaarde. Wat vaststaat, blijft altijd zichtbaar.
Ontbreekt alleen de wisselkoers van de laatste koersdag, dan geldt koers / winst van de laatste dag die wel te rekenen is.
Rekent met onafgeronde bedragen.
"""

from calendar import monthrange
from datetime import date
from decimal import Decimal
from statistics import median

from ..aandelensoort import voor_soort
from ..boekjaren import PRIJSJAREN
from ..brondata import kies
from . import gemiddeldewinst
from .boekwaarde import verhoudingen
from .groeikaart import groeikaart
from .historiekaart import historiekaart
from .kasstroom import gemiddelde
from .kerncijfers import dagtekst as _dag
from .jaargrenzen import bij_bedrag
from .koerskaart import koerskaart
from .koerswinst import koers_en_winst
from .nietzinvol import niet_zinvol
from .notatie import groot, jarenreeks, opsomming, winst_per_aandeel
from .prijskaart import prijskaart, verschilzin
from .uitkering import uitkering
from .uitkeringskaart import uitkeringskaart
from .vaststelling import bij_prijs
from .vereistegroei import vereiste_groei
from .winstover import winst_over
from .winstoverkaart import winstoverkaart
from .zonderkas import eindkapitaal

# Zoveel mag een aantal van het gewogen verwaterde aantal uit de verslagen afwijken. De tien reguliere Europese ondernemingen uit de bronproef
# blijven binnen 3,5%; een deel van het totaal, zoals bij Nike (19%), valt erbuiten. De marge geldt als het aantal zonder bewijs over de soorten wordt
# nagerekend (`_nagerekend`), voor het aantal van meer soorten samen (`_alle_soorten`) en voor een oudere melding bij de AFM (`_geplaatst`).
MARGE = Decimal("0.05")
PRIJSVERSIE = 48
# Vanaf zoveel jaren zeggen het laagste, middelste en hoogste getal iets, en ook een gemiddelde.
MINIMUM = 3
# Zo oud, in maanden, is de winst van het jaar ervoor aan het eind van een boekjaar: de oudste winst in de historie.
OUDSTE = 12
PERIODEN = (10, 5, 3, 1)
# De duur in dagen van een verslagperiode vanaf het begin van het boekjaar.
_PERIODENAMEN = ((91, "kwartaal"), (182, "halfjaar"), (274, "negen maanden"))


def verouderd(uitkomst, reeks, gegevens, analyseversie):
    """Of de opgeslagen uitkomst niet op deze analyse, jaarcijfers en gegevens rust."""
    return not uitkomst or uitkomst["basis"] != _herkomst(reeks, gegevens, analyseversie)


def jaarcijferkenmerk(cijfers):
    """Waaraan een prijs de jaarcijfers van deze reeks of uitkomst van Verdienkracht herkent, of None zonder jaarcijfers. Een nieuwe
    publicatiekeuze verwerkt dezelfde levering opnieuw: de ophaaltijd alleen wijst dus geen versie aan."""
    return cijfers and kenmerk_van(cijfers.get("opgehaald_op"), cijfers.get("publicatiekeuze"))


def kenmerk_van(opgehaald_op, publicatiekeuze):
    return opgehaald_op and f"{opgehaald_op} · {publicatiekeuze}"


def past_bij(uitkomst):
    """Het `jaarcijferkenmerk` van de jaarcijfers waar deze prijs bij past, of None als zij er geen gebruikt."""
    return kenmerk_van(uitkomst["basis"]["jaarcijfers"], uitkomst["basis"].get("publicatiekeuze")) if uitkomst else None


def past(uitkomst, verdienkracht):
    """Of deze prijs naast deze uitkomst van Verdienkracht mag staan: zij rust op dezelfde jaarcijfers, of op geen. In dat laatste
    geval klopt de koers en blijft alles wat jaarcijfers vraagt open, met de reden."""
    return bool(uitkomst) and past_bij(uitkomst) in (None, jaarcijferkenmerk(verdienkracht))


def op_koersbestand(uitkomst, opgehaald_op):
    """Of deze prijs rust op het koersbestand van dit ophaalmoment, of op geen als dat None is."""
    return uitkomst["koers"].get("opgehaald_op") == (opgehaald_op and opgehaald_op.isoformat())


_BRONNEN = ("koers", "wisselkoers", "splitsingen", "dividend", "eenheid", "begin", "rente")


def gegevenskern(gegevens):
    """Het korte deel van de gegevens waaraan `verouderd` genoeg heeft."""
    return kies(gegevens, {"notering": None, **{naam: {"opgehaald_op": None} for naam in _BRONNEN}})


def _herkomst(reeks, gegevens, analyseversie):
    """De versies en ophaaltijden waarop een uitkomst rust, zoals Opslag ze als JSON teruggeeft."""
    aandeel = (reeks or {}).get("per_aandeel") or {}
    bericht = aandeel.get("tussentijds") or {}
    return {"prijsversie": PRIJSVERSIE, "analyseversie": analyseversie, "publicatiekeuze": reeks and reeks.get("publicatiekeuze"),
            "jaarcijfers": reeks and reeks.get("opgehaald_op"),
            "tussentijds": [bericht.get("stand"), bericht.get("gezocht_op")],
            # Ook een andere levering dan de gekozen kan een jaarverslag aantonen.
            "zonder_winst": [[b["boekjaar"], b["bekend_op"]] for b in aandeel.get("zonder_winst", ())],
            "voor_esef": [w["referentie"] for v in (aandeel.get("voor_esef") or {}).get("verslagen", ()) for w in v["versies"]], "notering": gegevens["notering"],
            "gegevens": {naam: (gegevens.get(naam) or {}).get("opgehaald_op")
                         for naam in _BRONNEN}}


def prijs(reeks: dict | None, gegevens: dict, verdienkracht: dict, analyseversie: int, op_boekwaarde: bool,
          aandeelhouders: dict | None = None, winstgroei: dict | None = None) -> dict:
    """De uitkomst voor één notering uit de opgeslagen jaarcijfers en de genormaliseerde gegevens bij de notering.
    `verdienkracht` is de analyse van dezelfde jaarcijfers; daaruit komt de kas. Met `op_boekwaarde` staat de koers
    tegenover de boekwaarde in plaats van de kas. `aandeelhouders` geeft per boekjaar de winst voor gewone
    aandeelhouders en van het laatste boekjaar het aantal aandelen, `winstgroei` de eigen groei van de winst."""
    uit = bij_prijs(_uitkomst(reeks, gegevens, verdienkracht, op_boekwaarde, aandeelhouders, winstgroei))
    if (gemiddeld := uit.get("gemiddelde_winst")) and (zin := verschilzin(gemiddeld)):
        uit["gemiddelde_winst"] = {**gemiddeld, "verschil": {**gemiddeld["verschil"], "zin": zin}}
    return {**uit, "kaart": prijskaart(uit), "basis": _herkomst(reeks, gegevens, analyseversie)}


def _uitkomst(reeks, gegevens, verdienkracht, op_boekwaarde, aandeelhouders, winstgroei):
    model = reeks and reeks["model"]
    gegevens = dict(gegevens)
    verloop = _verloop(gegevens.pop("reeks"), gegevens.pop("dividend"), gegevens["koers"].get("valuta"))
    koers, eenheid = gegevens["koers"], gegevens["eenheid"]
    aandeel = (reeks or {}).get("per_aandeel") or {}
    zonder = {"reden": (reeks and reeks.get("reden")) or "Er zijn geen bruikbare jaarcijfers met winst per aandeel."}
    winst = _winst(aandeel.get("winst") or zonder, eenheid)
    soorten = (aandeel.get("aantal") or {}).get("soorten")
    uit_winst = aandeelhouders and {"jaar": aandeelhouders["jaar"], **aandeelhouders["afgeleid"]}
    aantal = _aantal({k: v for k, v in (aandeel.get("aantal") or {}).items() if k != "soorten"}, koers, eenheid, uit_winst) or zonder
    boekjaren = gegevens.pop("historie")
    koers_winst = _koers_winst(koers, eenheid, winst, boekjaren, gegevens, verloop["punten"])
    historie = _historie(boekjaren, koers, eenheid, gegevens["splitsingen"])
    _met_winst(verloop, gegevens.pop("jaarwinsten"), gegevens.pop("wisselkoersen"), koers, eenheid, zonder["reden"], historie,
               (aandeel.get("voor_esef") or {}).get("reden"))
    if (vak := next(iter(verloop["winst"]["vakken"][-1:]), None)) and vak["jaar"] > winst.get("boekjaar", vak["jaar"]) and "reden" in vak:
        # De tegel houdt de laatst gelezen jaarwinst; dat er al een nieuwer verslag is, staat erbij.
        koers_winst["nieuwer_verslag"] = vak["reden"]
    # Een jaarbedrag houdt hier het voorbehoud dat het bij Verdienkracht heeft.
    grenzen = verdienkracht.get("jaargrenzen", {}).get("bedragen", {})
    getoond = koerskaart(verloop, gegevens, grenzen)
    for verhouding in (v for rij in historie.get("jaren", ()) for v in (rij, rij.get("voor", {})) if "winst" in v):
        verhouding |= bij_bedrag(grenzen, "per_aandeel", verhouding["jaar"])
    del gegevens["wisselbronnen"]
    wissel = gegevens["wisselkoers"] and {k: v for k, v in gegevens["wisselkoers"].items() if k != "eerder"}
    if op_boekwaarde:
        boekwaarde = _boekwaarde(reeks.get("boekwaarde") or zonder, aantal, koers, eenheid, gegevens, verloop["punten"])
        if {"waarde", "datum"} <= koers_winst.keys() and "waarde" in boekwaarde["op_de_koers"] and koers_winst["datum"] == boekwaarde["beurswaarde"]["datum"]:
            boekwaarde["op_de_koers"]["omgekeerd"] = str(100 / Decimal(koers_winst["waarde"]))
        return {"model": model, **{k: gegevens[k] for k in ("notering", "koers", "begin", "eenheid", "splitsingen")}, "wisselkoers": wissel,
                "verloop": getoond, "winst": winst, "koers_winst": koers_winst, **boekwaarde}
    aantal = _nagerekend(_alle_soorten(aantal, soorten, koers), uit_winst)
    beurswaarde = _beurswaarde(koers, eenheid, aantal, gegevens["splitsingen"])
    kas = _kasrendement(verdienkracht, beurswaarde, koers, eenheid, aantal, winst, gegevens, verloop["punten"])
    if aantal.get("soorten", {}).get("preferent"):
        kas = _voor_preferent_dividend(kas)
    uitgekeerd = uitkering(verdienkracht, (reeks or {}).get("uitkering") or (), PRIJSJAREN, lambda valuta: _op_rekendag(
        valuta, beurswaarde, koers, eenheid, aantal, winst, gegevens, verloop["punten"]), grenzen)
    twaalf = _twaalf_maanden(aandeel.get("tussentijds"), gegevens.pop("tussentijds"), winst, koers, eenheid, gegevens, verloop["punten"])
    gemiddeld = _gemiddelde_winst(boekjaren, winst, koers, eenheid, gegevens, verloop["punten"], aandeelhouders)
    for j in gemiddeld["jaren"]:
        j |= bij_bedrag(grenzen, "per_aandeel", j["jaar"])
        if "waarde" in j.get("winst", {}):
            j["winst"] = {**j["winst"], **bij_bedrag(grenzen, "teller", j["jaar"])}
    gegevens["wisselkoers"] = wissel
    vereist = vereiste_groei(kas, gegevens.pop("rente", None), koers_winst, winst.get("boekjaar"), winstgroei or zonder)
    uitkering_, groei = uitkeringskaart(uitgekeerd), groeikaart(vereist, kas, koers_winst, winst, koers, gegevens["notering"])
    return {"model": model, **gegevens, "verloop": getoond, "winst": winst, "koers_winst": koers_winst, "twaalf_maanden": twaalf, "gemiddelde_winst": gemiddeld,
            "aantal": aantal, "beurswaarde": beurswaarde, "historie": historiekaart(historie, koers, gegevens["notering"], gegevens["begin"]["soort"] == "onbevestigd"),
            "kasrendement": kas, "uitkering": uitkering_, "vereiste_groei": groei, "winst_over": _winst_over(verdienkracht, uitgekeerd, uitkering_, groei)}


def _winst_over(verdienkracht, uitgekeerd, uitkering_, groei):
    """Wat overbleef tegenover wat de vereiste groei vraagt, op de bedragen, grenzen en voorbehouden van de andere kaarten."""
    if "reden" in uitgekeerd:
        return {"reden": uitgekeerd["reden"]}
    rijen = verdienkracht["jaren"][-PRIJSJAREN:]
    boekjaren, kapitaal = (verdienkracht["kapitaalallocatie"] or {}).get("boekjaren", {}), eindkapitaal(rijen[-1])
    uit = winst_over(boekjaren, uitgekeerd["jaren"], kapitaal, groei.get("regels") or [{"open": {"reden": groei["reeks"]["reden"]}}])
    return winstoverkaart(uit, boekjaren, rijen, kapitaal, uitkering_, groei)


def _verloop(reeks, dividend, valuta):
    """De vergelijkbare koersen met per periode begin, einde en de verandering zonder en met dividend."""
    punten = reeks["punten"]
    if not punten:
        return {**reeks, "perioden": {}}
    laatste = date.fromisoformat(punten[-1][0])
    vensters = {"alles": punten}
    for jaren in PERIODEN:
        # 29 februari bestaat niet elk jaar; dan geldt 28 februari.
        dag = min(laatste.day, 28) if laatste.month == 2 else laatste.day
        vanaf = laatste.replace(year=laatste.year - jaren, day=dag).isoformat()
        vensters[str(jaren)] = [p for p in punten if p[0] >= vanaf]
    perioden = {}
    for naam, venster in vensters.items():
        begin, eind = venster[0], venster[-1]
        perioden[naam] = {"begin": begin, "eind": eind, "punten": len(venster), "verandering":
                          str((Decimal(eind[1]) / Decimal(begin[1]) - 1) * 100) if len(venster) > 1 else None,
                          # Loopt de reeks niet tot vóór het venster, dan is zij korter dan de gekozen periode.
                          "korter": naam != "alles" and len(venster) == len(punten),
                          **({"dividend": _met_dividend(dividend, begin, eind, valuta)} if len(venster) > 1 else {})}
    return {**reeks, "perioden": perioden, "dividend": dividend}


def _met_winst(verloop, jaren, wisselkoersen, koers, eenheid, reden, historie, eerder):
    """Zet de jaarwinsten en koers / winst per dag bij het koersverloop, en per periode waar de koersverandering vandaan kwam.
    `eerder`: waarom er geen jaarverslag van vóór ESEF telt."""
    vakken = [vak for j in jaren for vak in _jaarvakken(j, koers, eenheid)] if verloop["punten"] else []
    verloop["winst"], per_periode = koers_en_winst(vakken, reden, verloop["punten"], verloop["perioden"], koers.get("valuta"), wisselkoersen, historie, eerder)
    for naam, veranderingen in per_periode.items():
        verloop["perioden"][naam]["winst"] = veranderingen


def _jaarvakken(jaar, koers, eenheid):
    """Het vak van een jaar. Was al eerder een verslag over dat jaar bekend, dan gaat een open vak voor: het oudere jaar telt dan niet meer
    en de winst die telt nog niet."""
    vak, eerst = _jaarvak(jaar, koers, eenheid), jaar["bekend"]
    if eerst["op"] >= vak["vanaf"]:
        return [vak]
    wanneer = ("maar de dag waarop het bekend werd, is niet vastgelegd" if eerst["soort"] == "onbekend" else f"dat op {_dag(eerst['op'])} al {'bij de SEC was ingediend' if eerst['soort'] == 'indiening' else 'bekend was'}")
    telt = (f"De winst die telt, komt uit ESEF en is aantoonbaar bekend vanaf {'de registratie op ' if vak['bekend_soort'] == 'register' else ''}{_dag(vak['vanaf'])}."
            if vak["bekend_soort"] in ("register", "publicatie") else f"De winst die telt, is aantoonbaar vanaf {_dag(vak['vanaf'])}.")
    return [{**{k: vak[k] for k in ("jaar", "eind", "leeftijd")}, "vanaf": eerst["op"], "bekend_soort": eerst["soort"],
             "reden": f"Er is een jaarverslag over {jaar['jaar']}, {wanneer}. {telt}"}, vak]


def _jaarvak(jaar, koers, eenheid):
    """De jaarwinst per aandeel voor de soort van deze notering, vanaf de dag dat zij bekend was, met `waarde` op de aandelenbasis van
    de koerslijn of de reden waarom zij niet telt. Net als bij de tegel telt zij alleen als de notering aantoonbaar één aandeel is."""
    bedrag = _jaarwinst(jaar, _soort(eenheid))
    bekend = bedrag.get("bekend") or jaar["bekend"]
    vak = {"jaar": jaar["jaar"], "eind": jaar["eind"], "vanaf": bekend["op"], "bekend_soort": bekend["soort"],
           "leeftijd": _maanden(jaar["eind"], koers["datum"])}
    if bedrag["waarde"] is None:
        return {**vak, "reden": bedrag["reden"]}
    vak |= _gemeld(bedrag)
    if reden := _eenheid(eenheid):
        return {**vak, "reden": reden}
    # Alleen naast een bedrag dat telt: anders noemt de reden al wat het latere verslag meldt.
    op_basis = _op_koersbasis(bedrag, eenheid)
    return {**vak, **op_basis, **({"herzien": bedrag["herzien"]} if "herzien" in bedrag and "waarde" in op_basis else {})}


def _met_dividend(dividend, begin, eind, valuta):
    """De som van de dividenden met een ex-datum na de begindag en uiterlijk op de einddag, en de verandering daarmee, zonder herbelegging."""
    if "reden" in dividend:
        return {"reden": dividend["reden"]}
    lijst = [d for d in dividend["lijst"] if begin[0] < d["datum"] <= eind[0]]
    if dividend["tot"] < eind[0]:
        return {"reden": f"De dividendreeks loopt tot {_dag(dividend['tot'])} en reikt niet tot {_dag(eind[0])}."}
    if ander := sorted({d["valuta"] for d in lijst} - {valuta}):
        return {"reden": f"{dividend['bron']} noemt dividend in {' en '.join(ander)}, de koers staat in {valuta}."}
    if onzeker := [_dag(d["datum"]) for d in lijst if d.get("onzeker")]:
        return {"reden": f"Niet vast te stellen op welke aandelenbasis het dividend van {onzeker[0]} staat."}
    # Elke periode loopt tot de laatste koersdag; alleen het begin bepaalt dus of de koers haar bevestigt.
    if reden := next((o["reden"] for o in dividend["onbevestigd"] if o["van"] <= begin[0] <= o["tot"]), None):
        return {"reden": reden}
    som = sum((Decimal(d["waarde"]) for d in lijst), Decimal(0))
    return {"som": str(som), "verandering": str(((Decimal(eind[1]) + som) / Decimal(begin[1]) - 1) * 100)}


def _kaal(getal):
    return f"{Decimal(getal).normalize():f}"


def _basis(splitsingen, vanaf, bekend, wat, koersdatum, *, na=False):
    """(controleperiode, reden): of de koers en het gegeven op dezelfde aandelenbasis staan.

    `vanaf` is de vroegste dag van de basis van het gegeven, `bekend` de dag waarop het uiterlijk vastlag. De periode
    loopt tot en met de laatste van die dag en de koersdatum, zodat ook een splitsing na een oudere koers telt. Met `na`
    telt een splitsing op de begindatum zelf niet mee."""
    if koersdatum < vanaf:
        return None, (f"De koers van {_dag(koersdatum)} is ouder dan {wat} van {_dag(vanaf)}. "
                      "Niet vast te stellen dat beide op dezelfde aandelenbasis staan.")
    tot = max(koersdatum, bekend)
    if "reden" in splitsingen:
        return None, f"Niet vast te stellen of het aandeel is gesplitst. {splitsingen['reden']}"
    if reden := _gesplitst(splitsingen, vanaf, tot, na):
        return None, reden
    if splitsingen["tot"] < tot:
        return None, (f"De splitsingshistorie loopt tot {_dag(splitsingen['tot'])} en reikt niet tot {_dag(tot)}. "
                      "Een latere splitsing is niet uitgesloten.")
    return {"vanaf": vanaf, "tot": tot}, None


def _gesplitst(splitsingen, vanaf, tot, na):
    """De eerste bekende splitsing in de periode als reden, of None."""
    return next((_splitsingszin(s) for s in splitsingen.get("lijst", ()) if (vanaf < s["datum"] if na else vanaf <= s["datum"]) and s["datum"] <= tot), None)


def _splitsingszin(s):
    return f"Het aandeel is gesplitst op {_dag(s['datum'])} ({_kaal(s['nieuw'])} voor {_kaal(s['oud'])})."


def _winst(winst, eenheid):
    """De winst per aandeel van het laatste boekjaar voor de soort van deze notering."""
    if "jaren" not in winst:
        return winst
    laatste = winst["jaren"][0]
    return {**{k: v for k, v in winst.items() if k != "jaren"},
            "jaar": {"jaar": laatste["jaar"], **_bedrag(laatste["bedragen"], _soort(eenheid))}}


def _soort(eenheid):
    # Een certificaat verandert niets aan wat de onderneming per gewoon aandeel verdient.
    return "preferent" if eenheid["soort"] == "preferent" else "gewoon"


def _bedrag(bedragen, soort):
    return voor_soort(bedragen, soort) or {"waarde": None, "reden": "De publicatie koppelt de winst per aandeel niet aan de soort van dit aandeel."}


def _eenheid(eenheid):
    """Waarom de notering niet aantoonbaar één aandeel is, of None."""
    if eenheid["soort"] == "certificaat":
        return "Deze notering is een certificaat (ADR). Eén certificaat kan voor meer of minder dan één aandeel staan."
    if eenheid["soort"] is None:
        return f"Niet vast te stellen dat je op deze beurs één aandeel verhandelt. {eenheid['reden']}"
    return None


def _aandelenbasis(boekjaren, jaar, eenheid):
    """Waarom de winst per aandeel over dit jaar niet op de aandelenbasis van de koers staat, of None. Normalisatie stelt die basis vast uit
    alle verslagen, ook voor de lijn en de tabel per jaar. De publicatiedag alleen bewijst niet dat het verslag een eerdere splitsing bevat."""
    nu = next((_jaarwinst(j, _soort(eenheid)).get("nu") for j in boekjaren if j["jaar"] == jaar), None) or {}
    if "onzeker" in nu:
        return andere_basis(nu["onzeker"])
    return next((_splitsingszin(s) for s in nu.get("splitsingen", ())), None)


def _koers_winst(koers, eenheid, winst, boekjaren, gegevens, punten):
    bedrag = winst.get("jaar") or {}
    reden = koers.get("reden") or _eenheid(eenheid) or winst.get("reden") or bedrag.get("reden")
    if reden:
        return {"reden": reden}
    if Decimal(bedrag["waarde"]) <= 0:
        return niet_zinvol("Koers / winst", f"De winst per aandeel over {bedrag['jaar']}", winst_per_aandeel(bedrag["waarde"], winst["valuta"]))
    wat = "de publicatie van de winst" if winst["controle_soort"] == "publicatie" else "het boekjaareinde"
    periode, reden = _basis(gegevens["splitsingen"], winst["controle_vanaf"], winst["bekend_op"], wat, koers["datum"])
    if reden := reden or _aandelenbasis(boekjaren, bedrag["jaar"], eenheid):
        return {"reden": reden}
    dag = _rekendag(koers, winst["valuta"], winst["bekend_op"], gegevens["wisselkoers"], punten)
    if "reden" in dag:
        return dag
    # Pas als laatste delen, zodat een afgeronde omrekening de uitkomst niet raakt.
    factor = Decimal(dag["wisselkoers"] or 1)
    leeftijd = _maanden(winst["eind"], dag["datum"])
    return {"waarde": str(Decimal(dag["koers"]) * factor / Decimal(bedrag["waarde"])), **dag,
            "leeftijd": leeftijd, "ouder_dan_historie": leeftijd > OUDSTE,
            "winst": str(Decimal(bedrag["waarde"]) / factor), "valuta": koers["valuta"], "controle": periode}


def _twaalf_maanden(bericht, basis, winst, koers, eenheid, gegevens, punten):
    """De winst per aandeel over de laatste twaalf maanden, als som van drie gemelde perioden, en koers / winst daarop.

    De som is een schatting: elke periode heeft een eigen gemiddeld aantal aandelen. Blijft alleen de verhouding open, dan
    blijft de som staan. `ophalen`: opnieuw ophalen van de jaarcijfers kan de reden wegnemen."""
    if not bericht:
        return None
    uit = {k: bericht[k] for k in ("gezocht_op", "bericht") if k in bericht}
    if bericht["stand"] != "gevonden":
        return {**uit, "reden": _zoekreden(bericht), "ophalen": bericht["stand"] in ("niet_gezocht", "mislukt")
                or bericht.get("koppeling", {}).get("ontbreekt") == "zelfde_jaarcijfers"}
    uit = {**uit, "eind": bericht["bericht"]["eind"], **({"koppeling": bericht["koppeling"]} if "koppeling" in bericht else {})}
    jaar, soort = winst.get("jaar") or {}, _soort(eenheid)
    if jaar.get("waarde") is None or "lopend" not in bericht:
        return {**uit, "reden": f"de winst per aandeel over {winst.get('boekjaar') or 'het laatste boekjaar'} ontbreekt"}
    termen = {naam: _term(bericht[naam], soort) for naam in ("lopend", "vorig") if naam in bericht}
    uit = {**uit, "valuta": winst["valuta"], "termen": termen}
    if reden := next((_termreden(t, bericht["bericht"], winst) for t in termen.values() if t.get("waarde") is None), None):
        return {**uit, "reden": reden}
    # Normalisatie laat de lopende periode direct na de jaarwinst beginnen; zij hoort dus bij het volgende boekjaar.
    uit = {**uit, "periode": _periodenaam(termen["lopend"]), "termen": {
        naam: {**t, "jaar": winst["boekjaar"] + (naam == "lopend")} for naam, t in termen.items()}}
    van = basis["jaar"].get(soort) or basis["jaar"].get("alle") or {}
    if "splitsingen" not in van:
        return {**uit, "reden": andere_basis(van.get("onzeker") or {"soort": "splitsingshistorie", "tot": None}, "de drie bedragen")}
    jaarwinst = omgerekend(jaar["waarde"], van["splitsingen"])
    som = jaarwinst + Decimal(termen["lopend"]["waarde"]) - Decimal(termen["vorig"]["waarde"])
    uit = {**uit, "waarde": str(som), "jaarwinst": str(jaarwinst), "splitsingen": van["splitsingen"]}
    verhouding = _koers_twaalf(som, uit["eind"], bericht["bericht"], winst["valuta"], basis["koers"] if "koers" in basis else {},
                               koers, eenheid, gegevens, punten)
    dag = verhouding.get("datum") or koers.get("datum")
    return {**uit, "koers_winst": verhouding, **({"leeftijd": _maanden(uit["eind"], dag)} if dag and dag >= uit["eind"] else {})}


def _periodenaam(term):
    """De verslagperiode vanaf het begin van het boekjaar. Een kwartaal van een wekenjaar kan een week afwijken."""
    dagen = (date.fromisoformat(term["eind"]) - date.fromisoformat(term["start"])).days + 1
    naam = next((naam for duur, naam in _PERIODENAMEN if abs(duur - dagen) <= 8), f"{round(dagen / 7)} weken")
    return f"eerste {naam}"


def _koers_twaalf(som, eind, bericht, valuta, basis, koers, eenheid, gegevens, punten):
    """De koers van dezelfde rekendag als bij de jaarwinst, op de aandelenbasis van het bericht, gedeeld door de som."""
    if som <= 0:
        return niet_zinvol("Koers / winst", f"De winst per aandeel over de twaalf maanden tot en met {_dag(eind)}", f"≈ {winst_per_aandeel(som, valuta)}")
    if reden := koers.get("reden") or _eenheid(eenheid):
        return {"reden": reden}
    if koers["datum"] < bericht["bekend_op"]:
        return {"reden": f"De koers van {_dag(koers['datum'])} is ouder dan het bericht van {_dag(bericht['bekend_op'])}."}
    if "splitsingen" not in basis:
        return {"reden": andere_basis(basis["onzeker"])}
    dag = _rekendag(koers, valuta, bericht["bekend_op"], gegevens["wisselkoers"], punten)
    if "reden" in dag:
        return dag
    prijs_ = omgerekend(dag["koers"], basis["splitsingen"]) * Decimal(dag["wisselkoers"] or 1)
    return {"waarde": str(prijs_ / som), **dag, "splitsingen": basis["splitsingen"]}


def omgerekend(bedrag, splitsingen):
    """Een bedrag per aandeel na deze splitsingen; met `terug` op de basis van ervoor."""
    bedrag = Decimal(bedrag)
    for s in splitsingen:
        delen, maal = (s["oud"], s["nieuw"]) if s.get("terug") else (s["nieuw"], s["oud"])
        bedrag = bedrag * Decimal(maal) / Decimal(delen)
    return bedrag


def _gemiddelde_winst(boekjaren, winst, koers, eenheid, gegevens, punten, aandeelhouders):
    """De gemiddelde winst voor gewone aandeelhouders per aandeel van het laatste boekjaar, koers / winst daarop en hoe ver de laatste winst
    van het gemiddelde afwijkt.

    `waarde` van een jaar is zijn winst gedeeld door dat ene aantal, op de aandelenbasis van de koers. Staat het aantal niet vast, dan is het
    de gemelde winst per aandeel en is er geen gemiddelde. Het gemelde bedrag staat er altijd, ook als het jaar niet meetelt."""
    soort = _soort(eenheid)
    bedragen = [(j["jaar"], _jaarwinst(j, soort)) for j in boekjaren]
    # Is de laatste jaarwinst open, dan geven het begrip en de valuta van het nieuwste bekende jaar de maat.
    maat = winst if "valuta" in winst else next((b for _, b in reversed(bedragen) if b["waarde"] is not None), None)
    if maat is None:
        return {"jaren": [], "reden": winst.get("reden") or "Er zijn geen bruikbare jaarcijfers met winst per aandeel."}
    te_kort = "Een gemiddelde vraagt minstens drie vergelijkbare boekjaren."
    if not bedragen:
        return {"valuta": maat["valuta"], "jaren": [], "reden": te_kort}
    jaren = [{"jaar": jaar, **_vergelijkbaar(b, maat, eenheid)} for jaar, b in bedragen]
    uit, laatste = {"valuta": maat["valuta"]}, jaren[-1]["jaar"]
    per_jaar = (aandeelhouders or {}).get("winsten", {})
    winsten = {j["jaar"]: _zelfde_begrip(per_jaar.get(j["jaar"], {"reden": "De winst voor aandeelhouders ontbreekt, ook in het volgende verslag."}), maat)
               for j in jaren}
    jaren = [{**{k: v for k, v in j.items() if k not in ("waarde", "reden")}, **({"omgerekend": j["waarde"]} if "waarde" in j else {}),
              **({"aandeelreden": j["reden"]} if "reden" in j else {}), "winst": {k: v for k, v in winsten[j["jaar"]].items() if k not in ("marge", "andere_activiteiten")}}
             for j in jaren]
    aantal, noemer = _aandelen_laatste_boekjaar(jaren[-1], aandeelhouders)
    if noemer is None:
        gemeld = [{**j, **({"waarde": j["omgerekend"]} if "omgerekend" in j else {"reden": j["aandeelreden"]})} for j in jaren]
        return {**uit, "jaren": gemeld, "aantal": aantal, "reden": aantal["reden"]}
    bekend = {jaar: gemiddeldewinst.Winst(Decimal(w["waarde"]), Decimal(w["marge"]), w["status"]) for jaar, w in winsten.items() if "reden" not in w}
    mee = list(bekend)
    uit |= {"basisjaar": laatste, "aantal": aantal, "mee": mee, "jaren": [
        {**j, **(gemiddeldewinst.per_aandeel(bekend, [j["jaar"]], laatste, noemer) if j["jaar"] in bekend else {"reden": j["winst"]["reden"]})} for j in jaren]}
    if len(mee) < MINIMUM:
        return {**uit, "reden": te_kort, "voorbehoud": gemiddeldewinst.voorbehoud(bekend, {"grens": None})}
    gemiddeld = gemiddeldewinst.per_aandeel(bekend, mee, laatste, noemer)
    verhouding = _koers_gemiddeld(gemiddeld, mee, maat, koers, eenheid, gegevens, punten)
    return {**uit, **gemiddeld, "voorbehoud": gemiddeldewinst.voorbehoud(bekend, gemiddeld), "verschil": gemiddeldewinst.verschil(bekend, mee, laatste),
            "koers_winst": {**verhouding, **gemiddeldewinst.omgekeerd(gemiddeld)} if "waarde" in verhouding else verhouding}


def _zelfde_begrip(winst, maat):
    """De winst voor gewone aandeelhouders van een jaar, met `reden` als zij niet bij de winst per aandeel van de tegel past."""
    if "reden" in winst:
        return winst
    if winst["valuta"] != maat["valuta"]:
        return {**winst, "reden": f"De winst staat in {winst['valuta']}, niet in {maat['valuta']}."}
    if maat["voortgezet"] and winst["andere_activiteiten"]:
        return {**winst, "reden": winst["andere_activiteiten"]}
    return winst


def _aandelen_laatste_boekjaar(jaar, aandeelhouders):
    """(aantal, noemer): het gewogen gemiddelde aantal verwaterde aandelen van het laatste boekjaar op de aandelenbasis van de koers,
    rechtstreeks gemeld en anders afgeleid, of de reden waarom het openblijft zonder noemer."""
    if "omgerekend" not in jaar:
        return {"reden": jaar["aandeelreden"]}, None
    voor_alle = aandeelhouders["per_aandeel"] if aandeelhouders else {"reden": "De winst voor aandeelhouders ontbreekt."}
    if "reden" in voor_alle:
        return {"reden": voor_alle["reden"]}, None
    if aandeelhouders["jaar"] != jaar["jaar"] or Decimal(voor_alle["gemeld"]) != Decimal(jaar["gemeld"]):
        return {"reden": f"De winst per aandeel van deze notering over {jaar['jaar']} geldt niet voor alle aandelen samen."}, None
    methode = "gemeld" if "reden" not in aandeelhouders["gemeld"] else "afgeleid"
    bron, splitsingen = aandeelhouders[methode], jaar["splitsingen"]
    if "reden" in bron:
        return {"reden": bron["reden"]}, None
    # Een splitsing werkt op het aantal omgekeerd aan die op een bedrag per aandeel.
    factor = omgerekend(1, splitsingen)
    noemer = (gemiddeldewinst.Aantal(bron["waarde"] / factor, bron["marge"] / factor, False) if methode == "gemeld" else
              gemiddeldewinst.Aantal(omgerekend(voor_alle["gemeld"], splitsingen), omgerekend(voor_alle["marge"], splitsingen), True))
    return {"methode": methode, "waarde": str(bron["waarde"] / factor), "splitsingen": splitsingen,
            **{k: bron[k] for k in ("feit", "onzeker", "grens", "ruim", "verlies") if bron.get(k)}}, noemer


def afrondingsmarge(gemeld):
    """De halve eenheid van de laatste decimaal; een weggelaten nul maakt niet ruimer."""
    return Decimal("0.5").scaleb(min(Decimal(gemeld).normalize().as_tuple().exponent, -2))


def _vergelijkbaar(bedrag, maat, eenheid):
    """De gemelde winst per aandeel met haar waarde op de aandelenbasis van de koers, of waarom het jaar niet meetelt."""
    if bedrag["waarde"] is None:
        return {"reden": bedrag["reden"]}
    uit = _gemeld(bedrag)
    if bedrag["valuta"] != maat["valuta"]:
        return {**uit, "reden": f"De winst per aandeel staat in {bedrag['valuta']}, niet in {maat['valuta']}."}
    if bedrag["voortgezet"] != maat["voortgezet"]:
        begrip = "alleen de voortgezette activiteiten" if bedrag["voortgezet"] else "ook beëindigde activiteiten"
        return {**uit, "reden": f"De winst per aandeel omvat {begrip}, anders dan die van het laatste boekjaar."}
    return {**uit, **_op_koersbasis(bedrag, eenheid)}


def _gemeld(bedrag):
    return {"gemeld": bedrag["waarde"], **{k: bedrag[k] for k in ("valuta", "voortgezet", "verslag", "feit") if k in bedrag}}


def _op_koersbasis(bedrag, eenheid):
    """De `waarde` van een gemeld bedrag op de aandelenbasis van de laatste koers met de toegepaste splitsingen, of de reden."""
    if "onzeker" in bedrag["nu"]:
        return {"reden": andere_basis(bedrag["nu"]["onzeker"])}
    splitsingen = bedrag["nu"]["splitsingen"]
    if splitsingen and (reden := _eenheid(eenheid)):
        return {"reden": f"Niet vast te stellen of de splitsing van deze notering ook voor het aandeel geldt. {reden}"}
    return {"waarde": str(omgerekend(bedrag["waarde"], splitsingen)), "splitsingen": splitsingen}


def _koers_gemiddeld(gemiddeld, mee, maat, koers, eenheid, gegevens, punten):
    """De koers van dezelfde rekendag als bij de jaarwinst, gedeeld door de gemiddelde winst over de jaren `mee`."""
    if reden := koers.get("reden") or _eenheid(eenheid):
        return {"reden": reden}
    bekend = maat.get("controle_vanaf", maat["bekend_op"])
    if koers["datum"] < bekend:
        return {"reden": f"De koers van {_dag(koers['datum'])} is ouder dan de winst van {_dag(bekend)}."}
    if (winst := Decimal(gemiddeld["waarde"])) <= 0:
        delen = [gemiddeld.get("grens"), "≈" if gemiddeld.get("geschat") else None, winst_per_aandeel(winst, maat["valuta"])]
        return niet_zinvol("Koers / winst", f"De gemiddelde winst per aandeel over {jarenreeks(mee)}", " ".join(d for d in delen if d))
    dag = _rekendag(koers, maat["valuta"], maat["bekend_op"], gegevens["wisselkoers"], punten)
    return dag if "reden" in dag else {
        "waarde": str(Decimal(dag["koers"]) * Decimal(dag["wisselkoers"] or 1) / winst), **dag}


def _term(periode, soort):
    uit = {k: periode[k] for k in ("start", "eind", "ontbreekt", "andere_valuta", "sluit_niet_aan", "gemeld") if k in periode}
    return {**uit, **_bedrag(periode["bedragen"], soort)} if "bedragen" in periode else uit


def _termreden(term, bericht, winst):
    """Waarom de som open blijft door deze periode."""
    periode, stuk = _periode(term["start"], term["eind"]), f"het {bericht['soort']} van {_dag(bericht['bekend_op'])}"
    if "gemeld" in term:
        return f"de perioden sluiten niet op elkaar aan: nodig is {periode}, {stuk} meldt {_periode(*term['gemeld'])}"
    if "sluit_niet_aan" in term:
        return (f"de perioden sluiten niet op elkaar aan: tussen het jaarverslag tot en met {_dag(winst['eind'])} en {stuk} "
                "ontbreekt een jaarverslag")
    if "andere_valuta" in term:
        return f"de winst per aandeel over {periode} staat in {stuk} in {term['andere_valuta']}, niet in {winst['valuta']}"
    if "reden" in term:
        return f"de winst per aandeel over {periode} in {stuk} is niet vast te stellen. {term['reden']}"
    return f"de verwaterde winst per aandeel over {periode} ontbreekt in {stuk}"


def _periode(start, eind):
    begin = _dag(start)
    return f"{begin if start[:4] != eind[:4] else begin.rpartition(' ')[0]} \u2013 {_dag(eind)}"


def _zoekreden(bericht):
    """Wat de stand van de zoekopdracht betekent, met wat er ontbreekt of afwijkt."""
    stand = bericht["stand"]
    if stand == "mislukt":
        gemist = bericht.get("gemist")
        return "zoeken bij de SEC mislukt: " + (f"het {gemist['soort']} van {_dag(gemist['bekend_op'])} was niet op te halen" if gemist
                                                else bericht["fout"].rstrip("."))
    if stand != "koppeling":
        return {"niet_gezocht": "nog niet bij de SEC gezocht", "geen": "geen tussentijdse cijfers in XBRL",
                "geen_nieuwer": "geen bericht na het jaarverslag"}[stand]
    k, begin = bericht["koppeling"], "koppeling aan de SEC niet bevestigd: "
    if a := k.get("afwijking"):
        def bedrag(waarde):
            if waarde is None:
                return "tegenstrijdig"
            getal = f"{Decimal(waarde):.2f}" if a["per_aandeel"] else f"{Decimal(waarde) / 10**6:.0f} miljoen"
            return f"{getal.replace('.', ',')} {a['valuta']}"
        return (f"{begin}{'winst per aandeel' if a['per_aandeel'] else 'winst'} over {a['jaar']} is {bedrag(a['esef'])} in ESEF en "
                f"{bedrag(a['sec'])} in het {k['soort']}")
    if k["ontbreekt"] == "zelfde_jaarcijfers":
        return f"{begin}de zoekopdracht hoort bij jaarcijfers met een ander winstbegrip, een andere periode of een ander bedrag"
    if k["ontbreekt"] == "winst":
        return f"{begin}het {k['soort']} over {k['jaar']} meldt geen winst in hetzelfde begrip als ESEF"
    return f"{begin}een SEC-jaarverslag over {k['jaar']} met winst per aandeel in XBRL ontbreekt"


def _maanden(eind, dag):
    """De hele maanden tussen het einde van de winstperiode en een latere dag. Vanaf 31 december is 28 februari twee maanden."""
    van, tot = date.fromisoformat(eind), date.fromisoformat(dag)
    maanden = (tot.year - van.year) * 12 + tot.month - van.month
    return maanden - (tot.day < min(van.day, monthrange(tot.year, tot.month)[1]))


def _rekendag(koers, valuta, bekend_op, stand, punten):
    """De dag waarop een bedrag in `valuta` met de koers is te vergelijken, met beide koersen van die dag, of de reden.

    Dat is de laatste koersdag. Ontbreekt alleen haar wisselkoers, dan telt de laatste eerdere dag met beide koersen waarop de
    publicatie aantoonbaar bekend was. De splitsingscontroles van de aanroeper gelden tot en met de laatste koersdag, dus
    ook voor elke dag ervoor."""
    vandaag = {"datum": koers["datum"], "koers": koers["waarde"], "wisselkoers": None}
    if valuta == koers["valuta"]:
        return vandaag
    stand = stand or {"reden": "De wisselkoers op de koersdatum ontbreekt."}
    if stand.get("naar", valuta) != valuta:
        return {"reden": f"De wisselkoers van {koers['valuta']} naar {valuta} ontbreekt."}
    if stand.get("waarde") is not None:
        return {**vandaag, "wisselkoers": stand["waarde"]}
    eerder = stand.get("eerder", {})
    paar = next(((d, w) for d, w in reversed(punten) if d in eerder and d > bekend_op), None)
    if paar is None:
        return {"reden": f"{stand['reden']} Ook een eerdere dag met beide koersen sinds de publicatie van de winst ontbreekt."}
    return {"datum": paar[0], "koers": paar[1], "wisselkoers": eerder[paar[0]], "terugval": stand["reden"]}


def _kasrendement(verdienkracht, beurswaarde, koers, eenheid, aantal, winst, gegevens, punten):
    """Kas na leases en rente van het laatste boekjaar, en gemiddeld, als percentage van dezelfde beurswaarde."""
    cijfers = verdienkracht.get("kerncijfers")
    if not cijfers:
        return {"reden": verdienkracht.get("reden") or "Er zijn geen bruikbare jaarcijfers met kas na leases en rente."}
    kas = cijfers["perioden"][str(PRIJSJAREN)]["kas_na_leases"]
    uit = {k: kas[k] for k in ("jaar", "bedrag", "valuta", "grens", "grens_reden", "kasmaat") if k in kas}
    if "bedrag" not in kas:
        return {**uit, "reden": kas["reden"]}
    uit["gemiddeld"] = gemiddeld = gemiddelde(verdienkracht["jaren"][-PRIJSJAREN:])
    dag = _op_rekendag(kas["valuta"], beurswaarde, koers, eenheid, aantal, winst, gegevens, punten)
    if "reden" in dag:
        return {**uit, **dag}
    noemer = Decimal(dag["beurswaarde"]) * Decimal(dag["wisselkoers"] or 1)
    if "bedrag" in gemiddeld:
        uit["gemiddeld"] = {**gemiddeld, "waarde": str(Decimal(gemiddeld["bedrag"]) / noemer * 100)}
    return {**uit, "waarde": str(Decimal(kas["bedrag"]) / noemer * 100), **dag}


def _op_rekendag(valuta, beurswaarde, koers, eenheid, aantal, winst, gegevens, punten):
    """De beurswaarde waartegen een jaarbedrag in `valuta` is te zetten, met haar rekendag en koersen, of de reden."""
    if "reden" in beurswaarde:
        return {"reden": beurswaarde["reden"]}
    dag = _rekendag(koers, valuta, winst.get("bekend_op", "9999"), gegevens["wisselkoers"], punten)
    if "reden" in dag:
        return {"reden": dag["reden"]}
    # Dezelfde controles op het aantal, nu voor de rekendag; de tegel Beurswaarde houdt de nieuwste koers.
    op_dag = _beurswaarde({**koers, "datum": dag["datum"], "waarde": dag["koers"]}, eenheid, aantal, gegevens["splitsingen"])
    if "reden" in op_dag:
        return {"reden": op_dag["reden"]}
    return {**dag, "beurswaarde": op_dag["waarde"], "koersvaluta": koers["valuta"]}


def _boekwaarde(cijfers, aantal, koers, eenheid, gegevens, punten):
    """De beurswaarde van de gewone aandelen tegenover hun boekwaarde en winst uit het laatste jaarverslag."""
    soort = aantal.get("enige_soort") or {}
    if soort.get("alleen_preferent") and any(a["preferent"] for a in cijfers.get("aftrek", ())):
        # Alleen preferente aandelen stonden het bewijs in de weg, en die tellen in de boekwaarde niet meer mee.
        aantal = {**aantal, "enige_soort": {**soort, "stand": "bewezen", "reden": (
            "Naast de gewone aandelen staan alleen preferente aandelen uit. Hun boekwaarde is van het eigen vermogen afgetrokken.")}}
    dag, beurswaarde = {}, _beurswaarde(koers, eenheid, aantal, gegevens["splitsingen"])
    if "waarde" in beurswaarde and cijfers.get("valuta"):
        dag = _rekendag(koers, cijfers["valuta"], cijfers["bekend_op"], gegevens["wisselkoers"], punten)
        # Dezelfde controles op het aantal, nu voor de rekendag.
        beurswaarde = dag if "reden" in dag else {**_beurswaarde(
            {**koers, "datum": dag["datum"], "waarde": dag["koers"]}, eenheid, aantal, gegevens["splitsingen"]), **dag}
    noemer = beurswaarde if "reden" in beurswaarde else {
        "waarde": str(Decimal(beurswaarde["waarde"]) * Decimal(dag.get("wisselkoers") or 1))}
    return {"aantal": aantal, "beurswaarde": beurswaarde, "boekwaarde": cijfers, **verhoudingen(cijfers, noemer)}


def _historie(jaren, koers, eenheid, splitsingen):
    """Koers / winst aan het eind van de laatste boekjaren, op de winst van het jaar zelf en in `voor` op die van het jaar
    ervoor, met per reeks het laagste, middelste en hoogste getal."""
    if reden := _eenheid(eenheid) or (None if jaren else "Er zijn geen bruikbare jaarcijfers met winst per aandeel."):
        return {"reden": reden}
    soort, uit = _soort(eenheid), []
    basis = _bedrag(jaren[0].get("voor", {}).get("bedragen", {}), soort).get("basis")
    for j in jaren:
        rij = _boekjaar(j, soort, koers)
        # Waar de winst per aandeel op een nieuwe aandelenbasis overgaat, telt van het vorige jaar met een bekende basis.
        nu = rij.pop("basis", None)
        if nu is not None and basis is not None and nu > basis:
            rij["overgang"] = splitsingen["lijst"][basis:nu]
        basis = basis if nu is None else nu
        uit.append(rij)
    return {"jaren": uit, **_spreiding(uit), "voor": _spreiding([r["voor"] for r in uit if "voor" in r])}


def _spreiding(uitkomsten):
    waarden = [Decimal(u["waarde"]) for u in uitkomsten if "waarde" in u]
    if len(waarden) < MINIMUM:
        return {}
    return {"laagste": str(min(waarden)), "mediaan": str(median(waarden)), "hoogste": str(max(waarden))}


def _boekjaar(jaar, soort, koers):
    """Eén boekjaar met wat vaststaat: de koers met datum en de verhouding met de winst van het jaar zelf en het jaar ervoor."""
    if "eind" not in jaar:
        return jaar
    slot, voor = jaar["koers"], jaar["voor"]
    zelf, eerder = _jaarwinst(jaar, soort), _jaarwinst(voor, soort)
    rij = {"jaar": jaar["jaar"], "eind": jaar["eind"], "basis": zelf.get("basis"),
           **_verhouding(zelf, jaar["jaar"], slot, jaar["eind"], koers.get("valuta")),
           "voor": {"jaar": voor["jaar"], **_verhouding(eerder, voor["jaar"], slot, jaar["eind"], koers.get("valuta"))}}
    if "datum" in slot:
        return {**rij, "koers": {**slot, "valuta": koers["valuta"]}}
    # Zonder koers vervallen beide punten om dezelfde reden, ook als het jaar ervoor een verliesjaar was.
    rij["voor"] = {"jaar": voor["jaar"], "winst": rij["voor"]["winst"], "reden": _zonder_koers(slot["grens"], jaar["eind"])}
    return rij


def _jaarwinst(jaar, soort):
    return {"waarde": None, "reden": jaar["reden"]} if "reden" in jaar else _bedrag(jaar["bedragen"], soort)


def _verhouding(winst, jaar, slot, eind, valuta):
    """De winst per aandeel en, als koers en winst op dezelfde basis staan, de verhouding; anders de reden."""
    uit = {"winst": {k: winst[k] for k in ("waarde", "valuta", "voortgezet", "verslag", "feit", "reden") if k in winst}}
    if winst["waarde"] is None:
        return {**uit, "reden": winst["reden"]}
    if Decimal(winst["waarde"]) <= 0:
        return {**uit, **niet_zinvol("Koers / winst", f"De winst per aandeel over {jaar}", winst_per_aandeel(winst["waarde"], winst["valuta"]))}
    if "grens" in slot:
        return {**uit, "reden": _zonder_koers(slot["grens"], eind)}
    if "onzeker" in winst:
        return {**uit, "reden": andere_basis(winst["onzeker"])}
    uit["splitsingen"] = winst["splitsingen"]
    wissel = None
    if winst["valuta"] != valuta:
        wissel = winst.get("wisselkoers")
        if wissel is None:
            return {**uit, "reden": f"De wisselkoers van {valuta} naar {winst['valuta']} op {_dag(slot['datum'])} ontbreekt."}
        uit["wisselkoers"] = {"van": valuta, "naar": winst["valuta"], "waarde": wissel}
    return {**uit, "waarde": str(Decimal(winst["koers"]) * Decimal(wissel or 1) / Decimal(winst["waarde"]))}


def _zonder_koers(grens, eind):
    if grens["soort"] == "ontbreekt":
        return f"Er is geen slotkoers van de laatste handelsdag tot en met {_dag(eind)}."
    vanaf = _dag(grens["vanaf"])
    return {
        "beurs": f"De huidige notering begon op {vanaf}, na het einde van dit boekjaar.",
        "voorganger": f"De eerdere notering op deze beurs begon op {vanaf}, na het einde van dit boekjaar.",
        "wisseling": f"De huidige notering is pas vanaf {vanaf} bevestigd, na het einde van dit boekjaar.",
        "verslag": f"De aandelen zijn door andere vervangen. Koersen tellen pas vanaf {vanaf}, na het einde van dit boekjaar.",
        "vervangen": "Op deze beurs is eerder een andere ISIN verhandeld en de dag van de wisseling is niet bekend.",
        "onderbreking": f"Vóór {vanaf} zit een onderbreking of een sprong in de koers die geen splitsing verklaart.",
    }[grens["soort"]]


def andere_basis(onzeker, wat="koers en winst"):
    if onzeker["soort"] == "splitsingshistorie":
        return (f"Niet vast te stellen of {wat} op dezelfde aandelenbasis staan. De splitsingshistorie "
                + (f"loopt maar tot {_dag(onzeker['tot'])}." if onzeker["tot"] else "ontbreekt of is ouder dan de koers."))
    if onzeker["soort"] == "vergelijking":
        van, naar = (f"{Decimal(onzeker[k]):.{max(2, -Decimal(onzeker[k]).as_tuple().exponent)}f}".replace(".", ",") for k in ("van", "naar"))
        return (f"Niet vast te stellen op welke aandelenbasis deze winst per aandeel staat. Het jaarverslag over {onzeker['verslag']} noemt "
                f"over {onzeker['jaar']} {naar} {onzeker['valuta']} in plaats van {van}, zonder splitsing die dat verklaart.")
    if onzeker["soort"] == "vervanging":
        wat = (f"Volgens het jaarverslag zijn de aandelen op {_dag(onzeker['gemeld'])} vervangen" if "gemeld" in onzeker
               else f"De koersen tellen vanaf {_dag(onzeker['vanaf'])}")
        return (f"Niet vast te stellen of koers en winst op dezelfde aandelenbasis staan. {wat}, na het boekjaar van deze "
                "winst, en het volgende jaarverslag bevestigt het bedrag niet.")
    splitsing = f"de splitsing van {_dag(onzeker['datum'])} ({_kaal(onzeker['nieuw'])} voor {_kaal(onzeker['oud'])})"
    if onzeker["soort"] == "winst":
        return f"Niet vast te stellen of de winst per aandeel {splitsing} al bevat."
    return (f"De geleverde koers bevat {splitsing} al, de winst per aandeel niet." if onzeker["verwerkt"]
            else f"Niet vast te stellen of de geleverde koers {splitsing} al bevat.")


def _aantal(aantal, koers, eenheid, uit_winst=None):
    """Het aantal dat bij de koersdatum hoort, met zijn peildatum of de reden waarom het niet telt. Een verslag geeft zijn `opgaven`;
    `methode` zegt hoe een jaarverslag het aantal op zijn einde vaststelt. Meldt het verslag geen aantal, dan staan er `meldingen` bij de AFM."""
    if not aantal:
        return None
    if aantal["bron"] == "AFM":
        return _geplaatst(aantal, koers, eenheid, uit_winst)
    passend = [o for o in aantal["opgaven"] if o["peildatum"] <= koers.get("datum", "9999")]
    rest = {k: v for k, v in aantal.items() if k != "opgaven"}
    if not passend:
        bron = "jaarverslag" if any("methode" in o for o in aantal["opgaven"]) else f"{aantal['bron']}-voorblad"
        return {**rest, "waarde": None, "reden": aantal.get("reden") or f"Het {bron} meldt geen totaal aantal aandelen tot en met de koersdatum."}
    gekozen = max(passend, key=lambda o: o["peildatum"])
    if (einde := gekozen.get("vervalt")) and einde["vanaf"] <= koers.get("datum", "9999"):
        return {**rest, "waarde": None, "reden": einde["reden"]}
    return {**rest, **{k: v for k, v in gekozen.items() if k != "vervalt"}}


def _geplaatst(aantal, koers, eenheid, uit_winst):
    """Het geplaatste aantal uit de nieuwste AFM-melding tot en met de koersdatum, in `melding`, of de reden waarom zij niet telt.

    Noemt zij precies één soort met een positief aantal, dan bewijst dat voor de beurswaarde dat er één soort is, tenzij het jaarverslag
    in XBRL meer soorten meldt of een verslag niet was op te halen. Een melding van vóór het verslageinde moet bij het gewogen aantal passen."""
    rest = {"waarde": None, **{k: v for k, v in aantal.items() if k != "meldingen"}}
    if "reden" in aantal:
        return rest
    passend = [m for m in aantal["meldingen"] if m["datum"] <= koers.get("datum", "9999")]
    if not passend:
        return {**rest, "reden": "Het AFM-register heeft geen melding tot en met de koersdatum."}
    datum = max(m["datum"] for m in passend)
    nieuwste = [m["soorten"] for m in passend if m["datum"] == datum]
    wat = f"De nieuwste AFM-melding van {_dag(datum)}"
    rest["melding"] = {"datum": datum, "soorten": nieuwste[0]}
    if len(nieuwste) > 1:
        return {**rest, "reden": f"Het AFM-register heeft meer dan één melding van {_dag(datum)}, met verschillende aantallen."}
    soorten, = nieuwste
    if eenheid["isin"] not in {s["isin"] for s in soorten}:
        return {**rest, "reden": f"{wat} noemt het ISIN van dit aandeel niet."}
    if any(s["waarde"] is None for s in soorten):
        return {**rest, "reden": f"{wat} noemt niet bij elke soort een leesbaar aantal."}
    positief = [s for s in soorten if Decimal(s["waarde"]) > 0]
    if len(positief) > 1:
        return {**rest, "reden": f"{wat} noemt {len(positief)} soorten aandelen met een positief aantal. De koers van dit aandeel geldt niet voor alle soorten."}
    if not positief or positief[0]["isin"] != eenheid["isin"]:
        return {**rest, "reden": f"{wat} noemt voor dit aandeel geen positief aantal."}
    waarde = positief[0]["waarde"]
    if datum < aantal["verslageinde"]:
        rest["toets"] = toets = _oude_melding(waarde, aantal.get("jaarcijfer"), uit_winst)
        if "reden" in toets:
            return {**rest, "reden": f"{wat} is ouder dan het laatste jaarverslag. {toets['reden']}"}
    soort = aantal["enige_soort"]
    if not (soort.get("gemeld") or soort.get("onbereikbaar")):
        soort = {"stand": "bewezen", "bronnen": [], "reden": f"{wat} noemt één soort met een positief aantal. Dat bewijs geldt alleen voor de beurswaarde."}
    return {**rest, "waarde": waarde, "peildatum": datum, "enige_soort": soort}


def _oude_melding(waarde, jaarcijfer, uit_winst):
    """Of een melding van vóór het verslageinde past bij het gewogen aantal over het boekjaar, en anders bij het aantal uit de winst. Zij past pas
    als geen aantal binnen de afronding meer dan 5% afwijkt. Is van de winst voor gewone aandeelhouders alleen een bovengrens bekend, dan is ook
    het aantal hoogstens zo hoog: dat kan een te hoge melding weerleggen, maar geen melding bevestigen."""
    if jaarcijfer:
        midden, marge = Decimal(jaarcijfer["waarde"]), Decimal(jaarcijfer["feit"].get("marge", 0))
        naam, maten, grens = "het gewogen verwaterde aantal over het boekjaar", (midden, midden - marge, midden + marge), False
    elif uit_winst and "waarde" in uit_winst:
        naam, maten = "het aantal uit winst en winst per aandeel", [uit_winst[k] for k in ("waarde", "laag", "hoog")]
        grens = bool(uit_winst.get("grens") or uit_winst.get("onzeker"))
    else:
        return {"reden": "Het jaarverslag geeft geen gewogen aantal en geen aantal uit winst en winst per aandeel om haar te toetsen."}
    grof = "Het jaarverslag is te grof afgerond om haar te toetsen."
    if not all(maten):
        return {"naam": naam, "reden": grof}
    uit = {"naam": naam, "maat": str(maten[0]), "verschil": str(_verschil(waarde, maten[0]) * 100), **({"grens": "hoogstens"} if grens else {}),
           **({"feit": jaarcijfer["feit"]} if jaarcijfer else {})}
    afwijkend = f"Het aantal wijkt meer dan 5% af van {naam}."
    if grens:
        return {**uit, "reden": afwijkend if _verschil(waarde, maten[2]) > MARGE else
                "Van de winst voor gewone aandeelhouders is alleen een bovengrens bekend. Het aantal uit winst en winst per aandeel kan lager zijn en bevestigt haar niet."}
    if abs(_verschil(waarde, maten[0])) > MARGE:
        return {**uit, "reden": afwijkend}
    return uit if all(abs(_verschil(waarde, m)) <= MARGE for m in maten) else {**uit, "reden": grof}


def _verschil(aantal, maat):
    return Decimal(aantal) / Decimal(maat) - 1


def _alle_soorten(aantal, soorten, koers):
    """Bij meer soorten gewone aandelen het nieuwste aantal van alle soorten samen, met de drie `controles` of het voor de beurswaarde telt.

    Eén koers voor alle soorten klopt alleen als zij economisch gelijk zijn: dezelfde gewone winst per aandeel. Dat het aantal compleet is, volgt
    uit het gewogen verwaterde aantal in hetzelfde 10-K en dat over de nieuwste periode. Slaagt een controle niet, dan staat de `reden` erbij."""
    if not soorten or aantal["enige_soort"]["stand"] != "meer":
        return aantal  # ook als een nieuwer jaarverslag niet is gelezen: dan is dit niet het laatste
    rest = {k: v for k, v in aantal.items() if k in ("bron", "enige_soort", "controle", "jaarcijfer")}
    if "reden" in soorten:
        return {**rest, "waarde": None, "reden": soorten["reden"], "soorten": {}}
    passend = [o for o in soorten["opgaven"] if o["peildatum"] <= koers.get("datum", "9999")]
    if not passend:
        return {**rest, "waarde": None, "reden": "De SEC-verslagen melden geen aantal voor alle soorten gewone aandelen tot en met de koersdatum.", "soorten": {}}
    gekozen = passend[-1]
    if gekozen["waarde"] is None:
        return {**rest, **gekozen, "soorten": {}}
    controles = [_gelijke_winst(soorten["winst"], {p["lid"]: p["rol"] for p in soorten["opgaven"][0]["posten"]}),
                 _tegenover(gekozen["waarde"], soorten["verwaterd"], "Gewogen verwaterd aantal", "het gewogen verwaterde aantal in het laatste 10-K"),
                 _tegenover(gekozen["waarde"], aantal.get("controle"), "Gewogen verwaterd aantal over de nieuwste periode",
                            "het gewogen verwaterde aantal over de nieuwste periode in een 10-Q of 10-K")]
    redenen = [c["reden"] for c in controles if "reden" in c]
    verschil = controles[-1].get("verschil")
    return {**rest, **gekozen, **({"verschil": str(abs(Decimal(verschil)))} if verschil else {}),
            "soorten": {"controles": controles, "preferent": soorten["preferent"]}, **({"reden": " ".join(redenen)} if redenen else {})}


def _gelijke_winst(winst, soorten):
    """Of het verslag voor alle `soorten` (lid -> naam) dezelfde gewone winst per aandeel meldt: één bedrag, of voor elke soort hetzelfde. Bedragen
    staan alleen naast elkaar bij hetzelfde begrip, dezelfde periode en dezelfde valuta."""
    uit, groepen = {"naam": "Gewone winst per aandeel", "winst": winst}, {}
    for w in winst:
        groepen.setdefault((w["begrip"], w["start"], w["valuta"]), []).append(w)
    if not groepen:
        return {**uit, "reden": "Het laatste 10-K meldt geen gewone winst per aandeel over het boekjaar."}
    if any(w["waarde"] is None for w in winst):
        return {**uit, "reden": "Het laatste 10-K meldt tegenstrijdige bedragen voor de gewone winst per aandeel."}
    for groep in groepen.values():
        if len({Decimal(w["waarde"]) for w in groep}) > 1:
            bedragen = ", ".join(f"{w.get('rol', 'zonder uitsplitsing')} {winst_per_aandeel(w['waarde'], w['valuta'])}" for w in groep)
            return {**uit, "reden": f"De gewone winst per aandeel verschilt per soort aandelen: {bedragen}. Eén koers voor alle soorten klopt dan niet."}
    for groep in groepen.values():
        gemeld = {w["lid"] for w in groep if "lid" in w}
        if gemeld and (mist := [naam for lid, naam in soorten.items() if lid not in gemeld]):
            return {**uit, "reden": f"Het laatste 10-K splitst de gewone winst per aandeel uit, maar meldt haar niet voor {opsomming(mist)}."}
    return uit


def _tegenover(aantal, maat, naam, wat):
    """Het verschil van het aantal met een ander gemeld aantal, met de reden als dat ontbreekt of te groot is."""
    if maat is None:
        return {"naam": naam, "reden": f"{groot(wat)} is niet eenduidig bekend. Niet te controleren of het aantal compleet is."}
    verschil = _verschil(aantal, maat["waarde"])
    return {"naam": naam, "maat": maat, "verschil": str(verschil * 100),
            **({"reden": f"Het aantal gewone aandelen wijkt meer dan 5% af van {wat}."} if abs(verschil) > MARGE else {})}


def _voor_preferent_dividend(kas):
    """Het kasrendement met het voorbehoud dat dividend op uitstaande preferente aandelen nog van de kas af kan gaan."""
    def bij(deel):
        maat = deel.get("kasmaat")
        return {**deel, "kasmaat": {**maat, "voor": [*maat["voor"], "eventueel preferent dividend"]}} if maat else deel
    return bij({**kas, "gemiddeld": bij(kas["gemiddeld"])} if "gemiddeld" in kas else kas)


def _nagerekend(aantal, uit_winst):
    """Staat niet vast dat er één soort aandelen is, dan telt het aantal toch als het aantoonbaar compleet is: het aantal uit winst
    en winst per aandeel past bij het gewogen verwaterde aantal over het boekjaar, en het gebruikte aantal bij dat over de nieuwste periode. Een
    aantal uit een ESEF-jaarverslag geldt op het verslageinde en hoort dus bij hetzelfde boekjaar. Een
    ontbrekende soort gewone aandelen maakt een van beide verschillen te groot. Het klassebewijs zelf blijft zoals het is.

    Van de winst voor gewone aandeelhouders is soms alleen een bovengrens bekend. Het werkelijke aantal is dan hoogstens lager,
    en een lager aantal wijst niet op ontbrekende aandelen."""
    soort = aantal.get("enige_soort") or {}
    if uit_winst is None or aantal.get("bron") == "AFM" or soort.get("stand") != "open" or soort.get("onbereikbaar"):
        return aantal
    jaarcijfer, op_einde = aantal.get("jaarcijfer"), "controle" not in aantal
    maat = jaarcijfer if op_einde else aantal["controle"]
    over = "over het boekjaar" if op_einde else "over de nieuwste periode"
    boekjaar = {"jaar": uit_winst["jaar"], "gewogen": jaarcijfer}
    nu = {"naam": "Op het verslageinde" if op_einde else "Nu", "over": over, "gewogen": maat}
    if "reden" in uit_winst:
        boekjaar["reden"] = uit_winst["reden"]
    else:
        boekjaar |= {"waarde": str(uit_winst["waarde"]), **{k: uit_winst[k] for k in ("onzeker", "grens", "ruim") if uit_winst.get(k)}}
        if jaarcijfer is None:
            boekjaar["reden"] = "Er is geen gewogen verwaterd aantal uit het jaarverslag om het aantal uit de winst te controleren."
        else:
            verschil = _verschil(jaarcijfer["waarde"], uit_winst["waarde"])
            boekjaar["verschil"] = str(verschil * 100)
            if abs(verschil) > MARGE:
                boekjaar["reden"] = "Het gewogen verwaterde aantal wijkt te sterk af van het aantal uit winst en winst per aandeel."
            elif not (uit_winst["laag"] and uit_winst["hoog"]) or any(
                    abs(_verschil(jaarcijfer["waarde"], uit_winst[k])) > MARGE for k in ("laag", "hoog")):
                boekjaar["reden"] = "De winst per aandeel is te grof afgerond om het aantal te controleren."
    if aantal["waarde"] is not None and maat is not None:
        verschil = _verschil(aantal["waarde"], maat["waarde"])
        nu["verschil"] = str(verschil * 100)
        if abs(verschil) > MARGE:
            nu["reden"] = f"Het aantal wijkt te sterk af van het gewogen verwaterde aantal {over}."
    elif maat is None:
        nu["reden"] = f"Er is geen gewogen verwaterd aantal {over} uit de verslagen om het aantal te controleren."
    if "reden" in aantal:
        nu["reden"] = aantal["reden"]
    return {**aantal, "nagerekend": {"boekjaar": boekjaar, "nu": nu}}


def _soortreden(aantal):
    """Waarom niet vaststaat dat het aantal alle gewone aandelen telt, of None."""
    soort = aantal.get("enige_soort")
    if "soorten" in aantal or aantal.get("bron") == "AFM" and "reden" in aantal:
        return aantal.get("reden")
    if not soort or soort["stand"] == "bewezen":
        return None
    if "nagerekend" not in aantal:
        begin = "Er is meer dan één soort aandelen." if soort["stand"] == "meer" else "Niet bewezen dat er één soort aandelen uitstaat."
        return f"{begin} {soort['reden']}"
    boekjaar, nu = aantal["nagerekend"]["boekjaar"], aantal["nagerekend"]["nu"]
    redenen = [f"{wat}: {c['reden']}" for wat, c in ((f"Over boekjaar {boekjaar['jaar']}", boekjaar), (nu["naam"], nu)) if "reden" in c]
    return " ".join(["Niet na te rekenen dat het aantal alle gewone aandelen telt.", *redenen]) if redenen else None


def _beurswaarde(koers, eenheid, aantal, splitsingen):
    """Koers keer aantal, of de reden waarom niet. Is niet bewezen dat het aantal volledig is, dan gaat een bekende
    splitsing na zijn peildatum voor: het staat dan hoe dan ook op een andere aandelenbasis dan de koers. Staan er zeker meer
    soorten uit, dan is het aantal niet bruikbaar en blijft dat de reden."""
    soortreden = _soortreden(aantal)
    if reden := koers.get("reden") or _eenheid(eenheid):
        return {"reden": reden}
    if "reden" in aantal:
        return {"reden": soortreden or aantal["reden"]}
    if eenheid["soort"] != "gewoon":
        return {"reden": soortreden or "Het aantal aandelen betreft gewone aandelen, niet de soort van deze notering."}
    vanaf, feit = aantal["peildatum"], aantal.get("feit") or next((p["feit"] for p in aantal.get("posten", ())), None)
    # Een melding bij de AFM geldt op haar eigen dag.
    bekend = feit["bekend_op"][:10] if feit else vanaf
    if soortreden:
        onbewezen = aantal["enige_soort"]["stand"] == "open"
        return {"reden": onbewezen and _gesplitst(splitsingen, vanaf, max(koers["datum"], bekend), True) or soortreden}
    periode, reden = _basis(splitsingen, vanaf, bekend, "de peildatum van het aantal", koers["datum"], na=True)
    if reden:
        return {"reden": reden}
    return {"waarde": str(Decimal(koers["waarde"]) * Decimal(aantal["waarde"])), "valuta": koers["valuta"],
            "controle": periode}
