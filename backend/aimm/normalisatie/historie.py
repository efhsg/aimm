"""Per boekjaar de winst per aandeel en de slotkoers aan het einde, op dezelfde aandelenbasis.

Het bedrag komt uit het jaarverslag over dat jaar. Ontbreekt dat verslag, dan telt het eerste latere verslag dat het jaar
noemt. Dat volgende verslag beslist ook tussen twee versies die elkaar tegenspreken, en kan een schaalfout aanwijzen.

De aandelenbasis van een versie is het aantal splitsingen dat haar bedragen bevatten, geteld vanaf de oudste. Alleen
splitsingen die wel in de winst en nog niet in de koers zitten, rekenen de koers om. Wat onzeker is, blijft per jaar open:
`onzeker` noemt de soort en zo nodig de splitsing. De analyse maakt daar tekst van.

`voor` geeft bij dezelfde slotkoers de winst van het boekjaar ervoor. Daar kan een splitsing tussen de twee jaren al in de
koers zitten en nog niet in de winst; die rekent de koers dan terug naar de aandelenbasis van de winst. Zijn de
aandelen tussen die twee jaareinden mogelijk vervangen, dan kan dat in een verhouding zijn die geen splitsingslijst noemt.
Alleen hetzelfde of een klein herzien bedrag in het volgende verslag bewijst dan dat koers en winst op dezelfde basis staan.

`nu` zegt per bedrag welke splitsingen het op de aandelenbasis van de laatste koers brengen. Meldt een volgend verslag over
dezelfde jaren alleen andere bedragen die geen splitsing verklaart, zoals na bonusaandelen, dan is die basis onzeker voor
elk bedrag uit het eerdere verslag en alle verslagen daarvoor. Een kleine herziening (`_KLEIN`) maakt niets onzeker; het bedrag uit
het eerdere verslag blijft tellen en `herzien` noemt het latere.

`jaarwinsten` geeft van elk jaarverslag in de levering hetzelfde gekozen bedrag met zijn `nu` en de dag waarop het bekend was. Alleen daar
tellen ook de SEC-jaarverslagen van vóór het eerste ESEF-verslag mee (`voor_esef`).
"""

from datetime import date, timedelta
from decimal import Decimal
from itertools import combinations

from ..aandelensoort import voor_soort
from ..boekjaren import PRIJSJAREN
from . import koersreeks
from .lezers.prijs import slotkoersen

# Zo lang voor het boekjaareinde kan de laatste handelsdag liggen, ook rond feestdagen.
_LAATSTE_DAG = timedelta(days=7)
# Alleen over een splitsing onzeker: dan telt per boekjaar of koers en winst op dezelfde basis staan.
_ALLEEN_SPLITSING = ("splitsing", "splitsingshistorie")
# Tot deze verhouding is een ander bedrag over hetzelfde jaar een kleine herziening. Een kleinste splitsing of bonusuitgifte bestaat
# niet, maar een gemiste wijziging onder deze grens verschuift winst en koers / winst ook minder dan 1%.
_KLEIN = Decimal("1.01")


def normaliseer(reeks, dagen, deler, begin, grenzen, splitsingen, wisselkoersen):
    """De laatste boekjaren, oudste eerst. `wisselkoersen(valuta)` geeft het bewaarde bestand voor die winstvaluta."""
    verslagen = sorted(((reeks or {}).get("per_aandeel") or {}).get("verslagen", ()), key=lambda v: v["eind"])
    if not verslagen:
        return []
    winsten = Winsten(verslagen, splitsingen.get("lijst", []))
    gemist = {b["boekjaar"]: _niet_opgehaald(b) for b in _onbereikbaar(reeks)}
    gemeld = _vervangdag(reeks)
    naar_nu = _omrekening(reeks, winsten, dagen, begin, grenzen, splitsingen)

    uit = []
    for jaar in range(verslagen[-1]["boekjaar"] - PRIJSJAREN + 1, verslagen[-1]["boekjaar"] + 1):
        eind, bedragen, reden = winsten.jaar(jaar)
        if eind is None:
            uit.append({"jaar": jaar, "reden": gemist.get(jaar, reden)})
            continue
        koers = _koers(dagen, deler, eind, begin, grenzen)
        vorig_eind, eerdere, geen = winsten.jaar(jaar - 1)
        if vorig_eind and "datum" in koers and (wissel := _vervanging(vorig_eind, koers["datum"], gemeld, begin, grenzen)):
            eerdere = {soort: b if b["bevestigd"] or b["verslag"] >= jaar else {**b, "onzeker": wissel} for soort, b in eerdere.items()}
        uit.append({"jaar": jaar, "eind": eind, "koers": koers, **({"reden": reden} if reden else {}), "bedragen": {
            soort: {**_op_basis(b, koers, dagen, splitsingen, wisselkoersen),
                    "nu": naar_nu(b, winsten.bron(jaar), soort)}
            for soort, b in bedragen.items()},
            "voor": {"jaar": jaar - 1, **({"reden": gemist.get(jaar - 1, geen)} if geen else {}), "bedragen": {
                soort: _op_basis(b, koers, dagen, splitsingen, wisselkoersen, terug=True) for soort, b in eerdere.items()}}})
    return uit


