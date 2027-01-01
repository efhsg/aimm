"""Wat de belegger volgens zijn eigen boekingen bezit: per rekening, samen, en in welke perioden.

Eén regel beslist of een boeking een rekening raakt: een beginpositie bevat alle mutaties in stukken tot en met het einde van haar dag.
Die tellen op die rekening niet nog eens mee, ook niet bij één kant van een overboeking of bij een splitsing. Vóór die dag is de stand van
die rekening onbekend; zonder beginpositie begint zij op nul. Geldbedragen raken nooit de stukken en houden hun eigen datum.

Rekent in breuken: na een samenvoeging van 3 naar 1 blijft een derde stuk precies een derde.
"""

from datetime import date
from decimal import Decimal, localcontext
from fractions import Fraction
from math import inf

from .kerncijfers import dagtekst
from .notatie import getal, opsomming

GELDSOORTEN = ("dividend", "dividendbelasting", "kosten")
BOEKINGSOORTEN = ("beginpositie", "koop", "verkoop", "splitsing", "overboeking", *GELDSOORTEN)
# Een splitsing geldt vóór de handel van haar dag, een beginpositie na alles op haar dag.
_RANG = {"splitsing": 0, "beginpositie": 2}
# Een splitsing of overboeking verwerkt een broker soms later; zoveel dagen kan zij van de bronregel afwijken.
DAGEN_MUTATIE = 10
# Hoger zodra dezelfde boekingen een andere uitkomst geven; een oudere vastgelegde uitkomst wordt dan opnieuw bepaald.
VERSIE = 12
# Waarom een stand ontbreekt als een bronregel nog openstaat.
OPEN_REGEL = "Een bronregel die ook dit aandeel kan raken, staat nog open."


def _dag(d):
    return dagtekst(d.isoformat())


def hoeveelheid(q):
    """Een aantal als decimaal getal en als breuk. Een breuk zonder einde krijgt genoeg cijfers om nooit nul te lijken."""
    with localcontext() as context:
        context.prec = 80
        waarde = Decimal(q.numerator) / q.denominator
        breuk = Fraction(waarde) != q
        if breuk:
            waarde = waarde.quantize(Decimal(1).scaleb(min(-6, waarde.adjusted() - 2)))
        tekst = f"{waarde:f}"
    tekst = tekst.rstrip("0").rstrip(".") if "." in tekst else tekst
    return {"waarde": tekst, "exact": str(q) if breuk else tekst}


def getekend(q):
    """Een mutatie of verschil: het teken apart van het aantal."""
    return {"teken": "+" if q > 0 else "-" if q < 0 else "", **hoeveelheid(abs(q))}


def _stuks(q):
    waarde, exact = hoeveelheid(q).values()
    heel, _, deel = waarde.partition(".")
    tekst = f"{int(heel):,}".replace(",", ".") + (f",{deel}" if deel else "")
    return f"{'≈ ' if '/' in exact else ''}{tekst} {'stuk' if q == 1 else 'stuks'}"


def _naam(rekeningen, id):
    r = rekeningen.get(id)
    return f"{r['broker']} · {r['naam']}" if r else "een onbekende rekening"


def _positief(waarde, nul=False):
    return waarde is not None and waarde.is_finite() and (waarde > 0 or nul and waarde == 0)


def _geldbedrag(waarde):
    """Een negatief bedrag boekt een eerder dividend, een eerdere inhouding of eerdere kosten terug."""
    return waarde is not None and waarde.is_finite() and waarde != 0


def _gebrek(b, rekeningen):
    """Wat er aan een boeking niet klopt, en of daardoor een stand openblijft."""
    def mist(wat):
        return f"ontbreekt {wat} of is dat niet te lezen."

    soort, geld = b["soort"], b["soort"] in GELDSOORTEN
    if soort not in BOEKINGSOORTEN:
        return mist("de soort"), True
    if b["datum"] is None:
        return mist("de datum"), not geld
    if soort != "splitsing" and b["rekening"] not in rekeningen:
        return mist("de rekening"), not geld
    if soort == "overboeking" and b["naar"] not in rekeningen:
        return mist("de ontvangende rekening"), True
    if soort == "overboeking" and b["naar"] == b["rekening"]:
        return f"is {_naam(rekeningen, b['naar'])} zowel de rekening van als naar. Kies een andere ontvangende rekening.", True
    if not geld and not (_positief(b["aantal"]) and _positief(b["deler"])):
        return mist("een geldig aantal"), True
    if geld or soort in ("koop", "verkoop"):
        if not (_geldbedrag(b["bedrag"]) if geld else _positief(b["bedrag"], nul=True)):
            return mist("een geldig bedrag" if geld else "een geldige prijs"), False
        if not b["valuta"]:
            return mist("de valuta"), False
        if not geld and not b["code"]:
            return mist("de notering"), False
    return None, False


def _orde(b):
    return b["datum"] or date.min, _RANG.get(b["soort"], 1), b["volgorde"] or 0, b["id"] or float("inf")  # nummer 0 is nieuw en komt dus achteraan


def _raakt(b):
    """De rekeningen waarvan deze boeking het aantal wijzigt. Een splitsing noemt er geen: die geldt voor alle."""
    return {"beginpositie": (b["rekening"],), "koop": (b["rekening"],), "verkoop": (b["rekening"],),
            "overboeking": (b["rekening"], b["naar"])}.get(b["soort"], ())


