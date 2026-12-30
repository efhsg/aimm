"""De kaart Koers en jaarwinst in de vorm van `cijfer.py`: per reeks wat voor al haar punten geldt en per periode elk cijfer met zijn naam,
status, reden, berekening, voorbehoud en bron.

Rekent niets uit: de bedragen komen uit `prijs.py` en `koerswinst.py`. Elke periode loopt tot de laatste koersdag. `vanaf` zegt daarom per
reeks vanaf welk punt de periode telt.
"""

from bisect import bisect_left, bisect_right
from decimal import Decimal

from .cijfer import cijfer, reeks
from .herkomst import bron, formule
from .jaargrenzen import tekst_bij
from .kerncijfers import dagtekst as dag
from .koersverantwoording import ONBEVESTIGD, beginbronnen, dividendbron, doorloop, grens, koersbron, verhouding, wisselkoersbron
from .nietzinvol import woorden
from .notatie import gemeld, getal, jarenreeks, opsomming, per_aandeel
from .vaststelling import BEREKEND, GERAPPORTEERD, OMGEREKEND

_KANTEN = {"begin": "begin", "eind": "einde"}
_VERANDERING = "(einde ÷ begin − 1) × 100%"
_KOERS_WINST = "slotkoers ÷ winst per aandeel"
_MET_WISSELKOERS = "slotkoers × wisselkoers ÷ winst per aandeel"
_BEKEND = {"publicatie": "gepubliceerd", "register": "in het register sinds die dag; de publicatiedag is onzeker", "indiening": "ingediend bij de SEC",
           "bekend": "die dag aantoonbaar bekend", "onbekend": "het boekjaareinde; de dag van het verslag is niet vastgelegd"}
# Hoe een bedrag uit ESEF bekend werd.
_ESEF = {"register": "de registratie in ESEF op", "publicatie": "de publicatie in ESEF op"}
_AANTAL = ("geen", "één", "twee", "drie", "vier", "vijf")
_EEN_KOERS = "Met één vergelijkbare koers is er geen verandering te berekenen."


def _oud(maanden):
    return f"{maanden} {'maand' if maanden == 1 else 'maanden'} oud" if maanden else "minder dan een maand oud"


def splitsstappen(splitsingen):
    """Hoe elke splitsing een bedrag per aandeel omrekent; met `terug` naar de basis van ervoor."""
    return [f"{'×' if s.get('terug') else '÷'} {getal(Decimal(s['nieuw']) / Decimal(s['oud']), 8)} voor de splitsing {verhouding(s)} op {dag(s['datum'])}" for s in splitsingen]


def _zinnen(*delen):
    """De zinnen die er zijn, elk één keer."""
    return list(dict.fromkeys(zin for deel in delen for zin in (deel or ()))) or None


