"""Wat een bank in haar toelichtingen zelf aanwijst: de teller van de gewone winst per aandeel en het deel van het eigen
vermogen dat een ander instrument is dan een gewoon aandeel.

De teller telt alleen in drie vormen: een regel die zelf de gewone winst heet, naast het aantal en de winst per aandeel; de
regel met de winst die de verklaring bij de berekening als teller noemt; of het subtotaal na precies de aanpassingen die de
verklaring noemt. Een passend getal wijst nooit iets aan. Elke andere vorm geeft geen bedrag, met de reden.
Of een bedrag aansluit op de XBRL-feiten, beslist `normalisatie/toelichtingsbewijs.py`.
"""

import re
from decimal import Decimal
from typing import NamedTuple

from .toelichting import _JAAR, _MOMENT, _VALUTA, _delen, _los, _op, _raster, _schoon, _valutacode


class _Taal(NamedTuple):
    """Hoe een bank in deze taal getallen schrijft en de berekening benoemt, zoals een publicatie het heeft laten zien."""
    duizend: str
    decimaal: str
    schaal: dict              # schaalwoord -> macht van tien
    noot: str                 # verwijzing naar een noot in een regel
    titel: str                # titel over de hele breedte van de tabel
    moederwinst: str          # de winst van de aandeelhouders van de moeder, in een regel of verklaring
    verklaring: str           # de zin met de berekening: `winst` en zo nodig `aanpassing`
    gewogen: str              # het gewogen gemiddelde aantal aandelen vóór verwatering
    per_aandeel: str          # de gewone winst per aandeel
    winstwoord: str           # een zin over winst; de winst per aandeel zelf telt niet
    tellernaam: str           # woorden die de winst voor gewone aandeelhouders noemen, in een regel of zin
    klasse: str               # een soort aandelen met mogelijk eigen winstrechten
    gewone_winst: str | None = None   # de regel die zelf de teller is
    kolommen: dict | None = None      # soort kolom -> haar kop
    verschil: str | None = None       # de zin die een vergoeding op andere instrumenten uitsluit
    ander_instrument: str | None = None
    vermogen: str | None = None       # het totaal voor de aandeelhouders van de moeder


