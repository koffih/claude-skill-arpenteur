#!/usr/bin/env python3
"""Test hors ligne des scripts du skill arpenteur : aucun reseau, aucune cle reelle.

Usage : python3 tests/test_hors_ligne.py   (sortie non nulle au premier echec)
"""
import fcntl
import json
import os
import pathlib
import subprocess
import sys
import tempfile

SKILL = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = SKILL / "scripts"
echecs = []


def verifier(nom, condition, detail=""):
    print(("ok   " if condition else "ECHEC"), nom, detail if not condition else "")
    if not condition:
        echecs.append(nom)


def lancer(cmd, cwd, env=None):
    return subprocess.run(cmd, cwd=cwd, env={**os.environ, **(env or {})}, capture_output=True, text=True)


def chapitre(num, titre, mots, urls):
    corps = " ".join(["mot"] * mots)
    liens = "\n".join(f"- https://exemple-{num}-{i}.org/page" for i in range(urls))
    return f"# {num}. {titre}\n\n## Constat\n\n{corps}\n\n## Sources\n\n{liens}\n"


with tempfile.TemporaryDirectory() as tmp:
    projet = pathlib.Path(tmp) / "essai-strategie"
    init = [sys.executable, str(SCRIPTS / "initialiser.py"), str(projet), "--nom", "Essai Co", "--site",
            "essai.example", "--serveur", "ESSAI", "--explication", "service d'essai", "--sans-decouverte", "--gerant", "Awa"]

    # 1. initialisation
    r = lancer(init, tmp)
    verifier("initialiser cree le squelette", r.returncode == 0, r.stderr)
    for f in ["plan.md", "strategie.json", "AUTONOMOUS_PROGRESS.md", ".gitignore", "scripts/verifier.py",
              "scripts/perplexity.sh", "scripts/assembler_livre.py", "chapitres", "gabarits/offre"]:
        verifier(f"present : {f}", (projet / f).exists())
    plan = (projet / "plan.md").read_text(encoding="utf-8")
    verifier("plan sans variable restante", "{{" not in plan)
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
    (projet / "recherche" / "00").mkdir(parents=True)
    for i in range(4):
        (projet / "recherche" / "00" / f"r{i}.json").write_text('{"question": "q"}', encoding="utf-8")
    r = lancer(v, projet)
    verifier("chapitre au plancher : controle vert", r.returncode == 0, r.stdout)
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
    (parties / "synthese.md").write_text("# Synthese de direction\n\nTexte. https://commun.example/page\n", encoding="utf-8")
    (parties / "decisions.md").write_text("# Annexe A : Decisions a prendre\n\n- D1\n", encoding="utf-8")
    a = [sys.executable, "scripts/assembler_livre.py"]
    r = lancer(a, projet)
    livre = projet / config["livre"]
    verifier("assembleur ecrit le livre", r.returncode == 0 and livre.exists(), r.stdout + r.stderr)
    contenu = livre.read_text(encoding="utf-8") if livre.exists() else ""
    verifier("livre : 19 chapitres", all(f"\n## {n}. " in contenu for n in ["0"] + [str(i) for i in range(1, 19)]))
    verifier("livre : decisions presentes", "Decisions a prendre" in contenu)
    verifier("livre : adresse commune dedoublonnee", contenu.count("- https://commun.example/page") + contenu.count("- https://www.commun.example/page") == 1)
    verifier("livre : titre du business", contenu.startswith("# Strategie globale de Essai Co"))
    r = lancer(a + ["--controle"], projet)
    verifier("controle du livre a jour : vert", r.returncode == 0, r.stdout)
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
    verifier("perplexity respecte le plafond", r.returncode == 4 and "plafond" in r.stderr)
    verifier("aucune recherche ecrite sans appel", not (projet / "recherche" / "03" / "essai.json").exists())
    source = (SCRIPTS / "perplexity.sh").read_text(encoding="utf-8")
    verifier("la cle ne passe pas en argument de curl", '-H "Authorization: Bearer $PERPLEXITY_API_KEY"' not in source)

    # 5. inventaire GitHub (faux gh, sans reseau) et exigences de fichiers
    faux_gh = pathlib.Path(tmp) / "gh"
    faux_gh.write_text("#!/bin/sh\ncat <<'J'\n" + json.dumps([
        {"fullName": "a/mail", "url": "https://github.com/a/mail", "stargazersCount": 900,
         "license": {"key": "mit"}, "pushedAt": "2026-11-30T00:00:00Z", "description": "inbox \u2014 partagee"},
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
    pp = (profond / "plan.md").read_text(encoding="utf-8") if r.returncode == 0 else ""
    verifier("profil profond : plan dit le plancher et les dossiers locaux", "10000 mots" in pp and "~/x ~/y" in pp)
    verifier("dix-neuf chapitres annonces", cp.get("chapitres") == 19 and "18. **Feuille de route" in pp)
    verifier("plan : arbre, marketing, usine a contenus, exploitation, retour", all(x in pp for x in (
        "L'arbre du cycle de vie", "Strategie marketing", "Usine a contenus", "Exploitation, maintenance",
        "Retour d'experience pour arpenteur")))
    verifier("exigence de l'arbre", {"chapitre": "01", "chemin": "connaissances/arbre.csv", "lignes": 150} in cp.get("exigences", []))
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

print()
print(f"{len(echecs)} echec(s)")
sys.exit(1 if echecs else 0)
