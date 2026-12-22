"""Tabellen in een XBRL-tekstblok: per regel het groepsbedrag per boekjaar, in de eenheid van de tabel.

Een tekstblok zegt zelf niet waar een bedrag bij hoort. Deze lezer geeft een bedrag alleen als de tabel
boekjaar, kolom, valuta en schaal elk op precies één manier aanwijst; anders ontbreekt het. Eén regel geldt
overal: elke kopcel en elk voetnootmerk dat een bedrag raakt, is verklaard. Een kop is verklaard als al haar
woorden neutraal zijn. Een ander woord kan een deel van de groep noemen; dan is het geen groepsbedrag. Wat een regel
betekent, volgt uit haar tekst, haar kop en haar voetnoot. De taal van het tekstblok bepaalt de woorden en
de schrijfwijze van getallen. Welke regel telt, beslist de modelcode.
"""

import re
from decimal import Decimal
from html.parser import HTMLParser
from typing import NamedTuple

_JAAR = re.compile(r"(?<!\d)(?:19|20)\d\d(?!\d)")
_JANUARI = re.compile(r"\b(?:jan(?:uary)?|janvier)\b", re.I)
_NIHIL = {"-", "\u2013", "\u2014"}
_MERK = re.compile(r"\s*\[(\w{1,2})\]")
_VALUTATEKEN = {"\u20ac": "EUR", "\u00a3": "GBP", "$": "USD", "US$": "USD"}
_VALUTA = re.compile(r"[A-Z]*\$|[\u20ac\u00a3]|\b(?:EUR|USD|GBP|CHF|SEK|DKK|NOK|PLN)\b|\b(?i:euros?)\b")
_VERWIJZING = re.compile(r"\(\s*see notes?[^)]*\)", re.I)
_GELD = r"\(\s*((?:US)?\$|\u20ac|\u00a3|[A-Z]{3})\s?([\d,.]*\d)\s(thousand|million|billion)\s*\)"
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
    neutraal: frozenset    # woorden in een kop die geen deel van de groep of de activa aanwijzen
    activa: frozenset      # woorden die samen alle materiële of immateriële activa noemen


def _woorden(**patronen):
    return {soort: re.compile(patroon, re.I) for soort, patroon in patronen.items()}


_LAST = (r"(?:depreciation|amorti[sz]ation|depletion)(?:(?:,| and|, and)? (?:depreciation|amorti[sz]ation|depletion))*"
         r"(?: charges?| expenses?)?")