_LOSS = r"(?: ?/? ?\(?loss\)?)?"
_ANDER = r"(?:additional tier 1|AT1)(?: \(AT1\))?"
_TALEN = {
    "en": _Taal(
        ",", ".", {"thousand": 3, "thousands": 3, "m": 6, "mn": 6, "mln": 6, "million": 6, "millions": 6, "bn": 9, "billion": 9, "billions": 9}, r"(?:see )?notes? \d+",
        r"(?:basic )?earnings per (?:ordinary )?share",
        rf"(?:the )?(?:net )?(?:profit|earnings){_LOSS}(?: for the (?:year|period))? attributable to (?:the )?"
        r"(?:(?:owners|shareholders|equity holders) of the )?(?:parent(?: company)?|group)",
        rf"\bBasic earnings{_LOSS} per (?:ordinary )?share (?:is|are) calculated by dividing (?P<winst>[^.]+?)"
        r"(?:, adjusted by (?P<aanpassing>[^.]+?))?,? by the weighted average number of (?:ordinary )?shares\b[^.]*\.",
        r"(?:weighted )?average number of (?:ordinary )?shares(?: outstanding)?(?: during the period)?",
        rf"basic earnings{_LOSS} per (?:ordinary )?share",
        rf"\b(?:profit|earnings|net (?:result|income)|numerator)\b(?!{_LOSS} per)",
        rf"\bbasic earnings\b(?!{_LOSS} per)|\bnumerator\b"
        r"|\b(?:profit|earnings|result|income)\b.*\b(?:(?:ordinary|common) (?:share|stock|equity ?)holders|holders of ordinary shares)\b",
        r"\bclass(?:es)? (?:[A-Z]\b|of (?:ordinary )?shares)|\b[A-Z][- ](?:ordinary )?shares?\b",
        rf"basic earnings{_LOSS}",
        {"bedrag": rf"amount|(?:net )?(?:profit|earnings){_LOSS}(?: for the (?:year|period))?",
         "per_aandeel": r"(?:earnings )?per (?:ordinary )?share"},
        rf"[^.]*\b(?:earnings|profit)\b[^.]*\bexcluding\b[^.]*\bpayments? (?:to holders of|on) {_ANDER}[^.]*\.",
        rf"{_ANDER}(?: capital)?(?: (?:securities|instruments))?",
        r"(?:total )?(?:equity attributable to (?:the )?(?:owners|shareholders|equity holders) of the parent(?: company)?"
        r"|shareholders['\u2019]? equity(?: \(parent\))?)"),
    "sv": _Taal(
        " ", ",", {"tusen": 3, "mn": 6, "miljon": 6, "miljoner": 6, "md": 9, "miljard": 9, "miljarder": 9}, r"(?:se )?not \w+",
        r"resultat per aktie",
        r"(?:årets )?resultat(?:et)? hänförligt till aktieägar(?:e|na) i .+",
        r"\bResultat per aktie före utspädning beräknas som (?P<winst>[^.]+?)(?P<aanpassing>(?!))? dividerat med "
        r"vägt genomsnittligt antal utestående (?:stam)?aktier\b[^.]*\.",
        r"vägt genomsnittligt antal utestående (?:stam)?aktier före utspädning",
        r"resultat per aktie före utspädning", r"\b(?:resultat|vinst)(?:et|en)?\b(?! per)",
        r"\b(?:resultat|vinst)(?:et|en)?\b.*\b(?:stamaktieägare|innehavare av stamaktier)", r"\b[A-Z]-aktier?\b|\baktieslag"),
    "es": _Taal(
        ".", ",", {"mil": 3, "miles": 3, "millón": 6, "millones": 6}, r"(?:véase )?nota \d+",
        r"beneficio básico por acción",
        r"(?:el )?resultado(?: neto)? atribuido (?:al grupo|a los propietarios de la dominante)(?: en un periodo)?",
        r"\bEl beneficio básico por acción se determina dividiendo (?P<winst>[^.]+?)(?:, ajustado por (?P<aanpassing>[^.]+?))?"
        r",? entre el número medio ponderado de (?:las )?acciones\b[^.]*\.",
        r"número medio ponderado de acciones(?: ordinarias)? en circulación",
        r"beneficio(?: \(pérdida\))? básico por acción", r"\b(?:beneficio|resultado|ganancias)\b(?! (?:\w+ )?por)",
        r"\b(?:beneficio|resultado|ganancias)\b.*\b(?:accionistas ordinarios|tenedores de acciones ordinarias)\b",
        r"\bclases? (?:[A-Z]\b|de acciones)|\bacciones (?:de )?(?:la )?clase\b"),
}
_VULWOORDEN = {"of", "and", "the", "de", "y", "och"}
_NIHIL = {"-", "\u2013", "\u2014"}


class Bedrag(NamedTuple):
    waarde: Decimal    # in hele eenheden
    stap: Decimal      # de kleinste gedrukte eenheid, in hele eenheden
    gedrukt: str
    regel: str
    kolom: str

    def past(self, waarde, marge):
        """Of dit hetzelfde bedrag kan zijn als `waarde`, afgerond op `marge`. Twee afrondingen van één bedrag liggen nooit een
        volle stap uit elkaar: 2.035 en 2.036 miljoen spreken elkaar tegen."""
        verschil, ruimte = abs(self.waarde - waarde), self.stap / 2 + marge
        return verschil < ruimte or (verschil == ruimte and not (self.stap and marge))


class Teller(NamedTuple):
    winst: Bedrag
    aantal: Bedrag
    per_aandeel: Bedrag
    aanwijzing: str    # wat deze regel als teller aanwijst
    aanpassingen: list = []   # de regels tussen de moederwinst en de teller


class Winsttoelichting(NamedTuple):
    """Alle tellers en moederwinsten van het boekjaar in één tekstblok, of de reden waarom het geen uitsluitsel geeft."""
    tellers: list
    moederwinst: list
    verschil: str | None   # de zin die verklaart wat er van de moederwinst af is
    reden: str | None


