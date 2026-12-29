"""Hoe een getoond bedrag is vastgesteld: de enige plek die de status kiest, in de woorden die het scherm afdrukt.

`status` staat bij het bedrag zelf en betekent overal hetzelfde; draagt een deel meer bedragen, dan staat zij er per bedrag in.
`opbouw` zegt hoe AIMM het bedrag samenstelde en ontbreekt als het verslag het zelf meldt. `geschat` staat er alleen bij een schatting.
Wat open is, krijgt geen status. Leest de vastgelegde keuze van Normalisatie en rekent niets uit.
"""

GERAPPORTEERD, BEREKEND, GESCHAT = "gerapporteerd", "berekend", "geschat"
AFGELEID, VOLGENS_AIMM = "afgeleid", "afgeleid volgens AIMM"
UIT_POSTEN, UIT_TABEL = "afgeleid uit meerdere posten", "afgeleid uit tabel"
OPGETELD, OPTELSOM = "opgeteld uit gerapporteerde posten", "een optelsom van gerapporteerde posten"
REST = "berekende rest"
OMGEREKEND = "omgerekend voor een splitsing"
GRENS, BENADERING = "grens", "benadering"
# De status van het bedrijfsresultaat bij Normalisatie; zonder vaststelling blijft er alleen een reden.
_RESULTAAT = {"gerapporteerd": {"status": GERAPPORTEERD}, "afgeleid": {"status": VOLGENS_AIMM, "opbouw": VOLGENS_AIMM}}
# Bewerkingen van een balanspost die alleen het teken raken: het bedrag blijft wat het verslag meldt.
_ALLEEN_TEKEN = (None, "teken", "erbij", "eraf")
# Bewerkingen waarbij AIMM het bedrag van een balanspost zelf uitrekende.
_UITGEREKEND = ("som", "rest", "onderdelen")


def termen(herkomst):
    """De posten die in het bedrag tellen. Teken 0 verklaart een nul. Zonder enig teken bevestigen de feiten elkaar en telt het eerste."""
    feiten = (herkomst or {}).get("feiten") or ()
    return [f for f in feiten if f.get("teken")] or ([] if all(f.get("teken") is not None for f in feiten) else list(feiten[:1]))


def uit_posten(aantal):
    """De status van een bedrag uit zoveel meetellende posten."""
    return UIT_POSTEN if aantal > 1 else GERAPPORTEERD


def uit_herkomst(blok):
    """De status van het bedrag met deze herkomst, voor elke uitkomst die het toont. Wat Normalisatie al vastlegde, blijft staan."""
    telt, blok = termen(blok), blok or {}
    return blok.get("status") or (BEREKEND if blok.get("formule") else None if not telt
                                  else UIT_TABEL if any(f.get("tabel") for f in telt) else uit_posten(len(telt)))


def rest(*invoer):
    """De status van wat overblijft tussen bedragen met deze statussen."""
    return REST + (", rust op een afgeleid bedrag" if any(map(is_afgeleid, invoer)) else "")


def is_afgeleid(status):
    """Of AIMM een jaarbedrag met deze status zelf uit de posten van het verslag afleidde."""
    return status in (UIT_POSTEN, VOLGENS_AIMM)


def onderbouwd(rij):
    """De jaarrij met de status van het bedrijfsresultaat in woorden, ook in elke afzonderlijke opgave."""
    uit = dict(rij)
    if "onderbouwing" in rij:
        uit["onderbouwing"] = {veld: {**{k: v for k, v in keuze.items() if k != "status"}, **_RESULTAAT.get(keuze.get("status"), {})}
                               for veld, keuze in rij["onderbouwing"].items()}
    if "opgaven" in rij:
        uit["opgaven"] = [onderbouwd(opgave) for opgave in rij["opgaven"]]
    return uit


def bij_verdienkracht(uitkomst):
    """De uitkomst van Verdienkracht met de status bij elk getoond bedrag waarvoor het model er zelf nog geen gaf."""
    return _bij_bronposten(_vul(uitkomst, _VERDIENKRACHT))


def bij_prijs(uitkomst):
    """De uitkomst van Prijs met de status bij elk getoond bedrag."""
    return _vul(uitkomst, _PRIJS)


# ---------------------------------------------------------------- de herkomst van een bedrag


def _bij_bronposten(deel):
    """Vul elk herkomstblok en elke uitgerekende balanspost aan, waar zij ook staan."""
    if isinstance(deel, list):
        return [_bij_bronposten(d) for d in deel]
    if not isinstance(deel, dict):
        return deel
    return {**{k: _blokken(v) if k == "herkomst" else _bij_bronposten(v) for k, v in deel.items()},
            **({"status": BEREKEND} if deel.get("bewerking") in _UITGEREKEND else {})}


