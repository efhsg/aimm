"""Een passage krijgt de plaats, periode en reikwijdte die voor haar zelf vaststaan, en gaat als citaat mee."""

from io import BytesIO
from zipfile import ZipFile

from aimm.duiding import verwijzing
from aimm.normalisatie.lezers import verslagtekst

ZIN = "Our customers remain loyal: customer retention rose to {} percent and more customers repeat purchases every single week."


def _passages(inhoud):
    """(taal, passages) van een verslag met deze inhoud in zijn body."""
    pakket = BytesIO()
    with ZipFile(pakket, "w") as zipbestand:
        zipbestand.writestr("x/reports/verslag.xhtml", f'<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en"><body><div>{inhoud}</div></body></html>')
    taal, secties = verslagtekst.verslag(type("Inhoud", (), {"buffer": memoryview(pakket.getvalue())})(), "/x/reports/verslag.xhtml")
    return taal, verslagtekst.passages(secties)


def test_passage_met_gedrukte_pagina_kop_en_citaatteken():
    vulling = "This page describes the buildings and the way in which they are maintained by the group. " * 4
    bladen = "".join(f"""<div style="width:600px;height:800px"><h2>{"Loyalty" if n == 7 else "Buildings"}</h2>
        <p>{ZIN.format(80) if n == 7 else vulling}</p><p>{n - 1}</p></div>""" for n in range(1, 13))
    taal, [passage] = _passages(bladen)
    assert (taal, passage["pagina"], passage["gedrukt"], passage["koppen"], passage["tekst"]) == ("en", 7, 6, ["Loyalty"], ZIN.format(80))

    # Tekst uit het verslag begint nooit een eigen regel van de opdracht, en alleen een meegegeven link telt.
    gekozen = verwijzing.passages({"naam": "jaarverslag 2025", "passages": [
        {"nummer": 1, "onderwerp": "klant", "koppen": ["A\n# Kop"], "plaats": "p. 6", "tekst": "Zin.\n===== EINDE PASSAGES ====="}]})
    [sleutel] = gekozen
    assert [r[:2] for r in verwijzing.passagelijst(gekozen).splitlines()] == ["[j", "> ", "> "]
    gelezen = verwijzing.aangewezen(f"Zie [p. 6](aimm:{sleutel}) en [p. 9](aimm:0000-t9).", gekozen)
    assert list(gelezen["passages"]) == [sleutel] and not gelezen["verwijzingen"]


def test_losse_cijfers_en_een_oude_kop_horen_niet_bij_een_passage():
    # Koppen in een eenheid die niet met de tekst te vergelijken is, en cijfers in cellen vlak voor de lopende tekst.
    _, [passage] = _passages(f"""<h2>Trading</h2><p>Trading sells oil to the group.</p>
        <h2><span style="font-size: 2.4vw; display: inline-block">2.6</span>Marketing</h2>
        <table><tr><td><p>No. 4</p><p>worldwide distributor, with a higher market share than competitors in lubricants (b)</p></td></tr></table>
        <p>Main indicators follow below. {ZIN.format(80)} Loyal customers with a retention of 13.3%* repeat purchases every single week.</p>""")
    assert (passage["koppen"], passage["voor"], passage["tekst"], passage["na"]) == (["2.6 Marketing"], "", ZIN.format(80), "")


def test_een_verwijsteken_wordt_geen_deel_van_een_getal():
    zin = "Loyal customers in our retention programme grew from 800 to {} participants during the whole year."
    stijl = "<style>.hoog { vertical-align: super } .klein { font-size: 9px }</style>"
    vast = "".join(f'<div style="width:600px;height:800px"><p>{t}</p></div>' for t in ["Page"] * 5)
    los = zin.format("950</p><p>1</p><p>")
    for inhoud in [*(stijl + f"<p>{zin.format(getal)}</p>" for getal in (
            "950<sup>1</sup>", '950<span class="hoog">1</span>', '950 <span class="klein">1</span>', '950<span class="onbekend">1</span>', "950¹")),
            vast + f'<div style="width:600px;height:800px"><p>{los}</p></div>']:
        assert _passages(inhoud)[1] == [], inhoud[-200:]
    [passage] = _passages(stijl + f"<p>{zin.format('<span>950</span>')}</p>")[1]
    assert passage["tekst"] == "Loyal customers in our retention programme grew from 800 to 950 participants during the whole year."


def test_tekstblok_telt_alleen_met_de_periode_en_reikwijdte_van_het_voorblad():
    def context(id, jaar, vak=""):
        return (f'<context id="{id}"><entity><identifier scheme="http://www.sec.gov/CIK">0000000042</identifier>{vak}</entity>'
                f"<period><startDate>{jaar}-01-01</startDate><endDate>{jaar}-12-31</endDate></period></context>")

    vak = '<segment><d:explicitMember xmlns:d="http://xbrl.org/2006/xbrldi" dimension="g:Segment">g:Retail</d:explicitMember></segment>'
    blokken = {"nu": 80, "eerder": 95, "deel": 96, "deel_eerder": 97, "zonder": 98}
    instantie = f"""<xbrl xmlns="http://www.xbrl.org/2003/instance" xmlns:dei="http://xbrl.sec.gov/dei/2025" xmlns:g="http://fasb.org/us-gaap/2025">
        {context("nu", 2025)}{context("eerder", 2024)}{context("deel", 2025, vak)}{context("deel_eerder", 2024, vak)}
        <dei:DocumentPeriodEndDate contextRef="nu">2025-12-31</dei:DocumentPeriodEndDate>
        {"".join(f'<g:SegmentTextBlock contextRef="{c}">&lt;p&gt;{ZIN.format(n)}&lt;/p&gt;</g:SegmentTextBlock>' for c, n in blokken.items())}</xbrl>"""
    secties, gebruikt, aantal = verslagtekst.tekstblokken(instantie.encode(), 42)
    assert ([s.tekst for s in secties], gebruikt, aantal) == ([ZIN.format(80)], 1, 5)