_LAST_FR = r"(?:dotations? aux )?amortissements?"
TALEN = {
    "en": Taal(
        re.compile(r"\(?(?:\d{1,3}(?:,\d{3})+|\d{1,3})(?:\.\d+)?\)?"), ",", ".",
        {"thousand": 3, "million": 6, "billion": 9}, frozenset({"total", "group", "total group"}),
        _woorden(afschrijving=r"\b(?:depreciation|amorti[sz]ation|depletion)\b",
                 waardevermindering=r"\b(?:impairments?|write-?downs?)\b", terugneming=r"\breversals?\b",
                 gebruiksrecht=r"\bright-of-use\b|\bROU\b", waarvan=r"\b(?:of which|thereof)\b",
                 netto=r"\bnet\b", subsidie=r"\b(?:grants?|subsid(?:y|ies))\b",
                 materieel=r"\bproperty, plant (?:and|&) equipment\b|(?<!in)\btangible (?:fixed )?assets\b",
                 immaterieel=r"\bintangible (?:fixed )?assets\b", totaal=r"^total\b"),
        re.compile(_LAST + r"(?: (?:for|of|on|relating to|related to))?(?: the)? right-of-use assets", re.I),
        re.compile(r"(?:" + _LAST + r"|charge)(?: for the (?:year|period))?", re.I),
        re.compile(r"(?:interest|finance|financial|tax|taxation|income tax)\b.*", re.I),
        frozenset("""a and as at by ended for from in of on or the to with total group consolidated year years period fiscal
            financial january february march april may june july august september october november december note notes
            continued amount amounts recognised recognized income statement profit loss losses lease leases right-of-use
            asset assets depreciation amortisation amortization depletion charge charges expense expenses cost costs
            including impairment impairments reversal reversals accumulated are is follows following""".split()),
        frozenset("property plant equipment tangible intangible fixed".split())),
    "fr": Taal(
        re.compile(r"\(?(?:\d{1,3}(?: \d{3})+|\d{1,3})(?:,\d+)?\)?"), " ", ",",
        {"millier": 3, "million": 6, "milliard": 9}, frozenset({"total", "groupe", "total groupe"}),
        _woorden(afschrijving=r"\bamortissements?\b",
                 waardevermindering=r"\bd[ée]pr[ée]ciations?\b|\bpertes? de valeur\b|\bprovisions?\b",
                 terugneming=r"\breprises?\b", gebruiksrecht=r"\bdroits? d['\u2019]utilisation\b", waarvan=r"\bdont\b",
                 netto=r"\bnet(?:te)?s?\b", subsidie=r"\bsubventions?\b",
                 materieel=r"\bimmobilisations corporelles\b", immaterieel=r"\bimmobilisations incorporelles\b",
                 totaal=r"^total\b"),
        re.compile(_LAST_FR + r" (?:des|sur|relatifs? aux) droits d['\u2019]utilisation", re.I),
        re.compile(_LAST_FR + r"(?: de (?:la p[ée]riode|l['\u2019](?:exercice|ann[ée]e)))?", re.I),
        re.compile(r"(?:int[ée]r[êe]ts|charges? financi[èe]res?|co[ûu]t de l['\u2019]endettement|imp[ôo]ts?)\b.*", re.I),
        frozenset("""au aux d de des du en et la le les pour sur total groupe consolidé consolidés exercice exercices clos
            année période janvier février mars avril mai juin juillet août septembre octobre novembre décembre note notes
            suite montant montants résultat compte charge charges contrat contrats location locations droit droits
            d'utilisation amortissement amortissements dotation dotations actif actifs perte pertes valeur dépréciation
            dépréciations reprise reprises cumulés l'exercice er suit comme suivants""".split()),
        frozenset("immobilisations corporelles incorporelles".split())),
}
# Een regel die gebruiksrechten uitsluit, of ze samen met iets anders noemt.
_ZONDER = re.compile(r"\b(?:excluding|excl|without|hors|sans)\b", re.I)
_SAMEN = re.compile(r"\b(?:including|incl|of which|and|y compris|dont|et)\b|&", re.I)
_SCHAAL = {naam: macht for taal in TALEN.values() for naam, macht in taal.schaal.items()}
_SCHAALWOORD = re.compile(r"\b(" + "|".join(_SCHAAL) + r")s?\b", re.I)


class Noot(NamedTuple):
    """De voetnoot bij het bedrag van één boekjaar. Zonder `correctie` is haar gevolg voor dat bedrag onbekend."""
    tekst: str
    correctie: tuple | None  # (bijzondere verliezen, terugnemingen)
    verdeelt: bool = False   # de voetnoot verdeelt alleen dit bedrag zelf en verandert het niet


class Regel(NamedTuple):
    """Eén tabelregel. `bedragen` noemt per boekjaar alleen het eenduidige groepsbedrag met zijn kolom."""
    tekst: str
    kop: str
    soort: frozenset      # sleutels van Taal.woorden, plus "directe_leaselast", "jaarlast" en "apart"
    in_leasetabel: bool   # de tabel gaat volgens haar inleiding over gebruiksrechten
    deel: bool            # een titel of tussenkop erboven kan een deel van de groep aanwijzen
    bedragen: dict        # boekjaar -> (bedrag in hele valuta, zoals gedrukt, kolomkop)
    valuta: str | None
    eenheid: str
    stap: Decimal | None  # de kleinste gedrukte eenheid van deze regel, in hele valuta
    noten: dict           # boekjaar -> Noot


