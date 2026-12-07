#!/usr/bin/env python3
"""Registre unique des decisions laissees au gerant (skill arpenteur).

Chaque question de la section « Ce que <gerant> tranche » d'un chapitre recoit un identifiant stable NN-Qk
(numero du chapitre, rang dans le chapitre) et une ligne dans connaissances/decisions.csv. Une question qui reprend
une question d'un chapitre precedent ne cree pas de ligne : le chapitre cite l'identifiant existant. Un doublon
trouve apres coup garde sa ligne et nomme l'original dans doublon_de.

Colonnes : id, chapitre, question, recommandation, nature, echeance, remplace, doublon_de
  nature   : regle, production, depense, droit ou geste exterieur
  echeance : la seance de decision ou la date (« seance 0 », « avant lancement »...) ; l'annexe range par echeance

Usage :
  python3 scripts/decisions.py suivant <NN>        prochain identifiant libre du chapitre NN
  python3 scripts/decisions.py bilan               comptes par chapitre, par nature, doublons
  python3 scripts/decisions.py annexe [--force]    ecrit livre/parties/decisions.md depuis le registre

La coherence du registre (format, chapitre, nature, renvois, identifiant cite dans son chapitre) est controlee
par scripts/verifier.py ; l'assembleur refuse un livre dont l'annexe oublie une decision du registre.
"""
import csv
import json
import pathlib
import re
import sys
from collections import OrderedDict

R = pathlib.Path(__file__).resolve().parent.parent
CSV = R / "connaissances" / "decisions.csv"
ANNEXE = R / "livre" / "parties" / "decisions.md"
COLONNES = ["id", "chapitre", "question", "recommandation", "nature", "echeance", "remplace", "doublon_de"]
ID = re.compile(r"^(\d\d)-Q(\d+)$")


def lire():
    if not CSV.exists():
        return []
    with open(CSV, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def gerant():
    try:
        return json.loads((R / "strategie.json").read_text(encoding="utf-8")).get("gerant", "le gerant")
    except (OSError, json.JSONDecodeError):
        return "le gerant"


def suivant(num):
    if not re.fullmatch(r"\d\d", num):
        sys.exit("donner le numero de chapitre sur deux chiffres")
    rangs = [int(m.group(2)) for l in lire() if (m := ID.match((l.get("id") or "").strip())) and m.group(1) == num]
    print(f"{num}-Q{max(rangs, default=0) + 1}")
    return 0


def bilan():
    lignes = lire()
    par_chap, par_nature = OrderedDict(), OrderedDict()
    for l in lignes:
        par_chap[l["chapitre"]] = par_chap.get(l["chapitre"], 0) + 1
        par_nature[l["nature"]] = par_nature.get(l["nature"], 0) + 1
    doublons = sum(1 for l in lignes if (l.get("doublon_de") or "").strip())
    print(f"{len(lignes)} decisions, {doublons} doublons, {len(lignes) - doublons} a trancher")
    print("par chapitre :", dict(par_chap))
    print("par nature   :", dict(par_nature))
    return 0


def annexe(force):
    if ANNEXE.exists() and not force:
        sys.exit(f"{ANNEXE.relative_to(R)} existe deja : --force pour le recrire depuis le registre")
    lignes = [l for l in lire() if not (l.get("doublon_de") or "").strip()]
    if not lignes:
        sys.exit("registre vide : rien a ecrire")
    doublons = {}
    for l in lire():
        d = (l.get("doublon_de") or "").strip()
        if d:
            doublons.setdefault(d, []).append(l["id"])
    groupes = OrderedDict()
    for l in lignes:
        groupes.setdefault((l.get("echeance") or "").strip() or "sans echeance", []).append(l)
    g = gerant()
    sortie = ["# Annexe A : Decisions a prendre", "",
              f"Toutes les decisions que les chapitres laissent a {g}, tirees du registre "
              f"`connaissances/decisions.csv` : {len(lignes)} decisions, rangees par echeance. Chaque identifiant "
              "NN-Qk renvoie a la section « Ce que " + g + " tranche » du chapitre NN, ou la question est motivee.",
              ""]
    for echeance, ls in groupes.items():
        sortie += [f"## {echeance[:1].upper() + echeance[1:]}", ""]
        for l in ls:
            texte = f"- **{l['id']}** ({l['nature']}, chapitre {l['chapitre']}) : {l['question'].strip()}"
            if (l.get("recommandation") or "").strip():
                texte += f" Recommandation : {l['recommandation'].strip()}"
            if (l.get("remplace") or "").strip():
                texte += f" Remplace {l['remplace'].strip()}."
            if l["id"] in doublons:
                texte += f" Reprend aussi {', '.join(doublons[l['id']])}."
            sortie.append(texte)
        sortie.append("")
    ANNEXE.parent.mkdir(parents=True, exist_ok=True)
    ANNEXE.write_text("\n".join(sortie).rstrip() + "\n", encoding="utf-8")
    print(f"{ANNEXE.relative_to(R)} : {len(lignes)} decisions, {len(groupes)} echeances")
    return 0


def main(argv):
    if not argv or argv[0] not in ("suivant", "bilan", "annexe"):
        print(__doc__)
        return 2
    if argv[0] == "suivant":
        if len(argv) != 2:
            sys.exit("usage : decisions.py suivant <NN>")
        return suivant(argv[1])
    if argv[0] == "bilan":
        return bilan()
    return annexe("--force" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
