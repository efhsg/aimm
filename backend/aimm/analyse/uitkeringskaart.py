"""De kaart Uitkering en kas in de vorm van `cijfer.py`: per boekjaar en over de periode elk bedrag met zijn naam, grens, reden, status,
berekening en voorbehoud. Prijsmaatstaven leest dezelfde cijfers van het laatste jaar.

Rekent niets uit: de bedragen, en welke daarvan meetellen, komen uit `uitkering.py`.
"""

from decimal import Decimal

from .cijfer import cijfer, reeks
from .herkomst import bron, formule, saldo
from .kasvoorbehoud import kasbedrag, vastgesteld, voorbehouden
from .nietzinvol import woorden
from .notatie import getal, groot, klein, miljoen, opsomming, per_tekst, zonder_punt
from .vaststelling import BEREKEND, UIT_POSTEN, uit_posten

_DELEN = {"dividend": "aan aandeelhouders van de moedermaatschappij", "inkoop": "vóór verrekening van uitgifte"}
_NAMEN = {"dividend": ("Dividend", "Betaald dividend"), "inkoop": ("Inkoop", "Betaalde inkoop van eigen aandelen"), "som": ("Uitgekeerd", None),
          "kas": ("Kas", "Kas na leases en rente"), "verschil": ("Verschil", "Kas min uitkering"), "van_de_kas": ("Uitgekeerd deel van de kas", None)}
_FORMULES = {"som": "dividend + inkoop", "verschil": "Kas na leases en rente min dividend en inkoop"}
# De naam van het deel over de periode waar de kaart er niet omheen staat.
_OVER_PERIODE = "Dividend en inkoop als deel van de kas na leases en rente"
_GROEP = "Kas van de hele groep; dividend aan minderheidsaandeelhouders is er niet van afgetrokken"
_AANNAME = "dividend: AIMM neemt aan dat de dividendschuld aan het begin van het jaar geheel van de eigen aandeelhouders was"
_ZIE_BOVEN = "Open: zie de bedragen hierboven."


def uitkeringskaart(uitkomst):
    """`reeksen`: wat voor een bedrag in elk jaar en over de periode geldt. `jaren` en `periode`: de cijfers. `groter`: de jaren waarin
    vaststaat dat de uitkering groter was dan de kas. `zinnen`: wat de bedragen begrenst, zoals de kaart het onder haar grafiek zegt."""
    if "reden" in uitkomst:
        return {**uitkomst, "periode": {"van_de_kas": cijfer(voluit=_OVER_PERIODE, periode={"jaren": []}, reden=uitkomst["reden"])}}
    bekend = any("waarde" in j["verschil"] for j in uitkomst["jaren"])
    open_ = None if bekend else "Voor geen enkel jaar staat het verschil of een grens daarvan vast."
    jaren, periode = [_jaar(j) for j in uitkomst["jaren"]], _periode(uitkomst["periode"], uitkomst["jaren"], bekend)
    return {"reeksen": {veld: reeks(begrip=kort, voluit=voluit or kort, formule=_FORMULES.get(veld), reden=open_ if veld == "verschil" else None,
                                    voorbehoud=[_GROEP] if veld == "kas" else None) for veld, (kort, voluit) in _NAMEN.items()},
            "jaren": jaren, "periode": periode, "zinnen": _zinnen(jaren, periode, bekend),
            "rendement": uitkomst["rendement"], "groter": uitkomst["groter"]}


# ---------------------------------------------------------------- de zinnen bij de bedragen


def _naam(veld):
    return klein(_NAMEN[veld][0])


def _open(deel):
    return deel.get("waarde") is None


def _in_zin(tekst):
    return klein(zonder_punt(tekst))


def _grens(deel):
    return f"{deel['grens']} " if deel.get("grens") else ""


def _circa(deel):
    return "≈ " if deel.get("geschat") else ""


