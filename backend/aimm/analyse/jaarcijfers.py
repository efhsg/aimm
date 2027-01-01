"""De jaarbedragen die meer kaarten van Verdienkracht delen, elk eenmaal per boekjaar in de vorm van `cijfer`. De sleutel is de plaats van
het bedrag in de jaarrij, met een punt tussen elke stap."""

from decimal import Decimal

from .cijfer import cijfer
from .herkomst import formule
from .notatie import getal, jarenreeks, klein, miljoenen, opsomming, per_tekst
from .ontbrekend import ontbrekend_boekjaar, pakketredenen
from .vaststelling import BEREKEND
from .vergelijking import eerdere_opgaven

_OMZET, _KOSTPRIJS, _RESULTAAT, _KORTLOPEND = "Netto-omzet", "Kostprijs", "Bedrijfsresultaat", "Kortlopende verplichtingen"
_BANKPOSTEN = {"rente": "Netto rentebaten", "overig": "Overige baten", "kosten": "Bedrijfskosten"}
_KANTEN = {"begin": "Beginstand", "eind": "Eindstand"}


def _bedragen(posten):
    return {tag: Decimal(waarde) for tag, waarde in posten.items()}


def _uitleg_resultaat(rij):
    """Wat de belegger bij het bedrijfsresultaat moet weten: waarom dit bedrag geldt, wat verschoof en wat AIMM erbuiten laat."""
    keuze = rij.get("onderbouwing", {}).get("resultaat") or {}
    if not keuze.get("status"):
        return None
    zinnen, valuta = [keuze["reden"]] if keuze.get("reden") else [], rij.get("valuta")
    if keuze.get("van"):
        zinnen += [f"{keuze['van']} → {post}: {miljoenen(bedrag, valuta)}." for post, bedrag in _bedragen(keuze.get("herindeling") or {}).items()]
    if buiten := keuze.get("buiten"):
        herkomst, posten = rij["herkomst"]["resultaat"], _bedragen(keuze["posten"])
        namen = {f["begrip"]: f.get("naam") for f in (*herkomst.get("feiten", ()), *(herkomst.get("tegenproef") or {}).get("feiten", ()))}
        zinnen.append(f"Geen afzonderlijk bedrijfsresultaat gerapporteerd. AIMM laat in {rij['jaar']} "
                      f"{opsomming(f'{namen.get(tag) or tag} van {miljoenen(posten[tag], valuta)}' for tag in buiten)} buiten de berekening.")
    return " ".join(zinnen) or None


def _rekenstappen(rij):
    """De afleiding van het bedrijfsresultaat en haar controle uitgeschreven, met overal evenveel decimalen als het verslag."""
    keuze = rij.get("onderbouwing", {}).get("resultaat") or {}
    if not keuze.get("controle"):
        return None
    posten = _bedragen(keuze["posten"])
    delen = [posten[tag] for tag in rij["bronposten"]["resultaat"]]
    decimalen = max(len(getal(deel / 10**6, 8).partition(",")[2]) for deel in delen)

    def bedrag(waarde):
        return getal(Decimal(waarde) / 10**6, decimalen, decimalen).replace("−", "-")  # een streepje; het losse minteken trekt af

    def som(termen, uitkomst):
        tekst = "".join((" − " if teken < 0 else " + " if i else "") + (f"({bedrag(posten[tag])})" if posten[tag] < 0 else bedrag(posten[tag]))
                        for i, (tag, teken) in enumerate(termen))
        return f"{tekst} = {bedrag(uitkomst)}"

    if keuze.get("methode") is None:
        bruto, lasten, voor, overig = map(bedrag, delen)
        return ["Brutowinst − operationele lasten", f"{bruto} − ({lasten})",
                "Vóór belasting − netto niet-operationeel", f"{voor} − ({overig}) = {bedrag(keuze['controle'])}"]
    berekening, tegenproef = {
        "uitsplitsing": (f"{_RESULTAAT} uit de operationele posten", "Controle vanuit de gerapporteerde winst"),
        "omzet_min_lasten_exclusief_rente": (f"{_OMZET} − totale lasten + uitgesloten lasten",
                                             f"Vóór belasting + uitgesloten lasten − baten buiten de {klein(_OMZET)}")}[keuze["methode"]]
    return [berekening, som(keuze["berekening"], rij["resultaat"]), tegenproef, som(keuze["tegenproef"], keuze["controle"])]


