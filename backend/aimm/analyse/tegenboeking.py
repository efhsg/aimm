"""Welke onbekende geldmutaties bij een aandeel elkaar precies opheffen.

Een mutatie is bij een export met ISIN één bronregel. Noemt de export geen ISIN, dan is zij een beleggingsregel met de geldregels van hetzelfde nummer, of
een geldregel alleen. Zij is bewezen als elk gegeven vaststaat, het aandeel is genoemd of door de belegger gekozen, en er naast het bedrag niets is
afgerekend. Twee bewezen mutaties vormen een paar als zij elkaars enige mogelijke partner zijn. Wat ontbreekt of niet te lezen is, sluit een partner niet uit."""

from collections import defaultdict
from decimal import Decimal

from .isinwissel import bron_isin, kale_woorden, naamdelen


def is_belegging(r):
    """Of dit de kant van een mutatie is waarbij de belegger het aandeel aanwijst."""
    return bool(r.get("zonder_isin")) and r["overzicht"] == "beleggingen"


def _is_geld(r):
    return bool(r.get("zonder_isin")) and r["overzicht"] == "geld"


def _bedrag(r):
    """De valuta en het getekende bedrag, elk None als het ontbreekt."""
    if is_belegging(r):
        r = next((d for d in r.get("geld") or () if d["naam"] == "Waarde"), {"bedrag": None, "valuta": None})
    return r["valuta"], r["bedrag"] and Decimal(r["bedrag"])


def _feiten(r):
    """De boekdag, de valutadag, de valuta en het bedrag."""
    return r.get("boekdatum") if is_belegging(r) else r["datum"], r["valutadatum"], *_bedrag(r)


def _noemt(geld, belegging):
    """Of de geldregel het type en de naam van de beleggingsregel noemt. Genoeg voor een mogelijke partner; een langere naam kan een ander aandeel zijn."""
    tekst = f" {' '.join(kale_woorden(geld['omschrijving']))} "
    return all(f" {' '.join(kale_woorden(belegging[veld]))} " in tekst for veld in ("omschrijving", "product") if belegging[veld])


def _zelfde_naam(geld, belegging):
    """Of de geldregel precies het type en de volledige naam van de beleggingsregel noemt, met hoogstens een scheidingsteken ertussen."""
    tekst, type_, naam = (naamdelen(t) for t in (geld.get("type_en_naam"), belegging["omschrijving"], belegging["product"]))
    return bool(type_ and naam) and tekst.startswith(type_) and tekst[len(type_):].lstrip(" :;,.-–") == naam.lstrip(" :;,.-–")


def _alleen_bedrag(r):
    """Of de regel naast haar bedrag niets afrekent. Een nota of order staat zonder teken in de bron en herhaalt de waarde alleen als zij gelijk is aan haar absolute bedrag."""
    munt, bedrag = _bedrag(r)
    return r.get("geld") is not None and all(
        d["naam"] == "Waarde" or ((Decimal(d["bedrag"]), d["valuta"]) == (abs(bedrag), munt) if d.get("hoort_bij") else not Decimal(d["bedrag"])) for d in r["geld"])


class Mutatie:
    def __init__(self, regels):
        self.regels = regels
        self.belegging, self.geld = ([x for x in regels if soort(x.r)] for soort in (is_belegging, _is_geld))
        self.hoofd = (self.belegging or regels)[0]     # de regel waaronder de belegger haar terugvindt
        self.munt, self.bedrag = _bedrag(self.hoofd.r)
        isins = {x.r["isin"] if x.r.get("zonder_isin") else bron_isin(x.r) for x in self.belegging or regels}
        self.isin = isins.pop() if len(isins) == 1 else None
        self.bewezen = self._bewezen()

    def _bewezen(self):
        if not self.isin or any(x.r["gebrek"] or x.status == "controleren" or not x.r["omschrijving"] or not all(_feiten(x.r)) for x in self.regels):
            return False
        if not self.hoofd.r.get("zonder_isin"):
            return True
        if len(self.belegging) != 1 or len(self.geld) != 1:
            return False
        b, g = self.belegging[0].r, self.geld[0].r
        return _feiten(b) == _feiten(g) and _zelfde_naam(g, b) and _alleen_bedrag(b) and _alleen_bedrag(g)

    def _past(self, x, ander, y):
        """Of niets in deze twee regels uitsluit dat hun mutaties elkaar opheffen."""
        (*hier, q), (*daar, w) = _feiten(x.r), _feiten(y.r)
        if any(a and b and a != b for a, b in zip((self.isin, *hier), (ander.isin, *daar))) or q is not None and w is not None and q + w:
            return False
        if is_belegging(x.r) != is_belegging(y.r):
            geld, belegging = (y.r, x.r) if is_belegging(x.r) else (x.r, y.r)
            return not geld["omschrijving"] or _noemt(geld, belegging)
        velden = ("omschrijving", "product") if is_belegging(x.r) else ("omschrijving",)
        return all(not x.r[v] or not y.r[v] or x.r[v] == y.r[v] for v in velden)

    def kan_opheffen(self, ander):
        """Of de ander een mogelijke partner is. Van een bewezen mutatie mag geen enkele regel dat tegenspreken; anders telt elke regel als mogelijkheid."""
        elke = all if self.bewezen else any
        return any(elke(self._past(x, ander, y) for x in self.regels) for y in ander.regels)

    def heft_op(self, ander):
        return self.bewezen and ander.bewezen and all(self._past(x, ander, y) for x in self.regels for y in ander.regels)


def mutaties(regels):
    """De regels per mutatie. Alleen zonder ISIN in de export verbindt een nummer twee regels."""
    per = defaultdict(list)
    for x in regels:
        per[("nummer", x.r["nummer"]) if x.r.get("zonder_isin") and x.r["nummer"] else ("regel", x.key)].append(x)
    return [Mutatie(regels) for regels in per.values()]


def partners(alle):
    """Per mutatie bij een aandeel haar mogelijke partners. Een geldregel alleen kan een partner zijn, maar vraagt er zelf geen."""
    return [(m, [n for n in alle if n is not m and m.kan_opheffen(n)]) for m in alle if len(m.geld) < len(m.regels)]


def paren(kansen):
    """De bewezen mutaties die elkaars enige mogelijke partner zijn. Elk paar komt in beide richtingen voor."""
    enige = {id(m): past[0] for m, past in kansen if len(past) == 1}
    return [(m, n) for m, _ in kansen if (n := enige.get(id(m))) and enige.get(id(n)) is m and m.heft_op(n)]
