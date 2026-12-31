"""Wat bronregels van een broker aan de boekingen toevoegen: welke rekening, welke regels nieuw of al bekend zijn, en wat nog te controleren is.

- **Overlap.** Een bronregel is dezelfde als haar bronvelden gelijk zijn. Komt zij in één bestand twee keer voor, dan zijn het er twee; in twee
  bestanden telt zij even vaak als in het bestand waarin zij het vaakst staat. Naam van het bestand, volgorde en orderreferentie bewijzen niets.
- **Eén paar per bewijs.** Een uitvoering of kostenpost verklaart hoogstens één regel uit het andere overzicht. Wat over is, blijft open.
- **Eigen invoer.** Een boeking van de belegger verklaart zoveel als zij groot is. Alleen zijn keuze koppelt haar, ook bij de kosten van een transactie.
- **Elke post apart.** Een transactie en haar kosten zijn eigen boekingen: elk kan nieuw, gekoppeld of verwijderd zijn.
- **Opnieuw beoordeeld.** Een open regel, een verklaring en een koppeling met een splitsing gelden zolang de gegevens van nu ze dragen.
- **Stukken.** Alleen een uitgevoerde order wordt een koop of verkoop. Blijft een mutatie open, dan wacht wat er op die rekening na komt.

`bezit.py` beslist wat een boeking met de standen doet. Dit bestand rekent geen standen."""

from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from fractions import Fraction

from .bezit import DAGEN_MUTATIE, GELDSOORTEN, bezit, boek_bij, met_teken, open_punten, stand_op_dag, tegenspraak, wijzig_bezit
from .kerncijfers import dagtekst
from .notatie import gemeld, getal, opsomming

OVERZICHT = {"transacties": "Transactieoverzicht", "rekening": "Rekeningoverzicht"}
_SOORT = {"dividend": "Bruto dividend", "dividendbelasting": "Dividendbelasting", "kosten": "Kosten", "transactiekosten": "Transactiekosten"}
# Zoveel dagen kan eigen invoer van de bron afwijken en toch dezelfde boeking zijn.
_DAGEN = 3
# Regels die zelf niets boeken: een andere regel of een boeking verklaart ze.
_VERKLAARD = ("stukmutatie", "afrekening")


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


def _omvang(q, post):
    waarde = Decimal(q.numerator) / q.denominator
    return gemeld(str(waarde), post["valuta"]) if post["soort"] in GELDSOORTEN else f"{getal(waarde, 6)} st."


def _verdeel(delen, bron):
    """Per deel (`sleutel`, `soort`, omvang) dat in de bron (`soort`, omvang, vindplaats) staat de vindplaatsen, en of er van de bron iets overblijft.
    Elk deel van de bron verklaart er één. Wat daarna overblijft, hoort alleen bij elkaar als het per soort samen precies even groot is. Bij gelijke
    bronregels is niet bekend welke het is; dan staan ze er alle."""
    gedekt, over = {}, False
    for soort in {d[1] for d in delen} | {b[0] for b in bron}:
        deze = [(q, plek) for s, q, plek in bron if s == soort]
        rest, los = [q for q, _ in deze], []
        for sleutel, _, q in (d for d in delen if d[1] == soort):
            if q in rest:
                rest.remove(q)
                gedekt[sleutel] = [plek for p, plek in deze if p == q]
            else:
                los.append((sleutel, q))
        # Tegengestelde bedragen die samen op nul uitkomen, bewijzen niets.
        if los and rest and len({q > 0 for q in [*rest, *(q for _, q in los)]}) == 1 and sum(q for _, q in los) == sum(rest):
            gedekt |= {sleutel: [plek for q, plek in deze if q in rest] for sleutel, _ in los}
            rest = []
        over |= bool(rest)
    return gedekt, over


def _transacties(plekken):
    plekken = list(dict.fromkeys(plekken))
    return f"de transactie in {plekken[0]}" if len(plekken) == 1 else f"de transacties in {'; '.join(plekken)}" if len(plekken) < 4 else f"{len(plekken)} transacties van deze order"


