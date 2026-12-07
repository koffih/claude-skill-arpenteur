#!/usr/bin/env python3
"""Decouvre, a partir du seul nom d'un produit, ce qui le fait deja vivre sur cette machine (skill arpenteur).

Usage : python3 decouvrir.py <nom> [--sortie fichier.md] [--json]

Lit sans rien ecrire ailleurs que --sortie : dossiers du home (profondeur 2) dont le nom contient le nom du
produit, minuteries systemd de l'utilisateur et lignes de crontab qui le nomment, skills qui le citent,
notes du coffre (par /opt/brain/bin/brain-grep.sh s'il existe), alias SSH de ~/.ssh/config, memoire de Claude.
N'ecrit que des chemins, des noms et des horaires : jamais le contenu d'un fichier ni une ligne de commande
complete (une ligne de crontab peut porter un secret).
"""
import json
import os
import pathlib
import re
import subprocess
import sys

H = pathlib.Path.home()


def variantes(nom):
    base = nom.lower()
    sans = re.sub(r"[^a-z0-9]", "", base)
    return sorted({base, sans, base.replace(" ", "-"), base.replace(" ", "_")} - {""})


def contient(texte, vs):
    t = texte.lower()
    return any(v in t for v in vs)


def lancer(cmd, delai=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=delai).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


IGNORES = {"node_modules", "venv", ".venv", "__pycache__", "site-packages", "dist", "build", ".next", "snap"}


def dossiers(vs, profondeur=3):
    """Dossiers du home jusqu'a la profondeur 3 dont le nom contient le produit (~/vigie/sites/<nom>,
    ~/moteur-acquisition/projets/<nom>...), sans descendre dans un dossier deja retenu."""
    vus = []

    def parcourir(d, n):
        try:
            enfants = [e for e in d.iterdir() if e.is_dir() and not e.is_symlink()
                       and not e.name.startswith(".") and e.name not in IGNORES]
        except (PermissionError, OSError):
            return
        for e in enfants:
            if contient(e.name, vs):
                vus.append({"chemin": str(e).replace(str(H), "~"), "git": (e / ".git").exists()})
            elif n < profondeur:
                parcourir(e, n + 1)

    parcourir(H, 1)
    return sorted(vus, key=lambda x: x["chemin"])


def minuteries(vs):
    out = []
    unites = H / ".config/systemd/user"
    if unites.is_dir():
        for f in sorted(unites.glob("*.timer")):
            serv = f.with_suffix(".service")
            texte = f.name + (serv.read_text(errors="ignore") if serv.exists() else "")
            if contient(texte, vs):
                quand = re.findall(r"^OnCalendar=(.*)$", f.read_text(errors="ignore"), re.M)
                out.append({"minuterie": f.name, "quand": quand})
    return out


def crontab(vs):
    out = []
    for l in lancer(["crontab", "-l"]).splitlines():
        if l.strip() and not l.lstrip().startswith("#") and contient(l, vs):
            champs = l.split()
            prog = next((c for c in champs[5:] if "/" in c), champs[5] if len(champs) > 5 else "")
            out.append({"quand": " ".join(champs[:5]), "programme": prog.replace(str(H), "~")})
    return out


def skills(vs):
    out = []
    for racine in (H / ".claude/skills", pathlib.Path("/opt/brain/Skills")):
        if racine.is_dir():
            for f in racine.glob("**/SKILL.md"):
                try:
                    if contient(f.read_text(errors="ignore"), vs):
                        out.append(str(f.parent).replace(str(H), "~"))
                except OSError:
                    continue
    return sorted(set(out))


def coffre(vs):
    g = pathlib.Path("/opt/brain/bin/brain-grep.sh")
    if not g.exists():
        return []
    fichiers = set()
    for v in vs[:2]:
        for l in lancer([str(g), v], 120).splitlines():
            m = re.match(r"^([^:]+\.md):\d+:", l)
            if m:
                fichiers.add(m.group(1))
    return sorted(fichiers)[:300]


def ssh(vs):
    f = H / ".ssh/config"
    if not f.exists():
        return []
    return [m for m in re.findall(r"^Host\s+(.+)$", f.read_text(errors="ignore"), re.M) if contient(m, vs)]


def memoire(vs):
    out = []
    for f in (H / ".claude/projects").glob("*/memory/*.md"):
        if f.name != "MEMORY.md" and contient(f.name + f.read_text(errors="ignore")[:400], vs):
            out.append(f.name)
    return sorted(set(out))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    nom = sys.argv[1]
    vs = variantes(nom)
    r = {"nom": nom, "variantes": vs, "dossiers": dossiers(vs), "minuteries": minuteries(vs),
         "crontab": crontab(vs), "skills": skills(vs), "alias_ssh": ssh(vs), "memoire": memoire(vs),
         "coffre": coffre(vs)}
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    L = [f"# Decouverte automatique : {nom}", "",
         "Ecrit par scripts/decouvrir.py a l'initialisation, a partir du seul nom. A verifier a l'etape 0 : un nom",
         "trouve n'est pas une preuve d'usage, et un harnais qui ne nomme pas le produit peut manquer.", ""]
    L += ["## Dossiers de cette machine", ""] + [f"- {d['chemin']}{' (git)' if d['git'] else ''}" for d in r["dossiers"]] + [""]
    L += ["## Minuteries systemd de l'utilisateur", ""] + [f"- {m['minuterie']} : {', '.join(m['quand']) or 'sans OnCalendar'}" for m in r["minuteries"]] + [""]
    L += ["## Crontab", ""] + [f"- `{c['quand']}` {c['programme']}" for c in r["crontab"]] + [""]
    L += ["## Alias SSH", ""] + [f"- {a}" for a in r["alias_ssh"]] + [""]
    L += ["## Skills qui citent le produit", ""] + [f"- {s}" for s in r["skills"]] + [""]
    L += ["## Memoire de Claude", ""] + [f"- {m}" for m in r["memoire"]] + [""]
    L += ["## Notes du coffre", ""] + [f"- {n}" for n in r["coffre"]] + [""]
    texte = "\n".join(L).replace("\u2014", ",").replace("\u2013", ",")
    if "--sortie" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--sortie") + 1]).write_text(texte, encoding="utf-8")
        print(f"decouverte : {len(r['dossiers'])} dossiers, {len(r['minuteries'])} minuteries, {len(r['crontab'])} lignes de crontab, "
              f"{len(r['skills'])} skills, {len(r['alias_ssh'])} alias, {len(r['coffre'])} notes")
    else:
        print(texte)


if __name__ == "__main__":
    main()
