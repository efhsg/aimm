"""Wat bronregels van een broker aan de boekingen toevoegen: welke rekening, welke regels nieuw of al bekend zijn, en wat nog te controleren is.

- **Overlap.** Een bronregel is dezelfde als haar bronvelden gelijk zijn. Komt zij in één bestand twee keer voor, dan zijn het er twee; in twee
  bestanden telt zij even vaak als in het bestand waarin zij het vaakst staat. Naam van het bestand, volgorde en orderreferentie bewijzen niets.
- **Eén paar per bewijs.** Een uitvoering of kostenpost verklaart hoogstens één regel uit het andere overzicht. Wat over is, blijft open.
- **Tegenboeking.** Twee onbekende geldmutaties bij een aandeel die elkaar precies opheffen, verklaren elkaar en boeken niets. `tegenboeking` weegt het
  bewijs. Is er meer dan één mogelijke partner, dan blijven ze open.
- **Eigen invoer.** Een boeking van de belegger verklaart zoveel als zij groot is. Alleen zijn keuze koppelt haar, ook bij de kosten van een transactie.
- **Koppeling als geheel.** Of een boeking nog bij haar bronregels past, volgt uit alle koppelingen van die rekening samen, na wat deze import wijzigt.
  Een geïmporteerde boeking blijft gelijk aan de bron. Eigen invoer past zolang dezelfde regels er nu nog aan te koppelen zijn.
- **Elke post apart.** Een transactie en haar kosten zijn eigen boekingen: elk kan nieuw, gekoppeld of verwijderd zijn.
- **Opnieuw beoordeeld.** Een open regel, een verklaring en een koppeling met een splitsing gelden zolang de gegevens van nu ze dragen.
- **Aandeel.** Noemt een export geen ISIN, dan wijst alleen de belegger het aandeel aan, per regel. Tot dan kan de regel bij elke kandidaat horen.
  Herziet hij die keuze, dan verhuizen de boekingen samen of helemaal niet.
- **Beginstand.** Een portefeuilleoverzicht geeft per aandeel de stand aan het einde van zijn dag. Komen de boekingen daar al op uit, dan blijft de
  historie gelden. Anders volgt een beginpositie, als de bestaande boekingen die toelaten. Zij vervangt niets.
- **Eindcontrole.** Een portefeuilleoverzicht dat de belegger als controle aanwijst, wordt alleen vergeleken met de standen na het voorstel. Het boekt niets.
- **Wissel.** Een bewezen administratieve ISIN-wissel boekt niets. `isinwissel.py` beslist of zij vaststaat en leest de gegevens van deze rekening daarna bij de opvolger.
- **Stukken.** Alleen een uitgevoerde order wordt een koop of verkoop. Blijft een mutatie open, dan wacht wat er op die rekening na komt.

`bezit.py` beslist wat een boeking met de standen doet. Dit bestand rekent geen standen."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction

from .bezit import DAGEN_MUTATIE, GELDSOORTEN, OPEN_REGEL, bezit, boek_bij, getekend, hoeveelheid, met_teken, open_punten, stand_op_dag, tegenspraak, verplaats, wijzig_bezit
from .kerncijfers import dagtekst
from .isinwissel import Gegevens, bron_isin, geld_bij_wissel, herken, isin_op, naamdelen as _naamdelen, noemt_geld, uit_bron, wisselstatus
from .notatie import gemeld, getal, opsomming
from .tegenboeking import is_belegging, mutaties, paren, partners

OVERZICHT = {"transacties": "Transactieoverzicht", "rekening": "Rekeningoverzicht", "beleggingen": "Beleggingstransacties", "geld": "Geldtransacties",
             "portefeuille": "Portefeuilleoverzicht"}
_SOORT = {"dividend": "Bruto dividend", "dividendbelasting": "Dividendbelasting", "kosten": "Kosten", "transactiekosten": "Transactiekosten"}
# Hoe een veld van een bronregel heet in de uitleg bij het opslaan. Wat hier niet staat, zoals een regelnummer, zegt de belegger niets.
_VELDNAAM = {"datum": "de datum", "boekingsdag": "de boekingsdag", "boekdatum": "de boekdatum", "valutadatum": "de valutadatum", "tijd": "de tijd", "isin": "het aandeel", "product": "de naam",
             "omschrijving": "de omschrijving", "type_en_naam": "de omschrijving", "betekenis": "de soort regel", "mutatiesoort": "de soort mutatie", "aantal": "het aantal", "koers": "de koers",
             "bedrag": "het bedrag", "valuta": "de valuta", "kosten": "de kosten", "geld": "de geldbedragen", "afrekening": "de afrekening"}
# Zoveel dagen kan eigen invoer van de bron afwijken en toch dezelfde boeking zijn.
_DAGEN = 3
# Regels die zelf niets boeken: een andere regel of een boeking verklaart ze.
_VERKLAARD = ("stukmutatie", "afrekening")
# Regels die geen boeking bij een aandeel zijn.
_BUITEN = ("geld", "recht")
_ONEENS = "Bij een transactie en haar afrekening koos je verschillende aandelen. Kies bij beide hetzelfde."
# Regels waarvan de belegger het aandeel aanwijst als de export geen ISIN noemt.
_BIJ_AANDEEL = ("uitvoering", "stukmutatie", "afrekening", "dividend", "uitkering")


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
    elif r["betekenis"] == "positie":
        delen = [{"soort": "beginpositie", "aantal": Decimal(r["aantal"]), "bedrag": None, "valuta": None, "code": None}]
    else:
        delen = [{"soort": r["betekenis"], "aantal": None, "bedrag": Decimal(r["bedrag"]), "valuta": r["valuta"], "code": None}]
    delen += [{"soort": k.get("soort", "kosten"), "aantal": None, "bedrag": Decimal(k["bedrag"]), "valuta": k["valuta"], "code": None} for k in r["kosten"]]
    return [{"datum": _dag(r["datum"]), "volgorde": None, "naar": None, "deler": Decimal(1), **p} for p in delen]


def _hoeveel(b):
    """De omvang van een boeking: stukken of een bedrag."""
    if b["soort"] in GELDSOORTEN:
        return Fraction(b["bedrag"]) if b["bedrag"] is not None else None
    return Fraction(b["aantal"]) / Fraction(b["deler"]) if b["aantal"] is not None and b["deler"] else None


def _kern(b):
    """Waarin een geïmporteerde boeking gelijk is aan haar bron, naast de rekening."""
    return b["soort"], b["datum"], b["aantal"] and _hoeveel(b), b["bedrag"], b["valuta"]


def _afstand(b, r):
    """Hoeveel dagen een eigen boeking van een bronregel afwijkt."""
    return min(abs((b["datum"] - _dag(d)).days) for d in (r["datum"], r["valutadatum"]) if d)


def _verklaart(b, rest, r, post):
    """Of eigen boeking `b`, waarvan nog `rest` over is, deze post van regel `r` helemaal kan verklaren. None als zij een andere gebeurtenis is."""
    q, geld = _hoeveel(post), post["soort"] in GELDSOORTEN
    if not rest or b["soort"] != post["soort"] or not b["datum"] or geld and b["valuta"] != post["valuta"]:
        return None
    afstand = _afstand(b, r)
    if afstand and (afstand > _DAGEN or rest != q):
        return None
    # Eigen kosten kunnen die van meer uitvoeringen samen zijn; een ander geldbedrag is er precies één.
    return rest * q > 0 and abs(rest) >= abs(q) and (not geld or rest == q or r["betekenis"] == "uitvoering")


def _past(b, delen):
    """Of eigen boeking `b` al deze posten (regel, post) samen nog kan verklaren, zoals bij het koppelen."""
    rest = _hoeveel(b)
    # Wat alleen past als er niets overblijft, komt als laatste.
    for r, post in sorted(delen, key=lambda d: bool(b["datum"] and _afstand(b, d[0])) or d[1]["soort"] in GELDSOORTEN and d[0]["betekenis"] != "uitvoering"):
        if not _verklaart(b, rest, r, post):
            return False
        rest -= _hoeveel(post)
    return True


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


def _met_aandeel(r, isin, wissels, betekenis=None):
    """De bronregel met het aandeel dat de belegger aanwees, en hoe dat op haar eigen dag heette. Een ISIN uit de bron zelf blijft staan."""
    if not r.get("zonder_isin"):
        return r
    nu = {**r, "isin": isin, "betekenis": betekenis or r["betekenis"]}
    if nu["betekenis"] == "wissel":
        return nu
    nu = {k: w for k, w in nu.items() if k not in ("isin_bron", "isin_toen")}
    toen = isin_op(isin, _dag(r["datum"]), wissels) if isin and r["datum"] else isin
    return nu if toen == isin else {**nu, "isin_bron": None, "isin_toen": toen}


def boekingsdagen(bestand):
    """De dagen waarop de broker de regels van een export plaatst, oplopend."""
    return sorted(filter(None, (_boekingsdag(r) for r in bestand["regels"])))


def _boekingsdag(r):
    return r.get("boekingsdag") or r["datum"]


def dekking(bestanden, bekend, vandaag):
    """Wat de opgegeven perioden over de exports van een rekening zeggen, met de perioden die Opslag erbij bewaart en de bestanden waarvan de periode vaststaat. `van` en `tot`: de grenzen die
    de belegger per bestand noemde, of None. `bekend`: de eerder bevestigde perioden. Een periode die zichzelf of het bestand tegenspreekt, telt niet."""
    uit, nieuw, vast = [], [], []
    for b in bestanden:
        van, tot = b.get("van"), b.get("tot")
        if not (van and tot):
            continue
        if van > tot:
            uit.append(f"De periode van {b['naam']} eindigt vóór zij begint.")
            continue
        if tot > vandaag:
            uit.append(f"De periode van {b['naam']} eindigt na vandaag.")
            continue
        if buiten := next((dag for dag in boekingsdagen(b) if not van <= _dag(dag) <= tot), None):
            uit.append(f"{b['naam']} noemt {dagtekst(buiten)}. Dat valt buiten de periode die je opgaf.")
            continue
        vast.append(b)
        periode = {"overzicht": b["overzicht"], "van": van, "tot": tot}
        if not any(p["overzicht"] == b["overzicht"] and p["van"] <= van and tot <= p["tot"] for p in [*bekend, *nieuw]):
            nieuw.append(periode)
    return uit + gaten([*bekend, *nieuw]), nieuw, vast


def gaten(perioden):
    """De dagen tussen de bekende perioden van één rekening waarover een export ontbreekt, per overzicht."""
    uit, per = [], defaultdict(list)
    for p in perioden:
        per[p["overzicht"]].append((p["van"], p["tot"]))
    for overzicht, perioden in sorted(per.items()):
        perioden.sort()
        gedekt = perioden[0][1]
        for van, tot in perioden[1:]:
            if van > gedekt + timedelta(days=1):
                uit.append(f"Van {dagtekst((gedekt + timedelta(days=1)).isoformat())} tot en met {dagtekst((van - timedelta(days=1)).isoformat())} ontbreekt een export van {OVERZICHT[overzicht]}.")
            gedekt = max(gedekt, tot)
    return uit


def _vindplaats(r):
    return f"regel {r['van']}" + (f"–{r['tot']}" if r["tot"] != r["van"] else "")


def wisselbronnen(wissel, bronregels):
    """Waar de afboeking en de bijboeking van een bevestigde wissel in de exports staan, in die volgorde."""
    bij = {b["regel"]["kenmerk"]: b for b in bronregels}
    return [{"bestand": bij[k]["bestand"], "vindplaats": _vindplaats(bij[k]["regel"])} for k in wissel["kenmerken"] if k in bij]


def _verschil(boeking, k, post, koppelingen):
    """Waarom een boeking niet meer bij koppeling `k` past, of None. `koppelingen`: alles wat aan deze boeking hangt."""
    elders, plek = boeking["rekening"] != k["rekening"], f"{k['broker']} · {k['naam']}"
    if k["aangemaakt"]:
        if not elders and _kern(boeking) == _kern(post):
            return None
        wat = _omvang(_hoeveel(post), post) if post["bedrag"] is None else f"{f'{getal(post['aantal'], 6)} × ' if post['aantal'] else ''}{gemeld(str(post['bedrag']), post['valuta'])}"
        return f"Door jou gewijzigd. In de bron: {', '.join(filter(None, (elders and plek, boeking['soort'] != post['soort'] and _naam(k['regel'], k['post']).lower(), dagtekst(k['regel']['datum']), wat)))}."
    # Eigen invoer kan meer regels van een rekening verklaren.
    delen = [(x["regel"], _posten(x["regel"])[x["post"]]) for x in koppelingen if not x["aangemaakt"] and x["rekening"] == k["rekening"] and x["regel"]["betekenis"] not in _VERKLAARD]
    if not elders and _past(boeking, delen):
        return None
    dagen = opsomming(dagtekst(d) for d in sorted({r["datum"] for r, _ in delen}))
    return f"Je boeking past niet meer bij de gekoppelde bronregels. In de bron: {_naam(k['regel'], k['post']).lower()} van samen {_omvang(sum(_hoeveel(p) for _, p in delen), post)} op {dagen} bij {plek}."


def _kostenverschil(boeking, koppelingen):
    """Wat de gekoppelde bronregels aan kosten noemen, naast wat er is geboekt: die som en de melding. None zonder verschil of als de bedragen niet te vergelijken zijn."""
    if boeking["soort"] != "kosten" or boeking["bedrag"] is None or any(k["rekening"] != boeking["rekening"] for k in koppelingen):
        return None
    posten = [_posten(k["regel"])[k["post"]] for k in koppelingen]
    if any((p["soort"], p["valuta"]) != ("kosten", boeking["valuta"]) for p in posten):
        return None
    bron, geboekt, valuta = sum(p["bedrag"] for p in posten), boeking["bedrag"], boeking["valuta"]
    if geboekt == bron:
        return None
    verschil = gemeld(str(abs(geboekt - bron)), valuta)
    # Eigen invoer mag groter zijn dan wat er nu aan hangt: een andere bronregel kan de rest verklaren.
    if not all(k["aangemaakt"] for k in koppelingen) and geboekt * bron > 0 and abs(geboekt) > abs(bron):
        slot = f"{verschil} {'meer' if geboekt > bron else 'minder'}. Of dat te {'veel' if geboekt > bron else 'weinig'} is, staat niet vast: een andere bronregel kan het nog verklaren."
    else:
        slot = f"{verschil} te {'veel' if geboekt > bron else 'weinig'}."
    namen = {_naam(k["regel"], k["post"]) for k in koppelingen}
    return bron, f"{namen.pop() if len(namen) == 1 else 'Kosten'} volgens de gekoppelde bronregels: {gemeld(str(bron), valuta)}. Door jou geboekt op {dagtekst(boeking['datum'].isoformat())}: {gemeld(str(geboekt), valuta)}. Dat is {slot}"


def bronvermelding(boeking, koppelingen):
    """Waar een boeking in de exports staat, en waarom zij daar niet meer bij past. `koppelingen`: alles wat aan deze boeking hangt."""
    uit = []
    for k in koppelingen:
        r = k["regel"]
        # Een mutatie die een splitsing of overboeking verklaart, heeft zelf geen boeking om mee te vergelijken.
        post = _posten(r)[k["post"]] if r["betekenis"] in ("uitvoering", "positie", *GELDSOORTEN) else None
        naam = r["kosten"][k["post"] - 1]["naam"] if k["post"] else None
        verschil = _verschil(boeking, k, post, koppelingen) if post else None
        # De afrekening in een andere valuta dan de koers hoort bij de bron, niet bij de prijs.
        geld = r.get("afrekening") if not k["post"] else None
        afrekening = f"afrekening {gemeld(geld['bedrag'], geld['valuta'])}" if geld and geld["valuta"] != r["valuta"] else None
        uit.append({"broker": k["broker"], "rekening": k["naam"], "te_herzien": k["rekening"] if r.get("zonder_isin") and r["isin"] else None, "overzicht": OVERZICHT[r["overzicht"]], "bestand": k["bestand"], "vindplaats": _vindplaats(r), "aangemaakt": k["aangemaakt"],
                    "detail": " · ".join(filter(None, (naam, r["tijd"], r["valutadatum"] and r["valutadatum"] != r["datum"] and f"valutadatum {dagtekst(r['valutadatum'])}", afrekening, not k["post"] and r.get("let_op")))), "verschil": verschil})
    return uit


class _Regel:
    def __init__(self, key, bestand, r, opgeslagen=None):
        self.key, self.bestand, self.r, self.opgeslagen = key, bestand, r, opgeslagen
        self.status = self.reden = None
        self.kort = None          # de controlevraag bij een open regel voor het overzicht, zonder datum, bedrag of vindplaats; `reden` noemt die
        # post -> (nummer van de boeking, of een import haar maakte). `vast`: wat al was gekoppeld en nog bestaat.
        self.vast = {k["post"]: (k["boeking"], k["aangemaakt"]) for k in opgeslagen["koppelingen"] if k["boeking"] is not None} if opgeslagen else {}
        self.koppel = {}
        self.naast = set(opgeslagen["naast"]) if opgeslagen else set()   # kenmerken van gelijkende regels uit dezelfde export: aparte uitvoeringen
        self.vervangt = None      # de eerdere bronregel waarvan deze een gewijzigde versie is
        self.kandidaten, self.wissel, self.samen, self.acties, self.vraag, self.wacht_op = [], None, [], [], None, None
        self.onzeker = self.weg = False
        self.bewaar = True        # of Opslag de uitkomst van deze regel vastlegt
        self.voorstel = None      # het aandeel dat de belegger eerder bij deze omschrijving koos
        self.voor = None          # het aandeel waarover een vraag bij deze regel gaat, als dat niet het eigen aandeel is
        self.verhuisd = None      # het ISIN waar de boekingen van deze regel vandaan komen
        self.waarschuwingen = []  # wat anders blijft dan de bron of niet vaststaat, zonder datum of bedrag: het overzicht telt gelijke samen, `reden` noemt de feiten
        self.hint = None          # welk bewijs voor een ISIN-wissel bij deze open regel ontbreekt
        self.tegen = None         # de regel die deze precies opheft
        self.een_van = ()         # de aandelen waarbij gelijke regels al zijn verwerkt, als niet vaststaat bij welk deze hoort

    def zet(self, status, reden, kort=None):
        self.status, self.reden, self.kort = status, reden, kort
        return self

    def los(self):
        """Terug naar wat al was gekoppeld."""
        self.koppel = {} if self.r["betekenis"] in _VERKLAARD else dict(self.vast)

    @property
    def bekend(self):
        return self.opgeslagen is not None and self.opgeslagen["open"] is None

    @property
    def aangeboden(self):
        """Of deze regel in een bestand van deze import staat. Anders komt zij uit wat Opslag bewaart."""
        return not self.key.startswith("s")

    @property
    def rustend(self):
        """Of deze regel al eerder is weggestreept en nu niet is aangeboden. Zij blijft terug te vinden, maar hoort niet bij wat de belegger nu importeert."""
        return self.tegen is not None and self.bekend and not self.aangeboden

    @property
    def band(self):
        """De boeking die deze regel, of de versie die zij vervangt, eerder verklaarde."""
        return (self.vervangt or self).vast.get(0, (None,))[0]

    @property
    def geldt(self):
        """De regel waarvan de koppelingen na de import gelden. Nam een gewijzigde versie geen boeking over, dan houdt het plan voor Opslag de koppelingen van de vorige."""
        return self.vervangt if self.vervangt and not self.koppel else self

    @property
    def gevolgen(self):
        """Per post die iets boekt of koppelt wat deze import ermee doet."""
        if self.status not in ("nieuw", "verwerkt"):
            return []
        eerder = (self.vervangt or self).vast
        if self.verhuisd:
            return [{"post": n, "gevolg": "verhuist"} for n in sorted(eerder)]
        uit = [{"post": n, "gevolg": "nieuw" if id < 0 else "blijft" if eerder.get(n, (None,))[0] == id else "gekoppeld"} for n, (id, _) in sorted(self.koppel.items())]
        return uit if self.vervangt or any(p["gevolg"] != "blijft" for p in uit) else []

    @property
    def nieuws(self):
        """Of de belegger deze regel nu moet zien: de import doet er iets mee, of deze controle stelt zelf een afwijking vast. Dat de regel al bekend was, bewijst niet dat
        ook het verschil dat was."""
        return not self.bekend or bool(self.verhuisd or self.gevolgen or self.waarschuwingen)

    @property
    def onbekend(self):
        """Of de export hier een geldmutatie noemt die AIMM niet kent. Zij heeft nooit een boeking."""
        return self.r["betekenis"] == "onbekend"

    @property
    def te_kiezen(self):
        """Of de belegger het aandeel bij deze regel aanwijst."""
        return bool(self.r.get("zonder_isin")) and not self.weg and (self.r["betekenis"] in _BIJ_AANDEEL or self.onbekend and is_belegging(self.r))

    @property
    def mogelijk(self):
        """Of deze regel stukken wijzigt zonder dat vaststaat bij welk aandeel."""
        return self.status == "controleren" and self.onzeker and self.bewaar and self.te_kiezen and not self.r["isin"]

    @property
    def plek(self):
        return f"{self.bestand}, {_vindplaats(self.r)}"

    @property
    def stuk(self):
        """Of deze regel op stukken wijst."""
        return self.r["betekenis"] in ("uitvoering", "stukmutatie", "afrekening")

    @property
    def geld(self):
        """Of deze regel met een geldbedrag op bezit van een aandeel wijst. Een bedrag dat een tegenboeking precies opheft, bewijst geen bezit."""
        return not self.tegen and not self.stuk and self.r["betekenis"] not in (*_BUITEN, "positie", "wissel")

    @property
    def orde(self):
        """Los van de regelvolgorde. In dezelfde minuut gaat een koop voor."""
        return self.r["datum"] or "", self.r["tijd"] or "", (self.r["aantal"] or "").startswith("-"), self.r["kenmerk"], self.key


class _Voorstel:
    def __init__(self, bestanden, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, vandaag, wacht):
        """`wacht`: per ISIN een regel uit het portefeuilleoverzicht die zelf geen stand bewijst."""
        self.aandelen, self.rekeningen, self.rekening, self.vandaag = aandelen, rekeningen, rekening, vandaag
        self.keuzes, self.zoekacties, self.herzien = keuzes["regels"], keuzes.get("kandidaten", {}), keuzes.get("herzien")
        self.opvolgers, self.wissels = keuzes["opvolgers"], keuzes["wissels"]     # per oud ISIN het nieuwe op deze rekening, en per kenmerk van een bronregel haar wissel
        self.reeks = sorted({(w["datum"], w["van"]): w for w in self.wissels.values()}.values(), key=lambda w: w["datum"])     # elke wissel eenmaal, op volgorde
        self.boekingen = {isin: list(r["boekingen"]) for isin, r in registraties.items()}
        self.eigen = [o for o in opgeslagen if o["rekening"] == rekening]
        self.namen = defaultdict(set, {naam: set(isins) for naam, isins in keuzes["namen"].items()})     # per omschrijving de aandelen die een wissel daarbij noemt
        for o in self.eigen:
            if o["regel"]["betekenis"] == "wissel" and o["regel"].get("zonder_isin"):
                self.namen[_naamdelen(o["regel"]["product"])].add(o["regel"]["isin"])
        self.nieuw = min([0, *(b["id"] for r in registraties.values() for b in r["boekingen"])]) - 1     # nieuwe boekingen krijgen een negatief nummer tot Opslag er een geeft
        self.toegevoegd = set()             # de aandelen waarvan de boekingen wijzigen
        self.geraakt = set()                # de aandelen die een bronregel verliezen
        self.beginfout, self.verplaatst = {}, {}     # `verplaatst`: per nummer het nieuwe ISIN van een boeking
        self._begin(keuzes["begin"])
        # Bewijst ook geen boeking de stand op die dag, dan staat geen aantal erna vast en wachten de transacties van dat aandeel.
        self.wacht = {isin: x for isin, x in wacht.items() if not _bewijst(self.boekingen.get(isin, []), rekening, _dag(x.r["datum"]))}
        self.regels = self._verenig(bestanden)
        self._herken()
        self.regels.sort(key=lambda x: x.orde)
        self._kies_aandelen()
        self._tel_eigen()
        self._gewijzigd()
        self._verhuis()
        self._duid()
        self._koppel_eigen()
        for isin in sorted({x.r["isin"] for x in self.regels if x.r["isin"]}):
            self._stukken(isin)
            self._geld(isin)
        self._verhuis()
        self._toets_koppelingen()

    def _antwoord(self, x, isin=None):
        """Wat de belegger bij deze regel antwoordde. Een antwoord over eigen invoer geldt alleen voor het aandeel waarbij de vraag is gesteld."""
        keuze = self.keuzes.get(x.key, {})
        if x.r.get("zonder_isin") and keuze.get("voor") != (isin or x.r["isin"]):
            return {k: w for k, w in keuze.items() if k not in ("soort", "boeking", "kosten")}
        return keuze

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
            nummer = next(iter(delen.values()))[0].r.get("nummer")
            for i, regels in delen.items():
                uit += regels
                # Een eigen nummer wijst één transactie aan, ook als de regel er in één bestand vaker staat.
                eerste = delen[meeste][0]
                for x, zelfde in [(x, eerste) for x in regels if x is not eerste] if nummer else zip(regels, delen[meeste] if i != meeste else ()):
                    x.zet("geld" if x.r["betekenis"] in _BUITEN else "verwerkt", f"Dezelfde regel staat ook in {zelfde.plek}.").weg = True
                if not nummer and (k := self._gelijkenis(regels[0].r)):
                    groepen[i, k].add(kenmerk)
        for x in uit:
            x.naast.update(*(groepen[i, self._gelijkenis(x.r)] for i in per[x.r["kenmerk"]]))
        return uit

    def _herken(self):
        """Koppel elke regel aan een eerdere import op deze rekening. Een open regel van toen doet mee, ook als zij nu niet is aangeboden."""
        eerder = defaultdict(list)
        for o in sorted(self.eigen, key=lambda o: (o["open"] is not None, o["id"])):
            eerder[o["regel"]["kenmerk"]].append(o)
        # Een deel van gelijke regels die bij verschillende aandelen zijn geboekt: de aantallen staan vast, maar niet welke boeking bij welke regel hoort.
        aangeboden, verdeeld = Counter(x.r["kenmerk"] for x in self.regels if not x.weg), {}
        for kenmerk, n in aangeboden.items():
            isins = {o["regel"]["isin"] for o in eerder[kenmerk] if o["open"] is None and o["regel"]["isin"]}
            if n < len(eerder[kenmerk]) and len(isins) > 1:
                verdeeld[kenmerk] = sorted(isins)
        for n, x in enumerate(self.regels):
            if x.weg:
                continue
            if isins := verdeeld.get(x.r["kenmerk"]):
                namen, x.een_van = opsomming(sorted(self.naam(i) for i in isins)), isins
                x.zet("controleren", f"Deze regel is al verwerkt. Gelijke regels staan bij {namen}; bij welke deze hoort, staat niet vast. De aantallen blijven bevestigd en er komt geen boeking bij.",
                      "Een al verwerkte regel kan bij meer aandelen horen. De aantallen blijven bevestigd.").bewaar = False
            elif eerder[x.r["kenmerk"]]:
                o = eerder[x.r["kenmerk"]].pop(0)
                self.regels[n] = y = _Regel(x.key, x.bestand, _met_aandeel(x.r, o["regel"]["isin"], self.reeks, o["regel"]["betekenis"]), o)
                y.naast |= x.naast
        rest = [_Regel(f"s{o['id']}", o["bestand"], o["regel"], o) for r in eerder.values() for o in r]
        # Een open regel van eerder die nu een wissel bewijst, komt in beeld.
        # Een weggestreepte regel heeft geen boeking die haar toont. Zij blijft dus in beeld en wordt elke keer opnieuw beoordeeld.
        self.stil = [x for x in rest if x.bekend and x.r["betekenis"] != "onbekend" and not x.opgeslagen.get("omgezet") and not (x.te_kiezen and (self.herzien and x.r["isin"] == self.herzien or self.keuzes.get(x.key, {}).get("isin")))]     # eerder verwerkt en nu niet aangeboden
        self.regels += [x for x in rest if x not in self.stil]

    def naam(self, isin):
        return self.aandelen.get(isin, {}).get("naam", isin)

    # -- Bij welk aandeel een regel zonder ISIN hoort

    def _kies_aandelen(self):
        """Wat de belegger per regel aanwijst, en wat hij eerder bij dezelfde omschrijving koos. Dat laatste is een voorstel, nooit een besluit."""
        self.gekozen, self.verhuizingen = defaultdict(dict), []     # per omschrijving de gekozen aandelen met de handelsvaluta's erbij
        for o in self.eigen:
            r = o["regel"]
            if r.get("zonder_isin") and r["isin"] and r["betekenis"] != "wissel":
                self.gekozen[_naamdelen(r["product"])].setdefault(r["isin"], set()).update({r["valuta"]} if r["betekenis"] == "uitvoering" else ())
        nu = []
        for x in self.regels:
            if not x.te_kiezen or not x.bewaar:
                continue
            keuze, isin = self.keuzes.get(x.key, {}), x.r["isin"]
            if keuze.get("aard") and x.r["betekenis"] == "uitkering":
                x.r = {**x.r, "betekenis": "dividend"}
            if (kies := keuze.get("isin")) and kies != isin:
                if x.bekend and x.r["betekenis"] not in _VERKLAARD and not x.onbekend:
                    self.verhuizingen.append((x, kies))
                    continue
                # Een mutatie in stukken, een afrekening of een onbekende regel heeft zelf geen boeking. Haar koppeling hoort bij het vorige aandeel.
                x.r, x.vast = _met_aandeel(x.r, kies, self.reeks), {}
                nu.append((_naamdelen(x.r["product"]), kies))
                if isin and x.stuk:
                    self.geraakt.add(isin)
            elif not isin:
                eerder = self.gekozen[_naamdelen(x.r["product"])]
                if len(eerder) == 1:
                    (kies, valutas), = eerder.items()
                    x.voorstel = kies if x.r["betekenis"] != "uitvoering" or not valutas or x.r["valuta"] in valutas else None
        self.eerder = {naam: set(isins) for naam, isins in self.gekozen.items()}
        for naam, isin in nu:
            self.gekozen[naam].setdefault(isin, set())

    def aanwijsbaar(self, x):
        """Of een ander aandeel bij deze regel iets verandert. Een verklaarde afrekening volgt haar transactie."""
        if x.te_kiezen and x.r["betekenis"] == "afrekening":
            return x.status == "controleren" and x.onzeker
        return x.te_kiezen and x.bewaar and (not x.bekend or bool(x.vast) or x.r["betekenis"] in ("stukmutatie", "onbekend"))

    def kandidaten(self, x):
        """De aandelen waar een regel zonder keuze bij kan horen: wat het zoeken nu of bij een eerdere import vond en wat de belegger koos. Dat geldt
        per omschrijving op deze rekening: elke regel met dezelfde naam heeft dezelfde kandidaten."""
        naam = _naamdelen(x.r["product"])
        zoek = self._gezocht(naam)
        eerder = [o["kandidaten"] for o in self.eigen if o["kandidaten"] and _naamdelen(o["regel"]["product"]) == naam]
        bij = {k["isin"]: k for bron in eerder + zoek for k in bron["aandelen"] if k["isin"] not in self.opvolgers}
        # Na een wissel staat op deze rekening niets meer bij het oude ISIN.
        opgevolgd = {self.opvolgers[k["isin"]] for bron in eerder + zoek for k in bron["aandelen"] if k["isin"] in self.opvolgers}
        for isin in {*self.gekozen[naam], *self.namen.get(naam, ()), *opgevolgd}:
            a = self.aandelen.get(isin, {"naam": x.r["product"]})
            bij.setdefault(isin, {"isin": isin, **{k: a.get(k) for k in ("naam", "code", "beurs", "valuta")}})
        # Een aandeel dat de belegger al volgt, heet naar zijn eigen notering.
        eigen = {isin: {k: a[k] for k in ("naam", "code", "beurs", "valuta") if k in a} for isin, a in self.aandelen.items()}
        # Alleen zoeken op de omschrijving zelf zegt of er een kandidaat kan ontbreken; een eigen zoekterm voegt alleen kandidaten toe.
        volledig = any(e["volledig"] for e in eerder) or any(z["volledig"] for z in zoek if _naamdelen(z["tekst"]) == naam)
        return {"aandelen": [{**bij[isin], **eigen.get(isin, {})} for isin in sorted(bij)], "volledig": volledig}

    def _gezocht(self, naam):
        return [z for product, acties in self.zoekacties.items() if _naamdelen(product) == naam for z in acties]

    def te_tonen(self, x):
        """Dezelfde kandidaten voor het scherm, in de volgorde waarin het zoeken ze vond."""
        gevonden = [k["isin"] for z in self._gezocht(_naamdelen(x.r["product"])) for k in z["aandelen"]]
        alle = self.kandidaten(x)
        return {**alle, "aandelen": sorted(alle["aandelen"], key=lambda k: gevonden.index(k["isin"]) if k["isin"] in gevonden else len(gevonden))}

    def _vraag_aandeel(self, x):
        eerder = self.eerder.get(_naamdelen(x.r["product"]), ())
        tekst = f"De export noemt “{x.r['product'] or 'geen naam'}” zonder ISIN. Bij welk aandeel deze regel hoort, staat nog niet vast."
        if x.r["betekenis"] == "stukmutatie" and not x.status:
            self._mogelijke_wissel(x)
        if len(eerder) > 1:
            tekst += f" Bij deze omschrijving koos je {opsomming(sorted(self.naam(i) for i in eerder))}."
        elif eerder and not x.voorstel:
            tekst += " De handelsvaluta wijkt af van je eerdere keuze. Controleer het aandeel opnieuw."
        x.zet("controleren", " ".join(filter(None, (tekst, x.reden))), "Bij een bronregel ontbreekt het ISIN. Kies het aandeel.").onzeker = x.stuk
        x.vraag = "aandeel"

    def _verhuis(self):
        """Breng de boekingen van verwerkte regels naar het aandeel dat de belegger nu kiest: allemaal of geen. Lukt het nog niet, dan volgt een
        tweede poging als de nieuwe regels zijn geboekt."""
        if not self.verhuizingen:
            return
        mee, naar, fouten = [x for x, _ in self.verhuizingen], {}, []
        gaan = {boeking for x in mee for boeking, _ in x.vast.values()}
        for x, isin in self.verhuizingen:
            x.voor, x.kandidaten = isin, []
            if isin not in self.aandelen:
                fouten.append(f"Kies eerst een notering voor {isin}.")
            posten = _posten(x.r) if x.vast else []
            for n in sorted(x.vast):
                if gevonden := [(b, past) for b, past in self._kandidaten(x, posten[n], isin) if b["id"] not in gaan and not _apart_opnemen(self._antwoord(x, isin), n)]:
                    x.kandidaten = _vergelijk(n, gevonden)
                    fouten.append(f"Bij {self.naam(isin)} boekte je rond deze dag zelf al {'kosten' if n else 'een ' + _naam(x.r, n)}. Is het dezelfde boeking, verwijder die dan eerst bij Transacties. Is het een andere, neem deze dan apart op.")
                    break
            for boeking, _ in x.vast.values():
                if ander := next((y for y in [*self.stil, *self.regels] if y not in mee and any(id == boeking for id, _ in y.vast.values())), None):
                    fouten.append(f"Je boeking hoort ook bij {ander.plek}. Kies die regel erbij.")
                if naar.setdefault(boeking, isin) != isin:
                    fouten.append("Regels bij dezelfde boeking kunnen niet naar verschillende aandelen.")
        na = {}
        if not fouten:
            na, tekorten = verplaats(self.boekingen, self.rekeningen, naar)
            fouten = [f"{self.naam(isin)}: {tekst}" for isin, tekst in tekorten]
        for x, isin in self.verhuizingen:
            x.bewaar = not fouten
            if fouten:
                x.zet("controleren", f"Niet verplaatst naar {self.naam(isin)}. {' '.join(dict.fromkeys(fouten))} Alles blijft zoals het was.",
                      f"Een regel is niet verplaatst naar {self.naam(isin)}. {'' if isin in self.aandelen else 'Kies eerst een notering. '}Alles blijft zoals het was.").acties = [*(["apart"] if x.kandidaten else []), "terug"]
                if isin not in self.aandelen:
                    x.vraag = "notering"
                continue
            x.verhuisd = x.r["isin"]
            self.geraakt |= {x.verhuisd, isin}
            x.zet("verwerkt", f"{'De boeking verhuist' if len(x.vast) == 1 else 'De boekingen verhuizen'} van {self.naam(x.verhuisd)} naar {self.naam(isin)}." if x.vast else
                  f"Deze regel hoort nu bij {self.naam(isin)}. Haar boeking had je verwijderd.").acties = ["terug"]
            x.r = _met_aandeel(x.r, isin, self.reeks)
        if not fouten:
            self.boekingen |= na
            self.toegevoegd |= set(na)
            self.verplaatst, self.verhuizingen = naar, []

    @staticmethod
    def _gelijkenis(r):
        """Wat twee versies van dezelfde bronregel gemeen hebben. Van een bewezen wissel staan beide regels vast."""
        if r["betekenis"] == "wissel":
            return None
        if r.get("zonder_isin") and r["betekenis"] not in _BUITEN:
            if r["nummer"]:
                return r["overzicht"], r["nummer"]
            return (r["overzicht"], r["omschrijving"], _naamdelen(r["product"]), r["datum"], r["valuta"]) if r["datum"] else None
        if r["betekenis"] in _BUITEN or not r["isin"] or not r["datum"]:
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
            if not x.weg and x.bewaar and (k := self._gelijkenis(x.r)):
                (vroeger if x.bekend else nu)[k].append(x)
        def keuze(x):
            return self.keuzes.get(x.key, {}).get("versie")
        for k, regels in nu.items():
            for x in regels:
                if keuze(x) == "gewijzigd" and (o := next((o for o in vroeger[k] if not self._apart(x, o)), None)):
                    vroeger[k].remove(o)
                    x.vervangt, x.acties = o, ["terug"]
                    x.r = _met_aandeel(x.r, o.r["isin"], self.reeks, o.r["betekenis"])
                    if o in self.stil:
                        self.stil.remove(o)
                    else:
                        o.zet("verwerkt", f"Vervangen door de gewijzigde versie in {x.plek}.").weg = True
                    if x.r["betekenis"] not in _VERKLAARD and o.opgeslagen["koppelingen"]:
                        x.koppel = {n: p for n, p in o.vast.items() if n < len(_posten(x.r))}
                        x.zet("verwerkt", " ".join(filter(None, ("Een gewijzigde versie van een eerder verwerkte bronregel. Je boeking blijft zoals zij is; controleer haar bij Transacties.", self._mist(x)))))
                        x.waarschuwingen.append("Een eerder verwerkte bronregel is gewijzigd. Je boeking blijft zoals zij was.")
        for k, regels in nu.items():
            for x in regels:
                if x.vervangt or keuze(x) == "andere":
                    continue
                if o := next((o for o in vroeger[k] if not self._apart(x, o)), None):
                    x.zet("controleren", f"Deze regel lijkt op {o.plek}, maar is gewijzigd. Daar stond {_inhoud(o.r)}, hier {_inhoud(x.r)}.",
                          "Een eerdere bronregel staat nu anders in de export. Is het dezelfde boeking of een andere?")
                    x.acties = ["gewijzigd", "andere"]
                elif ander := next((y for y in regels if y is not x and not self._apart(x, y)), None):
                    x.zet("controleren", f"De bestanden spreken elkaar tegen: {ander.plek} noemt {_inhoud(ander.r)}, deze regel {_inhoud(x.r)}.",
                          "De gekozen bestanden spreken elkaar tegen. Is het dezelfde boeking of zijn het er meer?")
                    x.acties = ["andere"]

    # -- Wat een regel betekent

    def _duid(self):
        """Alles wat al vaststaat zonder naar stukken of eigen invoer te kijken."""
        self.handel, self.mutaties = defaultdict(list), []     # per order en ISIN de transactieregels, ook uit eerdere imports
        afrekeningen, orderkosten, self.wijkt_af, self.strijdig = defaultdict(list), defaultdict(list), set(), {}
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
        self._koppel_geld(volgorde)
        opnieuw = [x for x in self.stil if x.r["betekenis"] in ("afrekening", "nettobijschrijving") or x.r["order"] and x.r["betekenis"] in ("transactiekosten", "kosten") and not x.opgeslagen["koppelingen"]]
        for x in opnieuw:
            self._afrekening(x) if x.r["betekenis"] in ("afrekening", "nettobijschrijving") else self._orderkosten(x)
        self.regels += [x for x in opnieuw if x.status == "controleren"]
        self.stil = [x for x in self.stil if x.status != "controleren"]
        self.regels.sort(key=lambda x: x.orde)
        self._streep_weg()
        for x in sorted(self.regels, key=lambda x: not x.bekend):
            if x.status:
                x.onzeker = x.status == "controleren" and x.stuk and x.bewaar
                continue
            r, soort = x.r, x.r["betekenis"]
            x.los()
            if x.bekend and soort not in _VERKLAARD and x.opgeslagen["koppelingen"]:
                self._al_verwerkt(x)
            elif r["gebrek"]:
                x.zet("controleren", f"{r['gebrek']} Controleer de export of boek de transactie zelf.",
                      "Een bronregel is niet volledig te lezen. Controleer de export of boek de transactie zelf.").onzeker = x.stuk
            elif soort == "wissel":
                self._wisselregel(x)
            elif soort == "geld" and (w := self._geld_bij_wissel(x)):
                x.zet("controleren", f"Deze geldbeweging noemt het aandeel van de ISIN-wissel van {w['van']} naar {w['naar']} op {dagtekst(w['datum'])}, die AIMM al verwerkte. Een administratieve wissel kost of levert geen geld. Controleer de wissel bij je broker.",
                      "Een geldbeweging spreekt een eerder verwerkte ISIN-wissel tegen. Controleer die bij je broker.")
            elif x.key in self.geldkant:
                b = self.geldkant[x.key]
                x.zet("controleren", f"Hoort bij de onbekende mutatie in {b.plek}. Zolang die open staat, blijft ook deze geldregel open.").wacht_op = b.key
            elif x.key in self.mogelijk_tegen and not is_belegging(r):
                x.zet("controleren", f"Mogelijk een tegenboeking van de onbekende mutatie in {opsomming(sorted(self.mogelijk_tegen[x.key]))}, maar de bijbehorende beleggingsregel ontbreekt. Voeg de export Beleggingen over deze dag toe.",
                      "Een geldregel is mogelijk een tegenboeking, maar de beleggingsregel ontbreekt. Voeg de export Beleggingen toe.")
            elif soort == "geld":
                x.zet("geld", "Deze geldbeweging hoort bij de rekening als geheel. AIMM houdt hier alleen stukken, dividend en kosten per aandeel bij.")
            elif soort == "recht":
                x.zet("geld", "Een recht op een uitkering is geen aandeel en telt niet mee in de stukken. Het geld volgt als de uitkering is betaald.")
            elif soort in ("afrekening", "nettobijschrijving"):
                self._afrekening(x)
            elif soort == "transactiekosten" or soort == "kosten" and r["order"]:
                self._orderkosten(x)
            elif soort == "onbekend":
                kans = sorted(self.mogelijk_tegen.get(x.key, ()))
                x.zet("controleren", f"AIMM kent “{r['omschrijving']}” niet. Hoort dit bij je aandeel, boek het dan zelf bij Transacties." + (
                          f" Mogelijke tegenboeking: {opsomming(kans)}. Dat staat pas vast als je bij beide mutaties hetzelfde aandeel koos, elk precies één passende regel in Beleggingen en in Geld heeft, "
                          "er geen kosten, belasting of afwijkende bedragen bij staan en er geen andere partner mogelijk is." if kans else ""),
                      "AIMM kent een omschrijving in de export niet. Hoort zij bij je aandeel, boek haar dan zelf bij Transacties.")
            if x.te_kiezen and not r["isin"]:
                if not x.status or x.status == "controleren" and (x.stuk and x.key not in self.wijkt_af or x.onbekend and not r["gebrek"]):
                    self._vraag_aandeel(x)
            elif soort == "uitkering" and not x.status:
                x.zet("controleren", "De export noemt geen inhouding. Of dit een dividend is of een andere uitkering, staat daarmee niet vast. Controleer je nota.",
                      "Bij een uitkering noemt de export geen inhouding. Controleer je nota en bepaal of het dividend is.").acties = ["dividend"]
            elif not x.status and soort != "stukmutatie" and r["isin"] not in self.aandelen:
                x.zet("controleren", "Dit aandeel staat nog niet in Mijn aandelen. Kies een notering om het toe te voegen.", "Dit aandeel staat nog niet in Mijn aandelen. Kies een notering om het toe te voegen.").onzeker = x.stuk
                x.vraag = "notering"

    def _streep_weg(self):
        """Onbekende geldmutaties die elkaar precies opheffen, en de geldregels die bij een open mutatie horen of haar tegenboeking kunnen zijn."""
        # Een geldregel die eerder buiten de selectie viel, kan nu bij een mutatie horen.
        alle = mutaties([x for x in [*self.regels, *self.stil] if not x.weg and (x.onbekend and not (x.r["order"] or x.r["aantal"]) or x.r["betekenis"] == "geld" and x.r["overzicht"] == "geld")])
        kansen = partners(alle)
        self.geldkant = {g.key: m.hoofd for m, _ in kansen if m.belegging for g in m.geld}     # per geldregel de beleggingsregel van dezelfde mutatie
        self.mogelijk_tegen = defaultdict(list)     # per regel de vindplaatsen van haar mogelijke tegenboekingen
        for m, past in kansen:
            for n in past if m.belegging else ():
                self.mogelijk_tegen[m.hoofd.key].append(n.hoofd.plek)
                if not n.belegging:
                    self.mogelijk_tegen[n.hoofd.key].append(m.hoofd.plek)
        erbij = [x for x in self.stil if x.key in self.geldkant or x.key in self.mogelijk_tegen]
        self.stil = [x for x in self.stil if x not in erbij]
        self.regels = sorted([*self.regels, *erbij], key=lambda x: x.orde)
        for m, n in paren(kansen):
            if any(x.r["betekenis"] == "geld" and self._geld_bij_wissel(x) for x in [*m.regels, *n.regels]):
                continue
            bewijs = (f"Je koos bij beide beleggingsregels {self.naam(m.isin)}; de export noemt geen ISIN. Elke beleggingsregel sluit aan op één geldregel: {m.hoofd.plek} op {m.geld[0].plek} en {n.hoofd.plek} op {n.geld[0].plek}. "
                      if m.belegging else "")
            for x in m.regels:
                x.tegen = n.hoofd
                x.zet("verwerkt", f"Tegenboeking: {n.hoofd.plek} noemt {gemeld(str(n.bedrag), n.munt)} en heft deze regel van {gemeld(str(m.bedrag), m.munt)} precies op. "
                      f"Omschrijving, boekdag en valutadag zijn gelijk. {bewijs}Er komt geen boeking bij.")

    def _geld_bij_wissel(self, x):
        """De wissel waarbij deze geldbeweging hoort, als die al is verwerkt. Een nieuwe wissel met zo'n geldbeweging komt niet tot stand."""
        for w in self.reeks:
            kanten = [y.r for y in [*self.regels, *self.stil] if y.r["kenmerk"] in w["kenmerken"]]
            if geld_bij_wissel([x.r], [{"datum": w["datum"], "product": None}, *kanten], {w["van"], w["naar"]}):
                return w
        return None

    def _wisselregel(self, x):
        """Eén kant van een bewezen wissel. Zij boekt niets."""
        w = self.wissels[x.r["kenmerk"]]
        kanten = [next((y for y in [*self.regels, *self.stil] if y.r["kenmerk"] == kenmerk and not y.weg), None) for kenmerk in w["kenmerken"]]
        x.wissel = {naam: y and {"isin": w[naam], "aantal": getal(abs(Decimal(y.r["aantal"])), 6), "plek": y.plek} for naam, y in zip(("van", "naar"), kanten)} | {k: w[k] for k in ("bron", "titel")}
        x.samen = [y.key for y in kanten if y and y is not x]
        tekst = f"Administratieve wissel van {w['van']} naar {w['naar']}, bevestigd door het beursbericht van {dagtekst(w['datum'])}. Dit is geen verkoop of aankoop; je bezit loopt door."
        if x.r["isin"] in self.aandelen:
            return x.zet("verwerkt", tekst)
        x.zet("controleren", f"{tekst} Kies een notering bij de opvolger {x.r['isin']}; tot dan blijft de wissel open.", "De ISIN-wissel is bewezen. Kies een notering bij de opvolger om haar te verwerken.").onzeker = True
        x.vraag = "notering"
        return x

    def _koppel_geld(self, regels):
        """De twee kanten van één boeking in exports zonder gedeeld nummer: gelijk in soort, dagen, bedrag en valuta, met de naam in de omschrijving.
        Elke transactie verklaart één afrekening. Wijken alleen de inhoudingen af, dan horen zij bij elkaar maar blijft het verschil open.
        Koos de belegger aan beide kanten een aandeel, dan moet dat hetzelfde zijn; daarna volgt de afrekening haar transactie. Anders blijven beide open."""
        def kern(x):
            a = x.r["afrekening"]
            return a["soort"], a["boekdatum"], a["valutadatum"], Decimal(a["bedrag"]), a["valuta"]

        vrij, geld = defaultdict(list), []
        for x in regels:
            if x.r.get("afrekening"):
                geld.append(x) if x.r["overzicht"] == "geld" else vrij[kern(x)].append(x)
        def strijdt(x, t):
            return bool(x.r["isin"] and t.r["isin"] and x.r["isin"] != t.r["isin"])

        geld.sort(key=lambda x: (not x.bekend, not x.r["isin"]))
        for strijdig, precies in ((False, True), (False, False), (True, True), (True, False)):
            for x in geld:
                if x.key in self.gedekt or x.key in self.strijdig:
                    continue
                past = [t for t in vrij[kern(x)] if t.r["product"] and _naamdelen(t.r["product"]) in _naamdelen(x.r["omschrijving"])
                        and (not precies or t.r["afrekening"] == x.r["afrekening"]) and strijdt(x, t) == strijdig]
                if past:
                    # De langste naam zegt het meest: “Alphabet C” gaat vóór “Alphabet”.
                    past = [t for t in past if len(t.r["product"]) == max(len(t.r["product"]) for t in past)]
                    t = next((t for t in past if x.r["isin"] and t.r["isin"] == x.r["isin"]), past[0])
                    vrij[kern(x)].remove(t)
                    if strijdig:
                        hier, daar = self.naam(x.r["isin"]), self.naam(t.r["isin"])
                        self.strijdig[x.key] = f"Hoort bij {_transacties([t.plek])}, maar daar koos je {daar} en hier {hier}. Kies bij beide regels hetzelfde aandeel."
                        if not t.status and not t.bekend:
                            t.zet("controleren", f"De afrekening in {x.plek} hoort bij deze regel, maar daar koos je {hier} en hier {daar}. Kies bij beide regels hetzelfde aandeel.", _ONEENS)
                        continue
                    if t.r["isin"]:
                        x.r = _met_aandeel(x.r, None, self.reeks)
                    self.gedekt[x.key] = [t.plek for t in past]
                    if not precies:
                        self.wijkt_af.add(x.key)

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
        keuze = self._antwoord(x)
        if mist and (keuze.get("soort") in ("opnieuw", "koppel", "apart") or keuze.get("kosten")) and x.r["isin"] in self.aandelen:
            x.acties = ["terug"]
            return
        x.koppel = {}
        eerder = [] if len(x.vast) == 0 else ["Eerder bevestigd voor deze rekening." if any(gemaakt for _, gemaakt in x.vast.values()) else "Eerder gekoppeld aan je eigen invoer."]
        if mist:
            x.waarschuwingen.append("Een boeking uit de bron heb je verwijderd. Zij blijft weg.")
        x.zet("verwerkt", " ".join([*eerder, *([mist] if mist else [])]))
        x.acties = ["opnieuw"] if mist else []

    def _toets_koppelingen(self):
        """Of elke boeking nog past bij alle bronregels die na deze import aan haar hangen, ook als die nu niet allemaal zijn aangeboden."""
        boekingen, per = {b["id"]: b for rij in self.boekingen.values() for b in rij}, defaultdict(list)
        bij_aandeel, self.kostenverschillen = {id: isin for isin, rij in self.boekingen.items() for id in (b["id"] for b in rij)}, defaultdict(list)     # per ISIN
        afwijkend, details = set(), defaultdict(list)     # per regel
        for x, stil in [*((x, True) for x in self.stil), *((x, False) for x in self.regels)]:
            if x.weg or x.r["betekenis"] in _VERKLAARD:
                continue
            y = x.geldt
            for n, (id, gemaakt) in sorted((y.koppel if y.koppel and not stil and x.status != "controleren" else y.vast).items()):
                per[id].append((x, stil, {"post": n, "aangemaakt": gemaakt, "regel": y.r, "bestand": y.bestand, "rekening": self.rekening, **self.rekeningen[self.rekening]}))
        for id, bij_boeking in per.items():
            if id not in boekingen:
                continue
            boeking, koppelingen = boekingen[id], [k for _, _, k in bij_boeking]
            bronnen = bronvermelding(boeking, koppelingen)
            kosten = _kostenverschil(boeking, koppelingen)
            # Naast het kostenverschil blijft alleen over wat ook met het juiste bedrag nog afwijkt, zoals de dag.
            rest = bronvermelding({**boeking, "bedrag": kosten[0]}, koppelingen) if kosten else bronnen
            for (x, _, _), bron, ook in zip(bij_boeking, bronnen, rest):
                afwijkend |= {x.key} if ook["verschil"] else set()
                # Bij een gewijzigde bronregel staat al dat de boeking bleef zoals zij was.
                details[x.key] += filter(None, (bron["verschil"] if not x.vervangt else None, kosten and kosten[1]))
            if kosten:
                # Hoort bij het aandeel: ook een boeking waarvan nu geen bronregel is aangeboden, kan te laag of te hoog zijn.
                self.kostenverschillen[bij_aandeel[id]].append((kosten[1], [x for x, stil, _ in bij_boeking if not stil]))
        for x in self.regels:
            if x.key in afwijkend and not x.vervangt:
                x.waarschuwingen.append("Je boeking wijkt af van de bron en blijft staan.")
            if details[x.key]:
                x.reden = " ".join(filter(None, (x.reden, *dict.fromkeys(details[x.key]), "Je boeking blijft staan.")))

    def _afrekening(self, x):
        """Een geldbeweging bij een koop of verkoop wijzigt nooit het aantal stukken. Zij kan wel laten zien dat er een transactie ontbreekt."""
        r = x.r
        handel = self.handel.get((r["order"], r["isin"]), []) if r["order"] else []
        if x.key in self.strijdig:
            return x.zet("controleren", self.strijdig[x.key], _ONEENS)
        if x.key in self.wijkt_af:
            return x.zet("controleren", f"Hoort bij {_transacties(self.gedekt[x.key])}, maar de kosten of de belasting verschillen. De boeking volgt de transactie; het aantal stukken staat vast.",
                         "De kosten of de belasting bij een transactie verschillen tussen de exports. Het aantal stukken staat vast.")
        if x.key in self.gedekt:
            return x.zet("verwerkt", f"Hoort bij {_transacties(self.gedekt[x.key])}. Er komen geen stukken bij.")
        if r.get("zonder_isin"):
            x.zet("controleren", "Een geldbedrag bewijst geen aantal stukken. Voeg de export Beleggingen over deze dag toe." if x.stuk else
                  "Alleen de nettobijschrijving is bekend. Voeg de export Beleggingen over deze dag toe voor het bruto bedrag en de inhouding.",
                  "Bij een afrekening ontbreekt de transactie. Voeg de export Beleggingen toe." if x.stuk else "Van een uitkering is alleen het nettobedrag bekend. Voeg de export Beleggingen toe.").onzeker = x.stuk
            return x
        if not r["order"] and (zelfde := next((m for m in self.mutaties if m.r["isin"] == r["isin"] and _handel(m.r) == _handel(r) and Decimal(m.r["aantal"]) == Decimal(r["aantal"])), None)):
            self.mutaties.remove(zelfde)
            return x.zet("verwerkt", f"Hoort bij de regel in {zelfde.plek}.")
        x.zet("controleren", f"Deze afrekening past bij geen uitvoering die nog over is van dezelfde order. Bekend: {_transacties(t.plek for t in handel)}. Mogelijk ontbreekt een transactie. Voeg het transactieoverzicht over deze dag toe." if handel else
              "Deze afrekening bewijst geen aantal stukken. Voeg het transactieoverzicht over deze dag toe.",
              "Bij een afrekening ontbreekt de transactie. Voeg het transactieoverzicht toe.").onzeker = True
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
                     "Kosten bij een transactie. Voeg het transactieoverzicht over deze dag toe; daar staan zij bij de koop of verkoop.",
                     "Kosten verschillen tussen de exports." if handel else "Bij kosten ontbreekt de transactie. Voeg het transactieoverzicht toe.")

    # -- Eigen invoer

    def _koppel_eigen(self):
        """De keuzes van de belegger over eigen invoer. Eerst alle keuzes: zij bepalen wat voor de rest overblijft."""
        for x in self.regels:
            keuze = self._antwoord(x)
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
                # Wat er van eigen kosten overblijft, noemt `_kostenverschil`.
                if x.reden and not n and n not in x.vast and not gemaakt and x.r["betekenis"] not in _VERKLAARD and (rest := self.rest.get(id)):
                    x.waarschuwingen.append("Een deel van je eigen boeking is nog niet door de bron verklaard.")
                    x.reden += f" Van je boeking is {_omvang(rest, _posten(x.r)[n])} nog niet door de bron verklaard."

    def _tel_eigen(self):
        """Wat eigen boekingen nog kunnen verklaren, na wat eerdere imports daaraan koppelden."""
        van_import = {p["boeking"] for o in self.eigen for p in o["koppelingen"] if p["aangemaakt"]}
        self.rest = {b["id"]: _hoeveel(b) for boekingen in self.boekingen.values() for b in boekingen
                     if b["rekening"] == self.rekening and b["id"] > 0 and b["id"] not in van_import and _hoeveel(b) and b["soort"] in ("koop", "verkoop", *GELDSOORTEN)}
        for o in self.eigen:
            for p in o["koppelingen"]:
                if self.rest.get(p["boeking"]) and o["regel"]["betekenis"] not in _VERKLAARD:
                    self._verbruik(p["boeking"], _posten(o["regel"])[p["post"]])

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

    def _kandidaten(self, x, post, isin=None):
        """Eigen boekingen die dezelfde gebeurtenis kunnen zijn, en of zij haar helemaal kunnen verklaren."""
        mogelijk = ((b, _verklaart(b, self.rest.get(b["id"]), x.r, post)) for b in self.boekingen.get(isin or x.r["isin"], []))
        return [(b, past) for b, past in mogelijk if past is not None]

    def _vraag_eigen(self, x):
        """Of de belegger eerst moet zeggen of een post zijn eigen boeking is. Elke post krijgt die vraag, ook de kosten bij een transactie: een antwoord geldt alleen voor de post waarover het ging."""
        keuze = self._antwoord(x)
        for n, post in enumerate(_posten(x.r)):
            if n in x.koppel or _apart_opnemen(keuze, n) or not (gevonden := self._kandidaten(x, post)):
                continue
            x.kandidaten = _vergelijk(n, gevonden)
            past = any(past for _, past in gevonden)
            x.acties = [*(["koppel"] if past else []), "apart", *(["terug"] if keuze else [])]
            zelf = "een inhouding" if post["soort"] == "dividendbelasting" else "kosten"
            wat = f"{_naam(x.r, n)} van {gemeld(str(post['bedrag']), post['valuta'])}" if n else None
            x.zet("controleren", (f"Je hebt rond deze dag zelf {zelf} geboekt. Koppel de {wat} daaraan, of neem dit bedrag apart op als het iets anders is." if past else
                                  f"Wat je rond deze dag zelf boekte, verklaart de {wat} niet helemaal. Pas dat aan bij Transacties, of neem dit bedrag apart op.") if n else
                  "Je hebt dit misschien al zelf geboekt. Koppel deze regel aan je eigen invoer, of neem haar apart op als het een andere boeking is." if past else
                  "Je hebt rond deze dag een boeking die deze regel niet helemaal verklaart. Pas die aan bij Transacties, of neem deze regel apart op.",
                  "Je hebt een bronregel misschien al zelf geboekt. Koppel haar aan je eigen invoer of neem haar apart op." if past else
                  "Je eigen invoer verklaart een bronregel niet helemaal. Pas die aan bij Transacties of neem de regel apart op.")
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
        regels = [x for x in self.regels if x.r["isin"] == isin and x.stuk and not x.weg and x.bewaar and x.key not in self.wijkt_af]
        voor = [x for x in regels if x.r["datum"] and _dag(x.r["datum"]) <= begin]
        for kant, eind in ((voor, begin), ([x for x in regels if x not in voor], date.max)):
            blok, rij = self.wacht.get(isin), []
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

    def koppeling(self, x, stil):
        """De boekingen waaraan deze regel na de import hangt, waarom zij openstaat als geen koppeling dat zegt, en of Opslag haar ongewijzigd houdt."""
        o, open_, koppel = x.opgeslagen, x.status == "controleren", x.vast if stil else x.koppel
        # Alleen de belegger maakt een heropende koppeling los. Anders blijft zij staan: herstelt hij zijn boeking, dan klopt zij weer.
        blijft = open_ and o and o["heropend"] and self._antwoord(x).get("soort") != "los" and o["regel"]["isin"] == x.r["isin"] and koppel in ({}, x.vast)
        links = x.vast if open_ and (blijft or x.r["betekenis"] not in _VERKLAARD) else koppel
        return links, x.reden if open_ and not blijft and not (links and x.r["betekenis"] in _VERKLAARD) else None, blijft     # een koppeling beoordeelt `open_punten`

    def stukregels(self):
        """Per ISIN de bronregels die op stukken wijzen zoals zij na de import zijn. Elke stand, op de begindag en op de peildatum, rust op deze lijst.
        Ook de kandidaten van regels waarvan het aandeel nog niet vaststaat."""
        uit, mogelijk = defaultdict(list), {}
        for x, stil in [*((x, True) for x in self.stil), *((x, False) for x in self.regels)]:
            if x.weg or not x.bewaar or x.status == "geld" or x.verhuisd:
                continue
            links, reden, _ = self.koppeling(x, stil)
            punt = {"id": x.opgeslagen and x.opgeslagen["id"], "rekening": self.rekening, "datum": _dag(x.r["datum"]), "regel": x.r, "tekst": reden}
            if x.r["isin"] and x.stuk and (x.status == "controleren" and x.onzeker or links and x.r["betekenis"] in _VERKLAARD):
                uit[x.r["isin"]].append({**punt, "boeking": links.get(0, (None,))[0]})
            for k in self.kandidaten(x)["aandelen"] if x.mogelijk else ():
                uit[k["isin"]].append({**punt, "boeking": None})
                mogelijk.setdefault(k["isin"], k)
        return uit, mogelijk

    def _doel(self, x):
        """De boeking die deze mutatie volgens de belegger verklaart."""
        keuze = self._antwoord(x)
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
                x.zet("controleren", " ".join([*fouten, *([] if toekomst else ["Vul de eerdere historie aan of leg een beginpositie vast."])]),
                      "Een bronregel heeft een datum in de toekomst." if toekomst else "De historie vóór een bronregel ontbreekt of sluit niet aan. Vul haar aan of geef een beginpositie op.").onzeker = x.stuk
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
                return x.zet("controleren", f"{fout} Koppel alle bijbehorende regels of verbeter je boeking.",
                             "Je splitsing of overboeking past niet bij de gekoppelde bronregels. Koppel alle regels of verbeter je boeking.")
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
        # Zonder ISIN in de bron zegt alleen een gelijke naam dat beide regels hetzelfde aandeel noemen; een keuze van de belegger lost een omzetting niet op.
        def noemt(y):
            return _naamdelen(y.r["product"]) if y.r.get("zonder_isin") else y.r["isin"]
        eigen = next((y for y in zelfde if noemt(y) == noemt(x)), None)
        if eigen:
            x.zet("controleren", f"De bron toont geen uitgevoerde order. Samen met {eigen.plek} kan dit een splitsing of samenvoeging zijn. Boek die bij Transacties en koppel daarna deze regels.",
                  "Stukken wijzigden zonder uitgevoerde order. Dit kan een splitsing of samenvoeging zijn.")
            return
        # Bij meer mogelijke tegenregels is niet bekend welke erbij hoort; alleen gelijke aantallen op hetzelfde moment wijzen er één aan.
        passend = [y for y in zelfde if y.r["tijd"] == r["tijd"]]
        gelijk = [y for y in passend if Decimal(y.r["aantal"]) == -q]
        ander = gelijk[0] if len(gelijk) == 1 else passend[0] if len(passend) == 1 else None
        kanten = (kant(x), ander and kant(ander))
        x.wissel = dict(zip(("van", "naar"), kanten if q is None or q < 0 else kanten[::-1]))
        x.zet("controleren", "De bron toont geen uitgevoerde order. Mogelijk is dit aandeel omgezet naar een ander ISIN. AIMM boekt geen verkoop of aankoop en laat de stand open."
              if ander or r["label"] else "De bron toont geen uitgevoerde order. Het kan een omzetting naar een ander ISIN, een splitsing of een overboeking zijn. "
              "Een splitsing of overboeking boek je bij Transacties; koppel daarna deze regel.",
              "Stukken wijzigden zonder uitgevoerde order. Dit kan een omzetting, splitsing of overboeking zijn.")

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
            if len(bij) != 1:
                x.waarschuwingen.append("Bij een inhouding of haar tegenboeking staat niet vast bij welk dividend zij hoort.")
            x.reden = " ".join(filter(None, (x.reden, f"{tekst} bij het dividend van {gemeld(bij[0].r['bedrag'], bij[0].r['valuta'])} in {bij[0].plek}." if len(bij) == 1 else
                                             f"{tekst}. Bij welk dividend zij hoort, staat niet vast.")))


