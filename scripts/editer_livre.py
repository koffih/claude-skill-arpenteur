#!/usr/bin/env python3
"""Prepare la source d'edition du livre pour le skill dossier (etape 20 du plan, skill arpenteur).

Entree :
  le livre assemble (cle "livre" de strategie.json), produit par scripts/assembler_livre.py, lu tel quel
Sortie :
  livre/edition/source/<livre>.md            livre complet au format du skill dossier (front matter, chapitres en "#")
  livre/edition/source/<livre>-direction.md  avec --direction : l'edition de direction (urgences, synthese, pour
                                             chaque chapitre son resume, ses decisions proposees et ce que le gerant
                                             tranche, la feuille de route entiere, l'annexe des decisions)

Reglages lus dans strategie.json (tous facultatifs) :
  marque_edition   marque du skill dossier, ou "none" (defaut) : rien ne dit que le produit se publie sous la
                   marque par defaut de la machine
  chiffres_cles    [[valeur, libelle, note], ...] : tuiles de la synthese ; chaque valeur doit figurer telle quelle
                   dans la synthese, sinon erreur (un chiffre de l'edition ne s'invente pas)
  date_edition     AAAA-MM-JJ ; defaut : date de modification du livre assemble (la source reste reproductible)
  version_edition  defaut "1.0"
  sections_direction  expression des titres de section gardes en --direction (defaut "resume|decisions proposees|tranche")

Transformations, toutes mecaniques (aucun texte n'est ecrit ici, hors front matter et titres de blocs) :
  - le titre du livre et son sommaire sont retires : dossier fait la page de garde et la table des matieres ;
  - les titres remontent d'un niveau (chapitre "##" -> "#", section "###" -> "##", sous-section "####" -> "###") ;
  - la numerotation automatique de dossier est coupee : les chapitres portent deja leurs numeros ;
  - le paragraphe d'ouverture du livre devient une note en tete de la synthese ;
  - l'encadre "En bref" de la synthese reprend mot pour mot les phrases en gras qui ouvrent les paragraphes de
    sa section "La these en une page" (sans cette section, pas d'encadre) ;
  - les liens internes [texte](#ancre) deviennent du texte (les ancres GitHub n'existent pas dans Word) ;
  - chaque tableau d'au moins trois colonnes recoit des largeurs calculees (aucun mot coupe dans une colonne
    etroite), communes aux tableaux de meme en-tete, et a partir de cinq colonnes la taille compacte ;
  - une puce qui commence par un numero ("- 1. Constat") echappe son point, sinon elle devient une liste "a.".

Usage : python3 scripts/editer_livre.py [--direction] [--controle]
Avec --controle, rien n'est ecrit : sortie en erreur si la source sur le disque n'est pas a jour.
Puis : node scripts/editer_livre.mjs --source <la source> (Word et PDF par le moteur du skill dossier).
"""
import datetime
import json
import pathlib
import re
import sys
import unicodedata

R = pathlib.Path(__file__).resolve().parent.parent
CONFIG = json.loads((R / "strategie.json").read_text(encoding="utf-8"))
LIVRE = R / CONFIG.get("livre", "livre/strategie.md")
PARTIES = R / "livre" / "parties"
DIRECTION = "--direction" in sys.argv
SORTIE = R / "livre" / "edition" / "source" / (LIVRE.stem + ("-direction" if DIRECTION else "") + ".md")
VERSION = str(CONFIG.get("version_edition", "1.0"))
MARQUE = CONFIG.get("marque_edition", "none") or "none"
CHIFFRES = [tuple(c) for c in CONFIG.get("chiffres_cles", [])]
GERANT = CONFIG.get("gerant", "le gerant")
# sections d'un chapitre gardees dans l'edition de direction (titre de niveau 3 dans le livre, sans accents) ;
# "sections_direction" dans strategie.json la remplace (par exemple "resume|tranche" si l'edition depasse 150 pages)
GARDEES = re.compile(CONFIG.get("sections_direction", r"resume|decisions proposees|tranche"), re.I)


