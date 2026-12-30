"""De posten tussen bedrijfsresultaat en groepswinst die één publicatie apart bewijst: het resultaat uit deelnemingen en de rente.

Eén publicatie bevestigt eerst bedrijfsresultaat, winstbelasting en groepswinst samen. Haar rekenrelaties, of de tegenproef van
het afgeleide bedrijfsresultaat, bewijzen daarna dat het hele bedrag van een post buiten dat resultaat valt, en met welk teken.
Elk bedrag is een bijdrage aan de winst: een last is negatief, een bate positief. Zonder dat bewijs blijft de post open.
"""

from collections import defaultdict
from decimal import Decimal

from .. import koppeltabellen
from ..publicaties import verslagmoment
from ..xbrl import bereik, sluit_aan, verslagnaam, zonder_pakket
from .rentelast import meldt_saldo, rentesoorten

# Per grondslag; True is IFRS.
_TABELLEN = {True: koppeltabellen.ifrs("ondernemingen"), False: koppeltabellen.us_gaap("ondernemingen")}
_NIET_SAMEN = "Geen publicatie bevestigt bedrijfsresultaat, winstbelasting en groepswinst samen."
_ANDERE_PERIODE = "Bedrijfsresultaat, winstbelasting en groepswinst betreffen niet dezelfde periode en valuta."
_GEEN_DEELNEMINGEN = "het verslag meldt het resultaat uit deelnemingen niet in de standaardpost daarvoor"
_GEEN_RENTE = "het verslag meldt geen brutorente en geen totale financieringslasten in een standaardpost"
_RENTESALDO = "het verslag meldt alleen een saldo van rentelasten en rentebaten"
_IN_RESULTAAT = "het verslag telt deze post al mee in het bedrijfsresultaat"
_ONBEWEZEN = "de rekenrelaties van het verslag bewijzen niet dat het hele bedrag buiten het bedrijfsresultaat valt en hoe het meetelt"


def vul_aan(jaren, verslagen):
    """Leg per jaar de posten vast, of waarom zij openblijven. `verslagen`: per referentie het Verslag."""
    for rij in jaren:
        if uit := _jaar(rij, verslagen):
            rij["winstposten"] = uit


def _jaar(rij, verslagen):
    """De nieuwste publicatie die de drie hoofdbedragen samen bevestigt, met haar posten. None als een hoofdbedrag openblijft."""
    belasting, kas = rij["winstbelasting"], rij.get("kas") or {}
    if rij.get("resultaat") is None or "bedrag" not in belasting or "groepswinst" not in kas.get("bedragen", {}):
        return None
    perioden = {tuple(p[k] for k in ("start", "datum", "valuta"))
                for p in (rij["perioden"]["resultaat"], belasting, kas.get("winstbron") or kas)}
    if len(perioden) > 1:
        return {"reden": _ANDERE_PERIODE}
    samen = set.intersection(*(set(b or ()) for b in (rij["bronnen"].get("resultaat"), belasting["bronnen"], kas.get("winst_bevestigd"))))
    if not (samen := [verslagen[r] for r in samen if r in verslagen]):
        # Een opgave zonder rapportpakket bevestigt geen bedrijfsresultaat en kan de ontbrekende zijn.
        pakketreden = next((r for o in rij["opgaven"] if o["referentie"] in verslagen
                            and (r := zonder_pakket(verslagen[o["referentie"]].staten))), None)
        return {"reden": pakketreden + "." if pakketreden else _NIET_SAMEN}
    periode, = perioden
    verslag = max(samen, key=lambda v: (verslagmoment(v.pub), v.pub.referentie))
    pub = verslag.pub
    opgave = next(o for o in rij["opgaven"] if o["referentie"] == pub.referentie and tuple(o[k] for k in ("start", "datum", "valuta")) == periode)
    tabel, feiten = _TABELLEN[bool(pub.verslagperiode)], verslag.perioden.get(periode, {})
    winststaat = _Winststaat(tabel, opgave, verslag.staten, feiten)
    return {"referentie": pub.referentie, "verslag": verslagnaam(pub), **dict(zip(("start", "datum", "valuta"), periode)),
            "deelnemingen": _deelnemingen(tabel, winststaat), "rente": _rente(tabel, winststaat, verslag.staten)}


def _deelnemingen(tabel, winststaat):
    post = tabel["deelnemingen"]
    if winststaat.bedrag(post) is None:
        return {"reden": _GEEN_DEELNEMINGEN}
    if bijdragen := winststaat.bijdragen([post]):
        return _uitkomst(winststaat, bijdragen)
    return {"reden": winststaat.waarom([post])}


def _rente(tabel, winststaat, staten):
    """De eerste rentesoort waarvan de publicatie plaats en teken van elke post bewijst."""
    tabel, feiten = tabel["weerbaarheid"], winststaat.feiten
    soorten = rentesoorten(tabel, feiten, staten)
    for soort in soorten:
        posten = [post for post, _ in soort["posten"]]
        if bijdragen := winststaat.bijdragen(posten, last=True):
            return {**_uitkomst(winststaat, bijdragen), "soort": soort["soort"], **({"uitleg": soort["uitleg"]} if soort["uitleg"] else {}),
                    **({"onbewezen": {post: str(winststaat.bedrag(post)) for post, _ in soort["onbewezen"]}} if "onbewezen" in soort else {})}
    if soorten:
        return {"reden": winststaat.waarom([post for post, _ in soorten[-1]["posten"]])}
    if any(winststaat.bedrag(post) is not None for post in tabel["rentelasten"]):
        return {"reden": _ONBEWEZEN}
    return {"reden": _RENTESALDO if meldt_saldo(tabel, feiten, staten) else _GEEN_RENTE}