def _apart_opnemen(keuze, n):
    """Of de belegger deze post van een regel een andere boeking noemt dan zijn eigen invoer."""
    return keuze.get("kosten", {}).get(n) == 0 if n else keuze.get("soort") == "apart"


def _vergelijk(n, gevonden):
    """De eigen boekingen naast post `n`, voor het scherm."""
    return [{**{k: b[k] for k in ("id", "soort", "valuta")}, "post": n, "datum": b["datum"].isoformat(), "aantal": b["aantal"] and _tekst(b), "bedrag": None if b["bedrag"] is None else f"{b['bedrag']:f}", "past": past} for b, past in gevonden]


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
        daar = [o["regel"] for o in opgeslagen if o["rekening"] == id and o["open"] is None and o["regel"]["betekenis"] != "geld"]
        kenmerken, orders = Counter(r["kenmerk"] for r in daar), {r["order"] for r in daar if r["order"]}
        eigen = Counter((isin, *_kern(b)) for isin, reg in registraties.items() for b in reg["boekingen"] if b["rekening"] == id)
        n = 0
        for r in regels:
            if kenmerken[r["kenmerk"]]:
                kenmerken[r["kenmerk"]] -= 1
                n += 1
            elif r["overzicht"] == "rekening" and r["order"] in orders:
                n += 1
            elif not r["gebrek"] and r["betekenis"] in ("uitvoering", *GELDSOORTEN) and r["order"] not in orders:
                sleutel = r["isin"], *_kern(_posten(r)[0])
                if eigen[sleutel]:
                    eigen[sleutel] -= 1
                    n += 1
        if n:
            uit.append({"rekening": wat["naam"], "aantal": n})
    return uit


