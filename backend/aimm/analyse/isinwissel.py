"""Wanneer twee bronregels één administratieve ISIN-wissel zijn, en wat dat met de gegevens van die rekening doet.

- **Bewijs.** Drie dingen samen: een openbaar beursbericht dat op die dag alleen een nieuwe naam of een nieuw ISIN meldt, één afboeking en één even grote
  bijboeking van een bewezen soort zonder geldbedrag, en een portefeuilleoverzicht van vóór en een van na de wissel waarvan de standen aansluiten op de boekingen ertussen. Ontbreekt
  er iets, dan blijft alles open en zegt `hints` wat.
- **Namen.** Noemt een export geen ISIN, dan koppelen alleen de overzichten de naam aan het oude en het nieuwe aandeel, en alleen voor deze twee regels.
- **Gevolg.** De boekingen van deze rekening gaan ongewijzigd naar de opvolger. Er komt geen boeking bij. Bronregels en overzichten van vóór de wissel
  noemen het oude ISIN; `vertaal` leest ze als de opvolger. `isin_toen` is het aandeel waaraan de regel op haar eigen dag is gekoppeld, ook als de belegger het aanwees. `isin_bron` is
  wat er letterlijk stond, of None als de export geen ISIN noemt.
- **Eén rekening.** Wat op een andere rekening staat, blijft bij het oude ISIN.

Een wissel heeft `datum`, `van`, `naar`, `bron`, `titel` en `kenmerken`: de afboeking en de bijboeking."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from unicodedata import combining, normalize

from .bezit import GELDSOORTEN, verplaats
from .kerncijfers import dagtekst
from .notatie import gemeld

_STUKKEN = ("uitvoering", "stukmutatie", "positie")
# De soorten die een administratieve wissel kunnen zijn. Een andere soort, zoals een ruil, bewijst dat niet.
_SOORTEN = {"af": ("zonder order", "overboeking", "deponering"), "bij": ("zonder order", "deponering")}
_STATUS = {"wacht_op_notering": "Kies hierboven een notering om de wissel te verwerken.", "nieuw": "Je bezit loopt door; er komt geen verkoop of aankoop bij.", "verwerkt": "Eerder verwerkt."}
WISSELGEVOLG = {"voorganger": "Je bezit liep door.", "opvolger": "Het bezit van deze rekening staat sindsdien bij de opvolger."}


def wisselstatus(w, nieuw, wacht):
    """Hoe ver deze wissel is, met de tekst voor de belegger. `nieuw`: nog niet eerder bevestigd. `wacht`: ISIN's die op een notering wachten."""
    status = "wacht_op_notering" if w["van"] in wacht else "nieuw" if w in nieuw else "verwerkt"
    return {"status": status, "tekst": _STATUS[status]}


def bron_isin(r):
    """Het ISIN dat de export zelf noemt, of None."""
    return None if r.get("zonder_isin") else r["isin_bron"] if "isin_toen" in r else r["isin"]


def naamdelen(tekst):
    return " ".join((tekst or "").casefold().split())


class Tegenspraak(ValueError):
    """Waarom de eigen boekingen een bewezen wissel niet toelaten."""


# -- Een wissel toepassen

def _regel(r, w, dag=None):
    """Een bronregel zoals zij na de wissel telt. `dag`: de dag van het portefeuilleoverzicht waarin zij staat."""
    if r["kenmerk"] in w["kenmerken"] and r["betekenis"] == "stukmutatie":
        return {**r, "betekenis": "wissel", "isin": w["naar"], "isin_bron": bron_isin(r), "isin_toen": w["van" if r["aantal"].startswith("-") else "naar"]}
    dag = dag or r["datum"]
    if r["isin"] == w["van"]:
        # De geldkant van de wissel staat op de dag zelf; dividend van vóór de wissel kan er ook na nog onder het oude ISIN staan.
        mee = dag and dag < w["datum"] if r["betekenis"] in _STUKKEN else r["betekenis"] != "afrekening" or dag and dag <= w["datum"]
        return {**r, "isin": w["naar"], "isin_bron": bron_isin(r), "isin_toen": r.get("isin_toen") or w["van"]} if mee else r
    if r["betekenis"] == "positie" and r["isin"] == w["naar"] and dag and dag < w["datum"] and not r.get("isin_toen"):
        return {**r, "gebrek": r["gebrek"] or f"Het overzicht noemt {w['naar']} al vóór de wissel van {dagtekst(w['datum'])}."}
    return r


