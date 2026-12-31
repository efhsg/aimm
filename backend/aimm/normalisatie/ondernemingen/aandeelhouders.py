"""Welke winst en hoeveel aandelen per boekjaar bij de verwaterde winst per aandeel horen.

Alles komt uit dezelfde publicatie en over dezelfde periode als de winst per aandeel van dat jaar. De teller volgt de bepaling van
de winst voor gewone aandeelhouders bij de boekwaarde (`boekwaarde/opbouw.py`). Staat daar alleen een bovengrens, dan is een
vergoeding op andere instrumenten `onzeker`, tenzij het verloop van het eigen vermogen bewijst dat er het hele jaar alleen gewoon
kapitaal was. Wijst de XBRL op zulke instrumenten, dan is de moederwinst `hoogstens` de teller. Een
aanwijzing is nooit een aftrek: een eigen begrip telt alleen via zijn verankering en niet op naam.
"""

from datetime import date, timedelta
from decimal import Decimal
from functools import partial
from typing import NamedTuple

from ...boekjaren import PRIJSJAREN
from .. import koppeltabellen
from ..boekwaarde.opbouw import Verslag, winst
from ..lezers.sec import indiening, regels
from ..lezers.xbrl import US_GAAP, beste_feit, boekjaar, per_aandeel, samengesteld, valuta
from ..per_aandeel import _feit, _getal, _jaarfeiten, _jaarlang
from ..publicaties import geldend
from ..xbrl import zonder_pakket

_IFRS, _IFRS_GEDEELD = koppeltabellen.ifrs("ondernemingen"), koppeltabellen.ifrs("gedeeld")
_US, _US_GEDEELD = koppeltabellen.us_gaap("ondernemingen"), koppeltabellen.us_gaap("gedeeld")
_AS, _MOEDERLID = (_IFRS_GEDEELD["boekwaarde"][k] for k in ("as", "aandeelhouderslid"))
AANDELEN = "aandelen"


class _Grondslag(NamedTuple):
    moeder: str
    groep: str
    minderheid: tuple      # winst of stand van minderheden: dan is de groepswinst niet van de moeder alleen
    afgestoten: tuple
    voortgezet: tuple      # (winst uit voortgezette activiteiten, dezelfde winst over alle activiteiten)
    voor_belasting: tuple  # winst vóór belasting en belasting: volgens de taxonomie alleen van voortgezette activiteiten
    belasting: str
    aantal: str
    tellers: tuple         # tabellen voor `winst`, in volgorde van voorkeur
    instrumenten: tuple    # standen van andere eigenvermogensinstrumenten
    vermogen: str          # het eigen vermogen van de aandeelhouders van de moeder
    verloop: dict          # kolommen en mutaties van het verloop van het eigen vermogen


_ESEF = _Grondslag(
    _IFRS_GEDEELD["winst_aandeelhouders"], _IFRS_GEDEELD["nettowinst"],
    (*(b for b in _IFRS["winstverdeling"] if b != _IFRS_GEDEELD["winst_aandeelhouders"]), _IFRS_GEDEELD["eigen_vermogen"]["minderheid"]),
    (_IFRS["afstoting"]["resultaat"],), ((_IFRS["kasstroom"]["groepswinst_voortgezet"], _IFRS_GEDEELD["nettowinst"]),),
    (_IFRS_GEDEELD["voor_belasting"],), _IFRS_GEDEELD["winstbelasting"], _IFRS["aandeelhouders"]["aantal"], (_IFRS_GEDEELD["boekwaarde"],),
    tuple(_IFRS_GEDEELD["boekwaarde"]["andere_instrumenten"]), _IFRS_GEDEELD["eigen_vermogen"]["aandeelhouders"],
    koppeltabellen.ifrs("vermogensverloop"))
_SEC = _Grondslag(
    _US_GEDEELD["nettowinst"], _US_GEDEELD["groepswinst"],
    (_US["kasstroom"]["minderheid"], _US_GEDEELD["eigen_vermogen"]["minderheid"]),
    tuple(_US["aandeelhouders"]["afgestoten"]),
    ((_US["kasstroom"]["groepswinst_voortgezet"], _US_GEDEELD["groepswinst"]), (_US["kasbrug"]["voortgezet_moeder"], _US_GEDEELD["nettowinst"])),
    (_US_GEDEELD["voor_belasting"], _US_GEDEELD["voor_belasting_oud"]), _US_GEDEELD["belasting"], _US["aandeelhouders"]["aantal"],
    ({**_US_GEDEELD["boekwaarde"], "winst_gewoon": _US["aandeelhouders"]["winst_gewoon"]}, _US_GEDEELD["boekwaarde"]),
    (*_US_GEDEELD["preferent_kapitaal"], _US_GEDEELD["per_aandeel"]["preferent_uitstaand"]),
    _US_GEDEELD["eigen_vermogen"]["aandeelhouders"], koppeltabellen.us_gaap("vermogensverloop"))