def _handel(r):
    """Waarin een afrekening en haar uitvoering gelijk zijn, naast het aantal."""
    return r["datum"], r["valuta"], Decimal(r["koers"])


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
        elif post and not k["aangemaakt"]:
            # Eigen invoer kan meer regels verklaren, maar samen nooit meer dan zij groot is.
            samen = sum(_hoeveel(_posten(x["regel"])[x["post"]]) for x in koppelingen if not x["aangemaakt"] and x["regel"]["betekenis"] not in _VERKLAARD)
            if boeking["soort"] != post["soort"] or abs(samen) > abs(_hoeveel(boeking) or 0):
                verschil = f"Je boeking past niet meer bij de gekoppelde bronregels. Die zijn samen {_omvang(samen, post)}."
        uit.append({"broker": k["broker"], "rekening": k["naam"], "overzicht": OVERZICHT[r["overzicht"]], "bestand": k["bestand"], "vindplaats": _vindplaats(r), "aangemaakt": k["aangemaakt"],
                    "detail": " · ".join(filter(None, (naam, r["tijd"], r["valutadatum"] and r["valutadatum"] != r["datum"] and f"valutadatum {dagtekst(r['valutadatum'])}"))), "verschil": verschil})
    return uit


class _Regel:
    def __init__(self, key, bestand, r, opgeslagen=None):
        self.key, self.bestand, self.r, self.opgeslagen = key, bestand, r, opgeslagen
        self.status = self.reden = None
        # post -> (nummer van de boeking, of een import haar maakte). `vast`: wat al was gekoppeld en nog bestaat.
        self.vast = {k["post"]: (k["boeking"], k["aangemaakt"]) for k in opgeslagen["koppelingen"] if k["boeking"] is not None} if opgeslagen else {}
        self.koppel = {}
        self.naast = set(opgeslagen["naast"]) if opgeslagen else set()   # kenmerken van gelijkende regels uit dezelfde export: aparte uitvoeringen
        self.vervangt = None      # de eerdere bronregel waarvan deze een gewijzigde versie is
        self.kandidaten, self.wissel, self.samen, self.acties, self.vraag, self.wacht_op = [], None, [], [], None, None
        self.onzeker = self.weg = False

    def zet(self, status, reden):
        self.status, self.reden = status, reden
        return self

    def los(self):
        """Terug naar wat al was gekoppeld."""
        self.koppel = {} if self.r["betekenis"] in _VERKLAARD else dict(self.vast)

    @property
    def bekend(self):
        return self.opgeslagen is not None and self.opgeslagen["open"] is None

    @property
    def band(self):
        """De boeking die deze regel, of de versie die zij vervangt, eerder verklaarde."""
        return (self.vervangt or self).vast.get(0, (None,))[0]

    @property
    def gevolgen(self):
        """Per post die iets boekt of koppelt wat deze import ermee doet."""
        if self.status not in ("nieuw", "verwerkt"):
            return []
        eerder = (self.vervangt or self).vast
        uit = [{"post": n, "gevolg": "nieuw" if id < 0 else "blijft" if eerder.get(n, (None,))[0] == id else "gekoppeld"} for n, (id, _) in sorted(self.koppel.items())]
        return uit if self.vervangt or any(p["gevolg"] != "blijft" for p in uit) else []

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
        uit, groepen = [], defaultdict(set)
        for kenmerk, delen in per.items():
            meeste = max(delen, key=lambda i: (len(delen[i]), -i))
            for i, regels in delen.items():
                uit += regels
                for x, zelfde in zip(regels, delen[meeste] if i != meeste else ()):
                    x.zet("geld" if x.r["betekenis"] == "geld" else "verwerkt", f"Dezelfde regel staat ook in {zelfde.plek}.").weg = True
                if k := self._gelijkenis(regels[0].r):
                    groepen[i, k].add(kenmerk)
        for x in uit:
            x.naast.update(*(groepen[i, self._gelijkenis(x.r)] for i in per[x.r["kenmerk"]]))
        return uit

    def _herken(self):
        """Koppel elke regel aan een eerdere import op deze rekening. Een open regel van toen doet mee, ook als zij nu niet is aangeboden."""
        eerder = defaultdict(list)
        for o in sorted(self.eigen, key=lambda o: (o["open"] is not None, o["id"])):
            eerder[o["regel"]["kenmerk"]].append(o)
        for n, x in enumerate(self.regels):
            if not x.weg and eerder[x.r["kenmerk"]]:
                self.regels[n] = y = _Regel(x.key, x.bestand, x.r, eerder[x.r["kenmerk"]].pop(0))
                y.naast |= x.naast
        rest = [_Regel(f"s{o['id']}", o["bestand"], o["regel"], o) for r in eerder.values() for o in r]
        self.regels += [x for x in rest if not x.bekend]
        self.stil = [x for x in rest if x.bekend]     # eerder verwerkt en nu niet aangeboden

    @staticmethod
    def _gelijkenis(r):
        """Wat twee versies van dezelfde bronregel gemeen hebben."""
        if r["betekenis"] == "geld" or not r["isin"] or not r["datum"]:
            return None
        return r["overzicht"], r["betekenis"], r["isin"], r["datum"], r["order"] or r["tijd"], r["valuta"]

    def _apart(self, x, y):
        """Of beide regels ooit in één export stonden. Dan zijn het er twee; anders kan de ene een gewijzigde versie van de andere zijn."""
        a, b = x.r["kenmerk"], y.r["kenmerk"]
        return a == b or b in x.naast or a in y.naast

    def _gewijzigd(self):
        """Een regel die nu anders is dan toen, of in twee bestanden verschilt, is geen vanzelfsprekende nieuwe boeking. Dat geldt ook voor een regel
        die om die reden open bleef: alleen de keuze van de belegger neemt de twijfel weg."""
        vroeger, nu = defaultdict(list), defaultdict(list)
        for x in [*self.stil, *self.regels]:
            if not x.weg and (k := self._gelijkenis(x.r)):
                (vroeger if x.bekend else nu)[k].append(x)
        def keuze(x):
            return self.keuzes.get(x.key, {}).get("versie")
        for k, regels in nu.items():
            for x in regels:
                if keuze(x) == "gewijzigd" and (o := next((o for o in vroeger[k] if not self._apart(x, o)), None)):
                    vroeger[k].remove(o)
                    x.vervangt, x.acties = o, ["terug"]
                    if o in self.stil:
                        self.stil.remove(o)
                    else:
                        o.zet("verwerkt", f"Vervangen door de gewijzigde versie in {x.plek}.").weg = True
                    if x.r["betekenis"] not in _VERKLAARD and o.opgeslagen["koppelingen"]:
                        x.koppel = {n: p for n, p in o.vast.items() if n < len(_posten(x.r))}
                        x.zet("verwerkt", " ".join(filter(None, ("Een gewijzigde versie van een eerder verwerkte bronregel. Je boeking blijft zoals zij is; controleer haar bij Transacties.", self._mist(x)))))
        for k, regels in nu.items():
            for x in regels:
                if x.vervangt or keuze(x) == "andere":
                    continue
                if o := next((o for o in vroeger[k] if not self._apart(x, o)), None):
                    x.zet("controleren", f"Deze regel lijkt op {o.plek}, maar is gewijzigd. Daar stond {_inhoud(o.r)}, hier {_inhoud(x.r)}.")
                    x.acties = ["gewijzigd", "andere"]
                elif ander := next((y for y in regels if y is not x and not self._apart(x, y)), None):
                    x.zet("controleren", f"De bestanden spreken elkaar tegen: {ander.plek} noemt {_inhoud(ander.r)}, deze regel {_inhoud(x.r)}.")
                    x.acties = ["andere"]

    # -- Wat een regel betekent

    def _duid(self):
        """Alles wat al vaststaat zonder naar stukken of eigen invoer te kijken."""
        self.handel, self.mutaties = defaultdict(list), []     # per order en ISIN de transactieregels, ook uit eerdere imports
        afrekeningen, orderkosten = defaultdict(list), defaultdict(list)
        # Wat eerder al verklaard was, gaat voor: wat er daarna bij komt, vindt alleen wat nog over is.
        volgorde = sorted((x for x in [*self.stil, *self.regels] if not x.weg), key=lambda x: not x.bekend)
        for x in volgorde:
            r, sleutel = x.r, (x.r["order"], x.r["isin"])
            if r["overzicht"] == "transacties":
                if r["aantal"]:
                    (self.handel[sleutel] if r["order"] else self.mutaties).append(x)
            elif r["order"] and not r["gebrek"]:
                if r["betekenis"] == "afrekening":
                    afrekeningen[sleutel].append(x)
                elif r["betekenis"] in ("transactiekosten", "kosten") and not (x.opgeslagen and x.opgeslagen["koppelingen"]):
                    orderkosten[sleutel].append(x)
        self.gedekt, self.los_van_order = {}, set()     # `gedekt`: per regel de transacties die haar verklaren
        for sleutel, regels in afrekeningen.items():
            self.gedekt |= _verdeel([(x.key, _handel(x.r), Decimal(x.r["aantal"])) for x in regels], [(_handel(t.r), Decimal(t.r["aantal"]), t.plek) for t in self.handel.get(sleutel, [])])[0]
        for sleutel, regels in orderkosten.items():
            in_handel = [((t.r["datum"], k["valuta"]), Decimal(k["bedrag"]), t.plek) for t in self.handel.get(sleutel, []) for k in t.r["kosten"] if k["naam"] == "Transactiekosten"]
            delen = [(x.key, (x.r["datum"], x.r["valuta"]), Decimal(x.r["bedrag"])) for x in regels]
            vast = {x.key for x in regels if x.r["betekenis"] == "transactiekosten"}
            gedekt, over = _verdeel(delen, in_handel)
            if len(gedekt) < len(delen) or over:
                # Alleen als de transactiekosten zelf precies aansluiten, zijn de andere kosten bij de order extra.
                gedekt, over = _verdeel([d for d in delen if d[0] in vast], in_handel)
                if gedekt.keys() == vast and not over and sleutel in self.handel:
                    self.los_van_order |= {x.key for x in regels} - vast
            self.gedekt |= gedekt
        opnieuw = [x for x in self.stil if x.r["betekenis"] == "afrekening" or x.r["order"] and x.r["betekenis"] in ("transactiekosten", "kosten") and not x.opgeslagen["koppelingen"]]
        for x in opnieuw:
            self._afrekening(x) if x.r["betekenis"] == "afrekening" else self._orderkosten(x)
        self.regels += [x for x in opnieuw if x.status == "controleren"]
        self.stil = [x for x in self.stil if x.status != "controleren"]
        self.regels.sort(key=lambda x: x.orde)
        for x in sorted(self.regels, key=lambda x: not x.bekend):
            if x.status:
                x.onzeker = x.status == "controleren" and x.stuk
                continue
            r, soort = x.r, x.r["betekenis"]
            x.los()
            if x.bekend and soort not in _VERKLAARD and x.opgeslagen["koppelingen"]:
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

    def _mist(self, x):
        """Welke posten van een eerder verwerkte regel nu geen boeking hebben, of None."""
        posten = _posten(x.r)
        namen = [_naam(x.r, n) + (f" {gemeld(str(p['bedrag']), p['valuta'])}" if p["soort"] in GELDSOORTEN else "") for n, p in enumerate(posten) if n not in x.koppel]
        if not namen:
            return None
        return ("Je hebt deze boeking eerder verwijderd. Zij blijft weg, tenzij je haar opnieuw opneemt." if len(namen) == len(posten) else
                f"Niet meer bij je boekingen: {opsomming(namen)}. Dat blijft zo, tenzij je dit opnieuw opneemt. De rest van de regel verandert niet.")

    def _al_verwerkt(self, x):
        """Elke post houdt haar eigen koppeling. Alleen wat ontbreekt, is opnieuw op te nemen."""
        mist = self._mist(x)
        keuze = self.keuzes.get(x.key, {})
        if mist and (keuze.get("soort") in ("opnieuw", "koppel", "apart") or keuze.get("kosten")) and x.r["isin"] in self.aandelen:
            x.acties = ["terug"]
            return
        boekingen = {b["id"]: b for b in self.boekingen.get(x.r["isin"], [])}
        verschillen = [bronvermelding(boekingen[p["boeking"]], [{**p, "regel": x.r, "bestand": "", "broker": "", "naam": ""}])[0]["verschil"] for p in x.opgeslagen["koppelingen"] if p["boeking"] in boekingen]
        x.koppel = {}
        eerder = [] if len(x.vast) == 0 else ["Eerder bevestigd voor deze rekening." if any(gemaakt for _, gemaakt in x.vast.values()) else "Eerder gekoppeld aan je eigen invoer."]
        x.zet("verwerkt", " ".join([*eerder, *(f"{v} Je wijziging blijft staan." for v in verschillen if v), *([mist] if mist else [])]))
        x.acties = ["opnieuw"] if mist else []

    def _afrekening(self, x):
        """Een geldbeweging bij een koop of verkoop wijzigt nooit het aantal stukken. Zij kan wel laten zien dat er een transactie ontbreekt."""
        r = x.r
        handel = self.handel.get((r["order"], r["isin"]), []) if r["order"] else []
        if x.key in self.gedekt:
            return x.zet("verwerkt", f"Hoort bij {_transacties(self.gedekt[x.key])}. Er komen geen stukken bij.")
        if not r["order"] and (zelfde := next((m for m in self.mutaties if m.r["isin"] == r["isin"] and _handel(m.r) == _handel(r) and Decimal(m.r["aantal"]) == Decimal(r["aantal"])), None)):
            self.mutaties.remove(zelfde)
            return x.zet("verwerkt", f"Hoort bij de regel in {zelfde.plek}.")
        x.zet("controleren", f"Deze afrekening past bij geen uitvoering die nog over is van dezelfde order. Bekend: {_transacties(t.plek for t in handel)}. Mogelijk ontbreekt een transactie. Voeg het transactieoverzicht over deze dag toe." if handel else
              "Deze afrekening bewijst geen aantal stukken. Voeg het transactieoverzicht over deze dag toe.").onzeker = True
        if r["label"] and not handel:
            self._mogelijke_wissel(x)
        return x

    def _orderkosten(self, x):
        handel = self.handel.get((x.r["order"], x.r["isin"]), []) if x.r["order"] else []
        if x.key in self.gedekt:
            return x.zet("verwerkt", f"Dezelfde kosten staan al bij {_transacties(self.gedekt[x.key])}.")
        if x.key in self.los_van_order:
            return x  # afzonderlijke kosten, die niet in het transactieoverzicht zitten
        return x.zet("controleren", f"Deze kosten wijken af van die bij {_transacties(t.plek for t in handel)}." if handel else
                     "Kosten bij een transactie. Voeg het transactieoverzicht over deze dag toe; daar staan zij bij de koop of verkoop.")

    # -- Eigen invoer

    def _koppel_eigen(self):
        """Wat eigen boekingen nog kunnen verklaren, en de keuzes van de belegger daarin. Eerst alle keuzes: zij bepalen wat voor de rest overblijft."""
        van_import = {p["boeking"] for o in self.eigen for p in o["koppelingen"] if p["aangemaakt"]}
        self.rest = {b["id"]: _hoeveel(b) for boekingen in self.boekingen.values() for b in boekingen
                     if b["rekening"] == self.rekening and b["id"] > 0 and b["id"] not in van_import and _hoeveel(b) and b["soort"] in ("koop", "verkoop", *GELDSOORTEN)}
        for o in self.eigen:
            for p in o["koppelingen"]:
                if self.rest.get(p["boeking"]) and o["regel"]["betekenis"] not in _VERKLAARD:
                    self._verbruik(p["boeking"], _posten(o["regel"])[p["post"]])
        for x in self.regels:
            keuze = self.keuzes.get(x.key, {})
            if x.status or x.r["betekenis"] in _VERKLAARD or not keuze:
                continue
            posten, tekst = _posten(x.r), []
            wens = {**({0: keuze["boeking"]} if keuze.get("soort") == "koppel" else {}), **{n: id for n, id in keuze.get("kosten", {}).items() if n and id}}
            for n, id in sorted(wens.items()):
                boeking = next((b for b, past in self._kandidaten(x, posten[n]) if past and b["id"] == id), None) if 0 <= n < len(posten) and n not in x.koppel else None
                if boeking:
                    x.koppel[n] = id, False
                    self._verbruik(id, posten[n])
                    tekst.append(self._gekoppeld(x, n, posten[n], boeking))
            if tekst:
                x.reden, x.acties = " ".join(tekst), ["terug"]
                if len(x.koppel) == len(posten):
                    x.status = "verwerkt"
        for x in self.regels:
            for n, (id, gemaakt) in sorted(x.koppel.items()):
                if x.reden and n not in x.vast and not gemaakt and x.r["betekenis"] not in _VERKLAARD and (rest := self.rest.get(id)):
                    x.reden += f" Van je {'eigen kosten' if n else 'boeking'} is {_omvang(rest, _posten(x.r)[n])} nog niet door de bron verklaard."

    @staticmethod
    def _gekoppeld(x, n, post, boeking):
        if n:
            tekst = f"{_naam(x.r, n)} gekoppeld aan je eigen kosten van {dagtekst(boeking['datum'].isoformat())}."
            return tekst if boeking["bedrag"] == post["bedrag"] else f"{tekst} Die blijven {gemeld(str(boeking['bedrag']), boeking['valuta'])}; de bron noemt {gemeld(str(post['bedrag']), post['valuta'])}."
        tekst = "Gekoppeld aan je eigen invoer. Die boeking blijft zoals zij is."
        if boeking["bedrag"] != post["bedrag"] and post["soort"] in ("koop", "verkoop"):
            tekst += f" Je eigen prijs is {gemeld(str(boeking['bedrag']), boeking['valuta'])}, in de bron staat {gemeld(str(post['bedrag']), post['valuta'])}."
        return tekst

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
            if geld and b["valuta"] != post["valuta"]:
                continue
            if afstand == 0 or afstand <= _DAGEN and rest == q:
                # Eigen kosten kunnen die van meer uitvoeringen samen zijn; een ander geldbedrag is er precies één.
                uit.append((b, rest * q > 0 and abs(rest) >= abs(q) and (not geld or rest == q or x.r["betekenis"] == "uitvoering")))
        return uit

    def _vraag_eigen(self, x):
        """Of de belegger eerst moet zeggen of een post zijn eigen boeking is. Elke post krijgt die vraag, ook de kosten bij een transactie: een antwoord geldt alleen voor de post waarover het ging."""
        keuze = self.keuzes.get(x.key, {})
        for n, post in enumerate(_posten(x.r)):
            apart = keuze.get("kosten", {}).get(n) == 0 if n else keuze.get("soort") == "apart"
            if n in x.koppel or apart or not (gevonden := self._kandidaten(x, post)):
                continue
            x.kandidaten = [{**{k: b[k] for k in ("id", "soort", "valuta")}, "post": n, "datum": b["datum"].isoformat(), "aantal": b["aantal"] and _tekst(b), "bedrag": str(b["bedrag"]), "past": past} for b, past in gevonden]
            past = any(past for _, past in gevonden)
            x.acties = [*(["koppel"] if past else []), "apart", *(["terug"] if keuze else [])]
            wat = f"{_naam(x.r, n)} van {gemeld(str(post['bedrag']), post['valuta'])}" if n else None
            x.zet("controleren", (f"Je hebt rond deze dag zelf kosten geboekt. Koppel de {wat} daaraan, of neem ze apart op als het andere kosten zijn." if past else
                                  f"Je hebt rond deze dag kosten geboekt die de {wat} niet helemaal verklaren. Pas die aan bij Transacties, of neem de kosten apart op.") if n else
                  "Je hebt dit misschien al zelf geboekt. Koppel deze regel aan je eigen invoer, of neem haar apart op als het een andere boeking is." if past else
                  "Je hebt rond deze dag een boeking die deze regel niet helemaal verklaart. Pas die aan bij Transacties, of neem deze regel apart op.")
            return True
        if keuze:
            x.acties = x.acties or ["terug"]
        return False

    # -- Stukken

    def _stukken(self, isin):
        """Eén doorloop in de tijd per kant van de beginpositie. Na een open mutatie wacht de rest van die kant, en vanaf de dag die `bezit.py` aan
        een tegengesproken koppeling geeft ook."""
        begin = next((b["datum"] for b in self.boekingen.get(isin, []) if b["soort"] == "beginpositie" and b["rekening"] == self.rekening), date.min)
        doelen = {self._doel(x) for x in self._met_doel(isin)}
        dagen = {_dag(x.r["datum"]) for x in self._met_doel(isin)} | {b["datum"] for b in self.boekingen.get(isin, []) if b["id"] in doelen and b["datum"]}
        dagen = {d for d in dagen if d > begin}     # hier kan een koppeling de stand gaan raken
        regels = [x for x in self.regels if x.r["isin"] == isin and x.stuk and not x.weg]
        voor = [x for x in regels if x.r["datum"] and _dag(x.r["datum"]) <= begin]
        for kant, eind in ((voor, begin), ([x for x in regels if x not in voor], date.max)):
            blok, rij = None, []
            for x in [*kant, None]:
                dag = (_dag(x.r["datum"]) or date.min) if x else eind
                if any(d <= dag for d in dagen):
                    # Wat eerder gebeurde, telt mee in het oordeel over de koppeling.
                    blok = self._boek(isin, rij, wacht=True) or blok
                    rij, dagen, betwist = [], {d for d in dagen if d > dag}, self._betwist(isin, begin, dag)
                    blok = blok or betwist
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
                    self._mutatie(x)
                if x.status == "controleren":
                    x.onzeker, blok = True, blok or x

    def _doel(self, x):
        """De boeking die deze mutatie volgens de belegger verklaart."""
        keuze = self.keuzes.get(x.key, {})
        return keuze.get("boeking") if keuze.get("soort") in ("koppel", "los") else x.band

    def _met_doel(self, isin):
        return [x for x in [*self.regels, *self.stil] if x.r["isin"] == isin and x.r["betekenis"] == "stukmutatie" and not x.weg and x.r["aantal"] and x.r["datum"] and self._doel(x)]

    def _betwist(self, isin, begin, dag):
        """De eerste gekoppelde regel die haar boeking nu tegenspreekt en de stand op deze dag raakt. Alle zulke regels komen in beeld."""
        regels = {x.key: x for x in self._met_doel(isin)}
        punten = open_punten(self.boekingen.get(isin, []), self.rekeningen, [{"id": k, "rekening": self.rekening, "datum": _dag(x.r["datum"]), "regel": x.r, "tekst": None, "boeking": self._doel(x)}
                                                                             for k, x in regels.items()])
        betwist = [regels[p["id"]] for p in punten if begin < p["vanaf"] <= dag]
        for x in betwist:
            if x in self.stil:
                self.stil.remove(x)
                self.regels.append(x)
            if x.status != "controleren":
                self._mutatie(x)
            x.onzeker = True
        return min(betwist, key=lambda x: x.orde, default=None)

    def _wacht(self, x, blok):
        if x.r["betekenis"] == "uitvoering" and self._vraag_eigen(x):
            x.onzeker = True
            return
        x.zet("controleren", f"Wacht op {blok.plek}. Zolang die regel open staat, is de stand hierna niet zeker.")
        x.los()
        x.kandidaten, x.acties, x.onzeker, x.wacht_op = [], [], True, blok.key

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
                    x.zet("nieuw" if any(id < 0 for id, _ in x.koppel.values()) else "verwerkt", x.reden)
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
                x.los()
                blok = x
        return blok

    def _mutatie(self, x):
        """Stukken die wijzigden zonder uitgevoerde order: alleen een eigen splitsing of overboeking die precies hetzelfde doet, verklaart dat."""
        isin, dag = x.r["isin"], _dag(x.r["datum"])
        if not x.r["gebrek"] and isin in self.aandelen:
            mogelijk = [b for b in self.boekingen.get(isin, []) if b["soort"] in ("splitsing", "overboeking") and b["datum"] and abs((b["datum"] - dag).days) <= DAGEN_MUTATIE
                        and (b["soort"] == "splitsing" or self.rekening in (b["rekening"], b["naar"]))]
            x.kandidaten = [{"id": b["id"], "soort": b["soort"], "datum": b["datum"].isoformat(), "aantal": _tekst(b), "bedrag": None, "valuta": None, "past": True} for b in mogelijk]
            x.samen = [y.key for y in self.regels if y is not x and not y.weg and y.r["isin"] == isin and y.r["betekenis"] == "stukmutatie" and y.r["datum"] == x.r["datum"]]
            if (id := self._doel(x)) and id in {b["id"] for b in mogelijk}:
                leden = [y.r for y in self._met_doel(isin) if self._doel(y) == id]
                fout = tegenspraak(self.boekingen[isin], self.rekeningen, id, self.rekening, [(_dag(r["datum"]), r["aantal"]) for r in leden])
                x.koppel[0] = id, False     # ook als zij niet klopt: Analyse toetst een koppeling bij elke stand
                if not fout:
                    x.acties = ["los"]
                    return x.zet("verwerkt", f"Verklaard door je {next(b['soort'] for b in mogelijk if b['id'] == id)}. De stand blijft gelijk.")
                x.acties = ["koppel", "los"]
                return x.zet("controleren", f"{fout} Koppel alle bijbehorende regels of verbeter je boeking.")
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