class _Kaart:
    """`verloop` is de uitkomst van `prijs._verloop` met die van `koers_en_winst`; `gegevens` heeft de koers, het begin, de splitsingen en de notering.
    `grenzen` zijn de jaargrenzen bij de bedragen van Verdienkracht."""

    def __init__(self, verloop, gegevens, grenzen):
        self.jaargrenzen = grenzen
        self.punten, self.perioden, self.dividend = verloop["punten"], verloop["perioden"], verloop["dividend"]
        self.koers, self.begin, self.splitsbron = gegevens["koers"], gegevens["begin"], gegevens["splitsingen"]
        self.notering, self.winst, self.valuta = gegevens["notering"], verloop["winst"], gegevens["koers"]["valuta"]
        self.grenzen = [grens(g, self.begin, self.splitsbron["bron"]) for g in verloop["grenzen"]]
        self.wissels = [(w["datum"], doorloop(w)) for w in self.begin.get("doorloop", ())]
        self.onbevestigd = self.begin["soort"] == "onbevestigd"
        self.gemeten = sorted(verloop["splitsingen"], key=lambda s: s["datum"])
        self.splitsingen = [self._splitsing(s) for s in self.gemeten]
        self.dividenden = sorted(self.dividend.get("lijst", ()), key=lambda d: d["datum"])
        self.vakken, self.wisselbronnen = self.winst["vakken"], gegevens["wisselbronnen"]
        self.per_vak = [self._vak(v) for v in self.vakken]
        self.per_jaar = {v["jaar"]: self._voorbehoud(v) for v in self.vakken}
        self.jaareinden = self._jaareinden()

    # ------------------------------------------------------------ de reeksen

    def _splitsing(self, s):
        """Eén splitsing in de lijn: of de bron haar al verwerkte, of hoe AIMM oudere koersen omrekent."""
        dienst = self.splitsbron["bron"]
        stappen = [f"{dag(z['datum'])}: geleverd {per_aandeel(z['geleverd'], self.koers['bronvaluta'], 8)}, in de lijn {per_aandeel(z['vergelijkbaar'], self.valuta, 4)}"
                   for z in (s["voor"], s["na"])]
        return cijfer(begrip=f"Splitsing {verhouding(s)}", peildatum=s["datum"],
                      woorden=f"al verwerkt door {dienst}" if s["verwerkt"] else f"oudere koersen × {getal(s['oud'], 6)} ÷ {getal(s['nieuw'], 6)}",
                      reden=f"{dienst} meldt {dag(s['gemeld'])}; koers en correctie gaan hier over" if s.get("gemeld") else None,
                      herkomst={"stappen": stappen, "bronnen": [bron(dienst, opgehaald_op=self.splitsbron.get("opgehaald_op"))]})

    def _dividend(self, d):
        onzeker = d.get("onzeker") and ["Niet vast te stellen op welke aandelenbasis dit dividend staat."]
        return cijfer(peildatum=d["datum"], waarde=d["waarde"], eenheid=d["valuta"], voorbehoud=onzeker or None)

    def _herziening(self, v):
        h = v.get("herzien")
        return h and (f"het jaarverslag over {h['verslag']} noemt {gemeld(h['waarde'], v['valuta'])}{', na een splitsing' if h.get('na_splitsing') else ''}; "
                      f"{gemeld(v['gemeld'], v['valuta'])} telt")

    def _uit_sec(self, v):
        """Of dit bedrag uit een SEC-verslag van vóór het eerste ESEF-verslag komt."""
        return v["bekend_soort"] == "indiening" and "gemeld" in v and any(a["bekend_soort"] in _ESEF for a in self.vakken)

    def _voorbehoud(self, v):
        """Wat elk cijfer begrenst dat op deze jaarwinst rust."""
        herziening = self._herziening(v)
        return _zinnen(
            [f"Winst {v['jaar']}: {herziening}."] if herziening else None,
            [f"Winst {v['jaar']}: alleen uit voortgezette activiteiten."] if v.get("voortgezet") and "gemeld" in v else None,
            [f"Winst {v['jaar']}: in het register sinds {dag(v['vanaf'])}; de publicatiedag is onzeker."] if v["bekend_soort"] == "register" else None,
            [f"Winst {v['jaar']}: uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag."] if self._uit_sec(v) else None,
            tekst_bij(self.jaargrenzen, "per_aandeel", v["jaar"]) if "gemeld" in v else None)

    def _vak(self, v):
        """Een jaarwinst vanaf de dag dat haar verslag bekend was: `gemeld` zoals het verslag haar noemt en `telt` op de aandelenbasis van de
        koers, of waarom zij niet telt."""
        verlies = v.get("soort") == "verlies"
        deelt = {"begrip": "verlies" if verlies else "winst", "periode": {"jaar": v["jaar"], "eind": v["eind"]}, "eenheid": v.get("valuta"), "per": "aandeel",
                 "basis": "voortgezette activiteiten" if v.get("voortgezet") else None}
        splitsingen, herziening = v.get("splitsingen") or (), self._herziening(v)
        uit = {"vanaf": v["vanaf"], "bekend": f"telt vanaf {dag(v['vanaf'])}: {_BEKEND[v['bekend_soort']]}", "leeftijd": v["leeftijd"],
               "telt": cijfer(**deelt, reden=v.get("reden"), **({"waarde": v["waarde"], "status": BEREKEND if splitsingen else GERAPPORTEERD,
                                                                 "opbouw": OMGEREKEND if splitsingen else None} if "waarde" in v else {}),
                              herkomst={"stappen": [*splitsstappen(splitsingen), f"= {per_aandeel(v['waarde'], v['valuta'], 8)} op de aandelenbasis van de koers"]}
                              if splitsingen else None)}
        if herziening:
            uit["herziening"] = herziening
        if "gemeld" in v:
            feit = v.get("feit")
            uitleg = [bron("jaarverslag", f"Vergelijkend cijfer uit het jaarverslag over {v['verslag']}.")] if feit and v.get("verslag") != v["jaar"] else []
            # Wat in `bekend` staat, hoeft er niet nog eens bij.
            voorbehoud = [z for z in self._voorbehoud(v) or () if "in het register" not in z]
            uit["gemeld"] = cijfer(**deelt, waarde=v["gemeld"], status=GERAPPORTEERD, voorbehoud=voorbehoud or None,
                                   herkomst={"feiten": [feit], "bronnen": uitleg} if feit else None)
        return uit

    def _wisselkoers(self, valuta, dag_, waarde):
        """De onafgeronde wisselkoers waarmee een winst in deze valuta op één dag is omgerekend."""
        return cijfer(begrip="Wisselkoers", peildatum=dag_, waarde=waarde, eenheid=f"{valuta} per {self.valuta}")

    def _wisselbron(self, valutas):
        return [wisselkoersbron(self.wisselbronnen[v]) for v in sorted(valutas)]

    def _jaareinden(self):
        """Koers / winst aan de laatste boekjaareinden, per jaareinde op de winst van het jaar zelf en die van het jaar ervoor. `eind` is het
        boekjaareinde, de peildatum van elk cijfer de handelsdag van de slotkoers. `invoer`: de bedragen waaruit de cijfers volgen. Bij verlies kan de slotkoers ontbreken."""
        strook = self.winst["strook"]
        aantal = strook["aantal"]
        vreemd = {e[k]["wisselkoers"]["naar"] for e in strook["jaareinden"] for k in ("ervoor", "zelf") if "wisselkoers" in e.get(k, ())}

        def punt(e):
            koers, invoer, winsten = e["koers"], {}, []
            if koers:
                invoer["slotkoers"] = cijfer(begrip="Slotkoers", peildatum=koers["datum"], waarde=koers["waarde"], eenheid=koers["valuta"], per="aandeel")
            for veld, jaar in (("ervoor", e["jaar"] - 1), ("zelf", e["jaar"])):
                if veld not in e:
                    continue
                winst, wissel, splitsingen = e[veld]["winst"], e[veld].get("wisselkoers"), e[veld].get("splitsingen")
                feit = winst.get("feit")
                invoer[f"winst_{veld}"] = cijfer(
                    begrip=f"Winst per aandeel {jaar}", periode={"jaar": jaar}, basis="voortgezette activiteiten" if winst.get("voortgezet") else None,
                    waarde=winst["waarde"], eenheid=winst["valuta"], per="aandeel", status=GERAPPORTEERD, herkomst={"feiten": [feit]} if feit else None)
                delen = [*([("slotkoers", ["invoer", "slotkoers"])] if koers else []), ("winst per aandeel", ["invoer", f"winst_{veld}"])]
                if wissel:
                    invoer[f"wisselkoers_{veld}"] = self._wisselkoers(wissel["naar"], koers["datum"], wissel["waarde"])
                    delen.append(("wisselkoers", ["invoer", f"wisselkoers_{veld}"]))
                oud = [zin for datum, zin in self.wissels if koers and datum > koers["datum"]]
                winsten.append(cijfer(
                    begrip=f"op winst {jaar}", peildatum=koers and koers["datum"], periode={"jaar": jaar}, waarde=e[veld].get("waarde"), woorden=woorden(e[veld]),
                    reden=e[veld].get("reden"), status=BEREKEND if "waarde" in e[veld] else None,
                    voorbehoud=_zinnen(self.per_jaar.get(jaar), [ONBEVESTIGD] if self.onbevestigd else None, oud, self._geen_strook()),
                    herkomst={**formule(_MET_WISSELKOERS if wissel else _KOERS_WINST, *delen),
                              # Zo komt de slotkoers op de aandelenbasis van deze winst.
                              **({"stappen": splitsstappen(splitsingen)} if splitsingen else {})}))
            return {"jaar": e["jaar"], "eind": e["eind"], "winsten": winsten, "invoer": invoer}

        return reeks(begrip=f"{_AANTAL[aantal] if aantal < len(_AANTAL) else aantal} jaareinden", voluit="Koers / winst eind boekjaar", eenheid="keer",
                     formule=_KOERS_WINST, reden=strook.get("reden"), herkomst={"bronnen": [koersbron(self.koers, self.notering), bron("jaarverslag"), *self._wisselbron(vreemd)]},
                     punten=[punt(e) for e in strook["jaareinden"]]) | {k: cijfer(waarde=strook[k], eenheid="keer", status=BEREKEND) for k in ("laagste", "hoogste") if k in strook}

    def _geen_strook(self):
        return [f"Geen grijze strook. {self.winst['strook']['reden']}"] if "reden" in self.winst["strook"] else None

    def uitkomst(self):
        begin = beginbronnen(self.begin, self.notering["isin"])
        wisselkoersen = self.winst["wisselkoersen"]
        per_dag = formule(_MET_WISSELKOERS if wisselkoersen else _KOERS_WINST, ("slotkoers", ["koers"]), ("winst per aandeel", ["winst"]),
                          *(("wisselkoers", ["wisselkoersen", v]) for v in wisselkoersen))
        return {
            "koers": reeks(begrip="Koers", voluit="slotkoers", eenheid=self.valuta, per="aandeel", punten=self.punten, voorbehoud=[ONBEVESTIGD] if self.onbevestigd else None,
                           herkomst={"bronnen": [koersbron(self.koers, self.notering), *begin]}),
            "dividend": reeks(begrip="Dividend per aandeel", eenheid=self.valuta, per="aandeel", reden=self.dividend.get("reden"), punten=[self._dividend(d) for d in self.dividenden],
                              herkomst={"bronnen": [dividendbron(self.dividend)] if "opgehaald_op" in self.dividend else [bron(self.dividend["bron"])]}) | {"peildag": "ex-datum"},
            "splitsingen": self.splitsingen,
            "winst": reeks(begrip="Winst per aandeel", voluit="Verwaterde winst per aandeel", per="aandeel", punten=self.per_vak,
                           reden=f"Geen jaarwinst in deze periode. {self.winst['reden']}" if "reden" in self.winst else None, herkomst={"bronnen": [bron("jaarverslag")]}),
            "koers_winst": reeks(begrip="Koers / winst", eenheid="keer", formule=per_dag["formule"], punten=self.winst["verhoudingen"], status=BEREKEND,
                                 herkomst={"invoer": per_dag["invoer"]}) | {
                "zonder": [{**cijfer(woorden=woorden(z), reden=z["reden"]), "dagen": z["dagen"]} for z in self.winst["zonder"]]},
            # Per winstvaluta de koers van elke dag waarop koers / winst een winst in die valuta omrekent.
            "wisselkoersen": {v: reeks(begrip="Wisselkoers", eenheid=f"{v} per {self.valuta}", punten=dagen, herkomst={"bronnen": self._wisselbron([v])})
                              for v, dagen in wisselkoersen.items()},
            "jaareinden": self.jaareinden,
            "perioden": {naam: self._periode(naam, v) for naam, v in self.perioden.items()},
            # Wat voor de hele lijn geldt, ook als een kortere periode er niet aan raakt.
            "toelichting": self._lijn([zin for _, zin in self.wissels], self.grenzen, None)}

    # ------------------------------------------------------------ één periode

    def _lijn(self, wissels, grenzen, korter):
        """Wat de koerslijn begrenst, zoals de kaart het onder de grafieken zegt."""
        let_op = {"kop": "Let op.", "tekst": f"De koersverandering betreft de getoonde reeks. {ONBEVESTIGD}"}
        return [*([let_op] if self.onbevestigd else []), *({"tekst": zin} for zin in (*([korter] if korter else []), *wissels, *grenzen))]

    def _periode(self, naam, v):
        (start, was), (eind, nu) = v["begin"], v["eind"]
        # Een splitsing of ISIN-wissel op de begindag zelf raakt de periode niet; een dividend evenmin.
        na = {"koers": bisect_left(self.punten, start, key=lambda p: p[0]), "dividend": bisect_right(self.dividenden, start, key=lambda d: d["datum"]),
              "splitsingen": bisect_right(self.gemeten, start, key=lambda s: s["datum"]), "winst": max(bisect_right(self.vakken, start, key=lambda w: w["vanaf"]) - 1, 0)}
        uitleg = self.grenzen if naam == "alles" or v["korter"] else []
        korter = v["korter"] and f"Kortere reeks: er zijn geen {'vergelijkbare ' if self.grenzen else ''}koersen over de hele {naam} jaar."
        wissels = [zin for datum, zin in self.wissels if datum > start]
        splitsingen = [f"{s['begrip']} op {dag(s['peildatum'])}: {s['woorden']}.{f' {s["reden"]}.' if 'reden' in s else ''}" for s in self.splitsingen[na["splitsingen"]:]]
        lijn = _zinnen([ONBEVESTIGD] if self.onbevestigd else None, [korter] if korter else None, wissels, uitleg, splitsingen)
        cijfers = self._koerscijfers(v, lijn, bool(splitsingen), na["dividend"])
        uit = {"periode": {"start": start, "eind": eind}, "vanaf": na, "cijfers": cijfers,
               "kort": [*(["kortere reeks"] if korter else []), *(["begin van de notering niet bevestigd"] if self.onbevestigd else [])]}
        if korter:
            uit["korter"] = korter
        toelichting = self._lijn(wissels, uitleg, korter)
        # Zonder verandering zegt het voorbehoud erbij niets.
        uit["toelichting"] = toelichting if v["verandering"] is not None else [t for t in toelichting if "kop" not in t]
        if "winst" in v:
            w, vakken = v["winst"], self.vakken[na["winst"]:]
            laatste = self.vakken[-1] if self.vakken else None
            leeftijd = laatste and f"Winst {laatste['jaar']} is {_oud(laatste['leeftijd'])}, gerekend van het einde van het boekjaar tot {dag(eind)}."
            onderbroken = self._onderbroken(w.get("zonder_wisselkoers"))
            cijfers |= self._winstcijfers(w, v, lijn, leeftijd, onderbroken)
            uit |= {**({"leeftijd": leeftijd} if leeftijd else {}), "winsttoelichting": self._winsttoelichting(vakken, onderbroken)}
            if not any(p[0] >= start for p in self.winst["verhoudingen"][-1:]):
                uit["zonder_koers_winst"] = "Koers / winst is op geen dag in deze periode te berekenen."
        uit["voorbehouden"] = self._alleen_bij_bedragen(cijfers, splitsingen)
        return uit

    def _koerscijfers(self, v, lijn, gesplitst, eerste_dividend):
        (start, was), (eind, nu), met = v["begin"], v["eind"], v.get("dividend")
        deelt = {"eenheid": self.valuta, "per": "aandeel"}
        periode = {"start": start, "eind": eind}
        open_ = v["verandering"] is None
        cijfers = {
            "slotkoers_begin": cijfer(begrip="Begin", voluit="Slotkoers aan het begin", peildatum=start, waarde=was, voorbehoud=lijn, **deelt),
            "slotkoers_eind": cijfer(begrip="Einde", voluit="Slotkoers aan het einde", peildatum=eind, waarde=nu, **deelt),
            "koersverandering": cijfer(
                begrip="Verandering zonder dividend", voluit="Koersverandering zonder dividend", periode=periode, basis="zonder dividend", waarde=v["verandering"], eenheid="%",
                reden=_EEN_KOERS if open_ else None, status=None if open_ else BEREKEND, voorbehoud=lijn,
                herkomst={**formule(_VERANDERING, ("begin", ["slotkoers_begin"]), ("einde", ["slotkoers_eind"])),
                          "stappen": [] if gesplitst else ["Geen splitsing toegepast in deze periode."]})}
        if not met:
            return cijfers
        som = {}
        if "som" in met:
            betaald = len(self.dividenden) > eerste_dividend
            som["dividend"] = cijfer(begrip="dividend", periode=periode, waarde=met["som"], status=BEREKEND, **deelt,
                                     woorden=None if betaald else "geen dividend in deze periode")
            stap = f"dividend samen {per_aandeel(met['som'], self.valuta, 8)}" if betaald else "Geen dividend in deze periode."
        return cijfers | som | {"met_dividend": cijfer(
            begrip="Verandering met dividend", voluit="Koersverandering met dividend", periode=periode, waarde=met.get("verandering"), eenheid="%", reden=met.get("reden"),
            status=BEREKEND if som else None, voorbehoud=lijn,
            herkomst={**formule("((einde + dividend) ÷ begin − 1) × 100%, zonder herbelegging", ("begin", ["slotkoers_begin"]), ("einde", ["slotkoers_eind"]),
                                *([("dividend", ["dividend"])] if som else [])), "stappen": [stap] if som else []})}

    def _winstcijfers(self, w, v, lijn, leeftijd, onderbroken):
        """De winst en koers / winst aan het begin en einde, hun veranderingen en waar de koersverandering vandaan kwam."""
        uit, valuta = {}, self.valuta
        winst, prijs, namen = {}, {}, {}
        for kant, naam in _KANTEN.items():
            z = w[kant]
            deelt = {"peildatum": z["datum"], **({"periode": {"jaar": z["jaar"]}} if "jaar" in z else {})}
            uit_winst = _zinnen(self.per_jaar.get(z.get("jaar")), [leeftijd] if leeftijd and kant == "eind" else None)
            winst[kant], prijs[kant] = uit_winst, _zinnen(lijn if kant == "begin" else None, uit_winst, self._geen_strook() if kant == "eind" else None)
            basis = "voortgezette activiteiten" if z.get("voortgezet") else None
            stappen = [f"{gemeld(z['gemeld'], z['valuta'])} volgens het jaarverslag", *splitsstappen(z["splitsingen"])] if z.get("berekend") else []
            uit[f"winst_{kant}"] = cijfer(
                begrip=f"Winst per aandeel aan het {naam}", **deelt, basis=basis, waarde=z.get("waarde"), eenheid=z.get("valuta"), per="aandeel",
                reden=None if "waarde" in z else z.get("zonder"), voorbehoud=uit_winst, herkomst={"stappen": stappen},
                **({"status": BEREKEND if z["berekend"] else GERAPPORTEERD, "opbouw": OMGEREKEND if z["berekend"] else None} if "waarde" in z else {}))
            if "waarde" not in z and "gemeld" in z:
                # Het verslag meldt het bedrag wel; het telt alleen niet.
                uit[f"winst_{kant}"]["herkomst"]["gemeld"] = cijfer(waarde=z["gemeld"], eenheid=z["valuta"], per="aandeel", status=GERAPPORTEERD)
            if "wisselkoers" in z or "geen_wisselkoers" in z:
                if "wisselkoers" in z:
                    uit[f"wisselkoers_{kant}"] = {**self._wisselkoers(z["valuta"], z["datum"], z["wisselkoers"]),
                                                  "herkomst": {"bronnen": self._wisselbron([z["valuta"]])}}
                omrekening = [f"÷ wisselkoers {getal(z['wisselkoers'], 8)} {z['valuta']} per {valuta} op {dag(z['datum'])}"] if "wisselkoers" in z else []
                uit[f"winst_{kant}_koersvaluta"] = cijfer(
                    begrip=f"Winst per aandeel aan het {naam} in {valuta}", **deelt, basis=basis, waarde=z.get("in_koersvaluta"), eenheid=valuta, per="aandeel",
                    status=BEREKEND if "in_koersvaluta" in z else None, reden=z.get("geen_wisselkoers"), voorbehoud=uit_winst,
                    herkomst={**formule("winst per aandeel ÷ wisselkoers", ("winst per aandeel", [f"winst_{kant}"]),
                                        *([("wisselkoers", [f"wisselkoers_{kant}"])] if "wisselkoers" in z else [])), "stappen": omrekening})
            namen[kant] = f"winst_{kant}_koersvaluta" if f"winst_{kant}_koersvaluta" in uit else f"winst_{kant}"
            bekend = "koers_winst" in z
            uit[f"koers_winst_{kant}"] = cijfer(
                begrip=f"Koers / winst aan het {naam}", **deelt, waarde=z.get("koers_winst"), eenheid="keer", woorden=woorden(z),
                reden=z.get("zonder"), status=BEREKEND if bekend else None, voorbehoud=prijs[kant], betekenis=self._positie(w) if kant == "eind" else None,
                herkomst={**formule(_KOERS_WINST, ("slotkoers", [f"slotkoers_{kant}"]), ("winst per aandeel", [namen[kant]])),
                          "stappen": [f"{per_aandeel(v[kant][1], valuta, 8)} ÷ {per_aandeel(z['in_koersvaluta'], valuta, 4)}"] if bekend else []})
        periode = {"start": v["begin"][0], "eind": v["eind"][0]}
        samen = {"winst": _zinnen(winst["begin"], winst["eind"]), "prijs": _zinnen(lijn, prijs["begin"], prijs["eind"], [onderbroken] if onderbroken else None)}

        def verandering(veld, begrip, delen, voorbehoud, namen_):
            deel = delen.get(veld)
            omgerekend = any(w[kant].get("berekend") for kant in _KANTEN)
            return {} if deel is None else {veld: cijfer(
                begrip=begrip, periode=periode, waarde=deel.get("waarde"), eenheid="%", woorden=deel.get("woorden"), reden=deel.get("reden"),
                status=None if "reden" in deel else BEREKEND, opbouw=OMGEREKEND if omgerekend and veld == "winst" else None, voorbehoud=voorbehoud,
                herkomst=formule(_VERANDERING, *((naam, [namen_[kant]]) for kant, naam in _KANTEN.items())))}

        uit |= verandering("winst", "Verandering winst per aandeel", w, samen["winst"], {k: f"winst_{k}" for k in _KANTEN})
        uit |= verandering("winst_in_koersvaluta", f"Verandering winst per aandeel in {valuta}", w, samen["winst"], namen)
        uit |= verandering("koers_winst", "Verandering koers / winst", w, samen["prijs"], {k: f"koers_winst_{k}" for k in _KANTEN})
        # Is koers / winst aan een kant niet zinvol, dan blijft de factor open om dezelfde reden als haar verandering.
        if (factoren := w.get("factoren")) or any(w[kant].get("niet_zinvol") for kant in _KANTEN):
            vreemd = any(f"winst_{kant}_koersvaluta" in uit for kant in _KANTEN)
            winstveld = "winst_in_koersvaluta" if vreemd else "winst"
            uit["koersfactor"] = cijfer(
                begrip="Samen de koersfactor", periode=periode, waarde=factoren and factoren["koers"], eenheid="factor", status=BEREKEND if factoren else None,
                reden=None if factoren else w["koers_winst"]["reden"], voorbehoud=samen["prijs"],
                herkomst={**formule(f"winstfactor{f' in {valuta}' if vreemd else ''} × factor koers / winst; elke factor is einde ÷ begin",
                                    *([("winst per aandeel", [winstveld])] if winstveld in uit else []), ("koers / winst", ["koers_winst"])),
                          "stappen": [" × ".join(getal(factoren[k], 4, 4) for k in ("winst", "koers_winst"))] if factoren else []})
        return uit | {"leeszin": cijfer(begrip="Waar de koersverandering vandaan kwam", periode=periode, woorden=w["leeszin"].get("tekst"), reden=w["leeszin"].get("reden"),
                                        status=None if "reden" in w["leeszin"] else BEREKEND, voorbehoud=samen["prijs"])}

    def _positie(self, w):
        """Waar koers / winst nu ligt tegenover de laatste jaareinden."""
        if (positie := w["positie"]) is None:
            return None
        naam = self.jaareinden["begrip"]
        return f"tussen de laagste en de hoogste van de {naam}" if positie == "ertussen" else f"{positie} dan aan elk van de {naam}"

    @staticmethod
    def _onderbroken(zonder):
        if not zonder:
            return None
        wanneer = (f"Op {dag(zonder['eerste'])}" if zonder["aantal"] == 1
                   else f"Op {zonder['aantal']} dagen van {dag(zonder['eerste'])} tot en met {dag(zonder['laatste'])}")
        return f"{wanneer} ontbreekt de wisselkoers van {zonder['van']} naar {opsomming(zonder['naar'])}. Koers / winst is daar onderbroken."

    def _winsttoelichting(self, vakken, onderbroken):
        """Wat de kaart onder de grafieken over de jaarwinsten van deze periode zegt. `terzijde`: raakt geen bedrag."""
        def opvolger(v):
            # Het verslag was al bekend, het bedrag dat telt pas in het volgende vak over hetzelfde boekjaar.
            return next((a for a in self.vakken if a["jaar"] == v["jaar"] and a["vanaf"] > v["vanaf"]), None)

        uit, open_ = [], {}
        for v in vakken:
            if "reden" in v and not opvolger(v):
                open_.setdefault(v["reden"], []).append(v["jaar"])
        uit += [{"kop": f"Winst {jarenreeks(jaren)} open.", "tekst": reden} for reden, jaren in open_.items()]
        if wachtend := [(v, opvolger(v)) for v in vakken if "reden" in v and opvolger(v)]:
            uit.append({"kop": "Winst tijdelijk open.", "tekst": "Het jaarverslag was al bekend, het bedrag dat telt nog niet aantoonbaar: " + ", ".join(
                f"{v['jaar']} van {dag(v['vanaf'])} tot {_ESEF.get(na['bekend_soort'], 'de indiening op')} {dag(na['vanaf'])}" for v, na in wachtend) + "."})
        if sec := [v for v in vakken if self._uit_sec(v)]:
            uit.append({"tekst": "Uit het IFRS-jaarverslag bij de SEC, van vóór het eerste ESEF-verslag: "
                        + "; ".join(f"winst {v['jaar']}, ingediend op {dag(v['vanaf'])}" for v in sec) + ". Latere winst komt uit ESEF."})
        if voortgezet := [v["jaar"] for v in vakken if v.get("voortgezet") and "gemeld" in v]:
            uit.append({"tekst": f"Winst {jarenreeks(voortgezet)}: alleen uit voortgezette activiteiten."})
        if onderbroken:
            uit.append({"tekst": onderbroken})
        if register := [v for v in vakken if v["bekend_soort"] == "register"]:
            uit.append({"terzijde": True, "tekst": "In het register sinds: " + ", ".join(
                f"verslag {v.get('verslag') or v['jaar']} op {dag(v['vanaf'])}" for v in register) + ". De publicatiedag is onzeker."})
        return uit

    def _alleen_bij_bedragen(self, cijfers, splitsingen):
        """De voorbehouden die de kaart alleen bij haar bedragen noemt, elk met de cijfers waarvoor zij gelden: een samenvatting zonder die
        bedragen zegt het zo eenmaal. Een verkeerde splitsing raakt de koers, een herziening de winst."""
        rust = {veld: c.get("voorbehoud") or () for veld, c in cijfers.items()} | {
            "jaareinden": [zin for e in self.jaareinden["punten"] for c in e["winsten"] for zin in c.get("voorbehoud", ())]}
        herzien = [f"Winst {v['jaar']}: {self._herziening(v)}." for v in self.vakken if v.get("herzien")]
        samen = {}
        for zin in (*splitsingen, *herzien, *(self._geen_strook() or ())):
            samen.setdefault(tuple(veld for veld, zinnen in rust.items() if zin in zinnen), []).append(zin)
        return [{"tekst": " ".join(zinnen), "bij": list(bij)} for bij, zinnen in samen.items() if bij]


def koerskaart(verloop, gegevens, grenzen):
    return _Kaart(verloop, gegevens, grenzen).uitkomst() if verloop["punten"] else {"perioden": {}}