def _post(rij, veld, begrip, open_reden=None, uitleg=None, status=None, stappen=None):
    """Een bedrag uit de publicatie, met de periode en valuta waarin het zelf is gemeld."""
    blok, periode = rij.get("herkomst", {}).get(veld) or {}, rij.get("perioden", {}).get(veld) or rij
    bekend = rij.get(veld) is not None
    return cijfer(begrip=begrip, periode={"jaar": rij["jaar"], **{naam: dag for naam, dag in (("start", periode.get("start")), ("eind", periode.get("datum"))) if dag}},
                  eenheid=periode.get("valuta"), waarde=rij.get(veld), status=(status or blok.get("status")) if bekend else None, opbouw=blok.get("opbouw"),
                  herkomst={**blok, **({"uitleg": uitleg} if uitleg else {}), **({"stappen": stappen} if stappen else {})} or None,
                  reden=None if bekend else ontbrekend_boekjaar(rij) or blok.get("reden") or open_reden or pakketredenen([rij], veld).strip() or f"{begrip} ontbreekt")


def _maat(rij, uitkomst, herkomst, begrip, eenheid):
    """Een verhouding die Analyse uit de bedragen van het jaar berekent."""
    bekend = "waarde" in uitkomst
    return cijfer(begrip=begrip, periode={"jaar": rij["jaar"]}, eenheid=eenheid, waarde=uitkomst.get("waarde"), reden=uitkomst.get("reden"),
                  status=BEREKEND if bekend else None, herkomst=herkomst if bekend else None,
                  voorbehoud=[uitkomst["voorbehoud"]] if uitkomst.get("voorbehoud") else None)


def _uitleg_stand(stand, toelichting):
    """Wat de balans zelf niet laat zien: welke uitsplitsing geldt en wat er in of buiten de stand valt."""
    zinnen, uitsplitsing = [], toelichting.get("uitsplitsing")
    if segment := stand.get("segmentactiva"):
        delen = _bedragen({k: segment[k] for k in ("groep", "afgestoten", "voortgezet")})
        groep, afgestoten = (getal(delen[k] / 10**6, 6) for k in ("groep", "afgestoten"))
        zinnen.append(f"Activa voortgezette activiteiten: groep {groep} − afgestoten {afgestoten} = {miljoenen(delen['voortgezet'], segment['valuta'])} "
                      f"({uitsplitsing}). {_KORTLOPEND} van de voortgezette activiteiten zijn onbekend.")
    elif deel := stand.get("voortgezet"):
        zinnen.append(f"De groep min de afgestoten activiteiten. {uitsplitsing} uit {deel['referentie']}.")
    if kwartaal := stand.get("kwartaal"):
        zinnen.append(f"Groepsbalans aan het einde van het eerste kwartaal, {kwartaal['datum']}.")
    if toelichting.get("kortlopend"):
        zinnen.append(f"{_KORTLOPEND} {toelichting['kortlopend']}.")
    return " ".join(zinnen) or None


def _standen(rij, balansen, uitkomst, basis, pad, wat=""):
    """De begin-, eind- en gemiddelde stand, met de dag van elke balans."""
    uit, boekjaar = {}, ontbrekend_boekjaar(rij)
    for kant, naam in _KANTEN.items():
        stand, blok = balansen.get(kant) or {}, uitkomst["herkomst"][kant]
        uitleg = _uitleg_stand(stand, uitkomst.get("toelichting", {}).get(kant, {}))
        uit[f"{pad}.{kant}"] = cijfer(
            begrip=f"{naam}{wat}", voluit=f"{naam} {basis}{wat}", periode={"jaar": rij["jaar"]}, peildatum=stand.get("datum"),
            basis="voortgezette activiteiten" if stand.get("voortgezet") else None, waarde=uitkomst.get(kant), eenheid=stand.get("valuta") or balansen.get("valuta"),
            status=BEREKEND if kant in uitkomst else None, reden=blok.get("reden") and (boekjaar or blok["reden"]), herkomst={**blok, **({"uitleg": uitleg} if uitleg else {})},
            voorbehoud=["Leasegrondslag wijkt af · buiten het gemiddelde"] if stand.get("leaseverschil") else None)
    blok = uitkomst["herkomst"]["gemiddeld"]
    uit[f"{pad}.gemiddeld"] = cijfer(begrip=f"Gemiddeld {basis}{wat}", periode={"jaar": rij["jaar"]}, waarde=uitkomst.get("gemiddeld"), eenheid=balansen.get("valuta"),
                                     status=BEREKEND if "gemiddeld" in uitkomst else None, reden=blok.get("reden") and (boekjaar or blok["reden"]), herkomst=blok)
    return uit


