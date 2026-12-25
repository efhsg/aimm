"""Passages over klant en concurrentie uit de tekst van een jaarverslag, elk met haar vindplaats.

De lezer kent alleen de opmaak: bladzijden, regels en koppen. Een algemene woordenlijst in de talen van de verslagen rangschikt
zinnen; geen regel hoort bij één onderneming. De selectie is niet volledig en is bronmateriaal voor een gesprek, nooit invoer voor
een berekening.
"""

import re
from bisect import bisect
from collections import Counter
from html import unescape
from typing import NamedTuple
from urllib.parse import quote
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as Zlibfout

from .esef import _Pakket
from .xbrl import dei_namespace

_X = "{http://www.w3.org/1999/xhtml}"
_I = "{http://www.xbrl.org/2003/instance}"
_MAX = 512 * 1024 * 1024
_PER_ONDERWERP, _HEEL, _VENSTER, _CONTEXT = 6, 1800, 1200, 700
_BEELD = re.compile(rb"base64,[A-Za-z0-9+/=\s]+")

_BLOK = {"div", "p", "td", "th", "tr", "table", "li", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "br", "section"}
_KLASSE = re.compile(r"\.([\w-]+)(?::[\w-]+)?\s*$")
# Een andere eenheid, zoals vw, is met deze niet te vergelijken en zegt dus niets.
_MAAT = re.compile(r"font-size\s*:\s*([\d.]+)(px|pt|em|rem|%)(?![a-z])", re.I)
_DIKTE = re.compile(r"font-weight\s*:\s*(\w+)")
_LETTER = re.compile(r"font-family\s*:\s*([^;]+)")
_VET = re.compile(r"bold|black|heavy|semibd|demi", re.I)
_VASTE_MAAT = re.compile(r"(?:^|[;\s])width\s*:.*(?:^|[;\s])height\s*:\s*\d|(?:^|[;\s])height\s*:\s*\d.*(?:^|[;\s])width\s*:", re.S)
_EINDE = re.compile(r"[.!?…:;][\"”’»)]*$")
_HELE_ZIN = re.compile(r"[.!?][\"”’»)]*$")
_BEGIN = re.compile(r"[\"“‘«(]?[A-ZÀ-ÖØ-Þ0-9€$£•]")
# "U.S. Food" en "No. 4" zijn geen zinseinde.
_AFKORTING, _VOOR_GETAL = re.compile(r"\b[A-Z][a-z]{0,2}\.$"), re.compile(r"\b[^\W\d_]{1,4}\.$")
# Een grens tussen twee elementen waarvan niet vaststaat dat de tekst erover doorloopt, zoals bij een verhoogd cijfer achter een getal.
_NAAD = "\ue000"
_PLEK = re.compile(r"vertical-align\s*:\s*(?!baseline|inherit|initial)[^;]+|(?:^|(?<=[;\s]))(?:top|bottom)\s*:[^;]+"
                   r"|font-size\s*:\s*[\d.]+(?!px|pt|em|rem|%|[\d.])[^;]*", re.I)
_TEKEN = re.compile(r"[(\[]?(?:\d{1,3}|[*†‡§#]{1,3}|[a-z]|\d{1,2}(?:[,;]\d{1,2})+)[)\]]?[,.;]?")
_NOOT = re.compile(r"(?<=\w)[%\"”’)]*\s?[*†‡]|(?<![ckm]m)(?<!\bm)[⁰¹²³⁴-⁹]|\((?:[a-z]|\d{1,3})\)")
_ZIN = re.compile(r"(?<=[.!?])\s+(?=[\"“‘«(]?[A-ZÀ-ÖØ-Þ0-9•])")
_WOORD = re.compile(r"[^\W\d_]{2,}")


def _woorden(*delen):
    return re.compile(r"\b(?:" + "|".join(delen) + r")\b", re.I)


