#!/usr/bin/env python3
"""Cree le squelette d'un depot de strategie (skill arpenteur).

Usage :
  python3 initialiser.py <dossier_cible> --nom "Nom" --site exemple.com --serveur ALIAS_SSH \
      --explication "ce que fait le business, en une proposition" [--gerant "Prenom"] \
      [--depot /chemin/du/depot/sur/le/serveur] [--langue francais] \
      [--etape-3 "Recrutement des prestataires"] [--etape-4 "Programme de partenaires"]

Ecrit dans le dossier cible (cree s'il n'existe pas, refuse s'il contient deja plan.md ou strategie.json) :
  plan.md, strategie.json, AUTONOMOUS_PROGRESS.md, .gitignore, scripts/ (verifier, perplexity, assembleur),
  chapitres/, recherche/, livre/parties/, gabarits/offre/, gabarits/partenaires/, connaissances/, contenus/exemples/.
N'initialise pas git, n'envoie rien, n'appelle aucun service.
"""
import argparse
import datetime
import json
import pathlib
import re
import shutil
import stat
import sys

ICI = pathlib.Path(__file__).resolve().parent
MODELES = ICI.parent / "modeles"
SCRIPTS = ["verifier.py", "perplexity.sh", "assembler_livre.py"]
DOSSIERS = ["chapitres", "recherche", "livre/parties", "gabarits/offre", "gabarits/partenaires",
            "connaissances", "contenus/exemples"]
INTERDITS = ("\u2014", "\u2013")


def slug(texte):
    s = re.sub(r"[^a-z0-9]+", "-", texte.lower()).strip("-")
    return s or "business"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cible")
    p.add_argument("--nom", required=True)
    p.add_argument("--site", required=True)
    p.add_argument("--serveur", required=True, help="alias SSH du serveur, lu en lecture seule")
    p.add_argument("--explication", required=True)
    p.add_argument("--gerant", default="le gerant")
    p.add_argument("--depot", default="A PRECISER (chemin du depot sur le serveur)")
    p.add_argument("--langue", default="francais")
    p.add_argument("--etape-3", default="Cote offre : recrutement des prestataires ou des fournisseurs")
    p.add_argument("--etape-4", default="Programme de partenaires qui alimentent l'offre")
    a = p.parse_args()

    for valeur in vars(a).values():
        if any(ch in str(valeur) for ch in INTERDITS):
            sys.exit("ECHEC tiret cadratin ou demi-cadratin dans un parametre : le remplacer par une virgule")

    cible = pathlib.Path(a.cible).expanduser().resolve()
    for f in ("plan.md", "strategie.json"):
        if (cible / f).exists():
            sys.exit(f"ECHEC {cible / f} existe deja : rien n'est ecrase")

    livre = f"livre/strategie-{slug(a.nom)}.md"
    valeurs = {"NOM": a.nom, "SITE": a.site, "SERVEUR": a.serveur, "EXPLICATION": a.explication,
               "GERANT": a.gerant, "CHEMIN_DEPOT": a.depot, "LANGUE": a.langue,
               "ETAPE_3": a.etape_3, "ETAPE_4": a.etape_4, "LIVRE": livre,
               "DATE": datetime.date.today().isoformat()}

    def remplir(texte):
        texte = re.sub(r"\{\{([A-Z_0-9]+)\}\}", lambda m: valeurs.get(m.group(1), m.group(0)), texte)
        reste = re.findall(r"\{\{[A-Z_0-9]+\}\}", texte)
        if reste:
            sys.exit(f"ECHEC variables non remplies : {sorted(set(reste))}")
        return texte

    cible.mkdir(parents=True, exist_ok=True)
    for d in DOSSIERS:
        (cible / d).mkdir(parents=True, exist_ok=True)
    (cible / "scripts").mkdir(exist_ok=True)
    for s in SCRIPTS:
        dest = cible / "scripts" / s
        shutil.copyfile(ICI / s, dest)
        dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP)

    (cible / "plan.md").write_text(remplir((MODELES / "plan.md").read_text(encoding="utf-8")), encoding="utf-8")
    journal = cible / "AUTONOMOUS_PROGRESS.md"
    if not journal.exists():
        journal.write_text(remplir((MODELES / "journal.md").read_text(encoding="utf-8")), encoding="utf-8")
    gi = cible / ".gitignore"
    lignes = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    for l in ("*.tmp", "recherche/*/brut/", "recherche/.verrou", "recherche/.appels-*"):
        if l not in lignes:
            lignes.append(l)
    gi.write_text("\n".join(lignes) + "\n", encoding="utf-8")

    config = {"nom": a.nom, "site": a.site, "serveur": a.serveur, "explication": a.explication,
              "gerant": a.gerant, "titre_livre": f"Strategie globale de {a.nom}", "livre": livre,
              "chapitres": 13, "plancher": {"mots": 5000, "sources": 25, "recherches": 4},
              "hors_plancher": [], "cree_le": valeurs["DATE"]}
    (cible / "strategie.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"squelette cree dans {cible}")
    print(f"livre attendu : {livre}")
    print("suite : relire plan.md avec le proprietaire (etapes 3 et 4 surtout), git init, puis lancer les sessions")


if __name__ == "__main__":
    main()
