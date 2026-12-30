"""De rentelast van één boekjaar uit één publicatie: de beste opgave die het verslag bewijst.

De volgorde is de gemelde brutorente, de totale financieringslasten en de betaalde rente. Plaats en teken volgen uit de
rekenrelaties van het verslag, niet uit het teken of de naam van het feit.
"""

from decimal import Decimal

from ..lezers.xbrl import IFRS, US_GAAP, voorvoegsel
from ..xbrl import zonder_pakket

BRUTO, FINANCIERINGSLASTEN, BETAALD = "bruto", "financieringslasten", "betaald"
RANG = BRUTO, FINANCIERINGSLASTEN, BETAALD
NEGATIEF = "De betaalde rente is in minstens één jaar negatief. Er is dus ontvangen rente af. Het is geen brutobedrag."
_GEEN = "Het verslag meldt geen brutorente en geen totale financieringslasten in een standaardbegrip."
_SALDO = "Het verslag meldt alleen een saldo van rentelasten en rentebaten."
_ZONDER_LEASE = ("Het verslag meldt geen brutorente en geen totale financieringslasten. De betaalde rente telt niet, omdat het "
                 "verslag niet bewijst welke eigen post de betaalde leaserente is.")
_ONBEWEZEN = ("In hetzelfde saldo staat ook een eigen last van het bedrijf. Het verslag bewijst niet of die rente is. De rente is "
              "daarom minstens dit bedrag.")


def _in_winststaat(tabel, feiten, staten):
    """(post, ouder) onder de winst voor belasting of de nettowinst, buiten het bedrijfsresultaat."""
    rollen = [cal for _, (_, cal) in sorted(staten.items())]
    uit, gezien = [], set()

    def loop(post, eigen):
        if post in gezien or post in tabel["bedrijfsresultaat"]:
            return
        gezien.add(post)
        # De toelichting kan een regel van de winststaat verder uitsplitsen.
        for cal in ([eigen] if post in eigen else [c for c in rollen if post in c]):
            for kind, gewicht in cal[post].items():
                uit.append((kind, post, gewicht))
                if kind not in tabel["rentelasten"]:
                    loop(kind, cal)

    for cal in rollen:
        for winst in tabel["winst"]:
            if winst in cal:
                loop(winst, cal)
    return uit


def _bedrag(feiten, post):
    return feiten.get(post, (None, None))[0]


def _eigen(post):
    return voorvoegsel(post) not in (IFRS, US_GAAP)


def _bruto(tabel, feiten, staten):
    """De brutorente onder de winst, met de leaserente uit hetzelfde saldo, of None."""
    regels = _in_winststaat(tabel, feiten, staten)
    bruto = {post: ouder for post, ouder, _ in regels if post in tabel["rentelasten"] and _bedrag(feiten, post) is not None}
    if not bruto:
        return None
    # Een last werkt in de som dezelfde kant op als de brutorente, wat ook het teken is waarmee het verslag haar meldt.
    kant = {ouder: _bedrag(feiten, post) * gewicht > 0 for post, ouder, gewicht in regels if post in bruto and _bedrag(feiten, post)}
    posten, onbewezen = dict.fromkeys(bruto), {}
    for post, ouder, gewicht in regels:
        bedrag = _bedrag(feiten, post)
        if post in bruto or ouder not in kant or not bedrag or (bedrag * gewicht > 0) != kant[ouder]:
            continue
        if post in tabel["leaserente"]:
            posten[post] = None
        elif _eigen(post) and ouder in tabel.get("rentesaldo", ()):
            onbewezen[post] = None
    uit = {"soort": BRUTO, "posten": [(p, abs(_bedrag(feiten, p))) for p in posten], "uitleg": None}
    return {**uit, "uitleg": _ONBEWEZEN, "onbewezen": [(p, abs(_bedrag(feiten, p))) for p in onbewezen]} if onbewezen else uit


def _totaal(tabel, feiten):
    """De totale financieringslasten, of None."""
    totaal = next(((t, abs(w)) for t in tabel["financieringslasten"] if (w := _bedrag(feiten, t)) is not None), None)
    return totaal and {"soort": FINANCIERINGSLASTEN, "posten": [totaal], "uitleg": None}


def rentesoorten(tabel, feiten, staten):
    """De rentelasten die een plaats in de winststaat kunnen hebben, in de volgorde van `rentelast`. Betaalde rente hoort daar niet bij."""
    return [soort for soort in (_bruto(tabel, feiten, staten), _totaal(tabel, feiten)) if soort]