_KLANT = _woorden(r"customers?", r"consumers?", r"shoppers?", r"clients?", r"buyers?", r"subscribers?", r"members?", r"memberships?", r"guests?",
                  r"\w*klant(?:en)?", r"consument(?:en)?", r"afnemers?", r"abonnees?", r"client(?:èle|e|es)", r"consommateurs?", r"acheteurs?", r"abonnés?",
                  r"consumidor(?:es)?", r"clientes", r"kunden?", r"verbraucher\w*")
_GEDRAG = _woorden(r"loyal\w*", r"retention", r"retain\w*", r"churn", r"repeat (?:business|purchas\w*|customers?)", r"renewals?", r"switch(?:ing|ed)?",
                   r"satisf(?:action|ied)", r"net promoter\w*", r"NPS", r"penetration", r"market shares?", r"brand (?:preference|power|strength)",
                   r"trouw\w*", r"behoud", r"overstap\w*", r"tevreden\w*", r"marktaande\w+", r"fid[ée]li\w+", r"satisfaction", r"parts? de marché",
                   r"satisfacción", r"retenci[oó]n", r"cuotas? de mercado", r"kundenbindung", r"treue", r"zufrieden\w*", r"marktanteile?")
_BEHOEFTE = _woorden(r"needs", r"prefer(?:ence|ences|red)?", r"expectations?", r"behaviou?rs?", r"willing\w*", r"value proposition", r"demand", r"choose",
                     r"voorkeur\w*", r"behoeften?", r"verwachtingen", r"kie(?:st|zen)", r"attentes", r"besoins", r"préf[ée]r\w+", r"comportements?",
                     r"choisi\w*", r"necesidades", r"expectativas", r"preferencias?", r"bedürfnisse?", r"erwartungen")
_CONCURRENTIE = _woorden(r"compet(?:e|es|ed|ing|itors?|ition)", r"competitive (?:pressures?|environment|position\w*|markets?|landscape|risks?|forces|dynamics|advantages?)",
                         r"(?:highly|increasingly|more) competitive", r"rivals?", r"new entrants?", r"substitutes?", r"market shares?", r"concurren\w+",
                         r"marktaande\w+", r"parts? de marché", r"competidores", r"competencia", r"cuotas? de mercado", r"wettbewerb\w*", r"konkurren\w+",
                         r"marktanteile?")
_PRIJS = _woorden(r"pric(?:e|es|ing)", r"affordab\w+", r"discount\w*", r"prijs\w*", r"prijzen", r"korting\w*", r"prix", r"tarif\w*", r"precios?", r"preise?")
_DRUK = _woorden(r"pressures?", r"intens\w+", r"aggressive\w*", r"los(?:e|s|ing)", r"threat\w*", r"erode\w*", r"declin\w+", r"market shares?",
                 r"druk", r"verlie(?:s|zen)", r"pression", r"pertes?", r"perdre", r"presión", r"pérdida", r"druck", r"verlust")
# Beloning, personeel, mededingingsrecht, waardering en voorbehouden gebruiken dezelfde woorden in een andere betekenis.
_ANDERS = _woorden(r"remunerat\w+", r"salar\w+", r"compensation", r"incentives?", r"bonus\w*", r"scorecard", r"employees?", r"talents?", r"workforce", r"recruit\w*",
                   r"antitrust", r"anti-?competitive", r"competition (?:law|authorit|act|rules)\w*", r"competition and markets authority", r"unfair", r"auditors?",
                   r"peer group", r"directors?", r"bribery", r"corruption", r"receivables?", r"IFRS", r"goodwill", r"fair value", r"credit risk", r"forward-looking",
                   r"cautionary", r"disclaimers?", r"non-concurrence", r"(?:pleine|due) concurrence", r"concurrent(?:ly| with)", r"payout", r"share awards?", r"performance (?:measures?|shares?|conditions?)", r"beloning\w*", r"medewerkers?", r"personeel", r"mededinging\w*", r"rémunér\w+", r"collaborateurs",
                   r"droit de la concurrence", r"retribuci\w+", r"remuneraci\w+", r"emplead\w+", r"Comisi[oó]n Nacional", r"Comisi[oó]n Federal",
                   r"defensa de la competencia", r"en materias propias de su competencia", r"vergütung\w*", r"mitarbeiter\w*", r"kartell\w*")
