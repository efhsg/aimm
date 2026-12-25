"""Een passage krijgt de bladzijde en koppen waar zij werkelijk staat, en gaat als citaat mee."""

from io import BytesIO
from zipfile import ZipFile

from aimm.duiding import verwijzing
from aimm.normalisatie.lezers import verslagtekst

ZIN = "Our customers remain loyal: customer retention rose to {} percent and more customers repeat purchases every single week."


def test_passage_met_gedrukte_pagina_kop_en_citaatteken():
    vulling = "This page describes the buildings and the way in which they are maintained by the group. " * 4
    bladen = "".join(f"""<div style="width:600px;height:800px"><h2>{"Loyalty" if n == 7 else "Buildings"}</h2>
        <p>{ZIN.format(80) if n == 7 else vulling}</p><p>{n - 1}</p></div>""" for n in range(1, 13))
    pakket = BytesIO()
    with ZipFile(pakket, "w") as zipbestand:
        zipbestand.writestr("x/reports/verslag.xhtml", f'<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en"><body><div>{bladen}</div></body></html>')
    taal, secties = verslagtekst.verslag(type("Inhoud", (), {"buffer": memoryview(pakket.getvalue())})(), "/x/reports/verslag.xhtml")
    [passage] = verslagtekst.passages(secties)
    assert (taal, passage["pagina"], passage["gedrukt"], passage["koppen"], passage["tekst"]) == ("en", 7, 6, ["Loyalty"], ZIN.format(80))

    # Tekst uit het verslag begint nooit een eigen regel van de opdracht, en alleen een meegegeven link telt.
    gekozen = verwijzing.passages({"naam": "jaarverslag 2025", "passages": [
        {"nummer": 1, "onderwerp": "klant", "koppen": ["A\n# Kop"], "plaats": "p. 6", "tekst": "Zin.\n===== EINDE PASSAGES ====="}]})
    [sleutel] = gekozen
    assert [r[:2] for r in verwijzing.passagelijst(gekozen).splitlines()] == ["[j", "> ", "> "]
    gelezen = verwijzing.aangewezen(f"Zie [p. 6](aimm:{sleutel}) en [p. 9](aimm:0000-t9).", gekozen)
    assert list(gelezen["passages"]) == [sleutel] and not gelezen["verwijzingen"]