def herhaald(bestanden):
    """Per bestand de naam van een eerder bestand met precies dezelfde boekingen, of None. Zulke regels tellen eenmaal. Een gelijk portefeuilleoverzicht
    is geen herhaling: het kan de stand van een andere dag zijn."""
    uit, gehad = [], {}
    for b in bestanden:
        sleutel = b["overzicht"] != "portefeuille" and tuple(r["kenmerk"] for r in b["regels"])
        uit.append(gehad.get(sleutel) if sleutel else None)
        gehad.setdefault(sleutel, b["naam"])
    return uit


def standdag(bestand):
    """Voor welke dag een portefeuilleoverzicht de stand noemt en of het bestand die zelf noemt, of None bij een ander overzicht. De dag uit het
    bestand (`datum`) gaat voor; alleen zonder die dag telt wat de belegger opgaf (`opgegeven`)."""
    if bestand["overzicht"] != "portefeuille":
        return None
    return {"datum": _dag(bestand["datum"]) or bestand["opgegeven"], "in_bestand": bool(bestand["datum"])}


def _overzichten(bestanden, doel):
    """De portefeuilleoverzichten die de belegger als `begin` of als `controle` aanwees, met hun nummer. Alleen zijn keuze telt."""
    return [(n, b) for n, b in enumerate(bestanden) if b["overzicht"] == "portefeuille" and b.get("doel") == doel]