def _erbij(b, rekening):
    """Of een mutatie stukken op deze rekening brengt; anders gaan zij eraf. Alleen een overboeking heeft een ontvangende rekening."""
    return b["soort"] == "koop" or b["soort"] == "overboeking" and rekening == b["naar"]


def _na(b, rekening, stand):
    """De stand van een rekening na een boeking die daar meetelt."""
    q = Fraction(b["aantal"]) / Fraction(b["deler"])
    if b["soort"] == "splitsing":
        return stand * q
    if b["soort"] == "beginpositie":
        return q
    return stand + (q if _erbij(b, rekening) else -q)


class _Stand:
    """Wat er op een rekening staat: volgens alle leesbare boekingen (`stand`) en het deel dat bewezen is (`zeker`). Met `open` de reden waarom
    het geheel niet vaststaat.

    `eraf`: wat open bronregels er hoogstens af kunnen halen, elk als (dag, aantal in de bron, hoogste aantal in de stukken van nu). Het gaat pas van
    `bewezen` af als hun dag voorbij is, want tot dan kan het ook stukken betreffen die later die dag zijn gekocht of gesplitst."""

    def __init__(self, altijd_open=None):
        self.stand = self.bewezen = Fraction(0)
        self.open = altijd_open
        self.altijd_open = bool(altijd_open)
        self.tekort = None
        self.eraf = []

    @property
    def zeker(self):
        """Wat er minstens is, ook als elke mogelijke afname dit aandeel betreft."""
        return max(self.bewezen - sum((hoogstens for _, _, hoogstens in self.eraf), Fraction(0)), Fraction(0))

    @zeker.setter
    def zeker(self, waarde):
        self.bewezen = waarde

    def sluit_af(self, dag):
        """Trek de mogelijke afnames van vóór deze dag af. Zonder datum kan een afname nog altijd volgen."""
        voorbij = [e for e in self.eraf if e[0] and e[0] < dag]
        if voorbij:
            self.bewezen = max(self.bewezen - sum(hoogstens for _, _, hoogstens in voorbij), Fraction(0))
            self.eraf = [e for e in self.eraf if e not in voorbij]

    def splits(self, q):
        """Of een mogelijke afname in stukken van vóór of van na de splitsing telt, is niet bekend: het hoogste aantal geldt."""
        self.stand, self.bewezen = self.stand * q, self.bewezen * q
        self.eraf = [(dag, bron, max(hoogstens * q, bron)) for dag, bron, hoogstens in self.eraf]


def _hoogstens_eraf(punt):
    """Hoeveel stukken een open bronregel hoogstens van haar rekening haalt; oneindig als zij geen grens noemt. Een regel bij een bekend aandeel kan
    ook de boekingen zelf tegenspreken en begrenst dus niets. Zonder aandeel geldt haar eigen aantal. Ontbreekt dat, dan haalt alleen een regel die de bron
    zelf een koop noemt niets weg; een bedrag bewijst geen richting, want de kosten kunnen hoger zijn dan de opbrengst."""
    r = punt["regel"]
    if not r["isin"] and r["aantal"]:
        return max(-Fraction(r["aantal"]), Fraction(0))
    if not r["isin"] and r.get("richting") == "koop":
        return Fraction(0)
    return inf