# Een duurzaamheidsverklaring gaat vooral over effecten op klanten, minder over waarom zij kiezen.
_VERANTWOORDING = _woorden(r"sustainability statements?", r"ESRS", r"material impacts?", r"our impacts", r"double materiality", r"materiality", r"DMA",
                           r"remediat\w+", r"human rights", r"provisions?", r"notes to the", r"annexe aux comptes", r"comptes consolidés", r"cuentas anuales", r"health(?:ier)?", r"nutrition", r"duurza\w+", r"durabilité", r"vigilance", r"sostenibilidad", r"S4-\d")


class Sectie(NamedTuple):
    """Doorlopende tekst onder dezelfde koppen. `pagina` telt de bladen van het bestand, `gedrukt` is het nummer op het blad."""
    koppen: tuple
    tekst: str
    pagina: int | None = None
    gedrukt: int | None = None
    paginas: int | None = None
    rand: str = ""  # de hoofdstukregel aan de rand van het blad
    zinnen: tuple = ()  # (tekst, of het aantoonbaar een hele zin is, id van de regel waar zij begint)


def _loopt_door(regel, volgende):
    """Of een regel op een vast blad aantoonbaar doorloopt op de volgende: dezelfde letter, woorden, en dan een kleine letter of een volle regel.
    Een tabelcel, los cijfer of bijschrift doet dat niet."""
    (tekst, stijl, _), (verder, stijl_verder, _) = regel, volgende
    return stijl == stijl_verder and bool(_WOORD.search(tekst) and _WOORD.search(verder)) and (verder[0].islower() or len(tekst) >= 0.6 * len(verder))


def _zinnen(tekst):
    """De zinnen van een tekst. Een punt na een afkorting is geen einde."""
    uit = []
    for deel in _ZIN.split(tekst):
        if uit and (_VOOR_GETAL if deel[0].isdigit() else _AFKORTING).search(uit[-1]):
            uit[-1] += f" {deel}"
        else:
            uit.append(deel)
    return uit


def _sectie(koppen, regels, **plaats):
    """Een sectie uit (tekst, stijl, id) per regel. Een zin over meer regels is alleen een hele zin als elke overgang vaststaat. Zonder vaste
    bladen is een regel een eigen blok van het verslag; daar loopt geen zin overheen."""
    tekst = " ".join(t for t, _, _ in regels)
    begin, starts, twijfel = 0, [], []  # oplopende posities
    for nummer, regel in enumerate(regels):
        starts.append(begin)
        if nummer and not (plaats and _loopt_door(regels[nummer - 1], regel)):
            twijfel.append(begin)
        begin += len(regel[0]) + 1
    zinnen, begin = [], 0
    for zin in _zinnen(tekst):
        eind = begin + len(zin)
        id = regels[bisect(starts, begin) - 1][2]
        zinnen.append((zin, _heel(zin) and bisect(twijfel, begin) == bisect(twijfel, eind), id))
        begin = eind + 1
    return Sectie(tuple(" ".join(k.replace(_NAAD, " ").split()) for k in koppen), tekst, zinnen=tuple(zinnen), **plaats)


def _eigenschappen(opmaak):
    """(lettergrootte, vet, plek) uit een stijl; None waar de stijl niets zegt. De plek is een verschuiving of een niet te meten lettergrootte."""
    maat, vet = _MAAT.search(opmaak), None
    if letter := _LETTER.search(opmaak):
        vet = bool(_VET.search(letter[1]))
    if dikte := _DIKTE.search(opmaak):
        vet = dikte[1] in ("bold", "bolder") or dikte[1].isdigit() and int(dikte[1]) >= 600 or bool(vet)
    return (float(maat[1]), maat[2].lower()) if maat else None, vet, " ".join(_PLEK.findall(opmaak)) or None