def vertaal(bestanden, wissels, dag_van):
    """De bestanden zoals zij na deze wissels tellen. `dag_van(bestand)`: de dag van een portefeuilleoverzicht, anders None."""
    for w in wissels:
        bestanden = [{**b, "regels": [_regel(r, w, (dag := dag_van(b)) and dag.isoformat()) for r in b["regels"]]} for b in bestanden]
    return bestanden


def _bewaarde(opgeslagen, rekening, w, kopie):
    """De eerder bewaarde bronregels van deze rekening na de wissel. `kopie`: per splitsing die bij het oude aandeel blijft, haar nummer bij de opvolger."""
    uit = []
    for o in opgeslagen:
        if o["rekening"] == rekening and (r := _regel(o["regel"], w)) is not o["regel"]:
            o = {**o, "regel": r, "koppelingen": [{**k, "boeking": kopie.get(k["boeking"], k["boeking"])} for k in o["koppelingen"]]}
            if r["betekenis"] == "wissel":
                o |= {"open": None, "onzeker": False, "heropend": False, "koppelingen": [], "omgezet": True}
        uit.append(o)
    return uit


def _verhuis(registraties, rekeningen, rekening, w):
    """De registraties met de boekingen van deze rekening bij de opvolger, per verhuisd nummer het nieuwe ISIN, en de kopieën van splitsingen."""
    van, naar, dag = w["van"], w["naar"], date.fromisoformat(w["datum"])
    oud, nieuw = (registraties.get(isin, {"boekingen": [], "bronregels": []})["boekingen"] for isin in (van, naar))
    mee = [b for b in oud if rekening in (b["rekening"], b["naar"]) and b["soort"] != "splitsing"]
    if any(b["soort"] == "overboeking" for b in mee):
        raise Tegenspraak("Je boekte bij het oude ISIN een overboeking tussen rekeningen. Zonder bewijs van beide rekeningen blijven de boekingen daar staan.")
    if any(b["soort"] not in GELDSOORTEN and (b["datum"] is None or b["datum"] >= dag) for b in mee):
        raise Tegenspraak("Je boekte op of na de wissel nog stukken bij het oude ISIN.")
    if any(rekening in (b["rekening"], b["naar"]) and b["soort"] not in GELDSOORTEN and (b["soort"] == "beginpositie" or b["datum"] is None or b["datum"] < dag) for b in nieuw):
        raise Tegenspraak("Bij het nieuwe ISIN staat op deze rekening al een eigen historie van vóór de wissel of een beginpositie. AIMM voegt die niet samen.")
    # Een splitsing geldt voor alle rekeningen. Blijven er elders stukken bij het oude ISIN, dan geldt zij op beide plaatsen.
    def kern(b):
        return b["datum"], b["aantal"], b["deler"]
    splits, al = [b for b in oud if b["soort"] == "splitsing" and (b["datum"] is None or b["datum"] < dag)], {kern(b): b["id"] for b in nieuw if b["soort"] == "splitsing"}
    blijft = [b for b in oud if b not in mee and b not in splits]
    if {k for k in al if k[0] is None or k[0] < dag} - {kern(b) for b in splits}:
        raise Tegenspraak("Bij het nieuwe ISIN staat een splitsing van vóór de wissel die bij het oude ISIN ontbreekt.")
    if any(kern(s) not in al and (b["datum"] is None or s["datum"] is None or b["datum"] <= s["datum"]) for s in splits for b in nieuw if b["soort"] not in GELDSOORTEN):
        raise Tegenspraak("Een splitsing bij het oude ISIN past niet bij de boekingen die al bij het nieuwe ISIN staan.")
    hoogste = min([0, *(b["id"] for r in registraties.values() for b in r["boekingen"])])
    kopie, extra, gaan = {}, [], {b["id"]: naar for b in mee}
    for s in splits:
        if kern(s) in al:
            kopie[s["id"]] = al[kern(s)]
        elif blijft:
            hoogste -= 1
            kopie[s["id"]] = hoogste
            extra.append({**s, "id": hoogste})
        else:
            gaan[s["id"]] = naar
    # Staat de splitsing al bij de opvolger en blijft er verder niets achter, dan is zij bij het oude aandeel klaar.
    rest = oud if blijft else [b for b in oud if b["id"] not in kopie]
    reeksen = {isin: r["boekingen"] for isin, r in registraties.items()} | {van: rest, naar: [*nieuw, *extra]}
    na, fouten = verplaats(reeksen, rekeningen, gaan)
    if fouten:
        raise Tegenspraak("Je boekingen zijn niet samen naar de opvolger te brengen. " + " ".join(tekst for _, tekst in fouten))
    na = {van: rest, naar: reeksen[naar]} | na
    return {**registraties, **{isin: {"bronregels": [], **registraties.get(isin, {}), "boekingen": b} for isin, b in na.items()}}, gaan, kopie


