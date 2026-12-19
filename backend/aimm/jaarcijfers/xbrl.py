"""Geconsolideerde feiten en publicatiekeuze per boekjaar."""

import json
import posixpath
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from functools import cache
from io import BytesIO
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile
from zlib import error as Compressiefout

from .publicaties import actuele_opgaven, eerder, laatste


class Publicatie(NamedTuple):
    verslagperiode: str
    bekend_op: str
    referentie: str
    gepubliceerd: str | None
    ook_ongedateerd: bool = False


def esef(bestanden, lei, onderbouwing=None, *, per_rol=False, inline=None):
    bestand = bestanden["ESEF-register"]
    register = json.loads(bestand.inhoud)
    groepen = defaultdict(list)
    for item in register["data"]:
        p = item["attributes"]
        einde = date.fromisoformat(p["period_end"])
        groepen[einde, p.get("sha256") or p.get("json_url")].append(p)
    for (einde, _), versies in sorted(groepen.items(), key=lambda paar: paar[0][0], reverse=True):
        yield einde, _feiten(versies, bestanden, lei, einde, bestand.opgehaald_op.date(), onderbouwing, per_rol, inline)


def _feiten(versies, bestanden, lei, einde_verslag, peildatum, onderbouwing, per_rol, inline):
    # Het pakket onderbouwt afleidingen. Directe feiten blijven zelfstandig bruikbaar.
    beschikbaar = [r for r in versies if r.get("json_url") in bestanden]
    bron = max(beschikbaar, key=lambda r: r.get("package_url") in bestanden, default=None)
    if bron is None:
        raise ValueError(f"Noodzakelijk ESEF-verslag voor {einde_verslag} ontbreekt.")
    pad = bron["json_url"]
    verslag = json.loads(bestanden[pad].inhoud, parse_float=Decimal)
    # Hetzelfde pakket kan in meerdere landen zijn ingediend.
    gedateerd = [r for r in versies if r.get("published")]
    p = min(gedateerd or versies, key=lambda r: datetime.fromisoformat(r.get("published") or r["date_added"]))
    namen = verslag["documentInfo"]["namespaces"]
    datum = p.get("published") or None
    # Houd beschikbaarheid los van de gedateerde indieningen van hetzelfde pakket.
    bekend = min((datetime.fromisoformat(r.get("published") or r["date_added"]) for r in versies),
                 key=lambda tijd: tijd.date())
    if not p["fxo_id"] or not einde_verslag <= bekend.date() <= peildatum:
        raise ValueError("Ongeldige ESEF-publicatiegegevens.")
    publicatie = Publicatie(p["period_end"], bekend.isoformat(), p["fxo_id"], datum, len(gedateerd) < len(versies))
    if not pad.startswith(f"/{lei}/"):
        raise ValueError("Het verslag hoort bij een andere onderneming.")
    pakket = bestanden.get(bron.get("package_url")) if onderbouwing is not None else None
    staten, ankers = ({} if per_rol else []), set()
    if pakket:
        try:
            staten, ankers = berekeningen(pakket, namen, per_rol)
        except ValueError:
            pass
    marges = defaultdict(dict)
    if onderbouwing is not None:
        onderbouwing[publicatie] = staten, ankers, marges
    ids = {}
    if inline is not None and pakket:
        inline[publicatie] = pakket, ids
    eigen_feiten = False
    for feit_id, feit in verslag["facts"].items():
        d = feit["dimensions"]
        schema, _, nummer = d.get("entity", "").partition(":")
        if nummer != lei or namen.get(schema) != "http://standards.iso.org/iso/17442":
            continue
        eigen_feiten = True
        # Segmenten, aparte jaarrekeningen en andere uitsplitsingen vallen af.
        if set(d) != {"entity", "period", "concept", "unit"}:
            continue
        muntprefix, _, valuta = d["unit"].partition(":")
        eenheid = namen.get(muntprefix)
        if eenheid != "http://www.xbrl.org/2003/iso4217":
            continue
        start, _, grens = d["period"].rpartition("/")
        if (start and not start.endswith("T00:00:00")) or not grens.endswith("T00:00:00"):
            continue
        einde = date.fromisoformat(grens[:10]) - timedelta(days=1)
        if einde > einde_verslag:
            continue
        prefix, naam = d["concept"].split(":", 1)
        if re.fullmatch(r"https?://xbrl.ifrs.org/taxonomy/[^/]+/ifrs-full", namen[prefix]):
            tag = "ifrs-full:" + naam
        elif prefix in ("ifrs-full", "us-gaap"):
            continue
        else:
            tag = d["concept"]
        sleutel = start[:10], einde.isoformat(), valuta
        if inline is not None and pakket:
            ids[feit_id] = sleutel, tag, feit["value"]
        if onderbouwing is not None:
            periode = marges[sleutel]
            decimalen = feit.get("decimals")
            marge = Decimal("0.5").scaleb(-decimalen) if type(decimalen) is int else 0
            periode[tag] = min(marge, periode.get(tag, marge))
        yield publicatie, start[:10], einde.isoformat(), valuta, tag, feit["value"]
    if not eigen_feiten:
        raise ValueError("ESEF-jaarverslag zonder feiten voor deze onderneming.")