class Instrument(NamedTuple):
    bedrag: Bedrag
    totaal: Bedrag


class Vermogenstoelichting(NamedTuple):
    """De andere instrumenten binnen een sluitende optelling, elke andere stand van zo'n instrument op de balansdatum, en of
    alles wat er een noemt te lezen is."""
    instrumenten: list
    genoemd: list
    leesbaar: bool


class _Rij(NamedTuple):
    tekst: str       # zoals gedrukt, met de regel erboven waar zij doorloopt
    naam: str        # zonder merken, eenheid en nootverwijzing
    kop: str         # het laatste tussenkopje
    cellen: dict


def _taal(code):
    return _TALEN.get((code or "").lower().partition("-")[0])


def _past(patroon, tekst):
    return bool(patroon and re.fullmatch(patroon, tekst, re.I))


def _lopend(tekst):
    """Een regel met een afgebroken woord leest door."""
    return re.sub(r"(?<=[^\W\d_])- (?=[^\W\d_])", "", _schoon(tekst))


def _getal(tekst, taal):
    """(waarde, stap) van een gedrukt getal, of None. Een los jaartal is geen getal."""
    if tekst in _NIHIL:
        return Decimal(0), Decimal(0)
    kaal = re.sub(r"(?<=\() | (?=\))", "", tekst)
    m = re.fullmatch(rf"(?P<open>\()?(?P<min>[-\u2212\u2013])?(?P<heel>[1-9]\d{{0,2}}(?:{re.escape(taal.duizend)}\d{{3}})+|\d{{1,3}})"
                     rf"(?:{re.escape(taal.decimaal)}(?P<deel>\d+))?(?P<dicht>\))?", kaal)
    if not m or bool(m["open"]) != bool(m["dicht"]) or (m["open"] and m["min"]):
        return None
    deel = m["deel"] or ""
    waarde = Decimal(m["heel"].replace(taal.duizend, "") + (f".{deel}" if deel else ""))
    return -waarde if m["open"] or m["min"] else waarde, Decimal(1).scaleb(-len(deel))


def _schaalwoorden(taal):
    return r"\b(?:" + "|".join(sorted(taal.schaal, key=len, reverse=True)) + r")\b"


def _machten(teksten, taal):
    """De machten van tien die deze teksten noemen; twee schaalwoorden samen, zoals `miles de millones`, zijn niet eenduidig."""
    woorden = [w.lower() for t in teksten for w in re.findall(_schaalwoorden(taal), t, re.I)]
    return {taal.schaal[w] for w in woorden}


def _zonder_eenheid(tekst, taal):
    """De naam van een regel of kolom zonder voetnootmerk, eenheid en verwijzing naar een noot."""
    deel = rf"(?:in|of|de|{_VALUTA.pattern}|{_schaalwoorden(taal)}|{taal.noot})"
    uit = re.sub(rf"\(\s*(?:{deel}\s*)+\)|,\s*(?:{deel}\s*)+$|^in\s+(?:{deel}\s*)+$", " ", _los(tekst)[0], flags=re.I)
    return re.sub(r"\s+", " ", uit).strip(" ,:")


def _schaal(bronnen, taal):
    """De macht van tien uit de eerste bron die een schaal noemt; zonder schaal hele eenheden, None als zij niet eenduidig is."""
    for teksten in bronnen:
        if machten := _machten(teksten, taal):
            return machten.pop() if len(machten) == 1 else None
    return 0


