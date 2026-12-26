"""De financiële verplichtingen op één balans: wat zeker financieel is en wat het hoogstens kan zijn.

De rekenrelaties van de publicatie moeten sluiten op het balanstotaal. Per post beslist daarna de koppeltabel: financieel,
uitgesloten of geen van beide. Een post die geen van beide is, kan financiering bevatten en verhoogt alleen de bovengrens.
Een uitsplitsing in dezelfde publicatie kan zo'n post nauwer maken. Een eigen begrip volgt zijn verankering, nooit zijn naam
of de posten ernaast.
"""

from decimal import Decimal
from typing import NamedTuple

from ..lezers.xbrl import IFRS, US_GAAP, voorvoegsel
from ..xbrl import bereik

ZEKER, MOGELIJK, UITGESLOTEN, AFTREK = "zeker", "mogelijk", "uitgesloten", "aftrek"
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
        # Deze begrippen kunnen geen lease bevatten die het verslag apart noemt.
        self.nooit_lease = self.zonder_leases | self.leases | frozenset(tabel["overig_financieel"])
        self.handelsschulden, self.derivaten = frozenset(tabel["handelsschulden"]), frozenset(tabel["derivaten"])
        self.verkoopgroep, self.eigen_vermogen = frozenset(tabel["verkoopgroep"]), frozenset(tabel["eigen_vermogen"])
        self.uitgesloten = self.handelsschulden | self.derivaten | self.verkoopgroep | frozenset(tabel["niet_financieel"])

    def soort(self, begrip):
        return UITGESLOTEN if begrip in self.uitgesloten else ZEKER if begrip in self.financieel else None

    def eigen(self, ankers):
        """De bewezen soort van elk eigen begrip in deze publicatie: die van al zijn bredere standaardbegrippen. Een smaller begrip
        bewijst alleen wat er ook in zit, niet wat de hele post is."""
        breder = {}
        for breed, smal in ankers:
            breder.setdefault(smal, set()).add(self.soort(breed))
        return {post: next(iter(soorten)) for post, soorten in breder.items()
                if not self.soort(post) and len(soorten) == 1 and None not in soorten}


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
    saldo: str | None = None  # de post waarin dit deel met een aftrek is gesaldeerd; het bedrag is dat van vóór de aftrek
    saldi: frozenset | None = None  # alleen bij een lease uit de toelichting: de saldi waarin zij kan zitten, None voor een losse post


def balansrollen(tabel, staten, totaal):
    """De rekenrelaties van de staten waarin dit balanstotaal is opgebouwd."""
    return [cal for _, (_, cal) in sorted(staten.items()) if cal.get(tabel[totaal])]


def opgeteld(cal):
    """De rekenrelaties zonder de onderdelen die worden afgetrokken: wat afgaat, zit niet in de som."""
    return {post: {kind: gewicht for kind, gewicht in delen.items() if gewicht > 0} for post, delen in cal.items()}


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


def opbouw(begrippen, feiten, staten, ankers, per_onderdeel, kort, weerlegd):
    """(delen, posten) van alle verplichtingen, of met `kort` van de kortlopende; Open als hun rekenrelaties niet sluiten.
    `posten`: de begrippen die op de balans meetellen. Een uitsplitsing van een post in `weerlegd` telt niet."""
    tabel, reden = begrippen.tabel, GEEN_RELATIES
    for cal in balansrollen(tabel, staten, "passiva"):
        posten = bereik(cal, [tabel["passiva"]])
        wortel = next((t for t in tabel["kortlopend"] if t in posten and feiten.get(t)), None) if kort else tabel["passiva"]
        if wortel is None:
            reden = "De balans splitst niet wat binnen een jaar vervalt."
            continue
        try:
            waarden, onderdelen = _sluit(cal, wortel, begrippen.eigen_vermogen, feiten, per_onderdeel)
            balans = _Balans(begrippen, feiten, staten, begrippen.eigen(ankers), cal, waarden, onderdelen, weerlegd)
            return balans.verdeel(wortel, kort), bereik(opgeteld(cal), [wortel])
        except Open as fout:
            reden = str(fout)
    raise Open(reden)