def boekjaar(eind):
    # Een wekenjaar dat in de eerste januariweek sluit hoort bij het voorgaande kalenderjaar.
    return eind.year - int(eind.month == 1 and eind.day <= 7)


def verslagnaam(pub):
    """Het verslag in gewone taal; het dossiernummer blijft bij de bronverwijzing."""
    if pub.verslagperiode:
        return f"het jaarverslag over {boekjaar(date.fromisoformat(pub.verslagperiode))}"
    return f"het SEC-verslag van {pub.gepubliceerd}" if pub.gepubliceerd else "een verslag zonder datum"


def tabelregels(pakket, ids):
    """Koppel de omschrijving in de eerste kolom aan de feit-ID's in dezelfde iXBRL-rij."""
    try:
        return list(_regels(pakket, ids))
    except (BadZipFile, Compressiefout, ElementTree.ParseError, ValueError, LookupError, RuntimeError, OSError):
        return []


def _regels(pakket, ids):
    def tekst(cel):
        return " ".join("".join(cel.itertext()).split())

    def koppeling(feit, weergave):
        if feit.get("id") not in ids or feit.get("sign"):
            return None
        sleutel, tag, waarde = ids[feit.get("id")]
        if feit.get("format", "").endswith(":num-dot-decimal"):
            weergave = weergave.replace(",", "")
        elif feit.get("format"):
            return None
        try:
            if Decimal(weergave + "e" + feit.get("scale", "0")) == Decimal(waarde):
                return sleutel, tag
        except (InvalidOperation, TypeError):
            return None

    rij = "{http://www.w3.org/1999/xhtml}tr"
    getal = "{http://www.xbrl.org/2013/inlineXBRL}nonFraction"
    blok = "{http://www.w3.org/1999/xhtml}div"

    def positie(element):
        if element.tag != blok:
            return None
        stijl = element.get("style", "").lower()
        if "absolute" not in stijl:
            return None
        css = {k.strip(): v.strip() for k, _, v in (deel.partition(":") for deel in stijl.split(";"))}
        if css.get("position") == "absolute" and all(
            re.fullmatch(r"[0-9]+(?:\.[0-9]+)?pt", css.get(k, "")) for k in ("top", "left")
        ):
            return Decimal(css["top"][:-2]), Decimal(css["left"][:-2])

    def kopperiode(waarde):
        jaar = re.fullmatch(r"(?:FY\s*)?((?:19|20)\d{2})(?:\s*\(restated\))?", waarde, re.I)
        if jaar:
            return int(jaar[1])
        weken = re.fullmatch(r"5[23] weeks ended\s*([a-z]+ \d{1,2}, \d{4})(?:, restated)?", waarde, re.I)
        if weken:
            try:
                return datetime.strptime(weken[1], "%B %d, %Y").date()
            except ValueError:
                return None

    def eenheid(titel):
        match = re.fullmatch(r"(€|[A-Z]{3})(?:\s+(THOUSAND|MILLION|BILLION))?", titel.upper())
        if match:
            valuta = "EUR" if match[1] == "€" else match[1]
            return valuta, {None: 0, "THOUSAND": 3, "MILLION": 6, "BILLION": 9}[match[2]]

    def lees(cellen, tabel, posities):
        titel = tekst(cellen[0])
        waarden = tuple(map(tekst, cellen[1:]))
        # Alleen gewone bedragregels behouden de indeling. Een nieuwe kop
        # moet zelf zowel de eenheid als de perioden onderbouwen.
        overspant = any(c.get("colspan", "1") != "1" or c.get("rowspan", "1") != "1" for c in cellen)
        if overspant or not waarden:
            tabel.clear()
            return titel, (), ()
        eenheid_kop = eenheid(titel)
        kopregel = (eenheid_kop
                    or any(c.tag == "{http://www.w3.org/1999/xhtml}th" for c in cellen)
                    or any(re.search(r"[^\d\s.,()€$£%+−–—-]", v) or kopperiode(v) for v in waarden))
        if kopregel and not any(cel.find(".//" + getal) is not None for cel in cellen):
            tabel["kop"] = {x: (kopperiode(v), eenheid_kop) for x, v in zip(posities, waarden)}

        kop = tabel.get("kop")
        feiten = []
        kolommen = []
        for i, cel in enumerate(cellen[1:]):
            periode, munt = (kop or {}).get(posities[i], (None, None))
            kolommen.append((periode, munt, waarden[i]))
            for feit in cel.iter(getal):
                waarde = tekst(feit)
                sleutel = koppeling(feit, waarde)
                einde = broneenheid = None
                if sleutel:
                    _, datum, valuta = sleutel[0]
                    einde = date.fromisoformat(datum)
                    broneenheid = valuta, int(feit.get("scale", "0"))
                    # Het gekoppelde feit draagt zelf de context. Een aanwezige
                    # tabelkop moet die bevestigen en kan hem niet vervangen.
                    if kop is not None and (periode not in (einde, boekjaar(einde)) or munt != broneenheid):
                        sleutel = einde = None
                feiten.append((sleutel, (einde, broneenheid, waarde)))
        return titel, tuple(kolommen), feiten

    def vaste_regels(element):
        # Bij vaste cellen bepalen de coördinaten de rij en kolom, niet de
        # XML-volgorde. Ook een kop over de volle breedte begrenst de tabel.
        regels = defaultdict(list)
        for cel in element:
            if plek := positie(cel):
                boven, links = plek
                regels[boven].append((links, cel))
        tabel = {}
        for boven in sorted(regels):
            regel = sorted(regels[boven], key=lambda paar: paar[0])
            posities, cellen = zip(*regel)
            if posities[0] != 0 or len(set(posities)) != len(posities):
                tabel.clear()
                continue
            yield lees(cellen, tabel, posities[1:])

    with ZipFile(BytesIO(pakket.inhoud)) as archief:
        documenten = [i for i in archief.infolist() if i.filename.lower().endswith(".xhtml")]
        if len(documenten) != 1 or documenten[0].file_size > 256 * 1024 * 1024:
            return
        with archief.open(documenten[0]) as document:
            tabellen = []
            tabeltag = "{http://www.w3.org/1999/xhtml}table"
            diepte = 0
            for actie, element in ElementTree.iterparse(document, events=("start", "end")):
                cel = positie(element)
                if actie == "start":
                    if element.tag == tabeltag:
                        tabellen.append({})
                    if element.tag == rij or cel:
                        diepte += 1
                    continue
                if element.tag == rij or cel:
                    diepte -= 1
                if element.tag == rij and len(element) and element.find(".//" + rij) is None:
                    if tabellen:
                        yield lees(element, tabellen[-1], range(1, len(element)))
                elif element.tag == tabeltag:
                    tabellen.pop()
                elif element.tag == blok and len(element) > 1:
                    yield from vaste_regels(element)
                if not diepte and not cel:
                    element.clear()