def date_edition():
    if CONFIG.get("date_edition"):
        return CONFIG["date_edition"]
    return datetime.date.fromtimestamp(LIVRE.stat().st_mtime).isoformat()


def sans_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn").lower()


def titre_partie(nom):
    f = PARTIES / nom
    if not f.exists():
        return None
    premiere = f.read_text(encoding="utf-8").split("\n", 1)[0]
    return premiere[2:].strip() if premiere.startswith("# ") else None


def lire_livre():
    texte = LIVRE.read_text(encoding="utf-8")
    lignes = texte.split("\n")
    if not lignes or not lignes[0].startswith("# "):
        sys.exit(f"{LIVRE} : la premiere ligne doit etre le titre du livre")
    return lignes


def sections_niveau2(lignes):
    """Decoupe le livre en blocs ouverts par une ligne "## ". Rend (prelude, [(titre, lignes)])."""
    prelude, blocs, courant = [], [], None
    dans_code = False
    for l in lignes:
        if l.startswith("```"):
            dans_code = not dans_code
        if not dans_code and l.startswith("## "):
            courant = (l[3:].strip(), [])
            blocs.append(courant)
        elif courant is None:
            prelude.append(l)
        else:
            courant[1].append(l)
    return prelude, blocs


def remonter(lignes):
    sortie, dans_code = [], False
    for l in lignes:
        if l.startswith("```"):
            dans_code = not dans_code
        if not dans_code and re.match(r"#{2,6} ", l):
            l = l[1:]
        sortie.append(l)
    return sortie


def delier(l):
    l = re.sub(r"\[([^\]]+)\]\(#[^)]*\)", r"\1", l)
    # "- 1. Constat" serait lu comme une liste numerotee dans une puce (rendue "a. Constat") : echapper le point
    return re.sub(r"^(\s*[-*+] )(\d+)\. ", r"\1\2\\. ", l)


def paragraphes(lignes):
    paras, cour = [], []
    for l in lignes:
        if l.strip():
            cour.append(l.strip())
        elif cour:
            paras.append(" ".join(cour))
            cour = []
    if cour:
        paras.append(" ".join(cour))
    return paras


def encadre_synthese(corps):
    """Phrases en gras qui ouvrent les paragraphes de "La these en une page", mot pour mot."""
    debut = next((i for i, l in enumerate(corps)
                  if l.startswith("### ") and "these en une page" in sans_accents(l)), None)
    if debut is None:
        return []
    fin = next((i for i in range(debut + 1, len(corps)) if corps[i].startswith("### ")), len(corps))
    phrases = []
    for p in paragraphes(corps[debut + 1:fin]):
        m = re.match(r"\*\*(.+?)\*\*", p)
        if m:
            phrases.append(m.group(1).strip().rstrip(" :"))
    return [p if p.endswith((".", "!", "?")) else p + "." for p in phrases]


def cellules(ligne):
    return [c.strip() for c in ligne.strip().strip("|").split("|")]


def texte_cellule(c):
    c = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", c)
    return re.sub(r"[*`]|\{\{\w+:|\}\}", "", c)


def largeurs(entete, lignes):
    """Largeurs relatives : chaque colonne tient au moins son mot le plus long (plafonne a 18 signes, une URL
    se coupe de toute facon), le reste se partage comme le fait dossier (racine de la cellule la plus longue)."""
    n = len(entete)
    rangs = [entete] + [l + [""] * (n - len(l)) for l in lignes]
    mot = [max(min(max((len(w) for w in texte_cellule(r[i]).split()), default=1), 18) for r in rangs) for i in range(n)]
    longueur = [max(len(texte_cellule(r[i])) for r in rangs) for i in range(n)]
    signes_par_ligne = 100 if n >= 5 else 92
    plancher = [(m + 3) / signes_par_ligne for m in mot]
    if sum(plancher) >= 1:
        parts = [x / sum(plancher) for x in plancher]
    else:
        poids = [min(max(l ** 0.5 * 10, 40), 160) for l in longueur]
        parts = [x / sum(poids) for x in poids]
        for _ in range(20):  # relever les colonnes sous leur plancher, reprendre la place aux autres
            manque = [i for i in range(n) if parts[i] < plancher[i] - 1e-9]
            if not manque:
                break
            for i in manque:
                parts[i] = plancher[i]
            libres = [i for i in range(n) if i not in manque and parts[i] > plancher[i]]
            reste = 1 - sum(parts[i] for i in range(n) if i not in libres)
            total_libre = sum(parts[i] for i in libres)
            for i in libres:
                parts[i] = parts[i] / total_libre * reste
    return [max(1, round(x * 100)) for x in parts]


