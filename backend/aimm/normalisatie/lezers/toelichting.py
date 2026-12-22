"""Tabellen in een XBRL-tekstblok: per regel het groepsbedrag per boekjaar, in de eenheid van de tabel.
Daarnaast de ene zin die de leasebetaling met haar inhoud en haar plaats in de kasstroomstaat noemt.

Een tekstblok zegt zelf niet waar een bedrag bij hoort. Twee poorten beslissen of een bedrag telt. Merken: elk
voetnootmerk wordt eerst uit de cellen gehaald en telt alleen als het zeker bij één bedrag en één jaar hoort.
Koppen: na jaar, datum, valuta en schaal blijft niets over of precies een formulering uit `Taal.formuleringen`.
Wat een poort niet doorlaat, houdt zijn gelezen bedrag met de reden. Wat een regel betekent, volgt uit haar
tekst, haar kop en haar voetnoot. Welke regel telt, beslist de modelcode.
"""

import re
from decimal import Decimal
from html.parser import HTMLParser
from typing import NamedTuple

_JAAR = re.compile(r"(?<!\d)(?:19|20)\d\d(?!\d)")
_JANUARI = re.compile(r"\b(?:jan(?:uary)?|janvier)\b", re.I)
_NIHIL = {"-", "\u2013", "\u2014"}
_MERK = re.compile(r"\s*\[(\w{1,2})\]")
# In een cel staat een merk ook als (1) achter de tekst of als teken.
_CELMERK = re.compile(r"\s*(?:\[([^\[\]]{1,6})\]|(?<=\S)\((\d{1,2}|[a-z]|[ivx]{2,4})\)$|(?<=\S )\((\d{1,2}|[a-z]|[ivx]{2,4})\)$"
                      r"|([*\u2020\u2021\u00a7\u00b9\u00b2\u00b3\u2070-\u2079]+))", re.I)
_VALUTATEKEN = {"\u20ac": "EUR", "\u00a3": "GBP", "$": "USD", "US$": "USD"}
_VALUTA = re.compile(r"[A-Z]*\$|[\u20ac\u00a3]|\b(?:EUR|USD|GBP|CHF|SEK|DKK|NOK|PLN)\b|\b(?i:euros?)\b")
_VERWIJZING = re.compile(r"\(\s*see notes?[^)]*\)", re.I)
_BEDRAG = r"((?:US)?\$|\u20ac|\u00a3|[A-Z]{3})\s?([\d,.]*\d)\s(thousand|million|billion)"
_GELD = rf"\(\s*{_BEDRAG}\s*\)"
_CORRECTIE = re.compile(r"includes impairment (?:losses|charges) " + _GELD
                        + r"(?: and (?:impairment )?reversals " + _GELD + r")?", re.I)


_GELD_OF_VERWIJZING = r"\(\s*((?:US)?\$|\u20ac|\u00a3|[A-Z]{3})\s?([\d,.]*\d)\s(thousand|million|billion)\s*(?:, (?i:see notes?) \d+)?\)"
_BESTAAT_UIT = re.compile(r"(?:impairment|reversal)[a-z ]* (?:fully )?comprises? ", re.I)


class Taal(NamedTuple):
    """Hoe een publicatie in deze taal getallen schrijft en de posten noemt."""
    bedrag: re.Pattern
    duizend: str
    decimaal: str
    schaal: dict
    totaal: frozenset   # kolomnamen voor de hele groep
    woorden: dict       # wat de woorden van een regel of kop noemen
    leaselast: re.Pattern  # de hele jaarlast op gebruiksrechten in één regel
    jaarlast: re.Pattern   # de jaarlast in een mutatiestaat, zonder andere betekenis
    apart: re.Pattern      # een post die zeker geen deel van de afschrijvingen is
    datum: re.Pattern      # een jaar of datum in een kop, met zijn voorzetsel
    formuleringen: re.Pattern  # volledige koppen die in elke publicatie geen deel van de groep aanwijzen
    # Alleen in de talen waarvoor een publicatie de formulering heeft laten zien.
    rentelast: re.Pattern | None = None      # de rentelast op alle leases in één regel
    kasuitstroom: re.Pattern | None = None   # de totale kasstroom van leases in één regel
    lease: re.Pattern | None = None          # het woord dat een inleiding over leases laat gaan
    leasebetaling: re.Pattern | None = None  # de hele zin met inhoud, bedragen en plaats in de kasstroomstaat
    betaalde_rente: re.Pattern | None = None  # rente als kasstroom; ruim, want een treffer houdt een schatting tegen


def _woorden(**patronen):
    return {soort: re.compile(patroon, re.I) for soort, patroon in patronen.items()}


_LAST = (r"(?:depreciation|amorti[sz]ation|depletion)(?:(?:,| and|, and)? (?:depreciation|amorti[sz]ation|depletion))*"
         r"(?: charges?| expenses?)?")
_LAST_FR = r"(?:dotations? aux )?amortissements?"
# Volledig gelezen: de betaling omvat aflossing en rente, en staat onder financiering of in de regels voor
# aflossing en betaalde rente. Elke andere inhoud of plaats geeft geen treffer.
_KASSTAAT = r"(?:the )?(?:Consolidated )?(?:Statement of Cash Flows|cash flow statement)"
_JAARBEDRAG = (r"(?:19|20)\d\d ?: ?(?:(?:US)?\$|\u20ac|\u00a3|[A-Z]{3})\s?[\d,.]*\d\s"
               r"(?:thousand|million|billion)")
_LEASEBETALING = (
    r"(?:^|(?<=[.!?] ))(?P<onderwerp>(?:The t|T)otal cash outflows? (?:for|in respect of|relating to|related to) "
    r"(?:leases|lease liabilities)),? (?:representing|comprising) "
    r"(?:the )?repayments? of (?:the )?principal and (?:the )?payments? of (?:the )?interest,? "
    r"in (?P<jaar>(?:19|20)\d\d) was " + _BEDRAG + rf"(?: \( ?(?P<eerder>{_JAARBEDRAG}(?:[;,] {_JAARBEDRAG})*) ?\))?"
    r",? (?:recogni[sz]ed|presented|included|reported) (?:in|within|under) "
    rf"(?:{_KASSTAAT},? (?:within|in|under) (?:the )?(?:[Cc]ash flows from )?financing activities"
    rf"|[Rr]epayments?(?: of (?:debt|borrowings))? and [Ii]nterest paid in {_KASSTAAT})\.(?= |$)")