def _vertaalde_keuzes(keuzes, w, dagen):
    """Wat de belegger bij het oude ISIN koos voor een regel van vóór de wissel, geldt voor de opvolger. `dagen`: per regelsleutel de dag."""
    def keuze(key, k):
        if not ((dag := dagen.get(key)) and dag < w["datum"]):
            return k
        return {**k, **{veld: w["naar"] for veld in ("isin", "voor") if k.get(veld) == w["van"]}}
    begin = {(w["naar"] if isin == w["van"] and b["datum"].isoformat() < w["datum"] else isin): b for isin, b in keuzes["begin"].items()}
    return {**keuzes, "regels": {k: keuze(k, wat) for k, wat in keuzes["regels"].items()}, "begin": begin, "herzien": w["naar"] if keuzes.get("herzien") == w["van"] else keuzes.get("herzien"),
            "opvolgers": {**{van: w["naar"] if naar == w["van"] else naar for van, naar in keuzes["opvolgers"].items()}, w["van"]: w["naar"]},
            "wissels": {**keuzes["wissels"], **dict.fromkeys(w["kenmerken"], w)}}


class Gegevens:
    """Wat het voorstel leest, zoals het na de toegepaste wissels telt. Elke toepassing geeft een nieuw geheel; het vorige blijft zoals het was."""

    def __init__(self, bestanden, opgeslagen, registraties, keuzes):
        self.bestanden, self.opgeslagen, self.registraties, self.keuzes = bestanden, opgeslagen, registraties, keuzes
        self.verplaatst = {}     # per verhuisd nummer het nieuwe ISIN

    def met(self, w, rekening, rekeningen, dag_van, boek):
        """`boek`: of ook de boekingen verhuizen. Bij een eerder bevestigde wissel is dat al gebeurd."""
        registraties, gaan, kopie = _verhuis(self.registraties, rekeningen, rekening, w) if boek else (self.registraties, {}, {})
        dagen = {f"{n}:{r['van']}": r["datum"] for n, b in enumerate(self.bestanden) for r in b["regels"]} | {f"s{o['id']}": o["regel"]["datum"] for o in self.opgeslagen}
        uit = Gegevens(vertaal(self.bestanden, [w], dag_van), _bewaarde(self.opgeslagen, rekening, w, kopie), registraties, _vertaalde_keuzes(self.keuzes, w, dagen))
        uit.verplaatst = {**self.verplaatst, **gaan}
        return uit


def isin_op(isin, dag, wissels):
    """Hoe dit aandeel op deze dag heette."""
    for w in reversed(wissels):
        if isin == w["naar"] and dag.isoformat() < w["datum"]:
            isin = w["van"]
    return isin