def _schoon(tekst):
    tekst = re.sub(r"[\s\u00a0\u200b]+", " ", re.sub("[\u2010\u2011]", "-", tekst)).strip()
    return re.sub(r"\[ ?\(?(\w{1,2})\)? ?\]", r"[\1]", tekst)


def _zonder_merk(tekst):
    return _MERK.sub("", tekst).strip().rstrip(":").strip()


def _neutraal(tekst, taal, extra=frozenset()):
    """Of een kop alleen woorden, datums en eenheden bevat die geen deel van de groep aanwijzen."""
    kaal = _SCHAALWOORD.sub(" ", _VALUTA.sub(" ", _MERK.sub("", tekst))).replace("\u2019", "'").lower()
    if re.search(r"[*\u2020\u2021\u00a7\u00b9\u00b2\u00b3\u2070-\u2079]|\(\w{1,2}\)", kaal):
        return False
    return all(w in taal.neutraal or w in extra for w in re.findall(r"[^\W\d_]+(?:['-][^\W\d_]+)*", kaal))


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


def _kolomkoppen(raster, koprijen):
    """De onderste gevulde kopcel benoemt de kolom."""
    return {k: _zonder_merk(t) for rij in raster[:koprijen] for k, t in rij.items()}


class _Kop(NamedTuple):
    """Alle kopcellen van een tabel. Niets daarvan valt weg voordat het is verklaard."""
    kolommen: dict   # kolom -> de kopteksten van boven naar beneden, met hun merken
    titels: list     # koppen over de hele tabel en boven de regelteksten
    hele_rij: set    # rijen die een tussenkop zijn en geen kolomkop


def _kop(raster, koprijen, gevuld, taal):
    """De koppen per kolom. Een kop zonder samengevoegde cel geldt ook voor de lege cellen ernaast.

    Naar rechts loopt elke kop door. Naar links alleen een kop die een deel kan aanwijzen, want hij kan
    midden boven zijn kolommen staan. Een kop die in de rij eronder doorloopt, benoemt alleen
    zijn eigen kolom. Pas een sluitende som bewijst daarna welke kolom het groepstotaal is.
    """
    hele_rij = {r for r, rij in enumerate(raster[:koprijen]) if rij and min(rij) == 0 and len(set(rij.values())) == 1}
    laatste = max((r for r in range(koprijen) if raster[r] and r not in hele_rij), default=-1)
    titels = [raster[r][0] for r in sorted(hele_rij) if r < laatste]
    kolommen = {k: [] for k in gevuld}
    for r, rij in enumerate(raster[:koprijen]):
        if r in hele_rij:
            continue
        if 0 in rij and 0 not in gevuld:
            titels.append(rij[0])
        for k in gevuld:
            links = max((c for c in rij if 0 < c <= k), default=None)
            rechts = min((c for c in rij if c > k), default=None)
            bron = links if links is not None else rechts
            if bron is None or (bron != k and r + 1 < koprijen and raster[r + 1].get(bron) == rij[bron]):
                continue
            if links is not None or not _neutraal(rij[bron], taal):
                kolommen[k].append(rij[bron])
    return _Kop(kolommen, titels, hele_rij)


def _kolomjaren(raster, koprijen, kop, titeljaar):
    """Per kolom het ene boekjaar uit de kolomkop. Zonder jaar in de koppen geldt de titel erboven."""
    jaren = {k: set().union(*map(_boekjaren, teksten)) for k, teksten in kop.kolommen.items()}
    if any(jaren.values()):
        return {k: next(iter(j)) for k, j in jaren.items() if len(j) == 1}
    # Een tabel die zelf andere jaren noemt, heeft geen jaar in haar titel.
    elders = set().union(*(_jaren(t) for rij in raster[koprijen:] for t in rij.values()))
    return dict.fromkeys(kop.kolommen, titeljaar) if titeljaar and elders <= {titeljaar} else {}