def _naam(r, n):
    """Hoe een post van deze regel heet."""
    return r["kosten"][n - 1]["naam"] if n else {"uitvoering": "verkoop" if (r["aantal"] or "").startswith("-") else "koop"}.get(r["betekenis"]) or _SOORT.get(r["betekenis"], r["betekenis"])


def _tekst(b):
    if b["soort"] == "splitsing":
        return f"{getal(b['aantal'], 6)} voor {getal(b['deler'], 6)}"
    return getal(b["aantal"] / b["deler"], 6)


def _inhoud(r):
    if r["gebrek"]:
        return "een onleesbare regel"
    if r["aantal"]:
        kosten = "".join(f", {k['naam']} {gemeld(k['bedrag'], k['valuta'])}" for k in r["kosten"])
        return met_teken(Fraction(r["aantal"])) + (f" × {gemeld(r['koers'], r['valuta'])}" if r["koers"] else "") + kosten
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
    `registraties`: per ISIN de boekingen en de bronregels die op stukken wijzen. Geeft het voorstel voor de belegger en het plan voor Opslag."""
    # Een koppeling die de boekingen van nu niet meer dragen, staat weer open.
    stukken = defaultdict(list)
    for o in opgeslagen:
        if o["onzeker"] and o["open"] is None:
            stukken[o["regel"]["isin"]].append({"id": o["id"], "rekening": o["rekening"], "datum": _dag(o["regel"]["datum"]), "regel": o["regel"], "tekst": None,
                                                "boeking": next((k["boeking"] for k in o["koppelingen"]), None)})
    heropend = {p["id"]: p["tekst"] for isin, regels in stukken.items() for p in open_punten(registraties.get(isin, {"boekingen": []})["boekingen"], rekeningen, regels)}
    opgeslagen = [{**o, "open": heropend.get(o["id"], o["open"])} for o in opgeslagen]
    v = _Voorstel(bestanden, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, vandaag)
    datums = [x.r["datum"] for x in v.regels if x.r["datum"]]
    peildatum = peildatum or min(max(map(_dag, datums), default=vandaag), vandaag)
    plan = {"boekingen": {isin: v.boekingen[isin] for isin in sorted(v.toegevoegd)}, "regels": [], "weg": []}
    # De bronregels die op stukken wijzen zoals zij na de import zijn, voor de standen.
    stukregels = defaultdict(list)
    for x, stil in [*((x, True) for x in v.stil), *((x, False) for x in v.regels)]:
        o, open_ = x.opgeslagen, x.status == "controleren"
        if x.weg or x.status == "geld":
            continue
        if stil:
            x.koppel = dict(x.vast)
        # Alleen de belegger maakt een heropende koppeling los. Anders blijft zij staan: herstelt hij zijn boeking, dan klopt zij weer.
        blijft = open_ and o and o["id"] in heropend and v.keuzes.get(x.key, {}).get("soort") != "los" and x.koppel in ({}, x.vast)
        links = x.vast if open_ and (blijft or x.r["betekenis"] not in _VERKLAARD) else x.koppel
        reden = x.reden if open_ and not blijft and not (links and x.r["betekenis"] in _VERKLAARD) else None     # een koppeling beoordeelt `open_punten`
        if x.r["isin"] and x.stuk and (open_ and x.onzeker or links and x.r["betekenis"] in _VERKLAARD):
            stukregels[x.r["isin"]].append({"id": o and o["id"], "rekening": rekening, "datum": _dag(x.r["datum"]), "regel": x.r,
                                            "tekst": reden, "boeking": links.get(0, (None,))[0]})
        # Een regel die eerder is verwerkt en waarvan een boeking weg is, houdt die lege koppeling.
        eerder_verwerkt = x.bekend and x.r["betekenis"] not in _VERKLAARD and not open_ and o["koppelingen"] and not x.koppel
        verklaard = x.r["betekenis"] in ("afrekening", "transactiekosten", "kosten") and x.r["overzicht"] == "rekening"
        if stil or blijft or eerder_verwerkt or not (open_ or links or verklaard):
            continue
        onzeker = x.onzeker if open_ else x.r["betekenis"] in _VERKLAARD and bool(links)
        nu = {"open": reden, "onzeker": onzeker, "koppelingen": [{"post": n, "boeking": id, "aangemaakt": gemaakt} for n, (id, gemaakt) in sorted(links.items())]}
        if not o or any(o[k] != nu[k] for k in nu) or open_ and not x.naast <= set(o["naast"]) | {x.r["kenmerk"]}:
            plan["regels"].append({"id": o and o["id"], "bestand": x.bestand, "regel": x.r, "naast": sorted(x.naast - {x.r["kenmerk"]}), **nu})
        if x.vervangt and not open_:
            plan["weg"].append(x.vervangt.opgeslagen["id"])

    posities, historie = [], []
    geraakt = {x.r["isin"] for x in v.regels if x.r["isin"] in aandelen and (x.koppel or x.onzeker or x.stuk and x.opgeslagen and x.opgeslagen["open"])} | v.toegevoegd
    for isin in sorted(geraakt, key=lambda i: aandelen[i]["naam"]):
        eerst, daarna = registraties.get(isin, {"boekingen": [], "bronregels": []}), v.boekingen.get(isin, [])
        regels_na = [*(p for p in eerst["bronregels"] if p["rekening"] != rekening), *stukregels[isin]]
        was, wordt = bezit(eerst["boekingen"], rekeningen, eerst["bronregels"]), bezit(daarna, rekeningen, regels_na)
        posities.append({"isin": isin, "naam": aandelen[isin]["naam"], "code": aandelen[isin]["code"],
                         "rekening": {"was": stand_op_dag(eerst["boekingen"], rekeningen, eerst["bronregels"], rekening, peildatum), "wordt": stand_op_dag(daarna, rekeningen, regels_na, rekening, peildatum)},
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
                       "gevolgen": x.gevolgen})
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
                              **{naam: sum(p["gevolg"] == wat for r in regels for p in r["gevolgen"]) for naam, wat in (("boekingen", "nieuw"), ("gekoppeld", "gekoppeld"))}},
                "wijzigt": bool(plan["regels"] or plan["weg"] or plan["boekingen"])}
    return voorstel, plan