class _Publicatie(NamedTuple):
    """De feiten van één publicatie: (begrip, start of '', eind, eenheid, kolom) -> (bedrag, feit-id)."""
    referentie: str
    gepubliceerd: str | None
    bekend_op: str
    eind: str               # het einde van het eigen boekjaar
    feiten: dict
    grondslag: _Grondslag
    marge: object           # (sleutel, bedrag) -> de afronding volgens de XBRL-nauwkeurigheid, of None zonder bruikbare opgave
    kolommen: object        # () -> de bedragen in de kolommen van het eigen vermogen, met dezelfde sleutels
    andere_uitkering: frozenset = frozenset()
    pakketreden: str | None = None   # waarom onbekend is of een eigen begrip zo'n uitkering is
    geldt: bool = True      # niet aantoonbaar vervangen door een latere indiening over hetzelfde boekjaar
    onbeslist: str | None = None     # waarom de valuta van het eigen boekjaar niet vaststaat


def esef(uitsplitsingen, pakketten, bron):
    """Per referentie de feiten zonder uitsplitsing en in de kolommen van het eigen vermogen."""
    andere, uit = _IFRS["aandeelhouders"]["andere_uitkering"], {}
    publicaties, geldende = {p for per_pub in uitsplitsingen.values() for p in per_pub}, {}
    for einde in {p.verslagperiode for p in publicaties}:
        geldende[einde] = geldend([p for p in publicaties if p.verslagperiode == einde], bron)
    for pub in publicaties:
        geldig, onbeslist = geldende[pub.verslagperiode]
        opgaven = {}
        for per_pub in uitsplitsingen.values():
            for f in per_pub.get(pub, ()):
                eenheid = _per_aandeel(f.valuta_per_aandeel) or (AANDELEN if f.in_aandelen else f.valuta)
                if f.begrip and f.periode and eenheid and not (onbeslist and f.periode[1].isoformat() == pub.verslagperiode):
                    sleutel = f.begrip, f.periode[0], f.periode[1].isoformat(), eenheid, next(iter(f.uitsplitsing.values()), None)
                    opgaven.setdefault(sleutel, []).append((_getal(f.waarde), f.marge, f.id))
        feiten, marges = {}, {}
        for sleutel, gemeld in opgaven.items():
            if any(w is not None for w, *_ in gemeld):
                waarde, marges[sleutel] = beste_feit([g[:2] for g in gemeld])
                feiten[sleutel] = waarde, next((id for w, _, id in gemeld if w == waarde), None)
        staten, ankers, _ = pakketten[pub]
        smal = {andere, *(smal for breed, smal in ankers if breed == andere)}
        uit[pub.referentie] = _Publicatie(pub.referentie, pub.gepubliceerd, pub.bekend_op, pub.verslagperiode, feiten, _ESEF,
                                          lambda sleutel, _, marges=marges: marges.get(sleutel) or None,
                                          lambda feiten=feiten: {k: w for k, (w, _) in feiten.items() if k[-1]}, frozenset(smal), zonder_pakket(staten), pub in geldig, onbeslist)
    return uit, partial(_feit, bron)


def _per_aandeel(munt):
    return munt and f"{munt}/{AANDELEN}"


