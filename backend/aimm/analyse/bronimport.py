"""Wat bronregels van een broker aan de boekingen toevoegen: welke rekening, welke regels nieuw of al bekend zijn, en wat nog te controleren is.

- **Overlap.** Een bronregel is dezelfde als haar bronvelden gelijk zijn. Komt zij in één bestand twee keer voor, dan zijn het er twee; in twee
  bestanden telt zij even vaak als in het bestand waarin zij het vaakst staat. Naam van het bestand, volgorde en orderreferentie bewijzen niets.
- **Eigen invoer.** Een boeking van de belegger verklaart zoveel als zij groot is. Alleen zijn keuze koppelt haar.
- **Stukken.** Alleen een uitgevoerde order wordt een koop of verkoop. Blijft een mutatie open, dan wacht wat er op die rekening na komt.

`bezit.py` beslist wat een boeking met de standen doet. Dit bestand rekent geen standen."""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction

from .bezit import GELDSOORTEN, bezit, boek_bij, mutatie_op, stand_op_dag, wijzig_bezit
from .kerncijfers import dagtekst
from .notatie import gemeld, getal, opsomming

OVERZICHT = {"transacties": "Transactieoverzicht", "rekening": "Rekeningoverzicht"}
_SOORT = {"dividend": "Bruto dividend", "dividendbelasting": "Dividendbelasting", "kosten": "Kosten", "transactiekosten": "Transactiekosten"}
# Zoveel dagen kan eigen invoer van de bron afwijken en toch dezelfde boeking zijn. Een splitsing of overboeking verwerkt een broker soms later.
_DAGEN, _DAGEN_MUTATIE = 3, 10


def rekeningcontrole(bestanden, rekening, gekoppeld, namen):
    """Of de bestanden bij de gekozen rekening kunnen horen. `gekoppeld`: per eerder bevestigd rekeningkenmerk het nummer van de rekening.

    Per bestand of de belegger de rekening zelf moet bevestigen, en welke tegenspraak de import stopt."""
    kenmerken = {b["naam"]: b["kenmerk"] for b in bestanden if b["kenmerk"]}
    tegenspraak = [f"{naam} hoort bij {namen[gekoppeld[k]]}, niet bij deze rekening." for naam, k in kenmerken.items() if gekoppeld.get(k, rekening) != rekening]
    if len(set(kenmerken.values())) > 1:
        tegenspraak.append(f"{opsomming(kenmerken)} noemen verschillende rekeningen.")
    andere = {k for k, r in gekoppeld.items() if r == rekening}
    tegenspraak += [f"{naam} noemt een andere rekening dan eerder voor deze rekening is bevestigd." for naam, k in kenmerken.items() if andere and k not in andere and k not in gekoppeld]
    return [not b["kenmerk"] or gekoppeld.get(b["kenmerk"]) != rekening for b in bestanden], tegenspraak


def _dag(tekst):
    return date.fromisoformat(tekst) if tekst else None


def _posten(r):
    """De boekingen die in een bronregel staan. De eerste is de handel of het bedrag zelf; de andere zijn de kosten erbij."""
    if r["betekenis"] == "uitvoering":
        q = Decimal(r["aantal"])
        code = " · ".join(filter(None, (r["beurs"], r["uitvoeringsplaats"]))) or "Beurs onbekend"
        delen = [{"soort": "koop" if q > 0 else "verkoop", "aantal": abs(q), "bedrag": Decimal(r["koers"]), "valuta": r["valuta"], "code": code[:40]}]
        delen += [{"soort": "kosten", "aantal": None, "bedrag": Decimal(k["bedrag"]), "valuta": k["valuta"], "code": None} for k in r["kosten"]]
    else:
        delen = [{"soort": r["betekenis"], "aantal": None, "bedrag": Decimal(r["bedrag"]), "valuta": r["valuta"], "code": None}]
    return [{"datum": _dag(r["datum"]), "volgorde": None, "naar": None, "deler": Decimal(1), **p} for p in delen]


def _hoeveel(b):
    """De omvang van een boeking: stukken of een bedrag."""
    if b["soort"] in GELDSOORTEN:
        return Fraction(b["bedrag"]) if b["bedrag"] is not None else None
    return Fraction(b["aantal"]) / Fraction(b["deler"]) if b["aantal"] is not None and b["deler"] else None


def _vindplaats(r):
    return f"regel {r['van']}" + (f"–{r['tot']}" if r["tot"] != r["van"] else "")


def bronvermelding(boeking, koppelingen):
    """Waar een boeking in de exports staat, en wat de belegger er daarna aan wijzigde."""
    uit = []
    for k in koppelingen:
        r = k["regel"]
        # Een mutatie die een splitsing of overboeking verklaart, heeft zelf geen boeking om mee te vergelijken.
        post = _posten(r)[k["post"]] if r["betekenis"] in ("uitvoering", *GELDSOORTEN) else None
        naam = r["kosten"][k["post"] - 1]["naam"] if k["post"] else None
        verschil = None
        if post and k["aangemaakt"] and any(boeking[v] != post[v] for v in ("datum", "aantal", "bedrag", "valuta")):
            wat = gemeld(str(post["bedrag"]), post["valuta"])
            verschil = f"Door jou gewijzigd. In de bron: {dagtekst(r['datum'])}, {f'{getal(post['aantal'], 6)} × ' if post['aantal'] else ''}{wat}."
        uit.append({"broker": k["broker"], "rekening": k["naam"], "overzicht": OVERZICHT[r["overzicht"]], "bestand": k["bestand"], "vindplaats": _vindplaats(r), "aangemaakt": k["aangemaakt"],
                    "detail": " · ".join(filter(None, (naam, r["tijd"], r["valutadatum"] and r["valutadatum"] != r["datum"] and f"valutadatum {dagtekst(r['valutadatum'])}"))), "verschil": verschil})
    return uit


