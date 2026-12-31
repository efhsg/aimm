"""Wat de belegger volgens zijn eigen boekingen bezit: per rekening, samen, en in welke perioden.

Eén regel beslist of een boeking een rekening raakt: een beginpositie bevat alle mutaties in stukken tot en met het einde van haar dag.
Die tellen op die rekening niet nog eens mee, ook niet bij één kant van een overboeking of bij een splitsing. Vóór die dag is de stand van
die rekening onbekend; zonder beginpositie begint zij op nul. Geldbedragen raken nooit de stukken en houden hun eigen datum.

Rekent in breuken: na een samenvoeging van 3 naar 1 blijft een derde stuk precies een derde.
"""

from datetime import date
from decimal import Decimal, localcontext
from fractions import Fraction

from .kerncijfers import dagtekst
from .notatie import opsomming

GELDSOORTEN = ("dividend", "dividendbelasting", "kosten")
BOEKINGSOORTEN = ("beginpositie", "koop", "verkoop", "splitsing", "overboeking", *GELDSOORTEN)
# Een splitsing geldt vóór de handel van haar dag, een beginpositie na alles op haar dag.
_RANG = {"splitsing": 0, "beginpositie": 2}


def _dag(d):
    return dagtekst(d.isoformat())


def _uit(q):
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


def _stuks(q):
    waarde, exact = _uit(q).values()
    heel, _, deel = waarde.partition(".")
    tekst = f"{int(heel):,}".replace(",", ".") + (f",{deel}" if deel else "")
    return f"{'≈ ' if '/' in exact else ''}{tekst} {'stuk' if q == 1 else 'stuks'}"


def _naam(rekeningen, id):
    r = rekeningen.get(id)
    return f"{r['broker']} · {r['naam']}" if r else "een onbekende rekening"


def _positief(waarde, nul=False):
    return waarde is not None and waarde.is_finite() and (waarde > 0 or nul and waarde == 0)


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
        if not _positief(b["bedrag"], nul=not geld):
            return mist("een geldig bedrag" if geld else "een geldige prijs"), False
        if not b["valuta"]:
            return mist("de valuta"), False
        if not geld and not b["code"]:
            return mist("de notering"), False
    return None, False


def _orde(b):
    return b["datum"] or date.min, _RANG.get(b["soort"], 1), b["volgorde"] or 0, b["id"]


def _raakt(b):
    """De rekeningen waarvan deze boeking het aantal wijzigt. Een splitsing noemt er geen: die geldt voor alle."""
    return {"beginpositie": (b["rekening"],), "koop": (b["rekening"],), "verkoop": (b["rekening"],),
            "overboeking": (b["rekening"], b["naar"])}.get(b["soort"], ())


def _na(b, rekening, stand):
    """De stand van een rekening na een boeking die daar meetelt."""
    q = Fraction(b["aantal"]) / Fraction(b["deler"])
    if b["soort"] == "splitsing":
        return stand * q
    if b["soort"] == "beginpositie":
        return q
    return stand + (q if b["soort"] == "koop" or b["soort"] == "overboeking" and rekening == b["naar"] else -q)