def tableaux(lignes):
    """Rend (debut, fin) de chaque tableau Markdown hors des blocs de code."""
    trouves, i, dans_code = [], 0, False
    while i < len(lignes):
        if lignes[i].startswith("```"):
            dans_code = not dans_code
        suivant = lignes[i + 1] if i + 1 < len(lignes) else ""
        if not dans_code and lignes[i].startswith("|") and re.match(r"^\|[\s:|-]+\|\s*$", suivant):
            j = i + 2
            while j < len(lignes) and lignes[j].startswith("|"):
                j += 1
            trouves.append((i, j))
            i = j
            continue
        i += 1
    return trouves


def habiller_tableaux(lignes):
    """Entoure chaque tableau d'au moins trois colonnes d'un bloc :::table avec ses largeurs ; compact des cinq.
    Les tableaux qui partagent le meme en-tete (ceux de l'annexe A, par exemple) recoivent les memes largeurs,
    calculees sur toutes leurs lignes."""
    groupes = {}
    for i, j in tableaux(lignes):
        groupes.setdefault(lignes[i].strip(), []).extend(cellules(x) for x in lignes[i + 2:j])
    commun = {e: ",".join(str(w) for w in largeurs(cellules(e), rangs)) for e, rangs in groupes.items()}
    sortie, i, dans_code = [], 0, False
    while i < len(lignes):
        l = lignes[i]
        if l.startswith("```"):
            dans_code = not dans_code
        suivant = lignes[i + 1] if i + 1 < len(lignes) else ""
        if not dans_code and l.startswith("|") and re.match(r"^\|[\s:|-]+\|\s*$", suivant):
            j = i + 2
            while j < len(lignes) and lignes[j].startswith("|"):
                j += 1
            entete = cellules(l)
            if len(entete) >= 3:
                ws = commun[l.strip()]
                options = f'widths="{ws}"' + (" compact" if len(entete) >= 5 else "")
                sortie += [f":::table{{{options}}}"] + lignes[i:j] + [":::"]
            else:
                sortie += lignes[i:j]
            i = j
            continue
        sortie.append(l)
        i += 1
    return sortie


def titre_dernier_chapitre():
    n = int(CONFIG.get("chapitres", 19))
    fichiers = [f for f in sorted((R / "chapitres").glob("[0-9][0-9]-*.md")) if int(f.name[:2]) < n]
    if not fichiers:
        return None
    premiere = fichiers[-1].read_text(encoding="utf-8").split("\n", 1)[0]
    return premiere[2:].strip()


def chapitre_direction(nom, contenu, garder_tout):
    """Pour l'edition de direction : le chapitre entier, ou seulement ses sections gardees."""
    if garder_tout:
        return contenu
    sortie, garder, dans_code = [], False, False
    for l in contenu:
        if l.startswith("```"):
            dans_code = not dans_code
        if not dans_code and l.startswith("### "):
            garder = bool(GARDEES.search(sans_accents(l)))
        if garder:
            sortie.append(l)
    return [""] + sortie


