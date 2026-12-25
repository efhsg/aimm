"""De tekst over klant en concurrentie uit het nieuwste jaarverslag, als bronmateriaal voor Duiding.

Geen berekening en geen oordeel gebruikt deze tekst. Ontbreekt het verslag in de levering, dan staat er waarom; een ander jaar
vervangt het nooit.
"""

from .lezers import esef, sec, verslagtekst as lezer
from .lezers.xbrl import boekjaar
from .xbrl import groepen

_SELECTIE = ("AIMM koos deze passages met een algemene woordenlijst. Het verslag kan meer of ander bewijs bevatten. Het jaar is dat van het "
             "verslag: een passage kan ook een ander jaar of één onderdeel beschrijven")
_SEC = ("De levering van de SEC bevat van het jaarverslag alleen de XBRL-cijfers en de toelichting op de jaarrekening. De beschrijving van "
        "klanten en concurrenten in Item 1 (Business) en Item 1A (Risk Factors) zit er niet in")
# Een toelichting op de jaarrekening noemt klanten vaak alleen boekhoudkundig; een los woord is daar geen aanwijzing.
_MINIMUM_TOELICHTING = 5


def _vindplaats(passage):
    """De plaats waarmee een lezer de passage terugvindt: de gedrukte pagina, anders die in het bestand, anders de kop."""
    blad = passage["pagina"] and f"pagina {passage['pagina']} van {passage['paginas']} in het bestand"
    gedrukt = passage["gedrukt"] and f"p. {passage['gedrukt']}"
    kop = f"onder “{passage['koppen'][-1]}”" if passage["koppen"] else f"vanaf “{lezer.aanhef(passage)}…”"
    return {"plaats": gedrukt or blad or kop, "blad": blad if gedrukt else None}


def _uitgewerkt(passages, link):
    return [{"nummer": i, **{veld: p[veld] for veld in ("onderwerp", "koppen", "voor", "tekst", "na")}, **_vindplaats(p), "link": link(p)}
            for i, p in enumerate(passages, 1)]


def _zonder_datum(versie):
    return not versie.get("published")


def uit_esef(bestanden):
    """Uit het rapportpakket van de nieuwste verslagperiode in het register; bij meer talen liefst Engels."""
    alle = groepen(bestanden["ESEF-register"])
    laatste = max((einde for einde, _ in alle), default=None)
    if laatste is None:
        return {"passages": [], "reden": "Het ESEF-register noemt geen jaarverslag."}
    uit = {"naam": f"jaarverslag {boekjaar(laatste)}", "jaar": boekjaar(laatste), "passages": []}
    opties, reden = [], None
    # Eerst wat een publicatiedatum heeft: de opname in het register zegt niet wanneer het verslag verscheen.
    pakketten = [sorted(versies, key=_zonder_datum) for (einde, _), versies in alle.items() if einde == laatste]
    for versies in sorted(pakketten, key=lambda versies: _zonder_datum(versies[0])):
        for p in versies:
            if p.get("package_url") not in bestanden:
                continue
            try:
                taal, secties = lezer.verslag(bestanden[p["package_url"]], p.get("report_url"))
            except ValueError as fout:
                reden = f"{fout}."
                continue
            opties.append((taal == "en", len(secties), p, taal, secties))
            break  # dezelfde inhoud bij een andere indiening
        if opties and opties[-1][0]:
            break
    if not opties:
        return {**uit, "reden": reden or f"Het rapportpakket van het jaarverslag over {uit['jaar']} zit niet in de opgeslagen levering."}
    _, _, p, taal, secties = max(opties, key=lambda o: o[:2])
    adres = esef.viewer(p.get("report_url") or p.get("viewer_url"))
    passages = _uitgewerkt(lezer.passages(secties), lambda deel: adres and adres + lezer.anker(deel))
    return {**uit, "referentie": p["fxo_id"], "publicatie": (p.get("published") or "")[:10] or None, "taal": taal, "link": adres, "passages": passages,
            "reden": None if passages else "AIMM vond in dit jaarverslag geen passage over klanten of concurrentie met zijn algemene woordenlijst.",
            "beperking": f"{_SELECTIE}."}


def uit_sec(bestanden, cik, jaren):
    """Uit de tekstblokken van de nieuwste 10-K; de levering bevat het volledige verslag niet."""
    laatste = jaren[-1] if jaren else {}
    if not laatste.get("referentie"):
        return {"passages": [], "reden": f"{_SEC}."}
    nummer = laatste["referentie"]
    try:
        document, inline = sec.hoofddocumenten(bestanden["SEC-indieningen"].inhoud).get(nummer, (None, False))
    except (KeyError, TypeError, ValueError):
        document, inline = None, False
    adres = sec.link(cik, nummer, document, inline)
    instantie = bestanden.get(f"{nummer}_htm.xml")
    secties, gebruikt, aantal = lezer.tekstblokken(bytes(instantie.inhoud), int(cik)) if instantie else ([], 0, 0)
    passages = _uitgewerkt(lezer.passages(secties, _MINIMUM_TOELICHTING), lambda _: adres)
    gelezen = (f"AIMM las van de {aantal} tekstblokken bij de jaarrekening de {gebruikt} over de hele groep en dit boekjaar en vond daarin geen "
               "bruikbare passage over klanten of concurrentie" if gebruikt else "Bij deze publicatie zit ook geen tekstblok dat aantoonbaar over "
               "de hele groep en dit boekjaar gaat")
    return {"naam": f"toelichting in de 10-K over {laatste['jaar']}", "jaar": laatste["jaar"], "referentie": nummer, "publicatie": laatste.get("publicatie"),
            "taal": "en", "link": adres, "passages": passages, "beperking": f"{_SEC}. {_SELECTIE}.",
            "reden": None if passages else f"{_SEC}. {gelezen}."}