def _blokken(herkomst):
    if not isinstance(herkomst, dict):
        return herkomst
    if "feiten" in herkomst or "formule" in herkomst or isinstance(herkomst.get("reden"), str):
        return {**herkomst, **_herkomst(herkomst)}
    return {naam: _blokken(blok) for naam, blok in herkomst.items()}


def _herkomst(blok):
    """`merk`: kort dat AIMM het bedrag samenstelde. `rechtstreeks`: het bedrag staat zo in het verslag. `uit_posten`: het
    woord voor de zin die de posten noemt. Dat woord en de `opbouw` volgen alleen uit de meetellende posten; een reden begrenst de
    uitkomst en zegt daar niets over."""
    telt = termen(blok)
    status = uit_herkomst(blok) or ("open" if not telt and blok.get("reden") is not None else None)
    samengesteld = len(telt) > 1
    return {**({"status": status} if status else {}), **({"rechtstreeks": True} if status == GERAPPORTEERD else {}),
            **({"opbouw": UIT_POSTEN, "uit_posten": BEREKEND} if samengesteld else {}),
            **({"merk": AFGELEID} if samengesteld or blok.get("formule") else {})}


# ---------------------------------------------------------------- de regel per getoond bedrag


def _vast(status, *velden, **bij):
    """Deze status zodra een van de velden een bedrag draagt."""
    return lambda deel: {"status": status, **bij} if any(deel.get(v) is not None for v in velden or ("waarde",)) else {}


def _schatting(deel):
    return {"geschat": True} if deel.get("waarde") is not None else {}


def rust_op_schatting(kas):
    """Of deze kas zelf een schatting is, en daarmee elke uitkomst die erop rust."""
    return GESCHAT in ((kas or {}).get("kasmaat") or {}).get("markeringen", ())


def _op_schatting(deel, geschat, veld="waarde"):
    return {**deel, "geschat": True} if geschat and deel.get(veld) is not None else deel


def _uit_feiten(deel):
    """Een bedrag met de feiten die erin tellen. De opbouw staat er ook bij als het bedrag zelf openblijft."""
    status = uit_posten(len(deel.get("feiten") or ()))
    return {**({"status": status} if deel.get("waarde") is not None else {}), **({"opbouw": status} if status == UIT_POSTEN else {})}


def _winst_gewoon(deel):
    """De winst voor gewone aandeelhouders. Hoe zeker zij is, staat in `zekerheid` en is geen status."""
    zekerheid = deel.get("status")
    return {"status": None, **_uit_feiten(deel), **({"zekerheid": zekerheid} if zekerheid else {}), **({"geschat": True} if zekerheid == "onzeker" else {})}


def _uit_balansposten(posten):
    return uit_posten(2 if any(p.get("bewerking") not in _ALLEEN_TEKEN for p in posten or ()) else len(posten or ()))


def _kas(deel):
    return {"status": _uit_balansposten(deel.get("posten"))} if deel.get("waarde") is not None else {}


def _rente(deel):
    if deel.get("waarde") is None:
        return {}
    if deel.get("onbewezen"):
        return {"status": GRENS}
    return ({"status": _uit_balansposten(deel.get("posten"))} if deel["soort"] == "bruto"
            else {"status": BENADERING, "geschat": True} if deel["soort"] == "betaald" else {"status": GRENS})


def _verplichting(deel):
    if "reden" in deel:
        return {}
    laag = deel.get("laag")
    return {"status": BEREKEND if laag is not None and laag == deel.get("hoog") else GRENS,
            **({"leases_in_leningen": VOLGENS_AIMM} if deel.get("leases_in_leningen") else {})}


def _dekking(deel):
    return {**_vast(BEREKEND, "waarde", "verlies")(deel), **({"geschat": True} if deel.get("grens") == "ongeveer" else {})}


def _onzeker(deel):
    """Een aantal aandelen of een verandering daarvan die op een aanname of een grove afronding rust. Een grens is geen schatting."""
    return {"geschat": True} if deel.get("waarde", deel.get("groei")) is not None and not deel.get("grens") and (
        deel.get("onzeker") or deel.get("ruim")) else {}


def _deel_per_aandeel(deel):
    return {**_vast("berekend uit de aantallen aandelen", "groei")(deel), **_onzeker(deel)}