class _Regel:
    def __init__(self, key, bestand, r, opgeslagen=None):
        self.key, self.bestand, self.r, self.opgeslagen = key, bestand, r, opgeslagen
        self.status = self.reden = None
        self.koppel = {}          # post -> (nummer van de boeking, of de import haar maakt)
        self.vervangt = None      # de eerdere bronregel waarvan deze een gewijzigde versie is
        self.kandidaten, self.wissel, self.samen, self.acties, self.vraag, self.wacht_op = [], None, [], [], None, None
        self.onzeker = self.weg = False

    def zet(self, status, reden):
        self.status, self.reden = status, reden
        return self

    @property
    def plek(self):
        return f"{self.bestand}, {_vindplaats(self.r)}"

    @property
    def stuk(self):
        """Of deze regel op stukken wijst."""
        return self.r["betekenis"] in ("uitvoering", "stukmutatie", "afrekening")

    @property
    def orde(self):
        """Los van de regelvolgorde. In dezelfde minuut gaat een koop voor."""
        return self.r["datum"] or "", self.r["tijd"] or "", (self.r["aantal"] or "").startswith("-"), self.r["kenmerk"], self.key


class _Voorstel:
    def __init__(self, bestanden, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, vandaag):
        self.aandelen, self.rekeningen, self.rekening, self.vandaag = aandelen, rekeningen, rekening, vandaag
        self.keuzes = keuzes["regels"]
        self.boekingen = {isin: list(r["boekingen"]) for isin, r in registraties.items()}
        self.was = registraties
        self.eigen = [o for o in opgeslagen if o["rekening"] == rekening]
        self.nieuw = -1                     # nieuwe boekingen krijgen een negatief nummer tot Opslag er een geeft
        self.toegevoegd = set()             # de aandelen waarvan de boekingen wijzigen
        self.beginfout = {}
        self._begin(keuzes["begin"])
        self.regels = self._verenig(bestanden)
        self._herken()
        self.regels.sort(key=lambda x: x.orde)
        self._gewijzigd()
        self._duid()
        self._koppel_eigen()
        for isin in sorted({x.r["isin"] for x in self.regels if x.r["isin"]}):
            self._stukken(isin)
            self._geld(isin)

    # -- Welke regels er zijn

    def _begin(self, begin):
        """Beginposities die de belegger hier opgeeft, met de regels van stap 2."""
        for isin, b in sorted(begin.items()):
            if isin not in self.aandelen:
                continue
            boeking = {"soort": "beginpositie", "datum": b["datum"], "volgorde": None, "rekening": self.rekening, "naar": None, "aantal": b["aantal"], "deler": Decimal(1),
                       "bedrag": None, "valuta": None, "code": None}
            na, gevolg = wijzig_bezit(self.boekingen.get(isin, []), self.rekeningen, boeking, None, None, self.vandaag)
            if gevolg["fouten"]:
                self.beginfout[isin] = " ".join(gevolg["fouten"])
            else:
                self.boekingen[isin] = [{**x, "id": x["id"] or self._nummer()} for x in na]
                self.toegevoegd.add(isin)

    def _nummer(self):
        self.nieuw -= 1
        return self.nieuw + 1

    def _verenig(self, bestanden):
        """Elke regel uit elk bestand. Wat in meer bestanden staat, telt zo vaak als in het bestand waar het het vaakst staat."""
        per = defaultdict(lambda: defaultdict(list))
        for i, b in enumerate(bestanden):
            for r in b["regels"]:
                per[r["kenmerk"]][i].append(_Regel(f"{i}:{r['van']}", b["naam"], r))
        uit, self.in_bestanden = [], {}
        for kenmerk, delen in per.items():
            self.in_bestanden[kenmerk] = set(delen)
            meeste = max(delen, key=lambda i: (len(delen[i]), -i))
            for i, regels in delen.items():
                uit += regels
                for x, zelfde in zip(regels, delen[meeste] if i != meeste else ()):
                    x.zet("geld" if x.r["betekenis"] == "geld" else "verwerkt", f"Dezelfde regel staat ook in {zelfde.plek}.").weg = True
        return uit

    def _herken(self):
        """Koppel elke regel aan een eerdere import op deze rekening. Een open regel van toen doet mee, ook als zij nu niet is aangeboden."""
        eerder = defaultdict(list)
        for o in sorted(self.eigen, key=lambda o: (o["open"] is not None, o["id"])):
            eerder[o["regel"]["kenmerk"]].append(o)
        for x in sorted(self.regels, key=lambda x: x.key):
            if not x.weg and eerder[x.r["kenmerk"]]:
                x.opgeslagen = eerder[x.r["kenmerk"]].pop(0)
        self.niet_aangeboden = [o for rest in eerder.values() for o in rest]
        self.regels += [_Regel(f"s{o['id']}", o["bestand"], o["regel"], o) for o in self.niet_aangeboden if o["open"] is not None]

    def _bekend(self, x):
        return x.opgeslagen is not None and x.opgeslagen["open"] is None

    @staticmethod
    def _gelijkenis(r):
        """Wat twee versies van dezelfde bronregel gemeen hebben."""
        if r["betekenis"] == "geld" or not r["isin"] or not r["datum"]:
            return None
        return r["overzicht"], r["betekenis"], r["isin"], r["datum"], r["order"] or r["tijd"], r["valuta"]

    def _gewijzigd(self):
        """Een regel die nu anders is dan toen, of in twee bestanden verschilt, is geen vanzelfsprekende nieuwe boeking."""
        vroeger = defaultdict(list)
        for o in self.niet_aangeboden:
            if o["open"] is None and (k := self._gelijkenis(o["regel"])):
                vroeger[k].append(o)
        nu = defaultdict(list)
        for x in self.regels:
            if not x.weg and not x.opgeslagen and (k := self._gelijkenis(x.r)):
                nu[k].append(x)
        for k, regels in nu.items():
            for x in regels:
                ander = next((y for y in regels if not self.in_bestanden[x.r["kenmerk"]] & self.in_bestanden[y.r["kenmerk"]]), None)
                keuze = self.keuzes.get(x.key, {})
                if vroeger[k]:
                    o = vroeger[k][0]
                    if keuze.get("soort") == "gewijzigd":
                        x.vervangt = vroeger[k].pop(0)
                        x.koppel = {p["post"]: (p["boeking"], p["aangemaakt"]) for p in o["koppelingen"] if p["post"] < 1 + len(x.r["kosten"])}
                        x.zet("verwerkt", "Een gewijzigde versie van een eerder verwerkte bronregel. Je boeking blijft zoals zij is; controleer haar bij Transacties.")
                    elif keuze.get("soort") != "apart":
                        x.zet("controleren", f"Deze regel lijkt op {o['bestand']}, {_vindplaats(o['regel'])}, maar is gewijzigd. Daar stond {_inhoud(o['regel'])}, hier {_inhoud(x.r)}.")
                        x.acties = ["gewijzigd", "apart"]
                elif ander and keuze.get("soort") != "apart":
                    x.zet("controleren", f"De bestanden spreken elkaar tegen: {ander.plek} noemt {_inhoud(ander.r)}, deze regel {_inhoud(x.r)}.")
                    x.acties = ["apart"]

    # -- Wat een regel betekent

    def _duid(self):
        """Alles wat al vaststaat zonder naar stukken of eigen invoer te kijken."""
        self.handel = defaultdict(list)     # per order en ISIN de transactieregels, ook uit eerdere imports
        self.mutaties = []
        for r, plek in [*((x.r, x.plek) for x in self.regels if not x.weg), *((o["regel"], f"{o['bestand']}, {_vindplaats(o['regel'])}") for o in self.niet_aangeboden if o["open"] is None)]:
            if r["overzicht"] == "transacties" and r["aantal"]:
                (self.handel[r["order"], r["isin"]] if r["order"] else self.mutaties).append((r, plek))
        self.afrekeningen, self.orderkosten = defaultdict(list), defaultdict(list)
        for x in self.regels:
            if not x.weg and x.r["order"] and not x.r["gebrek"]:
                if x.r["betekenis"] == "afrekening":
                    self.afrekeningen[x.r["order"], x.r["isin"]].append(x)
                elif x.r["betekenis"] in ("transactiekosten", "kosten"):
                    self.orderkosten[x.r["order"], x.r["isin"]].append(x)
        self.geboekt = [(isin, b) for isin, boekingen in self.boekingen.items() for b in boekingen if b["rekening"] == self.rekening]
        for x in self.regels:
            if x.status:
                x.onzeker = x.status == "controleren" and x.stuk
                continue
            r, soort = x.r, x.r["betekenis"]
            if self._bekend(x) and soort != "stukmutatie":
                self._al_verwerkt(x)
            elif r["gebrek"]:
                x.zet("controleren", f"{r['gebrek']} Controleer de export of boek de transactie zelf.").onzeker = x.stuk
            elif soort == "geld":
                x.zet("geld", "Deze geldbeweging hoort bij de rekening als geheel. AIMM houdt hier alleen stukken, dividend en kosten per aandeel bij.")
            elif soort == "afrekening":
                self._afrekening(x)
            elif soort == "transactiekosten" or soort == "kosten" and r["order"]:
                self._orderkosten(x)
            elif soort == "onbekend":
                x.zet("controleren", f"AIMM kent “{r['omschrijving']}” niet. Hoort dit bij je aandeel, boek het dan zelf bij Transacties.")
            if not x.status and soort != "stukmutatie" and r["isin"] not in self.aandelen:
                x.zet("controleren", "Dit aandeel staat nog niet in Mijn aandelen. Kies een notering om het toe te voegen.").onzeker = x.stuk
                x.vraag = "notering"

    def _al_verwerkt(self, x):
        links = {p["post"]: p for p in x.opgeslagen["koppelingen"]}
        if links[0]["boeking"] is None:
            if self.keuzes.get(x.key, {}).get("soort") == "opnieuw" and x.r["isin"] in self.aandelen:
                x.acties = ["terug"]
                return
            x.zet("verwerkt", "Je hebt deze boeking eerder verwijderd. Zij blijft weg, tenzij je haar opnieuw opneemt.").acties = ["opnieuw"]
            return
        boeking = next((b for _, b in self.geboekt if b["id"] == links[0]["boeking"]), None)
        verschil = boeking and bronvermelding(boeking, [{**links[0], "regel": x.r, "bestand": "", "broker": "", "naam": ""}])[0]["verschil"]
        x.zet("verwerkt", " ".join(filter(None, ("Eerder bevestigd voor deze rekening." if links[0]["aangemaakt"] else "Eerder gekoppeld aan je eigen invoer.", verschil and f"{verschil} Je wijziging blijft staan."))))

    @staticmethod
    def _dekt(eigen, alle, bron):
        """Of een bedrag of aantal ook in het transactieoverzicht staat: als geheel per order, of als één van de uitvoeringen."""
        return eigen in bron or sum(alle) == sum(bron)

    def _afrekening(self, x):
        """Een geldbeweging bij een koop of verkoop wijzigt nooit het aantal stukken."""
        r, q = x.r, Decimal(x.r["aantal"])
        if r["order"]:
            handel = self.handel.get((r["order"], r["isin"]), [])
            if handel and self._dekt(q, [Decimal(y.r["aantal"]) for y in self.afrekeningen[r["order"], r["isin"]]], [Decimal(t["aantal"]) for t, _ in handel]):
                return x.zet("verwerkt", f"Hoort bij de transactie in {handel[0][1]}. Er komen geen stukken bij.")
            if handel:
                x.zet("controleren", f"Het aantal wijkt af van de transactie in {handel[0][1]}.").onzeker = True
                return x
        elif zelfde := next((m for m in self.mutaties if m[0]["isin"] == r["isin"] and m[0]["datum"] == r["datum"] and Decimal(m[0]["aantal"]) == q), None):
            self.mutaties.remove(zelfde)
            return x.zet("verwerkt", f"Hoort bij de regel in {zelfde[1]}.")
        soort = "koop" if q > 0 else "verkoop"
        eigen = next((e for e in self.geboekt if e[0] == r["isin"] and e[1]["soort"] == soort and e[1]["datum"] == _dag(r["datum"]) and _hoeveel(e[1]) == abs(q)), None)
        if eigen and (r["order"] or not r["label"]):
            self.geboekt.remove(eigen)
            return x.zet("verwerkt", f"Hoort bij je boeking van {dagtekst(r['datum'])}. Er komen geen stukken bij.")
        x.zet("controleren", "Deze afrekening bewijst geen aantal stukken. Voeg het transactieoverzicht over deze dag toe.").onzeker = True
        if r["label"]:
            self._mogelijke_wissel(x)
        return x

    def _orderkosten(self, x):
        r, sleutel = x.r, (x.r["order"], x.r["isin"])
        handel = self.handel.get(sleutel, []) if r["order"] else []
        if not handel:
            return x.zet("controleren", "Kosten bij een transactie. Voeg het transactieoverzicht over deze dag toe; daar staan zij bij de koop of verkoop.")
        in_handel = [sum(Decimal(k["bedrag"]) for k in t["kosten"] if k["naam"] == "Transactiekosten") for t, _ in handel]
        alle = [(y.r["betekenis"], Decimal(y.r["bedrag"])) for y in self.orderkosten[sleutel]]
        vast = [b for soort, b in alle if soort == "transactiekosten"]
        if sum(b for _, b in alle) == sum(in_handel) or r["betekenis"] == "transactiekosten" and self._dekt(Decimal(r["bedrag"]), vast, in_handel):
            return x.zet("verwerkt", f"Dezelfde kosten staan al bij de transactie in {handel[0][1]}.")
        if r["betekenis"] == "kosten" and sum(vast) == sum(in_handel):
            return x  # afzonderlijke kosten, die niet in het transactieoverzicht zitten
        return x.zet("controleren", f"Deze kosten wijken af van die bij de transactie in {handel[0][1]}.")

    # -- Eigen invoer

    def _koppel_eigen(self):
        """Wat eigen boekingen nog kunnen verklaren, en de keuzes van de belegger daarin. Eerst alle keuzes: zij bepalen wat voor de rest overblijft."""
        van_import = {p["boeking"] for o in self.eigen for p in o["koppelingen"] if p["aangemaakt"]}
        self.rest = {b["id"]: _hoeveel(b) for boekingen in self.boekingen.values() for b in boekingen
                     if b["rekening"] == self.rekening and b["id"] > 0 and b["id"] not in van_import and _hoeveel(b) and b["soort"] in ("koop", "verkoop", *GELDSOORTEN)}
        for o in self.eigen:
            for p in o["koppelingen"]:
                if p["boeking"] in self.rest and o["regel"]["betekenis"] != "stukmutatie":
                    self.rest[p["boeking"]] -= _hoeveel(_posten(o["regel"])[p["post"]])
        for x in self.regels:
            keuze = self.keuzes.get(x.key, {})
            if x.status or x.r["betekenis"] == "stukmutatie" or keuze.get("soort") != "koppel":
                continue
            posten = _posten(x.r)
            boeking = next((b for b, past in self._kandidaten(x, posten[0]) if past and b["id"] == keuze.get("boeking")), None)
            if not boeking:
                continue
            x.koppel[0] = boeking["id"], False
            self._verbruik(boeking["id"], posten[0])
            tekst = "Gekoppeld aan je eigen invoer. Die boeking blijft zoals zij is."
            if boeking["bedrag"] != posten[0]["bedrag"] and posten[0]["soort"] in ("koop", "verkoop"):
                tekst += f" Je eigen prijs is {gemeld(str(boeking['bedrag']), boeking['valuta'])}, in de bron staat {gemeld(str(posten[0]['bedrag']), posten[0]['valuta'])}."
            # Bij een gekoppelde transactie horen ook de kosten die de belegger die dag zelf boekte.
            for n, post in enumerate(posten[1:], 1):
                eigen = next((b for b in self.boekingen[x.r["isin"]] if self.rest.get(b["id"]) and b["soort"] == "kosten" and b["datum"] == boeking["datum"] and b["valuta"] == post["valuta"]), None)
                if eigen:
                    if self.rest[eigen["id"]] < _hoeveel(post):
                        tekst += f" Je eigen kosten blijven {gemeld(str(eigen['bedrag']), eigen['valuta'])}; de bron noemt {gemeld(str(post['bedrag']), post['valuta'])}."
                    x.koppel[n] = eigen["id"], False
                    self._verbruik(eigen["id"], post)
            x.reden, x.acties = tekst, ["los"]
            if len(x.koppel) == len(posten):
                x.status = "verwerkt"
        for x in self.regels:
            if x.koppel.get(0, (None, True))[1] is False and x.reden and x.r["betekenis"] == "uitvoering" and (rest := self.rest.get(x.koppel[0][0])):
                x.reden += f" Van je boeking is {getal(Decimal(rest.numerator) / rest.denominator, 6)} st. nog niet door de bron verklaard."

    def _verbruik(self, id, post):
        rest, q = self.rest[id], _hoeveel(post)
        self.rest[id] = rest - q if abs(q) < abs(rest) else Fraction(0)

    def _kandidaten(self, x, post):
        """Eigen boekingen die dezelfde gebeurtenis kunnen zijn, en of zij haar helemaal kunnen verklaren."""
        dagen = [_dag(d) for d in (x.r["datum"], x.r["valutadatum"]) if d]
        uit = []
        for b in self.boekingen.get(x.r["isin"], []):
            rest = self.rest.get(b["id"])
            if not rest or b["soort"] != post["soort"] or not b["datum"]:
                continue
            q, afstand = _hoeveel(post), min(abs((b["datum"] - d).days) for d in dagen)
            geld = post["soort"] in GELDSOORTEN
            if afstand == 0 and (not geld or b["valuta"] == post["valuta"]) or afstand <= _DAGEN and rest == q:
                uit.append((b, rest * q > 0 and abs(rest) >= abs(q) and (not geld or rest == q)))
        return uit

    def _vraag_eigen(self, x):
        """Of de belegger eerst moet zeggen of dit zijn eigen boeking is."""
        if 0 in x.koppel or self.keuzes.get(x.key, {}).get("soort") == "apart":
            x.acties = x.acties or ["los"]
            return False
        gevonden = self._kandidaten(x, _posten(x.r)[0])
        if not gevonden:
            return False
        x.kandidaten = [{**{k: b[k] for k in ("id", "soort", "valuta")}, "datum": b["datum"].isoformat(), "aantal": b["aantal"] and _tekst(b), "bedrag": str(b["bedrag"]), "past": past} for b, past in gevonden]
        x.acties = [*(["koppel"] if any(past for _, past in gevonden) else []), "apart"]
        x.zet("controleren", "Je hebt dit misschien al zelf geboekt. Koppel deze regel aan je eigen invoer, of neem haar apart op als het een andere boeking is." if "koppel" in x.acties else
              "Je hebt rond deze dag een boeking die deze regel niet helemaal verklaart. Pas die aan bij Transacties, of neem deze regel apart op.")
        return True

    # -- Stukken

    def _stukken(self, isin):
        """Eén doorloop in de tijd per kant van de beginpositie. Na een open mutatie wacht de rest van die kant."""
        begin = next((b["datum"] for b in self.boekingen.get(isin, []) if b["soort"] == "beginpositie" and b["rekening"] == self.rekening), None)
        regels = [x for x in self.regels if x.r["isin"] == isin and x.stuk and not x.weg]
        voor = [x for x in regels if begin and x.r["datum"] and _dag(x.r["datum"]) <= begin]
        for kant in (voor, [x for x in regels if x not in voor]):
            blok, rij = None, []
            for x in [*kant, None]:
                if x and not x.status and x.r["betekenis"] == "uitvoering" and not blok:
                    if not self._vraag_eigen(x):
                        rij.append(x)
                        continue
                blok = self._boek(isin, rij, wacht=True) or blok
                rij = []
                if x is None:
                    break
                if blok and x.r["betekenis"] != "stukmutatie" and (x.status is None or x.kandidaten):
                    self._wacht(x, blok)
                elif x.status is None and x.r["betekenis"] == "stukmutatie":
                    # Ook na een open regel: de kanten van één splitsing zijn alleen samen te koppelen.
                    self._mutatie(x, [y for y in kant if y.r["betekenis"] == "stukmutatie"])
                if x.status == "controleren":
                    x.onzeker, blok = True, blok or x

    def _wacht(self, x, blok):
        if x.r["betekenis"] == "uitvoering" and self._vraag_eigen(x):
            x.onzeker = True
            return
        x.zet("controleren", f"Wacht op {blok.plek}. Zolang die regel open staat, is de stand hierna niet zeker.")
        x.kandidaten, x.acties, x.koppel, x.onzeker, x.wacht_op = [], [], {}, True, blok.key

    def _boek(self, isin, rij, wacht=False):
        """Voeg de regels als boekingen toe. Lukt dat niet samen, dan één voor één; de eerste die niet kan, blijft open en is de uitkomst."""
        def nieuw(x):
            uit = []
            for n, post in enumerate(_posten(x.r)):
                if n not in x.koppel:
                    uit.append((n, {**post, "id": self._nummer(), "rekening": self.rekening}))
            return uit

        def voeg(regels):
            posten = [(x, n, b) for x in regels for n, b in nieuw(x)]
            na, fouten = boek_bij(self.boekingen.get(isin, []), self.rekeningen, [b for _, _, b in posten])
            fouten = ["Deze datum ligt in de toekomst."] if any(b["datum"] > self.vandaag for _, _, b in posten) else fouten
            if not fouten:
                if posten:
                    self.boekingen[isin] = na
                    self.toegevoegd.add(isin)
                for x, n, b in posten:
                    x.koppel[n] = b["id"], True
                for x in regels:
                    x.zet("verwerkt" if not x.koppel[0][1] else "nieuw", x.reden)
            return fouten

        if not rij or not voeg(rij):
            return None
        blok = None
        for x in rij:
            if blok and wacht:
                self._wacht(x, blok)
            elif fouten := voeg([x]):
                toekomst = _dag(x.r["datum"]) > self.vandaag
                fouten = [f for f in fouten if not any(f in ander for ander in fouten if ander != f)]
                x.zet("controleren", " ".join([*fouten, *([] if toekomst else ["Vul de eerdere historie aan of leg een beginpositie vast."])])).onzeker = x.stuk
                x.vraag = None if toekomst else "begin"
                x.koppel = {}
                blok = x
        return blok

    def _mutatie(self, x, groep):
        """Stukken die wijzigden zonder uitgevoerde order: alleen een eigen splitsing of overboeking die precies hetzelfde doet, verklaart dat."""
        isin, dag = x.r["isin"], _dag(x.r["datum"])
        if not x.r["gebrek"] and isin in self.aandelen:
            mogelijk = [b for b in self.boekingen.get(isin, []) if b["soort"] in ("splitsing", "overboeking") and b["datum"] and abs((b["datum"] - dag).days) <= _DAGEN_MUTATIE
                        and (b["soort"] == "splitsing" or self.rekening in (b["rekening"], b["naar"]))]
            x.kandidaten = [{"id": b["id"], "soort": b["soort"], "datum": b["datum"].isoformat(), "aantal": _tekst(b), "bedrag": None, "valuta": None, "past": True} for b in mogelijk]
            x.samen = [y.key for y in groep if y is not x and not y.weg and y.r["datum"] == x.r["datum"]]

            def doel(y):
                keuze = self.keuzes.get(y.key, {})
                if keuze.get("soort") in ("koppel", "los"):
                    return keuze.get("boeking")
                return y.opgeslagen["koppelingen"][0]["boeking"] if self._bekend(y) else None
            if (id := doel(x)) and id in {b["id"] for b in mogelijk}:
                leden = [y for y in groep if doel(y) == id and y.r["aantal"]]
                in_bron = sum((Fraction(y.r["aantal"]) for y in leden), Fraction(0)) + sum(
                    (Fraction(o["regel"]["aantal"]) for o in self.niet_aangeboden if o["regel"]["betekenis"] == "stukmutatie" and any(p["boeking"] == id for p in o["koppelingen"])), Fraction(0))
                geboekt = mutatie_op(self.boekingen[isin], self.rekeningen, id, self.rekening)
                naam = "splitsing" if next(b for b in mogelijk if b["id"] == id)["soort"] == "splitsing" else "overboeking"
                if geboekt is not None and geboekt == in_bron:
                    x.koppel[0] = id, False
                    x.acties = ["los"]
                    return x.zet("verwerkt", f"Verklaard door je {naam}. De stand blijft gelijk.")
                verschil = "die stand staat niet vast" if geboekt is None else f"je {naam} wijzigt hier {_met_teken(geboekt)}"
                x.acties = ["koppel", "los"]
                return x.zet("controleren", f"De gekoppelde bronregels wijzigen samen {_met_teken(in_bron)} stuks, maar {verschil}. Koppel alle bijbehorende regels of verbeter je boeking.")
            if mogelijk:
                x.acties = ["koppel"]
        self._mogelijke_wissel(x)
        if x.r["gebrek"]:
            x.reden = f"{x.r['gebrek']} {x.reden}"
        return x

    def _mogelijke_wissel(self, x):
        """Beide kanten van een mogelijke omzetting, voor zover de bron ze noemt."""
        r, q = x.r, x.r["aantal"] and Decimal(x.r["aantal"])
        def kant(y):
            return {"isin": y.r["isin"], "aantal": y.r["aantal"] and getal(abs(Decimal(y.r["aantal"])), 6), "plek": y.plek}
        zelfde = [y for y in self.regels if y is not x and not y.weg and y.r["betekenis"] == r["betekenis"] and y.r["aantal"] and y.r["datum"] == r["datum"] and y.r["order"] is None
                  and q and Decimal(y.r["aantal"]) * q < 0]
        eigen = next((y for y in zelfde if y.r["isin"] == r["isin"]), None)
        if eigen:
            x.zet("controleren", f"De bron toont geen uitgevoerde order. Samen met {eigen.plek} kan dit een splitsing of samenvoeging zijn. Boek die bij Transacties en koppel daarna deze regels.")
            return
        # Bij meer mogelijke tegenregels is niet bekend welke erbij hoort; alleen gelijke aantallen op hetzelfde moment wijzen er één aan.
        passend = [y for y in zelfde if y.r["tijd"] == r["tijd"]]
        gelijk = [y for y in passend if Decimal(y.r["aantal"]) == -q]
        ander = gelijk[0] if len(gelijk) == 1 else passend[0] if len(passend) == 1 else None
        kanten = (kant(x), ander and kant(ander))
        x.wissel = dict(zip(("van", "naar"), kanten if q is None or q < 0 else kanten[::-1]))
        x.zet("controleren", "De bron toont geen uitgevoerde order. Mogelijk is dit aandeel omgezet naar een ander ISIN. AIMM boekt geen verkoop of aankoop en laat de stand open."
              if ander or r["label"] else "De bron toont geen uitgevoerde order. Het kan een omzetting naar een ander ISIN, een splitsing of een overboeking zijn. "
              "Een splitsing of overboeking boek je bij Transacties; koppel daarna deze regel.")

    # -- Geldbedragen

    def _geld(self, isin):
        regels = [x for x in self.regels if x.r["isin"] == isin and not x.status and x.r["betekenis"] in GELDSOORTEN]
        nieuw = [x for x in regels if not self._vraag_eigen(x)]
        self._boek(isin, nieuw)
        for x in regels:
            if x.r["betekenis"] != "dividendbelasting" or x.status not in ("nieuw", "verwerkt"):
                continue
            sleutel = [x.r[k] for k in ("isin", "datum", "tijd", "valutadatum", "valuta")]
            bij = [y for y in self.regels if not y.weg and y.r["betekenis"] == "dividend" and [y.r[k] for k in ("isin", "datum", "tijd", "valutadatum", "valuta")] == sleutel and Decimal(y.r["bedrag"] or 0) > 0]
            tekst = "Een inhouding" if Decimal(x.r["bedrag"]) > 0 else "Een tegenboeking van ingehouden belasting"
            x.reden = " ".join(filter(None, (x.reden, f"{tekst} bij het dividend van {gemeld(bij[0].r['bedrag'], bij[0].r['valuta'])} in {bij[0].plek}." if len(bij) == 1 else
                                             f"{tekst}. Bij welk dividend zij hoort, staat niet vast.")))


