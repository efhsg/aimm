#!/bin/sh
# Waar het bewijs staat dat check.sh een inhoud heeft gecontroleerd: één leeg bestand per inhoud, gedeeld door de
# hoofdmap en haar worktrees en dus ook door de lus en de release. Zonder argument de werkmap zoals zij nu is, met
# niet-vastgelegde wijzigingen, anders de genoemde commit. De inhoud is alles wat check.sh leest.
set -eu
cd "$(git rev-parse --show-toplevel)"
gelezen="backend frontend compose.yaml scripts/check.sh scripts/bewijs.sh"
if [ $# -eq 0 ]; then
    # Een eigen, lege index: de index van de werkmap blijft ongemoeid en elk bestand wordt van schijf gelezen.
    index=$(mktemp)
    trap 'rm -f "$index"' EXIT
    rm -f "$index"
    boom=$(GIT_INDEX_FILE="$index" sh -ec "git add -A -- $gelezen && git write-tree")
else
    boom=$(git rev-parse --verify -q "$1^{tree}")
fi
echo "$(git rev-parse --path-format=absolute --git-common-dir)/aimm-gecontroleerd/$(git ls-tree --full-tree "$boom" $gelezen | git hash-object --stdin)"
