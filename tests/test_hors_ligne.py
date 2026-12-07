#!/usr/bin/env python3
"""Test hors ligne des scripts du skill arpenteur : aucun reseau, aucune cle reelle.

Usage : python3 tests/test_hors_ligne.py   (sortie non nulle au premier echec)
"""
import csv
import fcntl
import http.server
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

SKILL = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"
echecs = []


def verifier(nom, condition, detail=""):
    print(("ok   " if condition else "ECHEC"), nom, detail if not condition else "")
    if not condition:
        echecs.append(nom)


def lancer(cmd, cwd, env=None):
    return subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True, text=True)


def chapitre(num, titre, mots, urls, extra=""):
    corps = " ".join(["mot"] * mots)
    liens = "\n".join(f"- https://exemple-{num}-{i}.org/page" for i in range(urls))
    return f"# {num}. {titre}\n\n## Constat\n\n{corps}\n{extra}\n## Sources\n\n{liens}\n"


def ecrire_csv(chemin, colonnes, lignes):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colonnes)
        w.writeheader()
        w.writerows(lignes)


COL_DECISIONS = ["id", "chapitre", "question", "recommandation", "nature", "echeance", "remplace", "doublon_de"]
DECISIONS_00 = [{"id": f"00-Q{k}", "chapitre": "00", "question": f"Question {k} ?", "recommandation": "Oui.",
                 "nature": "regle", "echeance": "seance 0" if k < 3 else "seance 1", "remplace": "", "doublon_de": ""}
                for k in range(1, 6)]
CITES_00 = "\n## Ce que Awa tranche\n\n" + "\n".join(f"- 00-Q{k} : question {k}" for k in range(1, 6)) + "\n"


def remplir_registres(projet):
    c = projet / "connaissances"
    ecrire_csv(c / "decisions.csv", COL_DECISIONS, DECISIONS_00)
    ecrire_csv(c / "chiffres.csv", ["grandeur", "valeur", "date", "commande", "chapitre", "remplace"],
               [{"grandeur": f"g{k}", "valeur": str(k), "date": "2026-12-01", "commande": "SELECT 1",
                 "chapitre": "00", "remplace": ""} for k in range(5)])
    ecrire_csv(c / "horaire.csv", ["machine", "fuseau", "heure_locale", "heure_gerant", "tache", "frequence", "source",
                                   "etat", "chapitre"],
               [{"machine": "ESSAI", "fuseau": "UTC", "heure_locale": "01:50", "heure_gerant": "20:50",
                 "tache": "moisson", "frequence": "jour", "source": "crontab", "etat": "existant", "chapitre": "00"}])


