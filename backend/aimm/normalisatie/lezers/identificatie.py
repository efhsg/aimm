"""Identificatie: EODHD, GLEIF en FIRDS, de nummers CIK, ISIN en LEI, en de noteringscode."""

import json
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import NamedTuple
from zoneinfo import ZoneInfo


def cik(waarde):
    """Een CIK van één tot tien cijfers, of None."""
    tekst = str(waarde).strip()
    if re.fullmatch(r"[0-9]{1,10}", tekst):
        return int(tekst) or None


def lei(waarde):
    """Een LEI van twintig hoofdletters of cijfers; anders ValueError."""
    if not isinstance(waarde, str) or not re.fullmatch("[A-Z0-9]{20}", waarde):
        raise ValueError("Ongeldig LEI.")
    return waarde


class OngeldigeIsin(NamedTuple):
    """Een vermelding die niet de vorm van een ISIN heeft. Ze is alleen gelijk aan dezelfde vermelding."""
    tekst: object


def isin(waarde):
    """Een ISIN als tekst, of OngeldigeIsin als de waarde niet de vorm van een ISIN heeft.

    Twee waarden zijn na deze controle gelijk precies als ze ervoor gelijk waren.
    """
    if isinstance(waarde, str) and re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", waarde):
        return waarde
    return OngeldigeIsin(waarde)


def _vermeld(waarde):
    """Een ISIN zoals EODHD het vermeldt, zonder witruimte en in hoofdletters; leeg als None."""
    tekst = str(waarde).strip().upper()
    return isin(tekst) if tekst else None


def land(isin):
    """De landcode waarmee een ISIN begint."""
    return isin[:2]


def noteringscode(code):
    """De code zonder beursachtervoegsel: `AAPL` uit `AAPL.US`."""
    return code.rsplit(".", 1)[0]


def beurscode(code):
    """Het beursachtervoegsel: `US` uit `AAPL.US`."""
    return code.rpartition(".")[2]


def sleutelsoort(tekst):
    """De soort van een opgeslagen AIMM-sleutel: `CIK` uit `CIK:320193`; leeg zonder soort."""
    soort, scheiding, _ = tekst.partition(":")
    return soort if scheiding else ""


class Eodhd(NamedTuple):
    """De algemene kenmerken van een aandeel bij EODHD."""
    groep: str
    sector: object
    industrie: object
    isins: frozenset      # de vermelde ISIN's, op vorm gecontroleerd
    isin: object          # het eerste vermelde ISIN zoals EODHD het levert, op vorm gecontroleerd
    hoofdticker: object
    code: object
    cik: int | None


def eodhd(inhoud):
    """De algemene kenmerken, of None als EODHD ze niet levert. ValueError bij een ongeldige levering."""
    bron = json.loads(inhoud)
    if not isinstance(bron, dict):
        raise ValueError("Ongeldige levering.")
    algemeen = bron.get("General")
    if not isinstance(algemeen, dict):
        return None
    groep = algemeen.get("GicGroup")
    nummers = {_vermeld(algemeen[k]) for k in ("ISIN", "Isin") if algemeen.get(k) is not None}
    nummers.discard(None)
    return Eodhd(groep.strip() if isinstance(groep, str) else "", algemeen.get("GicSector"),
                 algemeen.get("GicIndustry"), frozenset(nummers), isin(algemeen.get("ISIN") or algemeen.get("Isin")),
                 algemeen.get("PrimaryTicker"), algemeen.get("Code"), cik(algemeen.get("CIK")))


def _algemeen(inhoud, *velden):
    """De tekst van elk algemeen veld bij EODHD; None voor een ontbrekend of leeg veld."""
    algemeen = json.loads(inhoud).get("General")
    waarden = [algemeen.get(veld) if isinstance(algemeen, dict) else None for veld in velden]
    return tuple(w.strip() or None if isinstance(w, str) else None for w in waarden)


def notering(inhoud):
    """Naam en noteringsvaluta zoals EODHD ze bij de notering vermeldt; None voor een ontbrekend veld."""
    return _algemeen(inhoud, "Name", "CurrencyCode")


def gics(inhoud):
    """De GICS-sector en -industrie zoals EODHD ze noemt; None voor een ontbrekend veld. `Sector`, `Industry` en
    `GicSubIndustry` tellen niet: de eerste twee volgen een andere indeling en de laatste is onbetrouwbaar."""
    return _algemeen(inhoud, "GicSector", "GicIndustry")


def tekst(inhoud):
    """De platte tekst van een bestand."""
    return inhoud.decode(errors="replace").strip()


def namen(eodhd, gleif=None):
    """De naam bij EODHD en elke wettelijke en andere naam bij GLEIF, als kandidaat om op te zoeken."""
    uit = {notering(eodhd)[0]}
    for record in (json.loads(gleif).get("data") or ()) if gleif else ():
        entiteit = record["attributes"].get("entity") or {}
        uit |= {n.get("name") for n in (entiteit.get("legalName") or {}, *(entiteit.get("otherNames") or ()))}
    return uit - {None}


def gleif(inhoud):
    """Het LEI van elk GLEIF-record. ValueError als een record zijn eigen LEI niet bevestigt."""
    nummers = []
    records = json.loads(inhoud)["data"]
    for record in records or ():
        if record["attributes"]["lei"] != record["id"]:
            raise ValueError("Het GLEIF-record bevestigt zijn LEI niet.")
        nummers.append(lei(record["id"]))
    return nummers


def firds(inhoud):
    """Per FIRDS-regel het ISIN (op vorm gecontroleerd) en het LEI, of None zonder LEI.

    ValueError als het aantal regels niet klopt.
    """
    return [(isin(r["isin"]), lei(r["lei"]) if r.get("lei") else None) for r in _firdsregels(inhoud)]