def _groei(deel):
    """De verandering berekent AIMM. `merk`: het begin- of eindbedrag leidde AIMM zelf af."""
    return {**_vast(BEREKEND, "groei")(deel), **({"merk": AFGELEID} if deel.get("afgeleid") else {})}


def _brugregel(regel):
    return {"status": status} if (status := {"eigen": "eigen post", "afgeleid": VOLGENS_AIMM}.get(regel["soort"])) else {}


def _herinvestering(rij):
    """De afschrijvingen zijn een schatting van de vervanging, en het verschil rust daarop. De vervanging zelf staat bij de kas."""
    if not (deel := rij.get("herinvestering")):
        return {}
    bedragen = {"vervanging": rij.get("kas", {}).get("bedragen", {}).get("vervanging"), "verschil": deel.get("verschil")}
    bekend = [veld for veld, bedrag in bedragen.items() if bedrag is not None]
    return {"herinvestering": {**deel, "geschat": dict.fromkeys(bekend, GESCHAT)}} if bekend else {}


def _aantal(deel):
    """Een aantal zonder methode en zonder feit uit het verslag komt van EODHD en krijgt geen status. `uitleg` vult het merk of de status
    aan tot een zin bij de herkomst van een aantal uit een ESEF-jaarverslag."""
    if deel.get("methode") == "afgeleid":
        return {"status": UIT_POSTEN, "merk": AFGELEID, "uitleg": "uit deze posten van het jaarverslag, op het verslageinde:"}
    if deel.get("waarde") is None or not deel.get("feit"):
        return {}
    return {"status": GERAPPORTEERD, **({"uitleg": "in het jaarverslag, op het verslageinde. AIMM trekt er geen eigen aandelen van af."}
                                        if deel.get("methode") else {})}


def _aantallen(periode):
    """Hoe de aantallen aandelen van deze periode zijn vastgesteld, voluit in `status` en in één woord in `kort`. `geschat`: een aantal rust op
    een aanname. `afgerond`: de afronding in het verslag maakt een getal van deze periode een schatting."""
    vast = {"gemeld": {"status": "rechtstreeks gemeld", "kort": "gemeld"},
            "afgeleid": {"status": AFGELEID, "kort": AFGELEID, "merk": AFGELEID}}.get(periode.get("methode"))
    if not vast:
        return {}
    keten, rijen = periode["keten"], periode["jaren"]
    afgerond = any(keten[k].get("geschat") for k in ("winst", "per_aandeel")) or any(r[k].get("ruim") for r in rijen for k in ("aantal", "deel"))
    return {"aantal": {**vast, **({"geschat": True} if any(r["aantal"].get("onzeker") for r in rijen) else {}), **({"afgerond": True} if afgerond else {})}}


def _kasjaar(kas):
    """`bedragmarkeringen`: per getoond bedrag hoe het is vastgesteld. Wat na leases overblijft, volgt de markeringen van de kasmaat."""
    markeringen = {**kas.get("markeringen", {}), "vrij": (kas.get("kasmaat") or {}).get("markeringen")}
    return {"bedragmarkeringen": bekend} if (bekend := {veld: m for veld, m in markeringen.items() if m}) else {}


def _kas_per_winst(deel):
    """`bedragmarkeringen`: per totaal en per deel van de kasstroom hoe het is vastgesteld. De leases raken ook wat na leases overblijft."""
    markeringen = (deel.get("kasmaat") or {}).get("markeringen")
    return {**_vast(BEREKEND, "verhouding")(deel),
            **({"bedragmarkeringen": {"leases": markeringen, "vrij": markeringen}} if "totalen" in deel and markeringen else {})}


def _gemiddelde_vervanging(periode):
    """De gemiddelde vervanging komt uit de afschrijvingen, en het verschil rust daarop."""
    return {"geschat": {"vervanging": True, "verschil": True}} if periode.get("gemiddelden") else {}


def _kasrendement(deel):
    """Het rendement is een schatting als de beurswaarde (`beurs_geschat` noemt waarom) of de kas dat is."""
    beurs = "beurs_geschat" in deel
    uit = _op_schatting({**deel, **_vast(BEREKEND, "bedrag", "waarde")(deel)}, beurs or rust_op_schatting(deel))
    if gemiddeld := deel.get("gemiddeld"):
        uit["gemiddeld"] = _op_schatting({**gemiddeld, **_vast(BEREKEND, "bedrag")(gemiddeld)}, beurs or rust_op_schatting(gemiddeld))
    return uit


