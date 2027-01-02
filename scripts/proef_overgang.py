"""Een overgang van CIK naar LEI naspelen met de gewone route van Verdienkracht en nagebootste bronantwoorden.

Draait via scripts/proef_overgang.sh in de API-container van een testomgeving. Alleen het antwoord op elke
webaanvraag is nagebootst; ophalen, koppelingstoets, opslag, normalisatie en analyse zijn de echte code.
Proefaandelen A en B zijn fictief. Vóór de overgang geven de feiten van Genuine Parts (CIK 40987, us-gaap)
de boekjaren 2020 t/m 2024. De ESEF-verslagen van Ahold Delhaize, onder een fictieve LEI, geven 2020 t/m 2025.
Alles komt uit de gedeelde broncache. C is Apple (CIK 320193) uit dezelfde cache.
"""

import bz2
import io
import json
import sys
import zipfile
from collections import Counter
from urllib.error import HTTPError
from urllib.parse import parse_qs, unquote, urlsplit

from aimm import app
from aimm.noteringen import Notering
from aimm.ophalen import web
from aimm.opslag import Aandelen, Jaarcijfers, broncache, kenmerk

CIK, LEI, AHOLD = 40987, "PROEF09HOVERGANG0001", "724500C9GNBV20UYRX36"
A = ("USPROEF09HA1", "PROEFA.US", "Overgangsproef A")
B = ("NLPROEF09HB1", "PROEFB.AS", "Overgangsproef B")
C = ("US0378331005", "AAPL.US", "Apple")


class Antwoord(io.BytesIO):
    """Een webantwoord zonder compressie."""
    headers = {}


