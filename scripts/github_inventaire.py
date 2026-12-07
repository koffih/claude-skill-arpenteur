#!/usr/bin/env python3
"""Inventaire des depots GitHub reutilisables pour une strategie (skill arpenteur).

Usage :
  python3 scripts/github_inventaire.py <NN> "<requete GitHub>" [--limite 25] [--etoiles-min 30]
  python3 scripts/github_inventaire.py --bilan

Cherche par `gh search repos` (le compte gh deja connecte, aucun service payant, aucune cle lue ici), garde les
depots d'au moins --etoiles-min etoiles, et les ajoute a connaissances/github.csv sans doublon. La reponse
brute est gardee dans recherche/<NN>/github/<slug>.json (hors du compte des recherches Perplexity).

Colonnes de github.csv : depot, url, etoiles, licence, licence_permissive, dernier_push, description, requete,
chapitre, ajoute_le, verdict, usage.
Les deux dernieres sont a remplir par l'agent apres lecture du depot (README, licence, activite) :
  verdict : reprendre (tel quel), adapter (desosser une partie), inspirer (idee seulement) ou ecarter ;
  usage   : ce qu'on en prend et pour quel chantier de la strategie.
Le verificateur compte les lignes dont le verdict est rempli (cle "exigences" de strategie.json).

Avant toute ecriture (reponse brute et CSV), chaque texte passe par un filtre qui remplace les parametres de
signature d'URL (X-Amz-Credential, X-Amz-Signature, token=, sig=...) et les motifs de secret du verificateur par
[masque] : des metadonnees publiques de GitHub ont deja porte une URL S3 presignee qui faisait echouer le controle.
Les emoji des descriptions sont retires (le verificateur les refuse dans les .csv).

Une licence copyleft forte (AGPL, GPL) n'est pas exclue : elle est marquee « non » dans licence_permissive, et le
chapitre dit ce qu'elle impose (code publie si le service est expose, pour l'AGPL).
"""
import argparse
import csv
import datetime
import json
import pathlib
import re
import subprocess
import sys
import time

R = pathlib.Path(__file__).resolve().parent.parent
CSV = R / "connaissances" / "github.csv"
COLONNES = ["depot", "url", "etoiles", "licence", "licence_permissive", "dernier_push", "description", "requete",
            "chapitre", "ajoute_le", "verdict", "usage"]
PERMISSIVES = {"mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "isc", "mpl-2.0", "unlicense", "0bsd", "zlib",
               "cc0-1.0", "bsl-1.0", "postgresql"}
VERDICTS = {"reprendre", "adapter", "inspirer", "ecarter"}
INTERDITS = ("\u2014", "\u2013")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")
# memes motifs que scripts/verifier.py (SECRET), plus les parametres de signature des URL presignees
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|pplx-[A-Za-z0-9]{20,}|re_[A-Za-z0-9]{20,}"
                    r"|eyJ[A-Za-z0-9_-]{30,}\.|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,})")
SIGNATURE = re.compile(r"((?:X-Amz-(?:Credential|Signature|Security-Token)|token|sig|signature|access_token)=)[^&\s\"')]+",
                       re.I)


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60] or "requete"


def lire():
    if not CSV.exists():
        return []
    with open(CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ecrire(lignes):
    CSV.parent.mkdir(parents=True, exist_ok=True)
    tmp = CSV.with_suffix(".csv.tmp")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)
    tmp.replace(CSV)


def masquer(x, compte):
    """Copie de x (dict, liste, texte) ou chaque parametre de signature et motif de secret est remplace."""
    if isinstance(x, dict):
        return {k: masquer(v, compte) for k, v in x.items()}
    if isinstance(x, list):
        return [masquer(v, compte) for v in x]
    if isinstance(x, str):
        y, n1 = SIGNATURE.subn(lambda m: m.group(1) + "[masque]", x)
        y, n2 = SECRET.subn("[masque]", y)
        compte[0] += n1 + n2
        return y
    return x


def propre(t):
    t = EMOJI.sub("", (t or "").replace("\n", " ")).strip()
    for ch in INTERDITS:
        t = t.replace(ch, ",")
    return re.sub(r"\s{2,}", " ", t)[:300]


def chercher(requete, limite, gh="gh"):
    champs = "fullName,url,stargazersCount,license,pushedAt,description"
    r = subprocess.run([gh, "search", "repos", requete, "--limit", str(limite), "--json", champs, "--sort", "stars"],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        sys.exit(f"ECHEC gh search : {r.stderr.strip()[:300]}")
    return json.loads(r.stdout or "[]")


def ajouter(num, requete, resultats, etoiles_min, jour):
    lignes = lire()
    connus = {l["depot"].lower() for l in lignes}
    ajoutes = 0
    for d in resultats:
        if d.get("stargazersCount", 0) < etoiles_min or d["fullName"].lower() in connus:
            continue
        lic = ((d.get("license") or {}).get("key") or "").lower()
        lignes.append({"depot": d["fullName"], "url": d["url"], "etoiles": d.get("stargazersCount", 0),
                       "licence": lic or "aucune", "licence_permissive": "oui" if lic in PERMISSIVES else
                       ("inconnue" if not lic or lic == "other" else "non"),
                       "dernier_push": (d.get("pushedAt") or "")[:10], "description": propre(d.get("description")),
                       "requete": propre(requete), "chapitre": num, "ajoute_le": jour, "verdict": "", "usage": ""})
        connus.add(d["fullName"].lower())
        ajoutes += 1
    ecrire(lignes)
    return ajoutes, len(lignes)


def bilan():
    lignes = lire()
    juges = [l for l in lignes if (l.get("verdict") or "").strip() in VERDICTS]
    par = {}
    for l in juges:
        par[l["verdict"]] = par.get(l["verdict"], 0) + 1
    print(f"{len(lignes)} depots, {len(juges)} juges {par}")
    mauvais = [l["depot"] for l in lignes if (l.get("verdict") or "").strip() and l["verdict"].strip() not in VERDICTS]
    if mauvais:
        print("verdicts inconnus :", mauvais[:10])
        return 1
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("num", nargs="?")
    p.add_argument("requete", nargs="?")
    p.add_argument("--limite", type=int, default=25)
    p.add_argument("--etoiles-min", type=int, default=30)
    p.add_argument("--bilan", action="store_true")
    p.add_argument("--gh", default="gh", help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    if a.bilan:
        return bilan()
    if not (a.num and re.fullmatch(r"\d\d", a.num) and a.requete):
        p.error("donner le numero de chapitre sur deux chiffres et la requete")
    masques = [0]
    res = masquer(chercher(a.requete, a.limite, a.gh), masques)
    brut = R / "recherche" / a.num / "github"
    brut.mkdir(parents=True, exist_ok=True)
    (brut / f"{slug(a.requete)}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    n, total = ajouter(a.num, a.requete, res, a.etoiles_min, datetime.date.today().isoformat())
    print(f"{len(res)} resultats, {n} depots ajoutes, {total} dans {CSV.relative_to(R)}"
          + (f", {masques[0]} chaine(s) masquee(s)" if masques[0] else ""))
    time.sleep(2)   # l'API de recherche de GitHub limite a 30 requetes par minute
    return 0


if __name__ == "__main__":
    sys.exit(main())
