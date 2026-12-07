#!/usr/bin/env bash
# Recherche sourcee par l'API Agent de Perplexity (skill arpenteur).
# Usage : scripts/perplexity.sh <numero_etape> <slug> "<question precise>"   -> recherche/<num>/<slug>.json
#
# - Appels en serie uniquement : un verrou (flock) refuse un second appel simultane (l'API rend 429 en parallele).
# - Deux plafonds. Par session : PERPLEXITY_MAX_SESSION (defaut 25 ; ancien nom PERPLEXITY_MAX_APPELS), compte
#   dans recherche/.appels-session-<cle>, ou <cle> vaut ARPENTEUR_SESSION si le relanceur la pose, sinon le commit
#   courant (git rev-parse HEAD : stable pendant une session qui ne committe qu'a la fin). Par jour :
#   PERPLEXITY_MAX_JOUR (defaut 200), compte dans recherche/.appels-<AAAA-MM-JJ>, garde-fou de cout quand un
#   relanceur enchaine plusieurs sessions le meme jour.
# - La cle vient du fichier nomme par PERPLEXITY_CLE_ENV (defaut ~/.config/perplexity/cle.env, qui definit
#   PERPLEXITY_API_KEY). Elle n'est jamais ecrite ici, ni passee en argument de curl : l'en-tete est lu par curl
#   sur un descripteur de fichier, donc invisible dans la liste des processus.
# - Chaque appel est journalise dans recherche/journal.tsv (date, etape, slug, cout en USD, erreur).
set -euo pipefail
if [ $# -ne 3 ]; then echo "usage : $0 <numero_etape> <slug> \"<question>\"" >&2; exit 2; fi
num="$1"; slug="$2"; q="$3"
case "$slug" in *[!a-z0-9-]*|"") echo "slug invalide (minuscules, chiffres, tirets) : $slug" >&2; exit 2;; esac
cle_env="${PERPLEXITY_CLE_ENV:-$HOME/.config/perplexity/cle.env}"
[ -r "$cle_env" ] || { echo "fichier de cle illisible : $cle_env" >&2; exit 2; }
set -a; . "$cle_env"; set +a
[ -n "${PERPLEXITY_API_KEY:-}" ] || { echo "PERPLEXITY_API_KEY absente de $cle_env" >&2; exit 2; }

mkdir -p "recherche/$num/brut"
exec 9>"recherche/.verrou"
flock -n 9 || { echo "un autre appel Perplexity est en cours : appels en serie seulement" >&2; exit 3; }

out="recherche/$num/$slug.json"
[ -e "$out" ] && { echo "existe deja : $out (choisir un autre slug)" >&2; exit 2; }
cle_session="${ARPENTEUR_SESSION:-$(git rev-parse --short=12 HEAD 2>/dev/null || echo sans-git)}"
cle_session=$(printf '%s' "$cle_session" | tr -c 'A-Za-z0-9_-' '-')
compteur_session="recherche/.appels-session-$cle_session"
compteur_jour="recherche/.appels-$(date +%F)"
ns=$(cat "$compteur_session" 2>/dev/null || echo 0)
nj=$(cat "$compteur_jour" 2>/dev/null || echo 0)
max_session="${PERPLEXITY_MAX_SESSION:-${PERPLEXITY_MAX_APPELS:-25}}"
max_jour="${PERPLEXITY_MAX_JOUR:-200}"
if [ "$ns" -ge "$max_session" ]; then
  echo "plafond de session atteint : $ns appels (PERPLEXITY_MAX_SESSION=$max_session, session $cle_session)" >&2; exit 4; fi
if [ "$nj" -ge "$max_jour" ]; then
  echo "plafond du jour atteint : $nj appels aujourd'hui (PERPLEXITY_MAX_JOUR=$max_jour)" >&2; exit 4; fi
echo $((ns + 1)) > "$compteur_session"
echo $((nj + 1)) > "$compteur_jour"

corps=$(python3 -c 'import json,sys; print(json.dumps({"effort":"high","input":sys.argv[1]}))' "$q")
curl -sS --max-time 600 https://api.perplexity.ai/v1/agent \
  -H @<(printf 'Authorization: Bearer %s\n' "$PERPLEXITY_API_KEY") \
  -H "Content-Type: application/json" --data-binary @- <<<"$corps" > "$out.tmp"
unset PERPLEXITY_API_KEY

python3 - "$out.tmp" "$q" > "$out" <<'PY'
import json, re, sys
try:
    d = json.load(open(sys.argv[1]))
except json.JSONDecodeError:
    d = {"error": "reponse non JSON (voir le brut)"}
txt, src = [], []
for o in d.get("output", []):
    if o.get("type") == "message":
        txt += [c.get("text", "") for c in o.get("content", [])]
    if o.get("type") == "search_results":
        src += [{"title": r.get("title"), "url": r.get("url"), "date": r.get("date")} for r in o.get("results", [])]
if not src:
    src = [{"title": None, "url": u.rstrip(".,;"), "date": None}
           for u in dict.fromkeys(re.findall(r"https?://[^\s)\]>\"']+", "\n".join(txt)))]
print(json.dumps({"question": sys.argv[2], "reponse": "\n".join(txt), "sources": src,
                  "cout_usd": (d.get("usage") or {}).get("cost", {}).get("total_cost"),
                  "erreur": d.get("error")}, ensure_ascii=False, indent=1))
PY
mv "$out.tmp" "recherche/$num/brut/$slug.raw"
python3 - "$out" "$num" "$slug" <<'PY'
import datetime, json, sys
d = json.load(open(sys.argv[1]))
with open("recherche/journal.tsv", "a", encoding="utf-8") as j:
    j.write("\t".join([datetime.datetime.now().isoformat(timespec="seconds"), sys.argv[2], sys.argv[3],
                       str(d["cout_usd"]), "ERREUR" if d["erreur"] else ""]) + "\n")
print(len(d["reponse"]), "car.", len(d["sources"]), "sources, cout", d["cout_usd"], "ERREUR" if d["erreur"] else "")
sys.exit(1 if d["erreur"] or not d["reponse"] else 0)
PY
