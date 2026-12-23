# Koerscorrectie bij een afwijkende splitsingsdatum

## Symptoom

Bij Air Liquide Parijs (AI.PA, FR0000120073) geeft Prijs op 22 december 2026 over tien jaar
+156,5% zonder dividend. De vergelijkbare koersen geven +182,2%. Met dividend blijft de
verandering ten onrechte open. Ook Alles begint met een 10% te hoge koers.
Zie de [proef van 07e](../../features/.archive/07e-uitkering-in-de-prijs/implementation/report.md).

## Oorzaak

[Normalisatie](../../../backend/aimm/normalisatie/koersreeks.py) beoordeelt de twee koersen
rond de gemelde splitsingsdatum. EODHD meldt 11 voor 10 op 7 oktober 2019. Daar verandert
de verhouding tussen slotkoers en gecorrigeerde koers nauwelijks. AIMM concludeert dat de
oude koersen al zijn aangepast. De reeks verandert echter twee handelsdagen later van basis.
[Air Liquide](https://www.airliquide.com/sites/airliquide.com/files/2019/11/22/interaction-magazine-november-2019-en.pdf#page=9)
bevestigt de toekenning op 9 oktober van één aandeel per tien bestaande.

Bronproef op 23 december 2026, versie a01c9db. EODHD voor AI.PA, bedragen in EUR.

| Oktober 2019 | Slotkoers | Gecorrigeerd | Slotkoers gedeeld door gecorrigeerd |
|---|---:|---:|---:|
| 4 | 127,0001 | 75,7910 | 1,675662 |
| 7 | 128,7000 | 76,8055 | 1,675661 |
| 8 | 126,5551 | 75,5254 | 1,675663 |
| 9 | 116,2000 | 76,2804 | 1,523327 |

De verhouding verandert met factor 1,10 van 8 op 9 oktober. Ook de slotkoers past daarbij.
Er is daar geen dividend. Met de drie latere toekenningen van 11 voor 10 is 8 oktober
126,5551 / 1,1⁴ = 86,4388 en 9 oktober 116,20 / 1,1³ = 87,3028.

Bij 33 noteringen uit de aandelenlijst en broncache vielen 123 gemelde splitsingen binnen
de geleverde koersreeksen. Alleen bij AI.PA vond ik binnen tien handelsdagen voor of na de
gemelde overgang een andere correctiesprong die bij de factor past. Dat is een verkenning,
geen voorgeschreven zoektermijn. Een onzekere uitkomst op de datum zelf, zoals bij ASML
op 26 november 2012, bewijst geen verschoven overgang.

## Gewenst gedrag

Breng de koers op de basis van het laatste aandeel. Gebruik één generieke beslissing
voor EU en VS op basis van de beschikbare bronnen. Behoud de gemelde gebeurtenis en maak
herleidbaar welke koersen voor de omrekening zijn gebruikt. Corrigeer precies eenmaal,
ook als de koersreeks al aangepast is. Een koersbeweging alleen bewijst geen splitsing.
Laat bij tegenstrijdig bewijs alleen de betrokken vergelijking open met de reden.

Controleer de doorwerking op koersverloop met en zonder dividend en historische waarderingen
per aandeel. Behoud bruikbare historie, de laatste koers en Verdienkracht. Werk eerder
opgeslagen uitkomsten bij zonder opnieuw te hoeven ophalen. Stop zodra de gegevens betrouwbaar
genoeg zijn voor het oordeel over kwaliteit en prijs. Geen uitzonderingen per aandeel.

## Acceptatie

1. Open Prijs voor Air Liquide Parijs. Met de reeks tot 22 december 2026 staat de slotkoers
   op 184,06 EUR. Bij 10 jaar is de koers van 22 december 2016 circa 65,2278 in plaats van
   71,7506. De verandering is +182,2% zonder en +217,4% met dividend, zonder herbelegging.
   Bij Alles vanaf 17 juni 2002 is het +585,7% zonder dividend. Controleer in de onderbouwing
   de overgang van 8 op 9 oktober. Bij een latere koers geldt de vergelijking op dezelfde
   vastgelegde peildatum in de Loop.
2. De perioden van 1, 3 en 5 jaar blijven op die peildatum zonder dividend respectievelijk
   +26,5%, +25,6% en +63,0%. Controleer dat de uitkomsten met dividend ook gelijk blijven.
3. Vergelijk voor en na met dezelfde vastgelegde invoer van de beschikbare EU- en VS-noteringen.
   Meld de dekking, andere getroffen aandelen en het effect van verschillen. Controleer ook een
   reeds verwerkte splitsing en een onzekere overgang. Hergebruik het bewijs uit de bronproef.