class _Balans:
    def __init__(self, begrippen, feiten, staten, eigen, cal, waarden, onderdelen, weerlegd):
        self.weerlegd, self.eigen = weerlegd, eigen
        self.b, self.feiten, self.cal, self.waarden, self.onderdelen = begrippen, feiten, cal, waarden, onderdelen
        self.andere = [c for _, (_, c) in sorted(staten.items()) if c is not cal]

    def _soort(self, post):
        """De soort volgens de koppeltabel, of die van een eigen begrip als zijn eigen rekenrelaties haar niet tegenspreken.
        Elk standaardbegrip van een andere of onbekende soort in die relaties spreekt haar tegen: dan beslist de uitsplitsing."""
        if (soort := self.b.soort(post)) or post not in self.eigen:
            return soort
        soort = self.eigen[post]
        for cal in (self.cal, *self.andere):
            for t in bereik(cal, [post]) - {post}:
                ander = self.b.soort(t) or self.eigen.get(t)
                if ander != soort and (ander or voorvoegsel(t) in (IFRS, US_GAAP)) and self.feiten.get(t, (None,))[0]:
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
        gesaldeerd = any(g != 1 and self.waarden.get(kind) for kind, g in self.cal.get(post, {}).items())
        if gesaldeerd and soort is None and any(self.waarden.get(t) for t in bereik(self.cal, [post]) & self.b.eigen_vermogen):
            raise Open("De balans trekt posten van elkaar af. De grenzen zijn dan niet te bepalen.")
        if soort is None and post in self.cal and not gesaldeerd:
            return [deel for kind in self.cal[post] for deel in self.verdeel(kind, kort)]
        if bedrag < 0 and soort != UITGESLOTEN:
            raise Open("De balans meldt een negatieve verplichting. De grenzen zijn dan niet te bepalen.")
        if not bedrag:
            return []
        if gesaldeerd and soort is None:
            return [d._replace(saldo=post) for d in self._saldo(post, 1, kort)]
        return self._los(post, bedrag, soort, kort)

    def _los(self, post, bedrag, soort, kort):
        """Een balanspost zonder verdere opbouw op de balans."""
        if soort:
            return [Deel(post, bedrag, soort, kort, post, self._bronnen(post))]
        return self._uitsplitsing(post, bedrag, kort, post, frozenset((post,)))

    def _saldo(self, post, teken, kort):
        """Alle onderdelen van een saldo vóór de aftrek. Ook een saldo binnen dit saldo valt uiteen: anders blijft een deel van de
        aftrek verborgen."""
        for kind, gewicht in self.cal[post].items():
            factor, soort = teken * gewicht, self._soort(kind)
            waarde, kind_kort = self.waarden.get(kind) or Decimal(0), kort or kind in self.b.kortlopend
            bedrag = waarde if factor == 1 else -waarde if factor == -1 else factor * waarde
            if soort is None and kind in self.cal:
                yield from self._saldo(kind, factor, kind_kort)
            elif bedrag < 0:
                yield Deel(kind, -bedrag, AFTREK, kind_kort, kind, self._bronnen(kind, factor))
            elif bedrag and factor == 1:
                yield from self._los(kind, bedrag, soort, kind_kort)
            elif bedrag:
                yield Deel(kind, bedrag, MOGELIJK, kind_kort, kind, self._bronnen(kind, factor))

    def _uitsplitsing(self, post, bedrag, kort, balanspost, pad):
        """De nauwste uitsplitsing van deze post die de publicatie met rekenrelaties bewijst, anders de hele post."""
        beste = [Deel(post, bedrag, MOGELIJK, kort, balanspost, self._bronnen(post))]
        for cal in self.andere if balanspost not in self.weerlegd else ():
            kinderen = cal.get(post)
            if not kinderen or not set(kinderen.values()) <= {1, -1} or kinderen.keys() & (self.waarden.keys() | pad):
                continue
            gemeld = {t: self.feiten[t] for t in kinderen if t in self.feiten}
            if not gemeld or any(w is None or w < 0 for w, _ in gemeld.values()):
                continue
            af = {t for t, gewicht in kinderen.items() if gewicht < 0}
            rest = bedrag - sum(-w if t in af else w for t, (w, _) in gemeld.items())
            marge = self.feiten.get(post, (None, Decimal(0)))[1] + sum(m for _, m in gemeld.values())
            # Met een aftrek kan een rest een niet gemelde aftrek verbergen, net als een saldo binnen de aftrek zelf.
            if rest < -marge or af and (rest > marge or any(g < 0 for c in self.andere for t in bereik(c, af) for g in c.get(t, {}).values())):
                continue
            min_gemeld = tuple((t, None, w, -1) for t, (w, _) in gemeld.items() if w)
            delen = [Deel(post, rest, MOGELIJK, kort, balanspost, self._bronnen(post) + min_gemeld, rest=True)] if rest > marge else []
            for kind, (waarde, _) in gemeld.items():
                if kind in af:
                    delen += [Deel(kind, waarde, AFTREK, kort, balanspost, self._bronnen(kind, -1))] if waarde else []
                elif soort := self._soort(kind):
                    delen.append(Deel(kind, waarde, soort, kort, balanspost, self._bronnen(kind)))
                elif waarde:
                    delen += self._uitsplitsing(kind, waarde, kort, balanspost, pad | {kind})
            if af:
                delen = [d._replace(saldo=post) for d in delen]
            beste = min((beste, delen), key=_ruimte)
        return beste