class Bronnen:
    """Het antwoord op elke webaanvraag. `lei`: FIRDS noemt de LEI van B. `verslagen`: ESEF-verslagen zijn bereikbaar."""

    def __init__(self, cache, items, *, cik=CIK, lei=True, verslagen=True):
        self.sec = cache.levering(items["GPC.US"]).bestanden
        self.esef = cache.levering(items["AD.AS"]).bestanden
        self.cik, self.lei, self.verslagen = cik, lei, verslagen
        self.gevraagd = Counter()

    def __call__(self, verzoek, timeout=None):
        adres = urlsplit(verzoek.full_url)
        pad = unquote(adres.path)
        bron, inhoud = self._antwoord(adres, pad)
        self.gevraagd[bron] += 1
        if inhoud is None:
            raise HTTPError(verzoek.full_url, 404, "nagebootst", None, None)
        return Antwoord(inhoud)

    def _antwoord(self, adres, pad):
        host = adres.hostname
        if host == "eodhd.com":
            return "EODHD", self._eodhd(pad.rsplit("/", 1)[1], parse_qs(adres.query)) if pad.startswith(("/api/search/", "/api/id-mapping")) else None  # geen koersen
        if host == "github.com":
            return "FinanceDatabase", bz2.compress("".join(
                ["isin,lei,cik,sector,industry_group,industry\n", *(f"{isin},,,Consumer Discretionary,Automotive,Auto Components\n" for isin, *_ in (A, B))]).encode())
        if host == "www.afm.nl":
            return "AFM", b"<register><vermelding><ISIN>NL0000000000</ISIN></vermelding></register>"
        if host == "api.gleif.org":
            return "GLEIF", b'{"data": []}'
        if host == "registers.esma.europa.eu":
            regels = [{"isin": B[0], "lei": LEI}] if self.lei else []
            return "FIRDS", json.dumps({"response": {"numFound": len(regels), "docs": regels}}).encode()
        if host == "filings.xbrl.org":
            if pad == "/api/filings":
                return "ESEF-register", self._fictief(self.esef["ESEF-register"].inhoud)
            return "ESEF-verslagen", self._verslag(pad.replace(LEI, AHOLD)) if self.verslagen else None
        if host == "xbrl.ifrs.org":
            return "IFRS-labels", None  # zonder labels blijven de cijfers bruikbaar
        if host == "data.sec.gov":
            return "SEC", self._companyfacts() if "companyfacts" in pad else self.sec["SEC-indieningen"].inhoud
        return "SEC-bijlagen", self._bijlage(pad)

    def _eodhd(self, vraag, query):
        """Zoeken noemt naam en valuta, ID Mapping het ISIN en de CIK. De LEI bij het ISIN geeft FIRDS."""
        isin, code, naam = next(n for n in (A, B) if n[0] == (query["filter[isin]"][0] if vraag == "id-mapping" else vraag))
        ticker, beurs = code.split(".")
        return json.dumps({"data": [{"symbol": code, "isin": isin, "lei": None, "cik": str(self.cik if code == B[1] else CIK)}]} if vraag == "id-mapping" else
                          [{"Code": ticker, "Exchange": beurs, "Name": naam, "Currency": "USD" if code == A[1] else "EUR", "ISIN": isin}]).encode()

    def _companyfacts(self):
        bron = json.loads(self.sec["SEC"].inhoud)
        for feiten in bron["facts"].values():
            for feit in feiten.values():
                feit["units"] = {munt: [r for r in regels if r.get("start", r["end"]) >= "2019-12-01"
                                        and r["end"] < "2025-01-31" and r["filed"] < "2025-12-01"]
                                 for munt, regels in feit["units"].items()}
        return json.dumps(bron).encode()

    def _bijlage(self, pad):
        map_, naam = pad.rsplit("/", 1)
        if not naam.endswith("-index.htm"):
            return self.sec[naam].inhoud
        nummer = naam.removesuffix("-index.htm")
        return "".join(f'<a href="{map_}/{n}">{n}</a>' for n in self.sec if n.startswith(nummer)).encode()

    @staticmethod
    def _fictief(inhoud):
        return inhoud.replace(AHOLD.encode(), LEI.encode())

    def _verslag(self, pad):
        inhoud = self.esef[pad].inhoud
        if pad.endswith(".json"):
            return self._fictief(inhoud)
        # Van het rapportpakket volstaan de taxonomie en haar linkbases.
        uit = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(inhoud)) as pakket, zipfile.ZipFile(uit, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as nieuw:
            for naam in pakket.namelist():
                if naam.endswith((".xml", ".xsd", ".json")):
                    nieuw.writestr(naam.replace(AHOLD, LEI), self._fictief(pakket.read(naam)))
        return uit.getvalue()


def aandeel(db, isin):
    rij = db.execute("SELECT id FROM aandelen WHERE isin = %s", (isin,)).fetchone()
    return rij[0] if rij else None


def ververs(notering, bronnen):
    isin, code, naam = notering
    web.urlopen = bronnen
    with app.verbinding() as db:
        id_ = aandeel(db, isin)
        if id_ is None:
            sys.exit("Zet de proef eerst klaar met de stap begin.")
        db.execute("""INSERT INTO opvragen (aandeel, code, bezig, begonnen_op) VALUES (%s, %s, true, now())
                      ON CONFLICT (aandeel, code) DO UPDATE SET bezig = true, fout = NULL, begonnen_op = now()""", (id_, code))
    app.verzamel(id_, code, isin, True)
    print(f"{naam} ververst; nagebootste aanvragen: {', '.join(f'{b} {n}×' for b, n in bronnen.gevraagd.items())}.")


def herstel_beginstand():
    """Verwijder alleen de vorige uitkomst van deze proef: de fictieve aandelen en hun leveringen, ook uit het
    register in de eigen opslag van deze testomgeving."""
    cache = broncache()
    if not cache.eigen:
        sys.exit("Geweigerd: deze proef bewaart alleen in de eigen opslag van een testomgeving.")
    with cache.bewaren():
        cache.verwijder_vermeldingen({kenmerk(v.item) for v in cache.register() if v.item["isin"] in (A[0], B[0])})
    sleutels = [f"CIK:{CIK}", f"LEI:{LEI}"]
    with app.verbinding() as db:
        vreemd = db.execute("""SELECT a.naam FROM registraties r JOIN aandelen a ON a.id = r.aandeel
                               WHERE r.onderneming = ANY(%s) AND NOT a.isin = ANY(%s)""",
                            (sleutels, [A[0], B[0]])).fetchall()
        if vreemd:
            sys.exit(f"Geweigerd: {', '.join(n for n, in vreemd)} gebruikt dezelfde CIK {CIK}. Verwijder dat aandeel "
                     "eerst uit deze testomgeving. Er is niets gewijzigd.")
        db.execute("DELETE FROM opvragen WHERE aandeel IN (SELECT id FROM aandelen WHERE isin = ANY(%s))", ([A[0], B[0]],))
        db.execute("DELETE FROM aandelen WHERE isin = ANY(%s)", ([A[0], B[0]],))
        db.execute("UPDATE ondernemingen SET actueel = NULL, opvolger = NULL WHERE sleutel = ANY(%s)", (sleutels,))
        for tabel in ("uitkomsten", "bestanden"):
            db.execute(f"DELETE FROM {tabel} WHERE levering IN (SELECT id FROM leveringen WHERE onderneming = ANY(%s))", (sleutels,))
        db.execute("DELETE FROM leveringen WHERE onderneming = ANY(%s)", (sleutels,))
        db.execute("DELETE FROM ondernemingen WHERE sleutel = ANY(%s)", (sleutels,))
        for isin, code, naam in (A, B):
            Aandelen(db).voeg_toe(Notering(isin, naam, *code.split("."), "USD" if code == A[1] else "EUR"))


def toon():
    with app.verbinding() as db:
        opslag = Jaarcijfers(db)
        for isin, code, naam in (A, B, C):
            id_ = aandeel(db, isin)
            sleutel = opslag.onderneming(id_) if id_ else None
            if not sleutel:
                continue
            uitkomst = opslag.uitkomst(opslag.actuele_levering(sleutel), "verdienkracht")
            jaren = [r for r in uitkomst["jaren"] if r.get("marge")]
            opvraag = db.execute("SELECT fout, begonnen_op FROM opvragen WHERE aandeel = %s AND code = %s", (id_, code)).fetchone()
            melding = app.melding(opslag, opslag.reeksen(sleutel), opslag.actuele_levering(sleutel), *(opvraag or ()))
            print(f"{naam} · {sleutel} · {uitkomst['bron']} · {uitkomst.get('grondslag')} · boekjaren {jaren[0]['jaar']}–"
                  f"{jaren[-1]['jaar']} · marge {float(jaren[-1]['marge']):.2f}% · opgehaald {uitkomst['opgehaald_op'][:19]} UTC"
                  + (f"\n  Melding: {melding}" if melding else ""))


def main(lijst, verwacht, stap):
    cache = broncache()
    items = {item["code"]: item for item in cache.selectie(lijst, verwacht)}
    if stap == "begin":
        herstel_beginstand()
        for notering in (A, B):
            ververs(notering, Bronnen(cache, items, lei=False))
        with app.verbinding() as db:
            apple = aandeel(db, C[0])
        if apple is None and app.zet_klaar(lijst, verwacht, C[1]):
            sys.exit(1)
    elif stap == "ververs-b":
        ververs(B, Bronnen(cache, items))
    elif stap == "ververs-a":
        ververs(A, Bronnen(cache, items))
    elif stap == "strijdig":
        for cik in (320193, 999):
            print(f"Bronantwoord voor B met CIK {cik}:")
            ververs(B, Bronnen(cache, items, cik=cik))
            toon()
        return
    elif stap == "onbruikbaar":
        ververs(B, Bronnen(cache, items, verslagen=False))
    toon()


main(*sys.argv[1:])