class _Reeks:
    """De boekingen van één ISIN op volgorde, met per rekening haar beginpositie."""

    def __init__(self, boekingen, rekeningen):
        self.rekeningen = rekeningen
        self.boekingen = sorted(boekingen, key=_orde)
        self.fouten, self.gebreken, self.onleesbaar = [], {}, {}
        self.begin = {}
        for b in self.boekingen:
            wat, raakt_stand = _gebrek(b, rekeningen)
            if wat:
                moment = f" van {_dag(b['datum'])}" if b["datum"] else ""
                tekst = f"Bij een boeking{moment} {wat}"
                self.gebreken[b["id"]] = tekst
                if raakt_stand:
                    self._fout(b, tekst)
        self.bruikbaar = [b for b in self.boekingen if b["id"] not in {f["boeking"] for f in self.fouten}]
        # Ook een rekening waarvan alleen een onleesbare boeking over is, hoort bij de registratie.
        self.met_stukken = [r for r in rekeningen if any(r in _raakt(b) for b in self.boekingen)]
        for b in self.bruikbaar:
            if b["soort"] != "beginpositie":
                continue
            if b["rekening"] in self.begin:
                self._fout(b, f"{self.naam(b['rekening'])} heeft al een beginpositie op {_dag(self.begin[b['rekening']]['datum'])}. Wijzig die.", b["rekening"])
            else:
                self.begin[b["rekening"]] = b
        for b in self.boekingen:
            # Van welk moment een onleesbare boeking is, zegt niets over de stand daarvóór; die blijft dus ook open.
            if any(f["boeking"] == b["id"] for f in self.fouten) and b["id"] in self.gebreken:
                for r in [r for r in _raakt(b) if r in rekeningen] or self.met_stukken:
                    self.onleesbaar.setdefault(r, self.gebreken[b["id"]])
        splitsdagen = set()
        for b in self.bruikbaar:
            if b["soort"] == "splitsing":
                if b["datum"] in splitsdagen:
                    self._fout(b, f"Op {_dag(b['datum'])} staat al een splitsing of samenvoeging. Die geldt voor alle rekeningen samen.", *self.met_stukken)
                splitsdagen.add(b["datum"])
        if boekingen and not self.fouten and not any(b["soort"] in ("beginpositie", "koop") for b in self.bruikbaar):
            self._fout(self.boekingen[0], "Zonder beginpositie of aankoop hebben deze boekingen geen begin.", *self.met_stukken)
        for r in self.begin:
            self._toets_ontvangsten(r)

    def _fout(self, b, tekst, *onleesbaar):
        self.fouten.append({"boeking": b["id"], "tekst": tekst})
        for r in onleesbaar:
            self.onleesbaar.setdefault(r, tekst)

    def naam(self, r):
        return _naam(self.rekeningen, r)

    def telt(self, b, r):
        """Of de boeking het aantal op deze rekening wijzigt, en dus niet al in haar beginpositie zit."""
        begin = self.begin.get(r)
        return begin is None or b["id"] == begin["id"] or b["datum"] > begin["datum"]

    def geschiedenis(self, r):
        """De boekingen die in de beginpositie van deze rekening zitten, met de splitsingen."""
        return [b for b in self.bruikbaar if not self.telt(b, r) and b["soort"] != "beginpositie" and (r in _raakt(b) or b["soort"] == "splitsing")]

    def _toets_ontvangsten(self, r):
        """Wat elders is afgeboekt en hier al in de beginpositie zit, moet daar ook in passen."""
        zeker = Fraction(0)
        for b in self.geschiedenis(r):
            if b["soort"] == "koop" or b["soort"] == "overboeking" and b["naar"] == r and not self.telt(b, b["rekening"]):
                continue
            zeker = max(_na(b, r, zeker), Fraction(0))
        begin = self.begin[r]
        if zeker > (stand := _na(begin, r, None)):
            self._fout(begin, f"{self.naam(r)} ontving door overboeking {_stuks(zeker)} die in de beginpositie van {_dag(begin['datum'])} moeten zitten. "
                              f"Die is {_stuks(stand)}. Zolang dat niet aansluit, blijven de standen zoals zij waren.", r)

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
        stand, tekort = Fraction(0), None
        for b in eerdere:
            stand = _na(b, r, stand)
            if stand < 0 and not tekort:
                tekort = f"Op {_dag(b['datum'])} komt de voorgeschiedenis {_stuks(-stand)} tekort."
        doel = _na(begin, r, None)
        return {"rekening": r, "beginpositie": begin["id"], "datum": begin["datum"].isoformat(), "begin": _uit(doel), "uitkomst": _uit(stand) if stand >= 0 else None,
                "tekort": tekort, "sluit_aan": stand == doel and not tekort}

    def loop(self):
        """Per boeking wat er wijzigde en de stand erna, en de perioden. Een tekort maakt de rekening vanaf daar onbekend."""
        stand = {r: Fraction(0) for r in self.met_stukken}
        nog_niet = {r for r in stand if r in self.begin}
        rijen, perioden = [], []
        for b in self.boekingen:
            ervoor = nog_niet | self.onleesbaar.keys()
            bruikbaar, wijzigt = b in self.bruikbaar, []
            buiten = [r for r in (stand if b["soort"] == "splitsing" else _raakt(b)) if bruikbaar and not self.telt(b, r)]
            for r in stand:
                if not bruikbaar or r in buiten or not (r in _raakt(b) or b["soort"] == "splitsing") or b["soort"] == "beginpositie" and self.begin[r] is not b:
                    continue
                nieuw = _na(b, r, stand[r])
                if nieuw < 0 and r not in self.onleesbaar:
                    self._fout(b, f"{self.naam(r)} komt op {_dag(b['datum'])} {_stuks(-nieuw)} tekort. Op deze rekening {'is' if stand[r] == 1 else 'zijn'} dan {_stuks(stand[r])}.", r)
                if nieuw != stand[r] or b["soort"] != "splitsing":
                    wijzigt.append((r, nieuw - stand[r]))
                stand[r] = nieuw
                nog_niet.discard(r)
            open_ = nog_niet | self.onleesbaar.keys()
            bekend = sum((q for r, q in stand.items() if r not in open_), Fraction(0))
            if bruikbaar and b["soort"] not in GELDSOORTEN:
                self._volg_periode(perioden, b["datum"].isoformat(), bekend, bool(open_), bool(ervoor))
            rijen.append({**self._toon(b), "gebrek": self.gebreken.get(b["id"]), "bekend": _uit(bekend), "totaal": None if open_ else _uit(bekend),
                          "in_beginpositie": buiten,
                          "wijzigt": [{"rekening": r, "mutatie": {"teken": "+" if v > 0 else "-" if v < 0 else "", **_uit(abs(v))},
                                       "stand": None if r in self.onleesbaar else _uit(stand[r])} for r, v in wijzigt]})
        return stand, rijen, perioden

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
        return {"stuks": _uit(Fraction(b["aantal"]) / Fraction(b["deler"])) if heel else None, "soort": b["soort"] if b["soort"] in BOEKINGSOORTEN else None, **{k: b[k] for k in ("id", "volgorde", "rekening", "naar", "valuta", "code")},
                "datum": b["datum"] and b["datum"].isoformat(), **{k: tekst(b[k]) for k in ("aantal", "deler", "bedrag")}}

    def uitkomst(self):
        stand, rijen, perioden = self.loop()
        dicht = self.onleesbaar
        bekend = sum((q for r, q in stand.items() if r not in dicht), Fraction(0))
        status = "onbekend" if self.fouten else "open" if bekend else "gesloten" if perioden else "geen"
        # Een begonnen registratie met een onzekere rekening sluit nooit een periode; wat eerder vaststond, blijft staan.
        brokers = {}
        for r, q in stand.items():
            if r not in dicht:
                brokers[self.rekeningen[r]["broker"]] = brokers.get(self.rekeningen[r]["broker"], 0) + q
        return {"status": status, "bekend": _uit(bekend), "totaal": None if status == "onbekend" else _uit(bekend),
                "brokers": [{"broker": naam, "aantal": _uit(q)} for naam, q in brokers.items() if q],
                "verkocht_op": perioden[-1]["tot"] if status == "gesloten" else None,
                "redenen": list(dict.fromkeys(f["tekst"] for f in self.fouten)),
                "rekeningen": [{"id": r, **self.rekeningen[r], "aantal": None if r in dicht else _uit(q),
                                "bekend_vanaf": self.begin[r]["datum"].isoformat() if r in self.begin else None, "reden": dicht.get(r)} for r, q in stand.items()],
                "perioden": perioden, "boekingen": rijen,
                "voorgeschiedenis": [v for r in self.begin if (v := self.voorgeschiedenis(r))]}