def _kapitaal(rij, kaart):
    """De posten, balansstanden en maten van het rendement, zoals de kaart van dit rekenmodel ze noemt."""
    uitkomst = rij["kapitaal"]
    posten = kaart.get("posten") or [(kaart["resultaat"], kaart["teller"]), (kaart["baten"], kaart["inkomsten"])]
    keuze = rij.get("onderbouwing", {}).get("resultaat") or {}
    uit = {veld: _post(rij, veld, naam, **({"uitleg": _uitleg_resultaat(rij), "status": keuze.get("status"), "stappen": _rekenstappen(rij)} if veld == "resultaat" else {})) for veld, naam in posten}
    uit |= _standen(rij, rij, uitkomst, kaart["basis"], "kapitaal")
    if "omloopbasis" in uitkomst:
        uit |= _standen(rij, rij["omloopbasis"], uitkomst["omloopbasis"], kaart["basis"], "kapitaal.omloopbasis", " voor de omloop")
    return uit | {f"kapitaal.{veld}": _maat(rij, uitkomst[veld], uitkomst["herkomst"].get(veld), naam, eenheid or "per 100") for veld, naam, eenheid in kaart["maten"]}


def _jaarmaat(rij, veld, analyse):
    """De maat die het rekenmodel bij het boekjaar zelf vastlegt, of waarom zij openblijft. Een voorbehoud bij de omzet geldt ook hier."""
    bekend = {"waarde": rij[veld], "voorbehoud": rij.get("voorbehoud")} if veld in rij else {"reden": rij.get("reden")}
    return _maat(rij, bekend, rij.get("herkomst", {}).get(veld), analyse["maat"], analyse["eenheid"])


def _verdeling(rij, per):
    """Waar elke 100 omzet blijft naast het bedrijfsresultaat. Leeg als de kosten niet in delen te splitsen zijn."""
    herkomst = {"kostprijs": formule(f"{_KOSTPRIJS} / {klein(_OMZET)} × 100", (_KOSTPRIJS, ["kostprijs"]), (_OMZET, ["omzet"])),
                "overig": formule(f"(Brutowinst − {klein(_RESULTAAT)}) / {klein(_OMZET)} × 100",
                                  ("Brutowinst", ["brutowinst"]), (_RESULTAAT, ["resultaat"]), (_OMZET, ["omzet"])),
                "verschil": formule(f"({_OMZET} − {klein(_KOSTPRIJS)} − brutowinst) / {klein(_OMZET)} × 100",
                                    (_OMZET, ["omzet"]), (_KOSTPRIJS, ["kostprijs"]), ("Brutowinst", ["brutowinst"]))}
    namen = {"kostprijs": _KOSTPRIJS, "overig": "Overige kosten per saldo", "verschil": "Sluit niet aan"}
    return {f"verdeling.{deel}": _maat(rij, {"waarde": waarde}, herkomst[deel], namen[deel], per) for deel, waarde in (rij.get("verdeling") or {}).items()}


def _lengte(van, tot, lengte):
    return f"{van} telt {lengte['van']} weken, {tot} telt er {lengte['tot']}"


