"""De herkomst van elk bedrag in de jaarcijfers: de regel, de feiten en hun vindplaats.

De modelcode legt bij een bedrag alleen vast wat zij al besliste: de publicatie, de begrippen
met hun teken en zo nodig de strategie. Deze module vult dat aan met de tabelregel, het bewijs
voor een eigen begrip en per feit naam, id, periode, bedrag en link. Bedragen wijzigen niet.
Alles staat onder de sleutel `herkomst`.
"""

from decimal import Decimal, InvalidOperation

from . import koppeltabellen, verslagvaluta
from .identificatie import sec_bron
from .lezers import esef as esef_lezer, jaarverslag, sec as sec_lezer
from .lezers.xbrl import IFRS, SRT, US_GAAP, in_woorden, kies_label, voorvoegsel

_STANDAARD = {IFRS, US_GAAP, SRT}
_TOELICHTEND = ("onderdelen", "niet_gebruikt")


def _noemt(waarde, bedrag):
    """Of een gerapporteerde waarde precies dit bedrag is."""
    try:
        return Decimal(str(waarde)) == Decimal(str(bedrag))
    except InvalidOperation:
        return False


class _Bron:
    """De vindplaatsen van de feiten in één levering."""

    tabel = ""

    def __init__(self, groep, onderbouwing=None):
        self.groep = groep
        # Per publicatie de rekenrelaties en de verankering, als de levering die bevat.
        self.onderbouwing = onderbouwing or {}

    def regel(self, tag):
        return koppeltabellen.regel(self.tabel, self.groep, tag)

    def valuta_uitleg(self, referentie, eind, valuta):
        return None

    def bewijs(self, referentie, tag):
        """Voor een eigen begrip: de ankers en rekenrelaties uit de publicatie zelf."""
        if voorvoegsel(tag) in _STANDAARD:
            return None
        staten, ankers = self.onderbouwing.get(referentie, ((), ()))
        relaties = sorted({(tag, totaal, str(delen[tag])) for staat in staten for totaal, delen in staat.items()
                           if tag in delen})
        return {"ankers": sorted([a, b] for a, b in ankers if tag in (a, b)),
                "rekenrelaties": [list(r) for r in relaties]}


class _Esef(_Bron):
    tabel = "ifrs.json"

    def __init__(self, groep, vindplaatsen, onderbouwing=None, bestanden=None):
        super().__init__(groep, onderbouwing)
        self.vindplaatsen = vindplaatsen
        self.bestanden, self._taxonomie = bestanden or {}, {}
        # De labels per publicatie, alleen zolang deze levering wordt verwerkt.
        self._labels = {}

    def _valutakeuze(self, referentie, eind):
        """De keuze tussen parallelle valuta's bij dit boekjaar in dit verslag, of None als het er maar één geeft."""
        plaats = self.vindplaatsen.get(referentie)
        return next((k for k in plaats.valuta if k.eind == eind), None) if plaats else None

    def valutareden(self, referentie, eind):
        """Waarom de verslaggevingsvaluta van dit boekjaar in dit verslag niet vaststaat, of None."""
        keuze = self._valutakeuze(referentie, eind)
        return keuze.reden if keuze and keuze.valuta is None else None

    def valuta(self, referentie, eind):
        """De valuta's waarin dit verslag de kernposten van dit boekjaar geeft, na de keuze tussen parallelle valuta's."""
        plaats = self.vindplaatsen.get(referentie)
        return {munt for _, dag, munt, begrip in plaats.ids if dag == eind and begrip in verslagvaluta.KERNPOSTEN} if plaats else set()

    def valuta_uitleg(self, referentie, eind, valuta):
        """Waarom dit bedrag in deze valuta telt, of None als het verslag geen parallelle bedragen geeft."""
        keuze = self._valutakeuze(referentie, eind)
        return keuze.reden if keuze and keuze.valuta == valuta else None

    def _namen(self, referentie):
        if referentie not in self._labels:
            plaats = self.vindplaatsen.get(referentie)
            self._labels[referentie] = (esef_lezer.labels(plaats.pakket, plaats.namen)
                                        if plaats and plaats.pakket else {})
        return self._labels[referentie]

    def naam(self, referentie, tag):
        return kies_label(self._namen(referentie).get(tag, ()))

    def postnaam(self, referentie, tag, soort):
        namen = self.vindplaatsen[referentie].namen
        if (versie := namen[IFRS] if IFRS in namen else None) not in self._taxonomie:
            self._taxonomie[versie] = esef_lezer.taxonomielabels(self.bestanden, namen)
        return kies_label(self._namen(referentie).get(tag, ()), soort) or self._taxonomie[versie].get(tag)

    def verklaringen(self, referentie, eind):
        """Wat het volledige jaarverslag over de aandelen verklaart, of None zonder opgeslagen pakket."""
        plaats = self.vindplaatsen.get(referentie)
        return jaarverslag.verklaringen(plaats.pakket, eind) if plaats and plaats.pakket else None

    def feit(self, referentie, start, eind, valuta, tag, lid=None, blok=None, bedrag=None):
        """Id, gerapporteerd bedrag, link en zo nodig de reden zonder (volledige) link. `blok` is het id van
        het tekstblok waaruit een tabelbedrag komt. Staat een feit er vaker, dan geldt het eerste dat `bedrag` noemt."""
        plaats = self.vindplaatsen.get(referentie)
        if plaats is None:
            return None, None, None, "De publicatie ontbreekt in de opgeslagen levering."
        plek = start or "", eind, valuta, tag
        id, waarde = (blok, None) if lid or blok else plaats.ids.get(plek, (None, None))
        if not (lid or blok or _noemt(waarde, bedrag)):
            id, waarde = next((f for f in plaats.herhalingen.get(plek, ()) if _noemt(f[1], bedrag)), (id, waarde))
        if not plaats.viewer_url:
            return id, waarde, None, "Het ESEF-register noemt geen viewer voor deze publicatie."
        reden = None if id else "Het feit heeft geen id. De viewer opent zonder selectie."
        return id, waarde, esef_lezer.viewer(plaats.viewer_url, id), reden