class _Tabel:
    """Eén tabel met de kolommen van het boekjaar."""

    def __init__(self, raster, taal, hoort_bij):
        self.taal = taal
        eerste = next((r for r, rij in enumerate(raster) if any(_getal(t, taal) for k, t in rij.items() if k)), len(raster))
        # Een regel met alleen een naam onder de laatste kolomkop hoort al bij de cijfers eronder.
        koprijen = max((r + 1 for r, rij in enumerate(raster[:eerste]) if any(rij)), default=0)
        kop = [rij for rij in raster[:koprijen] if rij]
        # Een titel loopt over de hele breedte, ook boven de regelnamen.
        self.titels = [_zonder_eenheid(rij[0], taal) for rij in kop if 0 in rij and len(set(rij.values())) == 1]
        kolomkop = [rij for rij in kop if not (0 in rij and len(set(rij.values())) == 1)]
        self.hoek = [rij[0] for rij in kop if 0 in rij]
        self.kolommen = {}
        for k in sorted({k for rij in raster for k in rij if k}):
            teksten = [rij[k] for rij in kolomkop if k in rij]
            if hoort_bij(teksten):
                self.kolommen[k] = teksten
        self.rijen = list(self._rijen(raster[koprijen:]))
        self.valuta = {_valutacode(m) for rij in raster for t in rij.values() for m in _VALUTA.findall(t)}

    def _rijen(self, raster):
        kop, vorige, loopt_door = "", "", []
        for rij in raster:
            tekst, cellen = rij.get(0, ""), {k: t for k, t in rij.items() if k}
            if not cellen:
                # Een tussenkopje eindigt op een dubbele punt; een andere regel zonder cijfers loopt door op de volgende.
                if tekst.endswith(":"):
                    kop, loopt_door = tekst, []
                    yield _Rij(tekst, "", kop, {})
                elif tekst:
                    loopt_door.append(tekst)
                continue
            if tekst and set(cellen.values()) == {tekst}:
                continue
            geheel = " ".join([*loopt_door, tekst]).strip()
            loopt_door = []
            # Een regel zonder naam heeft de eenheid van de laatste regel erboven die er een noemt.
            yield _Rij(geheel, _zonder_eenheid(geheel, self.taal), kop if geheel else vorige, cellen)
            vorige = geheel if _machten([geheel], self.taal) else vorige

    def soort(self, k):
        """Wat de koppen boven een kolom zeggen, van onder naar boven gelezen: een samengevoegde cel kan te ver doorlopen."""
        tekst, soorten = "", {**(self.taal.kolommen or {}), "aantal": self.taal.gewogen}
        for deel in reversed(self.kolommen[k]):
            deel = _zonder_eenheid(_JAAR.sub("", _MOMENT.sub("", deel)), self.taal)
            tekst = f"{deel} {tekst}".strip()
            if gevonden := next((s for s, patroon in soorten.items() if deel and _past(patroon, tekst)), None):
                return gevonden
        return "onbekend" if tekst else None

    def bedrag(self, rij, soort=None, *, per_aandeel=False):
        """Het ene bedrag van deze regel in de kolommen van deze soort, of None. Een bedrag per aandeel heeft geen schaal."""
        plekken = [k for k in self.kolommen if self.soort(k) == soort and k in rij.cellen]
        if len({rij.cellen[k] for k in plekken}) != 1 or not (gelezen := _getal(rij.cellen[plekken[0]], self.taal)):
            return None
        k = plekken[0]
        macht = 0 if per_aandeel else _schaal(([rij.tekst], self.kolommen[k], [rij.kop], self.hoek), self.taal)
        if macht is None:
            return None
        waarde, stap = gelezen
        return Bedrag(waarde.scaleb(macht), stap.scaleb(macht), rij.cellen[k], rij.tekst, " · ".join(dict.fromkeys(self.kolommen[k])))


def _naast_elkaar(tabel):
    """De teller als regel die zelf de gewone winst heet, met aantal en winst per aandeel in eigen kolommen."""
    for rij in tabel.rijen:
        if _past(tabel.taal.gewone_winst, rij.naam):
            delen = [tabel.bedrag(rij, s, per_aandeel=s == "per_aandeel") for s in ("bedrag", "aantal", "per_aandeel")]
            yield Teller(*delen, f"De regel \u201c{rij.tekst}\u201d noemt dit bedrag naast het gewogen aantal en de winst per aandeel.") \
                if None not in delen else None