def uitgekeerd(j):
    """Dividend en inkoop met hun grens, of dat zij open zijn; de eenheid staat één keer als beide bekend zijn."""
    beide = not any(_open(j[s]) for s in _DELEN)
    return opsomming(f"{_naam(s)} open" if _open(j[s]) else f"{_naam(s)} {_grens(j[s])}{miljoen(j[s]['waarde'])}" +
                     ("" if beide and s == "dividend" else f" miljoen {j[s]['eenheid']}") for s in _DELEN)


def deelredenen(j):
    """Waarom dividend of inkoop open of begrensd is; geldt voor beide dezelfde reden, dan één keer."""
    def regel(naam, deel):
        return f"{naam} {deel.get('grens') or 'open'}: {_in_zin(deel['reden'])}" if deel.get("reden") else None
    dividend, inkoop = j["dividend"], j["inkoop"]
    if _open(dividend) and _open(inkoop) and dividend.get("reden") == inkoop.get("reden"):
        return [regel(opsomming(map(_naam, _DELEN)), dividend)]
    return [regel(_naam(s), j[s]) for s in _DELEN]


def tegenover_kas(j):
    """Het deel van de kas dat is uitgekeerd en wat dat begrenst: (vergelijking, regels). Staat het deel open, dan is er geen vergelijking."""
    deel, kas, kasnaam = j["van_de_kas"], j["kas"], klein(_NAMEN["kas"][1])
    if not _open(deel):
        tekst = f"{_grens(deel)}{_circa(deel)}{getal(deel['waarde'], 0)}% van de {kasnaam}"
    elif deel.get("woorden"):
        tekst = f"deel van de {kasnaam} {deel['woorden']}: {_in_zin(deel.get('reden') or '')}"
    else:
        # Is alleen een deel van de uitkering open, dan staat die reden er al.
        toon = deel.get("reden") and (_open(kas) or not _open(j["som"]))
        return None, [f"verhouding tot de {_naam('kas')} open: {_in_zin(deel['reden'])}"] if toon else []
    return tekst, [f"≈ van de {_naam('kas')}: {kas['geschat']}" if kas.get("geschat") else None, kas.get("opbouw"), *(kas.get("voorbehoud") or ()),
                   klein(kas["reden"]) if kas.get("reden") else None, klein(_GROEP)]


def _zinnen(jaren, periode, bekend):
    """`redenen`: waarom een bedrag openblijft. `bij_bedragen`: wat op het scherm al bij het bedrag zelf staat, voor de tekst zonder tabel.
    `slot`: wat voor de hele kaart geldt. `open_jaren`: de bedragen per jaar als geen enkel verschil vaststaat."""
    kas = periode.get("kas") or next((j["kas"] for j in reversed(jaren) if not _open(j["verschil"])), {})
    bij_kas = [z for z in (f"≈: de {_naam('kas')} is {kas['geschat']}" if kas.get("geschat") else None, kas.get("opbouw"), *(kas.get("voorbehoud") or ())) if z]
    uitgelegd = " ".join(z["tekst"] for z in periode["toelichting"])

    def reden(veld, deel, stand):
        return f"{_naam(veld)} {stand}: {_in_zin(deel['reden'])}"

    def redenen(j):
        k, verschil = j["kas"], j["verschil"]
        return [reden("kas", k, "open") if _open(k) and k.get("reden") else None, *deelredenen(j),
                # De kas en de uitkering zijn er wel, maar hun grenzen werken elkaar tegen.
                reden("verschil", verschil, "open") if _open(verschil) and not _open(k) and not _open(j["som"]) and verschil.get("reden") else None,
                *dict.fromkeys(z for s in (*_DELEN, "verschil") for z in j[s].get("voorbehoud") or ())]

    def bij_bedragen(j):
        k, verschil, deel = j["kas"], j["verschil"], j["van_de_kas"]
        return [reden("kas", k, k.get("grens")) if not _open(k) and k.get("reden") and _in_zin(k["reden"]) not in uitgelegd else None,
                *(f"{_naam('kas')}: {z}" for z in k.get("voorbehoud") or () if z not in bij_kas),
                reden("verschil", verschil, verschil.get("grens")) if not _open(verschil) and verschil.get("reden") else None,
                reden("van_de_kas", deel, deel.get("woorden") or "open") if _open(deel) and not _open(k) and not _open(j["som"]) and deel.get("reden") else None]

    def per_jaar(regels):
        return per_tekst((j["jaar"], zin) for j in jaren for zin in regels(j) if zin)

    def kastekst(k):
        return f"{_naam('kas')} open" if _open(k) else f"{_naam('kas')} {_grens(k)}{_circa(k)}{miljoen(k['waarde'])} miljoen {k['eenheid']}"

    return {"redenen": per_jaar(redenen), "bij_bedragen": per_jaar(bij_bedragen),
            "slot": ". ".join([*map(groot, bij_kas), _GROEP, "AIMM meldt het verschil, niet waar het vandaan kwam"]) + ".",
            **({} if bekend else {"open_jaren": [[j["jaar"], f"{kastekst(j['kas'])} · {uitgekeerd(j)}"] for j in jaren]})}