def _margekaart(rijen, groei, gemiddeld):
    """Wat de kaart over deze periode bij haar bedragen zegt. `valuta`: die van de staven; een omzet in een andere valuta past niet op die schaal."""
    namen = {veld: klein(rijen[-1]["cijfers"][veld]["begrip"]) for veld in ("omzet", "resultaat", "marge")}
    omzet, reeksnaam = {r["jaar"]: r["cijfers"]["omzet"] for r in rijen}, f"Groei van de {namen['omzet']}"
    valuta = next((c["eenheid"] for c in reversed(omzet.values()) if c.get("waarde") is not None and c.get("eenheid")), None)
    opmerkingen, status, voorbehoud = [], [], []
    for r in rijen:
        jaar, c = r["jaar"], r["cijfers"]
        munt, reden = c["omzet"].get("eenheid"), groei["redenen"].get(str(jaar))
        opmerkingen += [(jaar, zin) for zin in (
            c["marge"].get("reden"), f"{_OMZET} in {munt}, niet op deze schaal" if c["omzet"].get("waarde") is not None and munt != valuta else None,
            f"{reeksnaam} niet vast te stellen: {reden}" if reden else None) if zin]
        status += [(jaar, f"{namen['resultaat']} {c['resultaat']['status']}")] if c["resultaat"].get("status") else []
        voorbehoud += [(jaar, r["voorbehoud"])] if r.get("voorbehoud") else []
    periode, lengtes = groei.get("periode"), groei["lengtes"]
    # Bij jaargroei gaat het om het boekjaar en zijn voorganger, bij periodegroei om begin- en eindjaar.
    ongelijk = [_lengte(int(jaar) - 1, jaar, lengte) for jaar, lengte in lengtes.items()]
    if periode and periode.get("lengte"):
        ongelijk.append(_lengte(periode["van"], periode["tot"], periode["lengte"]))
    ook = (f" en bij de groei van de {namen['omzet']} in {jarenreeks(groei['voorbehoud']['jaren'])}" if groei.get("voorbehoud") else "") + (
        f" en over {periode['van']}–{periode['tot']}" if periode and periode.get("voorbehoud") else "")

    def groeicijfer(waarde, reden, lengte, **over):
        return cijfer(begrip=reeksnaam, waarde=waarde, eenheid="%", reden=reden, status=BEREKEND if waarde is not None else None,
                      kort=["beperkt vergelijkbaar"] if lengte else None, **over)

    # Het eerste jaar heeft geen voorganger om mee te vergelijken; dat is geen open uitkomst.
    per_jaar = {jaar: groeicijfer(groei["jaren"].get(jaar), groei["redenen"].get(jaar), lengtes.get(jaar), periode={"jaar": int(jaar)})
                for jaar in map(str, omzet) if jaar in groei["jaren"] or jaar in groei["redenen"]}
    return {"valuta": valuta, "opmerkingen": per_tekst(opmerkingen), "status": " · ".join(f"{jaren}: {zin}" for jaren, zin in per_tekst(status)),
            "voorbehoud": [{"kop": "Voorbehoud", "tekst": f"bij de {namen['omzet']} en de {namen['marge']} van {jaren}{ook} · {zin}."} for jaren, zin in per_tekst(voorbehoud)],
            **({"beperkt": {"kop": f"{reeksnaam} beperkt vergelijkbaar:", "tekst": f"{'; '.join(dict.fromkeys(ongelijk))}. De groei is niet omgerekend."}} if ongelijk else {}),
            **({"gemiddelde": cijfer(begrip=f"Gemiddelde {namen['marge']}", periode={"jaren": gemiddeld["gemiddeld_jaren"]}, waarde=gemiddeld["gemiddeld"], eenheid="%",
                                     status=BEREKEND)} if "gemiddeld" in gemiddeld else {}),
            "groei": per_jaar, **({"periodegroei": groeicijfer(periode.get("groei"), periode.get("reden"), periode.get("lengte"),
                                                               periode={"van": {"jaar": periode["van"]}, "tot": {"jaar": periode["tot"]}})} if periode else {})}


def met_jaarcijfers(analyse):
    """Zet bij elk boekjaar de cijfers klaar. De status van een bronpost staat dan al in haar herkomst."""
    per = f"per 100 {klein(_OMZET)}"
    if any("kostprijs_per_100" in rij for rij in analyse["jaren"]):
        # Ook als elk jaar open is, zegt de kaart hoe de maat heet en wat zij deelt.
        analyse["klant"] = {"uitleg": f"{_KOSTPRIJS} {per} = {klein(_KOSTPRIJS)} / {klein(_OMZET)} × 100"}
    for rij in analyse["jaren"]:
        cijfers = _kapitaal(rij, analyse["kapitaal"]) if "kapitaal" in rij else {}
        if "kostprijs_per_100" in rij:
            maat = rij["kostprijs_per_100"]
            cijfers |= {"omzet": _post(rij, "omzet", _OMZET), "kostprijs": _post(rij, "kostprijs", _KOSTPRIJS, rij.get("kostprijs_reden")),
                        "kostprijs_per_100": _maat(rij, maat, maat.get("herkomst", {}).get("waarde"), f"{_KOSTPRIJS} {per}", per),
                        "brutowinst": _post(rij, "brutowinst", "Brutowinst"), "marge": _jaarmaat(rij, "marge", analyse), **_verdeling(rij, per)}
        elif analyse.get("model") == "bank":
            cijfers |= {**{veld: _post(rij, veld, naam) for veld, naam in _BANKPOSTEN.items()}, "ratio": _jaarmaat(rij, "ratio", analyse)}
        # Alleen een bank of verzekeraar toont dit bedrag.
        if "voor_belasting" in cijfers and (eerder := eerdere_opgaven(rij, "voor_belasting", analyse.get("grondslagbewijs") or ())):
            cijfers["voor_belasting"]["eerder"] = eerder
        if cijfers:
            rij["cijfers"] = cijfers
    for n, periode in ((analyse.get("kerncijfers") or {}).get("perioden") or {}).items():
        if rijen := [r for r in analyse["jaren"][-int(n):] if "marge" in r.get("cijfers", {})]:
            periode["margekaart"] = _margekaart(rijen, periode["omzet"], periode["marge"])
    return analyse