def jaarwinsten(reeks, dagen, begin, grenzen, splitsingen):
    """Per boekjaar met een aantoonbaar bekend jaarverslag, oudste eerst: dezelfde keuze als hierboven, met in `nu` de weg naar de
    aandelenbasis van de koerslijn. `bekend` is de dag van het pakket dat het gekozen bedrag meldde; een latere bevestiging verschuift
    die niet. `bekend` van het jaar is de eerste aantoonbare dag van een verslag over dat jaar, ook zonder winst of als het niet op te halen was:
    vanaf die dag telt geen ouder jaar meer. Eerder dan het gekozen bedrag betekent dat de winst daartussen openstaat."""
    verslagen = sorted(((reeks or {}).get("per_aandeel") or {}).get("verslagen", ()), key=lambda v: v["eind"])
    if verslagen:
        verslagen = [v for v in _voor_esef(reeks).get("verslagen", ()) if v["eind"] < verslagen[0]["eind"]] + verslagen
    winsten = Winsten(verslagen, splitsingen.get("lijst", []))
    naar_nu = _omrekening(reeks, winsten, dagen, begin, grenzen, splitsingen)
    gemist = {}
    for b in _zonder_winst(reeks):
        gemist.setdefault(b["boekjaar"], []).append(b)
    uit = {jaar: {"jaar": jaar, "eind": b[0]["eind"], "reden": _zonder(b), "bekend": _bekend(b)} for jaar, b in gemist.items()}
    for jaar in {v["boekjaar"] for v in verslagen}:
        bron = winsten.bron(jaar)
        if bekend := _bekend([*verslagen[bron]["versies"], *gemist.get(jaar, ())]):
            eind, bedragen, reden = winsten.uit(bron, jaar)
            uit[jaar] = {"jaar": jaar, "eind": eind or verslagen[bron]["eind"], "bekend": bekend, **({"reden": reden} if reden else {}),
                         "bedragen": {soort: {**b, "nu": naar_nu(b, bron, soort)} for soort, b in bedragen.items()}}
    return [uit[jaar] for jaar in sorted(uit)]


def bekende_verslagen(reeks):
    """Elk jaarverslag dat deze reeks aantoonbaar kent, met zijn boekjaar en eerste dag, ook zonder winst."""
    verslagen = ((reeks or {}).get("per_aandeel") or {}).get("verslagen", ())
    return [{"boekjaar": v["boekjaar"], "eind": v["eind"], **{k: w[k] for k in ("bekend_op", "bekend_soort", "referentie") if k in w}}
            for v in (*_voor_esef(reeks).get("verslagen", ()), *verslagen) for w in v["versies"] if "bekend_op" in w] + _zonder_winst(reeks)


def _zonder_winst(reeks):
    return [*_onbereikbaar(reeks), *((reeks or {}).get("per_aandeel") or {}).get("zonder_winst", ()), *_voor_esef(reeks).get("bekend", ())]


def _voor_esef(reeks):
    return ((reeks or {}).get("per_aandeel") or {}).get("voor_esef") or {}


def _zonder(opgaven):
    """Waarom een bekend jaarverslag geen winst geeft."""
    if gemist := next((b for b in opgaven if b.get("soort") == "jaarverslag"), None):
        return _niet_opgehaald(gemist)
    if reden := next((b["reden"] for b in opgaven if "reden" in b), None):
        return reden
    return f"Er is een jaarverslag over {opgaven[0]['boekjaar']}, maar de gebruikte levering bevat zijn winst per aandeel nog niet."


def _onbereikbaar(reeks):
    return [b for b in (reeks or {}).get("onbereikbaar", ()) if b["soort"] == "jaarverslag"]


def _niet_opgehaald(b):
    return f"Het jaarverslag over {b['boekjaar']} is gepubliceerd, maar was niet op te halen."


def _bekend(opgaven):
    """De eerste dag waarop een van deze opgaven aantoonbaar bekend was, met waar die dag vandaan komt, of None.

    Jaarcijfers van een eerdere versie noemen niet waar de dag vandaan komt (`bekend`), of van een pakket dat niet op te halen was
    helemaal geen dag (`onbekend`). Dan geldt het boekjaareinde als vroegst mogelijke dag, zodat daarna geen ouder jaar doortelt."""
    dagen = [(o["bekend_op"], o.get("bekend_soort") or ("indiening" if o.get("soort") == "SEC" else "bekend")) if o.get("bekend_op")
             else (o["eind"], "onbekend") for o in opgaven if o.get("bekend_op") or "eind" in o]
    op, soort = min(dagen, default=(None, None))
    return op and {"op": op, "soort": soort}