def _klassen(wortel):
    uit = {}
    for element in wortel.iter(_X + "style"):
        for regel in "".join(element.itertext()).split("}"):
            kiezers, _, opmaak = regel.partition("{")
            if "font-" not in opmaak and "vertical-align" not in opmaak and "top" not in opmaak:
                continue
            nieuw = _eigenschappen(opmaak)
            for kiezer in kiezers.split(","):
                if any(e is not None for e in nieuw) and (m := _KLASSE.search(kiezer.strip()[-80:])):
                    uit[m[1]] = tuple(e if n is None else n for n, e in zip(nieuw, uit.get(m[1], (None, None, None))))
    return uit


def _bladen(body):
    """De bladen van het verslag, of de hele tekst als het bestand geen bladen kent."""
    deel = body
    while True:
        kinderen = list(deel)
        bladen = [k for k in kinderen if _VASTE_MAAT.search(k.get("style") or "") or (k.get("class") or "").startswith("page")]
        if len(bladen) >= 5:
            return bladen, True
        omvang = [(sum(1 for _ in k.iter()), k) for k in kinderen]
        if not omvang:
            return [body], False
        grootste, deel = max(omvang, key=lambda o: o[0])
        if grootste < 0.6 * sum(n for n, _ in omvang):
            return [body], False


def _naam(element):
    return element.tag.rpartition("}")[2] if isinstance(element.tag, str) else ""


def _naad(eerder, tekst, plek, buur):
    """Of een stuk tekst uit een ander element misschien niet doorloopt op wat ervoor staat. Een cijfer dat zonder spatie aan een woord of getal
    vastzit, kan een verwijzing zijn. Een los teken ook, als het op een getal volgt of kleiner of verschoven naast zijn buur staat."""
    if "sub" in plek[1] and re.search(r"[^\W\d_]$", eerder) or buur and "sub" in buur[1] and tekst[0].isalpha():
        return False  # een verlaagd cijfer na een letter, zoals in CO2e, is geen verwijzing
    if tekst[0].isdigit() and re.search(r"[\w%.,;:!?)\]”’*]$", eerder):
        return True
    return bool(_TEKEN.fullmatch(tekst.strip()) and (
        re.search(r"[\d%]\s*$", eerder) or buur and (plek[0] < buur[0] or plek[1] != buur[1])))