def wisselketen(wissels, isin):
    """De wissels waardoor bezit bij dit aandeel uitkwam, per rekening en de nieuwste eerst."""
    uit = []
    for rekening in dict.fromkeys(w["rekening"] for w in wissels):
        nu = isin
        for w in reversed([w for w in wissels if w["rekening"] == rekening]):
            if w["naar"] == nu:
                uit.append(w)
                nu = w["van"]
    return uit


def uit_bron(r):
    """De bronregel zoals zij vóór een wissel werd gelezen."""
    if "isin_toen" not in r:
        return r
    oud = {k: w for k, w in r.items() if k not in ("isin_bron", "isin_toen")}
    if r["betekenis"] == "wissel":
        return {**oud, "betekenis": "stukmutatie", "isin": r["isin_bron"]}
    return {**oud, "isin": r["isin_toen"]}


# -- Een wissel bewijzen

def _mutaties(g, rekening):
    """De regels die stukken wijzigen zonder order en nog niet zijn verklaard. Gelijke regels staan er zo vaak als in het bestand waar zij het vaakst staan."""
    bewaard = {o["regel"]["kenmerk"]: o for o in g.opgeslagen if o["rekening"] == rekening}
    keer, regels = defaultdict(Counter), {}
    def noteer(bron, key, r):
        if r["betekenis"] != "stukmutatie" or r["gebrek"] or not r["aantal"] or not r["datum"] or (o := bewaard.get(r["kenmerk"])) and o["open"] is None:
            return
        keuze = g.keuzes["regels"].get(key, {})
        keer[r["kenmerk"]][bron] += 1
        eerste = regels.setdefault(r["kenmerk"], {"r": r, "q": Decimal(r["aantal"]), "gekozen": set(), "bewaard": set(), "gekoppeld": False})
        if r.get("zonder_isin"):
            eerste["gekozen"] |= {keuze["isin"]} if keuze.get("isin") else set()
            eerste["bewaard"] |= {i for i in (o and o["regel"]["isin"], r["isin"]) if i}
        eerste["gekoppeld"] |= keuze.get("soort") == "koppel"
    for n, b in enumerate(g.bestanden):
        for r in b["regels"]:
            noteer(n, f"{n}:{r['van']}", r)
    for o in g.opgeslagen:
        if o["rekening"] == rekening:
            noteer("s", f"s{o['id']}", o["regel"])
    for m in regels.values():
        # Een nieuwe keuze vervangt wat eerder bij deze regel is bewaard.
        m["gekozen"] = m["gekozen"] or m["bewaard"]
    return [m for kenmerk, m in regels.items() for _ in range(max(keer[kenmerk].values()))]


def wisseldagen(bestanden, opgeslagen, rekening, vandaag):
    """De dagen waarvan de beursberichten nodig zijn: er wijzigden stukken zonder order en niets verklaart dat nog."""
    g = Gegevens(bestanden, opgeslagen, {}, {"regels": {}})
    return sorted({dag for m in _mutaties(g, rekening) if (dag := date.fromisoformat(m["r"]["datum"])) <= vandaag})


def _overzichten(g, rekening, dag_van):
    """Per dag de posities die een portefeuilleoverzicht op deze rekening noemt, ook als een eerdere import ze als beginstand overnam."""
    uit = [(dag, [r for r in b["regels"] if r["betekenis"] == "positie"]) for b in g.bestanden if (dag := dag_van(b))]
    eerder = defaultdict(list)
    for o in g.opgeslagen:
        if o["rekening"] == rekening and o["regel"]["betekenis"] == "positie" and o["open"] is None and o["regel"]["datum"]:
            eerder[date.fromisoformat(o["regel"]["datum"])].append(o["regel"])
    return sorted([*uit, *eerder.items()], key=lambda p: p[0])


def _namen(overzichten, isin):
    """De namen die in deze overzichten alleen bij dit ISIN horen."""
    bij = defaultdict(set)
    for _, regels in overzichten:
        for r in regels:
            bij[naamdelen(r["product"])].add(r["isin"])
    return {naam for naam, isins in bij.items() if naam and isins == {isin}}