def _grenzen(delen):
    """De onder- en bovengrens. Welk onderdeel een aftrek verkleint, zegt het verslag niet: in de ondergrens gaat zij geheel van de
    zekere financiering in hetzelfde saldo af, in de bovengrens eerst van wat geen financiering is. Wat dan van de aftrek overblijft,
    kan nog een lease verkleinen die in dat saldo kan zitten."""
    laag, hoog, over = Decimal(0), Decimal(0), {}
    leases = [d for d in delen if d.saldi is not None]
    for saldo in {d.saldo for d in delen if d.saldi is None}:
        zeker, mogelijk, uitgesloten, aftrek = (
            sum((d.bedrag for d in delen if d.saldi is None and d.saldo == saldo and d.soort == soort), Decimal(0))
            for soort in (ZEKER, MOGELIJK, UITGESLOTEN, AFTREK))
        laag += max(Decimal(0), zeker - aftrek)
        hoog += zeker + mogelijk + (min(Decimal(0), uitgesloten - aftrek) if saldo else 0)
        over[saldo] = max(Decimal(0), aftrek - zeker)
    for saldi in {d.saldi for d in leases}:
        laag += max(Decimal(0), sum(d.bedrag for d in leases if d.saldi == saldi) - sum(over[s] for s in saldi))
    return laag, hoog + sum(d.bedrag for d in leases if not d.in_mogelijk)


def _ruimte(delen):
    """Hoe ver de grenzen uiteen liggen. Bij gelijke afstand gaat een uitsplitsing met een aftrek voor: die kan ook een lease verkleinen."""
    laag, hoog = _grenzen(delen)
    return hoog - laag, not any(d.soort == AFTREK for d in delen)