def rentelast(tabel, feiten, staten, ankers, leaserente=None, saldo=False):
    """{soort, posten: [(begrip, bedrag)], uitleg} of {reden}, met `onbewezen` als een last ernaast ook rente kan zijn: de rente
    is dan minstens dit bedrag. `leaserente`: de bewezen post voor betaalde leaserente. `saldo`: de betaalde rente van deze
    onderneming is een saldo (`betaalt_saldo`)."""
    if pakketreden := zonder_pakket(staten):
        # Zonder rentefeiten kan ook de winststaat geen brutorente tonen; dan volstaat het gemelde totaal.
        elders = any(_bedrag(feiten, t) is not None for t in tabel["rentelasten"])
        return not elders and _totaal(tabel, feiten) or {"reden": pakketreden + ".", "zonder_pakket": pakketreden}
    if bruto := _bruto(tabel, feiten, staten):
        return bruto
    elders = {t: abs(w) for t in tabel["rentelasten"] if (w := _bedrag(feiten, t)) is not None}
    if len(set(elders.values())) == 1:
        post, bedrag = next(iter(elders.items()))
        return {"soort": BRUTO, "posten": [(post, bedrag)], "uitleg": (
            "De winststaat heeft geen eigen regel voor de brutorente. Het bedrag staat elders in het verslag.")}
    if elders:
        return {"reden": "Het verslag meldt meer rentebedragen. De winststaat laat niet zien welk bedrag de groepsrente is."}
    if totaal := _totaal(tabel, feiten):
        return totaal
    if betaald := _betaald(tabel, feiten, ankers, leaserente, saldo):
        return betaald
    if meldt_saldo(tabel, feiten, staten):
        return {"reden": _SALDO}
    return {"reden": _GEEN}


def meldt_saldo(tabel, feiten, staten):
    """Of de winststaat een saldo van rentelasten en rentebaten meldt."""
    return any(post in tabel.get("rentesaldo", ()) and _bedrag(feiten, post) is not None for post, _, _ in _in_winststaat(tabel, feiten, staten))


def _betaalposten(tabel, feiten, ankers):
    """(standaardposten, eigen smallere posten) waarin het verslag betaalde rente meldt."""
    breed = tabel.get("betaalde_rente", ())
    return ({t for t in breed if _bedrag(feiten, t) is not None},
            {smal for ouder, smal in ankers if ouder in breed and _bedrag(feiten, smal) is not None})


def betaalt_saldo(tabel, verslagen, leaserente):
    """Of betaalde rente ergens negatief is, in elk jaar van elk verslag en los van welke rente AIMM daar gebruikt.
    Eén negatief bedrag bewijst dat er ontvangen rente af is; de post is dan in geen enkel jaar bruto."""
    return any(_bedrag(feiten, post) < 0 for v in verslagen for (start, *_), feiten in v.perioden.items() if start
               for post in set().union(*_betaalposten(tabel, feiten, v.ankers), {leaserente.get(v.pub.referentie)})
               if _bedrag(feiten, post) is not None)


def _betaald(tabel, feiten, ankers, leaserente, saldo):
    gemeld, smaller = _betaalposten(tabel, feiten, ankers)
    lease = _bedrag(feiten, leaserente)
    if not gemeld and not smaller:
        return None
    if saldo:
        return {"reden": NEGATIEF}
    if len(gemeld) != 1 or lease is None:
        return {"reden": _ZONDER_LEASE}
    rente = next(iter(gemeld))
    return {"soort": BETAALD, "posten": [(rente, _bedrag(feiten, rente)), (leaserente, lease)], "uitleg": (
        "Het verslag meldt geen brutorente. Dit is de betaalde rente, met de betaalde leaserente uit haar eigen post.")}


def betaalde_leaserente(tabel, verslag):
    """De post voor betaalde leaserente in dit verslag: verankerd aan de leasebetaling, in dezelfde som als de betaalde rente en
    de aflossing op leases."""
    aflossing = tabel["leaseaflossing"]
    naast = {t for _, cal in verslag.staten.values() for delen in cal.values()
             if aflossing in delen and delen.keys() & set(tabel["betaalde_rente"]) for t, w in delen.items() if w == delen[aflossing]}
    posten = {smal for breed, smal in verslag.ankers if smal in naast and breed == tabel["betaalde_leaserente_onder"]}
    return next(iter(posten)) if len(posten) == 1 else None


def som(posten):
    return sum((bedrag for _, bedrag in posten), Decimal(0))