def noemt_geld(r):
    """Of deze bronregel een losse geldbeweging is die geen bekende soort bij een aandeel is. Een onleesbaar bedrag kan er ook een zijn."""
    if r["betekenis"] not in ("geld", "onbekend"):
        return False
    delen = r.get("geld", [])
    return delen is None or any(Decimal(d["bedrag"]) for d in delen) or r["overzicht"] in ("geld", "rekening") and (r["bedrag"] is None or bool(Decimal(r["bedrag"])))


def kale_woorden(*teksten):
    """De woorden van deze teksten, los van leestekens, hoofdletters en accenten."""
    tekens = (c for c in normalize("NFKD", " ".join(t or "" for t in teksten)).casefold() if not combining(c))
    return "".join(c if c.isalnum() else " " for c in tekens).split()


def geld_bij_wissel(regels, kanten, isins, namen=frozenset()):
    """De geldbewegingen die het aandeel van deze wissel noemen op een dag van haar afboeking of bijboeking. Zonder leesbare dag kan zij erbij horen.
    `kanten`: de bronregels van de wissel. `namen`: hoe het aandeel nog meer heet. Alleen de volledige naam of een ISIN bewijst dat verband."""
    def dagen(*bron):
        return {r.get(veld) for r in bron for veld in ("datum", "valutadatum", "boekdatum")} - {None}

    wisseldag = dagen(*kanten)
    namen = {" ".join(woorden) for naam in (*namen, *(k["product"] for k in kanten)) if (woorden := kale_woorden(naam))}

    def noemt(r):
        woorden = kale_woorden(r["product"], r["omschrijving"], r["isin"], r.get("verwijzing"))
        # Een ISIN kan in groepen of tegen een ander woord aan staan; twaalf tekens met een controlecijfer zijn dan nog eenduidig.
        return any(isin.casefold() in "".join(woorden) for isin in isins) or any(f" {naam} " in f" {' '.join(woorden)} " for naam in namen)
    return [r for r in regels if noemt_geld(r) and noemt(r) and (not (eigen := dagen(r)) or eigen & wisseldag)]


def _geldverschil(af, bij):
    """Welk bedrag de afboeking en de bijboeking niet tegen elkaar wegstrepen, of None. Een bedrag met teken valt samen weg. Een nota of order zonder
    teken is aan beide kanten gelijk en, als zij niet nul is, gelijk aan de waarde in die valuta. Staat zij maar aan één kant, dan past zij bij haar waarde."""
    def toon(d):
        return f"{d['naam']} {gemeld(d['bedrag'], d['valuta'] or '').strip()}"

    saldo, los = defaultdict(Decimal), defaultdict(list)
    for r in (af, bij):
        for d in r["geld"]:
            if not d.get("hoort_bij"):
                saldo[d["naam"], d["valuta"]] += Decimal(d["bedrag"])
                continue
            waarde = next((w for w in r["geld"] if w["naam"] == d["hoort_bij"]), None)
            los[d["naam"]].append((d, waarde))
    if rest := [f"{naam} {gemeld(str(bedrag), munt)}" for (naam, munt), bedrag in saldo.items() if bedrag]:
        return f"samen blijft over: {', '.join(rest)}"
    for delen in los.values():
        groottes = [(q := abs(Decimal(d["bedrag"])), d["valuta"] if q else None) for d, _ in delen]
        if len(set(groottes)) > 1:
            return f"de twee kanten noemen {' en '.join(toon(d) for d, _ in delen)}"
        for (d, waarde), (q, munt) in zip(delen, groottes):
            # Een nul aan beide kanten zegt dat er niets is afgerekend.
            if not q and len(delen) > 1:
                continue
            w = abs(Decimal(waarde["bedrag"])) if waarde else None
            if w is not None and q != w and (not q or not w or waarde["valuta"] == munt):
                return f"{toon(d)} wijkt af van {toon(waarde)} in dezelfde regel"
            if q and len(delen) == 1 and (w is None or waarde["valuta"] != munt):
                return f"{toon(d)} staat maar aan één kant"
    return None