class _Reeks:
    """De boekingen van één ISIN op volgorde. Elke rekening heeft een stand vanaf haar beginpositie (`na`) en daarnaast een voorgeschiedenis
    (`voor`) van wat al in die beginpositie zit. Voor beide geldt dezelfde voorwaarde: wat eraf gaat, moet er op die dag zijn. Of een boeking
    nog bij een beginpositie komt, doet daar niet toe.

    `open_punten`: bronregels die nog te controleren zijn en stukken kunnen wijzigen. Zij boeken niets, maar vanaf hun dag staat de stand van
    hun rekening niet vast, tenzij een beginpositie die dag al bevat."""

    def __init__(self, boekingen, rekeningen, open_punten=()):
        self.heropend = [p["id"] for p in open_punten if p.get("strijdig") and p["id"]]
        self.rekeningen = rekeningen
        self.boekingen = sorted(boekingen, key=_orde)
        self.fouten, self.gebreken, ongeldig = [], {}, []
        # Waarom een rekening bij elke boeking openstaat, en of ook het totaal openstaat door een fout die geen rekening raakt.
        self.altijd_open, self.alles_open = {}, False
        self.begin = {}
        for b in self.boekingen:
            wat, raakt_stand = _gebrek(b, rekeningen)
            if wat:
                moment = f" van {_dag(b['datum'])}" if b["datum"] else ""
                self.gebreken[b["id"]] = f"Bij een boeking{moment} {wat}"
                if raakt_stand:
                    ongeldig.append(b)
        self.ongeldig = {b["id"] for b in ongeldig}
        self.bruikbaar = [b for b in self.boekingen if b["id"] not in self.ongeldig]
        # Ook een rekening waarvan alleen een onleesbare boeking over is, hoort bij de registratie.
        self.met_stukken = [r for r in rekeningen if any(r in _raakt(b) or b["id"] in self.ongeldig and r in (b["rekening"], b["naar"]) for b in self.boekingen)]
        for b in self.bruikbaar:
            if b["soort"] != "beginpositie":
                continue
            if b["rekening"] in self.begin:
                self._sluit_uit(b, f"{self.naam(b['rekening'])} heeft al een beginpositie op {_dag(self.begin[b['rekening']]['datum'])}. Wijzig die.", [b["rekening"]])
            else:
                self.begin[b["rekening"]] = b
        # Het eerste open punt per rekening geeft de melding. Voor wat zeker is, telt elk punt.
        self.punten, self.alle_punten = {}, []
        for punt in sorted(open_punten, key=lambda p: p["vanaf"] or date.min):
            begin = self.begin.get(punt["rekening"])
            if not (begin and punt["vanaf"] and punt["vanaf"] <= begin["datum"]):
                self.punten.setdefault(punt["rekening"], punt)
                self.alle_punten.append(punt)
        self.met_stukken = [r for r in rekeningen if r in self.met_stukken or r in self.punten]
        for b in ongeldig:
            if self._op_moment(b):
                self._fout(b, self.gebreken[b["id"]], twijfel=True)
            else:
                self._sluit_uit(b, self.gebreken[b["id"]], self._treft(b))
        splitsdagen = set()
        for b in self.bruikbaar:
            if b["soort"] == "splitsing":
                if b["datum"] in splitsdagen:
                    self._sluit_uit(b, f"Op {_dag(b['datum'])} staat al een splitsing of samenvoeging. Die geldt voor alle rekeningen samen.", self.met_stukken)
                splitsdagen.add(b["datum"])
        if boekingen and not self.fouten and not any(b["soort"] in ("beginpositie", "koop") for b in self.bruikbaar):
            self._sluit_uit(self.boekingen[0], "Zonder beginpositie of aankoop hebben deze boekingen geen begin.", self.met_stukken)
        self.onbewezen, self.vaste_fouten = {}, self.fouten
        self._bepaal()
        # Pas als vaststaat welke leveringen bewezen zijn, is te zeggen of een beginpositie ze kan bevatten.
        if tegenspraak := [(self.begin[r], tekst, [r]) for r in self.begin if (tekst := self._past_niet(r))]:
            self.fouten = self.vaste_fouten
            for fout in tegenspraak:
                self._sluit_uit(*fout)
            self._bepaal()

    def _bepaal(self):
        """Een levering die niet bewezen is, maakt de ontvangst onzeker, en die weer wat daaruit is geleverd. De reeks onbewezen leveringen groeit
        alleen; de standen staan vast zodra er geen bij komt."""
        vorige = None
        while vorige != (vorige := (len(self.onbewezen), self.alles_open)):
            self.fouten = list(self.vaste_fouten)
            self._loop()
            self._toets_aansluiting()
            # Raakt een fout geen enkele rekening die AIMM kent, dan staat ook hun totaal niet vast, zelfs als dat nul lijkt.
            self.alles_open |= bool(self.fouten) and not any(s.open for s in self.na.values())

    def _fout(self, b, tekst, twijfel=False):
        """`twijfel`: het kan kloppen, maar is door een onleesbare boeking niet te bewijzen."""
        fout = {"boeking": b["id"], "tekst": tekst, "twijfel": twijfel}
        if fout not in self.fouten:
            self.fouten.append(fout)

    def _sluit_uit(self, b, tekst, rekeningen):
        """Een fout waardoor van deze rekeningen op geen enkel moment een stand vaststaat."""
        self._fout(b, tekst, twijfel=b["id"] in self.gebreken)
        for r in rekeningen:
            self.altijd_open.setdefault(r, tekst)

    def _treft(self, b):
        """De rekeningen die deze boeking kan raken. Is dat niet te lezen, dan kan het elke rekening zijn."""
        delen = _raakt(b)
        return delen if delen and all(r in self.rekeningen for r in delen) else self.met_stukken

    @staticmethod
    def _op_moment(b):
        """Of van een onleesbare boeking vaststaat vanaf wanneer zij een stand onzeker maakt. Vóór een beginpositie was die al onbekend."""
        return b["datum"] is not None and b["soort"] in BOEKINGSOORTEN and b["soort"] != "beginpositie"

    def naam(self, r):
        return _naam(self.rekeningen, r)

    def telt(self, b, r):
        """Of de boeking het aantal op deze rekening wijzigt, en dus niet al in haar beginpositie zit."""
        begin = self.begin.get(r)
        return begin is None or b["id"] == begin["id"] or b["datum"] > begin["datum"]

    def geschiedenis(self, r):
        """De boekingen die in de beginpositie van deze rekening zitten, met de splitsingen."""
        return [b for b in self.bruikbaar if not self.telt(b, r) and b["soort"] != "beginpositie" and (r in _raakt(b) or b["soort"] == "splitsing")]

    def _past_niet(self, r):
        """Waarom de beginpositie van deze rekening niet kan bevatten wat er door bewezen overboekingen al op stond."""
        zeker = Fraction(0)
        for b in self.geschiedenis(r):
            if b["soort"] != "koop" and not (_erbij(b, r) and b["id"] in self.onbewezen):
                zeker = max(_na(b, r, zeker), Fraction(0))
        begin = self.begin[r]
        if zeker <= (stand := _na(begin, r, None)):
            return None
        return (f"{self.naam(r)} ontving door overboeking {_stuks(zeker)} die in de beginpositie van {_dag(begin['datum'])} moeten zitten. "
                f"Die is {_stuks(stand)}. Zolang dat niet aansluit, blijven de standen zoals zij waren.")

    def _boek(self, b, r, telt):
        """Verwerk één kant van een leesbare boeking."""
        s, q = (self.na if telt else self.voor)[r], Fraction(b["aantal"]) / Fraction(b["deler"])
        if b["soort"] == "splitsing":
            s.splits(q)
        elif b["soort"] == "beginpositie":
            s.stand, s.zeker = q, Fraction(0) if s.altijd_open else q
        elif _erbij(b, r):
            s.stand += q
            if reden := self.onbewezen.get(b["id"]):
                s.open = s.open or reden["tekst"]
                if telt:
                    self._fout(b, **reden)
            elif not s.altijd_open:
                s.bewezen += q
        else:
            reden = None
            if s.stand < q and not s.open:
                reden = {"tekst": f"{self.naam(r)} komt op {_dag(b['datum'])} {_stuks(q - s.stand)} tekort. Op deze rekening {'is' if s.stand == 1 else 'zijn'} dan {_stuks(s.stand)}."}
                s.open = s.tekort = reden["tekst"]
                self.alles_open |= not telt
                self._fout(b, **reden)
            elif s.zeker < q:
                reden = self._niet_bewezen(b, s)
                if telt:
                    self._fout(b, **reden)
            if reden and b["soort"] == "overboeking":
                self.onbewezen.setdefault(b["id"], reden)
            s.stand, s.bewezen = s.stand - q, max(s.bewezen - q, Fraction(0))

    def _niet_bewezen(self, b, s):
        return {"tekst": f"Of {self.naam(b['rekening'])} op {_dag(b['datum'])} {_stuks(Fraction(b['aantal']) / Fraction(b['deler']))} had, staat niet vast. {s.open}", "twijfel": not s.tekort}

    def _toets_aansluiting(self):
        """Een levering die al in een beginpositie zit, bewijst pas een ontvangst elders als de voorgeschiedenis op die beginpositie uitkomt."""
        for b in self.bruikbaar:
            if b["soort"] != "overboeking" or self.telt(b, r := b["rekening"]) or b["id"] in self.onbewezen:
                continue
            s, begin = self.voor[r], self.begin[r]
            if s.open:
                self.onbewezen[b["id"]] = self._niet_bewezen(b, s)
            elif s.stand != (doel := _na(begin, r, None)):
                self.onbewezen[b["id"]] = {"tekst": f"De boekingen van {self.naam(r)} komen op {_dag(begin['datum'])} uit op {_stuks(s.stand)}, maar de beginpositie is {_stuks(doel)}. "
                                                    "Zolang dat niet aansluit, staat een overboeking vanaf die rekening niet vast en blijven de standen zoals zij waren."}

    def stand_op(self, r, dag):
        """De stand van een rekening aan het einde van een dag, of None als die onbekend is."""
        begin = self.begin.get(r)
        if begin and begin["datum"] > dag:
            return None
        stand = Fraction(0)
        for b in self.bruikbaar:
            if b["datum"] <= dag and (r in _raakt(b) or b["soort"] == "splitsing") and self.telt(b, r):
                stand = _na(b, r, stand)
        return stand

    def voorgeschiedenis(self, r):
        """Waar de boekingen van vóór de beginpositie op uitkomen, of None als er geen zijn."""
        begin, eerdere = self.begin[r], self.geschiedenis(r)
        if all(b["soort"] == "splitsing" for b in eerdere):
            return None
        s, doel = self.voor[r], _na(begin, r, None)
        return {"rekening": r, "beginpositie": begin["id"], "datum": begin["datum"].isoformat(), "begin": hoeveelheid(doel), "uitkomst": hoeveelheid(s.stand) if s.stand >= 0 else None,
                "tekort": s.tekort, "sluit_aan": s.stand == doel and not s.open}

    def _loop(self):
        """Per boeking wat er wijzigde en de stand erna, en de perioden."""
        self.voor = {r: _Stand(self.altijd_open.get(r)) for r in self.begin}
        self.na = {r: _Stand(self.altijd_open.get(r)) for r in self.met_stukken}
        nog_niet = {r for r in self.na if r in self.begin}
        self.rijen, self.perioden = [], []
        open_ = bool(self.alles_open or nog_niet or self.altijd_open)
        punten = list(self.alle_punten)
        for b in [*self.boekingen, None]:
            # Een open bronregel heeft geen plaats binnen haar dag, en zonder datum ook geen dag: vóór en na elke boeking daar staat niets vast.
            while punten and (b is None or (punten[0]["vanaf"] or date.min) <= (b["datum"] or date.min)):
                punt, ervoor = punten.pop(0), open_
                self._zet_open(punt)
                open_ = True
                if punt["vanaf"]:
                    self._volg_periode(self.perioden, punt["vanaf"].isoformat(), self._bekend(), True, ervoor)
            if b is None:
                break
            if b["datum"]:
                for s in self.na.values():
                    s.sluit_af(b["datum"])
            ervoor, buiten, wijzigt = open_, [], {}
            if b["id"] not in self.ongeldig:
                for r in self.met_stukken if b["soort"] == "splitsing" else _raakt(b):
                    if b["soort"] == "beginpositie" and self.begin[r] is not b:
                        continue
                    if not (telt := self.telt(b, r)):
                        buiten.append(r)
                    was = self.na[r].stand
                    self._boek(b, r, telt)
                    if telt and (self.na[r].stand != was or b["soort"] != "splitsing"):
                        wijzigt[r] = self.na[r].stand - was
                    if b["soort"] == "beginpositie":
                        nog_niet.discard(r)
            elif self._op_moment(b):
                for r in self._treft(b):
                    telt = self.telt(b, r)
                    s = (self.na if telt else self.voor)[r]
                    s.open = s.open or self.gebreken[b["id"]]
                    if not _erbij(b, r):
                        s.zeker = Fraction(0)
                    self.alles_open |= not telt
            bekend = self._bekend()
            open_ = bool(self.alles_open or nog_niet or any(s.open for s in self.na.values()))
            if b["datum"] and b["soort"] in BOEKINGSOORTEN and b["soort"] not in GELDSOORTEN:
                self._volg_periode(self.perioden, b["datum"].isoformat(), bekend, open_, ervoor)
            self.rijen.append({**self._toon(b), "gebrek": self.gebreken.get(b["id"]), "bekend": hoeveelheid(bekend), "totaal": None if open_ else hoeveelheid(bekend),
                               "in_beginpositie": buiten,
                               "wijzigt": [{"rekening": r, "mutatie": getekend(v),
                                            "stand": None if self.na[r].open else hoeveelheid(self.na[r].stand)} for r in self.met_stukken if (v := wijzigt.get(r)) is not None]})

    def _zet_open(self, punt):
        """Vanaf een open bronregel staat het aantal op haar rekening niet vast, en is alleen zeker wat zij er niet af kan halen. De stand volgens de
        boekingen blijft bekend als de laatst bevestigde."""
        s, tekst = self.na[punt["rekening"]], self.punttekst(punt)
        s.open = s.open or tekst
        if punt is self.punten[punt["rekening"]] or punt.get("strijdig"):
            self._fout({"id": None}, tekst, twijfel=True)
        if q := _hoogstens_eraf(punt):
            s.eraf.append((punt["vanaf"], q, q))

    def punttekst(self, punt):
        moment = f" van {_dag(punt['datum'])}" if punt["datum"] else ""
        return f"Voor {self.naam(punt['rekening'])} staat een bronregel{moment} nog open. {punt['tekst']}"

    def laatst_bevestigd(self, r):
        """De stand volgens de boekingen, als alleen een open bronregel haar onzeker maakt. Spreekt een boeking ergens haar bron tegen, dan is ook die stand niet bevestigd."""
        s = self.na[r]
        return hoeveelheid(s.stand) if r in self.punten and not any(p["rekening"] == r and p.get("strijdig") for p in self.alle_punten) and s.open == self.punttekst(self.punten[r]) and s.stand >= 0 else None

    def _bekend(self):
        return sum((s.zeker for s in self.na.values()), Fraction(0))

    @staticmethod
    def _volg_periode(perioden, dag, bekend, onzeker, onzeker_ervoor):
        lopend = perioden[-1] if perioden and not perioden[-1]["tot"] else None
        gat = lopend and lopend["onzeker"] and not lopend["onzeker"][-1]["tot"] and lopend["onzeker"][-1]
        if bekend > 0:
            if not lopend:
                perioden.append({"van": dag, "bekend_vanaf": onzeker_ervoor, "tot": None, "onzeker": []})
            elif gat:
                gat["tot"] = dag
        elif lopend and not onzeker:
            lopend["tot"] = dag
        elif lopend and not gat:
            lopend["onzeker"].append({"van": dag, "tot": None})

    @staticmethod
    def _toon(b):
        def tekst(waarde):
            return f"{waarde:f}" if waarde is not None and waarde.is_finite() else None
        heel = b["soort"] not in ("splitsing", *GELDSOORTEN) and _positief(b["aantal"]) and _positief(b["deler"])
        return {"stuks": hoeveelheid(Fraction(b["aantal"]) / Fraction(b["deler"])) if heel else None, "soort": b["soort"] if b["soort"] in BOEKINGSOORTEN else None, **{k: b[k] for k in ("id", "volgorde", "rekening", "naar", "valuta", "code")},
                "datum": b["datum"] and b["datum"].isoformat(), **{k: tekst(b[k]) for k in ("aantal", "deler", "bedrag")}}

    def uitkomst(self):
        bekend, perioden = self._bekend(), self.perioden
        # Een begonnen registratie met een onzekere rekening sluit nooit een periode; wat eerder vaststond, blijft staan.
        status = "onbekend" if self.fouten else "open" if bekend else "gesloten" if perioden else "geen"
        brokers = {}
        for r, s in self.na.items():
            brokers.setdefault(self.rekeningen[r]["broker"], []).append(s)
        return {"versie_regels": VERSIE, "status": status, "bekend": hoeveelheid(bekend), "totaal": None if status == "onbekend" else hoeveelheid(bekend),
                "brokers": [{"broker": naam, "bekend": hoeveelheid(zeker := sum((s.zeker for s in delen), Fraction(0))), "aantal": None if any(s.open for s in delen) else hoeveelheid(zeker)}
                            for naam, delen in brokers.items()],
                "verkocht_op": perioden[-1]["tot"] if status == "gesloten" else None,
                "redenen": list(dict.fromkeys(f["tekst"] for f in self.fouten)),
                "rekeningen": [{"id": r, **self.rekeningen[r], "aantal": None if s.open else hoeveelheid(s.stand), "laatst_bevestigd": self.laatst_bevestigd(r),
                                "bekend_vanaf": self.begin[r]["datum"].isoformat() if r in self.begin else None, "reden": s.open} for r, s in self.na.items()],
                "perioden": perioden, "boekingen": self.rijen, "heropend": self.heropend,
                "voorgeschiedenis": [v for r in self.begin if (v := self.voorgeschiedenis(r))]}


