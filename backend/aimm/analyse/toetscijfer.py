"""Eén jaarcijfer waaraan de belegger een verwachting toetst: de waarde of reden van Verdienkracht, met wat haar begrenst en de
bedragen eronder. Elk model kiest zelf zijn cijfers met `toetscijfers`; dit deel kent geen model."""


def per_jaar(jaren, naam, formule, maak):
    return {"naam": naam, "formule": formule, "punten": [{"jaar": rij["jaar"], **maak(rij)} for rij in jaren]}


def punt(cijfer, periode, posten, beperkingen=()):
    """`cijfer` heeft een `waarde` of een `reden`. `posten`: per bedrag eronder de naam, zijn jaarrij en zijn pad."""
    waarde = {"waarde": cijfer["waarde"]} if "waarde" in cijfer else {"reden": cijfer.get("reden") or "Dit cijfer staat niet vast."}
    return {**waarde, **{k: periode[k] for k in ("start", "datum") if periode.get(k)},
            "beperkingen": list(dict.fromkeys(t for t in beperkingen if t)),
            "posten": [{"naam": naam, "bedrag": _op(rij, pad), "valuta": _valuta(rij, pad), "pad": list(pad), "bron": _bron(rij, pad)} for naam, rij, pad in posten]}


def voorbehouden(cijfer):
    """Wat Verdienkracht zelf bij dit cijfer zet: een beperkt vergelijkbare overgang en een voorbehoud."""
    return (cijfer.get("breuk") or {}).get("uitleg"), cijfer.get("voorbehoud")


def _op(rij, pad):
    for stap in pad:
        rij = (rij or {}).get(stap)
    return rij


def _valuta(rij, pad):
    """De valuta van het bedrag zelf. Een bronpost kan een andere context hebben dan zijn jaarrij of het jaar ernaast."""
    return rij.get("perioden", {}).get(pad[0], rij).get("valuta")


def _bron(rij, pad):
    """De jaarrij met alleen de herkomst waarop dit bedrag rust, zodat zij leesbaar blijft als de jaarcijfers veranderen."""
    uit = {"jaar": rij["jaar"]}

    def neem(pad):
        deel, doel = _op(rij, pad[:-1]) or {}, uit
        herkomst = (deel.get("herkomst") or {}).get(pad[-1])
        for stap in pad[:-1]:
            doel = doel.setdefault(stap, {})
        if herkomst is None or pad[-1] in doel.get("herkomst", {}):
            return
        doel.setdefault("herkomst", {})[pad[-1]] = herkomst
        for invoer in herkomst.get("invoer", ()):
            neem(invoer["pad"])

    neem(pad)
    return uit