def _regels(blad, klassen):
    """(tekst, stijl, id) per regel van een blad; de stijl is (lettergrootte, vet, kopniveau). Een andere stijl na een afgesloten zin is een
    nieuwe regel. Waar de samenhang tussen twee elementen niet vaststaat, blijft een naad staan."""
    uit, stukken, id = [], [], None

    def sluit():
        delen, eerder = [], ""
        plekken = [plek for tekst, *_, plek in stukken if tekst.strip()]
        buur = plekken[1] if len(plekken) > 1 else None
        for tekst, stijl, bij, plek in stukken:
            eerder, vorige = (eerder + tekst)[-20:], eerder
            if tekst.strip():
                if _naad(vorige, tekst, plek, buur):
                    tekst = _NAAD + tekst
                buur = plek
            if delen and (not tekst.strip() or delen[-1][1] == stijl):
                delen[-1][0] += tekst
            elif tekst.strip():
                delen.append([tekst, stijl, bij])
        stukken.clear()
        samen = []
        for tekst, stijl, bij in delen:
            tekst = " ".join(tekst.split())
            los = not samen or _BEGIN.match(tekst) and (_EINDE.search(samen[-1][0]) or _kan_kop(samen[-1][0]) and samen[-1][3])
            if los:
                samen.append([tekst, stijl, bij, not samen or bool(_EINDE.search(samen[-1][0]))])
            else:
                samen[-1][0] += ("" if re.match(r"[.,;:)!?%]", tekst) else " ") + tekst
        uit.extend((tekst, stijl, bij) for tekst, stijl, bij, _ in samen if tekst)

    def loop(element, stijl, bij, plek):
        naam = _naam(element)
        if naam in ("style", "script", "header") or "display:none" in (element.get("style") or "").replace(" ", ""):
            return
        maat, vet, niveau = stijl
        niveau = int(naam[1]) if re.fullmatch(r"h[1-6]", naam) else niveau
        bij, blok = element.get("id") or bij, naam in _BLOK
        plek = "" if blok else naam if naam in ("sup", "sub") else plek
        for opmaak in [klassen[k] for k in (element.get("class") or "").split() if k in klassen] + (
                [_eigenschappen(element.get("style"))] if element.get("style") else []):
            if opmaak[0]:
                getal, eenheid = opmaak[0]
                maat = getal * {"em": maat, "%": maat / 100, "rem": 16, "pt": 4 / 3, "px": 1}[eenheid]
            vet = vet if opmaak[1] is None else opmaak[1]
            plek = plek if blok or opmaak[2] is None else opmaak[2]
        vet = vet or naam in ("b", "strong")
        eigen, hier = (round(maat, 1), vet, niveau), (maat, plek)
        if blok:
            sluit()
        if element.text:
            stukken.append((element.text, eigen, bij, hier))
        for kind in element:
            loop(kind, (maat, vet, niveau), bij, plek)
            if niveau and "inline-block" in (kind.get("style") or ""):
                stukken.append((" ", eigen, bij, hier))  # het nummer voor een kop staat los van de kop
            if kind.tail:
                stukken.append((kind.tail, eigen, bij, hier))
        if blok:
            sluit()

    loop(blad, (16, False, 0), id, "")
    sluit()
    return uit


def _kan_kop(tekst, vervolg=False):
    return len(tekst) < 130 and (vervolg or bool(_BEGIN.match(tekst))) and bool(re.search(r"[^\W\d_]{3}", tekst)) and not re.search(r"[.;,:]$", tekst)


def _drukverschil(bladen):
    """Hoeveel het nummer op het blad afwijkt van de telling in het bestand, als de meeste genummerde bladen dat bevestigen."""
    verschillen = [{nummer - int(t) for t, _, _ in regels if re.fullmatch(r"\d{1,3}", t)} for nummer, regels in enumerate(bladen, 1)]
    telling = Counter(v for delen in verschillen for v in delen)
    verschil, aantal = max(telling.items(), key=lambda p: p[1], default=(None, 0))
    return verschil if aantal >= 5 and aantal * 2 > len(bladen) else None


def _secties(wortel):
    klassen = _klassen(wortel)
    bladen, vast = _bladen(wortel.find(_X + "body"))
    regels = [_regels(blad, klassen) for blad in bladen]
    verschil = _drukverschil(regels) if vast else None
    # Een regel die op veel bladen terugkomt, is de kop of voet van het blad.
    telling = Counter(t for r in regels for t in {t for t, _, _ in r})
    vaak = {t for t, n in telling.items() if n > max(3, len(bladen) * 0.04)} if vast else set()
    gemarkeerd = any(stijl[2] for blad in regels for _, stijl, _ in blad)
    for nummer, blad in enumerate(regels, 1):
        # Wat op bijna elk blad staat, is navigatie; een regel op een deel van de bladen noemt het hoofdstuk.
        rand = " ".join(t for t, _, _ in blad if t in vaak and _WOORD.search(t) and telling[t] < len(bladen) * 0.4)
        # Een los cijfer kan bij een zin horen; alleen het bekende nummer van het blad zelf niet.
        blad = [r for r in blad if (r[0] not in vaak or not _WOORD.search(r[0])) and (verschil is None or r[0] != str(nummer - verschil))]
        if not blad:
            continue
        plaats = dict(pagina=nummer, gedrukt=None if verschil is None else nummer - verschil, paginas=len(bladen), rand=rand) if vast else {}
        yield from _onder_koppen(blad, plaats, gemarkeerd)


