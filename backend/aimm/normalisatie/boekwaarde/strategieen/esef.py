"""ESEF: het laatste jaarverslag, uit alle indieningen daarvan samen.

Bij een Europese bank telt ook de teller die de toelichting op de winst per aandeel aanwijst, als hij aansluit op de XBRL-feiten; dat
beslist `toelichtingsbewijs`. Een rechtstreeks XBRL-bedrag gaat voor.
"""

from decimal import Decimal

from ... import koppeltabellen, per_aandeel, toelichtingsbewijs, voor_esef
from ...lezers.xbrl import beste_feit
from ...per_aandeel import _getal
from ...xbrl import zonder_pakket
from ..opbouw import NIET_BEWEZEN, Verslag, ontleed, openstaand, uitkomst

_IFRS = {**koppeltabellen.ifrs("gedeeld")["boekwaarde"], **{k: koppeltabellen.ifrs("gedeeld")[k] for k in (
    "eigen_vermogen", "winst_aandeelhouders")}}
_TEGENSTRIJDIG = "Het jaarverslag meldt tegenstrijdige bedragen voor het eigen vermogen van de aandeelhouders."


def esef_verzameling(*toelichtingen):
    """Wat de ESEF-lezer naast de groepsfeiten moet bewaren; `esef` verwerkt het. `toelichtingen` noemt de tekstblokken
    die het model daarbij meetelt."""
    return {"toelichtingen": {b: {} for b in (per_aandeel.TOELICHTING, *toelichtingen)}, "per_aandeel": {},
            "uitsplitsingen": {_IFRS["as"]: {}, None: {}}}


def esef(verzameling, onderbouwing, bron, bestanden, kenmerken):
    """De gegevens per aandeel, ook van vóór ESEF, en de boekwaarde. `onderbouwing`: per publicatie de rekenstaten, ankers en marges."""
    if not onderbouwing:
        return {}
    aandeel = per_aandeel.esef(verzameling["per_aandeel"], verzameling["toelichtingen"][per_aandeel.TOELICHTING], bron, bestanden)
    aandeel = per_aandeel.met_gewogen_aantal(aandeel, per_aandeel.gewogen_esef(verzameling["per_aandeel"], bron))
    aandeel["voor_esef"] = voor_esef.jaarverslagen(kenmerken, aandeel["verslagen"], bron.vindplaatsen, bestanden)
    eind = aandeel["winst"]["eind"]
    een_soort = aandeel["aantal"]["enige_soort"]["stand"] == "bewezen"
    publicaties = sorted((p for p in onderbouwing if p.verslagperiode == eind), key=lambda p: p.referentie)
    boeken = {pub: _feitenboek(verzameling["uitsplitsingen"], pub) for pub in publicaties}
    teller = None
    if toelichtingsbewijs.WINST in verzameling["toelichtingen"]:
        teller = toelichtingsbewijs.winst(publicaties, verzameling, boeken, eind, bron, bestanden)
        # Tegenspraak geldt voor alle indieningen samen, vóór de keuze ertussen: anders wint de versie die haar niet noemt.
        if strijd := _strijdig(boeken, eind, teller):
            teller = toelichtingsbewijs.Winstbewijs(None, None, {}, strijd)
            boeken = {pub: {k: v for k, v in boek.items() if k[0] != _IFRS["winst_gewoon"]} for pub, boek in boeken.items()}
    uitkomsten = [_esef(pub, eind, onderbouwing[pub][0], boeken[pub], een_soort, bron, bestanden, teller)
                  for pub in publicaties]
    return {"per_aandeel": aandeel, "boekwaarde": _samen(uitkomsten)}


