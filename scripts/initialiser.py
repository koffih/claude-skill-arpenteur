#!/usr/bin/env python3
"""Cree le squelette d'un depot de strategie (skill arpenteur).

Usage :
  python3 initialiser.py <dossier_cible> --nom "Nom" --site exemple.com --serveur ALIAS_SSH \
      --explication "ce que fait le business, en une proposition" [--gerant "Prenom"] \
      [--depot /chemin/du/depot/sur/le/serveur] [--langue francais] \
      [--etape-offre "Recrutement des prestataires"] [--etape-partenaires "Programme de partenaires"] \
      [--dossiers-locaux "~/projet ~/moissonneur" | auto] [--profil standard|profond] [--directives "..."] \
      [--marque-edition none|<marque du skill dossier>]
(--etape-3 et --etape-4 restent acceptees : anciens noms des titres des etapes 5 et 6.)

Profils de plancher par chapitre : standard (5 000 mots, 25 URL, 4 recherches, cible 12 000 mots) ; profond
(10 000 mots, 40 URL, 7 recherches, 15 000 mots pour le pilotage et la feuille de route, cible 18 000 mots et
20 000 pour ces deux chapitres), pour un livre de plusieurs centaines de pages. La cible n'est qu'un avertissement.

Ecrit dans le dossier cible (cree s'il n'existe pas, refuse s'il contient deja plan.md ou strategie.json) :
  plan.md, strategie.json, AUTONOMOUS_PROGRESS.md (tableau des etapes tire du plan), .gitignore, scripts/,
  chapitres/, annexes/, recherche/, livre/parties/, gabarits/offre/, gabarits/partenaires/, contenus/exemples/,
  connaissances/ (decouverte.md et l'en-tete des registres arbre.csv, decisions.csv, chiffres.csv, horaire.csv).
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
SCRIPTS = ["verifier.py", "perplexity.sh", "assembler_livre.py", "github_inventaire.py", "decouvrir.py",
           "decisions.py", "controler_liens.py", "editer_livre.py", "editer_livre.mjs"]
DOSSIERS = ["chapitres", "annexes", "recherche", "livre/parties", "gabarits/offre", "gabarits/partenaires",
            "connaissances", "contenus/exemples", "livre/edition"]
PROFILS = {
    "standard": {"plancher": {"mots": 5000, "sources": 25, "recherches": 4}, "plancher_chapitres": {},
                 "cible": {"mots": 12000}, "cible_chapitres": {}},
    "profond": {"plancher": {"mots": 10000, "sources": 40, "recherches": 7},
                "plancher_chapitres": {"17": {"mots": 15000}, "18": {"mots": 15000}},
                "cible": {"mots": 18000}, "cible_chapitres": {"17": 20000, "18": 20000}},
}
# Registres tenus au fil des etapes : en-tete ecrit a l'initialisation, lignes ajoutees par chaque etape.
REGISTRES = {
    "arbre.csv": ["branche", "rameau", "question", "etat_actuel", "chapitre", "priorite", "couvert", "ajoute_a"],
    "decisions.csv": ["id", "chapitre", "question", "recommandation", "nature", "echeance", "remplace", "doublon_de"],
    "chiffres.csv": ["grandeur", "valeur", "date", "commande", "chapitre", "remplace"],
    "horaire.csv": ["machine", "fuseau", "heure_locale", "heure_gerant", "tache", "frequence", "source", "etat",
                    "chapitre"],
}
EXIGENCES = [
    {"chapitre": "00", "chemin": "connaissances/decisions.csv", "lignes": 5, "colonnes": REGISTRES["decisions.csv"]},
    {"chapitre": "00", "chemin": "connaissances/chiffres.csv", "lignes": 5, "colonnes": REGISTRES["chiffres.csv"]},
    {"chapitre": "00", "chemin": "connaissances/horaire.csv", "lignes": 1, "colonnes": REGISTRES["horaire.csv"]},
    {"chapitre": "01", "chemin": "connaissances/arbre.csv", "lignes": 150, "colonnes": REGISTRES["arbre.csv"]},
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


def tableau_etapes(plan, exigences):
    """Tableau des etapes du journal, tire du plan rempli : les deux ne peuvent plus diverger."""
    lignes = ["| Etape | Fichier | Etat | Mots | URL | Recherches | Commit |", "|---|---|---|---|---|---|---|"]
    for m in re.finditer(r"^(\d+)\. \*\*(.+?)\*\* : (\S+)\s*$", plan, re.M):
        num, fichier = m.group(1), m.group(3)
        produits = [x["chemin"] for x in exigences if x["chapitre"] == f"{int(num):02d}"]
        if produits:
            fichier += f" (et {', '.join(produits)})"
        lignes.append(f"| {num} | {fichier} | a faire | | | | |")
    if len(lignes) < 3:
        sys.exit("ECHEC aucune etape lue dans le plan (lignes « N. **Titre** : fichier »)")
    return "\n".join(lignes)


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
    p.add_argument("--etape-offre", "--etape-3", dest="etape_offre",
                   default="Cote offre : recrutement des prestataires ou des fournisseurs",
                   help="titre de l'etape 5 (cote offre, adapte au business)")
    p.add_argument("--etape-partenaires", "--etape-4", dest="etape_partenaires",
                   default="Programme de partenaires qui alimentent l'offre",
                   help="titre de l'etape 6 (partenaires qui alimentent l'offre)")
    p.add_argument("--marque-edition", default="none",
                   help="marque du skill dossier pour l'edition Word et PDF (etape 20), none par defaut")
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
               "ETAPE_OFFRE": a.etape_offre, "ETAPE_PARTENAIRES": a.etape_partenaires, "LIVRE": livre,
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

    plan = remplir((MODELES / "plan.md").read_text(encoding="utf-8"))
    (cible / "plan.md").write_text(plan, encoding="utf-8")
    valeurs["TABLEAU_ETAPES"] = tableau_etapes(plan, EXIGENCES)
    for nom, colonnes in REGISTRES.items():
        f = cible / "connaissances" / nom
        if not f.exists():
            f.write_text(",".join(colonnes) + "\n", encoding="utf-8")
    if not a.sans_decouverte:
        subprocess.run([sys.executable, str(ICI / "decouvrir.py"), a.nom, "--sortie",
                        str(cible / "connaissances" / "decouverte.md")], timeout=600)
    journal = cible / "AUTONOMOUS_PROGRESS.md"
    if not journal.exists():
        journal.write_text(remplir((MODELES / "journal.md").read_text(encoding="utf-8")), encoding="utf-8")
    gi = cible / ".gitignore"
    lignes = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
    for l in ("*.tmp", "recherche/*/brut/", "recherche/.verrou", "recherche/.appels-*", "livre/edition/source/",
              "livre/edition/travail/"):
        if l not in lignes:
            lignes.append(l)
    gi.write_text("\n".join(lignes) + "\n", encoding="utf-8")

    config = {"nom": a.nom, "site": a.site, "serveur": a.serveur, "explication": a.explication,
              "gerant": a.gerant, "titre_livre": f"Strategie globale de {a.nom}", "livre": livre,
              "chapitres": N_CHAPITRES, "profil": a.profil, **PROFILS[a.profil], "exigences": EXIGENCES,
              "hors_plancher": [], "marque_edition": a.marque_edition, "chiffres_cles": [],
              "cree_le": valeurs["DATE"]}
    (cible / "strategie.json").write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"squelette cree dans {cible}")
    print(f"livre attendu : {livre}")
    print("suite : relire plan.md avec le proprietaire (etapes 5 et 6 surtout), git init, puis lancer les sessions")


if __name__ == "__main__":
    main()
