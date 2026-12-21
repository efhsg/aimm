# Alleen dit fragment bepaalt waar de gedeelde broncache staat; vergelijk.sh en broncache.sh lezen het in.
# De ontwikkelhost en de PromptManager-runner lezen dezelfde cache via een eigen pad; AIMM_CACHE kiest
# een andere map, bijvoorbeeld een tijdelijke proefcache.
cache=${AIMM_CACHE:-}
for kandidaat in /opt/dev/aim/aimm-cache /projects/aim/aimm-cache; do
    [ -n "$cache" ] || [ ! -d "$kandidaat" ] || cache=$kandidaat
done
[ -n "$cache" ] && [ -d "$cache" ] || { echo "Ontbreekt: de gedeelde broncache is niet bereikbaar" >&2; exit 1; }