class _Sec(_Bron):
    tabel = "us-gaap.json"

    def __init__(self, groep, bestanden, cik):
        super().__init__(groep)
        # Elke taxonomie van Companyfacts, ook het voorblad (dei).
        self.feiten = sec_bron(bestanden["SEC"], cik)["facts"]
        self.cik, self.bestanden, self._labels = cik, bestanden, {}
        self.namen = sec_lezer.labels(self.feiten.get("us-gaap", {}))
        self.documenten = {}
        if "SEC-indieningen" in bestanden:
            try:
                self.documenten = sec_lezer.hoofddocumenten(bestanden["SEC-indieningen"].inhoud)
            except (KeyError, TypeError, ValueError):
                self.documenten = {}

    def naam(self, referentie, tag):
        return self.namen.get(tag)

    def postnaam(self, referentie, tag, soort):
        if referentie not in self._labels:
            self._labels[referentie] = sec_lezer.verslaglabels(self.bestanden, referentie)
        return kies_label(self._labels[referentie].get(tag, ()), soort) or self.namen.get(tag)

    def feit(self, referentie, start, eind, valuta, tag, lid=None, blok=None, bedrag=None):
        document, inline = self.documenten.get(referentie, (None, False))
        reden = None if document else (
            "De opgeslagen levering noemt het hoofddocument niet. De link opent de indexpagina van de indiening.")
        return None, None, sec_lezer.link(self.cik, referentie, document, inline), reden


def esef(groep, vindplaatsen, onderbouwing=None, bestanden=None):
    """De bron van een ESEF-levering. `onderbouwing`: per publicatie (staten, ankers, …). `bestanden` bevat de taxonomielabels."""
    relaties = {}
    for publicatie, (staten, ankers, *_) in (onderbouwing or {}).items():
        lijst = staten.values() if isinstance(staten, dict) else staten
        relaties[publicatie.referentie] = ([s[1] if isinstance(s, tuple) else s for s in lijst], ankers)
    return _Esef(groep, vindplaatsen, relaties, bestanden)


def sec(groep, bestanden, cik):
    return _Sec(groep, bestanden, cik)


class _SecBerichten(_Sec):
    """De SEC-indieningen van een onderneming met haar jaarcijfers in ESEF."""

    tabel = "ifrs.json"

    def __init__(self, groep, cik, indieningen):
        _Bron.__init__(self, groep)
        self.cik, self.namen, self.documenten = cik, {}, {i.nummer: (i.document, i.inline) for i in indieningen}


