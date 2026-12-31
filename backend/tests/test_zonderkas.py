from aimm.analyse.zonderkas import _conclusie


def _reeks(resultaten, kapitaal, kas, breuk=None):
    """Per jaar het bedrijfsresultaat en het gemiddelde kapitaal met kas, en per balansdatum de kas; een kasmaximum is negatief geschreven."""
    def stand(jaar, bedrag):
        return {"waarde": str(abs(bedrag)), "peildatum": f"{jaar}-12-31", **({"grens": "hoogstens"} if bedrag < 0 else {})}

    return [{"jaar": jaar, "valuta": "EUR", "resultaat": str(r),
             "kapitaal": {"gemiddeld": str(k), "rendement": {"waarde": str(100 * r / k), **({"breuk": {}} if jaar == breuk else {})}},
             "cijfers": {"kapitaal.zonder_kas.kas_begin": stand(jaar - 1, begin), "kapitaal.zonder_kas.kas_eind": stand(jaar, eind),
                         "kapitaal.zonder_kas.rendement": {"waarde": str(100 * r / (k - (abs(begin) + abs(eind)) / 2))}}}
            for jaar, r, k, begin, eind in zip(range(2021, 2026), resultaten, kapitaal, kas, kas[1:])]


def test_een_richting_staat_alleen_vast_als_elk_gekozen_jaar_en_elke_mogelijke_kas_haar_geeft():
    def uitkomst(*invoer, **bij):
        return _conclusie(_reeks(*invoer, **bij))["conclusie"].get("woorden")

    kapitaal, geen_kas = [100, 110, 120, 130, 140], [0] * 6
    assert uitkomst([20, 20, 20, 20, 20], kapitaal, geen_kas) == "gedaald"
    # Eerste tegenover laatste jaar daalt ook hier; een jaar later beginnen stijgt.
    assert uitkomst([20, 10, 20, 20, 20], kapitaal, geen_kas) is None
    # Zonder het hele kasmaximum groeit het kapitaal; is er geen kas, dan krimpt het.
    assert uitkomst([20, 20, 20, 20, 20], [140, 135, 130, 125, 120], [80, 80, 80, 0, 0, 0]) == "gedaald"
    assert uitkomst([20, 20, 20, 20, 20], [140, 135, 130, 125, 120], [-80, -80, -80, 0, 0, 0]) is None
    # Een beperkt vergelijkbare overgang laat te weinig aansluitende jaren over.
    assert uitkomst([20, 20, 20, 20, 20], kapitaal, geen_kas, breuk=2023) is None