_KERN = ("status", "bekend", "totaal", "brokers", "verkocht_op", "redenen")


def bezit(boekingen, rekeningen):
    """De uitkomst van alle boekingen bij één ISIN. `rekeningen`: per nummer de broker en de naam."""
    return _Reeks(boekingen, rekeningen).uitkomst()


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


def wijzig_bezit(boekingen, rekeningen, boeking, vervangt, plaats, vandaag):
    """Eén boeking toevoegen (`boeking`), wijzigen (met het nummer dat zij `vervangt`) of weghalen (alleen `vervangt`).

    Geeft de nieuwe boekingen, waarom de wijziging niet kan en wat zij verandert. Een nieuwe boeking heeft nummer 0. Een fout die er al was, houdt
    het herstel van een andere boeking niet tegen."""
    vorige = next((b for b in boekingen if b["id"] == vervangt), None)
    rest = [b for b in boekingen if b["id"] != vervangt]
    id = vervangt or 0
    na = _op_plaats(rest, {**boeking, "id": id}, vorige, plaats) if boeking else rest
    oud, nieuw = _Reeks(boekingen, rekeningen), _Reeks(na, rekeningen)
    was, wordt = oud.uitkomst(), nieuw.uitkomst()
    eerder = {(f["boeking"], f["tekst"]) for f in oud.fouten if f["boeking"] != vervangt or not boeking}
    fouten = [f["tekst"] for f in nieuw.fouten if (f["boeking"], f["tekst"]) not in eerder]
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
    standen = {r["id"]: r for r in was["boekingen"]}
    gevolgen = [{"id": r["id"], "datum": r["datum"], "soort": r["soort"], "was": standen[r["id"]]["totaal"], "wordt": r["totaal"]} for r in wordt["boekingen"]
                if r["id"] != id and r["id"] in standen and r["totaal"] != standen[r["id"]]["totaal"]]
    return na, {"fouten": fouten, "toelichting": toelichting, "was": bezitskern(was), "wordt": {k: wordt[k] for k in (*_KERN, "rekeningen", "perioden", "voorgeschiedenis")},
                "gevolgen": gevolgen}