def _groepsbedrag(cellen, kop, enige, taal):
    """De enige bedragkolom van het jaar, of de kolom Total waarvan de andere kolommen de som bevestigen."""
    neutraal = [k for k in cellen if all(_neutraal(t, taal) for t in kop.kolommen[k])]
    if enige:
        return neutraal[0] if neutraal else None
    totalen = [k for k in neutraal if any(_zonder_merk(t).lower() in taal.totaal for t in kop.kolommen[k])]
    if len(totalen) != 1:
        return None
    totaal, = totalen
    delen = [v for k, v in cellen.items() if k != totaal]
    if abs(sum(delen) - cellen[totaal]) > stap(cellen.values()) * (len(delen) + 1) / 2:
        return None
    return totaal


def stap(bedragen):
    """De kleinste gedrukte eenheid van deze bedragen."""
    return min(Decimal(1).scaleb(b.as_tuple().exponent) for b in bedragen)


def _kopmerken(kop, jaren, gekozen, titels, voetnoten, taal):
    """Per boekjaar de merken uit de koppen die het gekozen bedrag raken; None als hun gevolg niet vaststaat."""
    merken = {jaar: [] for jaar in gekozen}
    for jaar, kolom in gekozen.items():
        if any(_MERK.search(t) for t in titels):
            merken[jaar].append(None)
        for k, teksten in kop.kolommen.items():
            for tekst in teksten:
                for merk in _MERK.findall(tekst):
                    if k == kolom:
                        # Dezelfde kop boven meer jaren bewijst niet bij welk jaar de voetnoot hoort.
                        onder = {jaren.get(c) for c, t in kop.kolommen.items() if tekst in t}
                        merken[jaar].append(merk if onder == {jaar} else None)
                    elif jaren.get(k) in (jaar, None):
                        # Een voetnoot bij een deelkolom raakt het totaal alleen als zij over deze last gaat.
                        uitleg = voetnoten.get(merk)
                        if not uitleg or any(taal.woorden[s].search(uitleg) for s in (
                                "afschrijving", "waardevermindering", "terugneming")):
                            merken[jaar].append(None)
    return merken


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


def _noten(rij, eerste, cellen, jaren, gekozen, kopmerken, voetnoten, valuta, macht):
    """Per boekjaar de voetnoot die aantoonbaar bij dat bedrag hoort.

    Een merk achter een bedrag hoort bij het jaar van dat bedrag. Een merk achter de tekst hoort alleen bij
    een jaar als de regel maar één jaar heeft; anders is voor elk jaar onbekend of de voetnoot geldt.
    """
    van_rij = {jaren.get(k) for k in cellen}
    merken = {jaar: list(lijst) for jaar, lijst in kopmerken.items()}
    for merk in _MERK.findall(rij[eerste]):
        for jaar in van_rij:
            merken.setdefault(jaar, []).append(merk if len(van_rij) == 1 else None)
    for k, tekst in rij.items():
        if k != eerste and (m := _MERK.fullmatch(tekst)) and rij.get(k - 1) != tekst:
            links = [c for c in cellen if c < k]
            eigen = {jaren.get(max(links))} if links else set()
            bewezen = eigen and jaren.get(k) in (None, *eigen)
            for jaar in eigen if bewezen else van_rij:
                merken.setdefault(jaar, []).append(m[1] if bewezen else None)
    noten = {}
    for jaar, lijst in merken.items():
        if not lijst:
            continue
        enig = lijst[0] if len(set(lijst)) == 1 else None
        uitleg = voetnoten.get(enig) if enig else None
        noten[jaar] = Noot(f"[{enig}] {uitleg}", _correctie(uitleg, valuta),
                           jaar in gekozen and _verdeelt(uitleg, cellen[gekozen[jaar]], macht, valuta)
                           ) if uitleg else Noot("", None)
    return noten