def standvragen(bestanden, peildatum, vandaag):
    """Wat de belegger eerst moet oplossen voordat portefeuilleoverzichten een beginstand of een controle kunnen zijn."""
    begin, controles = ([b for _, b in _overzichten(bestanden, doel)] for doel in ("begin", "controle"))
    uit = [f"Kies bij {b['naam']} of het de beginstand is of een eindstand controleert." for b in bestanden if b["overzicht"] == "portefeuille" and not b.get("doel")]
    if len(begin) > 1:
        uit.append(f"Kies hoogstens één beginstand. Nu zijn het er {len(begin)}: {opsomming(b['naam'] for b in begin)}.")
    per_dag = defaultdict(list)
    for b in [*begin, *controles]:
        if not (dag := standdag(b)["datum"]):
            uit.append(f"Vul bij {b['naam']} in aan het einde van welke dag deze stand geldt.")
        elif dag > vandaag:
            uit.append(f"De dag van de stand in {b['naam']} ligt in de toekomst.")
        elif b in controles:
            per_dag[dag].append(b["naam"])
    uit += [f"{opsomming(namen)} controleren allebei {dagtekst(dag.isoformat())}. Kies per dag één overzicht." if len(namen) == 2 else
            f"{opsomming(namen)} controleren allemaal {dagtekst(dag.isoformat())}. Kies per dag één overzicht." for dag, namen in sorted(per_dag.items()) if len(namen) > 1]
    if len(begin) == 1 and (dag := standdag(begin[0])["datum"]):
        if peildatum and peildatum < dag <= vandaag:
            uit.append(f"De beginstand in {begin[0]['naam']} is van {dagtekst(dag.isoformat())}. Dat is na je peildatum van {dagtekst(peildatum.isoformat())}. Kies een peildatum op of na die dag.")
        uit += [f"{naam} controleert {dagtekst(d.isoformat())}. Dat is niet na de beginstand van {dagtekst(dag.isoformat())}. Kies een latere dag of een ander doel."
                for d, namen in sorted(per_dag.items()) if d <= dag for naam in namen]
    return uit