TOELICHTING = re.compile(r"segment|unconsolidated|parentonly|parentcompany|detail|disclosure|note|separate|proforma", re.I)
RESULTAATKOP = re.compile(r"ifrs-full:(IncomeStatement|StatementOf(ProfitOrLoss|ComprehensiveIncome).*)Abstract"
                  r"|us-gaap:(IncomeStatement|StatementOf(Income|Operations|Earnings|ComprehensiveIncome))Abstract")


def bereik(takken, wortels):
    # Alleen van ouder naar kind. Een gedeelde post verbindt geen twee staten.
    gezien = set()
    stapel = list(wortels)
    while stapel:
        post = stapel.pop()
        if post not in gezien:
            gezien.add(post)
            stapel.extend(takken.get(post, ()))
    return gezien


def jaarperiode(start, eind):
    return (eind - date.fromisoformat(start)).days in (363, 364, 365, 370)


def _perioden(feiten, peildatum, resultaatposten, standen, overige=None):
    # Houd alle posten van een publicatie en periode bijeen.
    perioden = {}
    for publicatie, start, einde, valuta, tag, waarde in feiten:
        if not re.fullmatch("[A-Z]{3}", valuta):
            continue
        eind = date.fromisoformat(einde)
        if start and not jaarperiode(start, eind):
            continue
        if not eind <= date.fromisoformat(publicatie.bekend_op[:10]) <= peildatum:
            continue
        if start:
            posten = perioden.setdefault((eind, publicatie, start, valuta), defaultdict(set))
        else:
            posten = standen.setdefault((publicatie, einde, valuta), defaultdict(set))
        try:
            getal = Decimal(waarde) if type(waarde) in (str, int, Decimal) else None
        except InvalidOperation:
            getal = None
        posten[tag].add(getal if getal is not None and getal.is_finite() else None)

    # Een losse toelichting is geen nieuwe geconsolideerde resultatenrekening.
    relevant = {k: p for k, p in perioden.items() if resultaatposten is None or p.keys() & resultaatposten}
    # Ook zonder herkenbaar standaardtotaal telt het eigen boekjaar van
    # een ESEF-publicatie mee. Een toelichting mag geen valuta toevoegen.
    gedekt = {(eind, pub) for eind, pub, *_ in relevant}
    for sleutel, posten in perioden.items():
        eind, pub, *_ = sleutel
        if pub.verslagperiode == eind.isoformat() and (eind, pub) not in gedekt:
            relevant[sleutel] = posten
    if overige is not None:
        overige.update((k, p) for k, p in perioden.items() if k not in relevant)
    return relevant


def eigen_vermogen(stand, posten, ifrs):
    if ifrs:
        totaal = "ifrs-full:Equity"
        aandeelhouders = "ifrs-full:EquityAttributableToOwnersOfParent"
        activa, verplichtingen = "ifrs-full:Assets", "ifrs-full:Liabilities"
        passiva = "ifrs-full:EquityAndLiabilities"
        minderheid = "ifrs-full:NoncontrollingInterests"
    else:
        totaal = "us-gaap:StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
        aandeelhouders = "us-gaap:StockholdersEquity"
        activa, verplichtingen = "us-gaap:Assets", "us-gaap:Liabilities"
        passiva = "us-gaap:LiabilitiesAndStockholdersEquity"
        minderheid = "us-gaap:MinorityInterest"

    # Een tegenstrijdig groepstotaal mag niet via de balans worden omzeild.
    if totaal in posten:
        tags = [totaal]
    else:
        tags = [aandeelhouders, activa, verplichtingen]
        tags.extend(tag for tag in (passiva, minderheid) if tag in posten)

    # Ook zonder sluitende afleiding is een gemelde balans geen lege opening.
    bedragen = {}
    for tag in tags:
        waarden = posten.get(tag, ())
        if waarden:
            stand["bronposten"][tag] = ", ".join(sorted("onbekend" if v is None else str(v) for v in waarden))
        if len(waarden) == 1 and None not in waarden:
            bedragen[tag] = next(iter(waarden))
    if len(bedragen) != len(tags):
        return

    if totaal not in posten:
        if passiva in bedragen and bedragen[passiva] != bedragen[activa]:
            return
        if bedragen[aandeelhouders] != bedragen[activa] - bedragen[verplichtingen]:
            return
        if minderheid in bedragen and bedragen[minderheid] != 0:
            return
    stand["vermogen"] = str(bedragen[totaal if totaal in posten else aandeelhouders])
    if totaal not in posten:
        # Ook een sluitende afleiding doet een uitspraak over het groepstotaal.
        stand["afgeleid"] = {totaal: stand["vermogen"]}
        return {totaal: bedragen[aandeelhouders], minderheid: Decimal(0), passiva: bedragen[activa]}