def _vervangdag(reeks):
    return (((reeks or {}).get("per_aandeel") or {}).get("vervanging") or {}).get("datum")


def _omrekening(reeks, winsten, dagen, begin, grenzen, splitsingen):
    """Hoe een bedrag uit verslag `bron` op de aandelenbasis van de laatste koers komt, of wat daaraan onzeker is."""
    gemeld, dag = _vervangdag(reeks), max(dagen, default=splitsingen.get("tot"))

    def vervangen(na, tot):
        # Na het laatste verslag kan geen vergelijkend cijfer meer uitsluitsel geven. Alleen een nieuwe notering bewijst dan geen vervanging.
        aanwijzingen = [g for g in (begin, *grenzen) if tot or g["soort"] != "beurs"]
        return _vervanging(na, tot or dag or na, gemeld, {}, aanwijzingen)

    return lambda bedrag, bron, soort: _naar_nu(bedrag, winsten.breuk(bron, soort, vervangen), dag, dagen, splitsingen)


def tussentijds(reeks, dagen, deler, splitsingen):
    """De aandelenbasis van het tussentijdse bericht bij de jaarwinst: per soort de splitsingen die het bericht wel en de
    jaarwinst niet bevat, en de laatste koers op de basis van het bericht. Wat onzeker is, staat er met zijn soort."""
    aandeel = (reeks or {}).get("per_aandeel") or {}
    bericht = (aandeel.get("tussentijds") or {}).get("bericht")
    if not bericht or "jaren" not in aandeel["winst"]:
        return None
    lijst, bekend = splitsingen.get("lijst", []), bericht["bekend_op"]
    if "reden" in splitsingen or splitsingen["tot"] < bekend:
        onzeker = {"onzeker": {"soort": "splitsingshistorie", "tot": splitsingen.get("tot")}}
        return {"jaar": dict.fromkeys(aandeel["winst"]["jaren"][0]["bedragen"], onzeker), "koers": onzeker}
    laag, hoog = (sum(s["datum"] <= dag for s in lijst) for dag in (bericht["eind"], bekend))
    basis = laag if laag == hoog else _verwerkt_door_sec(lijst[laag:hoog], hoog, bekend)
    winsten = Winsten(sorted(aandeel["verslagen"], key=lambda v: v["eind"]), lijst).jaar(aandeel["winst"]["boekjaar"])[1]

    def omrekening(soort):
        van = winsten.get(soort, {}).get("basis")
        if van is None or basis is None or van > basis:
            open_ = next((s for s in reversed(lijst) if s["datum"] <= bekend), None)
            return {"onzeker": {"soort": "winst", **open_} if open_ else {"soort": "splitsingshistorie", "tot": None}}
        if dubbel := next((s for s in lijst[van:basis] if s.get("meerduidig")), None):
            return {"onzeker": {"soort": "koers", "verwerkt": None, **dubbel}}
        return {"splitsingen": lijst[van:basis]}

    uit = {"jaar": {soort: omrekening(soort) for soort in aandeel["winst"]["jaren"][0]["bedragen"]}}
    if dagen:
        dag = max(dagen)
        op_basis = _op_basis({"waarde": "", "valuta": None, "basis": basis, "bekend_op": bekend},
                             {"datum": dag, "waarde": str(dagen[dag][0] / deler)}, dagen, splitsingen, lambda _: None, terug=True)
        uit["koers"] = {k: op_basis[k] for k in ("onzeker", "splitsingen") if k in op_basis}
    return uit


def _verwerkt_door_sec(splitsingen, hoog, bekend_op):
    """Een SEC-verslag van na een splitsing verwerkt haar; op de dag van de splitsing zelf is dat onzeker."""
    return None if any(s["datum"] == bekend_op for s in splitsingen) else hoog


def _vervanging(na, tot, gemeld, begin, grenzen):
    """De aanwijzing dat de aandelen na dag `na` en tot en met dag `tot` zijn vervangen, of None.

    Een vervanging die het jaarverslag meldt, telt ook als de notering al eerder begon: een begindatum bewijst niet dat de
    aandelenbasis daarna gelijk bleef. Zonder melding telt een begin of onderbreking van de koersreeks in die periode."""
    if gemeld and na < gemeld <= tot:
        return {"soort": "vervanging", "gemeld": gemeld}
    dagen = [g["vanaf"] for g in (begin, *grenzen) if "vanaf" in g and g["soort"] not in _ALLEEN_SPLITSING and na < g["vanaf"] <= tot]
    return {"soort": "vervanging", "vanaf": max(dagen)} if dagen else None