def sec(feiten, bron, bestanden, cik, bewijs):
    """Per dossiernummer van een 10-K de feiten zonder uitsplitsing uit Companyfacts. Dat bestand geeft geen nauwkeurigheid en geen
    kolommen; die komen uit de instantie van hetzelfde dossier. `bewijs`: dossiernummer -> (feiten per periode, staten)."""
    def marge(nummer, sleutel, waarde):
        begrip, start, eind, eenheid, _ = sleutel
        perioden, _ = bewijs(nummer)
        bedrag, marge = perioden.get((start or None, eind, eenheden.get(eenheid)), {}).get(begrip, (None, None))
        return marge or None if bedrag == waarde else None

    def kolommen(nummer):
        delen = {}
        indiening(bestanden, nummer, cik, delen, (_kolom, lambda tag, stroom: True))
        uit = {}
        for sleutel, per_lid in delen.items():
            start, eind, munt = sleutel[0] if len(sleutel) == 2 else ("", *sleutel[:2])
            uit.update({(sleutel[-1], start, eind, munt, lid): w for lid, w in per_lid.items()})
        return uit

    slot, eenheden = {}, {}
    for _, _, r in _jaarfeiten(feiten):
        slot[r["accn"]] = max(slot.get(r["accn"], ("", "")), (r["end"], r["filed"]))
    opgaven = {}
    for tag, munt, r in regels(feiten):
        eenheid = AANDELEN if munt == "shares" else valuta(munt) or _per_aandeel(per_aandeel(munt))
        if r["accn"] in slot and eenheid:
            eenheden[eenheid] = munt
            sleutel = samengesteld(US_GAAP, tag), r.get("start") or "", r["end"], eenheid, None
            opgaven.setdefault(r["accn"], {}).setdefault(sleutel, set()).add(_getal(r.get("val")))
    return {nummer: _Publicatie(nummer, ingediend, ingediend, eind, {
        k: (next(iter(w)) if len(w) == 1 else None, None) for k, w in opgaven.get(nummer, {}).items()}, _SEC, partial(marge, nummer), partial(kolommen, nummer))
        for nummer, (eind, ingediend) in slot.items()}, partial(_feit, bron)


def _kolom(leden, stroom):
    """De kolom van het eigen vermogen van een SEC-context. Een eigen lid houdt een herkenbaar niet-standaard label."""
    if leden and len(leden) == 1 and leden[0].as_ == _SEC.verloop["as"]:
        return leden[0].standaardlid or f"#{leden[0].lid and leden[0].lid[1]}"


def boekjaren(jaren, winsten, bewijzen):
    """Per boekjaar de winst voor aandeelhouders, de teller van de winst per aandeel, het gemelde aantal en een resultaat uit
    beëindigde activiteiten, of de reden waarom een bedrag openblijft. Deze bedragen volgen het verslag van de winst per aandeel, en dat
    kan een veel later verslag zijn met een herzien bedrag. Alleen in de boekjaren van Prijs, en alleen als het eigen of anders het
    volgende verslag iets anders geeft dan de bestaande teller, staat de winst daaruit in `aanvulling`. De bestaande bedragen blijven gelijk.
    Betreft de winst per aandeel van een jaar alleen voortgezette activiteiten, dan staat er het bewijs bij dat de winst dat ook doet. Prijs
    vraagt dat bewijs in al haar boekjaren zodra het voor één daarvan geldt."""
    publicaties, feit = bewijzen
    laatste = max((w["jaar"] for w in winsten), default=None)
    prijsjaren = range(laatste - PRIJSJAREN + 1, laatste + 1) if laatste else ()
    voortgezet, gelezen = {w["jaar"] for w in winsten if any(b.get("voortgezet") for b in w["bedragen"].values())}, {}
    if not voortgezet.isdisjoint(prijsjaren):
        voortgezet.update(prijsjaren)

    def lees(pub, *periode):
        """Elke publicatie en periode wordt eenmaal genormaliseerd."""
        sleutel = pub.referentie, *periode
        if sleutel not in gelezen:
            gelezen[sleutel] = _boekjaar(pub, *periode, feit, boekjaar(date.fromisoformat(periode[1])) in voortgezet)
        return gelezen[sleutel]

    per_jaar = {w["jaar"]: next((b["feit"] for b in w["bedragen"].values() if b.get("feit")), None) for w in winsten}
    onbeslist = {_verslagjaar(p): p.onbeslist for p in publicaties.values() if p.onbeslist}
    uit, eigen = [], set()
    for rij in jaren:
        aandeel = per_jaar.get(rij["jaar"])
        # Zonder winst per aandeel blijft de winst uit de winststaat van het jaar zelf staan.
        kern = next((r for r in (rij.get("kas", {}), rij) if "start" in r), None)
        periode = ((aandeel["start"], aandeel["eind"], aandeel["eenheid"]) if aandeel
                   else (kern["start"], kern["datum"], kern["valuta"]) if kern else None)
        pub = periode and (publicaties.get(aandeel["referentie"]) if aandeel else min(
            (p for p in publicaties.values() if p.geldt and p.eind == periode[1]), key=lambda p: (p.bekend_op, p.referentie), default=None))
        uit.append({"jaar": rij["jaar"], **({**lees(pub, *periode), **_marge_per_aandeel(pub, aandeel)} if pub else {
            "moederwinst": {"reden": rij.get("valutareden") or onbeslist.get(rij["jaar"]) or "Geen gelezen jaarverslag meldt de winst van de aandeelhouders over dit boekjaar."}})})
        if pub and _verslagjaar(pub) == rij["jaar"] and "waarde" in uit[-1]["teller"]:
            eigen.add(rij["jaar"])
    bekend = {j["jaar"]: j for j in uit}
    for jaar in prijsjaren:
        if jaar in eigen:
            continue
        aanvulling, bestaand = _aanvulling(jaar, [p for p in publicaties.values() if p.geldt], lees), bekend.get(jaar, {})
        if aanvulling and _kern(aanvulling) == _kern(bestaand):
            continue
        if not aanvulling and "waarde" in bestaand.get("teller", {}):
            aanvulling = {"teller": {"reden": f"De jaarverslagen over {jaar} en {jaar + 1} geven geen bruikbare winst voor aandeelhouders over {jaar}. "
                                              "Een later verslag kan haar hebben herzien en telt niet."}}
        if aanvulling:
            bekend[jaar] = {"jaar": jaar, **bestaand, "aanvulling": aanvulling}
    return [bekend[jaar] for jaar in sorted(bekend)]