def jaarreeks(leveringen, peildatum, resultaatposten, maak_jaar, resultaat, balans, vereist, *,
              omzet=None, aparte_maat=(None, frozenset()), deelopgave=None):
    standen = {}
    relevant = {}
    overige = {}
    for _, feiten in leveringen:
        relevant.update(_perioden(feiten, peildatum, resultaatposten, standen, overige if deelopgave else None))
    if not relevant:
        return []

    sluiting = max(eind for eind, *_ in relevant)
    def verslagjaar(eind):
        return boekjaar(sluiting) - round((sluiting - eind).days / 365.25)

    per_jaar = defaultdict(dict)
    for (eind, publicatie, start, valuta), posten in relevant.items():
        jaar = verslagjaar(eind)
        opties = per_jaar[jaar].setdefault(publicatie, {})
        opties[start, eind.isoformat(), valuta] = posten

    # Losse bedragen kunnen een kaspost herzien zonder een nieuw verslagjaar te introduceren.
    for (eind, publicatie, start, valuta), posten in overige.items():
        jaar = verslagjaar(eind)
        if jaar in per_jaar:
            deelopgave(jaar, publicatie, (start, eind.isoformat(), valuta), posten)
    return _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet, aparte_maat)


def _kies_jaren(per_jaar, standen, maak_jaar, balans, resultaat, vereist, omzet, aparte_maat):
    maat, maatvelden = aparte_maat
    namen = {p.referentie: verslagnaam(p) for p in [*(p for opties in per_jaar.values() for p in opties),
                                                     *(p for p, _, _ in standen)]}

    def leesbaar(referenties):
        # Twee verslagen met dezelfde naam blijven als aantal herkenbaar.
        aantal = Counter(namen.get(r, r) for r in set(referenties))
        lijst = sorted(naam if n == 1 else f"{n} versies van {naam}" for naam, n in aantal.items())
        return ", ".join(lijst[:-1]) + " en " + lijst[-1] if len(lijst) > 1 else "".join(lijst)

    @cache
    def lees(pub, datum, valuta):
        posten = standen.get((pub, datum, valuta), {})
        stand = dict(datum=datum, valuta=valuta, referentie=pub.referentie, publicatie=pub.gepubliceerd,
                     bekend_op=pub.bekend_op, bronposten={})
        voorwaarden = balans(stand, posten, bool(pub.verslagperiode)) or {}
        return stand, voorwaarden

    def opgave(jaar, pub, sleutel, posten):
        start, einde, munt = sleutel
        rij = maak_jaar(jaar, pub, sleutel, posten)
        rij.update(start=start, datum=einde, valuta=munt, bekend_op=pub.bekend_op)
        begin = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
        rij["begin"], _ = lees(pub, begin, munt)
        rij["eind"], _ = lees(pub, einde, munt)
        return rij

    def periode(rij):
        return rij["start"], rij["datum"], rij["valuta"]

    def gelijk(oud, nieuw, veld):
        return (oud.get(veld) is not None and nieuw.get(veld) is not None
                and periode(oud) == periode(nieuw)
                and Decimal(oud[veld]) == Decimal(nieuw[veld]))

    def volledig(stand):
        return vereist <= stand.keys()

    def zelfde_stand(a, b):
        return volledig(a) and volledig(b) and all(Decimal(a[k]) == Decimal(b[k]) for k in vereist)

    def kies_stand(rij, kant, publicaties):
        datum, munt = rij[kant]["datum"], rij["valuta"]
        gemeld = {(p, valuta): lees(p, dag, valuta)[0] for p, dag, valuta in standen if dag == datum}
        opgaven = {p: s for (p, valuta), s in gemeld.items() if valuta == munt}
        volledig_gemeld = [p for p, s in opgaven.items() if volledig(s)]

        # Een onvolledige opening kan overname blokkeren, ongeacht de
        # valuta en de jaarposten die het dossier daarnaast herhaalt.
        relevant = {}
        for (p, valuta), stand in gemeld.items():
            if not stand["bronposten"] and not stand.get("onvolledig"):
                continue
            if kant == "begin" and not volledig(stand):
                if any(eerder(p, q) for q in volledig_gemeld):
                    continue
            elif p not in publicaties:
                continue
            relevant[p, valuta] = stand
        if not relevant:
            return set(publicaties)

        # Toets elke bronpost aan de nog mogelijke laatste opgaven. Houd
        # afgeleide totalen daarbij gescheiden van gerapporteerde posten.
        posten_per_bron = {p: standen[p, datum, munt] | {
            tag: {Decimal(v)} for tag, v in s.get("afgeleid", {}).items()
        } for p, s in opgaven.items()}

        @cache
        def laatste_per_post(tag):
            return laatste([p for p, posten in posten_per_bron.items() if tag in posten])

        bewijs = {}
        vervangen = set()
        strijdig = set()
        for p in volledig_gemeld:
            stand, voorwaarden = lees(p, datum, munt)
            bewijs.setdefault((p, munt), stand)
            # Losse posten kunnen een volledige stand bevestigen of tegenspreken.
            # Alleen opvolging van dezelfde post vervangt een losse correctie.
            for tag, waarde in (stand["bronposten"] | voorwaarden).items():
                recent = [q for q in laatste_per_post(tag) if not eerder(q, p)]
                if recent and all(eerder(p, q) and Decimal(waarde) not in posten_per_bron[q][tag]
                                  for q in recent):
                    vervangen.add(p)
                for q in recent:
                    waarden = posten_per_bron[q][tag]
                    if waarden != {Decimal(waarde)}:
                        strijdig.add(p)
                    ander = bewijs.setdefault((q, munt), opgaven[q])
                    if tag not in ander["bronposten"] and tag not in ander.get("afgeleid", {}):
                        posten = ander["bronposten"] | {tag: ", ".join(sorted(map(str, waarden)))}
                        bewijs[q, munt] = {**ander, "bronposten": posten}

        # Een vervangen post sluit alleen de stand uit die erop berust.
        actueel = laatste([p for p in volledig_gemeld if p not in vervangen])
        geldig = bool(actueel) and strijdig.isdisjoint(actueel)
        if geldig:
            stand = opgaven[actueel[0]]
            bevestigd = [p for p in volledig_gemeld if p not in vervangen and p not in strijdig
                         and zelfde_stand(stand, opgaven[p])]
            geldig = all(p in bevestigd for p in actueel) and any(p in publicaties for p in bevestigd)
            if geldig:
                for p in volledig_gemeld:
                    if p not in bevestigd:
                        bewijs.pop((p, munt), None)

        if not geldig:
            bewijs = relevant | bewijs
        details = sorted(bewijs.values(), key=lambda s: (s["referentie"], s["valuta"]))
        if geldig:
            rij[kant] = {**stand, "opgaven": details}
            rij["bronnen"][kant] = sorted(p.referentie for p in bevestigd)
            # Een gedeeltelijke opening of afwijkende valuta blokkeert overname.
            if all(valuta == munt and volledig(s) for (_, valuta), s in relevant.items()):
                return set(publicaties).difference(p for p, _ in relevant)
        else:
            dossiers = ", ".join(f'{s["referentie"]} ({s["valuta"]})' for s in details)
            rij[kant] = dict(datum=datum, referentie=dossiers, bronposten={}, opgaven=details)
            rij["balansbeperking"] = (f"De {'begin' if kant == 'begin' else 'eind'}balans van {rij['jaar']} "
                                      f"is onzeker in {leesbaar(s['referentie'] for s in details)}.")
            if reden := next((s["balansreden"] for s in details if s.get("balansreden")), None):
                rij["balansbeperking"] += " " + reden
        return set()

    def jaarbedragen(jaar, versies):
        # Ook een afgekeurde opgave telt mee voor het gemelde begrip.
        per_veld = defaultdict(list)
        for p, r in versies.items():
            for veld in set(r["gemeld"]) | r["bronposten"].keys():
                per_veld[veld].append(p)
        if not per_veld:
            return dict(jaar=jaar, bronposten={}, reden="Geen passende jaarbedragen.")

        actueel = {veld: actuele_opgaven(sleutels) for veld, sleutels in per_veld.items()}
        groep = {p for k, pubs in actueel.items() if k not in maatvelden or omzet in maatvelden for p, _ in pubs}
        recent = laatste(groep or {p for p, _ in versies})
        refs = [p.referentie for p in recent]
        rij = dict(jaar=jaar, schaal=1, referentie=", ".join(refs), verslag=leesbaar(refs),
                   opgaven=list(versies.values()), bronnen={}, bronposten={})
        if len(recent) == 1:
            rij.update(publicatie=recent[0].gepubliceerd, bekend_op=recent[0].bekend_op)
        # Vergelijk de uitleg per actuele opgave, ook als het bedrag zelf
        # ontbreekt. De samengestelde publicatienaam is alleen voor weergave.
        def gedeelde_reden(veld, sleutels):
            redenen = {versies[k].get("onderbouwing", {}).get(veld, {}).get("reden") for k in sleutels}
            return redenen.pop() if len(redenen) == 1 else None

        if resultaat not in actueel:
            reden = gedeelde_reden(resultaat, (k for k in versies if k[0] in recent))
            if reden:
                rij["onzeker"] = {resultaat: reden}
        perioden = rij["perioden"] = {}
        for veld, pubs in sorted(actueel.items()):
            bron = versies[pubs[0]]
            if not all(gelijk(bron, versies[p], veld) for p in pubs):
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = gedeelde_reden(veld, pubs) or (
                    f"Bedrag, periode of valuta van {veld.replace('_', ' ')} is onzeker in "
                    f"{leesbaar(p.referentie for p, _ in pubs)}.")
                continue
            # Een herhaald onderdeel is geen nieuw totaal. Toets wel of
            # iedere actuele deelopgave het gerapporteerde totaal nog staaft.
            delen = bron.get("samenstelling", {}).get(veld, ())
            afwijkend = {p[0].referentie for k in delen for p in actueel[k]
                         if p not in pubs and not all(gelijk(versies[q], versies[p], k) for q in pubs)}
            if afwijkend:
                rij[veld] = None
                rij.setdefault("onzeker", {})[veld] = (
                    f"De samenstelling van {veld} is onzeker in {leesbaar(afwijkend | {p.referentie for p, _ in pubs})}.")
                continue
            perioden[veld] = {k: bron[k] for k in ("start", "datum", "valuta")}
            rij[veld] = bron[veld]
            if veld in bron.get("onderbouwing", {}):
                rij.setdefault("onderbouwing", {})[veld] = bron["onderbouwing"][veld]
            rij["bronposten"][veld] = bron["bronposten"][veld]
            # Een herhaling laat eerdere gezamenlijke bevestigingen intact.
            aantallen = Counter(pub for pub, _ in per_veld[veld])
            rij["bronnen"][veld] = sorted(pub.referentie for pub, sleutel in per_veld[veld]
                                          if aantallen[pub] == 1 and gelijk(bron, versies[pub, sleutel], veld))

        return rij

    def maatcontext(rij, naam, velden):
        perioden = rij["perioden"]
        aanwezig = sorted(velden & perioden.keys())
        if len(aanwezig) < 2:
            return
        context = perioden[aanwezig[0]]
        if any(perioden[k] != context for k in aanwezig):
            details = ", ".join(
                f"{k.replace('_', ' ')} in {perioden[k]['valuta']} van {perioden[k]['start']} "
                f"t/m {perioden[k]['datum']} ({', '.join(rij['bronnen'][k])})" for k in aanwezig)
            rij[naam + "_reden"] = f"De jaarbedragen zijn niet vergelijkbaar ({details})."
        elif periode(context) != periode(rij):
            rij.setdefault("afwijkende_perioden", {})[naam] = context

    def kies(jaar, opties, vorige):
        versies = {(pub, sleutel): opgave(jaar, pub, sleutel, posten)
                   for pub, perioden in opties.items() for sleutel, posten in perioden.items()}
        rij = jaarbedragen(jaar, versies)
        perioden = rij.get("perioden")
        if not perioden:
            return rij
        baten = perioden.get(omzet)
        basis = perioden.get(resultaat) or baten or next(iter(perioden.values()))
        rij.update(basis)
        if maatvelden:
            maatcontext(rij, maat, maatvelden)
        if not omzet:
            maatcontext(rij, "rendement", perioden.keys() - maatvelden)
        if baten and basis != baten:
            rij.setdefault("afwijkende_perioden", {}).update({"omloop": baten, omzet: baten})
            refs = rij["bronnen"][omzet]
            omloop = dict(baten, jaar=jaar, referentie=", ".join(refs), bronnen={omzet: refs})
            omloop[omzet] = rij[omzet]
            rij["omloopbasis"] = kies_balans(omloop, versies, vorige, {omzet})
            maatcontext(rij, "marge", {resultaat, omzet})
            return kies_balans(rij, versies, vorige, {resultaat})
        return kies_balans(rij, versies, vorige, {resultaat, omzet} - {None})

    def aansluitbewijs(vorige, jaar, datum, valuta):
        # De vergelijkende post hoeft geen teller van de huidige maat te zijn.
        if not vorige or vorige["jaar"] != jaar - 1:
            return None, []
        for slot in (vorige, vorige.get("omloopbasis", {})):
            if slot.get("valuta") != valuta or slot.get("datum") != datum:
                continue
            per_post = [set(vorige["bronnen"][veld]) for veld in (omzet, resultaat)
                        if veld in vorige["perioden"] and periode(vorige["perioden"][veld]) == periode(slot)]
            if per_post:
                return slot, per_post
        return None, []

    def kies_balans(rij, versies, vorige, tellers):
        jaar, refs = rij["jaar"], rij["referentie"]
        datum = (date.fromisoformat(rij["start"]) - timedelta(days=1)).isoformat()
        for kant, dag in (("begin", datum), ("eind", rij["datum"])):
            rij[kant] = dict(datum=dag, referentie=refs, bronposten={})
        passend = {p: r for (p, sleutel), r in versies.items() if sleutel == periode(rij)}

        # Alleen bewijs voor de teller of de aansluiting maakt een opgave
        # tot openingsbron. De controle op correcties gebruikt alle dossiers.
        bronnen = rij["bronnen"]
        slot, per_post = aansluitbewijs(vorige, jaar, datum, rij["valuta"])
        aansluiting = set().union(*per_post)
        dossiers = aansluiting.union(*(bronnen.get(k, ()) for k in tellers))
        openingsbronnen = {p for p in passend if p.referentie in dossiers}
        zonder_opening = kies_stand(rij, "begin", openingsbronnen)
        kies_stand(rij, "eind", passend)

        if rij.get("balansbeperking") or "eind" not in bronnen:
            return rij

        if "begin" not in bronnen and slot and not volledig(slot["eind"]):
            # Bewaar bij een betwist slot alleen de onderliggende opgaven en reden.
            aansluiting = set()
            if slot["eind"].get("opgaven"):
                rij["begin"]["opgaven"] = slot["eind"]["opgaven"]
                rij["begin"]["referentie"] = slot["eind"]["referentie"]
                rij["balansbeperking"] = slot["balansbeperking"]
                return rij

        def onderbouwt(pub, veld):
            if pub.referentie not in bronnen.get(veld, ()):
                return False
            if not omzet or veld == omzet:
                return True
            # Het slot kan ook na de resultaatopgave een herziene omzet bevestigen.
            opgaven = [p for p, ander in passend.items() if omzet in ander["gemeld"]]
            bevestigd = laatste([p for p in opgaven if eerder(p, pub) or p.referentie in bronnen["eind"]])

            def ongewijzigd(a, b):
                links, rechts = a.get("omzetposten", {}), b.get("omzetposten", {})
                return gelijk(a, b, omzet) or (links and links.keys() == rechts.keys() and gelijk(a, b, resultaat)
                                               and all(Decimal(v) == Decimal(rechts[t]) for t, v in links.items()))

            return all(p.referentie in bronnen["eind"]
                       or (bevestigd and all(ongewijzigd(passend[q], passend[p]) for q in bevestigd))
                       for p in laatste(opgaven) if not eerder(p, pub))

        # Bij een herzien slot zonder eigen opening moeten beide verslagen
        # de teller en de beschikbare vergelijkingscijfers van het vorige jaar
        # bevestigen. De eerdere opening moet zelf het geldige vorige slot zijn.
        samen = set()
        if zonder_opening and slot and zelfde_stand(rij["begin"], slot["eind"]):
            samen = set.intersection(*per_post)

        def bevestigt_opening(pub, veld):
            if "begin" not in bronnen:
                return pub.referentie in aansluiting
            if pub.referentie in bronnen["begin"]:
                return True
            return (pub in zonder_opening and pub.referentie in samen
                    and bool(samen.intersection(bronnen["begin"], bronnen[veld])))

        bewijs = set()
        for p in passend:
            if p.referentie not in bronnen["eind"]:
                continue
            for veld in tellers:
                if onderbouwt(p, veld) and bevestigt_opening(p, veld):
                    bewijs.add(veld)
        # Bij een ongewijzigd resultaat kan de eerdere opening ook de
        # herziene omzet dragen als die samen met resultaat en slot is gemeld.
        if resultaat in bewijs and omzet in tellers and set(bronnen.get(omzet, ())).intersection(
                bronnen[resultaat], bronnen["eind"]):
            bewijs.add(omzet)
        if bewijs and "begin" not in bronnen:
            rij["begin"] = slot["eind"]
            rij["bronnen"]["begin"] = slot["bronnen"]["eind"]
        if not bewijs and any(rij.get(k) is not None for k in tellers):
            begin = rij["begin"]
            rij["begin"] = dict(datum=begin["datum"], referentie=begin["referentie"], bronposten={},
                                opgaven=begin.get("opgaven", []))
            bronnen.pop("begin", None)
            bedragen, slot = (leesbaar(r.split(", ")) for r in (refs, rij["eind"]["referentie"]))
            rij["balansbeperking"] = (
                f"De beginbalans van {jaar} is niet bevestigd in {bedragen}." if bedragen == slot else
                f"De beginbalans van {jaar} is niet bevestigd: de jaarbedragen staan in {bedragen} "
                f"en de eindbalans in {slot}.")
        elif bewijs:
            for veld, beperking in ((resultaat, "rendementsbeperking"), (omzet, "omloopbeperking")):
                if veld in tellers - bewijs and rij.get(veld) is not None:
                    rij[beperking] = (f"De balansstanden zijn niet bevestigd voor {veld.replace('_', ' ')} "
                                      f"uit {leesbaar(bronnen[veld])}.")
        return rij

    jaren = []
    for jaar, opties in sorted(per_jaar.items()):
        jaren.append(kies(jaar, opties, jaren[-1] if jaren else None))
    return jaren