_LEASE = re.compile(r"\bleas(?:es?|ing)\b", re.I)
_BETAALD = r"(?:paid|payments?|cash (?:out)?flows?)"
_RENTE = r"\binterest\b(?! (?:expenses?|costs?|charges?|income|rates?)\b)"
# Er mag iets tussen staan, ook het bedrag zelf: "interest of $150 million was paid".
_TUSSEN = r"(?:[ :,]+[$\u20ac\u00a3]?[\w-][\w.,-]*){0,8}?[ :,]+"
_BETAALDE_RENTE = rf"{_RENTE}{_TUSSEN}{_BETAALD}\b|\b{_BETAALD}{_TUSSEN}{_RENTE}"
# Een nummer dat geen bedrag is; elk ander getal buiten een datum onderscheidt een melding van een beleidszin.
_NUMMER = re.compile(r"\b(?:IFRS|IAS|IFRIC|notes?|pages?|sections?|paragraphs?) \d[\d.]*", re.I)
_JAARLAST = r"(?:" + _LAST + r"|charge)(?: for the (?:year|period))?"
_JAARLAST_FR = _LAST_FR + r"(?: de (?:la p[ée]riode|l['\u2019](?:exercice|ann[ée]e)))?"


def _datum(voorzetsels, maanden, dagen):
    maand, jaar = f"(?:{maanden})", r"(?:19|20)\d\d"
    return re.compile(rf"\b(?:(?:{voorzetsels}) )?(?:(?:{dagen} {maand}|{maand} {dagen}),?(?: {jaar})?|{jaar})\b", re.I)


TALEN = {
    "en": Taal(
        re.compile(r"\(?(?:\d{1,3}(?:,\d{3})+|\d{1,3})(?:\.\d+)?\)?"), ",", ".",
        {"thousand": 3, "million": 6, "billion": 9}, frozenset({"total", "group", "total group"}),
        _woorden(afschrijving=r"\b(?:depreciation|amorti[sz]ation|depletion)\b",
                 waardevermindering=r"\b(?:impairments?|write-?downs?)\b", terugneming=r"\breversals?\b",
                 gebruiksrecht=r"\bright-of-use\b|\bROU\b", waarvan=r"\b(?:of which|thereof)\b",
                 netto=r"\bnet\b",
                 materieel=r"\bproperty, plant (?:and|&) equipment\b|(?<!in)\btangible (?:fixed )?assets\b",
                 immaterieel=r"\bintangible (?:fixed )?assets\b", totaal=r"^total\b"),
        re.compile(_LAST + r"(?: (?:for|of|on|relating to|related to))?(?: the)? right-of-use assets", re.I),
        re.compile(_JAARLAST, re.I),
        re.compile(r"(?:interest|finance|financial|tax|taxation|income tax)\b.*", re.I),
        _datum("(?:as )?at|(?:for the )?year ended", "january|february|march|april|may|june|july|august|september|october|"
               "november|december", r"\d{1,2}"),
        re.compile(r"(?:total )?group|total|cost|" + _JAARLAST + r"(?:,? including impairments?)?"
                   r"|amounts recogni[sz]ed in (?:the income statement|profit or loss)"
                   r"|(?:\d{1,2} ?\. ?)?interest expenses?", re.I),
        re.compile(r"interest expenses? (?:on|for|relating to|related to) (?:leases|lease (?:liabilities|obligations))", re.I),
        re.compile(r"total cash (?:out)?flows?(?: (?:for|in respect of|relating to|related to) (?:the )?"
                   r"(?:leases|lease liabilities))?", re.I),
        re.compile(r"\blease(?:s| liabilities)\b", re.I), re.compile(_LEASEBETALING, re.M),
        re.compile(_BETAALDE_RENTE, re.I)),
    "fr": Taal(
        re.compile(r"\(?(?:\d{1,3}(?: \d{3})+|\d{1,3})(?:,\d+)?\)?"), " ", ",",
        {"millier": 3, "million": 6, "milliard": 9}, frozenset({"total", "groupe", "total groupe"}),
        _woorden(afschrijving=r"\bamortissements?\b",
                 waardevermindering=r"\bd[ée]pr[ée]ciations?\b|\bpertes? de valeur\b|\bprovisions?\b",
                 terugneming=r"\breprises?\b", gebruiksrecht=r"\bdroits? d['\u2019]utilisation\b", waarvan=r"\bdont\b",
                 netto=r"\bnet(?:te)?s?\b",
                 materieel=r"\bimmobilisations corporelles\b", immaterieel=r"\bimmobilisations incorporelles\b",
                 totaal=r"^total\b"),
        re.compile(_LAST_FR + r" (?:des|sur|relatifs? aux) droits d['\u2019]utilisation", re.I),
        re.compile(_JAARLAST_FR, re.I),
        re.compile(r"(?:int[ée]r[êe]ts|charges? financi[èe]res?|co[ûu]t de l['\u2019]endettement|imp[ôo]ts?)\b.*", re.I),
        _datum("au|exercice clos le", "janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[ûu]t|septembre|octobre|novembre|"
               "d[ée]cembre", r"\d{1,2}(?:er)?"),
        re.compile(r"(?:total )?groupe|total|" + _JAARLAST_FR, re.I)),
}
# Een regel die gebruiksrechten uitsluit, of ze samen met iets anders noemt.
_ZONDER = re.compile(r"\b(?:excluding|excl|without|hors|sans)\b", re.I)
_SAMEN = re.compile(r"\b(?:including|incl|of which|and|y compris|dont|et)\b|&", re.I)
_SCHAAL = {naam: macht for taal in TALEN.values() for naam, macht in taal.schaal.items()}
_SCHAALWOORD = re.compile(r"\b(" + "|".join(_SCHAAL) + r")s?\b", re.I)
_EENHEID = re.compile(rf"(?:\b(?i:in|en) )?(?:(?:{_VALUTA.pattern}) ?)?\b(?i:{'|'.join(_SCHAAL)})s?\b"
                      rf"(?: (?i:of |d['\u2019]|de )?(?:{_VALUTA.pattern}))?|{_VALUTA.pattern}")


class Correctie(NamedTuple):
    """De bijzondere verliezen en terugnemingen die een voetnoot bewezen in het bedrag van één boekjaar noemt."""
    verlies: Decimal
    terugneming: Decimal
    voetnoot: str


class Regel(NamedTuple):
    """Eén tabelregel. Een rij zonder leesbaar bedrag blijft een regel, zodat zij nooit ongemerkt wegvalt."""
    tekst: str
    kop: str
    soort: frozenset      # sleutels van Taal.woorden, plus "directe_leaselast", "jaarlast", "apart", "leaserente" en "leasebetaling"
    in_leasetabel: bool   # de tabel gaat volgens haar inleiding over gebruiksrechten
    deel: str             # waarom een titel of tussenkop een deel van de groep kan aanwijzen, of leeg
    bedragen: dict        # boekjaar -> (bedrag in hele valuta, zoals gedrukt, kolomkop)
    open: dict            # boekjaar -> waarom het bedrag niet meetelt, ook als het wel is gelezen
    correcties: dict      # boekjaar -> Correctie
    valuta: str | None
    eenheid: str
    stap: Decimal | None  # de kleinste gedrukte eenheid van deze regel, in hele valuta


