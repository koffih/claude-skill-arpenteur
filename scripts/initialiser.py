#!/usr/bin/env python3
"""Cree le squelette d'un depot de strategie (skill arpenteur).

Usage :
  python3 initialiser.py <dossier_cible> --nom "Nom" --site exemple.com --serveur ALIAS_SSH \
      --explication "ce que fait le business, en une proposition" [--gerant "Prenom"] \
      [--depot /chemin/du/depot/sur/le/serveur] [--langue francais] \
      [--etape-3 "Recrutement des prestataires"] [--etape-4 "Programme de partenaires"] \
      [--dossiers-locaux "~/projet ~/moissonneur" | auto] [--profil standard|profond] [--directives "..."]

Profils de plancher par chapitre : standard (5 000 mots, 25 URL, 4 recherches) ; profond (10 000 mots, 40 URL,
7 recherches, 15 000 mots pour le pilotage et la feuille de route), pour un livre de plusieurs centaines de pages.

Ecrit dans le dossier cible (cree s'il n'existe pas, refuse s'il contient deja plan.md ou strategie.json) :
  plan.md, strategie.json, AUTONOMOUS_PROGRESS.md, .gitignore, scripts/ (verifier, perplexity, assembleur),
  chapitres/, recherche/, livre/parties/, gabarits/offre/, gabarits/partenaires/, connaissances/ (avec decouverte.md), contenus/exemples/.
Sans --sans-decouverte, lance decouvrir.py (lecture seule) pour trouver les dossiers locaux.
N'initialise pas git, n'envoie rien, n'appelle aucun service.
"""
import argparse
import datetime
import json
import pathlib
import re
import shutil
import stat
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
MODELES = ICI.parent / "modeles"
SCRIPTS = ["verifier.py", "perplexity.sh", "assembler_livre.py", "github_inventaire.py", "decouvrir.py"]
DOSSIERS = ["chapitres", "recherche", "livre/parties", "gabarits/offre", "gabarits/partenaires",
            "connaissances", "contenus/exemples", "livre/edition"]
PROFILS = {
    "standard": {"plancher": {"mots": 5000, "sources": 25, "recherches": 4}, "plancher_chapitres": {}},
    "profond": {"plancher": {"mots": 10000, "sources": 40, "recherches": 7},
                "plancher_chapitres": {"17": {"mots": 15000}, "18": {"mots": 15000}}},
}
EXIGENCES = [
    {"chapitre": "01", "chemin": "connaissances/arbre.csv", "lignes": 150},
    {"chapitre": "02", "chemin": "connaissances/github.csv", "lignes_jugees": 80},
    {"chapitre": "06", "chemin": "gabarits/offre", "fichiers": 6},
    {"chapitre": "07", "chemin": "gabarits/partenaires", "fichiers": 6},
    {"chapitre": "10", "chemin": "connaissances/sources.csv", "lignes": 200},
    {"chapitre": "11", "chemin": "contenus/exemples", "fichiers": 40},
]
N_CHAPITRES = 19
DIRECTIVES_DEFAUT = ("Aucune directive particuliere : couvrir tout l'arbre du cycle de vie du produit (etape 1), "
                     "avec les outils les plus puissants disponibles, dans le respect de la loi.")
INTERDITS = ("\u2014", "\u2013")


def slug(texte):
    s = re.sub(r"[^a-z0-9]+", "-", texte.lower()).strip("-")
    return s or "business"


def plancher_texte(profil):
    p = profil["plancher"]
    t = f"au moins {p['mots']} mots, {p['sources']} URL de sources distinctes, {p['recherches']} recherches brutes " \
        f"dans recherche/<NN>/ (fichiers .json produits par scripts/perplexity.sh)"
    for num, v in sorted(profil["plancher_chapitres"].items()):
        t += f" ; chapitre {num} : {v.get('mots', p['mots'])} mots"
    return t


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
    p.add_argument("--dossiers-locaux", default="auto",
                   help="dossiers de cette machine lus en lecture seule ; auto : ceux que decouvrir.py trouve")
    p.add_argument("--directives", default=DIRECTIVES_DEFAUT,
                   help="ce que le proprietaire tient a voir traite pour ce produit (texte libre)")
    p.add_argument("--sans-decouverte", action="store_true", help="ne pas lancer decouvrir.py")
    p.add_argument("--profil", choices=sorted(PROFILS), default="standard")
    a = p.parse_args()

    for valeur in vars(a).values():
        if any(ch in str(valeur) for ch in INTERDITS):
            sys.exit("ECHEC tiret cadratin ou demi-cadratin dans un parametre : le remplacer par une virgule")

    cible = pathlib.Path(a.cible).expanduser().resolve()
    for f in ("plan.md", "strategie.json"):
        if (cible / f).exists():
            sys.exit(f"ECHEC {cible / f} existe deja : rien n'est ecrase")

    decouverte = None
    if not a.sans_decouverte:
        r = subprocess.run([sys.executable, str(ICI / "decouvrir.py"), a.nom, "--json"],
                           capture_output=True, text=True, errors="replace", timeout=600)
        if r.returncode == 0 and r.stdout.strip():
            decouverte = json.loads(r.stdout)
    if a.dossiers_locaux == "auto":
        a.dossiers_locaux = " ".join(d["chemin"] for d in (decouverte or {}).get("dossiers", [])) or "aucun"
    livre = f"livre/strategie-{slug(a.nom)}.md"
    valeurs = {"NOM": a.nom, "SITE": a.site, "SERVEUR": a.serveur, "EXPLICATION": a.explication,
               "GERANT": a.gerant, "CHEMIN_DEPOT": a.depot, "LANGUE": a.langue,
               "ETAPE_3": a.etape_3, "ETAPE_4": a.etape_4, "LIVRE": livre,
               "DOSSIERS_LOCAUX": a.dossiers_locaux, "DIRECTIVES": a.directives, "PLANCHER": plancher_texte(PROFILS[a.profil]),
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
    if not a.sans_decouverte:
        subprocess.run([sys.executable, str(ICI / "decouvrir.py"), a.nom, "--sortie",
                        str(cible / "connaissances" / "decouverte.md")], timeout=600)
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
              "chapitres": N_CHAPITRES, "profil": a.profil, **PROFILS[a.profil], "exigences": EXIGENCES,
              "hors_plancher": [], "cree_le": valeurs["DATE"]}
    (cible / "strategie.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"squelette cree dans {cible}")
    print(f"livre attendu : {livre}")
    print("suite : relire plan.md avec le proprietaire (etapes 4 et 5 surtout), git init, puis lancer les sessions")


if __name__ == "__main__":
    main()