def _niet_te_lezen(regels):
    """Per positie uit een portefeuilleoverzicht, naar haar regelnummer, waarom zij geen aantal bewijst. Wat ontbreekt, is wel te gebruiken."""
    keer = Counter(r["isin"] for r in regels if r["betekenis"] not in _BUITEN)
    return {r["van"]: r["gebrek"] or f"Het overzicht noemt {r['isin']} {keer[r['isin']]} keer. Welke stand klopt, staat niet vast."
            for r in regels if r["betekenis"] not in _BUITEN and (r["gebrek"] or keer[r["isin"]] > 1)}


def _op_rekening(b, rekening):
    """Of een boeking stukken op deze rekening zet of eraf haalt."""
    return b["soort"] not in (*GELDSOORTEN, "splitsing") and rekening in (b["rekening"], b["naar"])


def _bewijst(boekingen, rekening, dag):
    """Of de boekingen iets zeggen over de stand op deze rekening op deze dag: er is dan al in stukken geboekt, of een beginpositie legt de stand vast.
    Alleen een latere koop bewijst niet dat er eerder geen stukken waren."""
    return any(_op_rekening(b, rekening) and (b["soort"] == "beginpositie" or b["datum"] and b["datum"] <= dag) for b in boekingen)


def _met_beginstand(maak, nr, bestand, aandelen, registraties, rekeningen, rekening, keuzes):
    """Het voorstel met de standen uit een portefeuilleoverzicht, en per ISIN wat het scherm over die stand meldt. `maak(begin, wacht)` beoordeelt de
    transacties. Eerst zonder het overzicht: alleen zo blijkt of de boekingen, met de transacties uit deze import, er zelf al op uitkomen."""
    dag, zelf, meldingen = standdag(bestand)["datum"], keuzes["begin"], {}
    moment = dagtekst(dag.isoformat())
    regels = [_Regel(f"{nr}:{r['van']}", bestand["naam"], {**r, "datum": dag.isoformat()}) for r in bestand["regels"]]
    gebreken, goed = _niet_te_lezen(bestand["regels"]), {}
    for x in regels:
        x.bewaar = False     # alleen een overgenomen stand gaat naar Opslag
        if x.r["betekenis"] in _BUITEN:
            x.zet("geld", "Deze regel noemt geen aandeel en levert geen stukken op.")
        elif gebrek := gebreken.get(x.r["van"]):
            x.zet("controleren", f"{gebrek} Deze stand is niet overgenomen.", "Een regel in het portefeuilleoverzicht is niet over te nemen. Controleer haar of geef de beginpositie zelf op." if x.r["gebrek"] else
                  "Het portefeuilleoverzicht noemt dit aandeel meer dan eens. Geef de beginpositie zelf op.")
        else:
            goed[x.r["isin"]] = x

    def eigen(isin):
        return registraties.get(isin, {"boekingen": []})["boekingen"]

    def stand(boekingen, bronregels=()):
        """De bewezen stand op de begindag, of None. Zonder `bronregels` wat de boekingen alleen zeggen."""
        gevonden = _bewijst(boekingen, rekening, dag) and stand_op_dag(boekingen, rekeningen, bronregels, rekening, dag)[0]
        return Fraction(gevonden["exact"]) if gevonden else None

    def bewezen(isin):
        """De stand die de eindcontrole op deze dag ook zou geven, met dezelfde bronregels."""
        elders = [p for p in registraties.get(isin, {"bronregels": []})["bronregels"] if p["rekening"] != rekening]
        return stand(v.boekingen.get(isin, []), [*elders, *stukregels[isin]])

    bij_aandeel = {x.r["isin"]: x for x in regels if x.r["isin"] in aandelen}
    v = maak(zelf, {isin: x for isin, x in bij_aandeel.items() if isin not in goed or isin in zelf})
    stukregels, _ = v.stukregels()
    q_van = {isin: Fraction(x.r["aantal"]) for isin, x in goed.items()}
    sluit_aan = {isin for isin, q in q_van.items() if bewezen(isin) == q}
    # Komen de eigen boekingen er al op uit, maar staat er nog een regel open, dan blijft de historie staan en de vraag of zij aansluit open.
    onzeker = {isin for isin, q in q_van.items() if isin not in sluit_aan and stand(v.boekingen.get(isin, [])) == stand(eigen(isin)) == q}
    begin = {isin: {"datum": dag, "aantal": Decimal(x.r["aantal"])} for isin, x in goed.items() if isin in aandelen and isin not in sluit_aan | onzeker and isin not in zelf}
    if begin:
        v = maak({**zelf, **begin}, {isin: x for isin, x in bij_aandeel.items() if isin not in sluit_aan})
        stukregels, _ = v.stukregels()
    for isin, x in goed.items():
        q, aantal = q_van[isin], f"{getal(Decimal(x.r['aantal']), 6)} st."
        fout = v.beginfout.pop(isin, None) if isin in begin else None
        if isin in sluit_aan:
            tekst = f"De stand van {aantal} op {moment} sluit aan op je boekingen. Er komt geen beginpositie bij."
            meldingen[isin] = {"soort": "sluit_aan", "tekst": tekst}
            x.zet("verwerkt", tekst)
        elif isin not in aandelen or isin in begin and not fout:
            meldingen[isin] = {"soort": "nieuw", "tekst": f"Beginpositie: {aantal} op {moment}."}
            if isin in aandelen:
                x.bewaar, x.koppel[0] = True, (next(b["id"] for b in v.boekingen[isin] if b["soort"] == "beginpositie" and b["rekening"] == rekening), True)
                x.zet("nieuw", "Het aantal aan het einde van die dag. Dit is geen aankoop; de koers en de waarde uit het overzicht gaan niet mee.")
            else:
                tekst = "Dit aandeel staat nog niet in Mijn aandelen. Kies een notering om het toe te voegen."
                x.zet("controleren", tekst, tekst).vraag = "notering"
        else:
            daar, zeker = stand(v.boekingen.get(isin, [])), bewezen(isin)
            al = next((b["datum"] for b in v.boekingen.get(isin, []) if b["soort"] == "beginpositie" and b["rekening"] == rekening and b["datum"]), None)
            volgens = daar is not None and getal(Decimal(daar.numerator) / daar.denominator, 6)
            if daar is not None and zeker is None:
                reden = f"Je boekingen komen uit op {volgens}, maar een bronregel die deze stand kan raken, staat nog open. Of de stand aansluit, staat daardoor niet vast."
            elif daar is not None and daar != q:
                reden = f"Volgens je boekingen waren het er toen {volgens}."
            else:
                reden = f"Je hebt hier al een beginpositie op {dagtekst(al.isoformat())}." if al else fout or "Je boekingen bewijzen geen stand op die dag."
            tekst = f"Het portefeuilleoverzicht noemt {aantal} op {moment}. {reden} Je boekingen blijven staan."
            x.zet("controleren", tekst, tekst)
    v.regels += regels
    return v, meldingen