def _dekt(aanpassing, naam):
    """Of de verklaring elk inhoudswoord van deze regel noemt."""
    genoemd = set(re.findall(r"\w+", aanpassing.lower()))
    woorden = set(re.findall(r"\w+", naam.lower())) - _VULWOORDEN
    return bool(woorden) and woorden <= genoemd


def _onder_elkaar(tabel, verklaring):
    """(teller of None, moederwinst of None, of de tabel zichzelf tegenspreekt). De verklaring wijst de teller aan: de
    moederwinst zelf, of het subtotaal na de aanpassingen die zij noemt."""
    taal, rijen = tabel.taal, tabel.rijen
    begin = [i for i, rij in enumerate(rijen) if _past(taal.moederwinst, rij.naam)]
    if len(begin) != 1:
        return None, None, False
    winst = tabel.bedrag(rijen[begin[0]])
    if winst is None:
        return None, None, True
    # Tot het volgende kopje of het aantal aandelen staat wat er bij of af gaat.
    aanpassingen, subtotaal = [], None
    for rij in rijen[begin[0] + 1:]:
        if not rij.cellen or _past(taal.gewogen, rij.naam):
            break
        bedrag = tabel.bedrag(rij)
        if bedrag is None:
            return None, winst, True
        if not rij.naam:
            subtotaal = bedrag
            break
        aanpassingen.append((rij.naam, bedrag))
    if subtotaal:
        som = winst.waarde + sum(b.waarde for _, b in aanpassingen)
        if abs(som - subtotaal.waarde) > winst.stap * (len(aanpassingen) + 2) / 2:
            return None, winst, True
    per_aandeel = [b for rij in rijen if _past(taal.per_aandeel, rij.naam) and (b := tabel.bedrag(rij, per_aandeel=True))]
    aantal = [b for rij in rijen if _past(taal.gewogen, rij.naam) and (b := tabel.bedrag(rij))]
    if len(per_aandeel) != 1 or len(aantal) != 1 or not verklaring or not _past(taal.moederwinst, verklaring["winst"]):
        return None, winst, False
    aanpassing = verklaring["aanpassing"]
    if aanpassing and subtotaal and aanpassingen and all(_dekt(aanpassing, naam) for naam, _ in aanpassingen):
        namen = " en ".join(f"\u2018{naam}\u2019" for naam, _ in aanpassingen)
        teller = subtotaal._replace(regel=f"Subtotaal na {namen}")
    elif not aanpassing and not aanpassingen and not subtotaal:
        teller = winst
    else:
        return None, winst, False
    return Teller(teller, *aantal, *per_aandeel, verklaring[0], [b for _, b in aanpassingen]), winst, False


def _zinnen(teksten):
    """Alle zinnen van het tekstblok, ook die in een cel of voetnoot."""
    for tekst in dict.fromkeys(teksten):
        yield from re.split(r"(?<=[.!?])\s", tekst)


def _geldbedragen(zin, taal, valuta):
    """Elk getal in deze zin met een valuta of schaalwoord erbij; None als het in een andere valuta staat."""
    getal = rf"\d{{1,3}}(?:{re.escape(taal.duizend)}\d{{3}})*(?:{re.escape(taal.decimaal)}\d+)?"
    munt, schaal = rf"(?:{_VALUTA.pattern})", "|".join(sorted(taal.schaal, key=len, reverse=True))
    for m in re.finditer(rf"(?P<voor>{munt})?\s?(?<![\d.,])(?P<getal>{getal})(?![\d%])(?:\s?(?P<schaal>(?i:{schaal}))\b)?"
                         rf"(?:\s(?:of |de )?(?P<na>{munt}))?", zin):
        gelezen, munten = _getal(m["getal"], taal), {_valutacode(v) for v in (m["voor"], m["na"]) if v}
        if gelezen and (m["schaal"] or munten):
            macht = taal.schaal[m["schaal"].lower()] if m["schaal"] else 0
            yield Bedrag(*(x.scaleb(macht) for x in gelezen), m[0].strip(), zin, "") if munten <= {valuta} else None


def _spreekt_tegen(bedrag, bekend):
    return bedrag is None or not any(b.past(teken * bedrag.waarde, bedrag.stap / 2) for b in bekend for teken in (1, -1))