class Winsten:
    """De winst per aandeel per boekjaar en soort uit alle versies van alle jaarverslagen."""

    def __init__(self, verslagen, splitsingen):
        self.verslagen, self.splitsingen = verslagen, splitsingen
        self.versies = [[v for v in verslag["versies"] if "jaren" in v] for verslag in verslagen]
        alle = [(i, v) for i, versies in enumerate(self.versies) for v in versies]
        self.datums = {id(v): self._volgens_datums(i, v) for i, v in alle}
        self.basis = {id(v): self._aandelenbasis(i, v, self.datums, alle) for i, v in alle}
        # Melden versies hetzelfde, dan telt een bekende aandelenbasis eerst, los van de volgorde waarin zij binnenkwamen.
        for versies in self.versies:
            versies.sort(key=lambda v: (self.basis[id(v)] is None, self.basis[id(v)] or 0, v["bekend_op"], v["referentie"]))

    def bron(self, jaar):
        """Het verslag waaruit het bedrag over dit jaar komt: dat over het jaar zelf, anders het eerste latere dat het noemt."""
        return next((i for i in range(len(self.verslagen) - 1, -1, -1) if self.verslagen[i]["boekjaar"] == jaar), self._volgende(-1, jaar))

    def jaar(self, jaar):
        """(einddatum, bedrag per soort, reden als het verslag zelf geen bedrag meldt)."""
        return self.uit(self.bron(jaar), jaar)

    def bruikbaar(self, jaar, soort):
        """Het verslag met het eerste bruikbare bedrag over dit jaar: het eigen verslag, anders een later dat het jaar als vergelijkend
        cijfer meldt. Spreken twee verslagen elkaar tegen, zoals bij een mogelijke schaalfout, dan beslist een later verslag dat niet."""
        eigen = self.bron(jaar)
        for i in range(len(self.verslagen) if eigen is None else eigen, len(self.verslagen)):
            if opgaven := self._opgaven(i, jaar, soort):
                if self._kies(i, jaar, soort)[1] is not None:
                    return i
                if self._eensluidend(opgaven):
                    break
        return eigen

    def uit(self, bron, jaar):
        """Hetzelfde als `jaar`, uit verslag `bron`."""
        if bron is not None and not self.versies[bron]:
            return self.verslagen[bron]["eind"], {}, self.verslagen[bron]["versies"][0]["reden"]
        if bron is None or not (gemeld := [j for v in self.versies[bron] for j in v["jaren"] if j["jaar"] == jaar]):
            return None, {}, f"Geen jaarverslag met winst per aandeel over {jaar}."
        bedragen = {}
        for soort in dict.fromkeys(s for j in gemeld for s in j["bedragen"]):
            versie, waarde, reden = self._kies(bron, jaar, soort)
            versie = versie or self._opgaven(bron, jaar, soort)[0][0]
            bedragen[soort] = {
                "waarde": None if waarde is None else str(waarde), **({"reden": reden} if reden else {}), "valuta": versie["valuta"],
                "voortgezet": versie["voortgezet"], "verslag": self.verslagen[bron]["boekjaar"],
                "feit": self._bedrag(versie, jaar, soort).get("feit"), "bekend_op": versie["bekend_op"],
                "bekend": None if waarde is None else _bekend([
                    o for v, w in self._opgaven(bron, jaar, soort) if self._gelijk((v, w), (versie, waarde))
                    for o in (v, *(e for e in v.get("eerder_bekend", ()) if jaar in e["jaren"]))]),
                "basis": self.basis[id(versie)], "bevestigd": waarde is not None and self._bevestigd(bron, jaar, soort, (versie, waarde)),
                **({"herzien": herzien} if waarde is not None and (herzien := self._herzien(bron, jaar, soort, (versie, waarde))) else {})}
        return gemeld[0]["eind"], bedragen, None

    @staticmethod
    def _bedrag(versie, jaar, soort):
        return next((b for j in versie["jaren"] if j["jaar"] == jaar and (b := voor_soort(j["bedragen"], soort))), {})

    def _opgaven(self, i, jaar, soort):
        """Elke versie van dit verslag met haar bedrag over het jaar, of None als zij zichzelf tegenspreekt."""
        return [(v, None if b["waarde"] is None else Decimal(b["waarde"])) for v in self.versies[i] if (b := self._bedrag(v, jaar, soort))]

    def _volgende(self, i, jaar, soort=None):
        return next((n for n in range(i + 1, len(self.versies)) if self.verslagen[n]["boekjaar"] > jaar and any(
            j["jaar"] == jaar and (soort is None or voor_soort(j["bedragen"], soort)) for v in self.versies[n] for j in v["jaren"])), None)

    def _bevestigd(self, i, jaar, soort, opgave):
        """Of het verslag na verslag `i` over dit jaar hetzelfde of een klein herzien bedrag meldt, een splitsing daargelaten."""
        volgende = self._volgende(i, jaar, soort)
        if volgende is None:
            return False
        versie, waarde, _ = self._kies(volgende, jaar, soort)
        return waarde is not None and (self._gelijk(opgave, (versie, waarde)) or self.klein_herzien(self.paren(i, volgende, soort), 1))

    def _herzien(self, i, jaar, soort, opgave):
        """Het andere bedrag dat het volgende verslag over dit jaar onder hetzelfde begrip meldt, een splitsing daargelaten, of None."""
        volgende = self._volgende(i, jaar, soort)
        versie, waarde, _ = self._kies(volgende, jaar, soort) if volgende is not None else (None, None, None)
        if waarde is None or self._gelijk(opgave, (versie, waarde)) or any(opgave[0][k] != versie[k] for k in ("valuta", "voortgezet")):
            return None
        van, tot = self.basis[id(opgave[0])], self.basis[id(versie)]
        return None if None in (van, tot) else {"verslag": self.verslagen[volgende]["boekjaar"], "waarde": str(waarde),
                                                **({"na_splitsing": True} if van != tot else {})}

    def breuk(self, i, soort, vervangen):
        """De laatste onverklaarde wijziging van de aandelenbasis na verslag `i`, of None."""
        n, reden = self.stap(i, soort, vervangen)
        return (self.breuk(n, soort, vervangen) if n < len(self.verslagen) else None) or reden

    def stap(self, i, soort, vervangen):
        """(verslag, reden): het eerste latere verslag met een gedeeld jaar, anders het volgende, en waarom de aandelenbasis tot daar
        niet aantoonbaar gelijk bleef, of None.

        Een wijziging raakt elk vergelijkend cijfer. De bedragen in het volgende verslag met een gedeeld jaar bewijzen dus samen of
        de basis gelijk bleef (`bewezen`). Zonder gedeeld jaar telt alleen een aanwijzing volgens `vervangen(na, tot)` dat aandelen zijn vervangen."""
        gedeeld = ((n, paren) for n in range(i + 1, len(self.verslagen)) if (paren := self.paren(i, n, soort)))
        n, paren = next(gedeeld, (i + 1, []))
        if self.bewezen(paren):
            return n, None
        if paren:
            # Een gelijk bedrag dat de wijziging niet uitsluit, is niet het bedrag dat haar laat zien.
            jaar, (_, van), (versie, naar) = next((p for p in paren if not self._past(p, 1)), paren[0])
            return n, {"soort": "vergelijking", "verslag": self.verslagen[n]["boekjaar"], "jaar": jaar, "van": str(van),
                       "naar": str(naar), "valuta": versie["valuta"]}
        return n, vervangen(self.verslagen[i]["eind"], self.verslagen[n]["eind"] if n < len(self.verslagen) else None)

    def paren(self, i, n, soort):
        """De `gedeelde` opgaven waaruit een verhouding volgt. Nul en een tegenstrijdige opgave zeggen daarover niets."""
        return [p for p in self.gedeeld(i, n, soort) if p[1][1] and p[2][1]]

    def gedeeld(self, i, n, soort):
        """(jaar, opgave, opgave) voor elk jaar waarover beide verslagen onder hetzelfde begrip iets melden; None is tegenstrijdig."""
        jaren = dict.fromkeys(j["jaar"] for versie in self.versies[i] for j in versie["jaren"])
        return [(jaar, (a, x), (b, y)) for jaar in jaren for a, x in self._opgaven(i, jaar, soort) for b, y in self._opgaven(n, jaar, soort)
                if (a["valuta"], a["voortgezet"]) == (b["valuta"], b["voortgezet"])]

    def bewezen(self, paren, verhouding=1, andere=()):
        """Of de bedragen over gedeelde jaren samen bewijzen dat één aandeel er tussen beide verslagen `verhouding` werd, boven op de
        bekende splitsingen. Eén passend bedrag volstaat niet: 0,01 blijft na een halvering afgerond 0,01. Elke andere verklaring moet
        met een passend bedrag in strijd zijn: de `andere` verhoudingen en wat een niet passend bedrag zelf aanwijst. Is die uitgesloten,
        dan is het niet passende bedrag herzien. Een afwijking binnen de afronding wijst niets anders aan. Zonder passend bedrag volstaat
        een kleine herziening."""
        if self.klein_herzien(paren, verhouding):
            return True
        passend = [p for p in paren if self._past(p, verhouding)]
        wijst_op = [x / y / f for p in paren if not self._past(p, verhouding, ruim=True) for (_, x), (_, y) in [p[1:]] if x * y > 0 for f in self._factoren(p)]
        return bool(passend) and all(any(not self._past(p, ander, ruim=True) for p in passend) for ander in [*andere, *wijst_op] if ander != verhouding)

    def verschilt(self, paren):
        """Of een van de paren ook binnen de afronding geen kleine herziening kan zijn."""
        return not all(_wijkt_klein_af(x, y, f) for p in paren for (_, x), (_, y) in [p[1:]] for f in self._factoren(p))

    def klein_herzien(self, paren, verhouding=1):
        """Of elk bedrag hooguit een kleine herziening kan zijn en de bedragen samen elke grotere wijziging uitsluiten. Een wijziging van de
        aandelenbasis raakt alle jaren gelijk: alleen een verhouding die binnen de afronding van elk paar valt, blijft dus mogelijk."""
        if not paren or any(len(self._factoren(p)) > 1 for p in paren):
            return False
        opgaven = [(x, y, f * verhouding) for p in paren for (_, x), (_, y) in [p[1:]] for f in self._factoren(p)]
        if not all(_wijkt_klein_af(*o) for o in opgaven):
            return False
        lagen, hogen = zip(*(_grenzen(*o) for o in opgaven))
        return min(hogen) < _KLEIN and max(lagen) > 1 / _KLEIN

    def _past(self, paar, verhouding, ruim=False):
        """Of beide bedragen aansluiten op een aandelenbasis die voor elke versie mogelijk is; `ruim`: altijd binnen de afronding."""
        _, (_, x), (_, y) = paar
        return any((sluit_aan if ruim else self._zelfde)(x, y, f * verhouding) for f in self._factoren(paar))

    def _factoren(self, paar):
        _, (a, _), (b, _) = paar
        return {self._factor(van, tot) for van in self._mogelijk(a) for tot in self._mogelijk(b)}

    def _mogelijk(self, versie):
        laag, hoog = self.datums[id(versie)]
        basis = self.basis[id(versie)]
        return range(laag, hoog + 1) if basis is None else (basis,)

    def _kies(self, i, jaar, soort):
        """(versie, bedrag, reden): het bedrag dat verslag `i` over dit jaar meldt, getoetst aan het volgende verslag."""
        opgaven, volgende = self._opgaven(i, jaar, soort), self._volgende(i, jaar, soort)
        if any(waarde is None for _, waarde in opgaven):
            return None, None, "De publicatie meldt tegenstrijdige bedragen per aandeel."
        later, bevestigd = [], None
        if volgende is not None:
            versie, waarde, _ = self._kies(volgende, jaar, soort)
            later = [(versie, waarde)] if waarde is not None else self._opgaven(volgende, jaar, soort)
            bevestigd = later[0] if waarde is not None else None
        verslag = f"het jaarverslag over {self.verslagen[i]['boekjaar']}"
        if not self._eensluidend(opgaven):
            passend = [o for o in opgaven if bevestigd and self._gelijk(o, bevestigd)]
            # Na omrekening voor een splitsing kunnen beide bedragen binnen de afronding passen; dan is er geen uitsluitsel.
            if not passend or not self._eensluidend(passend):
                bedragen = " en ".join(dict.fromkeys(_getoond(v, w) for v, w in opgaven))
                slot = "Het volgende verslag geeft geen uitsluitsel." if volgende is not None else "Een volgend verslag ontbreekt nog."
                return None, None, f"Twee versies van {verslag} melden {bedragen} per aandeel. {slot}"
            return *passend[0], None
        for ander in later:
            if ander[1] is not None and self._schaalfout(opgaven[0], ander):
                return None, None, (f"Mogelijke schaalfout: {verslag} meldt {_getoond(*opgaven[0])} per aandeel, het verslag "
                                    f"over {self.verslagen[volgende]['boekjaar']} {_getoond(*ander)} op dezelfde aandelenbasis.")
        return *opgaven[0], None

    def _factor(self, van, tot):
        """Hoeveel nieuwe aandelen één aandeel op basis `van` op basis `tot` is."""
        nieuw = oud = Decimal(1)
        for s in self.splitsingen[min(van, tot):max(van, tot)]:
            nieuw, oud = nieuw * Decimal(s["nieuw"]), oud * Decimal(s["oud"])
        return nieuw / oud if van <= tot else oud / nieuw

    def _eensluidend(self, opgaven):
        return all(self._gelijk(een, ander) for een, ander in combinations(opgaven, 2))

    def _gelijk(self, een, ander):
        """Hetzelfde begrip en hetzelfde bedrag. Op dezelfde aandelenbasis telt elk verschil; alleen een omrekening voor een
        splitsing krijgt afrondingsruimte."""
        (a, x), (b, y) = een, ander
        if (a["valuta"], a["voortgezet"]) != (b["valuta"], b["voortgezet"]) or None in (x, y):
            return False
        van, tot = self.basis[id(a)], self.basis[id(b)]
        return self._zelfde(x, y, 1 if None in (van, tot) else self._factor(van, tot))

    @staticmethod
    def _zelfde(x, y, factor):
        return x == y if factor == 1 else sluit_aan(x, y, factor)

    def _schaalfout(self, een, ander):
        """Een verschil van een macht van tien dat geen splitsing verklaart. Een herziening of bonusaandeel wijkt kleiner af."""
        (a, x), (b, y) = een, ander
        van, tot = self.basis[id(a)], self.basis[id(b)]
        if a["valuta"] != b["valuta"] or None in (van, tot) or x * y <= 0:
            return False
        orde = (x / self._factor(van, tot) / y).log10()
        return round(orde) != 0 and abs(orde - round(orde)) < Decimal("0.05")

    def _volgens_datums(self, i, versie):
        """(laagste, hoogste) aantal splitsingen in de bedragen: tot het verslageinde zeker, na publicatie zeker niet.
        Stond een bedrag gelijk in een eerdere indiening, dan telt haar dag: één versie staat op één aandelenbasis."""
        bekend = min([versie["bekend_op"], *(e["bekend_op"] for e in versie.get("eerder_bekend", ()))])
        return tuple(sum(s["datum"] <= dag for s in self.splitsingen) for dag in (self.verslagen[i]["eind"], bekend))

    def _aandelenbasis(self, i, versie, datums, alle):
        """Hoeveel splitsingen de bedragen van deze versie bevatten, of None.

        Alleen over splitsingen tussen het verslageinde en de publicatie is twijfel mogelijk. Daar gaan vergelijkende cijfers
        voor op datums, maar alleen als er één basis past, met voor elke basis dezelfde afrondingsruimte. Past er geen, dan telt een
        basis waarop het bedrag klein herzien kan zijn. Een latere splitsing
        kon er nog niet in zitten, ook als een herzien bedrag daar toevallig bij past."""
        laag, hoog = datums[id(versie)]
        if laag == hoog:
            return laag
        gevonden = {"eerder": set(), "later": set()}
        for n, ander in alle:
            zeker, bovengrens = datums[id(ander)]
            if n == i or zeker != bovengrens or (ander["valuta"], ander["voortgezet"]) != (versie["valuta"], versie["voortgezet"]):
                continue
            for j in versie["jaren"]:
                for soort, b in j["bedragen"].items():
                    x, y = b["waarde"], self._bedrag(ander, j["jaar"], soort).get("waarde")
                    bases = [(k, (Decimal(x), Decimal(y), self._factor(k, zeker))) for k in range(laag, hoog + 1)] if x and y else []
                    passend = [k for k, o in bases if sluit_aan(*o)] or [k for k, o in bases if _wijkt_klein_af(*o)]
                    if len(passend) == 1:
                        gevonden["eerder" if n < i else "later"].add(passend[0])
        eerder, later = (next(iter(g)) if len(g) == 1 else None for g in gevonden.values())
        # Bij SEC verwerkt een verslag van na de splitsing haar ook. Bij ESEF bewijst een latere registratie dat niet.
        datum = _verwerkt_door_sec(self.splitsingen[laag:hoog], hoog, versie["bekend_op"]) if versie["soort"] == "SEC" else None
        if eerder is not None and later is not None and eerder != later:
            return None
        return next((basis for basis in (eerder, later) if basis is not None), datum)


