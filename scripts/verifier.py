#!/usr/bin/env python3
"""Controle d'une strategie ecrite par etapes (skill arpenteur).

Sortie non nulle si un chapitre present est sous le plancher, contient un caractere interdit,
ou si un fichier .md ou .json du projet contient un motif de secret.

Usage : python3 scripts/verifier.py [racine]
Sans argument, la racine est le dossier parent de scripts/ (le projet ou le script a ete copie).
Les planchers se reglent dans strategie.json a la racine (cle "plancher") ; sinon valeurs par defaut.
"plancher_chapitres" les releve pour un chapitre donne ({"13": {"mots": 15000}}).
"exigences" liste les fichiers qu'un chapitre doit produire, controles des que le chapitre existe :
  {"chapitre": "01", "chemin": "connaissances/github.csv", "lignes_jugees": 60}   (colonne verdict remplie)
  {"chapitre": "05", "chemin": "gabarits/offre", "fichiers": 6}                    (fichiers .md du dossier)
  {"chapitre": "08", "chemin": "connaissances/sources.csv", "lignes": 150}         (lignes hors en-tete)
Le plancher ne se baisse pas pour faire passer un chapitre : on complete le chapitre.
"""
import csv
import json
import pathlib
import re
import sys

R = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent
DEFAUT = {"mots": 5000, "sources": 25, "recherches": 4}
INTERDITS = {"\u2014": "tiret cadratin", "\u2013": "tiret demi-cadratin"}
SECRET = re.compile(r"(sk-[A-Za-z0-9]{20,}|pplx-[A-Za-z0-9]{20,}|re_[A-Za-z0-9]{20,}"
                    r"|eyJ[A-Za-z0-9_-]{30,}\.|BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,})")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
URL = re.compile(r"https?://[^\s)\]>\"']+")


def lire_config():
    f = R / "strategie.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"ECHEC strategie.json illisible : {e}")


def exigence(x):
    """Erreurs d'une exigence de fichiers d'un chapitre (liste vide si elle tient)."""
    p = R / x["chemin"]
    nom = f"chapitre {x['chapitre']}: {x['chemin']}"
    if not p.exists():
        return [f"{nom} absent"]
    if "fichiers" in x:
        n = len([f for f in p.glob("*.md") if f.name.lower() != "readme.md"]) if p.is_dir() else 0
        return [] if n >= x["fichiers"] else [f"{nom} : {n} fichiers < {x['fichiers']}"]
    with open(p, newline="", encoding="utf-8") as f:
        lignes = list(csv.DictReader(f))
    if "lignes_jugees" in x:
        n = sum(1 for l in lignes if (l.get("verdict") or "").strip() in ("reprendre", "adapter", "inspirer", "ecarter"))
        return [] if n >= x["lignes_jugees"] else [f"{nom} : {n} lignes jugees < {x['lignes_jugees']}"]
    return [] if len(lignes) >= x.get("lignes", 0) else [f"{nom} : {len(lignes)} lignes < {x['lignes']}"]


def main():
    config = lire_config()
    plancher = {**DEFAUT, **config.get("plancher", {})}
    # chapitres soumis au plancher : par defaut tous ; "hors_plancher" liste les numeros exemptes (ex. le livre)
    exemptes = set(config.get("hors_plancher", []))
    erreurs = []
    chapitres = sorted((R / "chapitres").glob("[0-9][0-9]-*.md"))
    for c in chapitres:
        t = c.read_text(encoding="utf-8")
        num = c.name[:2]
        if num not in exemptes:
            pl = {**plancher, **config.get("plancher_chapitres", {}).get(num, {})}
            mots = len(re.findall(r"\w+", t))
            urls = set(URL.findall(t))
            if mots < pl["mots"]:
                erreurs.append(f"{c.name}: {mots} mots < {pl['mots']}")
            if len(urls) < pl["sources"]:
                erreurs.append(f"{c.name}: {len(urls)} sources < {pl['sources']}")
            rd = R / "recherche" / num
            n = len(list(rd.glob("*.json"))) if rd.is_dir() else 0
            if n < pl["recherches"]:
                erreurs.append(f"{c.name}: {n} recherches brutes dans recherche/{num} < {pl['recherches']}")
        for ch, nom in INTERDITS.items():
            if ch in t:
                erreurs.append(f"{c.name}: {nom} present")
        if EMOJI.search(t):
            erreurs.append(f"{c.name}: emoji present")
    presents = {c.name[:2] for c in chapitres}
    for x in config.get("exigences", []):
        if x.get("chapitre") in presents:
            erreurs += exigence(x)
    for f in list(R.rglob("*.md")) + list(R.rglob("*.json")):
        if ".git" in f.parts:
            continue
        if SECRET.search(f.read_text(encoding="utf-8", errors="ignore")):
            erreurs.append(f"{f.relative_to(R)}: motif de secret")
    print(f"{len(chapitres)} chapitre(s) controles")
    for e in erreurs:
        print("ECHEC", e)
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