def _genoemd(rasters, taal, noemt, hoort_bij, gedateerd, valuta):
    """Elk tabelbedrag waarvan de regel het begrip noemt, voor de gevraagde periode; None waar het niet te lezen is. Een tabel
    zonder periode in haar koppen telt mee: zij kan hetzelfde bedrag bedoelen."""
    for raster in rasters:
        tabel = _Tabel(raster, taal, hoort_bij)
        if not tabel.kolommen:
            tabel = _Tabel(raster, taal, lambda koppen: True)
            if any(gedateerd(t) for koppen in tabel.kolommen.values() for t in koppen):
                continue
        for rij in tabel.rijen:
            if noemt(rij) and (soorten := {tabel.soort(k) for k in tabel.kolommen if k in rij.cellen} - {"aantal", "per_aandeel"}):
                for soort in soorten:
                    yield tabel.bedrag(rij, soort) if tabel.valuta <= {valuta} else None


def winst(html, taalcode, jaar, valuta):
    """Wat de toelichting op de winst per aandeel over boekjaar `jaar` aanwijst."""
    def geen(reden, moederwinst=(), tellers=()):
        return Winsttoelichting(list(tellers), list(moederwinst), None, reden)

    if not (taal := _taal(taalcode)):
        return geen("AIMM leest de taal van de toelichting op de winst per aandeel niet.")
    delen = _delen(html)
    rasters = [_raster(d) for d in delen[1::2]]
    teksten = [t for d in delen[::2] if (t := _lopend(d))] + [t for raster in rasters for rij in raster for t in rij.values()]
    verklaringen = [m for t in dict.fromkeys(teksten) for m in re.finditer(taal.verklaring, t, re.I)]
    # Twee verschillende verklaringen wijzen niets eenduidig aan.
    verklaring = verklaringen[0] if len({(m["winst"], m["aanpassing"]) for m in verklaringen}) == 1 else None
    tabellen = [t for raster in rasters if (t := _Tabel(raster, taal, lambda koppen: _jaren(koppen) == {jaar})).kolommen]
    if not tabellen:
        return geen("De toelichting op de winst per aandeel is niet als tabel met dit boekjaar te lezen.")
    if re.search(taal.klasse, " \n ".join([*teksten, *(r.tekst for t in tabellen for r in t.rijen)])):
        return geen("De toelichting op de winst per aandeel noemt soorten aandelen met mogelijk eigen winstrechten.")
    tellers, moederwinst, bekend, onleesbaar = [], [], [], False
    for tabel in tabellen:
        if tabel.valuta != {valuta} or any(t and not _past(taal.titel, t) for t in tabel.titels):
            onleesbaar = True
            continue
        if taal.gewone_winst:
            gelezen = list(_naast_elkaar(tabel))
            tellers += filter(None, gelezen)
            onleesbaar |= None in gelezen
        teller, moeder, strijdig = _onder_elkaar(tabel, verklaring)
        tellers += [teller] if teller else []
        moederwinst += [moeder] if moeder else []
        onleesbaar |= strijdig
        bekend += [b for rij in tabel.rijen for s in (None, "bedrag") if rij.cellen and (b := tabel.bedrag(rij, s))]
    if onleesbaar:
        return geen("Een tabel in de toelichting op de winst per aandeel is niet eenduidig te lezen of sluit niet.", moederwinst, tellers)
    if not tellers:
        return geen("De toelichting op de winst per aandeel wijst geen bedrag eenduidig als teller aan.", moederwinst)

    # Wie dezelfde winst noemt, moet hetzelfde bedrag noemen; een regel met een andere betekenis zegt niets over de teller.
    def noemt_teller(rij):
        jaren = _jaren([rij.tekst])
        return (not jaren or jaar in jaren) and any(
            m.end() > len(rij.kop) for m in re.finditer(taal.tellernaam, f"{rij.kop} {rij.naam}", re.I))

    winsten = [t.winst for t in tellers]
    if any(_spreekt_tegen(b, winsten) for b in _genoemd(rasters, taal, noemt_teller, lambda koppen: _jaren(koppen) == {jaar},
                                                       _JAAR.search, valuta)):
        return geen("Een andere tabel in de toelichting op de winst per aandeel noemt een ander of onleesbaar bedrag voor dezelfde winst.",
                    moederwinst, tellers)
    per_aandeel = [t.per_aandeel for t in tellers]
    for zin in _zinnen(teksten):
        if re.search(taal.winstwoord, zin, re.I):
            toegestaan = winsten if re.search(taal.tellernaam, zin, re.I) else bekend
            if any(_spreekt_tegen(b, [*toegestaan, *per_aandeel]) for b in _geldbedragen(zin, taal, valuta)):
                return geen(f"De toelichting op de winst per aandeel noemt ook een ander winstbedrag: \u201c{zin}\u201d", moederwinst, tellers)
    verschil = next((m[0].strip() for t in teksten if taal.verschil and (m := re.search(taal.verschil, t, re.I))), None)
    return Winsttoelichting(tellers, moederwinst, verschil, None)