def _soort(tekst, kop, taal):
    kaal = _zonder_merk(tekst)
    soort = {s for s, woord in taal.woorden.items() if woord.search(kaal)}
    if taal.leaselast.fullmatch(kaal):
        soort.add("directe_leaselast")
    elif taal.jaarlast.fullmatch(kaal):
        soort.add("jaarlast")
        soort |= {s for s in ("afschrijving", "waardevermindering", "gebruiksrecht") if taal.woorden[s].search(kop)}
    if taal.apart.fullmatch(kaal):
        soort.add("apart")
    return frozenset(soort)


def _regels(raster, titeljaar, leasetabel, titel, voetnoten, taal):
    koprijen = _koppen(raster, taal)
    valuta, macht, eenheid = _eenheid(list(dict.fromkeys(t for rij in raster[:koprijen] for t in rij.values())))
    gevuld = {k for rij in raster for k, t in rij.items() if k != min(rij) and _bedrag(t, taal) is not None}
    kop = _kop(raster, koprijen, gevuld, taal)
    jaren = _kolomjaren(raster, koprijen, kop, titeljaar)
    regels, tussenkop, boven = [], "", [titel, *kop.titels]
    lasten = sum(bool(_soort(rij[min(rij)], "", taal) & {"afschrijving", "waardevermindering", "jaarlast"})
                 for rij in raster[koprijen:] if rij)
    for r, rij in enumerate(raster):
        if not rij or (r < koprijen and r not in kop.hele_rij):
            continue
        eerste = min(rij)
        tekst = rij[eerste]
        cellen = {k: b for k, t in rij.items() if k != eerste and (b := _bedrag(t, taal)) is not None}
        if _bedrag(tekst, taal) is not None:
            continue
        if not cellen:
            if eerste == 0:
                tussenkop = tekst
                boven.append(tekst)
            continue
        bedragen, gekozen = {}, {}
        # Een tussenkop met een eigen jaartal maakt het jaar van de kolom onzeker.
        if valuta and not _jaren(tussenkop):
            for jaar in {jaren[k] for k in cellen if k in jaren}:
                van_jaar = {k: b for k, b in cellen.items() if jaren.get(k) == jaar}
                kolom = _groepsbedrag(van_jaar, kop, sum(jaren.get(k) == jaar for k in gevuld) == 1, taal)
                if kolom is not None:
                    gekozen[jaar] = kolom
                    benoemd = _zonder_merk(kop.kolommen[kolom][-1]) if kop.kolommen[kolom] else ""
                    bedragen[jaar] = (van_jaar[kolom] * 10 ** macht, rij[kolom],
                                      benoemd if str(jaar) in benoemd else f"{jaar} \u00b7 {benoemd}")
        merken = _kopmerken(kop, jaren, gekozen, boven, voetnoten, taal)
        if lasten > 1:
            # Een voetnoot in de kop bewijst niet bij welke van meer lasten zij hoort.
            merken = {jaar: [None] * bool(lijst) for jaar, lijst in merken.items()}
        regels.append(Regel(tekst, tussenkop, _soort(tekst, tussenkop, taal), leasetabel,
                            not all(_neutraal(t, taal) for t in boven), bedragen, valuta, eenheid,
                            stap(cellen.values()) * 10 ** macht if valuta else None,
                            _noten(rij, eerste, cellen, jaren, gekozen, merken, voetnoten, valuta, macht)))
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