def _onder_koppen(blad, plaats, gemarkeerd):
    """De secties van een blad. Markeert het verslag zijn koppen zelf, dan gelden alleen die; anders wijst de opmaak ze aan.
    Een regel met een kleine letter na een kop of een hele zin sluit daar niet op aan: dan is de kop onbekend."""
    omvang = Counter()
    for tekst, stijl, _ in blad:
        omvang[stijl] += len(tekst)
    gewoon = max(omvang, key=lambda s: omvang[s])
    pad, kop_ervoor, tekst = [], False, []  # pad: (kop, rang, id)
    for regel, stijl, id in [*blad, (None, None, None)]:
        rang = stijl and ((-stijl[2],) if gemarkeerd else stijl)
        vervolg = kop_ervoor and pad[-1][1] == rang and (not gemarkeerd or id is not None and pad[-1][2] == id)
        if regel is None:
            kop = False
        elif gemarkeerd:
            kop = bool(stijl[2] and _WOORD.search(regel))
        else:
            kop = _kan_kop(regel, vervolg) and (stijl[0] >= gewoon[0] * 1.08 or stijl[1] and not gewoon[1])
            if vervolg and len(pad[-1][0]) + len(regel) >= 130:
                # Een opvallende zin over meer regels is tekst, geen kop.
                kop = False
                eerder = pad.pop()
                tekst.append((eerder[0], stijl, eerder[2]))
        los = regel is not None and not kop and regel[0].islower() and (_HELE_ZIN.search(tekst[-1][0]) if tekst else kop_ervoor)
        if (kop or los or regel is None) and tekst:
            yield _sectie((k for k, _, _ in pad), tekst, **plaats)
            tekst = []
        if los:
            pad = []
        if kop:
            if vervolg:
                pad[-1] = f"{pad[-1][0]} {regel}", rang, pad[-1][2]
            else:
                while pad and pad[-1][1] <= rang:
                    pad.pop()
                pad.append((regel, rang, id))
        elif regel is not None:
            tekst.append((regel, stijl, id))
        kop_ervoor = kop


def verslag(pakket, naam):
    """(taal, secties) van het leesbare verslag in dit rapportpakket. ValueError als het er niet of onleesbaar in zit."""
    try:
        with ZipFile(_Pakket(pakket.buffer)) as zipbestand:
            leesbaar = [i for i in zipbestand.infolist() if "/reports/" in f"/{i.filename.lower()}"
                        and i.filename.lower().endswith((".xhtml", ".html", ".htm")) and i.file_size <= _MAX]
            keuze = [i for i in leesbaar if naam and i.filename.rpartition("/")[2] == naam.rpartition("/")[2]] or leesbaar
            if not keuze:
                raise ValueError("Het rapportpakket bevat geen leesbaar verslag")
            wortel = ElementTree.fromstring(_BEELD.sub(b"", zipbestand.read(keuze[0])))
        taal = wortel.get("{http://www.w3.org/XML/1998/namespace}lang") or wortel.get("lang")
        return taal and taal[:2].lower(), list(_secties(wortel))
    except (BadZipFile, Zlibfout, OSError, RuntimeError, ElementTree.ParseError, AttributeError) as fout:
        raise ValueError("De tekst van het verslag is niet te lezen") from fout


