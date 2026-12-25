"""De financiële verplichtingen op één balans: wat zeker financieel is en wat het hoogstens kan zijn.

De rekenrelaties van de publicatie moeten sluiten op het balanstotaal. Per post beslist daarna de koppeltabel: financieel,
uitgesloten of geen van beide. Een post die geen van beide is, kan financiering bevatten en verhoogt alleen de bovengrens.
Een uitsplitsing in dezelfde publicatie kan zo'n post nauwer maken. Een eigen begrip volgt zijn verankering, nooit zijn naam
of de posten ernaast.
"""

from decimal import Decimal
from typing import NamedTuple

from ..xbrl import bereik

ZEKER, MOGELIJK, UITGESLOTEN = "zeker", "mogelijk", "uitgesloten"
GEEN_RELATIES = "De balans in het verslag heeft geen bruikbare rekenrelaties."


class Open(ValueError):
    """De balans bewijst geen grens; de melding noemt de reden."""


class Begrippen:
    """De begrippen van één grondslag uit de koppeltabel, per rol op de balans."""

    def __init__(self, tabel):
        self.tabel = tabel
        self.kortlopend = frozenset(tabel["kortlopend"])
        self.leases = frozenset(tabel["leases"])
        self.zonder_leases = frozenset(tabel.get("leningen_zonder_leases", ()))
        self.financieel = frozenset(tabel["leningen"]) | self.zonder_leases | self.leases | frozenset(tabel["overig_financieel"])
        self.handelsschulden, self.derivaten = frozenset(tabel["handelsschulden"]), frozenset(tabel["derivaten"])
        self.verkoopgroep, self.eigen_vermogen = frozenset(tabel["verkoopgroep"]), frozenset(tabel["eigen_vermogen"])
        self.uitgesloten = self.handelsschulden | self.derivaten | self.verkoopgroep | frozenset(tabel["niet_financieel"])

    def soort(self, begrip):
        return UITGESLOTEN if begrip in self.uitgesloten else ZEKER if begrip in self.financieel else None

    def verankerd(self, breder, smaller):
        """(soort, geraakte soorten) van een eigen begrip. Alleen als alle bredere of alle samengevoegde begrippen van één soort
        zijn en geen enkel anker van de andere soort is, staat de soort vast."""
        geraakt = {self.soort(t) for t in breder | smaller} - {None}
        vast = [self.soort(next(iter(a))) for a in (breder, smaller) if a and len({self.soort(t) for t in a}) == 1]
        return (next((s for s in vast if s), None) if len(geraakt) == 1 else None), geraakt


class Bewijs(NamedTuple):
    """De soort van een eigen begrip. `verslag`: het andere verslag dat het verankert, aan `begrippen`."""
    soort: str
    verslag: object = None
    begrippen: tuple = ()


def eigen_begrippen(begrippen, verslagen):
    """Per referentie de bewezen soort van elk eigen begrip. `verslagen` van nieuw naar oud.

    Zegt de verankering in een verslag niets over de soort, dan telt die uit een ander verslag van de onderneming. Dat mag alleen
    als het begrip daar hetzelfde betekent: beide verslagreeksen melden op een gedeelde datum hetzelfde bedrag, nergens een ander
    bedrag, en geen enkel verslag verankert het aan de andere soort.
    """
    ankers = {}  # begrip -> referentie -> (bredere, smallere begrippen)
    for v in verslagen:
        for breed, smal in v.ankers:
            ankers.setdefault(smal, {}).setdefault(v.pub.referentie, (set(), set()))[0].add(breed)
            ankers.setdefault(breed, {}).setdefault(v.pub.referentie, (set(), set()))[1].add(smal)
    uit = {v.pub.referentie: {} for v in verslagen}
    for post, per_verslag in ankers.items():
        if begrippen.soort(post):
            continue
        soorten = {ref: begrippen.verankerd(*a) for ref, a in per_verslag.items()}
        for ref, (soort, _) in soorten.items():
            if soort:
                uit[ref][post] = Bewijs(soort)
        geraakt = set().union(*(g for _, g in soorten.values()))
        bron = next((v for v in verslagen if soorten.get(v.pub.referentie, (None,))[0]), None)
        if len(geraakt) != 1 or bron is None or not _zelfde_begrip(post, bron, verslagen):
            continue
        anker = tuple(sorted(t for a in per_verslag[bron.pub.referentie] for t in a))
        for v in verslagen:
            uit[v.pub.referentie].setdefault(post, Bewijs(*geraakt, bron, anker))
    return uit