def sec_berichten(groep, cik, indieningen):
    return _SecBerichten(groep, cik, indieningen)


def _feit(bron, referentie, publicatie, periode, tag, teken, bedrag, lid=None, tabel=None):
    start, eind, valuta = periode
    id, waarde, link, reden = bron.feit(referentie, start, eind, valuta, tag, lid, tabel and tabel["blok"], bedrag)
    gepubliceerd, bekend_op = publicatie or (None, None)
    feit = {"begrip": tag, "naam": bron.naam(referentie, tag), "id": id, "start": start or None, "eind": eind,
            "valuta": valuta, "waarde": str(bedrag if waarde is None else waarde), "teken": teken,
            "referentie": referentie, "publicatie": gepubliceerd, "bekend_op": bekend_op,
            "link": link, "link_reden": reden}
    if lid:
        feit["lid"] = lid
    if tabel:
        # De plaats van een bedrag in de tabel van een tekstblok.
        feit["tabel"] = {k: v for k, v in tabel.items() if k != "blok"}
    if regel := bron.regel(tag):
        feit["regel"] = regel
    elif (bewijs := bron.bewijs(referentie, tag)) is not None:
        feit["bewijs"] = bewijs
    return feit


def _term(bron, ruw, referentie, publicatie, periode, term):
    """Eén term: [begrip, teken] of [begrip, teken, {referentie, lid, waarde, tabel}] met eigen vindplaats."""
    tag, teken, *rest = term
    extra = rest[0] if rest else {}
    ref = extra.get("referentie") or ruw.get("begrippen", {}).get(tag) or referentie
    pub = publicatie if ref == referentie else bron.bekend.get(ref)
    waarde = extra["waarde"] if "waarde" in extra else ruw.get("waarden", {}).get(tag)
    feit = _feit(bron, ref, pub, extra.get("periode") or periode, tag, teken, waarde, extra.get("lid"), extra.get("tabel"))
    return {**feit, **{veld: extra[veld] for veld in ("reden", "naam") if extra.get(veld)}}


def _bedrag(bron, ruw, referentie, publicatie, periode, bevestigd=(), reden=None):
    """Zet de vastgelegde keuze om in de herkomst van één bedrag."""
    if reden is not None:
        return {"reden": reden, "feiten": []}
    feiten = [_term(bron, ruw, referentie, publicatie, periode, term) for term in ruw.get("termen") or []]
    gebruikt = {f["referentie"] for f in feiten} | {referentie}
    herkomst = {
        "strategie": ruw.get("strategie"),
        "feiten": feiten,
        "bevestigd": sorted(set(bevestigd) - gebruikt),
    }
    for veld in ("uitleg", "status"):
        if ruw.get(veld):
            herkomst[veld] = ruw[veld]
    if feiten and (valuta := bron.valuta_uitleg(feiten[0]["referentie"], feiten[0]["eind"], feiten[0]["valuta"])):
        herkomst["uitleg"] = " ".join(filter(None, (herkomst.get("uitleg"), valuta)))
    # Een voorbehoud bij een gebruikt bedrag, de posten die er al in zitten en de posten die niet meetellen.
    if voorbehoud := ruw.get("voorbehoud"):
        herkomst["voorbehoud"] = voorbehoud
    for veld in _TOELICHTEND:
        if ruw.get(veld):
            herkomst[veld] = [_term(bron, ruw, referentie, publicatie, periode, term) for term in ruw[veld]]
    if proef := ruw.get("tegenproef"):
        # De controle vanuit de gerapporteerde winst, met elk feit uit dezelfde publicatie.
        herkomst["tegenproef"] = {
            "uitkomst": proef["uitkomst"],
            "feiten": [_term(bron, ruw, referentie, publicatie, periode, term) for term in proef["termen"]],
        }
    return herkomst


def _termen(tags, bedragen, enkel=None):
    """Begrippen die elk hetzelfde bedrag melden, of één begrip met zijn bedrag."""
    if not tags:
        return {}
    if isinstance(tags, dict):
        return {"termen": [[t, 1] for t in tags], "waarden": dict(tags)}
    teken = 1 if len(tags) == 1 else None
    return {"termen": [[t, teken] for t in tags], "waarden": {t: bedragen.get(t, enkel) for t in tags}}