_KERN = ("status", "bekend", "totaal", "brokers", "verkocht_op", "redenen")


def met_teken(q):
    return ("+" if q > 0 else "") + getal(Decimal(q.numerator) / q.denominator, 6)


def tegenspraak(boekingen, rekeningen, id, rekening, regels):
    """Waarom een splitsing of overboeking deze bronregels samen niet verklaart, of None als zij dat precies doet. `regels`: per bronregel de dag en het aantal."""
    b = next((b for b in boekingen if b["id"] == id), None)
    if not b:
        return "De boeking die haar verklaarde, is verwijderd."
    if b["soort"] not in ("splitsing", "overboeking") or b["soort"] == "overboeking" and rekening not in (b["rekening"], b["naar"]) \
            or not b["datum"] or any(abs((b["datum"] - dag).days) > DAGEN_MUTATIE for dag, _ in regels):
        return "De boeking die haar verklaarde, is gewijzigd en past er niet meer bij."
    reeks = _Reeks(boekingen, rekeningen)
    if begin := reeks.begin.get(rekening):
        bevat = {dag <= begin["datum"] for dag in (b["datum"], *(dag for dag, _ in regels))}
        if bevat == {True}:
            return None     # de beginpositie bevat zowel de boeking als de regels
        if len(bevat) > 1:
            return f"De beginpositie van {_dag(begin['datum'])} valt tussen de gekoppelde bronregels en je {b['soort']}. Daardoor staat niet vast of zij dubbel tellen."
    in_bron = sum((Fraction(aantal) for _, aantal in regels), Fraction(0))
    rij = next((r for r in reeks.rijen if r["id"] == id), None)
    deel = rij and next((w for w in rij["wijzigt"] if w["rekening"] == rekening and w["stand"]), None)
    geboekt = deel and Fraction(deel["mutatie"]["exact"]) * (-1 if deel["mutatie"]["teken"] == "-" else 1)
    if geboekt is not None and geboekt == in_bron:
        return None
    verschil = "die stand staat niet vast" if geboekt is None else f"je {b['soort']} wijzigt hier {met_teken(geboekt)}"
    return f"De gekoppelde bronregels wijzigen samen {met_teken(in_bron)} stuks, maar {verschil}."