def _zelfde_begrip(post, bron, verslagen):
    """Of `bron` en een ander verslag voor een gedeelde periode hetzelfde bedrag melden, en geen twee verslagen een ander."""
    gemeld = {}
    for v in verslagen:
        for periode, feiten in v.perioden.items():
            if (bedrag := feiten.get(post, (None,))[0]) is not None:
                gemeld.setdefault(periode, {})[v.pub.referentie] = bedrag
    return (all(len(set(b.values())) == 1 for b in gemeld.values())
            and any(bron.pub.referentie in b and len(b) > 1 for b in gemeld.values()))


class Deel(NamedTuple):
    """Een post die op één plaats in de balans meetelt."""
    begrip: str
    bedrag: Decimal
    soort: str
    kort: bool
    post: str                 # de balanspost waar dit deel in zit; bij een eigen balanspost het begrip zelf
    bronnen: tuple            # (begrip, bedrijfsonderdeel of None, gemeld bedrag, gewicht): waaruit het bedrag volgt
    rest: bool = False        # wat overblijft van de post na aftrek van de afzonderlijk gemelde delen
    in_mogelijk: bool = False # zit in een post die al bij de bovengrens telt
    bewijs: Bewijs | None = None # waarom een eigen begrip deze soort heeft


def balansrollen(tabel, staten, totaal):
    """De rekenrelaties van de staten waarin dit balanstotaal is opgebouwd."""
    return [cal for _, (_, cal) in sorted(staten.items()) if cal.get(tabel[totaal])]


def _sluit(cal, wortel, vermogen, feiten, per_onderdeel):
    """Het bedrag van elke post onder het balanstotaal. Een ontbrekende post is alleen leeg als haar totaal zonder haar sluit."""
    waarden, onderdelen, leeg = {}, {}, []

    def vul(post):
        if post in waarden:
            raise Open("De rekenrelaties van de balans tellen een post dubbel.")
        waarden[post] = None
        eigen, kinderen, som, marge = feiten.get(post), cal.get(post, {}), Decimal(0), Decimal(0)
        if eigen and eigen[0] is None:
            eigen = None  # leeg of tegenstrijdig gemeld: alleen een sluitend totaal bewijst dat de post niets toevoegt
        if eigen and post in vermogen:
            kinderen = {}  # de opbouw van het eigen vermogen zegt niets over de verplichtingen
        for kind, gewicht in kinderen.items():
            waarde, ruimte = vul(kind)
            som, marge = som + gewicht * waarde, marge + abs(gewicht) * ruimte
        if eigen is None and kinderen:
            eigen = som, marge
        elif eigen is None:
            if delen := per_onderdeel(post):
                onderdelen[post] = tuple(sorted(delen.items()))
                eigen = sum(delen.values()), Decimal(0)
            else:
                leeg.append(post)
                return Decimal(0), Decimal(0)
        elif kinderen and abs(eigen[0] - som) > eigen[1] + marge:
            raise Open("De rekenrelaties van de balans sluiten niet op de gemelde bedragen.")
        waarden[post] = eigen[0]
        return eigen

    if feiten.get(wortel, (None,))[0] is None:
        raise Open("Het verslag meldt geen balanstotaal op deze datum.")
    vul(wortel)
    return waarden, onderdelen


def opbouw(begrippen, feiten, staten, eigen, per_onderdeel, kort, weerlegd):
    """(delen, waarden) van alle verplichtingen, of met `kort` van de kortlopende; Open als hun rekenrelaties niet sluiten.
    `eigen`: de bewezen soort van eigen begrippen (`eigen_begrippen`). Een uitsplitsing van een post in `weerlegd` telt niet."""
    tabel, reden = begrippen.tabel, GEEN_RELATIES
    for cal in balansrollen(tabel, staten, "passiva"):
        posten = bereik(cal, [tabel["passiva"]])
        wortel = next((t for t in tabel["kortlopend"] if t in posten and feiten.get(t)), None) if kort else tabel["passiva"]
        if wortel is None:
            reden = "De balans splitst niet wat binnen een jaar vervalt."
            continue
        try:
            waarden, onderdelen = _sluit(cal, wortel, begrippen.eigen_vermogen, feiten, per_onderdeel)
            balans = _Balans(begrippen, feiten, staten, eigen, cal, waarden, onderdelen, weerlegd)
            return balans.verdeel(wortel, kort), waarden
        except Open as fout:
            reden = str(fout)
    raise Open(reden)