def _geen_wissel(a, b, van, naar, geldregels):
    """Waarom een even grote afboeking en bijboeking toch geen administratieve wissel bewijzen, of None."""
    for m, kant, isin in ((a, "af", van), (b, "bij", naar)):
        r, naam = m["r"], "afboeking" if kant == "af" else "bijboeking"
        if "mutatiesoort" not in r or "geld" not in r:
            return f"De {naam} is bewaard zonder haar soort en bedragen. Voeg de exports met de stukken en het geld van die dag opnieuw toe."
        if r["mutatiesoort"] not in _SOORTEN[kant]:
            return f"De export noemt de {naam} “{r['omschrijving'] or r['mutatiesoort']}”. Die soort bewijst geen administratieve wissel."
        if m["gekoppeld"]:
            return f"Je koos bij de {naam} een eigen splitsing of overboeking. Neem die keuze terug om de wissel te gebruiken."
        if m["gekozen"] - {isin}:
            return f"Je koos bij de {naam} {' en '.join(sorted(m['gekozen'] - {isin}))}, maar volgens het bericht hoort daar {isin}. Kies bij die regel {isin} of neem je keuze terug."
    if a["r"]["geld"] is None or b["r"]["geld"] is None:
        return "Een bedrag bij de afboeking of de bijboeking is niet te lezen."
    if verschil := _geldverschil(a["r"], b["r"]):
        return f"De bedragen bij de afboeking en de bijboeking vallen niet weg; {verschil}. Een administratieve wissel kost of levert geen geld."
    if a["r"]["kosten"] or b["r"]["kosten"]:
        return "De export noemt kosten bij de afboeking of de bijboeking. Een administratieve wissel kost geen geld."
    if geldregels:
        return f"Op die dag noemt de export ook een geldbeweging bij dit aandeel: “{geldregels[0]['omschrijving'] or geldregels[0]['product']}”."
    return None


def _spreekt_tegen(bericht):
    """Of een uitspraak in het bericht over een oud of nieuw ISIN niet past bij de wissel in de tabel."""
    (van, naar), = bericht["wissels"]
    return any((r["van"] == van) != (r["naar"] == naar) if r["van"] else r["naar"] != naar for r in bericht["relaties"])


