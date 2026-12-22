#!/bin/sh
# Richt de gedeelde broncache in op de host: de mappen, de toegangsrechten en de uitleg. Kan opnieuw draaien.
# Gebruik: sh scripts/cacherechten.sh
# De hostgebruiker en de app (gebruiker aimm in haar container) lezen en vullen elkaars mappen aan; de root van
# een container, waaronder de back-up, leest alleen. Nieuwe mappen en bestanden erven dat via standaardrechten,
# zodat Opslag nooit rechten hoeft te wijzigen. Bestanden zijn voor iedereen alleen-lezen.
set -eu
cd "$(dirname "$0")/.."
. scripts/cachemap.sh
stop() { echo "Gestopt: $*" >&2; exit 1; }
command -v setfacl >/dev/null || stop "setfacl ontbreekt op deze host (pakket acl)"
[ -d "$cache" ] || stop "de map $cache bestaat niet op deze host. Maak haar eerst aan."
image=postgres:18.6-trixie
# Een container bewaart hier één bestand; de eigenaar op de host is de gebruiker waaronder zij schrijft.
proef=$(mktemp -d "$cache/.proef.XXXXXX")
trap 'rm -rf "$proef"' EXIT
# Zonder de geërfde standaardrechten van een eerdere inrichting, zodat ook de root van een container hier schrijft.
setfacl -b "$proef" && chmod 0777 "$proef"
in_container() { docker run -i --rm --network none --cap-drop ALL --user "$1" --mount "type=bind,source=$2,target=/proef$3" "$image" sh -ec "$4"; }
wie() { in_container "$1" "$proef" "" "touch /proef/$1" && stat -c %u "$proef/$1"; }
app=$(wie 1000) && root=$(wie 0) || stop "een container kan niet in $cache schrijven; geef de engine x-recht op de mappen erboven"
host=$(id -u)
# Alleen Opslag kent de indeling.
PYTHONPATH=backend python3 -B -c 'import sys; from aimm.opslag import Broncache; Broncache(sys.argv[1]).richt_in()' "$cache"

mappen="u::rwx,u:$host:rwx,u:$app:rwx,u:$root:r-x,g::---,m::rwx,o::---"
bestanden="u::r--,u:$host:r--,u:$app:r--,u:$root:r--,g::---,m::r--,o::---"
standaard=$(echo "$mappen" | sed 's/\([^,]*\)/d:\1/g')
# Alleen de eigenaar wijzigt rechten; wat de app zelf bewaarde, erfde ze al.
find "$cache" -path "$proef" -prune -o -type d -user "$host" -exec setfacl -b -m "$mappen,$standaard" {} +
find "$cache" -path "$proef" -prune -o -type f ! -name '.*' -user "$host" -exec setfacl -b -m "$bestanden" {} +
# Verborgen bestanden zijn sloten, geen broninhoud: een oudere beheeropdracht op de host opent ze om te schrijven.
find "$cache" -path "$proef" -prune -o -type f -name '.*' -user "$host" -exec setfacl -b -m "u::rw-${bestanden#u::r--}" {} +
cp docs/broncache.md "$cache/.leesmij.tmp"
setfacl -b -m "$bestanden" "$cache/.leesmij.tmp"
mv -f "$cache/.leesmij.tmp" "$cache/LEESMIJ.md"

# Bewijs de toegang in beide richtingen, met nieuwe mappen en met de leesrechten waarmee Opslag bewaart.
rm -rf "$proef"; mkdir "$proef"
bewaar='umask 077; mkdir "$m/$w"; echo "$w" > "$m/$w/.t"; chmod 0444 "$m/$w/.t"; mv "$m/$w/.t" "$m/$w/b"'
m=$proef w=host sh -ec "$bewaar"
in_container 1000 "$proef" "" "m=/proef; w=app; $bewaar; [ \"\$(cat /proef/host/b)\" = host ]; mkdir /proef/host/van-app; : > /proef/host/van-app/b" ||
    stop "de app kan mappen en bestanden van de host niet lezen of aanvullen"
[ "$(cat "$proef/app/b")" = app ] && : > "$proef/app/van-host" && : > "$proef/host/van-app/van-host" ||
    stop "de host kan mappen en bestanden van de app niet lezen of aanvullen"
in_container 1000 "$proef" ",readonly" 'cat /proef/app/b /proef/host/b >/dev/null; ! touch /proef/x 2>/dev/null' ||
    stop "een testomgeving kan de cache niet alleen-lezen gebruiken"
in_container 0 "$proef" ",readonly" 'cat /proef/app/b /proef/host/b >/dev/null' || stop "de back-up kan de cache niet lezen"
echo "Broncache $cache ingericht: host (uid $host) en app (uid $app) lezen en bewaren, back-up (uid $root) leest."