def sluit_aan(x, y, factor):
    """Of x gedeeld door de splitsingsfactor y geeft, met de afronding van beide. Een weggelaten nul maakt niet ruimer."""
    return abs(x / factor - y) <= _marge(y) + _marge(x) / factor


def _marge(getal):
    return Decimal("0.5").scaleb(min(getal.as_tuple().exponent, -2))


def _grenzen(x, y, factor):
    """De kleinste en grootste verhouding tussen x en y die hun afronding toelaat, naast de splitsingsfactor."""
    return (abs(x) - _marge(x)) / (abs(y) + _marge(y)) / factor, (abs(x) + _marge(x)) / (abs(y) - _marge(y)) / factor


def _wijkt_klein_af(x, y, factor):
    """Of y, op de splitsingsfactor en de afronding na, hooguit een kleine herziening van x kan zijn. Een bedrag dat tot nul kan
    zijn afgerond of van teken wisselt, bewijst dat niet."""
    if x * y <= 0 or abs(y) <= _marge(y):
        return False
    laag, hoog = _grenzen(x, y, factor)
    return laag < _KLEIN and hoog > 1 / _KLEIN


def _getoond(versie, waarde):
    return f"{waarde} {versie['valuta']}".translate(str.maketrans(".", ","))


def _koers(dagen, deler, eind, begin, grenzen):
    """De geleverde slotkoers van de laatste handelsdag tot en met het boekjaareinde, binnen de grenzen van het koersverloop."""
    dag = max((d for d in dagen if d <= eind), default=None)
    if "vanaf" in begin and (dag or eind) < begin["vanaf"]:
        return {"grens": {"soort": begin["soort"], "vanaf": begin["vanaf"]}}
    grens = max((g for g in grenzen if g["soort"] not in _ALLEEN_SPLITSING), key=lambda g: g["vanaf"], default=None)
    if grens and (dag or eind) < grens["vanaf"]:
        return {"grens": grens}
    # Reikt de reeks niet verder dan het boekjaareinde, dan kan een latere handelsdag nog ontbreken.
    if dag is None or date.fromisoformat(eind) - date.fromisoformat(dag) > _LAATSTE_DAG or (dag != eind and max(dagen) < eind):
        return {"grens": {"soort": "ontbreekt"}}
    return {"datum": dag, "waarde": str(dagen[dag][0] / deler), "bronwaarde": str(dagen[dag][0])}