def _uitkomst(deel, eenheid, geschat=None, **bij):
    """Wat elk uitgerekend bedrag deelt."""
    vast = {"waarde": deel["waarde"], "status": BEREKEND, "geschat": geschat} if "waarde" in deel else {}
    return cijfer(eenheid=eenheid, **vast, **{"grens": deel.get("grens"), "reden": deel.get("reden"), **bij})


def _betaald(soort, deel, **deelt):
    status = uit_posten(len(deel.get("feiten") or ()))
    herkomst = {**{k: deel[k] for k in ("feiten", "bevestiging", "mogelijk", "uitleg") if deel.get(k)},
                **({"bronnen": [bron("jaarverslag", f"Volgens {deel['verslag']}.")]} if deel.get("verslag") else {})}
    return cijfer(**deelt, basis=_DELEN[soort], waarde=deel.get("waarde"), grens=deel.get("grens"), reden=deel.get("grens_reden") or deel.get("reden"),
                  status=status if "waarde" in deel else None, opbouw=status if status == UIT_POSTEN else None, herkomst=herkomst or None,
                  voorbehoud=deel.get("voorbehoud"), kort=[_AANNAME] if "aanname" in deel else None)


def _kas(kas, periode, aantal=1):
    maat = kas.get("kasmaat") or {}
    zinnen = voorbehouden(maat, kas.get("valuta"), aantal)
    return _uitkomst(kas, kas.get("valuta"), periode=periode, **vastgesteld(maat), reden=kas.get("grens_reden") or kas.get("reden"), voorbehoud=zinnen or None)


def _van_de_kas(deel, kas, **bij):
    """Het deel van de kas; `kas` is het cijfer waardoor het gedeeld is en zegt of het een schatting is."""
    return _uitkomst(deel, "%", geschat=kas.get("geschat"), woorden=woorden(deel),
                     herkomst=formule("uitgekeerd ÷ kas na leases en rente × 100%", ("uitgekeerd", ["som"]), ("kas na leases en rente", ["kas"])), **bij)


def _tekort(verschil, dividend, valuta, geschat):
    """Wat de aanname over de beginschuld betekent voor de hoogte van het tekort en of het ook zonder haar vaststaat."""
    if "zonder_aanname" not in verschil:
        return None
    circa, rest = _circa({"geschat": geschat}), Decimal(verschil["zonder_aanname"])
    minstens = "minstens " if verschil.get("grens") else ""
    return [f"Het tekort van {minstens}{circa}{miljoen(-Decimal(verschil['waarde']))} miljoen {valuta} gaat ervan uit dat de dividendschuld aan het begin van "
            f"het jaar, {miljoen(dividend['aanname']['beginschuld'])} miljoen {valuta}, volledig aan de eigen aandeelhouders toekwam. Klopt dat niet, dan kan het tekort "
            + (f"alleen kleiner worden: ook dan blijft minstens {circa}{miljoen(-rest)} miljoen {valuta} over." if rest < 0 else "wegvallen.")]