def _strijdig(boeken, eind, teller):
    """Waarom het rechtstreekse bedrag voor gewone aandeelhouders in deze indieningen samen niet kan kloppen, of None."""
    def meldt(begrip):
        return [(valuta, waarde, marge) for boek in boeken.values() for (b, start, dag, valuta, lid), (waarde, marge, _) in boek.items()
                if (b, dag, lid) == (begrip, eind, None) and start and per_aandeel._jaarlang(start, eind)]

    gewoon, moeder = meldt(_IFRS["winst_gewoon"]), meldt(_IFRS["winst_aandeelhouders"])
    if not gewoon:
        return None
    if len({valuta for valuta, *_ in (*gewoon, *moeder)}) > 1 or beste_feit([g[1:] for g in gewoon])[0] is None:
        return "Het verslag meldt tegenstrijdige XBRL-bedragen voor gewone aandeelhouders."
    if any(m[1] is not None and g[1] > m[1] for g in gewoon for m in moeder):
        return "Het XBRL-bedrag voor gewone aandeelhouders is hoger dan de winst van alle aandeelhouders."
    if not all(b.past(waarde, marge) for b in teller.genoemd for _, waarde, marge in gewoon):
        return "De toelichting op de winst per aandeel noemt een andere teller dan het XBRL-bedrag voor gewone aandeelhouders."
    return None


def _samen(uitkomsten):
    """Eén uitkomst uit alle indieningen van hetzelfde verslag. Wat zij verschillend melden, blijft open; de rest blijft staan."""
    keuze = min(uitkomsten, key=lambda u: ("waarde" not in u, "grens" in u, -len(u.get("aftrek", ())), "waarde" not in u["winst"]))
    reden = "Meer indieningen van hetzelfde jaarverslag melden een ander bedrag voor {} van de aandeelhouders."
    if any(u.get("reden") == _TEGENSTRIJDIG for u in uitkomsten):
        keuze = _zonder_vermogen(keuze, _TEGENSTRIJDIG)
    elif len({(u["valuta"], Decimal(u["eigen_vermogen"]["waarde"])) for u in uitkomsten if "waarde" in u}) > 1:
        keuze = _zonder_vermogen(keuze, reden.format("het eigen vermogen"))
    winsten = {(u["valuta"], u["winst"]["feiten"][0]["begrip"], Decimal(u["winst"]["waarde"])) for u in uitkomsten if "waarde" in u["winst"]}
    if len({(valuta, begrip) for valuta, begrip, _ in winsten}) < len(winsten):
        keuze = {**keuze, "winst": {"reden": reden.format("de winst")}}
    return keuze


def _zonder_vermogen(uitkomst, reden):
    velden = ("eigen_vermogen", "aftrek", "waarde", "grens", "grens_reden")
    return {**{k: v for k, v in uitkomst.items() if k not in velden}, "reden": reden}


def _feitenboek(uitsplitsingen, pub):
    """Per (begrip, start, eind, valuta, kolom) het bedrag, zijn marge en zijn feit-id. Spreken herhalingen elkaar tegen, dan
    is het bedrag None, ongeacht welke het eerst in het verslag staat."""
    opgaven = {}
    for per_pub in uitsplitsingen.values():
        for f in per_pub.get(pub, ()):
            if f.begrip and f.periode and f.valuta:
                marge = Decimal("0.5").scaleb(-f.decimalen) if type(f.decimalen) is int else Decimal(0)
                lid = next(iter(f.uitsplitsing.values()), None)
                opgaven.setdefault((f.begrip, f.periode[0], f.periode[1].isoformat(), f.valuta, lid), []).append((_getal(f.waarde), marge, f.id))
    boek = {}
    for sleutel, gemeld in opgaven.items():
        if all(w is None for w, *_ in gemeld):
            continue  # leeg gelaten in het verslag
        waarde, marge = beste_feit([g[:2] for g in gemeld])
        boek[sleutel] = waarde, marge, next((id for w, m, id in gemeld if (w, m) == (waarde, marge)), None)
    return boek