def _stand(bron, stand, gezien, bevestigd=()):
    """De herkomst van de standen op een balansdatum: per AIMM-begrip en per bronpost."""
    if not isinstance(stand, dict) or id(stand) in gezien:
        return
    gezien.add(id(stand))
    ruw = stand.pop("herkomst", {})
    referentie = stand.get("referentie")
    if not stand.get("bronposten") or not stand.get("valuta") or referentie not in bron.bekend:
        return
    periode = None, stand["datum"], stand["valuta"]
    publicatie = bron.bekend[referentie]
    posten = stand["bronposten"]
    herkomst = {veld: _bedrag(bron, {**r, "waarden": {**posten, **r.get("waarden", {})}}, referentie, publicatie,
                              periode, bevestigd) for veld, r in ruw.items()}
    for tag, waarde in posten.items():
        herkomst.setdefault(tag, _bedrag(bron, {"termen": [[tag, 1]], "waarden": {tag: waarde}},
                                         referentie, publicatie, periode))
    stand["herkomst"] = herkomst


def _omgekeerd(gemeld):
    """Wat een rekengewicht van −1 met het gemelde bedrag doet. Het gewicht alleen zegt niet of de post kas kost."""
    gevolg = ("Het gemelde bedrag is negatief, dus het effect op de kas is positief: meer kas dan winst." if gemeld < 0 else
              "Het gemelde bedrag is positief, dus het effect op de kas is negatief: minder kas dan winst." if gemeld > 0 else
              "Het gemelde bedrag is nul, dus er is geen effect op de kas.")
    return f"Het verslag telt deze post mee met rekengewicht −1: het teken van het gemelde bedrag draait om. {gevolg}"


def _brug(bron, brug, periode):
    """De namen, het effect op de kas en de herkomst van de posten tussen winst en operationele kasstroom."""
    referentie = brug["referentie"]
    herkomst = {}

    def post(ruw):
        tag, teken = ruw["begrip"], ruw["teken"]
        # Alleen hier krijgt een post zonder label haar naam: het begrip in woorden.
        naam = bron.postnaam(referentie, tag, ruw["label"]) or in_woorden(tag)
        keuze = {"termen": [[tag, teken, {"waarde": ruw["waarde"], "naam": naam}]],
                 "uitleg": _omgekeerd(Decimal(ruw["waarde"])) if teken < 0 else None}
        herkomst[tag] = _bedrag(bron, keuze, referentie, bron.bekend.get(referentie), periode)
        return {"begrip": tag, "naam": naam, "eigen": voorvoegsel(tag) not in _STANDAARD,
                "bedrag": str(teken * Decimal(ruw["waarde"]) + 0)}

    uit = {"referentie": referentie, "verslag": brug["verslag"], "posten": [post(p) for p in brug["posten"]], "herkomst": herkomst}
    if winst := brug.get("andere_winst"):
        eigen = post(winst)
        uit["andere_winst"] = {**eigen, "naam": winst["naam"] or eigen["naam"]}
    return uit