def _marge_per_aandeel(pub, aandeel):
    """De opgegeven afronding van de winst per aandeel."""
    marge = aandeel and pub.marge((aandeel["begrip"], aandeel["start"], aandeel["eind"], _per_aandeel(aandeel["eenheid"]), None), Decimal(aandeel["waarde"]))
    return {"marge_per_aandeel": str(marge)} if marge else {}


def _kern(bron):
    """Wat Prijs van de winst van een jaar gebruikt, los van het verslag dat haar meldt. De afronding hoort daarbij: een later verslag kan
    hetzelfde bedrag nauwkeuriger opgeven en maakt een onzekere vergelijking dan ten onrechte zeker. Zonder opgave is de afronding van twee
    verslagen niet te vergelijken en telt het verslag zelf."""
    teller, afgestoten = bron.get("teller", {}), bron.get("afgestoten")
    return ("waarde" in teller and Decimal(teller["waarde"]), teller.get("status"), bron.get("start"), bron.get("eind"), bron.get("valuta"),
            bool(afgestoten), "voortgezet" in bron, [Decimal(f["marge"]) if "marge" in f else f.get("referentie") for f in teller.get("feiten", ())])


def _verslagjaar(pub):
    return boekjaar(date.fromisoformat(pub.eind))


def _aanvulling(jaar, publicaties, lees):
    """De teller over dit boekjaar uit het jaarverslag over het jaar zelf en anders uit dat over het volgende jaar, of None. Een later
    verslag kan het bedrag hebben herzien en telt niet."""
    for pub in sorted(publicaties, key=lambda p: (p.eind, p.bekend_op, p.referentie)):
        verslag = _verslagjaar(pub)
        if verslag not in (jaar, jaar + 1):
            continue
        begrippen = {pub.grondslag.moeder, pub.grondslag.groep, *(t["winst_gewoon"] for t in pub.grondslag.tellers)}
        perioden = {sleutel[1:4] for sleutel, (waarde, _) in pub.feiten.items() if sleutel[0] in begrippen
                    and waarde is not None and sleutel[4] is None and sleutel[1] and _jaarlang(*sleutel[1:3])
                    and boekjaar(date.fromisoformat(sleutel[2])) == jaar}
        # Twee perioden of valuta's voor hetzelfde boekjaar laten open welke geldt.
        if len(perioden) == 1 and "waarde" in (uit := lees(pub, *perioden.pop()))["teller"]:
            return {"verslag": verslag, **{k: uit[k] for k in ("start", "eind", "valuta", "teller", "afgestoten", "voortgezet") if k in uit}}
    return None