def _uitkering(deel):
    return {**_vast(BEREKEND, "waarde", "beurswaarde")(deel), **({"geschat": True} if deel.get("waarde") is not None and "beurs_geschat" in deel else {})}


def _uitkeringsjaar(jaar):
    """Het verschil met de kas en het deel ervan zijn een schatting als de kas dat is."""
    return {veld: _op_schatting(jaar[veld], rust_op_schatting(jaar.get("kas"))) for veld in ("verschil", "van_de_kas") if veld in jaar}


def beurs_geschat(aantal):
    """`beurs_geschat`: waarom de beurswaarde met dit aantal aandelen, en dus elk rendement erop, een schatting is."""
    return {} if "peildatum" in aantal else {"beurs_geschat": "het aantal aandelen heeft geen peildatum"}


def _beurswaarden(uitkomst):
    """De beurswaarde op de nieuwste koers volgt dezelfde regel als die op de rekendag van een rendement."""
    return {"beurswaarde": _op_schatting(uitkomst["beurswaarde"], beurs_geschat(uitkomst.get("aantal", {})))} if "beurswaarde" in uitkomst else {}


def _gemiddeld_aantal(deel):
    return {**({"merk": AFGELEID} if deel.get("methode") == "afgeleid" else {}),
            **_vast(GERAPPORTEERD if deel.get("methode") == "gemeld" else BEREKEND)(deel),
            **({"geschat": True} if deel.get("onzeker") or deel.get("ruim") else {})}


def _per_bedrag(**statussen):
    """Een deel met meer bedragen: de status per bedrag dat er is."""
    return lambda deel: {"status": bekend} if (bekend := {v: s for v, s in statussen.items() if deel.get(v) is not None}) else {}


def _winst_op_dag(deel):
    return _per_bedrag(waarde=BEREKEND if deel.get("berekend") else GERAPPORTEERD, in_koersvaluta=BEREKEND, koers_winst=BEREKEND)(deel)


def _eigen_vermogen(deel):
    return {"status": uit_posten(2 if deel.get("minderheid") else 1)}


def _boekwaarde(deel):
    delen = (deel.get("eigen_vermogen") or {}).get("minderheid") or deel.get("aftrek")
    return {**_vast(BEREKEND)(deel), **({"opbouw": UIT_POSTEN} if delen else {})}


def _eigen_groei(deel):
    delen = [deel[kant].get("status") for kant in ("begin", "eind")]
    return {**_vast(BEREKEND, "per_jaar")(deel), **({"opbouw": UIT_POSTEN} if UIT_POSTEN in delen else {})}