def _kas(bron, kas):
    if "start" not in kas:
        # Een onbesliste kasopgave heeft alleen een reden: geen periode, bedragen of bronposten om te herleiden.
        return
    ruw = kas.pop("herkomst", {})
    if "posten" in kas.get("brug", {}):
        kas["brug"] = _brug(bron, kas["brug"], (kas["start"], kas["datum"], kas["valuta"]))
    herkomst = {}
    # Een open bedrag toont de reden en de bekende posten; die tellen niet mee (teken 0). Bij een grens tellen de
    # vaststaande posten wel mee en staat apart wat niet is opgeteld.
    periode = kas["start"], kas["datum"], kas["valuta"]
    for veld, reden in kas.get("ontbreekt", {}).items():
        posten = {} if veld == "groepswinst" else kas.get("bronnen", {}).get(veld) or {}
        r = ruw.get(veld, {})
        referentie = r.get("referentie") or kas["referentie"]
        niet = r.get("niet_gebruikt", [])
        apart = {term[0] for term in (*niet, *r.get("termen", ()))}
        termen = r.get("bekend") or [[tag, 0, {"referentie": r.get("begrippen", {}).get(tag, referentie),
                                               "waarde": waarde}] for tag, waarde in posten.items() if tag not in apart]
        if veld in kas.get("grenzen", {}):
            termen = [[tag, teken, {"waarde": posten[tag]}] for tag, teken in r["termen"]]
        elif veld == "leases":
            niet, termen = [[tag, 0, {**extra, "reden": reden}] for tag, _, extra in termen], []
        feiten, apart = ([_term(bron, r, referentie, bron.bekend.get(referentie), periode, t) for t in lijst]
                         for lijst in (termen, niet))
        herkomst[veld] = {"reden": reden, "feiten": feiten, **({"niet_gebruikt": apart} if apart else {})}
    for veld in kas.get("bedragen", {}):
        posten = kas.get("bronnen", {}).get(veld) or {}
        r = ruw.get(veld, {})
        if veld in herkomst or not (posten or r.get("strategie")):
            continue
        winst = veld == "groepswinst" and kas.get("winstbron")
        bronrij = winst or kas
        referentie = r.get("referentie") or kas["referentie"]
        periode = bronrij["start"], bronrij["datum"], bronrij["valuta"]
        keuze = {**_termen(posten, {}), **r, "uitleg": kas.get("uitleg", {}).get(veld)}
        herkomst[veld] = _bedrag(bron, keuze, referentie, bron.bekend.get(referentie), periode)
    kas["herkomst"] = herkomst


def _winstbelasting(bron, belasting):
    if "reden" in belasting:
        keuze = {}, None, None, None, (), belasting["reden"]
    else:
        keuze = (_termen({belasting["begrip"]: belasting["bedrag"]}, {}), belasting["referentie"],
                 (belasting["publicatie"], belasting["bekend_op"]),
                 (belasting["start"], belasting["datum"], belasting["valuta"]), belasting["bronnen"])
    belasting["herkomst"] = {"bedrag": _bedrag(bron, *keuze)}


def _winstposten(bron, posten):
    if "referentie" not in posten:
        return
    referentie, periode, herkomst = posten["referentie"], (posten["start"], posten["datum"], posten["valuta"]), {}
    for veld in ("deelnemingen", "rente"):
        if "reden" in (post := posten[veld]):
            herkomst[veld] = {"reden": post["reden"], "feiten": []}
            continue
        keuze = {"termen": [[tag, teken, {"waarde": waarde}] for tag, teken, waarde in post["posten"]], "uitleg": post.get("uitleg"),
                 "strategie": "som_van_posten" if len(post["posten"]) > 1 else None,
                 "niet_gebruikt": [[tag, 0, {"waarde": waarde}] for tag, waarde in post.get("onbewezen", {}).items()]}
        herkomst[veld] = _bedrag(bron, keuze, referentie, bron.bekend.get(referentie), periode)
    posten["herkomst"] = herkomst


def _deel(bron, deel, stand, publicatie=None):
    """Een afgeleide stand binnen een balansstand: voortgezette activiteiten, segmentactiva of kwartaal."""
    if not isinstance(deel, dict):
        return
    if id(deel) in bron.verwerkt:
        return
    bron.verwerkt.add(id(deel))
    ruw = deel.pop("herkomst", None)
    if ruw is None:
        return
    herkomst = {}
    periode = None, deel.get("datum") or stand["datum"], deel.get("valuta") or stand.get("valuta")
    for veld, r in ruw.items():
        referentie = r.get("referentie") or deel["referentie"]
        h = _bedrag(bron, r, referentie, publicatie or bron.bekend.get(referentie), periode)
        # Het groepsbedrag staat al bij de opgave van dezelfde publicatie of bij de stand zelf.
        bronnen = [s for s in stand.get("opgaven", ()) if s.get("referentie") == referentie] + [stand]
        groep = next((g for s in bronnen if (g := (s.get("herkomst") or {}).get(r.get("groep")))
                      and g.get("feiten")), None)
        if r.get("groep"):
            if not groep or not groep.get("feiten"):
                h = {"reden": "De herkomst van het groepsbedrag ontbreekt.", "feiten": []}
            else:
                h["feiten"] = [*groep["feiten"], *h["feiten"]]
        herkomst[veld] = h
    deel["herkomst"] = herkomst