def _boekjaar(pub, start, eind, munt, feit, voortgezet=False):
    g = pub.grondslag

    def sleutel(begrip, stroom=True, eenheid=munt, lid=None, dag=eind):
        return begrip, start if stroom else "", dag, eenheid, lid

    def lees(*args, **opties):
        return pub.feiten.get(sleutel(*args, **opties), (None, None))[0]

    def bron(begrip, waarde, stroom=True, eenheid=munt, lid=None, dag=eind):
        _, id = pub.feiten.get(sleutel(begrip, stroom, eenheid, lid, dag), (None, None))
        uit = feit(pub.referentie, pub.gepubliceerd, pub.bekend_op, (start if stroom else "", dag), begrip, waarde, eenheid, id)
        marge = pub.marge(sleutel(begrip, stroom, eenheid, lid, dag), waarde)
        return {**uit, **({"lid": lid} if lid else {}), **({"marge": str(marge)} if marge else {})}

    verslag = Verslag(eind, munt, pub.bekend_op, lambda b, jaar=False: sleutel(b, jaar) in pub.feiten,
                      lambda b, jaar=False: lees(b, jaar), None, [], lambda b, w, jaar=False: bron(b, w, jaar), None)
    # Meldt het verslag niets over minderheden, dan is de groepswinst volledig van de moeder.
    moeder = g.groep if not verslag.gemeld(g.moeder, True) and not any(
        lees(b) or lees(b, False) for b in g.minderheid) else g.moeder
    uit = {"start": start, "eind": eind, "valuta": munt}
    if not verslag.gemeld(moeder, True):
        moederwinst = {"reden": "Het jaarverslag meldt de winst van de aandeelhouders van de moedermaatschappij niet als XBRL-bedrag."}
    elif (waarde := verslag.bedrag(moeder, True)) is None:
        moederwinst = {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor de winst van de aandeelhouders."}
    else:
        moederwinst = {"waarde": str(waarde), "feiten": [bron(moeder, waarde)],
                       **({"groepswinst": True} if moeder == g.groep else {})}
    tabel = next((t for t in g.tellers if verslag.gemeld(t["winst_gewoon"], True)), g.tellers[-1])
    teller = _teller(winst(verslag, tabel, moeder), _aanwijzing(pub, start, eind, munt, lees, bron))
    if teller.get("status") == "onzeker" and not pub.pakketreden and (verloop := _verloop(pub, start, eind, munt, lees, bron, moeder)):
        teller |= {"status": "bewezen", "verloop": verloop}
    uit |= {"moederwinst": moederwinst, "teller": teller}
    if (aantal := lees(g.aantal, eenheid=AANDELEN)):
        uit["aantal"] = {"waarde": str(aantal), "feit": bron(g.aantal, aantal, eenheid=AANDELEN)}
    if begrip := next((b for b in g.afgestoten if lees(b)), None):
        uit["afgestoten"] = bron(begrip, lees(begrip))
    elif any(verslag.gemeld(b, True) and lees(b) is None for b in g.afgestoten):
        uit["afgestoten"] = {"reden": "Het jaarverslag meldt tegenstrijdige bedragen voor het resultaat uit beëindigde activiteiten."}
    elif voortgezet and (feiten := _alleen_voortgezet(g, lees, bron)):
        uit["voortgezet"] = {"feiten": feiten}
    return uit


def _alleen_voortgezet(g, lees, bron):
    """De feiten die bewijzen dat de winst alleen voortgezette activiteiten omvat, of None. Dat een post voor beëindigde activiteiten
    ontbreekt, bewijst niets: het verslag kan er een eigen begrip voor gebruiken. Een gemelde winst uit voortgezette activiteiten moet
    gelijk zijn aan de hele winst. Ontbreekt zij, dan moet de winst vóór belasting min de belasting de hele winst geven."""
    paren = [(deel, geheel) for deel, geheel in g.voortgezet if lees(deel) is not None]
    if not paren:
        geheel = next((b for b in (g.groep, g.moeder) if lees(b) is not None), None)
        voor = next((b for b in g.voor_belasting if lees(b) is not None), None)
        if None in (geheel, voor, lees(g.belasting)) or lees(voor) - lees(g.belasting) != lees(geheel):
            return None
        return [bron(voor, lees(voor)), {**bron(g.belasting, lees(g.belasting)), "teken": -1}]
    return [bron(deel, lees(deel)) for deel, _ in paren] if all(lees(deel) == lees(geheel) for deel, geheel in paren) else None


def _teller(uitkomst, aanwijzing):
    if "waarde" not in uitkomst or not uitkomst.pop("grens", None):
        return {**uitkomst, **({"status": "bewezen"} if "waarde" in uitkomst else {})}
    uitkomst.pop("grens_reden")
    return {**uitkomst, "status": "hoogstens", "aanwijzing": aanwijzing} if aanwijzing else {**uitkomst, "status": "onzeker"}


def _verloop(pub, start, eind, munt, lees, bron, moeder):
    """De kolommen en totalen die bewijzen dat het eigen vermogen van de moeder het hele jaar alleen gewoon kapitaal en reserves bevatte,
    of None. De kolommen tellen op beide balansdatums op tot dat vermogen, en elke kolom loopt met bekende mutaties van begin- naar
    eindstand. De winst van het jaar staat in de reserves en elke kolom heeft een gemelde mutatie over het hele jaar: een ontbrekend
    verloop is geen nul. Een onbekende kolom of mutatie, of een som die niet sluit, laat de vraag open."""
    g, tabel = pub.grondslag, pub.grondslag.verloop
    if pub.grondslag is _SEC and (not any(lees(b, False) for b in _US_GEDEELD["boekwaarde"]["gewoon_kapitaal"])
                                  or any(lees(b, False) for b in _US_GEDEELD["boekwaarde"]["algemeen_kapitaal"])):
        return None
    begin = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
    richting = {**dict.fromkeys(tabel["erbij"], 1), **dict.fromkeys(tabel["eraf"], -1)}
    standen, mutaties = {}, {}
    for (begrip, van, tot, eenheid, lid), waarde in pub.kolommen().items():
        # Een gemelde nul in een bekende mutatie is ook verloop; in een andere kolom of post voegt zij niets toe.
        nul = waarde == 0 and not (lid in {*tabel["gewoon"], *tabel["reserves"]} and van and begrip in richting)
        if eenheid != munt or nul or lid in tabel["buiten_beeld"]:
            continue
        if not van and tot in (begin, eind) and begrip in tabel["standen"]:
            if standen.setdefault((lid, tot), waarde) != waarde:
                return None
        elif van and begin < van <= tot <= eind:
            # Een mutatie over een deel van het jaar telt niet mee in de som, maar toont wel een andere kolom.
            posten = mutaties.setdefault(lid, {})
            if (van, tot) == (start, eind):
                posten[begrip] = waarde
    leden = {lid for lid, _ in standen} | mutaties.keys()
    if None in standen.values() or not leden <= {*tabel["gewoon"], *tabel["reserves"]}:
        return None
    totaal = next((b for b in (g.vermogen, *(tabel["standen"] if moeder == g.groep else ())) if lees(b, False)), None)
    for dag in (begin, eind):
        som = sum((standen.get((lid, dag), 0) for lid in leden), Decimal(0))
        if not totaal or not any((lid, dag) in standen for lid in tabel["gewoon"]) or som != lees(totaal, False, dag=dag):
            return None
    winst_gemeld = {posten[b] for lid, posten in mutaties.items() if lid in tabel["reserves"] for b in (g.moeder, g.groep) if b in posten}
    if winst_gemeld != {lees(moeder)}:
        return None
    for lid in leden:
        posten = mutaties.get(lid, {})
        if not posten or None in posten.values() or not posten.keys() <= richting.keys():
            return None
        if standen.get((lid, begin), 0) + sum(richting[b] * w for b, w in posten.items()) != standen.get((lid, eind), 0):
            return None
    return {"kolommen": sorted(leden), "feiten": [bron(totaal, lees(totaal, False, dag=dag), False, dag=dag) for dag in (begin, eind)]}


def _aanwijzing(pub, start, eind, munt, lees, bron):
    """Het feit dat op andere eigenvermogensinstrumenten wijst, of None. Een mutatie tussen onderdelen van het eigen vermogen, zoals
    de toekenning van gratis aandelen, laat het totaal van de moeder gelijk en telt daarom niet."""
    for begrip in sorted(pub.andere_uitkering):
        for lid in (_MOEDERLID, None):
            if waarde := lees(begrip, lid=lid):
                return bron(begrip, waarde, lid=lid)
    dagen = eind, (date.fromisoformat(start) - timedelta(days=1)).isoformat()
    standen = [(b, None, e) for b in pub.grondslag.instrumenten for e in (munt, AANDELEN)]
    if pub.grondslag is _ESEF:
        standen += [(_IFRS_GEDEELD["eigen_vermogen"]["totaal"], lid, munt) for lid in _IFRS["aandeelhouders"]["andere_leden"]]
    for begrip, lid, eenheid in standen:
        for dag in dagen:
            if waarde := lees(begrip, False, eenheid=eenheid, lid=lid, dag=dag):
                return bron(begrip, waarde, False, eenheid=eenheid, lid=lid, dag=dag)
    return None