class _Balans:
    def __init__(self, begrippen, feiten, staten, eigen, cal, waarden, onderdelen, weerlegd):
        self.weerlegd, self.eigen = weerlegd, eigen
        self.b, self.feiten, self.cal, self.waarden, self.onderdelen = begrippen, feiten, cal, waarden, onderdelen
        self.andere = [c for _, (_, c) in sorted(staten.items()) if c is not cal]

    def _soort(self, post):
        """De soort volgens de koppeltabel, of die van een eigen begrip als zijn eigen rekenrelaties haar niet tegenspreken."""
        if (soort := self.b.soort(post)) or post not in self.eigen:
            return soort
        soort = self.eigen[post].soort
        for cal in (self.cal, *self.andere):
            for t in bereik(cal, [post]) - {post}:
                ander = self.b.soort(t) or (self.eigen[t].soort if t in self.eigen else None)
                if ander not in (None, soort) and self.feiten.get(t, (None,))[0]:
                    return None
        return soort

    def _bronnen(self, post, gewicht=1):
        """De gemelde feiten achter een post: haar eigen bedrag, dat per bedrijfsonderdeel of dat van haar delen."""
        if post in self.onderdelen:
            return tuple((post, lid, w, gewicht) for lid, w in self.onderdelen[post])
        if self.feiten.get(post, (None,))[0] is not None:
            return ((post, None, self.feiten[post][0], gewicht),)
        return tuple(b for kind, g in self.cal.get(post, {}).items() for b in self._bronnen(kind, gewicht * g))

    def verdeel(self, post, kort):
        bedrag = self.waarden.get(post)
        if bedrag is None or post in self.b.eigen_vermogen:
            return []
        kort = kort or post in self.b.kortlopend
        soort = self._soort(post)
        if soort is None and post in self.cal:
            return [deel for kind in self.cal[post] for deel in self.verdeel(kind, kort)]
        if bedrag < 0 and soort != UITGESLOTEN:
            raise Open("De balans meldt een negatieve verplichting. De grenzen zijn dan niet te bepalen.")
        if not bedrag:
            return []
        if soort:
            return [Deel(post, bedrag, soort, kort, post, self._bronnen(post), bewijs=self.eigen.get(post))]
        return self._uitsplitsing(post, bedrag, kort, post, frozenset((post,)))

    def _uitsplitsing(self, post, bedrag, kort, balanspost, pad):
        """De nauwste uitsplitsing van deze post die de publicatie met rekenrelaties bewijst, anders de hele post."""
        beste = [Deel(post, bedrag, MOGELIJK, kort, balanspost, self._bronnen(post))]
        for cal in self.andere if balanspost not in self.weerlegd else ():
            kinderen = cal.get(post)
            if not kinderen or set(kinderen.values()) != {1} or kinderen.keys() & (self.waarden.keys() | pad):
                continue
            gemeld = {t: self.feiten[t] for t in kinderen if t in self.feiten}
            if not gemeld or any(w is None or w < 0 for w, _ in gemeld.values()):
                continue
            rest = bedrag - sum(w for w, _ in gemeld.values())
            marge = self.feiten.get(post, (None, Decimal(0)))[1] + sum(m for _, m in gemeld.values())
            if rest < -marge:
                continue
            af = tuple((t, None, w, -1) for t, (w, _) in gemeld.items() if w)
            delen = [Deel(post, rest, MOGELIJK, kort, balanspost, self._bronnen(post) + af, rest=True)] if rest > marge else []
            for kind, (waarde, _) in gemeld.items():
                if soort := self._soort(kind):
                    delen.append(Deel(kind, waarde, soort, kort, balanspost, self._bronnen(kind), bewijs=self.eigen.get(kind)))
                elif waarde:
                    delen += self._uitsplitsing(kind, waarde, kort, balanspost, pad | {kind})
            beste = min((beste, delen), key=lambda d: sum(x.bedrag for x in d if x.soort == MOGELIJK))
        return beste