def _jaar(j):
    periode, valuta = {"jaar": j["jaar"], **({"eind": j["eind"]} if "eind" in j else {})}, j.get("valuta")
    kas, som, verschil = _kas(j["kas"], periode), j["som"], j["verschil"]
    # Telt de som niet, dan noemt de invoer dividend en inkoop allebei. Bij een uitkomst heeft het bedrag dat er niet van afgaat teken 0.
    invoer = [("som", ["som"], -1)] if "som" in j["telt"] else [(s, [s], -1 if s in j["telt"] or "reden" in verschil else 0) for s in _DELEN]
    # Ontbreekt een bedrag, dan staat de reden daar.
    volgt = "reden" in j["kas"] or "reden" in som
    reden = ({"reden": _ZIE_BOVEN} if volgt else {"reden": verschil["reden"], "stap": _ZIE_BOVEN} if "reden" in verschil else
             {"reden": "Bovengrens van de kas min alleen het deel van de uitkering dat vaststaat."} if "grens" in j["kas"] and som.get("grens") == "hoogstens" else {})
    return {"jaar": j["jaar"], **{soort: _betaald(soort, j[soort], periode=periode, eenheid=valuta) for soort in _DELEN},
            "som": _uitkomst(som, valuta, periode=periode, reden="Geen bruikbare som: zie dividend en inkoop." if "reden" in som else None,
                             herkomst=formule(_FORMULES["som"], *((soort, [soort]) for soort in _DELEN))),
            "kas": kas,
            "verschil": _uitkomst(verschil, valuta, geschat=kas.get("geschat"), periode=periode, reden=reden.get("reden"), betekenis=verschil.get("bewijst"),
                                  voorbehoud=_tekort(verschil, j["dividend"], valuta, kas.get("geschat")),
                                  herkomst={**saldo(_FORMULES["verschil"], ("kas", ["kas"], 1), *invoer), **({"stappen": [reden["stap"]]} if "stap" in reden else {})}),
            "van_de_kas": _van_de_kas(j["van_de_kas"], kas, periode=periode)}


def _apart(j):
    kas, som = j["kas"], j["som"]
    reden = f": {klein(zonder_punt(kas['grens_reden']))}" if "grens_reden" in kas else ""
    return {"kop": f"{j['jaar']} staat apart", "tekst": f"kas {kasbedrag(kas)} en {' '.join(filter(None, (som.get('grens'), miljoen(som['waarde']))))} uitgekeerd{reden}. De som telt dit jaar niet mee."}


def _buiten(uitgesloten):
    return [{"kop": welke, "tekst": f"telt niet mee in de som: {klein(reden)}"} for welke, reden in per_tekst(uitgesloten)]


def _periode(p, jaren, bekend):
    """De uitkering tegenover de kas over de jaren die meetellen. `toelichting` zegt welke jaren niet en geldt voor elk van de drie cijfers.
    Staat de reden op de kaart al bij het jaar zelf, dan noemen de `redenen` haar voor wie alleen het cijfer leest."""
    per_jaar = {j["jaar"]: j for j in jaren}
    apart = [_apart(per_jaar[jaar]) for jaar in p["apart"]]
    bij_jaar = {jaar: reden for jaar, reden in p["uitgesloten"].items() if reden in (per_jaar[int(jaar)][k].get("reden") for k in ("kas", "som"))}
    buiten = _buiten((j, r) for j, r in p["uitgesloten"].items() if j not in bij_jaar)
    stil = [{"kop": welke, "tekst": f"{'tellen' if len(bij_jaar) > 1 else 'telt'} niet mee in de som.", "redenen": _buiten(bij_jaar.items())}
            for welke, _ in per_tekst((j, "") for j in bij_jaar)] if bekend and p["jaren"] else []
    periode, uit = {"jaren": p["jaren"]}, {"toelichting": [*apart, *stil, *buiten]}
    if "kas" not in p:
        return {**uit, "van_de_kas": cijfer(voluit=_OVER_PERIODE, periode=periode, reden=p["reden"])}
    kas = _kas(p["kas"], periode, len(p["jaren"]))
    return {**uit, "som": _uitkomst(p["som"], p["kas"]["valuta"], periode=periode), "kas": kas,
            "van_de_kas": _van_de_kas(p, kas, voluit=_OVER_PERIODE, periode=periode)}