def _delen(bron, stand):
    if not isinstance(stand, dict):
        return
    _deel(bron, stand.get("voortgezet"), stand)
    _deel(bron, stand.get("segmentactiva"), stand)
    kwartaal = stand.get("kwartaal")
    if isinstance(kwartaal, dict):
        _deel(bron, kwartaal, stand, (kwartaal.get("publicatie"), kwartaal.get("publicatie")))


def _rij(bron, rij):
    ruw = rij.pop("herkomst", {})
    herkomst = {}
    for veld, tags in rij.get("bronposten", {}).items():
        r = ruw.get(veld, {})
        referentie = r.get("referentie") or rij["referentie"]
        p = rij.get("perioden", {}).get(veld, rij)
        if "datum" not in p:
            continue
        standaard = _termen(tags, rij.get("onderbouwing", {}).get(veld, {}).get("posten", {}), rij.get(veld))
        keuze = {**standaard, **r, "waarden": {**standaard.get("waarden", {}), **r.get("waarden", {})}}
        herkomst[veld] = _bedrag(bron, keuze, referentie, bron.bekend.get(referentie),
                                 (p.get("start"), p["datum"], p.get("valuta")), rij.get("bronnen", {}).get(veld, ()))
    for veld, reden in rij.get("onzeker", {}).items():
        if rij.get(veld) is None:
            herkomst[veld] = {"reden": reden, "feiten": []}
    # Alleen een open bedrag noemt de gemelde posten die het niet vullen.
    for veld, r in ruw.items():
        if rij.get(veld) is None and r.get("niet_gebruikt"):
            deel = herkomst.setdefault(veld, {"reden": r.get("reden") or rij.get("reden") or "Geen eenduidig bedrag", "feiten": []})
            deel["niet_gebruikt"] = [_term(bron, r, None, None, None, t) for t in r["niet_gebruikt"]]
    if herkomst:
        rij["herkomst"] = herkomst


def _publicaties(jaren):
    """Per referentie de publicatiedatum (of None) en de datum waarop de publicatie bekend was."""
    bekend = {}

    def neem(deel):
        if isinstance(deel, dict) and deel.get("referentie") and deel.get("bekend_op"):
            bekend.setdefault(deel["referentie"], (deel.get("publicatie"), deel["bekend_op"]))

    for rij in jaren:
        for opgave in rij.get("opgaven", ()):
            neem(opgave)
            for kant in ("begin", "eind"):
                neem(opgave.get(kant))
        for kant in ("begin", "eind"):
            for stand in (rij.get(kant) or {}).get("opgaven", ()):
                neem(stand)
    return bekend


def vul_aan(jaren, bron):
    """Leg bij elk bedrag van de jaarreeks de herkomst vast."""
    bron.bekend = _publicaties(jaren)
    bron.verwerkt = set()
    gezien = set()
    for rij in jaren:
        # Een bedrag noemt alleen de publicatie waaruit het komt; de opgaven zelf krijgen geen herkomst.
        for opgave in rij.get("opgaven", ()):
            opgave.pop("herkomst", None)
        _rij(bron, rij)
        for deel in (rij, rij.get("batenbasis") or {}):
            for kant in ("begin", "eind"):
                stand = deel.get(kant) or {}
                _stand(bron, stand, gezien, deel.get("bronnen", {}).get(kant, ()))
                for s in stand.get("opgaven", ()):
                    _stand(bron, s, gezien)
                _delen(bron, stand)
        if rij.get("kas"):
            _kas(bron, rij["kas"])
        if "winstbelasting" in rij:
            _winstbelasting(bron, rij["winstbelasting"])
        if "winstposten" in rij:
            _winstposten(bron, rij["winstposten"])
    # Een stand die alleen in een opgave voorkomt, wordt niet getoond en houdt geen tussenstap.
    for rij in jaren:
        for opgave in rij.get("opgaven", ()):
            for kant in ("begin", "eind"):
                stand = opgave.get(kant)
                if isinstance(stand, dict) and id(stand) not in gezien:
                    stand.pop("herkomst", None)
                    for sleutel in ("voortgezet", "segmentactiva", "kwartaal"):
                        deel = stand.get(sleutel)
                        if isinstance(deel, dict) and id(deel) not in bron.verwerkt:
                            deel.pop("herkomst", None)
    return jaren