def _jaren(koppen):
    return {int(j) for t in koppen for j in _JAAR.findall(t)}


def andere_instrumenten(html, taalcode, eind, valuta):
    """De regels die op de balansdatum zelf een ander instrument dan een gewoon aandeel noemen, elk binnen een optelling die
    sluit op het eigen vermogen van de aandeelhouders, met elke andere stand die hetzelfde tekstblok ervan noemt."""
    taal, uit = _taal(taalcode), []
    if not taal or not taal.ander_instrument:
        return Vermogenstoelichting([], [], False)

    def op_balansdatum(koppen):
        momenten = [m for t in koppen for m in _MOMENT.finditer(t)]
        return bool(momenten) and all(_op(m, eind) for m in momenten)

    def noemt(rij):
        return _past(taal.ander_instrument, _zonder_eenheid(_MOMENT.sub("", rij.naam), taal)) and (
            op_balansdatum([rij.tekst]) or not _MOMENT.search(rij.tekst))

    delen = _delen(html)
    rasters = [_raster(d) for d in delen[1::2]]
    genoemd = list(_genoemd(rasters, taal, noemt, op_balansdatum, _MOMENT.search, valuta))
    teksten = [*map(_lopend, delen[::2]), *(t for raster in rasters for rij in raster for t in rij.values())]
    genoemd += [b for zin in _zinnen(teksten) if re.search(taal.ander_instrument, zin, re.I) and op_balansdatum([zin])
                for b in _geldbedragen(zin, taal, valuta)]
    if None in genoemd:
        return Vermogenstoelichting([], [], False)
    for raster in rasters:
        tabel = _Tabel(raster, taal, op_balansdatum)
        plek = next((i for i, rij in enumerate(tabel.rijen) if _past(taal.vermogen, rij.naam)), None)
        if plek is None or not any(_past(taal.ander_instrument, rij.naam) for rij in tabel.rijen[:plek]):
            continue
        rijen = [rij for rij in tabel.rijen[:plek + 1] if rij.cellen.keys() & tabel.kolommen.keys()]
        bedragen = [tabel.bedrag(rij) for rij in rijen]
        if None in bedragen or len(bedragen) < 2:
            return Vermogenstoelichting([], genoemd, False)
        *onderdelen, totaal = bedragen
        gevonden = [b for b, rij in zip(onderdelen, rijen) if _past(taal.ander_instrument, rij.naam)]
        # Staat hetzelfde bedrag op een tweede regel, dan is niet zeker welk XBRL-onderdeel deze regel is.
        if (abs(sum(b.waarde for b in onderdelen) - totaal.waarde) > totaal.stap * (len(onderdelen) + 1) / 2
                or any(sum(b.waarde == g.waarde for b in onderdelen) > 1 for g in gevonden)):
            return Vermogenstoelichting([], genoemd, False)
        uit += [Instrument(b, totaal) for b in gevonden]
    return Vermogenstoelichting(uit, genoemd, True)