def open_punten(boekingen, rekeningen, bronregels):
    """De bronregels die een stand onzeker maken: wat nog te controleren is (`tekst`), en wat gekoppeld was aan een `boeking` die haar niet meer verklaart of die er niet meer is.
    Een koppeling bewijst dus alleen iets zolang de boekingen er nu op uitkomen. `vanaf`: de eerste dag waarop de regel of haar boeking de stand kan
    raken; wat al in een beginpositie zit, doet dat niet."""
    uit, gekoppeld = [{**r, "vanaf": r["datum"]} for r in bronregels if r["tekst"]], {}
    for r in bronregels:
        if not r["tekst"]:
            gekoppeld.setdefault((r["boeking"], r["rekening"]), []).append(r)
    for (id, rekening), regels in gekoppeld.items():
        if fout := tegenspraak(boekingen, rekeningen, id, rekening, [(r["datum"], r["regel"]["aantal"]) for r in regels]):
            boeking = next((b for b in boekingen if b["id"] == id and b["datum"]), None)
            begin = max((b["datum"] for b in boekingen if b["soort"] == "beginpositie" and b["rekening"] == rekening and b["datum"]), default=date.min)
            for r in regels:
                dagen = [r["datum"], *([boeking["datum"]] if boeking else [])]
                uit.append({**r, "tekst": fout, "strijdig": True, "vanaf": min((d for d in dagen if d > begin), default=r["datum"])})
    return uit


