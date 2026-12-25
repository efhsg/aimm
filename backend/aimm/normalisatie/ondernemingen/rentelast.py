"""De rentelast van één boekjaar uit één publicatie: de beste opgave die het verslag bewijst.

De volgorde is de gemelde brutorente, de totale financieringslasten en de betaalde rente. Plaats en teken volgen uit de
rekenrelaties van het verslag, niet uit het teken of de naam van het feit.
"""

from decimal import Decimal

from ..lezers.xbrl import IFRS, US_GAAP, voorvoegsel

BRUTO, FINANCIERINGSLASTEN, BETAALD = "bruto", "financieringslasten", "betaald"
RANG = BRUTO, FINANCIERINGSLASTEN, BETAALD
NEGATIEF = "De betaalde rente is in minstens één jaar negatief. Er is dus ontvangen rente af. Het is geen brutobedrag."
_GEEN = "Het verslag meldt geen brutorente en geen totale financieringslasten in een standaardbegrip."
_SALDO = "Het verslag meldt alleen een saldo van rentelasten en rentebaten."
_ZONDER_LEASE = ("Het verslag meldt geen brutorente en geen totale financieringslasten. De betaalde rente telt niet, omdat de "
                 "betaalde leaserente geen eigen post heeft.")
_ONBEWEZEN = ("Naast deze rente staat in hetzelfde saldo een eigen last van het bedrijf. Geen verslag bewijst dat dit rente op leases "
              "is. Die last telt daarom niet mee.")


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


def eigen_leaserente(tabel, verslagen):
    """De eigen begrippen die leaserente zijn: over elke gedeelde periode meldt een ander verslag hetzelfde bedrag onder het
    standaardbegrip voor leaserente. Beide staan in de som met de rentelast; een deelbedrag uit de toelichting telt niet."""
    standaard, eigen = {}, {}
    for v in verslagen:
        naast = {t for _, cal in v.staten.values() for delen in cal.values() if delen.keys() & set(tabel["rentelasten"]) for t in delen}
        for periode, feiten in v.perioden.items():
            for t in naast:
                if (bedrag := _bedrag(feiten, t)) and t in tabel["leaserente"]:
                    standaard.setdefault(periode, set()).add(bedrag)
                elif bedrag and _eigen(t):
                    eigen.setdefault(t, set()).add((periode, bedrag))
    gedeeld = {t: [w in standaard[p] for p, w in bedragen if p in standaard] for t, bedragen in eigen.items()}
    return frozenset(t for t, gelijk in gedeeld.items() if gelijk and all(gelijk))


def rentelast(tabel, feiten, staten, ankers, leaserente=None, saldo=False, eigen_lease=frozenset()):
    """{soort, posten: [(begrip, bedrag)], uitleg} of {reden}. `leaserente`: de bewezen post voor betaalde leaserente.
    `saldo`: de betaalde rente van deze onderneming is een saldo (`betaalt_saldo`). `eigen_lease`: eigen posten die
    bewezen leaserente zijn (`eigen_leaserente`)."""
    regels = _in_winststaat(tabel, feiten, staten)
    bruto = {post: ouder for post, ouder, _ in regels if post in tabel["rentelasten"] and _bedrag(feiten, post) is not None}
    if bruto:
        posten, onbewezen = dict.fromkeys(bruto), False
        for post, ouder, gewicht in regels:
            # Naast de brutorente in dezelfde som telt alleen de leaserente mee. Dat een last daar staat, bewijst niet dat zij rente is.
            if post in bruto or ouder not in bruto.values() or not _bedrag(feiten, post):
                continue
            if post in tabel["leaserente"] or post in eigen_lease:
                posten[post] = None
            elif _eigen(post) and gewicht < 0 and ouder in tabel.get("rentesaldo", ()):
                onbewezen = True
        return {"soort": BRUTO, "posten": [(p, abs(_bedrag(feiten, p))) for p in posten], "uitleg": _ONBEWEZEN if onbewezen else None}
    elders = {t: abs(w) for t in tabel["rentelasten"] if (w := _bedrag(feiten, t)) is not None}
    if len(set(elders.values())) == 1:
        post, bedrag = next(iter(elders.items()))
        return {"soort": BRUTO, "posten": [(post, bedrag)], "uitleg": (
            "De winststaat heeft geen eigen regel voor de brutorente. Het bedrag staat elders in het verslag.")}
    if elders:
        return {"reden": "Het verslag meldt meer rentebedragen. De winststaat laat niet zien welk bedrag de groepsrente is."}
    if totaal := next(((t, abs(w)) for t in tabel["financieringslasten"] if (w := _bedrag(feiten, t)) is not None), None):
        return {"soort": FINANCIERINGSLASTEN, "posten": [totaal], "uitleg": None}
    if betaald := _betaald(tabel, feiten, ankers, leaserente, saldo):
        return betaald
    if any(post in tabel.get("rentesaldo", ()) and _bedrag(feiten, post) is not None for post, _, _ in regels):
        return {"reden": _SALDO}
    return {"reden": _GEEN}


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


def betaalde_leaserente(tabel, verslagen):
    """Per referentie de post voor betaalde leaserente. `verslagen` van nieuw naar oud.

    De post staat in dezelfde som als de betaalde rente en de aflossing op leases. Zij is verankerd aan de leasebetaling, of
    een later verslag met die verankering meldt over dezelfde periode hetzelfde bedrag.
    """
    uit, bewezen = {}, {}
    for v in verslagen:
        naast = {t for _, cal in v.staten.values() for delen in cal.values() if tabel.get("leaseaflossing") in delen
                 and delen.keys() & set(tabel["betaalde_rente"]) for t, w in delen.items() if w == delen[tabel["leaseaflossing"]]}

        def bedragen(post):
            return {periode: feiten[post][0] for periode, feiten in v.perioden.items() if periode[0] and _bedrag(feiten, post)}

        direct = {smal for breed, smal in v.ankers if smal in naast and breed == tabel["betaalde_leaserente_onder"]}
        gelijk = {smal for breed, smal in v.ankers if smal in naast and breed in tabel["betaalde_rente"]
                  and any(bewezen.get(p) == w for p, w in bedragen(smal).items())}
        if len(posten := direct or gelijk) == 1:
            uit[v.pub.referentie] = post = next(iter(posten))
            bewezen.update(bedragen(post))
    return uit


def som(posten):
    return sum((bedrag for _, bedrag in posten), Decimal(0))