with tempfile.TemporaryDirectory() as tmp:
    projet = pathlib.Path(tmp) / "essai-strategie"
    init = [sys.executable, str(SCRIPTS / "initialiser.py"), str(projet), "--nom", "Essai Co", "--site",
            "essai.example", "--serveur", "ESSAI", "--explication", "service d'essai", "--sans-decouverte", "--gerant", "Awa"]

    # 1. initialisation
    r = lancer(init, tmp)
    verifier("initialiser cree le squelette", r.returncode == 0, r.stderr)
    for f in ["plan.md", "strategie.json", "AUTONOMOUS_PROGRESS.md", ".gitignore", "scripts/verifier.py",
              "scripts/perplexity.sh", "scripts/assembler_livre.py", "scripts/decisions.py",
              "scripts/controler_liens.py", "scripts/editer_livre.py", "scripts/editer_livre.mjs", "chapitres",
              "annexes", "gabarits/offre", "connaissances/decisions.csv", "connaissances/chiffres.csv",
              "connaissances/horaire.csv", "connaissances/arbre.csv"]:
        verifier(f"present : {f}", (projet / f).exists())
    plan = (projet / "plan.md").read_text(encoding="utf-8")
    verifier("plan sans variable restante", "{{" not in plan)
    journal = (projet / "AUTONOMOUS_PROGRESS.md").read_text(encoding="utf-8")
    etapes_plan = re.findall(r"^(\d+)\. \*\*", plan, re.M)
    etapes_journal = re.findall(r"^\| (\d+) \|", journal, re.M)
    verifier("journal : une ligne par etape du plan", len(etapes_plan) == 22 and etapes_journal == etapes_plan,
             f"{etapes_plan} / {etapes_journal}")
    verifier("journal sans variable restante", "{{" not in journal)
    verifier("journal : produits des etapes nommes", "connaissances/github.csv" in journal)
    verifier("arbre : colonnes couvert et ajoute_a des l'initialisation",
             (projet / "connaissances" / "arbre.csv").read_text(encoding="utf-8").strip().endswith("couvert,ajoute_a"))
    verifier("plan nomme le business et le gerant", "Essai Co" in plan and "Awa" in plan)
    verifier("plan sans tiret interdit", "\u2014" not in plan and "\u2013" not in plan)
    config = json.loads((projet / "strategie.json").read_text(encoding="utf-8"))
    verifier("livre nomme d'apres le business", config["livre"] == "livre/strategie-essai-co.md")
    r = lancer(init, tmp)
    verifier("initialiser refuse d'ecraser", r.returncode != 0 and "existe deja" in r.stdout + r.stderr)
    r = lancer(init[:-2] + ["--gerant", "A\u2014B"], tmp)
    verifier("initialiser refuse un tiret cadratin", r.returncode != 0)

    v = [sys.executable, "scripts/verifier.py"]
    # 2. verificateur
    r = lancer(v, projet)
    verifier("projet vide : controle vert", r.returncode == 0, r.stdout)
    (projet / "chapitres" / "00-inventaire.md").write_text(chapitre("0", "Inventaire", 100, 3), encoding="utf-8")
    r = lancer(v, projet)
    verifier("chapitre sous le plancher : echec", r.returncode == 1 and "mots" in r.stdout and "sources" in r.stdout)
    (projet / "chapitres" / "00-inventaire.md").write_text(chapitre("0", "Inventaire", 5200, 26), encoding="utf-8")
    r = lancer(v, projet)
    verifier("recherches manquantes : echec", r.returncode == 1 and "recherches brutes" in r.stdout)
    verifier("registres vides a l'etape 0 : echec", "decisions.csv : 0 lignes < 5" in r.stdout
             and "horaire.csv : 0 lignes < 1" in r.stdout, r.stdout)
    (projet / "recherche" / "00").mkdir(parents=True)
    for i in range(4):
        (projet / "recherche" / "00" / f"r{i}.json").write_text('{"question": "q"}', encoding="utf-8")
    remplir_registres(projet)
    r = lancer(v, projet)
    verifier("decision non citee dans son chapitre : echec", r.returncode == 1 and "00-Q1 n'est pas cite" in r.stdout,
             r.stdout)
    (projet / "chapitres" / "00-inventaire.md").write_text(chapitre("0", "Inventaire", 5200, 26, CITES_00),
                                                          encoding="utf-8")
    r = lancer(v, projet)
    verifier("chapitre au plancher : controle vert", r.returncode == 0, r.stdout)
    mauvais = DECISIONS_00 + [{"id": "00-Q6", "chapitre": "03", "question": "q", "recommandation": "",
                               "nature": "envie", "echeance": "", "remplace": "", "doublon_de": "00-Q9"},
                              {"id": "Q7", "chapitre": "00", "question": "q", "recommandation": "", "nature": "regle",
                               "echeance": "", "remplace": "", "doublon_de": ""}]
    ecrire_csv(projet / "connaissances" / "decisions.csv", COL_DECISIONS, mauvais)
    r = lancer(v, projet)
    verifier("registre des decisions incoherent : echec", r.returncode == 1 and all(x in r.stdout for x in (
        "00-Q6 rattache au chapitre", "nature 'envie'", "doublon_de 00-Q9 inconnu", "'Q7' hors du format")), r.stdout)
    ecrire_csv(projet / "connaissances" / "decisions.csv", COL_DECISIONS, DECISIONS_00)
    r = lancer([sys.executable, "scripts/decisions.py", "suivant", "00"], projet)
    verifier("decisions : prochain identifiant", r.stdout.strip() == "00-Q6", r.stdout + r.stderr)
    # typographie de tous les fichiers ecrits, hors recherche/
    (projet / "gabarits" / "offre" / "relance.md").write_text("Bonjour \u2014 Awa\n", encoding="utf-8")
    (projet / "recherche" / "00" / "note.md").write_text("source \u2014 recopiee\n", encoding="utf-8")
    r = lancer(v, projet)
    verifier("tiret dans un gabarit : echec", r.returncode == 1 and "gabarits/offre/relance.md: tiret cadratin" in r.stdout,
             r.stdout)
    verifier("tiret dans recherche/ : ignore", "recherche/00/note.md" not in r.stdout)
    (projet / "gabarits" / "offre" / "relance.md").unlink()
    arbre = projet / "connaissances" / "arbre.csv"
    entete_arbre = arbre.read_text(encoding="utf-8")
    arbre.write_text(entete_arbre + "Marque,Promesse \U0001F680,q,e,08,P1,,\n", encoding="utf-8")
    r = lancer(v, projet)
    verifier("emoji dans un registre .csv : echec", r.returncode == 1 and "arbre.csv: emoji" in r.stdout, r.stdout)
    arbre.write_text(entete_arbre, encoding="utf-8")
    cfg = dict(config, cible={"mots": 5100})
    (projet / "strategie.json").write_text(json.dumps(cfg), encoding="utf-8")
    r = lancer(v, projet)
    verifier("au-dessus de la cible : avertissement, pas echec", r.returncode == 0 and "AVERTISSEMENT" in r.stdout
             and "annexes/00-" in r.stdout, r.stdout)
    (projet / "strategie.json").write_text(json.dumps(config), encoding="utf-8")
    texte = (projet / "chapitres" / "00-inventaire.md").read_text(encoding="utf-8")
    (projet / "chapitres" / "00-inventaire.md").write_text(texte + "\nun \u2013 tiret\n", encoding="utf-8")
    r = lancer(v, projet)
    verifier("tiret demi-cadratin : echec", r.returncode == 1 and "demi-cadratin" in r.stdout)
    (projet / "chapitres" / "00-inventaire.md").write_text(texte, encoding="utf-8")
    faux = "pplx-" + "A" * 24  # construit a l'execution : aucun motif dans le fichier source
    (projet / "notes.md").write_text(f"cle {faux}\n", encoding="utf-8")
    r = lancer(v, projet)
    verifier("motif de secret : echec", r.returncode == 1 and "motif de secret" in r.stdout)
    (projet / "notes.md").unlink()
    cfg = dict(config, plancher={"mots": 6000, "sources": 25, "recherches": 4})
    (projet / "strategie.json").write_text(json.dumps(cfg), encoding="utf-8")
    r = lancer(v, projet)
    verifier("plancher lu dans strategie.json", r.returncode == 1 and "< 6000" in r.stdout)
    (projet / "strategie.json").write_text(json.dumps(config), encoding="utf-8")

    # 3. assembleur
    for n in range(1, 19):
        (projet / "chapitres" / f"{n:02d}-chapitre.md").write_text(
            chapitre(str(n), f"Chapitre {n}", 50, 2) + f"\nVoir https://commun.example/page et https://www.commun.example/page/\n",
            encoding="utf-8")
    parties = projet / "livre" / "parties"
    (parties / "synthese.md").write_text(
        "# Synthese de direction\n\n## La these en une page\n\n**Le produit vit de son offre.** Texte.\n\n"
        "**Le goulot est le temps du gerant** : suite. 42 fiches.\n\nTexte. https://commun.example/page\n",
        encoding="utf-8")
    (parties / "decisions.md").write_text("# Annexe A : Decisions a prendre\n\n- D1\n", encoding="utf-8")
    a = [sys.executable, "scripts/assembler_livre.py"]
    r = lancer(a, projet)
    verifier("assembleur : decision du registre absente de l'annexe : refus", r.returncode == 1
             and "absente(s) de l'annexe A" in r.stdout, r.stdout + r.stderr)
    r = lancer([sys.executable, "scripts/decisions.py", "annexe"], projet)
    verifier("decisions : annexe deja ecrite non ecrasee", r.returncode != 0)
    r = lancer([sys.executable, "scripts/decisions.py", "annexe", "--force"], projet)
    annexe_a = (parties / "decisions.md").read_text(encoding="utf-8")
    verifier("decisions : annexe rangee par echeance depuis le registre", r.returncode == 0
             and annexe_a.startswith("# Annexe A : Decisions a prendre") and "## Seance 0" in annexe_a
             and "**00-Q5**" in annexe_a, r.stdout + r.stderr)
    arbre.write_text(entete_arbre + "Marque,Promesse,q,e,08,P1,,\n", encoding="utf-8")
    r = lancer(a, projet)
    verifier("assembleur : rameau sans couvert : refus", r.returncode == 1 and "sans colonne couvert" in r.stdout, r.stdout)
    arbre.write_text(entete_arbre + "Marque,Promesse,q,e,08,P1,oui : section 3.1,05\n", encoding="utf-8")
    (parties / "urgences.md").write_text("# Urgences\n\n- Sauvegarde jamais restauree (chap. 15).\n", encoding="utf-8")
    (projet / "annexes" / "03-releves.md").write_text("# Releves du chapitre 3\n\n## Detail\n\nhttps://annexe.example/x\n",
                                                       encoding="utf-8")
    r = lancer(a, projet)
    livre = projet / config["livre"]
    verifier("assembleur ecrit le livre", r.returncode == 0 and livre.exists(), r.stdout + r.stderr)
    contenu = livre.read_text(encoding="utf-8") if livre.exists() else ""
    verifier("livre : 19 chapitres", all(f"\n## {n}. " in contenu for n in ["0"] + [str(i) for i in range(1, 19)]))
    verifier("livre : decisions presentes", "Decisions a prendre" in contenu)
    verifier("livre : adresse commune dedoublonnee", contenu.count("- https://commun.example/page") + contenu.count("- https://www.commun.example/page") == 1)
    verifier("livre : titre du business", contenu.startswith("# Strategie globale de Essai Co"))
    verifier("livre : urgences avant la synthese", 0 < contenu.find("\n## Urgences\n") < contenu.find("\n## Synthese de direction\n"))
    verifier("livre : annexe de chapitre juste apres lui, titres abaisses de deux niveaux",
             contenu.find("\n## 3. Chapitre 3\n") < contenu.find("\n### Releves du chapitre 3\n") < contenu.find("\n## 4. Chapitre 4\n")
             and "\n#### Detail\n" in contenu and "https://annexe.example/x (chap. 3)" in contenu)
    r = lancer(a + ["--controle"], projet)
    verifier("controle du livre a jour : vert", r.returncode == 0, r.stdout)

    # 3 bis. edition : source du skill dossier, livre complet et edition de direction
    (projet / "chapitres" / "07-chapitre.md").write_text(chapitre("7", "Chapitre 7", 50, 2, (
        "\n## 2. Recherche\n\nlong releve\n\n## 3. Decisions proposees\n\n- D1 choisir\n\n"
        "## 5. Ce que Awa tranche\n\n- 07-Q1 : budget\n\n| a | b | c |\n|---|---|---|\n| 1 | 2 | 3 |\n")),
        encoding="utf-8")
    lancer(a, projet)
    e = [sys.executable, "scripts/editer_livre.py"]
    r = lancer(e, projet)
    source = projet / "livre" / "edition" / "source" / "strategie-essai-co.md"
    s = source.read_text(encoding="utf-8") if source.exists() else ""
    verifier("edition : source ecrite sans sommaire, titres remontes, sans marque", r.returncode == 0
             and s.startswith("---\n") and "brand: none" in s and "## Sommaire" not in s and "\n# 7. Chapitre 7\n" in s
             and "\n## 2. Recherche\n" in s, r.stdout + r.stderr)
    verifier("edition : encadre repris des phrases en gras de la these",
             ":::summary\nLe produit vit de son offre. Le goulot est le temps du gerant.\n:::" in s)
    verifier("edition : tableau de trois colonnes habille", ':::table{widths="' in s)
    r = lancer(e + ["--controle"], projet)
    verifier("edition : source a jour", r.returncode == 0, r.stdout + r.stderr)
    r = lancer(e + ["--direction"], projet)
    sd = (projet / "livre" / "edition" / "source" / "strategie-essai-co-direction.md")
    d = sd.read_text(encoding="utf-8") if sd.exists() else ""
    verifier("edition de direction : decisions gardees, recherche et bibliographie retirees", r.returncode == 0
             and "\n## 3. Decisions proposees\n" in d and "\n## 5. Ce que Awa tranche\n" in d
             and "long releve" not in d and "Annexe B" not in d and "\n# Urgences\n" in d
             and "file: strategie-essai-co-direction" in d, r.stdout + r.stderr)
    verifier("edition de direction : derniere etape entiere, les autres reduites",
             "\n# 18. Chapitre 18\n\n## Constat\n" in d and "\n# 17. Chapitre 17\n\n## Constat\n" not in d)
    cfg = dict(json.loads((projet / "strategie.json").read_text(encoding="utf-8")),
               chiffres_cles=[["42", "fiches", "en base"]], marque_edition="essai")
    (projet / "strategie.json").write_text(json.dumps(cfg), encoding="utf-8")
    r = lancer(e, projet)
    s = source.read_text(encoding="utf-8")
    verifier("edition : chiffres cles et marque lus dans strategie.json", r.returncode == 0
             and ":::kpis\n42 | fiches | en base\n:::" in s and "brand: essai" in s, r.stdout + r.stderr)
    cfg["chiffres_cles"] = [["99 999", "inventes", ""]]
    (projet / "strategie.json").write_text(json.dumps(cfg), encoding="utf-8")
    r = lancer(e, projet)
    verifier("edition : chiffre cle absent de la synthese : refus", r.returncode != 0 and "99 999" in r.stderr)
    (projet / "strategie.json").write_text(json.dumps(config), encoding="utf-8")
    if shutil.which("node"):
        r = lancer(["node", "--check", "scripts/editer_livre.mjs"], projet)
        verifier("edition : editer_livre.mjs se lit", r.returncode == 0, r.stderr)
    lancer(a, projet)
    livre.write_text(contenu + "\nretouche\n", encoding="utf-8")
    r = lancer(a + ["--controle"], projet)
    verifier("controle d'un livre retouche : echec", r.returncode == 1 and "pas a jour" in r.stdout)
    (projet / "chapitres" / "18-chapitre.md").unlink()
    r = lancer(a, projet)
    verifier("chapitre manquant : echec", r.returncode != 0)

    # 4. script de recherche, sans reseau
    p = ["bash", "scripts/perplexity.sh"]
    r = lancer(p, projet)
    verifier("perplexity sans argument : usage", r.returncode == 2)
    r = lancer(p + ["03", "Mauvais Slug", "q"], projet)
    verifier("perplexity refuse un slug invalide", r.returncode == 2 and "slug" in r.stderr)
    r = lancer(p + ["03", "essai", "q"], projet, {"PERPLEXITY_CLE_ENV": str(projet / "absent.env")})
    verifier("perplexity sans fichier de cle : refus", r.returncode == 2 and "illisible" in r.stderr)
    cle = pathlib.Path(tmp) / "cle-factice.env"
    cle.write_text("PERPLEXITY_API_KEY=factice\n", encoding="utf-8")
    env = {"PERPLEXITY_CLE_ENV": str(cle)}
    (projet / "recherche").mkdir(exist_ok=True)
    with open(projet / "recherche" / ".verrou", "w") as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        r = lancer(p + ["03", "essai", "q"], projet, env)
        verifier("perplexity refuse un appel en parallele", r.returncode == 3 and "en serie" in r.stderr)
    r = lancer(p + ["03", "essai", "q"], projet, {**env, "PERPLEXITY_MAX_APPELS": "0"})
    verifier("perplexity respecte le plafond (ancien nom)", r.returncode == 4 and "plafond" in r.stderr)
    r = lancer(p + ["03", "essai", "q"], projet, {**env, "PERPLEXITY_MAX_SESSION": "0"})
    verifier("perplexity respecte le plafond de session", r.returncode == 4 and "de session" in r.stderr)
    r = lancer(p + ["03", "essai", "q"], projet, {**env, "PERPLEXITY_MAX_JOUR": "0"})
    verifier("perplexity respecte le plafond du jour", r.returncode == 4 and "du jour" in r.stderr)
    verifier("aucune recherche ecrite sans appel", not (projet / "recherche" / "03" / "essai.json").exists())
    # faux curl : un appel complet sans reseau, compte par session et par jour
    bin_faux = pathlib.Path(tmp) / "bin"
    bin_faux.mkdir()
    (bin_faux / "curl").write_text("#!/bin/sh\ncat >/dev/null\ncat <<'J'\n" + json.dumps({
        "output": [{"type": "message", "content": [{"text": "Reponse. https://source.example/a"}]}],
        "usage": {"cost": {"total_cost": 0.3}}}) + "\nJ\n", encoding="utf-8")
    (bin_faux / "curl").chmod(0o755)
    envc = {**env, "PATH": f"{bin_faux}:{os.environ['PATH']}", "PERPLEXITY_MAX_SESSION": "1"}
    r = lancer(p + ["03", "essai", "q"], projet, {**envc, "ARPENTEUR_SESSION": "s1"})
    verifier("perplexity : appel ecrit et journalise", r.returncode == 0
             and (projet / "recherche" / "03" / "essai.json").exists()
             and (projet / "recherche" / "journal.tsv").exists(), r.stdout + r.stderr)
    r = lancer(p + ["03", "essai-2", "q"], projet, {**envc, "ARPENTEUR_SESSION": "s1"})
    verifier("perplexity : seconde demande de la meme session refusee", r.returncode == 4 and "de session" in r.stderr)
    r = lancer(p + ["03", "essai-3", "q"], projet, {**envc, "ARPENTEUR_SESSION": "s2"})
    verifier("perplexity : une autre session le meme jour passe", r.returncode == 0, r.stderr)
    shutil.rmtree(projet / "recherche" / "03")
    source = (SCRIPTS / "perplexity.sh").read_text(encoding="utf-8")
    verifier("la cle ne passe pas en argument de curl", '-H "Authorization: Bearer $PERPLEXITY_API_KEY"' not in source)

    # 5. inventaire GitHub (faux gh, sans reseau) et exigences de fichiers
    faux_gh = pathlib.Path(tmp) / "gh"
    faux_gh.write_text("#!/bin/sh\ncat <<'J'\n" + json.dumps([
        {"fullName": "a/mail", "url": "https://github.com/a/mail", "stargazersCount": 900,
         "license": {"key": "mit"}, "pushedAt": "2026-11-30T00:00:00Z",
         "description": "inbox \u2014 partagee \U0001F680 https://s3.example/x?X-Amz-Credential=" + "AKIA" + "Q" * 16
                        + "%2F&X-Amz-Signature=abc123 cle " + "AKIA" + "Z" * 16},
        {"fullName": "b/crm", "url": "https://github.com/b/crm", "stargazersCount": 400,
         "license": {"key": "agpl-3.0"}, "pushedAt": "2026-10-01T00:00:00Z", "description": "crm"},
        {"fullName": "c/petit", "url": "https://github.com/c/petit", "stargazersCount": 3,
         "license": None, "pushedAt": "2026-10-01T00:00:00Z", "description": "trop petit"}]) + "\nJ\n",
        encoding="utf-8")
    faux_gh.chmod(0o755)
    g = [sys.executable, "scripts/github_inventaire.py", "01", "inbox", "--gh", str(faux_gh)]
    r = lancer(g, projet)
    gcsv = projet / "connaissances" / "github.csv"
    lignes = gcsv.read_text(encoding="utf-8").splitlines() if gcsv.exists() else []
    verifier("github : depots ajoutes sous le seuil d'etoiles exclus", r.returncode == 0 and len(lignes) == 3,
             r.stdout + r.stderr)
    verifier("github : licence copyleft marquee non permissive", any(l.startswith("b/crm") and ",non," in l for l in lignes))
    verifier("github : tiret cadratin des descriptions remplace", "\u2014" not in gcsv.read_text(encoding="utf-8"))
    brut_gh = (projet / "recherche" / "01" / "github" / "inbox.json").read_text(encoding="utf-8")
    verifier("github : signatures et cles masquees dans le brut et le csv", "AKIA" not in brut_gh
             and "abc123" not in brut_gh and "AKIA" not in gcsv.read_text(encoding="utf-8")
             and "masquee" in r.stdout, r.stdout)
    verifier("github : emoji des descriptions retire", "\U0001F680" not in gcsv.read_text(encoding="utf-8"))
    r = lancer(g, projet)
    verifier("github : pas de doublon au second passage",
             len(gcsv.read_text(encoding="utf-8").splitlines()) == 3)
    verifier("github : reponse brute hors du compte des recherches",
             (projet / "recherche" / "01" / "github" / "inbox.json").exists()
             and not list((projet / "recherche" / "01").glob("*.json")))
    cfg = dict(config, exigences=[{"chapitre": "01", "chemin": "connaissances/github.csv", "lignes_jugees": 2},
                                  {"chapitre": "05", "chemin": "gabarits/offre", "fichiers": 6}])
    (projet / "strategie.json").write_text(json.dumps(cfg), encoding="utf-8")
    for n in range(1, 19):
        (projet / "chapitres" / f"{n:02d}-chapitre.md").unlink(missing_ok=True)
    (projet / "chapitres" / "01-bibliotheque.md").write_text(chapitre("1", "Bibliotheque", 10, 1), encoding="utf-8")
    hors = dict(cfg, hors_plancher=["00", "01"])
    (projet / "strategie.json").write_text(json.dumps(hors), encoding="utf-8")
    r = lancer(v, projet)
    verifier("exigence : depots non juges refuses", r.returncode == 1 and "lignes jugees" in r.stdout, r.stdout)
    verifier("exigence d'un chapitre absent non controlee", "gabarits/offre" not in r.stdout)
    texte_csv = gcsv.read_text(encoding="utf-8").replace(",,\n", ",adapter,boite partagee\n")
    gcsv.write_text(texte_csv, encoding="utf-8")
    r = lancer(v, projet)
    verifier("exigence : depots juges acceptes", r.returncode == 0, r.stdout)
    col = dict(hors, exigences=hors["exigences"] + [{"chapitre": "01", "chemin": "connaissances/github.csv",
                                                     "colonnes": ["depot", "inexistante"]}])
    (projet / "strategie.json").write_text(json.dumps(col), encoding="utf-8")
    r = lancer(v, projet)
    verifier("exigence : colonne absente de l'en-tete : echec", r.returncode == 1 and "inexistante" in r.stdout, r.stdout)
    r = lancer([sys.executable, "scripts/github_inventaire.py", "--bilan"], projet)
    verifier("github : bilan compte les verdicts", r.returncode == 0 and "2 juges" in r.stdout, r.stdout)
    prof = dict(hors, plancher_chapitres={"02": {"mots": 9000}})
    (projet / "strategie.json").write_text(json.dumps(prof), encoding="utf-8")
    (projet / "chapitres" / "02-marche.md").write_text(chapitre("2", "Marche", 5200, 26), encoding="utf-8")
    (projet / "recherche" / "02").mkdir(parents=True, exist_ok=True)
    for i in range(4):
        (projet / "recherche" / "02" / f"r{i}.json").write_text("{}", encoding="utf-8")
    r = lancer(v, projet)
    verifier("plancher propre a un chapitre", r.returncode == 1 and "02-marche.md" in r.stdout and "< 9000" in r.stdout,
             r.stdout)

    # 6. profil profond
    profond = pathlib.Path(tmp) / "profond"
    r = lancer(init[:2] + [str(profond)] + init[3:] + ["--profil", "profond", "--dossiers-locaux", "~/x ~/y"], tmp)
    cp = json.loads((profond / "strategie.json").read_text(encoding="utf-8")) if r.returncode == 0 else {}
    verifier("profil profond : planchers releves", cp.get("plancher", {}).get("mots") == 10000
             and cp.get("plancher_chapitres", {}).get("17", {}).get("mots") == 15000, r.stderr)
    verifier("profil profond : cible de longueur", cp.get("cible", {}).get("mots") == 18000
             and cp.get("cible_chapitres", {}).get("18") == 20000)
    verifier("marque d'edition aucune par defaut", cp.get("marque_edition") == "none")
    pp = (profond / "plan.md").read_text(encoding="utf-8") if r.returncode == 0 else ""
    verifier("profil profond : plan dit le plancher et les dossiers locaux", "10000 mots" in pp and "~/x ~/y" in pp)
    verifier("dix-neuf chapitres annonces", cp.get("chapitres") == 19 and "18. **Feuille de route" in pp)
    verifier("plan : arbre, marketing, usine a contenus, exploitation, retour", all(x in pp for x in (
        "L'arbre du cycle de vie", "Strategie marketing", "Usine a contenus", "Exploitation, maintenance",
        "Retour d'experience pour arpenteur")))
    verifier("exigence de l'arbre", any(x["chemin"] == "connaissances/arbre.csv" and x["lignes"] == 150
                                         and "ajoute_a" in x.get("colonnes", []) for x in cp.get("exigences", [])))
    verifier("exigence des registres a l'etape 0", {x["chemin"] for x in cp.get("exigences", []) if x["chapitre"] == "00"}
             == {"connaissances/decisions.csv", "connaissances/chiffres.csv", "connaissances/horaire.csv"})
    for opt, nom_opt in (("--etape-3", "Ancien nom"), ("--etape-offre", "Nouveau nom")):
        e3 = pathlib.Path(tmp) / f"etape{nom_opt[0]}"
        r = lancer(init[:2] + [str(e3)] + init[3:] + [opt, nom_opt, "--etape-partenaires", "Ecoles partenaires"], tmp)
        pe = (e3 / "plan.md").read_text(encoding="utf-8") if r.returncode == 0 else ""
        verifier(f"titre de l'etape 5 par {opt}", f"5. **{nom_opt}**" in pe and "6. **Ecoles partenaires**" in pe, r.stderr)
    d = pathlib.Path(tmp) / "directives"
    r = lancer(init[:2] + [str(d)] + init[3:] + ["--directives", "tous les reseaux, contenus tires des livres"], tmp)
    verifier("directives du proprietaire dans le plan", r.returncode == 0
             and "contenus tires des livres" in (d / "plan.md").read_text(encoding="utf-8"), r.stderr)

    # 7. decouverte a partir du seul nom, dans un home factice
    fh = pathlib.Path(tmp) / "home"
    (fh / "acme-moissonneur" / ".git").mkdir(parents=True)
    (fh / "outils" / "sites" / "acme").mkdir(parents=True)
    (fh / "autre").mkdir()
    (fh / ".config" / "systemd" / "user").mkdir(parents=True)
    (fh / ".config" / "systemd" / "user" / "acme-nuit.timer").write_text("[Timer]\nOnCalendar=*-*-* 01:50:00\n")
    (fh / ".ssh").mkdir()
    (fh / ".ssh" / "config").write_text("Host ACME-PROD\n  HostName 192.0.2.1\nHost AUTRE\n")
    r = lancer([sys.executable, str(SCRIPTS / "decouvrir.py"), "Acme", "--json"], tmp, {"HOME": str(fh)})
    dj = json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {}
    verifier("decouverte : dossiers jusqu'a la profondeur 3",
             sorted(x["chemin"] for x in dj.get("dossiers", [])) == ["~/acme-moissonneur", "~/outils/sites/acme"], r.stdout + r.stderr)
    verifier("decouverte : minuterie et horaire", dj.get("minuteries") == [{"minuterie": "acme-nuit.timer", "quand": ["*-*-* 01:50:00"]}])
    verifier("decouverte : alias SSH", dj.get("alias_ssh") == ["ACME-PROD"])