def _weeg(bericht, berichten, mutaties, overzichten, dag, geldregels):
    """Het oordeel over één bericht: de wissel en de overzichten die haar moeten bevestigen, of welke regels openblijven en waarom."""
    (van, naar), = bericht["wissels"]
    voor, na = [o for o in overzichten if o[0] < dag], [o for o in overzichten if o[0] >= dag]
    namen = {van: _namen(voor, van), naar: _namen(na, naar)}
    vandeze = [m for m in mutaties if m["r"]["datum"] == bericht["datum"]]

    def past(m, isin):
        return naamdelen(m["r"]["product"]) in namen[isin] if m["r"].get("zonder_isin") else m["r"]["isin"] == isin

    af, bij = ([m for m in vandeze if past(m, isin) and (m["q"] < 0) == (isin == van)] for isin in (van, naar))
    tegen = [m for m in vandeze if m not in af and m not in bij and (past(m, van) or past(m, naar))]
    zonder = [m for m in vandeze if m["r"].get("zonder_isin") and m not in af and m not in bij]
    betrokken = [*af, *bij, *tegen]
    if not betrokken and not (zonder and any(a["q"] == -b["q"] for a in zonder for b in zonder)):
        return None
    wat = f"Eurex meldt op {dagtekst(bericht['datum'])} de wissel van {van} naar {naar}"
    uit = {"regels": betrokken or zonder, "namen": namen, "bij": bij, "af": af}

    def open_(reden, regels=None):
        return {**uit, "regels": regels or uit["regels"], "reden": f"{wat}. {reden}"}

    if not bericht["administratief"]:
        return open_("Het bericht meldt meer dan een nieuwe naam of een nieuw ISIN, of is niet volledig te duiden. Dat bewijst geen administratieve wissel.")
    if _spreekt_tegen(bericht):
        return open_("Het bericht spreekt zichzelf tegen: de tekst en de tabel noemen niet hetzelfde oude en nieuwe ISIN.")
    if any(b is not bericht and {van, naar} & set(b["isins"]) for b in berichten):
        return open_("Een ander bericht van die dag noemt hetzelfde aandeel. Daardoor staat niet vast dat de wissel alleen administratief is.")
    if not betrokken and voor and na:
        return None     # deze rekening heeft beide overzichten en noemt het aandeel niet
    mist = [tekst for tekst, lijst, isin in ((f"van vóór {dagtekst(bericht['datum'])} met {van}", voor, van), (f"van op of na {dagtekst(bericht['datum'])}", na, naar))
            if not lijst or isin == van and not any(r["isin"] == van and not r["gebrek"] for _, regels in lijst for r in regels)]
    if mist:
        return open_(f"Voeg het portefeuilleoverzicht {' en dat '.join(mist)} toe; zonder dat bewijs blijft de wissel open.", [*betrokken, *(m for m in zonder if m not in betrokken)])
    if any(r["isin"] == naar for _, regels in voor for r in regels) or any(r["isin"] == van for _, regels in na for r in regels):
        return open_("Een portefeuilleoverzicht noemt het nieuwe ISIN al vóór de wissel of het oude er nog na.")
    if not af or not bij:
        kant, isin = ("bijboeking", naar) if not bij else ("afboeking", van)
        ander = next((m["r"]["isin"] for m in vandeze if m["r"]["isin"] and m not in betrokken and af and m["q"] == -af[0]["q"]), None) if not bij else None
        extra = [m for m in vandeze if m["r"]["isin"] == ander] if ander else zonder
        return open_(f"Het bericht noemt {ander} niet als opvolgend aandeel." if ander else f"De {kant} van {isin} ontbreekt of is niet aan dat aandeel te koppelen.", [*betrokken, *extra])
    if len(af) > 1 or len(bij) > 1 or tegen:
        return open_("Meer dan één afboeking of bijboeking kan erbij horen.")
    (a,), (b,) = af, bij
    if a["q"] != -b["q"]:
        return open_("De afboeking en de bijboeking zijn niet even groot.")
    if reden := _geen_wissel(a, b, van, naar, geld_bij_wissel(geldregels, (a["r"], b["r"]), {van, naar}, namen[van] | namen[naar])):
        return open_(reden)
    # Zonder ISIN in de export moet een overzicht van na de wissel de opvolger zelf noemen; dat deed het al bij de naam.
    eind = next((n for n, (_, regels) in enumerate(na) if any(r["isin"] == naar for r in regels)), 0)
    return {**uit, "wissel": {"datum": bericht["datum"], "van": van, "naar": naar, "bron": bericht["bron"], "titel": bericht["titel"], "kenmerken": [a["r"]["kenmerk"], b["r"]["kenmerk"]]},
            "aantal": b["q"], "toets": [voor[-1], *na[:eind + 1]], "open": open_}


def _sluit(toets, wissel, aantal, stand_op):
    """Waarom de standen niet aansluiten, of None. `stand_op(isin, dag)`: de stand als de wissel geldt."""
    van, naar, dag = wissel["van"], wissel["naar"], date.fromisoformat(wissel["datum"])
    doelen = [(dag - timedelta(days=1), Fraction(aantal))]
    for moment, regels in toets:
        deze = [r for r in regels if r["isin"] == (van if moment < dag else naar)]
        if len(deze) > 1 or any(r["gebrek"] for r in deze) or not deze and any(not r["isin"] for r in regels):
            return f"De stand in het portefeuilleoverzicht van {dagtekst(moment.isoformat())} is niet te lezen."
        doelen.append((moment, Fraction(deze[0]["aantal"]) if deze else Fraction(0)))
    for moment, q in doelen:
        stand = stand_op(naar, moment)[0]
        if stand is None:
            return f"De stand op {dagtekst(moment.isoformat())} staat niet vast, omdat een andere bronregel nog openstaat of de historie niet aansluit. Werk die eerst af."
        if Fraction(stand["exact"]) != q:
            return f"De standen sluiten op {dagtekst(moment.isoformat())} niet aan op de boekingen ertussen."
    return None


