#!/usr/bin/env python3
"""Assemble le livre de la strategie a partir des chapitres et des parties ecrites a la main (skill arpenteur).

Entrees :
  strategie.json              nom, site, gerant, titre_livre, livre (chemin de sortie), chapitres (nombre)
  livre/parties/synthese.md   synthese de direction (ecrite a la main)
  chapitres/NN-*.md           chapitres 00 a N-1, repris tels quels, titres abaisses d'un niveau
  livre/parties/decisions.md  annexe A, decisions a prendre (ecrite a la main)
Sortie :
  le fichier nomme par "livre"  sommaire, synthese, chapitres, annexe A, annexe B (bibliographie dedoublonnee,
                                calculee a partir des URL citees dans les chapitres et les parties)

Usage : python3 scripts/assembler_livre.py [--controle]
Avec --controle, le script n'ecrit rien : il refait l'assemblage en memoire et sort en erreur si le livre
sur le disque n'est pas a jour, s'il manque un chapitre ou la section des decisions, ou s'il contient un
caractere interdit.
"""
import json
import re
import sys
import pathlib
from collections import OrderedDict
from urllib.parse import urlsplit

R = pathlib.Path(__file__).resolve().parent.parent
CHAPITRES = R / "chapitres"
PARTIES = R / "livre" / "parties"
CONFIG = json.loads((R / "strategie.json").read_text(encoding="utf-8"))
SORTIE = R / CONFIG.get("livre", "livre/strategie.md")
TITRE = CONFIG.get("titre_livre", f"Strategie globale de {CONFIG['nom']}")
N_CHAPITRES = int(CONFIG.get("chapitres", 13))
URL = re.compile(r"https?://[^\s)\]>\"'`|]+")
INTERDITS = {"\u2014": "tiret cadratin", "\u2013": "tiret demi-cadratin"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
CLOTURE = ".,;:!?"


def ancre(titre):
    """Ancre a la maniere de GitHub : minuscules, ponctuation retiree, espaces en tirets."""
    t = titre.strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def milliers(n):
    return f"{n:,}".replace(",", " ")


def abaisser(texte, niveaux=1):
    """Abaisse les titres Markdown d'un niveau, sans toucher aux blocs de code."""
    sortie, dans_code, marque = [], False, ""
    for ligne in texte.splitlines():
        m = re.match(r"^(\s*)(`{3,}|~{3,})", ligne)
        if m:
            if not dans_code:
                dans_code, marque = True, m.group(2)[0]
            elif m.group(2)[0] == marque:
                dans_code = False
            sortie.append(ligne)
            continue
        if not dans_code and re.match(r"^#{1,5} ", ligne):
            ligne = "#" * niveaux + ligne
        sortie.append(ligne)
    return "\n".join(sortie).rstrip() + "\n"


def nettoyer_url(u):
    while u and u[-1] in CLOTURE:
        u = u[:-1]
    # parenthese fermante orpheline deja exclue par l'expression ; crochet ou accolade residuels
    return u.rstrip("}")


def cle_url(u):
    p = urlsplit(u)
    hote = p.netloc.lower()
    chemin = p.path.rstrip("/")
    return (hote[4:] if hote.startswith("www.") else hote, chemin, p.query)


def domaine(u):
    h = urlsplit(u).netloc.lower()
    return h[4:] if h.startswith("www.") else h


def lire_chapitres():
    fichiers = sorted(CHAPITRES.glob("[0-9][0-9]-*.md"))
    chapitres = []
    for f in fichiers:
        num = f.name[:2]
        if int(num) >= N_CHAPITRES:
            continue
        texte = f.read_text(encoding="utf-8")
        premiere = texte.splitlines()[0]
        if not premiere.startswith("# "):
            raise SystemExit(f"{f.name} : la premiere ligne n'est pas un titre de niveau 1")
        chapitres.append({"num": int(num), "fichier": f.name, "titre": premiere[2:].strip(),
                          "texte": texte, "mots": len(re.findall(r"\w+", texte))})
    return chapitres


def bibliographie(sources):
    """sources : liste de (etiquette, texte). Rend le Markdown de l'annexe B et le nombre d'URL uniques."""
    vues = OrderedDict()  # cle -> [forme affichee, ensemble d'etiquettes]
    for etiquette, texte in sources:
        for brute in URL.findall(texte):
            u = nettoyer_url(brute)
            if not urlsplit(u).netloc:
                continue
            k = cle_url(u)
            if k not in vues:
                vues[k] = [u, []]
            if etiquette not in vues[k][1]:
                vues[k][1].append(etiquette)
    par_domaine = {}
    for u, etiquettes in vues.values():
        par_domaine.setdefault(domaine(u), []).append((u, etiquettes))
    lignes = []
    for d in sorted(par_domaine):
        lignes.append(f"**{d}**")
        lignes.append("")
        for u, etiquettes in sorted(par_domaine[d], key=lambda x: x[0].lower()):
            lignes.append(f"- {u} ({', '.join(etiquettes)})")
        lignes.append("")
    return "\n".join(lignes).rstrip() + "\n", len(vues), len(par_domaine)


def assembler():
    chapitres = lire_chapitres()
    nums = [c["num"] for c in chapitres]
    if nums != list(range(N_CHAPITRES)):
        raise SystemExit(f"chapitres attendus 00 a {N_CHAPITRES - 1:02d}, trouves : {nums}")
    synthese = (PARTIES / "synthese.md").read_text(encoding="utf-8")
    decisions = (PARTIES / "decisions.md").read_text(encoding="utf-8")
    if not synthese.startswith("# ") or not decisions.startswith("# "):
        raise SystemExit("synthese.md et decisions.md doivent commencer par un titre de niveau 1")
    titre_synthese = synthese.splitlines()[0][2:].strip()
    titre_decisions = decisions.splitlines()[0][2:].strip()

    sources = [("synthese", synthese)] + [(f"chap. {c['num']}", c["texte"]) for c in chapitres] \
        + [("annexe A", decisions)]
    biblio, n_urls, n_domaines = bibliographie(sources)
    titre_biblio = "Annexe B : bibliographie dedoublonnee"

    total_mots = sum(c["mots"] for c in chapitres)
    tete = [
        f"# {TITRE}",
        "",
        f"{CONFIG.get('explication', CONFIG['nom'])} ({CONFIG.get('site', '')}), sous la conduite de "
        f"{CONFIG.get('gerant', 'son gerant')}. Strategie ecrite"
        + (f" a partir du {CONFIG['cree_le']}" if CONFIG.get("cree_le") else "")
        + " par des sessions autonomes, a partir de lectures "
        "en lecture seule des serveurs et de recherches sourcees. Ce livre est assemble par `scripts/assembler_livre.py` : les chapitres sont repris "
        "tels quels depuis `chapitres/`, seuls leurs titres sont abaisses d'un niveau ; la synthese et l'annexe "
        "des decisions sont ecrites pour le livre ; la bibliographie est calculee.",
        "",
        "Rien de ce qui est decrit ici n'a ete envoye, publie ni deploye. Les gabarits, scripts et regles sont des "
        "brouillons qui attendent les decisions de l'annexe A.",
        "",
        "## Sommaire",
        "",
        f"- [{titre_synthese}](#{ancre(titre_synthese)})",
    ]
    for c in chapitres:
        tete.append(f"- [{c['titre']}](#{ancre(c['titre'])}) ({milliers(c['mots'])} mots)")
    tete += [
        f"- [{titre_decisions}](#{ancre(titre_decisions)})",
        f"- [{titre_biblio}](#{ancre(titre_biblio)}) ({n_urls} adresses sur {n_domaines} domaines)",
        "",
        f"Les {len(chapitres)} chapitres comptent ensemble {milliers(total_mots)} mots ; chacun garde son propre sommaire, ses "
        "renvois internes (« section x.y » renvoie toujours au chapitre ou il est ecrit) et sa liste de "
        "sources.",
        "",
    ]
    corps = ["\n".join(tete), abaisser(synthese)]
    for c in chapitres:
        corps.append(abaisser(c["texte"]))
    corps.append(abaisser(decisions))
    corps.append(
        f"## {titre_biblio}\n\n"
        f"Toutes les adresses citees dans la synthese, les {len(chapitres)} chapitres et l'annexe A, dedoublonnees "
        f"(une adresse qui ne differe que par `www.`, `http` ou une barre oblique finale compte une fois), "
        f"rangees par domaine puis par ordre alphabetique, avec les chapitres qui les citent. "
        f"{n_urls} adresses, {n_domaines} domaines. Les controles HTTP faits a la redaction (adresses refusees "
        f"aux robots, sans reponse ou remplacees) sont notes a la fin de chaque chapitre ; les recherches brutes "
        f"qui ont fourni ces adresses sont rangees dans `recherche/NN/`.\n\n" + biblio)
    livre = "\n".join(p.rstrip() + "\n" for p in corps)
    return livre, chapitres, n_urls


def controler(livre, chapitres):
    erreurs = []
    for c in chapitres:
        if f"\n## {c['titre']}\n" not in livre:
            erreurs.append(f"chapitre absent du livre : {c['titre']}")
    if not re.search(r"^## .*Decisions a prendre", livre, re.M | re.I):
        erreurs.append("section « Decisions a prendre » absente")
    for ch, nom in INTERDITS.items():
        if ch in livre:
            erreurs.append(f"{nom} present dans le livre")
    if EMOJI.search(livre):
        erreurs.append("emoji present dans le livre")
    return erreurs


def main():
    livre, chapitres, n_urls = assembler()
    erreurs = controler(livre, chapitres)
    if "--controle" in sys.argv:
        if not SORTIE.exists() or SORTIE.read_text(encoding="utf-8") != livre:
            erreurs.append(f"{SORTIE.relative_to(R)} absent ou pas a jour : relancer sans --controle")
    else:
        if erreurs:
            for e in erreurs:
                print("ECHEC", e)
            sys.exit(1)
        SORTIE.parent.mkdir(exist_ok=True)
        SORTIE.write_text(livre, encoding="utf-8")
    mots = len(re.findall(r"\w+", livre))
    print(f"livre : {len(chapitres)} chapitres, {mots} mots, {n_urls} adresses uniques")
    for e in erreurs:
        print("ECHEC", e)
    sys.exit(1 if erreurs else 0)


if __name__ == "__main__":
    main()