# 8. controle des liens contre un serveur local (aucun acces a Internet)
class Pages(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        code = {"/ok": 200, "/robots": 403, "/agent": 200 if "Mozilla" in self.headers.get("User-Agent", "") else 400}
        self.send_response(code.get(self.path, 404))
        self.end_headers()
        self.wfile.write(b"page")

    def log_message(self, *a):
        pass


serveur = http.server.HTTPServer(("127.0.0.1", 0), Pages)
threading.Thread(target=serveur.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{serveur.server_port}"
with tempfile.TemporaryDirectory() as tmp:
    md = pathlib.Path(tmp) / "chap.md"
    md.write_text(f"Voir {base}/ok, puis ({base}/robots) et {base}/agent.\n", encoding="utf-8")
    cl = [sys.executable, str(SCRIPTS / "controler_liens.py"), str(md), "--pause", "0", "--delai", "5"]
    r = lancer(cl, tmp)
    verifier("liens : vert sans absente, refus des robots notes, agent de navigateur envoye", r.returncode == 0
             and "refusee\t403" in r.stdout and "/agent" not in r.stdout and "aucune absente" in r.stdout,
             r.stdout + r.stderr)
    md.write_text(f"{base}/ok et {base}/disparue.\n", encoding="utf-8")
    r = lancer(cl + ["--tsv", str(pathlib.Path(tmp) / "liens.tsv")], tmp)
    verifier("liens : une 404 fait echouer et se nomme", r.returncode == 1 and "absente\t404" in r.stdout
             and "1 absente(s)" in r.stdout and (pathlib.Path(tmp) / "liens.tsv").exists(), r.stdout + r.stderr)
serveur.shutdown()

print()
print(f"{len(echecs)} echec(s)")
sys.exit(1 if echecs else 0)