def bezit(boekingen, rekeningen, bronregels=()):
    """De uitkomst van alle boekingen bij één ISIN. `rekeningen`: per nummer de broker en de naam. `bronregels`: zie `open_punten`."""
    return _Reeks(boekingen, rekeningen, open_punten(boekingen, rekeningen, bronregels)).uitkomst()


def stand_op_dag(boekingen, rekeningen, bronregels, rekening, dag, geld=False):
    """De stand van één rekening aan het einde van een dag, of None met in het kort de reden als die niet vaststaat; `bezit` noemt de feiten. `geld`: of een bronregel tot en met die dag
    dividend of kosten noemt. Zonder beginpositie of boeking in stukken wijst zo'n bedrag op bezit zonder aantal, en dus niet op nul."""
    reeks = _Reeks([b for b in boekingen if b["datum"] is None or b["datum"] <= dag or b["soort"] == "beginpositie"], rekeningen,
                   [p for p in open_punten(boekingen, rekeningen, bronregels) if p["vanaf"] is None or p["vanaf"] <= dag])
    if rekening not in reeks.na:
        if geld or any(b["soort"] in GELDSOORTEN and b["rekening"] == rekening for b in reeks.boekingen):
            return None, f"De beginstand ontbreekt. Tot en met {_dag(dag)} zijn hier wel geldbedragen bekend, maar geen stukken."
        return hoeveelheid(Fraction(0)), None
    begin = reeks.begin.get(rekening)
    s = reeks.na[rekening]
    if begin and begin["datum"] > dag:
        return None, f"De beginpositie is van {_dag(begin['datum'])}. De stand van vóór die dag is niet bekend."
    if s.open:
        return None, OPEN_REGEL if rekening in reeks.punten else "Je eigen boekingen sluiten niet op elkaar aan. Bekijk ze in Mijn aandelen bij de transacties van dit aandeel."
    return hoeveelheid(s.stand), None


