# AIMM

Begin bij de belegger. Is het een goed aandeel? Hoe is het aandeel geprijsd?
Werk vanuit het [kwaliteitskader](docs/theorie/kwaliteitskader.md) en het
[rekenkader](docs/theorie/rekenkader.md) terug naar de analyse, de benodigde
[gegevens](docs/theorie/doel-en-gegevens.md) en betrouwbare bronnen.

Lever per stap één zichtbaar resultaat dat de belegger kan gebruiken en controleren.
Erwin bepaalt daarna de volgende stap. KISS, YAGNI, DRY. Wat kan weg?

Gegevens halen → normaliseren → lokaal opslaan → analyseren → rapporteren.

Elke stap heeft één vervangbare module met een eigen interface en werkt zelfstandig
op de bewaarde uitvoer van de vorige stap. Elke inhoudelijke keuze heeft één eigenaar.
Analyse wacht nooit op een bron. Rapportage toont de opgeslagen uitkomst.
Houd herkomst en onzekerheid zichtbaar. Ontbrekend is geen nul.

Alle agents werken aan specificaties op main. Maak alleen voor implementatie een
eigen worktree en meld vooraf het pad en de branch. Controleer met `sh scripts/check.sh`.