def _esef(pub, eind, staten, boek, een_soort, bron, bestanden, teller):
    groep, aandeelhouders, minderheid = (_IFRS["eigen_vermogen"][k] for k in ("totaal", "aandeelhouders", "minderheid"))
    lid_groep, winsten = _IFRS["aandeelhouderslid"], (_IFRS["winst_gewoon"], _IFRS["winst_aandeelhouders"])
    munten = {v for begrip, _, dag, v, _ in boek if dag == eind and begrip in (aandeelhouders, groep, *winsten)}
    if len(munten) != 1:
        return {**openstaand(eind, "Het jaarverslag meldt eigen vermogen en winst van de aandeelhouders niet in één valuta als XBRL-bedrag."),
                "valuta": None}
    valuta, = munten
    # Het boekjaar is de periode waarover het verslag de winst van de aandeelhouders meldt.
    starts = {s for begrip, s, dag, v, lid in boek if begrip in winsten and (dag, v, lid) == (eind, valuta, None)
              and s and per_aandeel._jaarlang(s, eind)}
    start = starts.pop() if len(starts) == 1 else None

    def lees(begrip, jaar=False, lid=None):
        return boek.get((begrip, (start or "?") if jaar else "", eind, valuta, lid), (None, None, None))

    def gemeld(begrip, jaar=False):
        return (begrip, (start or "?") if jaar else "", eind, valuta, None) in boek

    def feit(begrip, waarde, jaar=False, lid=None):
        uit = per_aandeel._feit(bron, pub.referentie, pub.gepubliceerd, pub.bekend_op, (start if jaar else "", eind), begrip,
                                waarde, valuta, lees(begrip, jaar, lid)[2])
        return {**uit, "lid": lid} if lid else uit

    verslag = Verslag(eind, valuta, per_aandeel._controle(pub, eind, bestanden)["bekend_op"], gemeld, lambda b, jaar=False: lees(b, jaar)[0],
                       lambda b: lees(b)[1] or Decimal(0), staten, feit, lambda b: bron.naam(pub.referentie, b))

    pakketreden = zonder_pakket(staten)

    def vermogen():
        if gemeld(aandeelhouders):
            totaal = lees(aandeelhouders)[0]
            totaalfeit = totaal is not None and feit(aandeelhouders, totaal)
        elif (groep, "", eind, valuta, lid_groep) in boek:
            # Het verslag meldt dit bedrag alleen als kolom in het verloop van het eigen vermogen.
            totaal = lees(groep, lid=lid_groep)[0]
            totaalfeit = totaal is not None and feit(groep, totaal, lid=lid_groep)
        elif (delen := [s for s in staten if s.get(groep, {}).get(minderheid) == 1]) and gemeld(groep) and gemeld(minderheid):
            heel, deel = lees(groep)[0], lees(minderheid)[0]
            if None in (heel, deel):
                return _TEGENSTRIJDIG
            # De rekenrelaties tellen het minderheidsbelang mee in het groepstotaal; dat gaat er precies eenmaal af.
            tabel = {**_IFRS, "reserves": [*_IFRS["reserves"], minderheid]}
            aftrek, reden = ontleed(verslag._replace(staten=delen), groep, tabel, een_soort, _IFRS["andere_instrumenten"], False, [])
            return heel - deel, feit(groep, heel), aftrek, reden, {"waarde": str(deel), "feit": feit(minderheid, deel)}
        else:
            return (pakketreden + "." if pakketreden and gemeld(groep) and gemeld(minderheid) else
                    "Het jaarverslag meldt het eigen vermogen van de aandeelhouders niet als XBRL-bedrag.")
        if totaal is None:
            return _TEGENSTRIJDIG
        if pakketreden:
            # Alleen de rekenrelaties laten zien of een gemeld ander instrument in dit totaal zit.
            if any(lees(b)[0] for b in _IFRS["andere_instrumenten"]):
                return pakketreden + "."
            return totaal, totaalfeit, [], f"{NIET_BEWEZEN}{pakketreden}."
        # Zonder minderheidsbelang is het groepstotaal hetzelfde bedrag.
        wortel = groep if lees(groep)[0] == totaal and not any(s.get(aandeelhouders) for s in staten) else aandeelhouders
        if lees(wortel)[0] is None:
            wortel = None
        return totaal, totaalfeit, *ontleed(verslag, wortel, _IFRS, een_soort, _IFRS["andere_instrumenten"], False, [])

    toelichting = teller.toelichtingen.get(pub) if teller else None
    return uitkomst(verslag, _IFRS, _IFRS["winst_aandeelhouders"], vermogen(), teller, toelichting)