def tekstblokken(instantie, cik):
    """(secties, gebruikt, aantal) uit de tekstblokken van een XBRL-instantie van de SEC die over de hele groep en het boekjaar van het verslag gaan.
    `gebruikt` telt die blokken, `aantal` alle. Periode en reikwijdte staan in de context van het blok, niet in de indiening: alleen een blok met
    de periode van het voorblad en zonder uitsplitsing telt. De naam van het begrip is de bovenste kop."""
    try:
        wortel = ElementTree.fromstring(instantie)
    except ElementTree.ParseError:
        return [], 0, 0
    contexten = {}
    for context in wortel.findall(_I + "context"):
        nummer = context.findtext(f"{_I}entity/{_I}identifier", "").strip()
        uitgesplitst = any(len(vak) for soort in ("segment", "scenario") for vak in context.iter(_I + soort))
        periode = tuple(context.findtext(f"{_I}period/{_I}{soort}", "").strip()[:10] for soort in ("startDate", "endDate"))
        if nummer.isdigit() and int(nummer) == cik and all(periode) and not uitgesplitst:
            contexten[context.get("id")] = periode
    voorblad = {contexten.get(e.get("contextRef")) for e in wortel if dei_namespace(e.tag[1:].partition("}")[0])} - {None}
    blokken = [e for e in wortel if _naam(e).endswith("TextBlock") and e.text]
    gebruikt = [e for e in blokken if len(voorblad) == 1 and contexten.get(e.get("contextRef")) in voorblad]
    secties = []
    for element in gebruikt:
        kop = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", _naam(element).removesuffix("TextBlock"))
        secties.extend(s._replace(koppen=(kop, *s.koppen)) for s in _uit_blok(element.text))
    return secties, len(gebruikt), len(blokken)


def _uit_blok(tekst):
    """De secties binnen een tekstblok: een tussenkop kan een onderdeel of een ander jaar noemen."""
    tekst = re.sub(r"(?is)<(style|script)\b.*?</\1\s*>|<table\b.*?</table\s*>", " ", tekst)
    # Tekens met een naam, zoals &nbsp;, kent XML niet; wat XML wel kent, blijft staan.
    xhtml = re.sub(r"&(?!(?:amp|lt|gt|quot|apos|#\w+);)\w+;", lambda m: unescape(m[0]), tekst)
    try:
        regels = _regels(ElementTree.fromstring(f"<div>{xhtml}</div>"), {})
    except ElementTree.ParseError:
        return []
    return list(_onder_koppen(regels, {}, any(stijl[2] for _, stijl, _ in regels))) if regels else []


def _heel(zin):
    """Of dit een hele zin is die op zichzelf te lezen is. Een voetnoot is dat niet, en bij een getal met een verwijsteken ontbreekt zij."""
    return bool(_BEGIN.match(zin) and _HELE_ZIN.search(zin)) and _NAAD not in zin and not _NOOT.match(zin) and not (_NOOT.search(zin) and re.search(r"\d", _NOOT.sub("", zin)))


def _punten(zin, onderwerp):
    if not 7 <= len(_WOORD.findall(zin)) or len(zin) > 700 or _ANDERS.search(zin):
        return 0
    klant, prijs = bool(_KLANT.search(zin)), bool(_PRIJS.search(zin))
    if onderwerp == "concurrentie":
        return 2 + klant + prijs + bool(_DRUK.search(zin)) if _CONCURRENTIE.search(zin) else 0
    gedrag, behoefte = bool(_GEDRAG.search(zin)), bool(_BEHOEFTE.search(zin))
    return (3 * gedrag + 2 * behoefte + prijs + (gedrag and bool(re.search(r"\d", zin)))) if klant and (gedrag or behoefte) else 0


def _reeksen(zinnen):
    """(begin, eind) van elke aaneengesloten reeks hele zinnen. Een passage loopt nooit over iets anders heen."""
    begin = 0
    for i, (_, heel, _) in enumerate([*zinnen, ("", False, None)]):
        if not heel:
            if i > begin:
                yield begin, i
            begin = i + 1


