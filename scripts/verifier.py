#!/usr/bin/env python3
"""Controle d'une strategie ecrite par etapes (skill arpenteur).

Sortie non nulle si un chapitre present est sous le plancher, si un fichier .md ou .csv ecrit (hors .git,
recherche/ et livre/edition/) contient un tiret cadratin, un demi-cadratin ou un emoji, si un fichier .md, .csv
ou .json contient un motif de secret, ou si le registre des decisions (connaissances/decisions.csv) est incoherent.
Un chapitre au-dessus de la cible de longueur (cles "cible" et "cible_chapitres") donne un avertissement, pas
un echec : le dire dans le journal, ou deplacer les releves longs dans annexes/NN-<slug>.md.

Usage : python3 scripts/verifier.py [racine]
Sans argument, la racine est le dossier parent de scripts/ (le projet ou le script a ete copie).
Les planchers se reglent dans strategie.json a la racine (cle "plancher") ; sinon valeurs par defaut.
"plancher_chapitres" les releve pour un chapitre donne ({"13": {"mots": 15000}}).
"exigences" liste les fichiers qu'un chapitre doit produire, controles des que le chapitre existe :
  {"chapitre": "01", "chemin": "connaissances/github.csv", "lignes_jugees": 60}   (colonne verdict remplie)
  {"chapitre": "05", "chemin": "gabarits/offre", "fichiers": 6}                    (fichiers .md du dossier)
  {"chapitre": "08", "chemin": "connaissances/sources.csv", "lignes": 150}         (lignes hors en-tete)
  "colonnes": ["id", "question"] s'ajoute a une exigence de fichier CSV : ces colonnes doivent etre dans l'en-tete.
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
EXEMPTS = ("recherche", "livre/edition", ".git")   # brut des sources, edition generee, historique
DECISIONS = "connaissances/decisions.csv"
COLONNES_DECISIONS = ["id", "chapitre", "question", "recommandation", "nature", "echeance", "remplace", "doublon_de"]
NATURES = {"regle", "production", "depense", "droit", "geste exterieur"}
ID_DECISION = re.compile(r"^(\d\d)-Q(\d+)$")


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
        lecteur = csv.DictReader(f)
        lignes = list(lecteur)
        entete = lecteur.fieldnames or []
    manquantes = [c for c in x.get("colonnes", []) if c not in entete]
    if manquantes:
        return [f"{nom} : colonnes absentes de l'en-tete {manquantes}"]
    if "lignes_jugees" in x:
        n = sum(1 for l in lignes if (l.get("verdict") or "").strip() in ("reprendre", "adapter", "inspirer", "ecarter"))
        return [] if n >= x["lignes_jugees"] else [f"{nom} : {n} lignes jugees < {x['lignes_jugees']}"]
    return [] if len(lignes) >= x.get("lignes", 0) else [f"{nom} : {len(lignes)} lignes < {x['lignes']}"]


def exempte(f):
    rel = f.relative_to(R).as_posix()
    return any(rel == e or rel.startswith(e + "/") for e in EXEMPTS)


def typographie(f):
    """Erreurs de typographie d'un fichier ecrit (tirets interdits, emoji)."""
    t = f.read_text(encoding="utf-8", errors="ignore")
    rel = f.relative_to(R).as_posix()
    erreurs = [f"{rel}: {nom} present" for ch, nom in INTERDITS.items() if ch in t]
    if EMOJI.search(t):
        erreurs.append(f"{rel}: emoji present")
    return erreurs


def registre_decisions(chapitres):
    """Coherence de connaissances/decisions.csv : identifiants NN-Qk uniques, chapitre accorde, nature connue,
    renvois (remplace, doublon_de) vers un identifiant existant, et chaque identifiant cite dans son chapitre."""
    p = R / DECISIONS
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        lecteur = csv.DictReader(f)
        lignes = list(lecteur)
        entete = lecteur.fieldnames or []
    manquantes = [c for c in COLONNES_DECISIONS if c not in entete]
    if manquantes:
        return [f"{DECISIONS} : colonnes absentes {manquantes}"]
    erreurs, vus = [], set()
    textes = {c.name[:2]: c.read_text(encoding="utf-8", errors="ignore") for c in chapitres}
    for n, l in enumerate(lignes, start=2):
        i = (l["id"] or "").strip()
        m = ID_DECISION.match(i)
        if not m:
            erreurs.append(f"{DECISIONS} ligne {n} : identifiant '{i}' hors du format NN-Qk")
            continue
        if i in vus:
            erreurs.append(f"{DECISIONS} : identifiant {i} en double")
        vus.add(i)
        if (l["chapitre"] or "").strip().zfill(2) != m.group(1):
            erreurs.append(f"{DECISIONS} : {i} rattache au chapitre '{l['chapitre']}'")
        if (l["nature"] or "").strip() not in NATURES:
            erreurs.append(f"{DECISIONS} : {i} nature '{l['nature']}' hors de {sorted(NATURES)}")
        if m.group(1) in textes and not re.search(rf"(?<![\w-]){re.escape(i)}(?!\d)", textes[m.group(1)]):
            erreurs.append(f"{DECISIONS} : {i} n'est pas cite dans son chapitre {m.group(1)}")
    for l in lignes:
        for cle in ("remplace", "doublon_de"):
            v = (l.get(cle) or "").strip()
            if v and v not in vus:
                erreurs.append(f"{DECISIONS} : {l['id']} {cle} {v} inconnu")
    return erreurs


def main():
    config = lire_config()
    plancher = {**DEFAUT, **config.get("plancher", {})}
    # chapitres soumis au plancher : par defaut tous ; "hors_plancher" liste les numeros exemptes (ex. le livre)
    exemptes = set(config.get("hors_plancher", []))
    erreurs, avertissements = [], []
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
            cible = config.get("cible_chapitres", {}).get(num, config.get("cible", {}).get("mots"))
            if cible and mots > cible:
                avertissements.append(f"{c.name}: {mots} mots > cible {cible} : le dire dans le journal, ou "
                                      f"deplacer les releves longs dans annexes/{num}-<slug>.md")
    presents = {c.name[:2] for c in chapitres}
    for x in config.get("exigences", []):
        if x.get("chapitre") in presents:
            erreurs += exigence(x)
    erreurs += registre_decisions(chapitres)
    ecrits = sorted(f for ext in ("*.md", "*.csv") for f in R.rglob(ext))
    for f in ecrits:
        if not exempte(f):
            erreurs += typographie(f)
    for f in ecrits + list(R.rglob("*.json")):
        if ".git" in f.parts:
            continue
        if SECRET.search(f.read_text(encoding="utf-8", errors="ignore")):
            erreurs.append(f"{f.relative_to(R)}: motif de secret")
    print(f"{len(chapitres)} chapitre(s) controles")
    for a in avertissements:
        print("AVERTISSEMENT", a)
    for e in erreurs:
        print("ECHEC", e)
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