def controleer_bedragen(staat, volgorde, posten, feiten):
    # Elke post komt maar één keer voor. Van onder naar boven blijft per
    # subtotaal precies het interval over dat alle onderliggende posten toelaten.
    intervallen = {}
    for tag in reversed(volgorde):
        waarde, marge = feiten.get(tag, (None, None))
        if waarde is None or marge is None or (tag in posten and posten[tag] != {waarde}):
            return f"Ontbrekend of tegenstrijdig XBRL-bedrag voor {tag}."
        laag, hoog = waarde - marge, waarde + marge
        if tag in staat:
            minimum = maximum = 0
            for deel, gewicht in staat[tag].items():
                links, rechts = intervallen[deel]
                if gewicht < 0:
                    links, rechts = rechts, links
                minimum += gewicht * links
                maximum += gewicht * rechts
            laag, hoog = max(laag, minimum), min(hoog, maximum)
            if laag > hoog:
                return f"{tag} en de onderliggende posten sluiten niet tegelijk aan binnen de bronprecisie."
        intervallen[tag] = laag, hoog


def sluit_aan(staat, totaal, posten, waarden, marges):
    # Toets een gerapporteerde uitsplitsing binnen de afronding per XBRL-feit.
    delen = staat[totaal]
    if any(t in posten and t not in waarden for t in delen):
        return False
    if not delen.keys() <= waarden.keys():
        return True
    verschil = waarden[totaal] - sum(waarden[t] * w for t, w in delen.items())
    marge = marges.get(totaal, 0) + sum(marges.get(t, 0) * abs(w) for t, w in delen.items())
    return abs(verschil) <= marge