def herken(g, berichten, rekening, rekeningen, dag_van, stand_bij):
    """Welke wissels vaststaan. `berichten`: per dag de beursberichten; een dag die ontbreekt, was niet te raadplegen. `stand_bij(gegevens, naar)` geeft de
    functie die een stand bepaalt alsof deze gegevens gelden.

    Geeft de bewezen wissels, per kenmerk van een open regel welk bewijs ontbreekt, en per omschrijving zonder ISIN de aandelen die een bericht daarbij noemt."""
    wissels, hints, namen = [], {}, defaultdict(set)
    for dag in sorted({date.fromisoformat(m["r"]["datum"]) for m in _mutaties(g, rekening)}):
        for bericht in [b for b in berichten.get(dag, ()) if len(b["wissels"]) == 1]:
            # Ook wat een eerdere import bewaarde, kan de wissel tegenspreken.
            regels = [*(r for b in g.bestanden for r in b["regels"]), *(o["regel"] for o in g.opgeslagen if o["rekening"] == rekening)]
            oordeel = _weeg(bericht, berichten[dag], _mutaties(g, rekening), _overzichten(g, rekening, dag_van), dag, regels)
            if not oordeel:
                continue
            reden = oordeel.get("reden")
            if w := oordeel.get("wissel"):
                try:
                    if any(r["isin"] == w["van"] and r["betekenis"] == "uitvoering" and (r["datum"] or "") >= w["datum"]
                           for r in (*(r for b in g.bestanden for r in b["regels"]), *(o["regel"] for o in g.opgeslagen if o["rekening"] == rekening))):
                        raise Tegenspraak("De export noemt op of na de wissel nog een order bij het oude ISIN.")
                    na = g.met(w, rekening, rekeningen, dag_van, boek=True)
                    # Een open regel zonder ISIN met een van deze namen kan hetzelfde aandeel zijn; dan staat de stand nog niet vast.
                    na.keuzes = {**na.keuzes, "namen": dict.fromkeys(oordeel["namen"][w["van"]] | oordeel["namen"][w["naar"]], {w["naar"]})}
                    reden = _sluit(oordeel["toets"], w, oordeel["aantal"], stand_bij(na, w["naar"]))
                except Tegenspraak as fout:
                    reden = str(fout)
                if not reden:
                    g = na
                    wissels.append(w)
                    for isin in (w["van"], w["naar"]):
                        for naam in oordeel["namen"][isin]:
                            namen[naam].add(w["naar"])
                    continue
                reden = oordeel["open"](reden)["reden"]
            hints |= {m["r"]["kenmerk"]: reden for m in oordeel["regels"]}
            for isin, kant in ((bericht["wissels"][0][0], oordeel["af"]), (bericht["wissels"][0][1], oordeel["bij"])):
                for m in kant:
                    if m["r"].get("zonder_isin"):
                        namen[naamdelen(m["r"]["product"])].add(isin)
        # Zonder bericht is een gelijk aantal op dezelfde dag geen bewijs; het scherm zegt waarom de regels openblijven.
        open_ = [m for m in _mutaties(g, rekening) if m["r"]["datum"] == dag.isoformat() and m["r"]["kenmerk"] not in hints]
        for m in open_:
            if any(m["q"] == -x["q"] for x in open_):
                hints[m["r"]["kenmerk"]] = (f"Eurex meldt op {dagtekst(dag.isoformat())} geen administratieve wissel die bij deze regels past." if dag in berichten else
                                            f"De openbare beursberichten van {dagtekst(dag.isoformat())} zijn nu niet te raadplegen. Probeer het later opnieuw.")
    # Binnen een keten geldt op deze rekening het laatste ISIN.
    for w in wissels:
        namen = {naam: {w["naar"] if isin == w["van"] else isin for isin in isins} for naam, isins in namen.items()}
    return wissels, hints, dict(namen)