def _onzeker(bedrag, dag, splitsingen):
    """Waarom de aandelenbasis van dit bedrag zelf niet vaststaat, of None."""
    if "reden" in splitsingen or splitsingen["tot"] < max(bedrag["bekend_op"], dag):
        return {"soort": "splitsingshistorie", "tot": splitsingen.get("tot")}
    if bedrag["basis"] is None:
        # De laatste splitsing tot en met de bekendmaking valt altijd in de onzekere periode.
        return {"soort": "winst", **next(s for s in reversed(splitsingen["lijst"]) if s["datum"] <= bedrag["bekend_op"])}
    return None


def _naar_nu(bedrag, breuk, dag, dagen, splitsingen):
    """De splitsingen die dit bedrag op de aandelenbasis van dag `dag` brengen, of wat daaraan onzeker is."""
    if bedrag["waarde"] is None:
        return {}
    if onzeker := _onzeker(bedrag, dag, splitsingen) or breuk:
        return {"onzeker": onzeker}
    lijst, basis = splitsingen["lijst"], bedrag["basis"]
    nu = sum(s["datum"] <= dag for s in lijst)
    stappen = lijst[basis:nu] or [{**s, "terug": True} for s in lijst[nu:basis]]
    # Spreken koers en correctie elkaar bij een splitsing tegen, dan staat ook haar verhouding niet vast.
    tegenspraak = next((s for s in stappen if koersreeks.verwerkt(dagen, s) is None), None)
    return {"onzeker": {"soort": "koers", "verwerkt": None, **tegenspraak}} if tegenspraak else {"splitsingen": stappen}