def met_leases(begrippen, feiten, staten, delen, waarden, plaatsen, alleen_kort):
    """De delen met de leases die alleen de toelichting noemt, of elke lease een bewezen plaats heeft, en welke posten een
    uitsplitsing hebben die deze leases tegenspreken.

    De plaats volgt uit de verwijzing van het verslag naar de balanspost, of uit de definities: sluiten alle zekere posten
    leases uit, dan zit de lease in een post die er nog mee kan rekenen. Een lease in zo'n post verhoogt alleen de ondergrens.
    Past zij niet naast de afzonderlijk gemelde delen van die post, dan bewijst die uitsplitsing niet wat er wel en niet in zit.
    """
    geteld = {d.begrip for d in delen} | waarden.keys()
    in_zeker = {kind for d in delen if d.soort == ZEKER for _, (_, cal) in staten.items() for kind in cal.get(d.begrip, {})}
    kortlopend, groepen, volledig, weerlegd = frozenset(begrippen.tabel.get("kortlopende_leases", ())), {}, True, set()
    for lijst, lease in begrippen.tabel.get("leaseplaatsen", {}).items():
        bedrag = feiten.get(lease, (None, None))[0]
        if bedrag and bedrag > 0 and lease not in geteld | in_zeker and (lease in kortlopend or not alleen_kort):
            groepen.setdefault((lease in kortlopend, frozenset(plaatsen.get(lijst, ()))), []).append((lease, bedrag))
    # Eerst de leases met een verwijzing: zij nemen ruimte in hun eigen post.
    for (kort, verwezen), leases in sorted(groepen.items(), key=lambda g: (not g[0][1], g[0][0])):
        def passend():
            return [d for d in delen if (verwezen & {d.post, d.begrip} if verwezen else d.kort == kort)]

        def ruimte():
            return sum(-d.bedrag if d.in_mogelijk else d.bedrag for d in passend() if d.soort == MOGELIJK or d.in_mogelijk)

        if any(d.soort == ZEKER and (verwezen or d.begrip not in begrippen.zonder_leases | begrippen.leases) for d in passend()):
            continue  # de lease zit volgens de verwijzing al in een zekere schuldpost, of kan er al in zitten
        totaal, posten = sum(b for _, b in leases), {d.post for d in passend()}
        if verwezen and posten and all(d.soort == UITGESLOTEN for d in passend()):
            delen = delen + [Deel(t, b, ZEKER, passend()[0].kort, passend()[0].post, ((t, None, b, 1),)) for t, b in leases]
            continue
        if posten and ruimte() >= totaal:
            grootste = max((d for d in passend() if d.soort == MOGELIJK), key=lambda d: d.bedrag)
            delen = delen + [Deel(t, b, ZEKER, grootste.kort, grootste.post, ((t, None, b, 1),), in_mogelijk=True) for t, b in leases]
        else:
            volledig = False
            weerlegd |= {d.post for d in passend() if d.begrip != d.post}
    return delen, volledig, weerlegd


def band(begrippen, delen, leasebewijs, volledig):
    """De onder- en bovengrens uit deze delen. Zonder zekere post is er geen ondergrens: ontbrekend is geen nul."""
    zeker = [d for d in delen if d.soort == ZEKER]
    mogelijk = [d for d in delen if d.soort == MOGELIJK]
    laag = sum((d.bedrag for d in zeker), Decimal(0))
    hoog = laag + sum(d.bedrag for d in mogelijk) - sum(d.bedrag for d in zeker if d.in_mogelijk)
    uit = {"laag": str(laag) if laag or not hoog else None, "hoog": str(hoog)}
    if not volledig:
        uit["hoog"], uit["uitleg"] = None, "Een lease uit de toelichting past in geen enkele balanspost. Alleen het zekere deel telt."
        return uit
    leningen = [d for d in zeker if d.begrip not in begrippen.leases]
    if leasebewijs and zeker and not mogelijk and len(leningen) == len(zeker):
        # Alle andere posten sluiten leases uit. Zij zitten dus in de leningen, tenzij ook die ze uitsluiten.
        if all(d.begrip in begrippen.zonder_leases for d in leningen):
            uit["hoog"] = None
            uit["uitleg"] = "Het verslag noemt leases, maar geen balanspost kan ze bevatten. Alleen het zekere deel telt."
        else:
            uit["leases_in_leningen"] = True
    return uit
