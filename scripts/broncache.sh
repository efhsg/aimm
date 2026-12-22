#!/bin/sh
# Vul voor één rapporterende onderneming de gedeelde broncache aan of ververs haar levering, buiten de Loop.
# Gebruik: sh scripts/broncache.sh aanvullen|verversen <ISIN> <noteringscode> <lijst> <sha256> <nieuwe lijst> [<lokale cache>]
# Het resultaat is een nieuwe lijst met haar SHA-256; de gekozen lijst en eerdere lijsten blijven ongewijzigd.
# Draait op de host met python3 en alleen de standaardbibliotheek, zonder database: containers koppelen de cache
# alleen-lezen. De bronsleutels komen uit .env.
set -eu
[ "$#" -ge 6 ] || { sed -n 3p "$0" | cut -c3- >&2; exit 2; }
cd "$(dirname "$0")/.."
. scripts/cachemap.sh
[ -d "$cache" ] || { echo "Ontbreekt: de gedeelde broncache $cache staat niet op deze host" >&2; exit 1; }
python3 -c 'import sys; sys.exit(sys.version_info < (3, 13))' ||
    { echo "Ontbreekt: python3 3.13 of nieuwer op de host" >&2; exit 1; }
waarde() { sed -n "s/^$1=//p" .env 2>/dev/null | tail -n 1; }
EODHD_API_KEY=${EODHD_API_KEY:-$(waarde EODHD_API_KEY)}
SEC_CONTACT=${SEC_CONTACT:-$(waarde SEC_CONTACT)}
export EODHD_API_KEY SEC_CONTACT
PYTHONPATH=$(pwd)/backend exec python3 scripts/broncache.py "$cache" "$@"