def met_leases(begrippen, feiten, staten, delen, posten, plaatsen, alleen_kort):
    """De delen met de leases die alleen de toelichting noemt, of elke lease een bewezen plaats heeft, en welke posten een
    uitsplitsing hebben die deze leases tegenspreken.

    De plaats volgt uit de verwijzing van het verslag naar de balanspost, of uit de definities: sluiten alle zekere posten
    leases uit, dan zit de lease in een post die er nog mee kan rekenen. Een lease in zo'n post verhoogt alleen de ondergrens.
    Past zij niet naast de afzonderlijk gemelde delen van die post, dan bewijst die uitsplitsing niet wat er wel en niet in zit.
    """
    geteld = {d.begrip for d in delen if d.soort != AFTREK} | posten
    in_zeker = {kind for d in delen if d.soort == ZEKER for _, (_, cal) in staten.items() for kind in opgeteld(cal).get(d.begrip, {})}
    kortlopend, groepen, volledig, weerlegd = frozenset(begrippen.tabel.get("kortlopende_leases", ())), {}, True, set()
    for lijst, lease in begrippen.tabel.get("leaseplaatsen", {}).items():
        bedrag = feiten.get(lease, (None, None))[0]
        if bedrag and bedrag > 0 and lease not in geteld | in_zeker and (lease in kortlopend or not alleen_kort):
            groepen.setdefault((lease in kortlopend, frozenset(plaatsen.get(lijst, ()))), []).append((lease, bedrag))
    # Eerst de leases met een verwijzing: zij nemen ruimte in hun eigen post.
    for (kort, verwezen), leases in sorted(groepen.items(), key=lambda g: (not g[0][1], g[0][0])):
        def passend():
            return [d for d in delen if d.soort != AFTREK and (verwezen & {d.post, d.begrip, d.saldo} if verwezen else d.kort == kort)]

        def ruimte():
            return sum(-d.bedrag if d.in_mogelijk else d.bedrag for d in passend() if d.soort == MOGELIJK or d.in_mogelijk)

        def saldi(soort):
            return frozenset(d.saldo for d in passend() if d.soort == soort)

        if any(d.soort == ZEKER and (d.begrip in verwezen or d.begrip not in begrippen.nooit_lease) for d in passend()):
            continue  # de lease zit volgens de verwijzing in een post die geheel zeker is, of kan al in een zekere post zitten
        totaal, balansposten = sum(b for _, b in leases), {d.post for d in passend()}
        if verwezen and balansposten and all(d.soort == UITGESLOTEN for d in passend()):
            plaats = passend()[0]
            delen = delen + [Deel(t, b, ZEKER, plaats.kort, plaats.post, ((t, None, b, 1),), saldi=saldi(UITGESLOTEN)) for t, b in leases]
            continue
        if balansposten and ruimte() >= totaal:
            grootste = max((d for d in passend() if d.soort == MOGELIJK), key=lambda d: d.bedrag)
            delen = delen + [Deel(t, b, ZEKER, grootste.kort, grootste.post, ((t, None, b, 1),), in_mogelijk=True, saldi=saldi(MOGELIJK))
                             for t, b in leases]
        else:
            volledig = False
            weerlegd |= {d.post for d in passend() if d.begrip != d.post}
    return delen, volledig, weerlegd


def band(begrippen, delen, leasebewijs, volledig):
    """De onder- en bovengrens uit deze delen. Zonder zekere post is er geen ondergrens: ontbrekend is geen nul."""
    zeker = [d for d in delen if d.soort == ZEKER]
    mogelijk = [d for d in delen if d.soort == MOGELIJK]
    laag, hoog = _grenzen(delen)
    uit = {"laag": str(laag) if laag or not hoog else None, "hoog": str(hoog)}
    if not volledig:
        uit["hoog"], uit["uitleg"] = None, "Een lease uit de toelichting past in geen enkele balanspost. Alleen het zekere deel telt."
        return uit
    leningen = [d for d in zeker if d.begrip not in begrippen.leases]
    if leasebewijs and zeker and not mogelijk and len(leningen) == len(zeker):
        # Alle andere posten sluiten leases uit. Zij zitten dus in de leningen, tenzij ook die ze uitsluiten.
        if all(d.begrip in begrippen.nooit_lease for d in leningen):
            uit["hoog"] = None
            uit["uitleg"] = "Het verslag noemt leases, maar geen balanspost kan ze bevatten. Alleen het zekere deel telt."
        else:
            uit["leases_in_leningen"] = True
    return uit
