"""De kopie van de broncache bij de databasedump, met de publieke API van Opslag (zie backup.sh).

Met een naam verschijnt daarna de klaarstaande dump, als elk bronbestand waarnaar zij en de cache verwijzen een
goede kopie heeft. Status 1 bij elke afwijking, ook als een goede kopie haar opvangt.
"""

import os
import sys
from pathlib import Path

from aimm.opslag import broncache

doel, naam = Path("/backup"), sys.argv[1] if len(sys.argv) > 1 else None
try:
    nodig = set((doel / ".verwijzingen.tmp").read_text().split()) if naam else set()
    nieuw, afwijkingen, verloren = broncache().maak_back_up(doel, nodig)
except (LookupError, OSError, ValueError) as fout:
    sys.exit(f"Geen back-up: de broncache is niet volledig te lezen ({fout}).")
if naam or verloren:
    for wat in afwijkingen:
        print(f"Ontbreekt of beschadigd in de broncache, goede kopie behouden: {wat}", file=sys.stderr)
for wat in verloren:
    print(f"Ontbreekt of beschadigd, en geen goede kopie: {wat}", file=sys.stderr)
if verloren:
    sys.exit("Geen nieuwe dump: niet elke levering is uit de back-up te herstellen.")
print(f"Broncache gekopieerd: {nieuw} nieuwe bestanden.")
if naam:
    (doel / ".database.tmp").chmod(0o644)
    os.replace(doel / ".database.tmp", doel / naam)
    (doel / ".verwijzingen.tmp").unlink()
    print(f"Back-up {naam} compleet.")
    sys.exit(1 if afwijkingen else 0)