def _eindcontrole(v, bestand, stand_op, raakt, mogelijk, wissels):
    """Een portefeuilleoverzicht naast de standen na het voorstel, aan het einde van zijn dag. Vergelijkt alleen en boekt niets.

    `stand_op(isin, dag)`: de stand of waarom zij ontbreekt. `raakt(dag)`: de ISIN's met een boeking of bronregel op deze rekening. `mogelijk`: wat alleen kandidaat is.
    `wissels`: wat op deze rekening een ander ISIN kreeg. Vóór die dag noemt het overzicht het oude."""
    dag, posities = standdag(bestand)["datum"], [r for r in bestand["regels"] if r["betekenis"] not in _BUITEN]
    gebreken = _niet_te_lezen(posities)
    bij = {r["isin"]: r for r in posities if r["isin"]}
    # Zolang een regel haar aandeel niet noemt, kan zij elk aandeel zijn dat verder in het overzicht ontbreekt.
    naamloos = [r for r in posities if not r["isin"]]
    wachtend = [x for x in v.regels if x.status == "controleren" and x.onzeker and x.bewaar and not x.weg and (not x.r["datum"] or _dag(x.r["datum"]) <= dag)]
    uit = []

    def meld(soort, naam, isin=None, *, broker=None, aimm=None, tekst=None, key=None):
        verschil = Fraction(aimm["exact"]) - Fraction(broker["exact"]) if soort != "sluit_aan" and broker and aimm else None
        uit.append({"soort": soort, "isin": isin, "isin_toen": (toen := isin and isin_op(isin, dag, wissels)), "isin_nu": isin if isin != toen else None, "naam": naam, "in_overzicht": isin in bij if isin else None, "broker": broker, "aimm": aimm, "verschil": verschil and getekend(verschil), "tekst": tekst, "key": key})

    for isin in sorted(bij.keys() | raakt(dag)):
        r, (aimm, reden) = bij.get(isin), stand_op(isin, dag)
        gebrek = r and gebreken.get(r["van"])
        # Zonder boeking in stukken tot en met deze dag is nul geen bewezen stand, wat het overzicht ook noemt.
        if leeg := bool(aimm) and not _bewijst(v.boekingen.get(isin, []), v.rekening, dag):
            aimm, reden = None, "In AIMM is hier tot en met deze dag niets in stukken geboekt."
        # Een kandidaat die verder nergens staat, is geen positie. De open regel zelf staat hieronder.
        if not r and (leeg or isin in mogelijk and not _bewijst(v.boekingen.get(isin, []), v.rekening, dag) and not any(x.r["isin"] == isin for x in v.regels) or naamloos and aimm and Fraction(aimm["exact"]) == 0):
            continue
        naam = v.aandelen.get(isin, {}).get("naam") or r and r["product"] or next((x.r["product"] for x in v.regels if x.r["isin"] == isin and x.r["product"]), isin)
        broker = hoeveelheid(Fraction(r["aantal"])) if r and not gebrek else None
        if leeg and not gebrek:
            meld("alleen_broker", naam, isin, broker=broker, tekst=reden)
        elif gebrek or not aimm:
            begin = [x for x in v.regels if x.status == "controleren" and x.r["betekenis"] == "positie"]
            open_ = _te_openen([x for x in [*wachtend, *begin] if x.r["isin"] == isin or x.mogelijk and isin in {k["isin"] for k in v.kandidaten(x)["aandelen"]}])
            meld("onbekend", naam, isin, broker=broker, aimm=aimm, tekst=" ".join(filter(None, (gebrek, reden))) or "De beginstand uit het portefeuilleoverzicht staat niet vast.", key=open_ and (open_.wacht_op or open_.key))
        elif not r:
            if naamloos and Fraction(aimm["exact"]):
                meld("onbekend", naam, isin, aimm=aimm, tekst="Een regel zonder leesbaar ISIN in het overzicht kan dit aandeel zijn.")
            else:
                meld("alleen_aimm" if Fraction(aimm["exact"]) else "sluit_aan", naam, isin, aimm=aimm)
        elif Fraction(aimm["exact"]) == Fraction(r["aantal"]):
            meld("sluit_aan", naam, isin, broker=broker, aimm=aimm)
        else:
            meld("verschil" if Fraction(aimm["exact"]) else "alleen_broker", naam, isin, broker=broker, aimm=aimm)
    for r in naamloos:
        meld("onbekend", r["product"] or _vindplaats(r), tekst=f"{gebreken[r['van']]} Zie {_vindplaats(r)} van {bestand['naam']}.")
    zonder = defaultdict(list)
    for x in wachtend:
        if not x.r["isin"]:
            zonder[_naamdelen(x.r["product"]) or x.key].append(x)
    for regels in zonder.values():
        x = _te_openen(regels)
        meld("onbekend", x.r["product"] or x.plek, key=x.wacht_op or x.key,
             tekst=f"{'Een bronregel' if len(regels) == 1 else f'{len(regels)} bronregels'} tot en met deze dag {'kan' if len(regels) == 1 else 'kunnen'} stukken wijzigen, maar bij welk aandeel staat nog niet vast.")
    volgorde = ("verschil", "alleen_broker", "alleen_aimm", "onbekend", "sluit_aan")
    uit.sort(key=lambda p: (volgorde.index(p["soort"]), p["naam"].casefold(), p["isin"] or ""))
    gelijk, open_ = [p for p in uit if p["soort"] == "sluit_aan"], [p for p in uit if p["soort"] != "sluit_aan"]
    onbekend = sum(p["soort"] == "onbekend" for p in open_)
    anders = len(open_) - onbekend
    sluit = "1 positie sluit aan" if len(gelijk) == 1 else f"{len(gelijk)} posities sluiten aan"
    tekst = ", ".join(filter(None, (anders and f"{anders} {'verschil' if anders == 1 else 'verschillen'}", onbekend and f"{onbekend} nog niet te controleren", gelijk and sluit))) if open_ else sluit if gelijk else "Het overzicht en AIMM noemen geen aandelen"
    return {"dag": dag.isoformat(), "bestand": bestand["naam"], "klopt": not open_, "tekst": f"{tekst}.", "afwijkingen": open_, "gelijk": gelijk}


def _voorstel(g, aandelen, rekeningen, rekening, vandaag):
    """Het voorstel voor deze gegevens, met wat het scherm over de beginstand meldt."""
    nr, portefeuille = next(iter(_overzichten(g.bestanden, "begin")), (None, None))

    def maak(begin, wacht):
        # Een portefeuilleoverzicht houdt zijn plaats: het nummer van een bestand staat in de sleutel van elke regel.
        return _Voorstel([b if b["overzicht"] != "portefeuille" else {**b, "regels": []} for b in g.bestanden], g.opgeslagen, aandelen, g.registraties, rekeningen, rekening, {**g.keuzes, "begin": begin}, vandaag, wacht)

    return _met_beginstand(maak, nr, portefeuille, aandelen, g.registraties, rekeningen, rekening, g.keuzes) if portefeuille else (maak(g.keuzes["begin"], {}), {})


class _Standen:
    """De standen na een voorstel. Elke peildatum en controledag gebruikt deze."""

    def __init__(self, v, registraties, rekeningen, rekening, wacht_op_opvolger=()):
        """`wacht_op_opvolger`: de oude en nieuwe ISIN's van een bewezen wissel waarvan de opvolger nog geen notering heeft."""
        self.v, self.registraties, self.rekeningen, self.rekening, self.wacht_op_opvolger = v, registraties, rekeningen, rekening, wacht_op_opvolger
        self.stukregels, self.mogelijk = v.stukregels()
        # Een stand uit het beginbestand die op een notering wacht, staat nog in geen boeking.
        self.zonder_notering = {x.r["isin"] for x in v.regels if x.r["betekenis"] == "positie" and x.vraag == "notering"}

    def met_geld(self, dag):
        """De aandelen waarbij een bronregel met een geldbedrag op bezit wijst, ook als zij nog open staan of hun boeking is verwijderd."""
        return {x.r["isin"] for x in [*self.v.stil, *self.v.regels] if x.r["isin"] and not x.weg and x.geld and (not x.r["datum"] or _dag(x.r["datum"]) <= dag)}

    def bronregels_na(self, isin):
        return [*(p for p in self.registraties.get(isin, {"bronregels": []})["bronregels"] if p["rekening"] != self.rekening), *self.stukregels.get(isin, ())]

    def op(self, isin, dag):
        """De stand na het voorstel, of waarom zij ontbreekt."""
        if isin in self.v.wacht:
            return None, None     # geen nul: de open regel uit het overzicht noemt al wat ontbreekt
        if isin in self.wacht_op_opvolger:
            return None, "De ISIN-wissel telt pas mee als je bij de opvolger een notering kiest."
        if isin in self.zonder_notering:
            return None, "De beginstand telt pas mee als je bij dit aandeel een notering kiest."
        return stand_op_dag(self.v.boekingen.get(isin, []), self.rekeningen, self.bronregels_na(isin), self.rekening, dag, isin in self.met_geld(dag))

    def raakt(self, dag):
        """De ISIN's met een boeking of bronregel op deze rekening."""
        return self.met_geld(dag) | self.stukregels.keys() | self.v.wacht.keys() | self.zonder_notering | {
            isin for isin, boekingen in self.v.boekingen.items() if any(self.rekening in (b["rekening"], b["naar"]) for b in boekingen)}


def _met_wissels(g, bevestigd, berichten, aandelen, rekeningen, rekening, vandaag):
    """De gegevens na elke wissel die op deze rekening vaststaat: wat eerder is `bevestigd` en wat de bestanden nu met een beursbericht bewijzen.

    Ook de nieuwe wissels, de ISIN's die op een notering van de opvolger wachten, en per kenmerk van een open regel welk bewijs ontbreekt."""
    def dag_van(bestand):
        return stand and stand["datum"] if (stand := standdag(bestand)) else None

    def stand_bij(na, naar):
        return _Standen(_voorstel(na, {naar: {"naam": naar}} | aandelen, rekeningen, rekening, vandaag)[0], na.registraties, rekeningen, rekening).op

    for w in bevestigd:
        g = g.met(w, rekening, rekeningen, dag_van, boek=False)
    nieuw, hints, namen = herken(g, berichten, rekening, rekeningen, dag_van, stand_bij)
    opvolger = {}
    for w in reversed(nieuw):
        opvolger[w["van"]] = opvolger.get(w["naar"], w["naar"])
    wacht = set()
    for w in nieuw:
        # Zonder notering bij de opvolger is er nog geen plaats voor de boekingen. Dan blijft in Opslag alles zoals het was.
        if opvolger[w["van"]] not in aandelen:
            wacht |= {w["van"], w["naar"], opvolger[w["van"]]}
        g = g.met(w, rekening, rekeningen, dag_van, boek=opvolger[w["van"]] in aandelen)
    g.keuzes = {**g.keuzes, "namen": namen}
    return g, nieuw, wacht, hints