def _firdsregels(inhoud):
    resultaat = json.loads(inhoud)["response"]
    regels = resultaat["docs"]
    if resultaat["numFound"] != len(regels):
        raise ValueError("Onvolledige FIRDS-levering.")
    return regels


def cfi(inhoud, verwacht=None):
    """De CFI-codes (veld `gnr_cfi_code`) die FIRDS vermeldt, elk eenmaal. ValueError bij een onvolledige levering
    of een ander ISIN dan `verwacht`."""
    regels = _firdsregels(inhoud)
    if verwacht and any(r["isin"] != verwacht for r in regels):
        raise ValueError("FIRDS noemt een ander ISIN.")
    return sorted({r["gnr_cfi_code"] for r in regels if r.get("gnr_cfi_code")})


class Handel(NamedTuple):
    """De handel in één effect op één handelsplaats volgens FIRDS."""
    isin: str
    mic: str
    soort: str | None
    start: date | None    # None als FIRDS geen eerste handelsdag noemt
    eind: date | None     # None zolang de handel loopt, of als FIRDS geen laatste handelsdag noemt
    naam: str = ""


def handel(inhoud):
    """Elke FIRDS-regel van een handelsplaats, ook een onvolledige: wie de regels weegt, beslist wat die twijfel betekent. ValueError als het aantal regels niet klopt."""
    def dag(moment):
        # Een middernacht in Europa staat in FIRDS soms als de avond ervoor in UTC. Het jaar 9999 betekent onbepaald.
        if moment and not moment.startswith("9999"):
            return datetime.fromisoformat(moment).astimezone(ZoneInfo("Europe/Amsterdam")).date()

    def laatste(moment):
        # Het einde van een handelsdag staat er als 23:59:59; omgerekend naar Amsterdam zou dat de dag erna zijn.
        return datetime.fromisoformat(moment).date() if moment and not moment.startswith("9999") else None

    return [Handel(r["isin"], r["mic"], effectsoort(r.get("gnr_cfi_code") or ""), dag(r.get("mrkt_trdng_start_date")),
                   laatste(r.get("mrkt_trdng_trmination_date")), r.get("gnr_full_name") or "")
            for r in _firdsregels(inhoud) if r.get("mic")]


def soortletters(namen):
    """Per effectnaam de letter van zijn soort, of None. FIRDS-namen hebben geen vaste vorm: een losse of laatste letter kan ook bij een
    rechtsvorm horen. Alleen namen die verder gelijk zijn en juist in één letter verschillen, wijzen hun soorten aan."""
    if len({len(naam) for naam in namen}) != 1:
        return None
    verschil = [tekens for tekens in zip(*(naam.upper() for naam in namen)) if len(set(tekens)) > 1]
    return list(verschil[0]) if len(verschil) == 1 and len(set(verschil[0])) == len(namen) and all("A" <= t <= "Z" for t in verschil[0]) else None


def effectsoort(code):
    """De soort van een effect volgens de eerste twee letters van zijn CFI-code (ISO 10962), of None."""
    return {"ES": "gewoon", "EP": "preferent", "ED": "certificaat"}.get(code[:2])


# Waar EODHD een groepsbedrag van een boekjaar noemt.
_GROEPSBEDRAGEN = {"omzet": ("Income_Statement", "totalRevenue"), "voor_belasting": ("Income_Statement", "incomeBeforeTax"),
                   "activa": ("Balance_Sheet", "totalAssets"), "aandeelhouders": ("Balance_Sheet", "totalStockholderEquity"),
                   "operationeel": ("Cash_Flow", "totalCashFromOperatingActivities")}


def groepsbedragen(inhoud):
    """Per jaareinde de groepsbedragen bij EODHD, zonder hun valutalabel: dat is niet betrouwbaar. Een onleesbaar of leeg bedrag ontbreekt."""
    uit, financien = {}, json.loads(inhoud, parse_float=Decimal).get("Financials")
    for naam, (staat, veld) in _GROEPSBEDRAGEN.items():
        jaren = financien.get(staat) if isinstance(financien, dict) else None
        jaren = jaren.get("yearly") if isinstance(jaren, dict) else None
        for dag, rij in jaren.items() if isinstance(jaren, dict) else ():
            try:
                bedrag = Decimal(str(rij[veld]))
                dag = date.fromisoformat(dag)
            except (InvalidOperation, KeyError, TypeError, ValueError):
                continue
            if bedrag.is_finite() and bedrag:
                uit.setdefault(dag, {})[naam] = bedrag
    return uit


def aandelen(inhoud):
    """(het aantal uitstaande aandelen, de gedateerde kwartaalcijfers, de gedateerde jaarcijfers) bij EODHD. Een gedateerd
    cijfer is (datum, aantal). Het aantal is None en een lijst leeg als EODHD het niet levert."""
    bron = json.loads(inhoud, parse_float=Decimal)

    def aantal(waarde):
        try:
            getal = Decimal(str(waarde))
        except InvalidOperation:
            return None
        return getal if getal.is_finite() and getal > 0 else None

    balans = (bron.get("Financials") or {}).get("Balance_Sheet") or {}
    kwartalen, jaren = ([(date.fromisoformat(dag).isoformat(), getal) for dag, stand in (balans.get(soort) or {}).items()
                         if (getal := aantal(stand.get("commonStockSharesOutstanding"))) is not None]
                        for soort in ("quarterly", "yearly"))
    return aantal((bron.get("SharesStats") or {}).get("SharesOutstanding")), kwartalen, jaren