def _uitkomst(winststaat, bijdragen):
    """`posten`: per begrip het gemelde bedrag en het teken waarmee dat aan de groepswinst bijdraagt."""
    return {"bedrag": str(sum(bijdragen.values()) + 0),
            "posten": [[post, 1 if bijdrage == winststaat.bedrag(post) else -1, str(winststaat.bedrag(post))] for post, bijdrage in bijdragen.items()]}


class _Winststaat:
    """Waar de posten van één publicatie staan ten opzichte van het gebruikte bedrijfsresultaat."""

    def __init__(self, tabel, opgave, staten, feiten):
        self.feiten = feiten
        self._waarden = {t: v for t, (v, _) in feiten.items() if v is not None}
        self._marges = {t: m for t, (_, m) in feiten.items() if m is not None}
        self._rollen = [cal for _, (_, cal) in sorted(staten.items())]
        # Per post elke plaats buiten het bedrijfsresultaat: (richting in de winst, rekenrelaties, totaal erboven).
        self._plaatsen = defaultdict(list)
        winsten = {*tabel["weerbaarheid"]["winst"], tabel["kasstroom"]["groepswinst"], tabel["kasstroom"]["groepswinst_voortgezet"]}
        self._volg(winsten, self._grens(tabel["bedrijfsresultaat"], opgave.get("herkomst", {}).get("resultaat", {})))

    def bedrag(self, post):
        return self._waarden.get(post)

    def _grens(self, bedrijfsresultaat, afleiding):
        """Het bedrag dat het bedrijfsresultaat in de winstberekening draagt. Bij een afgeleid resultaat is dat de winst waar de
        tegenproef begint, soms een eigen subtotaal; de andere termen vallen buiten het resultaat, met omgekeerd teken."""
        if proef := afleiding.get("tegenproef"):
            (grens, _), *rest = proef["termen"]
            buiten = {post: -teken for post, teken in rest}
            for post, richting in buiten.items():
                self._plaatsen[post].append((richting, None, None))
            binnen = [post for post, _ in afleiding["termen"] if post not in buiten]
        else:
            buiten, binnen, grens = {}, [bedrijfsresultaat], bedrijfsresultaat
        takken = defaultdict(set)
        for cal in self._rollen:
            for totaal, delen in cal.items():
                takken[totaal].update(delen.keys() - buiten.keys())
        self._binnen = bereik(takken, binnen)
        return grens

    def _volg(self, winsten, grens):
        # Vanaf de winst: wat naast de weg naar het bedrijfsresultaat staat, valt erbuiten.
        for cal in self._rollen:
            for winst in winsten & cal.keys():
                totaal = winst
                while totaal != grens and grens in bereik(cal, [totaal]):
                    weg = [t for t in cal[totaal] if grens in bereik(cal, [t])]
                    if len(weg) != 1 or cal[totaal][weg[0]] != 1:
                        break
                    for post, gewicht in cal[totaal].items():
                        if post != weg[0]:
                            self._plaats(post, gewicht, cal, totaal)
                    totaal = weg[0]
        # Ook een toelichting kan zo'n post verder uitsplitsen, zolang plaats en teken van de post zelf vaststaan.
        rij, gezien = list(self._plaatsen), set()
        while rij:
            post = rij.pop()
            if post in gezien or post not in self._waarden or not self.bijdragen([post]):
                continue
            gezien.add(post)
            richting = self._plaatsen[post][0][0]
            for cal in self._rollen:
                for deel, gewicht in cal.get(post, {}).items():
                    self._plaats(deel, richting * gewicht, cal, post)
                    rij.append(deel)

    def _plaats(self, post, richting, cal, totaal):
        if not any(plaats[1] is cal and plaats[2] == totaal for plaats in self._plaatsen[post]):
            self._plaatsen[post].append((richting, cal, totaal))

    def bijdragen(self, posten, last=False):
        """Per post haar bijdrage aan de groepswinst, als één plaats dat voor alle posten samen bewijst; anders None. Een `last` gaat er
        altijd af, ook als het verslag haar negatief meldt; dan moet de som juist zo sluiten."""
        if any(post in self._binnen or len({richting for richting, *_ in self._plaatsen.get(post, ())}) != 1 for post in posten):
            return None
        for _, cal, totaal in self._plaatsen[posten[0]]:
            richtingen = {post: next((r for r, c, t in self._plaatsen[post] if c is cal and t == totaal), None) for post in posten}
            if None in richtingen.values():
                continue
            gewogen = {post: richtingen[post] * self._waarden[post] for post in posten}
            uit = {post: -abs(w) for post, w in gewogen.items()} if last else gewogen
            omgekeerd = uit != gewogen
            if cal is None:
                if not omgekeerd:
                    return uit
                continue
            # De som van het totaal moet sluiten met deze bijdragen.
            waarden = self._waarden | {post: uit[post] * richtingen[post] for post in posten}
            volledig = cal[totaal].keys() | {totaal} <= waarden.keys()
            if (volledig or not omgekeerd) and (totaal not in waarden or sluit_aan(cal, totaal, self.feiten, waarden, self._marges)):
                return uit
        return None

    def waarom(self, posten):
        """Waarom deze posten geen bewezen bijdrage hebben."""
        return _IN_RESULTAAT if any(post in self._binnen for post in posten) else _ONBEWEZEN