# Per plaats in de uitkomst de regel; `*` is elk jaar, elke periode of elke regel.
_VERDIENKRACHT = (
    ("jaren/*", _herinvestering),
    ("jaren/*/kas", _kasjaar),
    ("herinvestering", lambda _: {"basis": {"investeringen": GERAPPORTEERD, "vervanging": "geschat uit afschrijvingen"}}),
    ("herinvestering/perioden/*", _gemiddelde_vervanging),
    ("kerncijfers/perioden/*/kas_per_winst", _kas_per_winst),
    ("groei/perioden/*/reeksen/*/groei", _groei),
    ("kasbrug/perioden/*/regels/*", _brugregel),
    ("kasbrug/perioden/*/posten/*", _brugregel),
    ("kapitaalallocatie/boekjaren/*/moederwinst", _vast(GERAPPORTEERD)),
    ("kapitaalallocatie/boekjaren/*/teller", _winst_gewoon),
    ("kapitaalallocatie/boekjaren/*/inkoop", _uit_feiten),
    ("kapitaalallocatie/perioden/*", _aantallen),
    ("kapitaalallocatie/perioden/*/keten/winst", _vast(BEREKEND, "groei")),
    ("kapitaalallocatie/perioden/*/keten/deel", _deel_per_aandeel),
    ("kapitaalallocatie/perioden/*/keten/per_aandeel", _vast(BEREKEND, "groei")),
    ("kapitaalallocatie/perioden/*/jaren/*/aantal", _onzeker),
    ("kapitaalallocatie/perioden/*/jaren/*/deel", _deel_per_aandeel),
    ("kapitaalallocatie/perioden/*/jaren/*/maat", _vast(BEREKEND)),
    ("weerbaarheid/jaren/*/rente", _rente),
    ("weerbaarheid/jaren/*/kas", _kas),
    ("weerbaarheid/jaren/*/kort", _verplichting),
    ("weerbaarheid/jaren/*/totaal", _verplichting),
    ("weerbaarheid/jaren/*/dekking", _dekking),
    ("weerbaarheid/jaren/*/kasdekking", _vast(BEREKEND, "oordeel")),
)
_PRIJS = (
    ("winst/jaar", _vast(GERAPPORTEERD)),
    ("koers_winst", _vast(BEREKEND, "waarde", "winst")),
    ("aantal", _aantal),
    ("aantal/nagerekend/boekjaar", _gemiddeld_aantal),
    ("beurswaarde", _vast(BEREKEND)),
    ("", _beurswaarden),
    ("verloop/perioden/*", _vast(BEREKEND, "verandering")),
    ("verloop/perioden/*/dividend", _vast(BEREKEND, "verandering")),
    ("verloop/perioden/*/winst/begin", _winst_op_dag),
    ("verloop/perioden/*/winst/eind", _winst_op_dag),
    ("verloop/perioden/*/winst/winst", _vast(BEREKEND, "waarde", "woorden")),
    ("verloop/perioden/*/winst/winst_in_koersvaluta", _vast(BEREKEND)),
    ("verloop/perioden/*/winst/koers_winst", _vast(BEREKEND)),
    ("verloop/perioden/*/winst/factoren", _vast(BEREKEND, "koers")),
    ("verloop/winst/vakken/*", _vast(GERAPPORTEERD, "gemeld")),
    ("verloop/winst/strook/jaareinden/*", _vast(BEREKEND, "zelf", "ervoor")),
    ("twaalf_maanden", _schatting),
    ("twaalf_maanden/termen/*", _vast(GERAPPORTEERD)),
    ("twaalf_maanden/koers_winst", _schatting),
    ("gemiddelde_winst", _vast(BEREKEND)),
    ("gemiddelde_winst/jaren/*", _per_bedrag(gemeld=GERAPPORTEERD, waarde=BEREKEND)),
    ("gemiddelde_winst/jaren/*/winst", _winst_gewoon),
    ("gemiddelde_winst/aantal", _gemiddeld_aantal),
    ("gemiddelde_winst/verschil", _vast(BEREKEND)),
    ("gemiddelde_winst/koers_winst", _vast(BEREKEND)),
    ("historie/jaren/*", _vast(BEREKEND)),
    ("historie/jaren/*/voor", _vast(BEREKEND)),
    ("kasrendement", _kasrendement),
    ("uitkering/jaren/*/dividend", _uit_feiten),
    ("uitkering/jaren/*/inkoop", _uit_feiten),
    *((f"uitkering/jaren/*/{deel}", _vast(BEREKEND)) for deel in ("som", "kas", "verschil", "van_de_kas")),
    ("uitkering/jaren/*", _uitkeringsjaar),
    ("uitkering/periode", lambda deel: _op_schatting(deel, rust_op_schatting(deel.get("kas")))),
    ("uitkering/rendement", _uitkering),
    ("vereiste_groei/regels/*/cellen/*", _vast(BEREKEND)),
    ("vereiste_groei/zonder_groei", _vast(BEREKEND, geschat=True)),
    ("vereiste_groei/eigen/groepswinst", _eigen_groei),
    ("vereiste_groei/eigen/per_aandeel", _eigen_groei),
    ("boekwaarde", _boekwaarde),
    ("boekwaarde/eigen_vermogen", _eigen_vermogen),
    ("boekwaarde/immaterieel", _uit_feiten),
    ("boekwaarde/winst", _uit_feiten),
    *((maat, _vast(BEREKEND)) for maat in ("koers_boekwaarde", "zonder_immaterieel", "rendement", "op_de_koers")),
)


def _vul(uitkomst, regels):
    for plaats, regel in regels:
        uitkomst = _pas_toe(uitkomst, plaats.split("/") if plaats else [], regel)
    return uitkomst


def _pas_toe(deel, pad, regel):
    """Een kopie van `deel` met de regel toegepast op deze plaats; de invoer blijft ongewijzigd en wat ontbreekt, blijft ontbreken."""
    if not pad:
        return {k: v for k, v in {**deel, **regel(deel)}.items() if k != "status" or v is not None} if isinstance(deel, dict) else deel
    stap, *verder = pad
    if stap == "*":
        return ([_pas_toe(d, verder, regel) for d in deel] if isinstance(deel, list)
                else {k: _pas_toe(d, verder, regel) for k, d in deel.items()} if isinstance(deel, dict) else deel)
    return {**deel, stap: _pas_toe(deel[stap], verder, regel)} if isinstance(deel, dict) and stap in deel else deel