def _op_basis(bedrag, koers, dagen, splitsingen, wisselkoersen, terug=False):
    """Het bedrag met de koers op dezelfde aandelenbasis en de wisselkoers van die dag, of wat daaraan onzeker is.

    Met `terug` rekent ook een splitsing om die al in de koers en nog niet in de winst zit; anders blijft het jaar dan open."""
    if "datum" not in koers or bedrag["waarde"] is None or "onzeker" in bedrag:
        return bedrag
    if onzeker := _onzeker(bedrag, koers["datum"], splitsingen):
        return {**bedrag, "onzeker": onzeker}
    lijst, basis = splitsingen["lijst"], bedrag["basis"]
    waarde, toegepast = Decimal(koers["waarde"]), []
    for n, s in enumerate(lijst):
        in_winst, voorbij = n < basis, s["datum"] <= koers["datum"]
        if in_winst and voorbij:
            continue
        verwerkt = koersreeks.verwerkt(dagen, s)
        in_koers = voorbij or verwerkt
        if verwerkt is None or in_koers and not in_winst and not terug:
            return {**bedrag, "onzeker": {"soort": "koers", "verwerkt": verwerkt, **s}}
        if in_winst and not in_koers:
            waarde = waarde * Decimal(s["oud"]) / Decimal(s["nieuw"])
            toegepast.append(s)
        elif in_koers and not in_winst:
            waarde = waarde * Decimal(s["nieuw"]) / Decimal(s["oud"])
            toegepast.append({**s, "terug": True})
    uit = {**bedrag, "koers": str(waarde), "splitsingen": toegepast}
    if bestand := wisselkoersen(bedrag["valuta"]):
        dagkoers = slotkoersen(bestand.inhoud).get(koers["datum"])
        uit["wisselkoers"] = dagkoers and str(dagkoers)
    return uit