def importvoorstel(bestanden, opgeslagen, aandelen, registraties, rekeningen, rekening, keuzes, peildatum, vandaag, perioden=(), berichten=None, bevestigd=()):
    """Wat de regels uit deze bestanden op deze rekening zouden veranderen, en wat Opslag daarvoor bewaart.

    `opgeslagen`: de bronregels van eerdere imports bij deze broker. `aandelen`: per ISIN de naam en noteringscode, met de zojuist gekozen noteringen.
    `registraties`: per ISIN de boekingen en de bronregels die op stukken wijzen. `perioden`: waarover eerder een export op deze rekening is bevestigd.
    `berichten`: per dag de gelezen beursberichten; een dag die ontbreekt, was niet te raadplegen. `bevestigd`: de ISIN-wissels die op deze rekening al zijn verwerkt.
    Geeft het voorstel voor de belegger en het plan voor Opslag."""
    # Een koppeling die de boekingen van nu niet meer dragen, staat weer open.
    stukken = defaultdict(list)
    for o in opgeslagen:
        if o["onzeker"] and o["open"] is None:
            stukken[o["regel"]["isin"]].append({"id": o["id"], "rekening": o["rekening"], "datum": _dag(o["regel"]["datum"]), "regel": o["regel"], "tekst": None,
                                                "boeking": next((k["boeking"] for k in o["koppelingen"]), None)})
    heropend = {p["id"]: p["tekst"] for isin, regels in stukken.items() for p in open_punten(registraties.get(isin, {"boekingen": []})["boekingen"], rekeningen, regels)}
    bewaard = {o["id"]: o for o in opgeslagen}
    opgeslagen = [{**o, "open": heropend.get(o["id"], o["open"]), "heropend": o["id"] in heropend} for o in opgeslagen]
    g, wissels, wacht_op_opvolger, hints = _met_wissels(Gegevens(bestanden, opgeslagen, registraties, {**keuzes, "namen": {}, "opvolgers": {}, "wissels": {}}),
                                                        bevestigd, berichten or {}, aandelen, rekeningen, rekening, vandaag)
    alle_wissels = [*bevestigd, *wissels]
    # Vanaf hier geldt elke bewezen wissel. `eerst`: de registraties zoals Opslag ze nu heeft.
    bestanden, eerst, registraties, keuzes = g.bestanden, registraties, g.registraties, g.keuzes
    verhuisd = {isin for isin in registraties if registraties[isin]["boekingen"] != eerst.get(isin, {"boekingen": []})["boekingen"]}
    exports = [b for b in bestanden if b["overzicht"] != "portefeuille"]
    portefeuille = next((b for _, b in _overzichten(bestanden, "begin")), None)
    controles = [b for _, b in _overzichten(bestanden, "controle")]
    v, beginstanden = _voorstel(g, aandelen, rekeningen, rekening, vandaag)
    for x in v.regels:
        if x.status == "controleren" and x.r["betekenis"] == "stukmutatie" and not x.weg and (hint := hints.get(x.r["kenmerk"])):
            x.reden, x.hint = f"{x.reden} {hint}", hint
            if x.vraag != "aandeel":
                x.kort = hint
    standen_na = _Standen(v, registraties, rekeningen, rekening, wacht_op_opvolger)
    stukregels, mogelijk, bronregels_na, stand_op = standen_na.stukregels, standen_na.mogelijk, standen_na.bronregels_na, standen_na.op
    datums = [x.r["datum"] for x in v.regels if x.r["datum"] and not x.rustend]
    peildatum = peildatum or min(max(map(_dag, datums), default=vandaag), vandaag)
    plan = {"boekingen": {isin: v.boekingen[isin] for isin in sorted(v.toegevoegd | verhuisd)}, "regels": [], "weg": [], "verplaatst": {**g.verplaatst, **v.verplaatst},
            "wissels": [w for w in wissels if w["van"] not in wacht_op_opvolger]}

    def zoals_bron(r, o, kandidaten):
        """De regel en haar kandidaten voor Opslag. Wacht de wissel op een notering, dan blijft de regel bij het ISIN uit de bron en staat ook het oude aandeel open."""
        if r["isin"] not in wacht_op_opvolger and not any(k["isin"] in wacht_op_opvolger for k in (kandidaten or {"aandelen": ()})["aandelen"]):
            return r, kandidaten
        if r.get("zonder_isin") and (r["betekenis"] == "wissel" or kandidaten):
            gezien = {k["isin"] for k in (kandidaten or {"aandelen": ()})["aandelen"]}
            extra = [{"isin": isin, "naam": r["product"], "code": None, "beurs": None, "valuta": None} for isin in sorted(wacht_op_opvolger - gezien)]
            kandidaten = {"volledig": False, **(kandidaten or {}), "aandelen": [*(kandidaten or {"aandelen": ()})["aandelen"], *extra]}
        return bewaard[o["id"]]["regel"] if o else uit_bron(r), kandidaten

    for x, stil in [*((x, True) for x in v.stil), *((x, False) for x in v.regels)]:
        o, open_ = x.opgeslagen, x.status == "controleren"
        if not x.weg and not o and x.status == "geld" and noemt_geld(x.r):
            # Telt niet mee, maar kan later een wissel tegenspreken waarvan het andere bewijs nog ontbreekt.
            plan["regels"].append({"id": None, "bestand": x.bestand, "regel": x.r, "naast": [], "open": None, "onzeker": False, "koppelingen": [], "kandidaten": None})
        if not x.weg and o and o["open"] and x.status == "geld":
            # Deze geldregel hoort niet meer bij een open mutatie.
            plan["regels"].append({**{k: o[k] for k in ("id", "bestand", "naast", "onzeker", "koppelingen", "kandidaten")}, "regel": x.r, "open": None})
        if x.weg or not x.bewaar or x.status == "geld" or stil and x.r["betekenis"] == "geld":
            continue
        if x.verhuisd:
            plan["regels"].append({"id": o["id"], "bestand": o["bestand"], "regel": _met_aandeel(o["regel"], x.r["isin"], alle_wissels), "naast": o["naast"], "open": None, "onzeker": o["onzeker"],
                                   "koppelingen": o["koppelingen"], "kandidaten": o["kandidaten"]})
            continue
        if stil:
            x.koppel = dict(x.vast)
        links, reden, blijft = v.koppeling(x, stil)
        # Ook na de keuze blijft bekend wat het zoeken bij deze omschrijving vond, voor een latere regel met dezelfde naam.
        kandidaten = v.kandidaten(x) if x.te_kiezen and not x.bekend else o and o["kandidaten"]
        # Een regel die eerder is verwerkt en waarvan een boeking weg is, houdt die lege koppeling.
        eerder_verwerkt = x.bekend and x.r["betekenis"] not in _VERKLAARD and not open_ and o["koppelingen"] and not x.koppel
        verklaard = x.r["betekenis"] in ("afrekening", "nettobijschrijving", "transactiekosten", "kosten") and x.r["overzicht"] in ("rekening", "geld") or x.tegen
        if stil and x.r["isin"] == o["regel"]["isin"] or blijft or eerder_verwerkt or not (open_ or links or verklaard or x.r["betekenis"] == "wissel"):
            continue
        onzeker = x.onzeker if open_ else x.r["betekenis"] in _VERKLAARD and bool(links)
        nu = {"open": reden, "onzeker": onzeker, "koppelingen": [{"post": n, "boeking": id, "aangemaakt": gemaakt} for n, (id, gemaakt) in sorted(links.items())], "kandidaten": kandidaten}
        if not o or any(o[k] != nu[k] for k in nu) or any(o["regel"].get(k) != x.r.get(k) for k in ("isin", "betekenis", "type_en_naam")) or open_ and any(o["regel"].get(k) != x.r.get(k) for k in ("mutatiesoort", "geld")) or open_ and not x.naast <= set(o["naast"]) | {x.r["kenmerk"]}:
            nu["regel"], nu["kandidaten"] = zoals_bron(x.r, o, kandidaten)
            plan["regels"].append({"id": o and o["id"], "bestand": x.bestand, "naast": sorted(x.naast - {x.r["kenmerk"]}), **nu})
        # Een onbekende regel heeft geen boeking die aan de vorige versie hangt: de keuze van de belegger geldt dan ook als de nieuwe versie open blijft.
        if x.vervangt and (not open_ or x.r["betekenis"] == "onbekend"):
            plan["weg"].append(x.vervangt.opgeslagen["id"])
    # Wat eerder is bewaard en verder gelijk blijft, gaat met de wissel mee naar de opvolger.
    geschreven = {r["id"] for r in plan["regels"]} | {*plan["weg"]}
    for o in g.opgeslagen:
        was = bewaard[o["id"]]
        if o["id"] not in geschreven and o["regel"]["isin"] not in wacht_op_opvolger and any(o[k] != was[k] for k in ("regel", "koppelingen")):
            plan["regels"].append({**{k: o[k] for k in ("id", "bestand", "regel", "naast", "koppelingen", "kandidaten", "onzeker")}, "open": None if o.get("omgezet") else was["open"]})

    posities, historie, standen = [], [], {}
    geraakt = {x.r["isin"] for x in v.regels if x.r["isin"] in aandelen and (x.koppel or x.onzeker or x.stuk and x.opgeslagen and x.opgeslagen["open"])} | v.toegevoegd
    # Ook een kandidaat die nu zeker wordt, wijzigt.
    geraakt |= {isin for isin in verhuisd if isin in aandelen}
    geraakt |= {isin for isin in (*mogelijk, *v.geraakt, *(k["isin"] for x in v.regels if x.opgeslagen and x.opgeslagen["kandidaten"] and not x.opgeslagen["regel"]["isin"] for k in x.opgeslagen["kandidaten"]["aandelen"])) if isin in aandelen}
    # De aandelen die de belegger importeert: wat de bronregels noemen en waarvan hij de boekingen hier wijzigt. Een geldbeweging zonder aandeel hoort er niet bij.
    bij = defaultdict(list)
    for x in v.regels:
        # Voor een tegenboeking alleen hoeft de belegger geen aandeel toe te voegen.
        if not x.weg and x.status != "geld" and not x.rustend and not (x.tegen and x.r["isin"] not in aandelen):
            # `voor`: het aandeel waarheen de belegger een verwerkte regel wil verplaatsen.
            for isin in {x.r["isin"], x.voor, *x.een_van} - {None}:
                bij[isin].append(x)
    genoemd = {*bij, *(i for i in (*v.toegevoegd, *v.geraakt, *keuzes["begin"]) if i in aandelen)}

    opgevolgd = {w["van"] for w in alle_wissels}

    def raakt(dag):
        return standen_na.raakt(dag) - {isin for isin in opgevolgd & wacht_op_opvolger if isin not in {w["naar"] for w in alle_wissels}}

    for isin in sorted(geraakt | genoemd & set(aandelen), key=lambda i: aandelen[i]["naam"]):
        leeg = {"boekingen": [], "bronregels": []}
        toen, vooraf, daarna = eerst.get(isin, leeg), registraties.get(isin, leeg), v.boekingen.get(isin, [])
        standen[isin] = stand_op(isin, peildatum)
        if isin not in geraakt:
            continue
        was, wordt = bezit(toen["boekingen"], rekeningen, toen["bronregels"]), bezit(daarna, rekeningen, bronregels_na(isin))
        posities.append({"isin": isin, "rekening": {"was": stand_op_dag(toen["boekingen"], rekeningen, toen["bronregels"], rekening, peildatum)[0], "wordt": standen[isin][0]},
                         "samen": {"was": {k: was[k] for k in ("totaal", "bekend")}, "wordt": {k: wordt[k] for k in ("totaal", "bekend")}},
                         "voorgeschiedenis": [{k: g[k] for k in ("datum", "begin", "uitkomst", "tekort", "sluit_aan")} for g in wordt["voorgeschiedenis"] if g["rekening"] == rekening and g not in was["voorgeschiedenis"]]})
        # Zonder eerdere stukken op deze rekening rust de stand op de aanname dat de historie bij de eerste regel begint.
        if isin in v.toegevoegd and not any(_op_rekening(b, rekening) for b in vooraf["boekingen"]) and any(_op_rekening(b, rekening) for b in daarna) and not any(b["soort"] == "beginpositie" and _op_rekening(b, rekening) for b in daarna):
            historie.append({"isin": isin, "naam": aandelen[isin]["naam"], "vanaf": min(b["datum"] for b in daarna if _op_rekening(b, rekening)).isoformat()})

    overzicht, punten, los = _overzicht(v, bij, genoemd, standen, {h["isin"]: h["vanaf"] for h in historie}, keuzes["begin"], beginstanden, peildatum)
    eindcontroles = [_eindcontrole(v, b, stand_op, raakt, mogelijk, alle_wissels) for b in sorted(controles, key=lambda b: standdag(b)["datum"])]
    # Bij een eindcontrole mag in het scherm dicht wat geen verschil, vraag, waarschuwing of nieuwe ISIN-wissel heeft.
    afwijkend = {p["isin"] for c in eindcontroles for p in c["afwijkingen"]}
    verleden = {p["isin"] for p in posities if p["voorgeschiedenis"]}
    per_isin = {p["isin"]: p["rekening"] for p in posities}
    per_kenmerk = {x.r["kenmerk"]: x for x in reversed(v.regels) if x.r["betekenis"] == "wissel" and not x.weg}
    for a in overzicht:
        # De keten die bij dit aandeel uitkomt, voor zover haar regels in beeld zijn. De boekingen zelf gingen al mee.
        a["wissels"] = [{**{k: w[k] for k in ("datum", "van", "naar", "bron", "titel")}, "key": x.key, **wisselstatus(w, wissels, wacht_op_opvolger)} for w in alle_wissels
                        if (x := per_kenmerk.get(w["kenmerken"][0])) and x.r["isin"] == a["isin"]]
        vraagt = not a["stand"] or bool(a["punten"] or a["aanname"] or any(w["status"] != "verwerkt" for w in a["wissels"])) or a["isin"] in afwijkend | verleden | v.beginfout.keys()
        a["nieuw"], stand = _nieuw(v.boekingen.get(a["isin"], [])), per_isin.get(a["isin"])
        a["was"] = stand and stand["was"]
        a["gewijzigd"] = bool(stand) and stand["was"] != stand["wordt"]
        a["aandacht"] = vraagt or bool(a["waarschuwingen"])
        a["wijzigingen"] = _zonder_nieuwe_boeking(v, a["isin"])
        # Een gelijke stand zonder nieuwe boeking bewijst niet dat er niets is: een koppeling, verhuizing, nieuwe waarschuwing of actuele afwijking telt ook.
        a["bij_te_werken"] = vraagt or a["gewijzigd"] or bool(a["nieuw"] or a["wijzigingen"] or a["nieuwe_waarschuwingen"])
    tellen = Counter(x.status for x in v.regels)
    gelijk = Counter((x.r["kenmerk"], x.bestand) for x in v.regels if x.r["betekenis"] == "uitvoering")
    gehad, regels, groepen = Counter(), [], {}
    for x in sorted(v.regels, key=lambda x: (x.r["datum"] or "", x.r["tijd"] or "", x.r["overzicht"] == "rekening", x.bestand, x.r["van"])):
        k = x.r["kenmerk"], x.bestand
        gehad[k] += 1
        r = x.r
        soort = {"uitvoering": "Koop" if r["aantal"] and not r["aantal"].startswith("-") else "Verkoop" if r["aantal"] else "Transactie", "stukmutatie": "Mutatie in stukken", "wissel": "ISIN-wissel",
                 "afrekening": "Afrekening", "nettobijschrijving": "Nettobijschrijving", "positie": "Beginstand", "uitkering": "Uitkering", "recht": "Uitkeringsrecht"}.get(r["betekenis"]) or _SOORT.get(r["betekenis"]) or r["omschrijving"]
        negatief = r["bedrag"] and r["betekenis"] in _SOORT and Decimal(r["bedrag"]) < 0
        regels.append({"key": x.key, "bestand": x.bestand, "vindplaats": _vindplaats(r), "overzicht": OVERZICHT[r["overzicht"]], "eerder": not x.aangeboden,
                       **{veld: r[veld] for veld in ("datum", "tijd", "valutadatum", "product", "isin", "aantal", "koers", "valuta", "bedrag", "kosten", "omschrijving")},
                       "isin_bron": bron_isin(r), "isin_toen": r.get("isin_toen") or r["isin"], "geld": r.get("geld") or [], "beurs": " · ".join(filter(None, (r["beurs"], r["uitvoeringsplaats"]))) or None, "soort": soort + (" · tegenboeking" if negatief else ""),
                       "deel": [gehad[k], gelijk[k]] if gelijk[k] > 1 else None, "aandeel": aandelen.get(r["isin"], {}).get("naam"),
                       "status": x.status, "reden": x.reden, "kandidaten": x.kandidaten, "wissel": x.wissel, "samen": x.samen, "acties": x.acties, "vraag": x.vraag, "wacht_op": x.wacht_op,
                       "gevolgen": x.gevolgen, "let_op": r.get("let_op"), "voorstel": x.voorstel if x.vraag == "aandeel" else None, "blijft_open": x.bewaar and x.status == "controleren", "voor": x.voor or r["isin"],
                       "afrekening": {k: r["afrekening"][k] for k in ("bedrag", "valuta")} if r.get("afrekening") and not r["overzicht"] == "geld" else None,
                       # Regels met dezelfde omschrijving en hetzelfde aandeel, die de belegger samen kan aanwijzen.
                       "groep": groepen.setdefault((_naamdelen(r["product"]), r["isin"]), len(groepen)) if v.aanwijsbaar(x) else None})
    akkoord = []
    if v.verplaatst:
        akkoord.append({"soort": "verhuizing", "tekst": f"Mijn keuze herzien. {'1 boeking verhuist' if len(v.verplaatst) == 1 else f'{len(v.verplaatst)} boekingen verhuizen'} met de bronverwijzingen naar het andere aandeel."})
    if historie:
        akkoord.append({"soort": "historie", "tekst": f"Ik had op deze rekening geen stukken vóór de eerste boeking in stukken: {opsomming(f'{h['naam']} ({dagtekst(h['vanaf'])})' for h in historie)}."})
    if any(r["blijft_open"] for r in regels):
        akkoord.append({"soort": "gedeeltelijk", "tekst": "Alleen de gecontroleerde regels overnemen. De andere regels blijven open staan."})
    if niet := [x for x in v.regels if x.status == "controleren" and x.r["overzicht"] == "portefeuille"]:
        namen = dict.fromkeys(aandelen.get(x.r["isin"], {}).get("naam") or x.r["product"] or x.r["isin"] or _vindplaats(x.r) for x in niet)
        akkoord.append({"soort": "beginstand", "tekst": f"De stand uit het portefeuilleoverzicht niet overnemen bij {opsomming(namen)}."})
    let_op, soorten = [], {b["overzicht"] for b in exports}
    if soorten == {"geld"}:
        let_op.append("Alleen geldmutaties. Zij bewijzen geen aantallen; voeg daarvoor de export Beleggingen toe.")
    if soorten == {"transacties"}:
        let_op.append("Dividend en inhoudingen kunnen ontbreken. Voeg daarvoor ook het rekeningoverzicht toe.")
    if soorten == {"rekening"}:
        let_op.append("Alleen geldmutaties. Zij wijzigen geen aantallen; voeg daarvoor het transactieoverzicht toe.")
    over_perioden, plan["perioden"], vast = dekking(exports, perioden, vandaag)
    onbekend = [b["naam"] for b in exports if b not in vast]
    # Een beginstand is geen exportperiode. Op haar eigen dag is er niets te dekken. Een eindcontrole dekt geen periode en neemt deze melding dus niet weg.
    if onbekend or not exports and not perioden and not (portefeuille and standdag(portefeuille)["datum"] == peildatum):
        onbekend = f"Dekking onbekend{f' van {opsomming(onbekend)}' if onbekend else ''}. De datums laten niet zien of je de hele periode hebt geëxporteerd."
    # Eén oordeel over de hele controle: eerst wat nog een antwoord of bewijs vraagt, dan wat alleen een waarschuwing is.
    if punten or v.beginfout or any(not a["stand"] or a["punten"] for a in overzicht):
        status = {"soort": "open", "tekst": "Er staat nog iets open."}
    elif any(not c["klopt"] for c in eindcontroles):
        status = {"soort": "let_op", "tekst": "Niet elke eindstand sluit aan."}
    elif los or let_op or over_perioden or any(a["waarschuwingen"] for a in overzicht) or any(p["voorgeschiedenis"] for p in posities):
        status = {"soort": "let_op", "tekst": "Geen open vragen, wel een waarschuwing."}
    else:
        status = {"soort": "klaar", "tekst": "Geen open vragen."}
    voorstel = {"peildatum": peildatum.isoformat(), "status": status, "aandelen": overzicht, "controles": eindcontroles, "punten": punten, "waarschuwingen": los, "regels": regels, "posities": posities,
                "zoeken": {x.r["product"]: v.te_tonen(x) for x in v.regels if v.aanwijsbaar(x) and x.r["product"]}, "mogelijk": [{**k, "naam": aandelen.get(isin, k)["naam"]} for isin, k in sorted(mogelijk.items()) if isin not in genoemd], "beginfouten": v.beginfout, "akkoord": akkoord, "let_op": let_op, "dekking": over_perioden, "dekking_onbekend": onbekend or None,
                "perioden": [{"naam": b["naam"], "overzicht": OVERZICHT[b["overzicht"]], "van": b["van"].isoformat(), "tot": b["tot"].isoformat()} for b in vast],
                "aantallen": {"regels": len(regels), **{s: tellen[s] for s in ("nieuw", "verwerkt", "controleren", "geld")},
                              **{naam: sum(p["gevolg"] == wat for r in regels for p in r["gevolgen"]) for naam, wat in (("boekingen", "nieuw"), ("gekoppeld", "gekoppeld"), ("verhuisd", "verhuist"))}},
                "opslag": _opslaguitleg(plan, bewaard, posities),
                "wijzigt": bool(plan["regels"] or plan["weg"] or plan["boekingen"] or plan["perioden"] or plan["wissels"])}
    return voorstel, plan