def _kandidaat(sectie, onderwerp):
    """(punten, begin, eind, reeks) van de beste aaneengesloten hele zinnen in deze sectie, of None."""
    lengtes = [len(z) + 1 for z, _, _ in sectie.zinnen]
    punten = [_punten(z, onderwerp) if heel else 0 for z, heel, _ in sectie.zinnen]
    beste = (0, 0, 0, None)
    for reeks in _reeksen(sectie.zinnen):
        start, stop = reeks
        if sum(lengtes[start:stop]) <= _HEEL:
            opties = [reeks]
        else:
            opties = [(a, b) for a in range(start, stop) if punten[a] for b in range(a + 1, stop + 1)
                      if punten[b - 1] and (b == a + 1 or sum(lengtes[a:b]) <= _VENSTER)]
        beste = max([beste, *((min(sum(punten[a:b]), 14), a, b, reeks) for a, b in opties)], key=lambda k: (k[0], k[1] - k[2]))
    if not beste[0]:
        return None
    woorden = _CONCURRENTIE if onderwerp == "concurrentie" else _GEDRAG
    kader = " ".join([sectie.rand, *sectie.koppen, sectie.zinnen[0][0]])
    return beste[0] + 4 * any(woorden.search(k) for k in sectie.koppen[-3:]) - 4 * bool(_VERANTWOORDING.search(kader)), *beste[1:]


def anker(passage):
    """Het deel van een link dat het begin van de passage aanwijst: de id van haar eerste regel en haar eerste woorden als tekstfragment.
    Een browser die geen tekstfragment kent, gebruikt de id."""
    fragment = passage["begin"] and f":~:text={quote(passage['begin'], safe='').replace('-', '%2D')}"
    return f"#{quote(passage['id'] or '')}{fragment or ''}" if passage["id"] or fragment else ""


def aanhef(passage):
    """De eerste acht woorden van een passage, om haar zonder pagina en kop terug te vinden."""
    return " ".join(passage["tekst"].split()[:8])


def _eerste_woorden(tekst, alles):
    """Zo veel eerste woorden als nodig zijn om deze plaats in het verslag te herkennen, of None als ook twaalf haar niet onderscheiden."""
    woorden = tekst.split()
    return next((deel for n in range(4, 13) if alles.count(deel := " ".join(woorden[:n])) == 1), None)


def passages(secties, minimum=3):
    """De sterkste passages per onderwerp, in de volgorde van het verslag, met de tekst eromheen."""
    alles = "\n".join(s.tekst for s in secties)
    secties = [s for s in secties if not _ANDERS.search(" ".join([s.rand, *s.koppen]))]
    gekozen, gezien = [], set()
    for onderwerp in ("klant", "concurrentie"):
        bladen, aantal = set(), 0
        kandidaten = [(k, n, s) for n, s in enumerate(secties) if (k := _kandidaat(s, onderwerp)) and k[0] >= minimum]
        for (_, a, b, (start, stop)), n, sectie in sorted(kandidaten, key=lambda k: -k[0][0]):
            voor, tekst, na = (" ".join(z for z, _, _ in sectie.zinnen[i:j]) for i, j in ((start, a), (a, b), (b, stop)))
            sleutel = "".join(_WOORD.findall(tekst))[:60]
            if aantal == _PER_ONDERWERP:
                break
            if n in {g[0] for g in gekozen} or sleutel in gezien or sectie.pagina and sectie.pagina in bladen:
                continue
            gezien.add(sleutel)
            bladen.add(sectie.pagina)
            aantal += 1
            gekozen.append((n, onderwerp, sectie, sectie.zinnen[a][2], voor[-_CONTEXT:], tekst, na[:_CONTEXT]))
    return [{"onderwerp": onderwerp, "koppen": list(s.koppen[-3:]), "pagina": s.pagina, "gedrukt": s.gedrukt, "paginas": s.paginas,
             "id": id, "begin": _eerste_woorden(tekst, alles), "voor": voor, "tekst": tekst, "na": na}
            for _, onderwerp, s, id, voor, tekst, na in sorted(gekozen, key=lambda g: g[0])]