def boek_bij(boekingen, rekeningen, nieuwe):
    """De boekingen met de nieuwe erbij, elk achteraan haar dag, en waarom dat niet kan. Een fout die er al was, telt niet."""
    na = boekingen
    for b in nieuwe:
        na = _op_plaats(na, b, None, None)
    oud, nieuw = _Reeks(boekingen, rekeningen), _Reeks(na, rekeningen)
    eerder = {(f["boeking"], f["tekst"]) for f in oud.fouten}
    eigen = {b["id"] for b in nieuwe}
    fouten = [f["tekst"] for f in nieuw.fouten if (f["boeking"], f["tekst"]) not in eerder]
    return na, list(dict.fromkeys([*(tekst for id, tekst in nieuw.gebreken.items() if id in eigen), *fouten]))


def verplaats(reeksen, rekeningen, naar):
    """Breng boekingen naar een ander aandeel. `reeksen`: per ISIN de boekingen, `naar`: per nummer het nieuwe ISIN. Elke boeking houdt haar nummer.

    Geeft de gewijzigde reeksen en waarom het niet kan, getoetst op beide reeksen zoals zij na alle verplaatsingen samen zijn."""
    na = {isin: [b for b in boekingen if naar.get(b["id"], isin) == isin] for isin, boekingen in reeksen.items()}
    for b in sorted((b for isin, boekingen in reeksen.items() for b in boekingen if naar.get(b["id"], isin) != isin), key=_orde):
        na[naar[b["id"]]] = _op_plaats(na.get(naar[b["id"]], []), b, None, None)
    na = {isin: boekingen for isin, boekingen in na.items() if boekingen != reeksen.get(isin, [])}
    fouten = []
    for isin, boekingen in na.items():
        eerder = {(f["boeking"], f["tekst"]) for f in _Reeks(reeksen.get(isin, []), rekeningen).fouten}
        nieuw = [f for f in _Reeks(boekingen, rekeningen).fouten if (f["boeking"], f["tekst"]) not in eerder]
        # Wat alleen door een tekort onzeker wordt, zegt niets extra's.
        fouten += [(isin, f["tekst"]) for f in [f for f in nieuw if not f["twijfel"]] or nieuw]
    return na, list(dict.fromkeys(fouten))


def bezit_verouderd(uitkomst):
    """Of een vastgelegde uitkomst ontbreekt of op een oudere regel rust."""
    return not uitkomst or uitkomst.get("versie_regels") != VERSIE


def bezitskern(uitkomst):
    """Wat Mijn aandelen per aandeel toont en waarop het filtert."""
    return {k: uitkomst[k] for k in _KERN}


def _in_dag(b):
    return b["soort"] not in _RANG


def _op_plaats(boekingen, boeking, vorige, plaats):
    """De boekingen met deze erbij. `plaats` telt vanaf 1 binnen haar dag; zonder plaats komt zij achteraan, of blijft zij staan bij dezelfde dag."""
    if not _in_dag(boeking):
        return [*boekingen, {**boeking, "volgorde": None}]
    dag = [b for b in sorted(boekingen, key=_orde) if b["datum"] == boeking["datum"] and _in_dag(b)]
    if plaats is None:
        plaats = sum(_orde(b) < _orde(vorige) for b in dag) + 1 if vorige and vorige["datum"] == boeking["datum"] and _in_dag(vorige) else len(dag) + 1
    dag.insert(plaats - 1, boeking)
    volgorde = {b["id"]: n for n, b in enumerate(dag, 1)}
    return [{**b, "volgorde": volgorde.get(b["id"], b["volgorde"])} for b in [*boekingen, boeking]]