def _mutaties(raster, titeljaar, titel, taal):
    """Elke eindregel met een eigen kolom voor alleen afschrijvingen die in beide richtingen sluit.

    De kolommen lopen van begin- naar eindstand. Elke regel telt op tot het totaal. Zo zijn het totaal, de
    betekenis van de kolom en het aandeel van de gebruiksrechten bewezen en niet alleen benoemd.
    """
    koprijen = _koppen(raster, taal)
    valuta, macht, eenheid = _eenheid(list(dict.fromkeys(t for rij in raster[:koprijen] for t in rij.values())))
    kolommen = sorted({k for rij in raster for k, t in rij.items() if k != min(rij) and _bedrag(t, taal) is not None})
    kop = _kop(raster, koprijen, set(kolommen), taal)
    koppen = {k: teksten[-1] if teksten else "" for k, teksten in kop.kolommen.items()}
    soorten = {k: _soort(koppen[k], "", taal) for k in kolommen}
    last = [k for k in kolommen if {"jaarlast", "afschrijving"} <= soorten[k]]
    apart = any("waardevermindering" in s and "afschrijving" not in s for s in soorten.values())
    # Zonder eigen kolom voor waardeverminderingen kan de afschrijving die ook bevatten.
    if not valuta or len(kolommen) < 4 or len(last) != 1 or not apart or last[0] in (kolommen[0], kolommen[-1]):
        return
    kolom, = last

    def verklaard(tekst):
        return not _MERK.search(tekst) and _neutraal(tekst, taal, taal.activa)

    if not all(map(verklaard, (titel, *kop.titels, *kop.kolommen[kolom]))) or any(
            _MERK.search(t) for rij in raster[:koprijen] for t in rij.values()):
        return
    # De beginstand mag het slot van het vorige jaar noemen; de andere koppen bepalen het boekjaar.
    slotjaren = set().union(*(_boekjaren(t) for k in kolommen[1:] for t in kop.kolommen[k]), *map(_boekjaren, kop.titels))
    deeljaar, stapel = None, []
    for rij in raster[koprijen:]:
        if not rij:
            continue
        tekst = rij[min(rij)]
        waarden = [_bedrag(rij.get(k, "-"), taal) for k in kolommen]
        if set(rij.values()) == {tekst}:
            if _JAAR.fullmatch(tekst):
                deeljaar, stapel = int(tekst), []
            elif not verklaard(tekst):
                return
            continue
        if None in waarden or _MERK.search(" ".join(rij.values())):
            # Een onleesbare of geannoteerde regel maakt elk totaal erna onzeker.
            stapel.append(None)
            continue
        soort = _soort(tekst, "", taal)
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
    """Per tabel met bedragen: raster, jaar uit de titel, inleiding, korte titel erboven en voetnoten."""
    lezer = _Html()
    lezer.feed(html)
    lezer.close()
    delen = lezer.delen
    titeljaar, tussen, inleiding, titel, vorige_koppen = None, "", "", "", None
    # Tekst en tabel wisselen elkaar af; het laatste deel is altijd tekst.
    for i in range(1, len(delen), 2):
        raster = _raster(delen[i])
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
        koppen = {t for t in _kolomkoppen(raster, koprijen).values() if not _jaren(t) and not _SCHAALWOORD.search(t)}
        if tussen and not (_voetnoten(tussen) and koppen and koppen == vorige_koppen):
            inleiding = tussen
            regels = [t for t in map(_schoon, delen[i - 1].split("\n")) if t]
            # Een korte regel vlak boven de tabel is haar titel; een langere zin leidt haar in.
            titel = regels[-1] if regels and len(regels[-1]) <= 60 else ""
        yield raster, titeljaar, inleiding, titel, _voetnoten(delen[i + 1])
        titeljaar, tussen, vorige_koppen = None, "", koppen


def _taal(code):
    return TALEN.get((code or "").lower().partition("-")[0])


def tabellen(html, taalcode):
    """De regels per tabel van een tekstblok, in de volgorde van de publicatie. Een onbekende taal geeft niets."""
    if not (taal := _taal(taalcode)):
        return []
    return [_regels(raster, titeljaar, bool(taal.woorden["gebruiksrecht"].search(_laatste_zin(inleiding))),
                    titel, noten, taal) for raster, titeljaar, inleiding, titel, noten in _lees(html, taal)]


def mutatiestaten(html, taalcode):
    """De sluitende mutatiestaten van een tekstblok."""
    if not (taal := _taal(taalcode)):
        return []
    return [m for raster, titeljaar, _, titel, _ in _lees(html, taal)
            for m in _mutaties(raster, titeljaar, titel, taal)]


def _laatste_zin(tekst):
    """De zin die een tabel inleidt; eerdere zinnen kunnen over iets anders gaan."""
    return re.split(r"(?<=[.!?])\s", tekst)[-1]