def _eigen_begrippen(zipbestand, namen):
    # De locator verwijst naar een XML-id. Alleen het schema bepaalt de
    # begripsnaam en namespace, het JSON-verslag kiest zijn eigen prefix.
    begrippen = {}
    for info in zipbestand.infolist():
        if not info.filename.lower().endswith(".xsd"):
            continue
        if info.file_size > 32 * 1024 * 1024:
            raise ValueError("Te groot ESEF-schema.")
        schema = ElementTree.fromstring(zipbestand.read(info))
        prefixes = [p for p, uri in namen.items() if uri == schema.get("targetNamespace")]
        if len(prefixes) != 1 or prefixes[0] in ("ifrs-full", "us-gaap"):
            continue
        for element in schema.findall("{http://www.w3.org/2001/XMLSchema}element"):
            if element.get("id") and element.get("name"):
                begrippen[info.filename, element.get("id")] = prefixes[0] + ":" + element.get("name")
    return begrippen


def berekeningen(pakket, namespaces, per_rol=False):
    """Houd de afzonderlijke rekenstaten uit het rapportpakket gescheiden."""
    x = "{http://www.w3.org/1999/xlink}"
    linkbase = "{http://www.xbrl.org/2003/linkbase}"
    soorten = {linkbase + "calculationLink", linkbase + "definitionLink"}
    if per_rol:
        soorten.add(linkbase + "presentationLink")
    breder_smaller = "http://www.esma.europa.eu/xbrl/esef/arcrole/wider-narrower"
    staten = {} if per_rol else []
    ankers = set()
    try:
        with ZipFile(BytesIO(pakket.inhoud)) as zipbestand:
            begrippen = _eigen_begrippen(zipbestand, namespaces)
            for info in zipbestand.infolist():
                if not info.filename.lower().endswith(".xml"):
                    continue
                if info.file_size > 32 * 1024 * 1024:
                    raise ValueError("Te grote ESEF-linkbase.")
                xml = zipbestand.read(info)
                if b"calculationLink" not in xml and b"wider-narrower" not in xml and (
                        not per_rol or b"presentationLink" not in xml):
                    continue
                for link in ElementTree.fromstring(xml).iter():
                    if link.tag not in soorten:
                        continue
                    namen = {}
                    for loc in link.findall("{*}loc"):
                        schema, _, tag = loc.attrib[x + "href"].partition("#")
                        if re.match(r"https?://xbrl.ifrs.org/taxonomy/", schema):
                            tag = tag.replace("ifrs-full_", "ifrs-full:", 1)
                        else:
                            pad = posixpath.normpath(posixpath.join(posixpath.dirname(info.filename), schema))
                            tag = begrippen.get((pad, tag), f"#{pad}#{tag}")
                        namen[loc.attrib[x + "label"]] = tag
                    if link.tag.endswith("definitionLink"):
                        for arc in link.findall("{*}definitionArc"):
                            if arc.get("use") == "prohibited" or arc.get(x + "arcrole") != breder_smaller:
                                continue
                            paar = namen[arc.attrib[x + "from"]], namen[arc.attrib[x + "to"]]
                            if not any(tag.startswith("#") for tag in paar):
                                ankers.add(paar)
                        continue
                    if per_rol:
                        pre, staat = staten.setdefault(link.get(x + "role", ""), ({}, defaultdict(dict)))
                    else:
                        staat = defaultdict(dict)
                    if link.tag.endswith("presentationLink"):
                        for arc in link.findall("{*}presentationArc"):
                            if arc.get("use") != "prohibited":
                                van, naar = (namen[arc.attrib[x + k]] for k in ("from", "to"))
                                positie = Decimal(arc.get("order", "1"))
                                pre.setdefault(van, []).append((naar, positie, arc.get("preferredLabel")))
                        continue
                    for arc in link.findall("{*}calculationArc"):
                        if arc.get("use") == "prohibited":
                            continue
                        totaal = namen[arc.attrib[x + "from"]]
                        deel = namen[arc.attrib[x + "to"]]
                        gewicht = Decimal(arc.attrib["weight"])
                        if deel in staat[totaal] and staat[totaal][deel] != gewicht:
                            raise ValueError("Tegenstrijdige ESEF-rekenrelaties.")
                        staat[totaal][deel] = gewicht
                    if not per_rol:
                        staten.append(dict(staat))
    except (BadZipFile, ElementTree.ParseError, InvalidOperation, KeyError) as fout:
        raise ValueError("Onleesbare ESEF-rekenrelaties.") from fout
    return staten, ankers