def _tekst(b):
    if b["soort"] == "splitsing":
        return f"{getal(b['aantal'], 6)} voor {getal(b['deler'], 6)}"
    return getal(b["aantal"] / b["deler"], 6)


def _met_teken(q):
    return ("+" if q > 0 else "") + getal(Decimal(q.numerator) / q.denominator, 6)


def _inhoud(r):
    if r["gebrek"]:
        return "een onleesbare regel"
    if r["aantal"]:
        kosten = "".join(f", {k['naam']} {gemeld(k['bedrag'], k['valuta'])}" for k in r["kosten"])
        return _met_teken(Fraction(r["aantal"])) + (f" × {gemeld(r['koers'], r['valuta'])}" if r["koers"] else "") + kosten
    return gemeld(r["bedrag"], r["valuta"]) if r["bedrag"] else r["omschrijving"] or "geen bedrag"


def elders(regels, opgeslagen, registraties, rekeningen, rekening):
    """Per andere rekening bij dezelfde broker hoeveel regels uit een bestand daar al staan, als import of als even grote eigen boeking."""
    uit = []
    for id, wat in rekeningen.items():
        if id == rekening or wat["broker"] != rekeningen[rekening]["broker"]:
            continue
        daar = [o["regel"] for o in opgeslagen if o["rekening"] == id and o["open"] is None]
        kenmerken, orders = Counter(r["kenmerk"] for r in daar), {r["order"] for r in daar if r["order"]}
        eigen = Counter((isin, b["soort"], b["datum"], b["aantal"] and _hoeveel(b), b["bedrag"], b["valuta"]) for isin, reg in registraties.items() for b in reg["boekingen"] if b["rekening"] == id)
        n = 0
        for r in regels:
            if kenmerken[r["kenmerk"]]:
                kenmerken[r["kenmerk"]] -= 1
                n += 1
            elif r["overzicht"] == "rekening" and r["order"] in orders:
                n += 1
            elif not r["gebrek"] and r["betekenis"] in ("uitvoering", *GELDSOORTEN) and r["order"] not in orders:
                post = _posten(r)[0]
                sleutel = (r["isin"], post["soort"], post["datum"], post["aantal"] and _hoeveel(post), post["bedrag"], post["valuta"])
                if eigen[sleutel]:
                    eigen[sleutel] -= 1
                    n += 1
        if n:
            uit.append({"rekening": wat["naam"], "aantal": n})
    return uit