def _schoon(tekst):
    tekst = re.sub(r"[\s\u00a0\u200b]+", " ", re.sub("[\u2010\u2011]", "-", tekst)).strip()
    return re.sub(r"\[ ?\(?(\w{1,2})\)? ?\]", r"[\1]", tekst)


def _verklaard(tekst, taal):
    """Of een kop zonder merken buiten jaar, datum en eenheid niets zegt, of precies een vaste formulering is."""
    rest = _EENHEID.sub(" ", taal.datum.sub(" ", tekst))
    rest = re.sub(r"\s+", " ", rest).strip(" ,.:;-")
    return not rest or bool(taal.formuleringen.fullmatch(rest))


def _los(tekst):
    """(de tekst zonder voetnootmerken, de merken)."""
    merken = [next(filter(None, m)) for m in _CELMERK.findall(tekst)]
    return _CELMERK.sub("", tekst).strip() if merken else tekst, merken


def _zonder_merken(raster, taal):
    """(raster zonder merken, {(rij, kolom): merken}). Alles hierna leest alleen schone cellen.

    Een merk in een eigen cel hoort bij de cel direct links ervan. Is die leeg, of staan er in zijn kolom ook
    bedragen, dan is onbekend waar het bij hoort: kolom None raakt de hele rij.
    """
    schoon, merken, eigen = [], {}, []
    for r, rij in enumerate(raster):
        schoon.append({})
        for k, tekst in sorted(rij.items()):
            kaal, gevonden = _los(tekst)
            if kaal:
                schoon[r][k] = kaal
                if gevonden:
                    merken[r, k] = gevonden
            elif rij.get(k - 1) != tekst:
                eigen.append((r, k, gevonden))
    bedragkolommen = {k for rij in schoon for k, t in rij.items() if k != min(rij) and _bedrag(t, taal) is not None}
    for r, k, gevonden in eigen:
        plek = k - 1 if k - 1 in schoon[r] and k not in bedragkolommen else None
        merken.setdefault((r, plek), []).extend(gevonden)
    return schoon, merken