def _aansluiting(oud, nieuw, gewijzigd):
    """Waarom een andere beginpositie niet aansluit op de boekingen. Boekingen die daardoor gaan of stoppen met tellen, mogen de stand op de
    peildag niet wijzigen. Alleen een ontvangst mag zonder meer in een nieuwe beginpositie opgaan: de rest van die rekening was nog niet bekend."""
    for r in oud.begin.keys() | nieuw.begin.keys():
        if r in oud.begin and oud.begin[r]["id"] == gewijzigd and not oud.na[r].open and r in nieuw.na and nieuw.na[r].open:
            return f"De voorgeschiedenis van {oud.naam(r)} is niet volledig te lezen. De beginpositie blijft staan tot die boeking is hersteld."
        gekeerd = [b for b in nieuw.bruikbaar if b["id"] != gewijzigd and b["soort"] != "beginpositie" and r in _raakt(b) and oud.telt(b, r) != nieuw.telt(b, r)]
        if not any(nieuw.telt(b, r) or b["soort"] != "overboeking" or b["naar"] != r for b in gekeerd):
            continue
        peildag = max(reeks.begin[r]["datum"] for reeks in (oud, nieuw) if r in reeks.begin)
        was, wordt = oud.stand_op(r, peildag), nieuw.stand_op(r, peildag)
        if was == wordt:
            continue
        naam, dag = oud.naam(r), _dag(peildag)
        if r in oud.begin and (r not in nieuw.begin or nieuw.begin[r]["datum"] < oud.begin[r]["datum"]):
            uitkomst = f"{_stuks(-wordt)} tekort" if wordt < 0 else _stuks(wordt)
            return f"De voorgeschiedenis van {naam} komt op {dag} uit op {uitkomst}. De beginpositie is {_stuks(was)} en blijft staan tot de boekingen daarop aansluiten."
        return f"Volgens je boekingen had {naam} op {dag} {_stuks(was)}. Een beginpositie van {_stuks(wordt)} sluit daar niet op aan."
    return None


def wijzig_bezit(boekingen, rekeningen, boeking, vervangt, plaats, vandaag, bronregels=()):
    """Eén boeking toevoegen (`boeking`), wijzigen (met het nummer dat zij `vervangt`) of weghalen (alleen `vervangt`).

    Geeft de nieuwe boekingen, waarom de wijziging niet kan en wat zij verandert. Een nieuwe boeking heeft nummer 0. Een fout die er al was, houdt
    het herstel van een andere boeking niet tegen. Of een wijziging kan, volgt alleen uit de boekingen; een open bronregel maakt de stand onzeker
    en is juist met een boeking op te helderen."""
    vorige = next((b for b in boekingen if b["id"] == vervangt), None)
    rest = [b for b in boekingen if b["id"] != vervangt]
    id = vervangt or 0
    na = _op_plaats(rest, {**boeking, "id": id}, vorige, plaats) if boeking else rest
    oud, nieuw = _Reeks(boekingen, rekeningen), _Reeks(na, rekeningen)
    was, wordt = ((_Reeks(b, rekeningen, open_punten(b, rekeningen, bronregels)) if bronregels else reeks).uitkomst() for b, reeks in ((boekingen, oud), (na, nieuw)))
    eerder = {(f["boeking"], f["tekst"]) for f in oud.fouten if f["boeking"] != vervangt or not boeking}
    # Wie een onleesbare boeking herstelt, hoeft niet eerst een andere te herstellen. Voor de boeking zelf geldt die ruimte niet.
    herstel = vervangt in oud.ongeldig
    # Een beginpositie houdt haar stand ook als haar voorgeschiedenis nog niet aansluit. Maar wie een overboeking opslaat, moet haar kunnen bewijzen,
    # ook als geen van beide kanten daardoor wijzigt.
    eigen = [{"boeking": id, "twijfel": False, **nieuw.onbewezen[id]}] if boeking and id in nieuw.onbewezen else []
    fouten = list(dict.fromkeys(f["tekst"] for f in [*nieuw.fouten, *eigen]
                                if (f["boeking"], f["tekst"]) not in eerder and not (herstel and f["twijfel"] and f["boeking"] != id)))
    if boeking and nieuw.gebreken.get(id) and nieuw.gebreken[id] not in fouten:
        fouten.insert(0, nieuw.gebreken[id])
    if boeking and boeking["datum"] and boeking["datum"] > vandaag:
        fouten.insert(0, "Deze datum ligt in de toekomst.")
    if not fouten and (reden := _aansluiting(oud, nieuw, id)):
        fouten.append(reden)
    eigen = next((r for r in wordt["boekingen"] if boeking and r["id"] == id), None)
    toelichting = None
    if eigen and eigen["in_beginpositie"] and boeking["soort"] != "splitsing":
        delen = [f"{nieuw.naam(r)} van {_dag(nieuw.begin[r]['datum'])}" for r in eigen["in_beginpositie"]]
        toelichting = f"Deze boeking zit al in de beginpositie van {opsomming(delen)} en telt daar niet nog eens mee."
    standen = {r["id"]: {k: r[k] for k in ("totaal", "bekend")} for r in was["boekingen"]}
    gevolgen = [{"id": r["id"], "datum": r["datum"], "soort": r["soort"], "was": standen[r["id"]], "wordt": nu} for r in wordt["boekingen"]
                if r["id"] != id and r["id"] in standen and (nu := {k: r[k] for k in ("totaal", "bekend")}) != standen[r["id"]]]
    return na, {"fouten": fouten, "toelichting": toelichting, "was": bezitskern(was), "wordt": {k: wordt[k] for k in (*_KERN, "rekeningen", "perioden")},
                "ongewijzigd": not gevolgen and all(was[k] == wordt[k] for k in (*_KERN, "rekeningen", "perioden")),
                "sluit": was["status"] != "gesloten" and wordt["status"] == "gesloten",
                # Alleen de aansluiting die door deze wijziging verandert.
                "voorgeschiedenis": [v for v in wordt["voorgeschiedenis"] if v not in was["voorgeschiedenis"]], "gevolgen": gevolgen}