def importvoorstel(bestanden, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, peildatum, vandaag):
    """Wat de regels uit deze bestanden op deze rekening zouden veranderen, en wat Opslag daarvoor bewaart.

    `opgeslagen`: de bronregels van eerdere imports bij deze broker. `aandelen`: per ISIN de naam en noteringscode, met de zojuist gekozen noteringen.
    `registraties`: per ISIN de boekingen en de open bronregels. Geeft het voorstel voor de belegger en het plan voor Opslag."""
    v = _Voorstel(bestanden, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, vandaag)
    datums = [x.r["datum"] for x in v.regels if x.r["datum"]]
    peildatum = peildatum or min(max(map(_dag, datums), default=vandaag), vandaag)
    plan = {"boekingen": {isin: v.boekingen[isin] for isin in sorted(v.toegevoegd)}, "regels": [], "weg": [], "open": defaultdict(list)}
    for x in v.regels:
        o = x.opgeslagen
        if x.weg:
            continue
        if x.status == "controleren":
            if x.stuk and x.onzeker and x.r["isin"]:
                plan["open"][x.r["isin"]].append({"rekening": rekening, "datum": _dag(x.r["datum"]), "tekst": x.reden})
            if not o or (o["open"], o["onzeker"]) != (x.reden, x.onzeker):
                plan["regels"].append({"id": o and o["id"], "bestand": x.bestand, "regel": x.r, "open": x.reden, "onzeker": x.onzeker, "koppelingen": []})
        elif x.koppel and not (o and o["open"] is None and {p["post"]: p["boeking"] for p in o["koppelingen"]} == {n: id for n, (id, _) in x.koppel.items()}):
            plan["regels"].append({"id": o and o["id"], "bestand": x.bestand, "regel": x.r, "open": None, "onzeker": x.r["betekenis"] == "stukmutatie",
                                   "koppelingen": [{"post": n, "boeking": id, "aangemaakt": gemaakt} for n, (id, gemaakt) in sorted(x.koppel.items())]})
            if x.vervangt:
                plan["weg"].append(x.vervangt["id"])
        elif o and o["open"] is not None:
            plan["weg"].append(o["id"])   # inmiddels verklaard door een andere regel

    posities, historie = [], []
    geraakt = {x.r["isin"] for x in v.regels if x.r["isin"] in aandelen and (x.koppel or x.onzeker)} | v.toegevoegd
    for isin in sorted(geraakt, key=lambda i: aandelen[i]["naam"]):
        eerst, daarna = registraties.get(isin, {"boekingen": [], "open": []}), v.boekingen.get(isin, [])
        open_na = [*(p for p in eerst["open"] if p["rekening"] != rekening), *plan["open"][isin]]
        was, wordt = bezit(eerst["boekingen"], rekeningen, eerst["open"]), bezit(daarna, rekeningen, open_na)
        posities.append({"isin": isin, "naam": aandelen[isin]["naam"], "code": aandelen[isin]["code"],
                         "rekening": {"was": stand_op_dag(eerst["boekingen"], rekeningen, eerst["open"], rekening, peildatum), "wordt": stand_op_dag(daarna, rekeningen, open_na, rekening, peildatum)},
                         "samen": {"was": {k: was[k] for k in ("totaal", "bekend")}, "wordt": {k: wordt[k] for k in ("totaal", "bekend")}}, "redenen": wordt["redenen"],
                         "later": any(b["datum"] and b["datum"] > peildatum for b in daarna if b["soort"] not in GELDSOORTEN),
                         "voorgeschiedenis": [{k: g[k] for k in ("datum", "begin", "uitkomst", "tekort", "sluit_aan")} for g in wordt["voorgeschiedenis"] if g["rekening"] == rekening and g not in was["voorgeschiedenis"]]})
        # Zonder eerdere stukken op deze rekening rust de stand op de aanname dat de historie bij de eerste regel begint.
        def raakt(b):
            return b["soort"] not in (*GELDSOORTEN, "splitsing") and rekening in (b["rekening"], b["naar"])
        if isin in v.toegevoegd and not any(raakt(b) for b in eerst["boekingen"]) and any(raakt(b) for b in daarna) and not any(b["soort"] == "beginpositie" and raakt(b) for b in daarna):
            historie.append({"isin": isin, "naam": aandelen[isin]["naam"], "vanaf": min(b["datum"] for b in daarna if raakt(b)).isoformat()})

    tellen = Counter(x.status for x in v.regels)
    gelijk = Counter((x.r["kenmerk"], x.bestand) for x in v.regels if x.r["betekenis"] == "uitvoering")
    gehad, regels = Counter(), []
    for x in sorted(v.regels, key=lambda x: (x.r["datum"] or "", x.r["tijd"] or "", x.r["overzicht"] == "rekening", x.bestand, x.r["van"])):
        k = x.r["kenmerk"], x.bestand
        gehad[k] += 1
        r = x.r
        soort = {"uitvoering": "Koop" if r["aantal"] and not r["aantal"].startswith("-") else "Verkoop" if r["aantal"] else "Transactie", "stukmutatie": "Mutatie in stukken",
                 "afrekening": "Afrekening"}.get(r["betekenis"]) or _SOORT.get(r["betekenis"]) or r["omschrijving"]
        negatief = r["bedrag"] and r["betekenis"] in _SOORT and Decimal(r["bedrag"]) < 0
        regels.append({"key": x.key, "bestand": x.bestand, "vindplaats": _vindplaats(r), "overzicht": OVERZICHT[r["overzicht"]], "eerder": x.key.startswith("s"),
                       **{veld: r[veld] for veld in ("datum", "tijd", "valutadatum", "product", "isin", "aantal", "koers", "valuta", "bedrag", "kosten", "omschrijving")},
                       "beurs": " · ".join(filter(None, (r["beurs"], r["uitvoeringsplaats"]))) or None, "soort": soort + (" · tegenboeking" if negatief else ""),
                       "deel": [gehad[k], gelijk[k]] if gelijk[k] > 1 else None, "aandeel": aandelen.get(r["isin"], {}).get("naam"),
                       "status": x.status, "reden": x.reden, "kandidaten": x.kandidaten, "wissel": x.wissel, "samen": x.samen, "acties": x.acties, "vraag": x.vraag, "wacht_op": x.wacht_op,
                       "aantal_boekingen": sum(gemaakt for _, gemaakt in x.koppel.values()) if x.status == "nieuw" else 0})
    akkoord = []
    if historie:
        akkoord.append({"soort": "historie", "tekst": f"Van {opsomming(h['naam'] for h in historie)} had ik op deze rekening geen stukken vóór de eerste regel in de export."})
    if tellen["controleren"]:
        akkoord.append({"soort": "gedeeltelijk", "tekst": "Alleen de gecontroleerde regels overnemen. De andere regels blijven open staan."})
    let_op, soorten = [], {b["overzicht"] for b in bestanden}
    if soorten == {"transacties"}:
        let_op.append("Dividend en inhoudingen kunnen ontbreken. Voeg daarvoor ook het rekeningoverzicht toe.")
    if soorten == {"rekening"}:
        let_op.append("Alleen geldmutaties. Zij wijzigen geen aantallen; voeg daarvoor het transactieoverzicht toe.")
    voorstel = {"peildatum": peildatum.isoformat(), "regels": regels, "posities": posities, "historie": historie, "beginfouten": v.beginfout, "akkoord": akkoord, "let_op": let_op,
                "aantallen": {"regels": len(regels), **{s: tellen[s] for s in ("nieuw", "verwerkt", "controleren", "geld")},
                              "boekingen": sum(r["aantal_boekingen"] for r in regels), "gekoppeld": sum(1 for x in v.regels if any(not g for _, g in x.koppel.values()) and x.status in ("nieuw", "verwerkt")
                                                                                                      and any(x.r is p["regel"] and p["open"] is None for p in plan["regels"]))},
                "wijzigt": bool(plan["regels"] or plan["weg"] or plan["boekingen"])}
    return voorstel, plan