class _Html(HTMLParser):
    """Verdeel het blok in tekst en tabellen; een tabel is een lijst rijen van (tekst, colspan, rowspan)."""

    _BLOK = {"div", "p", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__()
        self.delen = [""]
        self._open = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "table":
            self._open.append([])
        elif self._open and tag == "tr":
            self._open[-1].append([])
        elif self._open and tag in ("td", "th"):
            if not self._open[-1]:
                self._open[-1].append([])
            span = [int(attrs.get(k) or 1) if (attrs.get(k) or "1").isdigit() else 1 for k in ("colspan", "rowspan")]
            self._open[-1][-1].append(["", *span])
        elif tag == "sup":
            self._schrijf(" [")
        elif tag in self._BLOK:
            self._schrijf(" ")

    def handle_endtag(self, tag):
        if tag == "table" and self._open:
            self.delen.extend((self._open.pop(), ""))
        elif tag == "sup":
            self._schrijf("] ")
        elif tag in self._BLOK:
            self._schrijf("\n")

    def handle_data(self, data):
        self._schrijf(data)

    def _schrijf(self, tekst):
        if not self._open:
            self.delen[-1] += tekst
        elif self._open[-1] and self._open[-1][-1]:
            self._open[-1][-1][-1][0] += tekst


def _raster(rijen):
    """Elke rij als {kolom: tekst}; een cel over meer kolommen of rijen staat in elk daarvan."""
    raster, bezet = [{} for _ in rijen], set()
    for r, cellen in enumerate(rijen):
        kolom = 0
        for tekst, breed, hoog in cellen:
            while (r, kolom) in bezet:
                kolom += 1
            tekst = _schoon(tekst)
            for dr in range(min(hoog, len(rijen) - r)):
                for dk in range(breed):
                    bezet.add((r + dr, kolom + dk))
                    if tekst:
                        raster[r + dr][kolom + dk] = tekst
            kolom += breed
    return raster


def _bedrag(tekst, taal):
    tekst = re.sub(r"(?<=\() | (?=\))", "", tekst)
    if tekst in _NIHIL:
        return Decimal(0)
    if not taal.bedrag.fullmatch(tekst) or tekst.startswith("(") != tekst.endswith(")"):
        return None
    getal = Decimal(tekst.strip("()").replace(taal.duizend, "").replace(taal.decimaal, "."))
    return -getal if tekst.startswith("(") else getal


def _valutacode(teken):
    if teken.lower() in ("euro", "euros"):
        return "EUR"
    return _VALUTATEKEN.get(teken.upper(), teken.upper() if teken.isalpha() else None)


def _eenheid(kopteksten):
    """(valuta, macht van tien, zoals gedrukt), of (None, None, "") als de kop niet precies één eenheid noemt."""
    schalen = {m.lower() for t in kopteksten for m in _SCHAALWOORD.findall(t)}
    munten = {_valutacode(m) for t in kopteksten for m in _VALUTA.findall(t)}
    if len(schalen) != 1 or len(munten) != 1 or None in munten:
        return None, None, ""
    gedrukt = next(t for t in kopteksten if _SCHAALWOORD.search(t))
    return munten.pop(), _SCHAAL[schalen.pop()], gedrukt


def _jaren(tekst):
    return {int(j) for j in _JAAR.findall(tekst)}


def _boekjaren(kop):
    # Een datum in januari kan het slot van het vorige boekjaar of een beginstand zijn.
    return set() if _JANUARI.search(kop) else _jaren(kop)


def _voetnoten(tekst):
    """De voetnoten direct onder een tabel, per merk; een dubbel merk vervalt."""
    gevonden = {}
    delen = _MERK.split(_schoon(tekst))
    if delen[0].strip():
        return {}
    for merk, uitleg in zip(delen[1::2], delen[2::2]):
        gevonden[merk] = None if merk in gevonden else uitleg.strip()
    return {m: u for m, u in gevonden.items() if u}


def _correctie(uitleg, valuta):
    """(verliezen, terugnemingen) als de voetnoot uitsluitend die bedragen noemt, in dezelfde valuta."""
    treffer = _CORRECTIE.fullmatch(_schoon(_VERWIJZING.sub("", uitleg)).rstrip(". "))
    if not treffer:
        return None
    bedragen = []
    for teken, getal, schaal in (treffer.groups()[:3], treffer.groups()[3:]):
        waarde = _bedrag(getal, TALEN["en"]) if teken else Decimal(0)
        if waarde is None or (teken and _valutacode(teken) != valuta):
            return None
        bedragen.append(waarde * 10 ** _SCHAAL[schaal.lower()] if teken else waarde)
    return tuple(bedragen)


def _koppen(raster, taal):
    """Het aantal koprijen: alles vóór de eerste rij met een bedrag."""
    for r, rij in enumerate(raster):
        if any(_bedrag(t, taal) is not None for k, t in rij.items() if k != min(rij)):
            return r
    return len(raster)


class _Kop(NamedTuple):
    """Alle kopcellen van een tabel als (tekst, merken). Een cel zonder bedragkolom geldt voor de hele tabel."""
    kolommen: dict   # kolom -> de koppen van boven naar beneden
    titels: list
    hele_rij: set    # rijen die een tussenkop zijn en geen kolomkop


def _kop(raster, merken, koprijen, gevuld, taal):
    """De koppen per kolom. Een kop zonder samengevoegde cel geldt ook voor de lege cellen ernaast.

    Naar rechts loopt elke kop door. Naar links alleen een kop die een deel kan aanwijzen, want hij kan
    midden boven zijn kolommen staan. Een kop die in de rij eronder doorloopt, benoemt alleen
    zijn eigen kolom. Pas een sluitende som bewijst daarna welke kolom het groepstotaal is.
    """
    hele_rij = {r for r, rij in enumerate(raster[:koprijen]) if rij and min(rij) == 0 and len(set(rij.values())) == 1}
    laatste = max((r for r in range(koprijen) if raster[r] and r not in hele_rij), default=-1)
    kolommen, titels = {k: [] for k in gevuld}, []
    for r, rij in enumerate(raster[:koprijen]):
        if (r, None) in merken:
            titels.append(("", merken[r, None]))
        if r in hele_rij:
            if r < laatste:
                titels.append((rij[0], merken.get((r, 0), [])))
            continue
        gebruikt = set()
        for k in gevuld:
            links = max((c for c in rij if 0 < c <= k), default=None)
            rechts = min((c for c in rij if c > k), default=None)
            bron = links if links is not None else rechts
            if bron is None or (bron != k and r + 1 < koprijen and raster[r + 1].get(bron) == rij[bron]):
                continue
            if links is not None or not _verklaard(rij[bron], taal):
                kolommen[k].append((rij[bron], merken.get((r, bron), [])))
                gebruikt.add(rij[bron])
        titels.extend((t, merken.get((r, c), [])) for c, t in rij.items() if t not in gebruikt)
    return _Kop(kolommen, titels, hele_rij)


def _kolomjaren(raster, koprijen, kop, titeljaar):
    """Per kolom het ene boekjaar uit de kolomkop. Zonder jaar in de koppen geldt de titel erboven."""
    jaren = {k: set().union(*(_boekjaren(t) for t, _ in koppen)) for k, koppen in kop.kolommen.items()}
    if any(jaren.values()):
        return {k: next(iter(j)) for k, j in jaren.items() if len(j) == 1}
    # Een tabel die zelf andere jaren noemt, heeft geen jaar in haar titel.
    elders = set().union(*(_jaren(t) for rij in raster[koprijen:] for t in rij.values()))
    return dict.fromkeys(kop.kolommen, titeljaar) if titeljaar and elders <= {titeljaar} else {}


def _groepsbedrag(cellen, kop, enige, taal):
    """(kolom, reden): de enige bedragkolom van het jaar of de kolom Total, en waarom die niet voor de groep geldt."""
    kolommen = list(cellen) if enige else [
        k for k in cellen if any(t.lower() in taal.totaal for t, _ in kop.kolommen[k])]
    if len(kolommen) != 1:
        return None, "De tabel heeft meer kolommen voor dit boekjaar en niet precies \u00e9\u00e9n kolom voor het totaal"
    kolom, = kolommen
    if vreemd := next((t for t, _ in kop.kolommen[kolom] if not _verklaard(t, taal)), None):
        return kolom, f"De kop \u2018{vreemd}\u2019 kan een deel van de groep of een andere betekenis aanwijzen"
    delen = [v for k, v in cellen.items() if k != kolom]
    if delen and abs(sum(delen) - cellen[kolom]) > stap(cellen.values()) * (len(delen) + 1) / 2:
        return kolom, "De kolommen tellen niet op tot de kolom voor het totaal"
    return kolom, None


def stap(bedragen):
    """De kleinste gedrukte eenheid van deze bedragen."""
    return min(Decimal(1).scaleb(b.as_tuple().exponent) for b in bedragen)


def _verdeelt(uitleg, bedrag, macht, valuta):
    """Of de voetnoot alleen zegt waaruit precies dit bedrag bestaat."""
    if not _BESTAAT_UIT.match(uitleg):
        return False
    delen = [(_valutacode(teken), _bedrag(getal, TALEN["en"]), schaal) for teken, getal, schaal in
             re.findall(_GELD_OF_VERWIJZING, uitleg)]
    if not delen:
        return bool(re.search(r"\bfully comprises? \D+$", _VERWIJZING.sub("", uitleg)))
    return all(v == valuta and b is not None for v, b, _ in delen) and (
        sum(b * 10 ** _SCHAAL[s.lower()] for _, b, s in delen) == abs(bedrag) * 10 ** macht)


def _merken_bij(r, eerste, cellen, kop, merken, jaren, jaar, kolom):
    """[(merk, zeker)]: elk merk dat dit bedrag kan raken en of het zeker bij dit bedrag en dit jaar hoort."""
    raakt = [(m, True) for m in merken.get((r, kolom), ())]
    raakt += [(m, len({jaren.get(k) for k in cellen}) == 1) for m in merken.get((r, eerste), ())]
    raakt += [(m, False) for m in merken.get((r, None), ())]
    for tekst, gevonden in kop.kolommen[kolom]:
        # Dezelfde kop boven meer jaren bewijst niet bij welk jaar de voetnoot hoort.
        onder = {jaren.get(k) for k, koppen in kop.kolommen.items() if tekst in [t for t, _ in koppen]}
        raakt += [(m, onder == {jaar}) for m in gevonden]
    return raakt


def _merken_van_delen(r, cellen, kop, merken, jaren, jaar, kolom):
    """De merken bij de andere kolommen waaruit het totaal van dit jaar bestaat."""
    delen = [k for k in kop.kolommen if k != kolom and jaren.get(k) in (jaar, None)]
    return {m for k in delen for m in (*merken.get((r, k), ()), *(m for _, ms in kop.kolommen[k] for m in ms))}


def _voetnoot(raakt, van_delen, bedrag, voetnoten, herhaald, valuta, macht, taal):
    """(Correctie of None, reden of None) uit alle merken die een bedrag kunnen raken."""
    for merk in van_delen:
        # Een voetnoot bij een deelkolom laat het totaal staan als zij aantoonbaar niet over deze last gaat.
        uitleg = voetnoten.get(merk)
        if not uitleg or any(taal.woorden[s].search(uitleg) for s in ("afschrijving", "waardevermindering", "terugneming")):
            return None, f"Voetnoot [{merk}] bij een deel van dit totaal kan het bedrag raken"
    if onzeker := next((m for m, zeker in raakt if not zeker), None):
        return None, f"Voetnoot [{onzeker}] hoort niet aantoonbaar bij \u00e9\u00e9n bedrag en \u00e9\u00e9n boekjaar"
    enig = {m for m, _ in raakt}
    if not enig:
        return None, None
    uitleg = voetnoten.get(next(iter(enig))) if len(enig) == 1 else None
    if uitleg and _verdeelt(uitleg, bedrag, macht, valuta):
        return None, None
    if uitleg and (correctie := _correctie(uitleg, valuta)):
        if enig & herhaald:
            return None, (f"Voetnoot [{next(iter(enig))}] staat bij meer bedragen of jaren. Haar correctie hoort niet "
                          "aantoonbaar bij \u00e9\u00e9n ervan")
        return Correctie(*correctie, f"[{next(iter(enig))}] {uitleg}"), None
    return None, f"Het gevolg van voetnoot {', '.join(f'[{m}]' for m in sorted(enig))} voor dit bedrag staat niet vast"


def _soort(tekst, taal):
    soort = {s for s, woord in taal.woorden.items() if woord.search(tekst)}
    kaal = tekst.rstrip(": ")
    if taal.leaselast.fullmatch(kaal):
        soort.add("directe_leaselast")
    elif taal.jaarlast.fullmatch(kaal):
        soort.add("jaarlast")
    if taal.apart.fullmatch(kaal):
        soort.add("apart")
    if taal.rentelast and taal.rentelast.fullmatch(kaal):
        soort.add("leaserente")
    return frozenset(soort)


def _regels(raster, merken, titeljaar, inleiding, titel, voetnoten, taal):
    koprijen = _koppen(raster, taal)
    valuta, macht, eenheid = _eenheid(list(dict.fromkeys(t for rij in raster[:koprijen] for t in rij.values())))
    gevuld = {k for rij in raster for k, t in rij.items() if k != min(rij) and _bedrag(t, taal) is not None}
    kop = _kop(raster, merken, koprijen, gevuld, taal)
    jaren = _kolomjaren(raster, koprijen, kop, titeljaar)
    zin = _laatste_zin(inleiding)
    # Alles boven een regel dat voor elk bedrag erin geldt, als (tekst, merken).
    boven = [_los(titel), ("", _los(zin)[1]), *kop.titels]
    # Een merk op meer plaatsen in de tabel bewijst niet bij welk bedrag of jaar een correctie hoort.
    plaatsen = [*merken.values(), *(ms for _, ms in boven[:2])]
    herhaald = {m for ms in plaatsen for m in ms if sum(m in ander for ander in plaatsen) > 1}
    waarde = taal.woorden["waardevermindering"]
    lasten = sum(bool(_soort(rij[min(rij)], taal) & {"afschrijving", "waardevermindering", "jaarlast"})
                 for rij in raster[koprijen:] if rij)
    regels, tussenkop, jaarkop = [], "", None
    for r, rij in enumerate(raster):
        if r < koprijen and r not in kop.hele_rij:
            continue
        if not rij:
            boven.append(("", merken.get((r, None), [])))
            continue
        eerste = min(rij)
        tekst = rij[eerste]
        cellen = {k: b for k, t in rij.items() if k != eerste and (b := _bedrag(t, taal)) is not None}
        vreemd = next((t for k, t in rij.items() if k not in cellen and t != tekst), None)
        if _bedrag(tekst, taal) is not None:
            tekst, cellen = "", {}
        elif not cellen:
            # Een rij zonder bedragen kan de betekenis van alles eronder bepalen.
            tussenkop = " ".join(dict.fromkeys(rij.values()))
            boven.append((tussenkop, [m for (rr, _), ms in merken.items() if rr == r for m in ms]))
            if _jaren(tussenkop):
                jaarkop = tussenkop
        soort = set(_soort(tekst, taal))
        if "jaarlast" in soort:
            soort |= {s for s in ("afschrijving", "gebruiksrecht") if taal.woorden[s].search(tussenkop)}
        # Een kop die bijzondere verliezen noemt, geldt voor elke last eronder.
        if soort & {"afschrijving", "jaarlast"} and any(map(waarde.search, (
                zin, titel, *(t for t, _ in boven), *(t for koppen in kop.kolommen.values() for t, _ in koppen)))):
            soort.add("waardevermindering")
        if taal.kasuitstroom and taal.kasuitstroom.fullmatch(tekst.rstrip(": ")) and taal.lease.search(f"{tekst} {zin}"):
            soort.add("leasebetaling")
        onverklaard = next((t for t, _ in boven if not _verklaard(t, taal)), None)
        bedragen, open_, correcties = {}, {}, {}
        for jaar in {jaren[k] for k in cellen if k in jaren} if valuta else ():
            van_jaar = {k: b for k, b in cellen.items() if jaren.get(k) == jaar}
            kolom, reden = _groepsbedrag(van_jaar, kop, sum(jaren.get(k) == jaar for k in gevuld) == 1, taal)
            if kolom is not None:
                benoemd = kop.kolommen[kolom][-1][0] if kop.kolommen[kolom] else ""
                bedragen[jaar] = (van_jaar[kolom] * 10 ** macht, rij[kolom],
                                  benoemd if str(jaar) in benoemd else f"{jaar} \u00b7 {benoemd}")
                raakt = _merken_bij(r, eerste, cellen, kop, merken, jaren, jaar, kolom)
                # Een voetnoot in de kop bewijst niet bij welke van meer lasten zij hoort.
                in_kop = [m for _, ms in kop.kolommen[kolom] for m in ms] if lasten > 1 else []
                raakt += [(m, False) for m in (*in_kop, *(m for _, ms in boven for m in ms))]
                correctie, bij_merk = _voetnoot(
                    raakt, _merken_van_delen(r, cellen, kop, merken, jaren, jaar, kolom), van_jaar[kolom], voetnoten,
                    herhaald, valuta, macht, taal)
                if correctie:
                    correcties[jaar] = correctie
                reden = reden or bij_merk
            if vreemd:
                reden = f"AIMM kan de cel \u2018{vreemd}\u2019 in deze regel niet lezen"
            elif jaarkop:
                reden = f"De tussenkop \u2018{jaarkop}\u2019 maakt het boekjaar onzeker"
            if reden:
                open_[jaar] = reden
        # De regel en haar kop houden hun merken zoals gedrukt.
        gedrukt = "".join(f" [{m}]" for m in merken.get((r, eerste), ()))
        regels.append(Regel(
            tekst + gedrukt, tussenkop, frozenset(soort), bool(taal.woorden["gebruiksrecht"].search(zin)),
            f"De kop \u2018{onverklaard}\u2019 kan een deel van de groep aanwijzen" if onverklaard else "",
            bedragen, open_, correcties, valuta, eenheid, stap(cellen.values()) * 10 ** macht if valuta and cellen else None))
    return regels


# ---- Een mutatiestaat met de bewegingen als kolommen

class Mutatie(NamedTuple):
    """De afschrijving van één boekjaar uit een sluitende mutatiestaat van materiële of immateriële activa."""
    soort: str            # "materieel" of "immaterieel"
    jaar: int
    afschrijving: tuple   # (bedrag in hele valuta, zoals gedrukt, regeltekst)
    gebruiksrechten: tuple  # dezelfde drie per regel met gebruiksrechten; leeg als de staat die niet noemt
    kolom: str
    valuta: str
    eenheid: str
    stap: Decimal


def _mutaties(raster, merken, titeljaar, titel, taal):
    """Elke eindregel met een eigen kolom voor alleen afschrijvingen die in beide richtingen sluit.

    De kolommen lopen van begin- naar eindstand. Elke regel telt op tot het totaal. Zo zijn het totaal, de
    betekenis van de kolom en het aandeel van de gebruiksrechten bewezen en niet alleen benoemd.
    """
    koprijen = _koppen(raster, taal)
    valuta, macht, eenheid = _eenheid(list(dict.fromkeys(t for rij in raster[:koprijen] for t in rij.values())))
    kolommen = sorted({k for rij in raster for k, t in rij.items() if k != min(rij) and _bedrag(t, taal) is not None})
    kop = _kop(raster, merken, koprijen, set(kolommen), taal)
    koppen = {k: teksten[-1][0] if teksten else "" for k, teksten in kop.kolommen.items()}
    soorten = {k: _soort(koppen[k], taal) for k in kolommen}
    last = [k for k in kolommen if {"jaarlast", "afschrijving"} <= soorten[k]]
    apart = any("waardevermindering" in s and "afschrijving" not in s for s in soorten.values())
    # Zonder eigen kolom voor waardeverminderingen kan de afschrijving die ook bevatten.
    if not valuta or len(kolommen) < 4 or len(last) != 1 or not apart or last[0] in (kolommen[0], kolommen[-1]):
        return
    kolom, = last

    def verklaard(tekst):
        """Ook de naam van alle materiële of immateriële activa wijst geen deel aan."""
        kaal = re.sub(r"^total ", "", tekst, flags=re.I)
        return _verklaard(tekst, taal) or any(taal.woorden[s].fullmatch(kaal) for s in ("materieel", "immaterieel"))

    raakt = [titel, *(t for t, _ in kop.titels), *(t for t, _ in kop.kolommen[kolom])]
    if not all(map(verklaard, raakt)) or any(map(taal.woorden["waardevermindering"].search, raakt)) or any(
            r < koprijen for r, _ in merken):
        return
    # De beginstand mag het slot van het vorige jaar noemen; de andere koppen bepalen het boekjaar.
    slotjaren = set().union(*(_boekjaren(t) for k in kolommen[1:] for t, _ in kop.kolommen[k]),
                            *(_boekjaren(t) for t, _ in kop.titels))
    deeljaar, stapel = None, []
    gemerkt = {r for r, _ in merken}
    for r, rij in enumerate(raster[koprijen:], koprijen):
        if not rij:
            if r in gemerkt:
                stapel.append(None)
            continue
        tekst = rij[min(rij)]
        waarden = [_bedrag(rij.get(k, "-"), taal) for k in kolommen]
        if set(rij.values()) == {tekst}:
            if _JAAR.fullmatch(tekst):
                deeljaar, stapel = int(tekst), []
            elif r in gemerkt or not verklaard(tekst):
                return
            continue
        if None in waarden or r in gemerkt or any(t != tekst for k, t in rij.items() if k not in kolommen):
            # Een onleesbare of geannoteerde regel maakt elk totaal erna onzeker.
            stapel.append(None)
            continue
        soort = _soort(tekst, taal)
        activa = {"materieel", "immaterieel"} & soort
        genoemd = "gebruiksrecht" in soort and not _ZONDER.search(tekst)
        recht = genoemd and not activa and not _SAMEN.search(tekst)
        eenheden = stap(waarden)
        # Een regel die de laatste regels in elke kolom optelt, vervangt die regels.
        n = next((n for n in range(2, len(stapel) + 1) if None not in stapel[-n:] and all(
            abs(sum(d[0][i] for d in stapel[-n:]) - w) <= eenheden * (n + 1) / 2 for i, w in enumerate(waarden))), 0)
        if genoemd and not recht and not n:
            stapel.append(None)
            continue
        plek = kolommen.index(kolom)
        rechten = [(waarden[plek], rij.get(kolom, "-"), tekst)] if recht else [
            x for d in stapel[len(stapel) - n:] for x in d[1]] if n else []
        del stapel[len(stapel) - n:]
        stapel.append((waarden, rechten))
        jaren = slotjaren | ({deeljaar} if deeljaar else set()) or ({titeljaar} if titeljaar else set())
        sluit = abs(sum(waarden[:-1]) - waarden[-1]) <= eenheden * (len(waarden) + 1) / 2
        if n and len(stapel) == 1 and "totaal" in soort and verklaard(tekst) and len(activa) == 1 and len(jaren) == 1 and sluit:
            def vol(bedrag, gedrukt, regel):
                return abs(bedrag) * 10 ** macht, gedrukt, regel
            yield Mutatie(*activa, *jaren, vol(waarden[plek], rij[kolom], tekst), tuple(vol(*x) for x in rechten),
                          koppen[kolom], valuta, eenheid, eenheden * 10 ** macht)


def _lees(html, taal):
    """Per tabel met bedragen: schoon raster, merken, jaar uit de titel, inleiding, korte titel erboven en voetnoten."""
    lezer = _Html()
    lezer.feed(html)
    lezer.close()
    delen = lezer.delen
    titeljaar, tussen, inleiding, titel, vorige_koppen = None, "", "", "", None
    # Tekst en tabel wisselen elkaar af; het laatste deel is altijd tekst.
    for i in range(1, len(delen), 2):
        raster, merken = _zonder_merken(_raster(delen[i]), taal)
        voor = _schoon(delen[i - 1])
        tussen = f"{tussen} {voor}".strip()
        koprijen = _koppen(raster, taal)
        if koprijen == len(raster):
            # Een tabel zonder bedragen kan alleen de titel van de volgende zijn.
            inhoud = " ".join(dict.fromkeys(t for rij in raster for t in rij.values()))
            titeljaar = int(inhoud) if _JAAR.fullmatch(inhoud) else None
            continue
        if voor:
            titeljaar = None
        # Na alleen voetnoten en dezelfde kolomnamen loopt de vorige tabel door, met haar inleiding.
        onderste = {k: t for rij in raster[:koprijen] for k, t in rij.items()}
        koppen = {t for t in onderste.values() if not _jaren(t) and not _SCHAALWOORD.search(t)}
        if tussen and not (_voetnoten(tussen) and koppen and koppen == vorige_koppen):
            inleiding = tussen
            regels = [t for t in map(_schoon, delen[i - 1].split("\n")) if t]
            # Een korte regel vlak boven de tabel is haar titel; een langere zin leidt haar in.
            titel = regels[-1] if regels and len(regels[-1]) <= 60 else ""
        yield raster, merken, titeljaar, inleiding, titel, _voetnoten(delen[i + 1])
        titeljaar, tussen, vorige_koppen = None, "", koppen


def _taal(code):
    return TALEN.get((code or "").lower().partition("-")[0])


def tabellen(html, taalcode):
    """De regels per tabel van een tekstblok, in de volgorde van de publicatie. Een onbekende taal geeft niets."""
    if not (taal := _taal(taalcode)):
        return []
    return [_regels(*tabel, taal) for tabel in _lees(html, taal)]


def mutatiestaten(html, taalcode):
    """De sluitende mutatiestaten van een tekstblok."""
    if not (taal := _taal(taalcode)):
        return []
    return [m for raster, merken, titeljaar, _, titel, _ in _lees(html, taal)
            for m in _mutaties(raster, merken, titeljaar, titel, taal)]


class Leasebetaling(NamedTuple):
    """De zin met de totale leasebetaling: aflossing plus rente, onder financiering in de kasstroomstaat."""
    onderwerp: str
    zin: str
    valuta: str | None
    bedragen: dict   # boekjaar -> (bedrag in hele valuta, zoals gedrukt)


def leasebetalingen(html, taalcode):
    """De zinnen die leasebetaling, inhoud en plaats volledig verklaren; een andere formulering geeft niets."""
    taal = _taal(taalcode)
    if not taal or not taal.leasebetaling:
        return []
    gevonden = []
    for tekst in _lopend(html):
        for m in taal.leasebetaling.finditer(tekst):
            jaren = [(m["jaar"], *m.groups()[2:5]), *re.findall(rf"(\d{{4}}) ?: ?{_BEDRAG}", m["eerder"] or "")]
            munten = {_valutacode(teken) for _, teken, _, _ in jaren}
            bedragen = {int(jaar): (_bedrag(getal, taal), schaal, f"{teken}{getal} {schaal}")
                        for jaar, teken, getal, schaal in jaren}
            if len(munten) == 1 and len(bedragen) == len(jaren) and all(b is not None for b, _, _ in bedragen.values()):
                gevonden.append(Leasebetaling(m["onderwerp"], m[0], munten.pop(), {
                    jaar: (b * 10 ** _SCHAAL[schaal], gedrukt) for jaar, (b, schaal, gedrukt) in bedragen.items()}))
    return gevonden


def betaalde_leaserente(html, taalcode, verslagjaar):
    """Waar een tekstblok betaalde leaserente afzonderlijk meldt, als (boekjaren die de vermelding kan raken, tekst).

    Een aanwijzing, geen bedrag: zij hangt niet af van de notatie van bedragen of van hun plaats bij een jaar. Zij raakt
    daarom altijd beide jaren van het verslag, en elk ander jaar dat de zin of tabel noemt. Een verklaarde leasebetaling
    telt niet mee: die noemt de rente zonder haar bedrag."""
    taal = _taal(taalcode)
    if not taal or not taal.betaalde_rente:
        return []
    return [(_jaren(omgeving) | {verslagjaar, verslagjaar - 1}, tekst)
            for omgeving, tekst in (*_rentezinnen(html, taal), *_renterijen(html, taal))]


def _rentezinnen(html, taal):
    for tekst in _lopend(html):
        for zin in re.split(r"(?<=[.!?])\s|\n", taal.leasebetaling.sub("\n", tekst)):
            getal = re.search(r"\d", taal.datum.sub(" ", _NUMMER.sub(" ", zin)))
            if getal and _LEASE.search(zin) and taal.betaalde_rente.search(zin):
                yield zin, zin.strip()


def _renterijen(html, taal):
    """Elke gevulde rij met betaalde leaserente, met de tekst van haar hele tabel."""
    lezer = _Html()
    lezer.feed(html)
    lezer.close()
    inleiding = titel = ""
    for voor, tabel in zip(lezer.delen[::2], lezer.delen[1::2]):
        if regels := [t for t in map(_schoon, voor.split("\n")) if t]:
            inleiding, titel = _laatste_zin(" ".join(regels)), regels[-1]
        raster, _ = _zonder_merken(_raster(tabel), taal)
        geheel = " ".join(t for rij in raster for t in rij.values())
        tussenkop = ""
        for rij in filter(None, raster):
            tekst = rij[min(rij)]
            if all(t == tekst or _jaren(t) for t in rij.values()):
                tussenkop = " ".join(dict.fromkeys(rij.values()))
            # De rente kan pas door haar kop een betaling zijn; de rij zelf moet de rente of de betaling noemen.
            elif _LEASE.search(f"{tekst} {tussenkop} {titel} {inleiding}") and any(
                    m.end() > len(kop) for kop in ("", f"{tussenkop} ", f"{titel} ")
                    for m in taal.betaalde_rente.finditer(kop + tekst)):
                yield geheel, tekst


def _lopend(html):
    """De tekst tussen de tabellen. Een zin kan over meer blokken lopen; alleen een hoofdletter begint een nieuwe."""
    lezer = _Html()
    lezer.feed(html)
    lezer.close()
    for deel in lezer.delen[::2]:
        yield "".join(("\n" if r[0].isupper() else " ") + r for r in map(_schoon, deel.split("\n")) if r)


def _laatste_zin(tekst):
    """De zin die een tabel inleidt; eerdere zinnen kunnen over iets anders gaan."""
    return re.split(r"(?<=[.!?])\s", tekst)[-1]


# Volledig gelezen zinnen die zeggen dat het geplaatste kapitaal uit één soort aandelen bestaat. Alleen in de talen en
# de formuleringen die een publicatie heeft laten zien; elke andere zin geeft geen treffer.
_DATUM_EN = r"[A-Z][a-z]+ \d{1,2}, \d{4}"
_ENIGE_SOORT = {
    "en": re.compile(r"(?:^|(?<=[.!?] ))(?:"
                     rf"As (?:of|at) {_DATUM_EN}(?: ?,? and {_DATUM_EN})? ?, the (?:common|ordinary) shares comprise "
                     r"100 ?% of the issued share capital"
                     r"|There is only one (?:category|class) of shares"
                     r"|The Company['\u2019]s shares are exclusively ordinary shares"
                     r"(?: with a (?:par|nominal) value of \S+ ?[\d.,]*\d)?)\.(?= |$)", re.M),
    "fr": re.compile(r"(?:^|(?<=[.!?] ))Les actions composant le capital d[^.\n]{1,60} sont des actions ordinaires"
                     r"\.(?= |$)", re.M),
}
# Elke aanduiding van een andere soort, klasse of serie aandelen, vóór of achter de aandelennaam. Bij twijfel telt een
# aanduiding: het bewijs blijft dan open. "Geen preferente aandelen" is er geen.
_GEEN_PREFERENT = re.compile(r"\bno (?:cumulative )?(?:preferred|preference)(?: financing)? shares\b", re.I)
_AANDEEL = r"(?i:shares?|stock|actions?)"
_KLASSE = r"(?i:class|category|series|type|classe|cat[ée]gorie|s[ée]rie)"
_LETTER = r"[\"'(\u2018\u201c\u00ab]*(?:[A-Z]|[IVX]{2,4})[\"')\u2019\u201d\u00bb]*"
_ANDERE_SOORT = re.compile("|".join((
    # Een soortnaam: preference shares, non-voting ordinary shares, actions de préférence.
    r"\b(?i:preferred|preference|priority|golden|deferred|founders?['\u2019]?|savings|participating|redeemable|convertible"
    r"|management|special|privileged|(?:non|multiple|super|limited|subordinate|high|low)[- ]?(?:voting|vote))"
    r"(?: [\w-]+){0,3}?(?i: shares?| stock)\b",
    r"\b(?i:actions?) (?i:de pr[ée]f[ée]rence|de priorit[ée]|privil[ée]gi[ée]es?|[àa] dividende prioritaire|sans droit de vote)",
    # Een klasse met een letter of cijfer: class A, series “B”, B-class.
    rf"\b{_KLASSE} (?:{_LETTER}|\d{{1,2}})(?!\w)",
    rf"\b(?:[A-Z]-|[B-Z] ){_KLASSE}\b",
    # Een letter bij de aandelennaam: A shares, B ordinary share, ordinary shares A, shares of type B, actions A.
    # "A share" kan het lidwoord zijn.
    rf"(?<![\w'\u2019.]){_LETTER}(?:[- ]|(?:,| and| or| et| ou| &) {_LETTER} )(?:[a-z]+ )?(?i:shares|actions)\b",
    r"(?<![\w'\u2019.])[B-Z][- ](?:[a-z]+ )?(?i:share|stock|action)\b",
    rf"\b{_AANDEEL}\b[:,]? ?(?:(?:of|de) )?{_LETTER}(?![\w'\u2019&-]|\.\w)",
    # Meer klassen, of meer stemmen per aandeel, zonder dat de tekst ze benoemt.
    rf"\b(?i:classes|categories|series|kinds|types|cat[ée]gories)\b.*\b{_AANDEEL}\b",
    rf"\b{_AANDEEL}\b.*\b(?i:classes|categories|kinds|types|cat[ée]gories)\b",
    r"\b(?i:two|three|four|five|ten|twenty|[2-9]|\d{2,}) votes\b",
)))
_MAANDEN = {m: i % 12 + 1 for i, m in enumerate(
    "january february march april may june july august september october november december "
    "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split())}
_MOMENT = re.compile(r"\b(?:([A-Z][a-z]+) (\d{1,2}), |(\d{1,2})(?:er)? ([A-Za-zéû]+) )?((?:19|20)\d\d)\b")


def _op(moment, eind):
    """Of een genoemde datum of een los jaar het verslageinde is."""
    maand, dag = (moment[1], moment[2]) if moment[1] else (moment[4], moment[3])
    nummer = _MAANDEN.get((maand or "").lower())
    return f"{moment[5]}-{nummer:02}-{int(dag):02}" == eind if nummer else moment[5] == eind[:4]


def enige_soort(html, taalcode, eind):
    """De zin die verklaart dat op het verslageinde alleen gewone aandelen of één soort zijn geplaatst, of None.

    Noemt de zin zelf data, dan hoort het verslageinde daarbij. Anders telt het laatst genoemde moment ervoor; zonder
    zo'n moment geldt een zin in de tegenwoordige tijd voor de periode van het tekstblok, het verslagjaar."""
    patroon = _ENIGE_SOORT.get((taalcode or "").lower().partition("-")[0])
    tekst = "\n".join(_lopend(html))
    for m in patroon.finditer(tekst) if patroon else ():
        eigen = list(_MOMENT.finditer(m[0]))
        momenten = eigen or list(_MOMENT.finditer(tekst[:m.start()]))[-1:]
        if not momenten or any(_op(moment, eind) for moment in momenten):
            return m[0]
    return None


# Een cel of regelbegin met alleen een aanduiding: A, "B", II. En een kop die per soort of als totaal optelt.
_CODE = re.compile(rf"{_LETTER}\d?")
_REGELCODE = re.compile(rf"{_LETTER}\d?(?: ?[:=\u2013\u2014-]| \d)")
_VERDEELKOP = re.compile(rf"(?:.*\b{_KLASSE}\b.*|(?i:totale?|sum|somme)\b.*)")


def andere_soort(html):
    """De eerste zin of tabelregel die een andere soort of klasse aandelen noemt of openlaat, of None. Zij kan ook over
    het toegestane kapitaal gaan; of er zulke aandelen uitstaan, blijft dan onzeker."""
    lezer = _Html()
    lezer.feed(html)
    lezer.close()
    zinnen = [zin for deel in _lopend(html) for zin in re.split(r"(?<=[.!?])\s|\n", deel)]
    rasters = [[{k: _los(t)[0] for k, t in rij.items() if _los(t)[0]} for rij in _raster(tabel)]
               for tabel in lezer.delen[1::2]]
    for zin in (*zinnen, *(t for raster in rasters for rij in raster for t in rij.values())):
        if _ANDERE_SOORT.search(_GEEN_PREFERENT.sub(" ", zin)) or _REGELCODE.match(zin):
            return zin
    return next(filter(None, (_verdeling([rij for rij in raster if rij]) for raster in rasters)), None)


def _verdeling(raster):
    """De tabelregel die het kapitaal over soorten kan verdelen, of None.

    Een tabel zegt pas samen met haar koppen iets over soorten. Zij is alleen onschuldig als haar rijen of kolommen
    het verloop in de tijd tonen en geen kop of aanduiding op een verdeling wijst; elke andere tabel blijft een twijfel."""
    for r, rij in enumerate(raster):
        for k, tekst in rij.items():
            onder = any(k in lager and lager[k] != tekst for lager in raster[r + 1:])
            naast = any(kolom > k and t != tekst for kolom, t in rij.items())
            if _CODE.fullmatch(tekst) or (_VERDEELKOP.fullmatch(tekst) and (onder or naast)):
                return _regel(rij)
    if len(raster) < 2 or all(len(set(rij.values())) == 1 for rij in raster):
        return None  # opmaak, geen gegevens onder een kop
    rijen = sum(bool(_jaren(rij[min(rij)])) for rij in raster)
    kolommen = max(len({t for k, t in rij.items() if k and _jaren(t)}) for rij in raster)
    return None if max(rijen, kolommen) > 1 else _regel(raster[0])


def _regel(rij):
    return " | ".join(dict.fromkeys(t for _, t in sorted(rij.items())))