def construire():
    lignes = lire_livre()
    titre = lignes[0][2:].strip()
    prelude, blocs = sections_niveau2(lignes[1:])
    ouverture = paragraphes(prelude)
    noms = [b[0] for b in blocs]
    t_synthese, t_decisions, t_urgences = (titre_partie(n) for n in ("synthese.md", "decisions.md", "urgences.md"))
    if "Sommaire" not in noms or t_synthese not in noms:
        sys.exit(f"livre : sections 'Sommaire' ou '{t_synthese}' absentes : relancer scripts/assembler_livre.py")
    texte_synthese = "\n".join(next(b[1] for b in blocs if b[0] == t_synthese))
    for valeur, _, _ in CHIFFRES:
        if valeur not in texte_synthese:
            sys.exit(f"chiffre cle '{valeur}' absent de la synthese : corriger chiffres_cles dans strategie.json")
    nom, site = CONFIG["nom"], CONFIG.get("site", "")
    fichier = LIVRE.stem + ("-direction" if DIRECTION else "")
    date = date_edition()
    if DIRECTION:
        titre += " : edition de direction"
    fm = [
        "---",
        f'title: "{titre}"',
        'kind: "Strategie d\'entreprise"',
        (f'subtitle: "Ce que {GERANT} lit et tranche : urgences, synthese, decisions de chaque chapitre, feuille de '
         f'route et annexe des decisions. Le livre complet reste la reference."' if DIRECTION else
         f'subtitle: "La strategie complete et executable de {site or nom} : constat, sources, decisions, '
         'automatisation, pilotage et feuille de route, avec l\'annexe des decisions a prendre."'),
        f'short: "Strategie globale de {nom}"',
        f'client: "{nom}' + (f' ({site})' if site else "") + f', pour {GERANT}"',
        'author: "Sessions autonomes de la methode arpenteur"',
        f"date: {date}",
        f'version: "{VERSION}"',
        f'status: "A trancher par {GERANT} (annexe A)"',
        'confidential: "Document interne"',
        "lang: fr",
        "paper: letter",
        "theme: sobre",
        f"brand: {MARQUE}",
        "numbering: false",
        f"file: {fichier}",
        "history:",
        f'  - {{ version: "{VERSION}", date: "{date}", author: "Sessions autonomes", '
        f'change: "Premiere edition{" de direction" if DIRECTION else ""}" }}',
        "---",
        "",
    ]
    derniere = titre_dernier_chapitre()   # le dernier chapitre est la feuille de route : entier en direction
    corps = []
    for nom_bloc, contenu in blocs:
        if nom_bloc == "Sommaire":
            continue
        if DIRECTION and nom_bloc.lower().startswith("annexe b"):
            continue   # la bibliographie reste dans le livre complet
        corps.append(f"## {nom_bloc}")
        if nom_bloc == t_synthese:
            encadre = encadre_synthese(contenu)
            if encadre:
                corps += ["", ":::summary", " ".join(encadre), ":::"]
            if CHIFFRES:
                corps += ["", ":::kpis"] + [f"{v} | {l} | {n}" for v, l, n in CHIFFRES] + [":::"]
            corps += ["", ':::note{title="A propos de ce livre"}']
            for p in ouverture:
                # le livre ouvre sur l'explication de strategie.json, sans sujet : lui en donner un
                if p[:1].islower():
                    p = f"{nom} : {p}"
                corps += [p, ""]
            corps += [":::"]
        if DIRECTION and nom_bloc not in (t_synthese, t_decisions, t_urgences):
            contenu = chapitre_direction(nom_bloc, contenu, nom_bloc == derniere)
        corps += contenu
    sortie = fm + habiller_tableaux([delier(l) for l in remonter(corps)])
    return "\n".join(sortie).rstrip("\n") + "\n"


def main():
    source = construire()
    if "--controle" in sys.argv:
        if not SORTIE.exists() or SORTIE.read_text(encoding="utf-8") != source:
            sys.exit(f"{SORTIE.relative_to(R)} n'est pas a jour : relancer python3 scripts/editer_livre.py"
                     + (" --direction" if DIRECTION else ""))
        print(f"{SORTIE.relative_to(R)} a jour")
        return
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(source, encoding="utf-8")
    print(f"{SORTIE.relative_to(R)} : {len(source.splitlines())} lignes, {len(source.split())} mots")


if __name__ == "__main__":
    main()
