# Alleen dit fragment bepaalt waar de gedeelde broncache staat, hoe een container haar koppelt en welke
# lijst standaard geldt. Het pad geldt op de host van de testengine: /opt/dev/aim/aimm-cache. De Loop-runner
# ziet dezelfde map als /projects/aim/aimm-cache, maar dat pad kent de engine niet. AIMM_CACHE kiest een andere
# map op de host van de engine. Kan de engine die niet koppelen, dan stopt Docker met de reden; er is geen
# terugval op de standaardcache. Een container koppelt de cache op $koppelpunt, alleen-lezen behalve voor de app op
# main en de overgang.
cache=${AIMM_CACHE:-/opt/dev/aim/aimm-cache}
case $cache in
    *,*|[!/]*) echo "Ongeldig: AIMM_CACHE moet een absoluut pad zonder komma op de host van de testengine zijn" >&2
        exit 2 ;;
esac
koppelpunt=/broncache
koppeling="type=bind,source=$cache,target=$koppelpunt,readonly"
standaardlijst=loop-65
standaardsha=6ff48256e093c5b4eb25339391db2c4c37bacb023ad436536857ff88615cbdcd