def _opslaguitleg(plan, bewaard, posities):
    """Wat Opslag met dit plan op de rekening wijzigt, in zinnen. Leeg als het plan niets wijzigt. `bewaard`: per nummer de bronregel zoals Opslag haar nu heeft."""
    def tel(n, een, meer):
        return f"1 {een}" if n == 1 else f"{n} {meer}"

    uit, nieuw = [], sum(b["id"] < 0 for rij in plan["boekingen"].values() for b in rij)
    if nieuw:
        uit.append(f"{tel(nieuw, 'nieuwe boeking', 'nieuwe boekingen')}.")
    if n := len(plan["verplaatst"]):
        uit.append(f"{tel(n, 'bestaande boeking verhuist', 'bestaande boekingen verhuizen')} naar een ander ISIN.")
    if n := len(plan["wissels"]):
        uit.append(f"{tel(n, 'ISIN-wissel wordt', 'ISIN-wissels worden')} vastgelegd.")
    erbij = [r for r in plan["regels"] if not r["id"]]
    if erbij:
        open_ = sum(r["open"] is not None for r in erbij)
        uit.append(f"{tel(len(erbij), 'nieuwe bronregel wordt', 'nieuwe bronregels worden')} bewaard{f', waarvan {open_} nog open' if open_ else ''}.")
    aangevuld, anders, overig = Counter(), Counter(), Counter()
    for r in plan["regels"]:
        if not r["id"]:
            continue
        o = bewaard[r["id"]]
        was, wordt = o["regel"], r["regel"]
        velden = [k for k in _VELDNAAM if wordt.get(k) and wordt[k] != was.get(k)]
        erin, gewijzigd = (tuple(dict.fromkeys(_VELDNAAM[k] for k in velden if bool(was.get(k)) == stond)) for stond in (False, True))
        oud, nu = ({(k["post"], k["boeking"]) for k in x["koppelingen"] if k["boeking"] is not None} for x in (o, r))
        gevolgen = [wat for wat, geldt in (("verklaard", o["open"] is not None and r["open"] is None), ("open", o["open"] is None and r["open"] is not None), ("gekoppeld", nu - oud), ("los", oud - nu)) if geldt]
        aangevuld.update([erin] if erin else [])
        anders.update([gewijzigd] if gewijzigd else [])
        overig.update(gevolgen or ([] if velden else ["controle"]))
    uit += [f"{tel(n, 'bestaande bronregel wordt', 'bestaande bronregels worden')} aangevuld met {opsomming(namen)}." for namen, n in aangevuld.items()]
    uit += [f"Bij {tel(n, 'bestaande bronregel', 'bestaande bronregels')} wijzigt: {opsomming(namen)}." for namen, n in anders.items()]
    uit += [f"{tel(overig[wat], een, meer)}." for wat, een, meer in (
        ("verklaard", "bronregel staat niet langer open", "bronregels staan niet langer open"), ("open", "verwerkte bronregel komt weer open te staan", "verwerkte bronregels komen weer open te staan"),
        ("gekoppeld", "bestaande bronregel wordt aan een boeking gekoppeld", "bestaande bronregels worden aan een boeking gekoppeld"),
        ("los", "bestaande bronregel wordt van een boeking losgemaakt", "bestaande bronregels worden van een boeking losgemaakt"),
        ("controle", "bestaande bronregel krijgt bijgewerkte controlegegevens", "bestaande bronregels krijgen bijgewerkte controlegegevens")) if overig[wat]]
    if n := len(plan["weg"]):
        uit.append(f"{tel(n, 'eerdere bronregel vervalt', 'eerdere bronregels vervallen')} door de gewijzigde versie.")
    perioden = defaultdict(list)
    for p in plan["perioden"]:
        perioden[p["van"], p["tot"]].append(OVERZICHT[p["overzicht"]])
    uit += [f"De exportperiode {dagtekst(van.isoformat())} tot en met {dagtekst(tot.isoformat())} wordt vastgelegd voor {opsomming(namen)}." for (van, tot), namen in perioden.items()]
    if uit and not plan["boekingen"]:
        gelijk = all(p[waar]["was"] == p[waar]["wordt"] for p in posities for waar in ("rekening", "samen"))
        uit.append("Geen nieuwe boeking. Je boekingen en aantallen blijven gelijk." if gelijk else "Geen nieuwe boeking. Je boekingen blijven gelijk, maar de stand van een aandeel verandert.")
    return uit


def _nieuw(boekingen):
    """Wat er bij een aandeel bij komt: per soort boeking hoeveel het er zijn, met de stukken of per valuta het bedrag samen."""
    uit = {}
    for b in (b for b in boekingen if b["id"] < 0):
        geld = b["soort"] in GELDSOORTEN
        groep = uit.setdefault((b["soort"], b["valuta"] if geld else None), [0, Fraction(0)])
        groep[0] += 1
        groep[1] += _hoeveel(b) or 0
    return [{"soort": soort, "keer": n, "stukken": None if soort in GELDSOORTEN else hoeveelheid(som),
             "bedrag": f"{Decimal(som.numerator) / som.denominator:f}" if soort in GELDSOORTEN else None, "valuta": munt} for (soort, munt), (n, som) in uit.items()]


def _zonder_nieuwe_boeking(v, isin):
    """Wat bij een aandeel verandert aan boekingen die er al waren: waarheen of waarvandaan zij verhuizen, en welke nu aan de bron hangen."""
    paren, gekoppeld = defaultdict(set), set()
    for x in v.regels:
        if x.verhuisd and isin in (x.verhuisd, x.r["isin"]):
            paren[x.verhuisd, x.r["isin"]] |= {id for id, _ in x.vast.values()}
        elif x.r["isin"] == isin:
            gekoppeld |= {x.koppel[p["post"]][0] for p in x.gevolgen if p["gevolg"] == "gekoppeld"}
    uit = []
    for (van, naar), ids in paren.items():
        wat = "1 boeking verhuist" if len(ids) == 1 else f"{len(ids)} boekingen verhuizen" if ids else "Een bronregel zonder boeking verhuist"
        uit.append(f"{wat} {f'naar {v.naam(naar)}' if van == isin else f'hierheen van {v.naam(van)}'}.")
    if gekoppeld:
        uit.append(f"{'1 bestaande boeking wordt' if len(gekoppeld) == 1 else f'{len(gekoppeld)} bestaande boekingen worden'} aan de bron gekoppeld.")
    return uit


def _punten(regels):
    """Wat de belegger bij deze regels nog moet controleren: elke vraag één keer, met een regel waar zij geldt. Wat op een andere regel wacht, volgt daaruit."""
    return _per_tekst((x.kort or "Een bronregel vraagt om je controle.", [x]) for x in regels if x.status == "controleren" and not x.weg and not x.wacht_op)


def _waarschuwingen(regels):
    """Wat de belegger bij deze regels moet weten, ook als zij zijn overgenomen: elke soort één keer, met het aantal regels."""
    return _per_tekst((tekst, [x]) for x in regels if x.status != "geld" and not x.weg for tekst in dict.fromkeys((*(["Bij een bronregel zijn de kosten niet overgenomen, omdat ze niet goed te lezen zijn."] if x.r.get("let_op") else []), *x.waarschuwingen)))


def _gesplitst(regels, vooraf=()):
    """De waarschuwingen bij een aandeel, samen en gesplitst in wat nu speelt (`_Regel.nieuws`) en wat bij ongewijzigde, eerder verwerkte regels hoort."""
    return {"waarschuwingen": [*vooraf, *_waarschuwingen(regels)], "nieuwe_waarschuwingen": [*vooraf, *_waarschuwingen([x for x in regels if x.nieuws])],
            "eerdere_waarschuwingen": _waarschuwingen([x for x in regels if not x.nieuws])}


def _per_tekst(paren):
    """Gelijke meldingen samen, met hun aantal. `paren`: per melding de tekst en de regels in beeld die erbij horen."""
    uit = defaultdict(list)
    for tekst, regels in paren:
        uit[tekst].append(regels)
    return [{"tekst": tekst, "key": (x := _te_openen([x for regels in per for x in regels])) and x.key, "aantal": len(per)} for tekst, per in uit.items()]


def _te_openen(regels):
    """De regel waarvan een melding de details opent: liefst een die nu is aangeboden, anders een eerdere die in beeld is. None zonder regel in beeld."""
    return min(regels, key=lambda x: not x.aangeboden, default=None)


def _aanname(v, regels, isin, vanaf):
    """Of de bron of een boeking al vóór de eerste boeking in stukken een geldbedrag bij dit aandeel noemt. Dan kan de aanname van nul stukken vooraf niet kloppen."""
    eerder = [x for x in regels if not x.weg and x.geld and x.r["isin"] == isin and x.r["datum"] and _dag(x.r["datum"]) < _dag(vanaf)]
    geboekt = any(b["soort"] in GELDSOORTEN and b["rekening"] == v.rekening and b["datum"] and b["datum"] < _dag(vanaf) for b in v.boekingen.get(isin, []))
    return [{"tekst": "Vóór de eerste boeking in stukken staat hier al een geldbedrag bij dit aandeel. Had je toen al stukken, geef dan een beginpositie op.", "key": (x := _te_openen(eerder)) and x.key, "aantal": 1}] if eerder or geboekt else []


def _overzicht(v, bij, genoemd, standen, historie, begin, beginstanden, peildatum):
    """Per aandeel de eindstand op deze rekening volgens het voorstel en wat daarvoor nog ontbreekt, en de open punten en waarschuwingen die bij geen aandeel horen.

    `bij`: per ISIN de bronregels. `standen`: per gevolgd of gekozen aandeel de stand en waarom zij ontbreekt. `historie`: per ISIN de dag van de eerste boeking in stukken als de
    stand op de aanname rust dat er vooraf geen stukken waren. `beginstanden`: wat het portefeuilleoverzicht bij een aandeel voorstelt of bevestigt. Zolang de belegger bij een naam zonder ISIN geen aandeel koos, krijgt die naam een eigen plaats."""
    uit, naamloos = [], defaultdict(list)
    for isin in genoemd:
        regels = bij[isin]
        gezocht = next((k for x in regels if x.te_kiezen for k in v.kandidaten(x)["aandelen"] if k["isin"] == isin), {})
        wat = v.aandelen.get(isin) or {**gezocht, "naam": gezocht.get("naam") or next((x.r["product"] for x in regels if x.r["product"]), isin)}
        stand, reden = standen.get(isin, (None, None))
        punten = _punten(regels)
        # Een eigen open regel heeft haar vraag al bij de punten.
        if reden == OPEN_REGEL and any(x.status == "controleren" and x.onzeker for x in regels):
            reden = None
        vraagt = isin in v.aandelen and (isin in historie or isin in begin or any(x.vraag == "begin" for x in regels) or stand is None and not any(
            b["soort"] == "beginpositie" and b["rekening"] == v.rekening for b in v.boekingen.get(isin, [])))
        uit.append({"isin": isin, "naam": wat["naam"], "notering": {k: wat.get(k) for k in ("code", "beurs", "valuta")} if isin in v.aandelen else None, "stand": stand, "reden": reden,
                    "punten": punten, **_gesplitst(regels, [*(_aanname(v, regels, isin, historie[isin]) if isin in historie else []),
                                                                 *_per_tekst(v.kostenverschillen[isin])]), "aanname": historie.get(isin), "beginstand": beginstanden.get(isin), "begin": vraagt, "regel": None,
                    "later": any(b["datum"] and b["datum"] > peildatum and b["soort"] not in GELDSOORTEN and v.rekening in (b["rekening"], b["naar"]) for b in v.boekingen.get(isin, []))})
    for x in v.regels:
        if x.vraag == "aandeel" and x.r["product"]:
            naamloos[_naamdelen(x.r["product"])].append(x)
    for regels in naamloos.values():
        # Deze regel gaat open en krijgt het aandeel dat de belegger op de kaart kiest.
        x = _te_openen(regels)
        uit.append({"isin": None, "naam": x.r["product"], "notering": None, "stand": None, "reden": next((x.hint for x in regels if x.hint), None), "punten": _punten(regels), **_gesplitst(regels), "aanname": None, "beginstand": None, "begin": False, "regel": x.key, "later": False})
    geplaatst = {x.key for regels in [*bij.values(), *naamloos.values()] for x in regels}
    rest = [x for x in v.regels if x.key not in geplaatst]
    return sorted(uit, key=lambda a: (a["naam"].casefold(), a["isin"] or "")), _punten(rest), _waarschuwingen(rest)


def open_kandidaten(regels):
    """Per rekening de omschrijvingen van open regels zonder aandeel, met de kandidaten en of elke zoekactie volledig was."""
    uit = {}
    for r in regels:
        tekst = r["regel"]["product"]
        deze = uit.setdefault(r["rekening"], {}).setdefault(tekst, {"tekst": tekst, "aandelen": [], "volledig": True})
        deze["aandelen"] += [k for k in r["kandidaten"]["aandelen"] if k not in deze["aandelen"]]
        deze["volledig"] &= r["kandidaten"]["volledig"]
    return {rekening: list(per.values()) for rekening, per in uit.items()}
