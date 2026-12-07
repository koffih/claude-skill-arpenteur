#!/usr/bin/env python3
"""Controle HTTP des URL citees dans un chapitre, une requete a la fois (skill arpenteur).

Usage :
  python3 scripts/controler_liens.py chapitres/NN-<slug>.md [autres fichiers .md] [--delai 20] [--pause 1]
                                     [--tsv fichier.tsv]

Pour chaque URL distincte (meme extraction que scripts/verifier.py, ponctuation finale retiree) : une requete GET
avec un agent de navigateur (les pages de Meta et de WhatsApp rendent 400 a un client sans agent), redirections
suivies, en serie avec une pause entre deux requetes. Chaque URL est rangee :
  ok        2xx ou 3xx
  refusee   400, 401, 403, 405, 429, 451 : protection contre les robots ; garder la source et noter le code
  absente   404 ou 410, ou nom de domaine inconnu : a remplacer (page d'accueil officielle de la source) ou a
            retirer avec sa phrase. Les recherches inventent des URL longues, et certains sites perimment leurs pages.
  muette    delai depasse, 5xx, erreur TLS ou reseau : noter « sans reponse », reessayer a la session suivante
Sortie : une ligne par URL qui n'est pas ok, puis la phrase a recopier en fin de chapitre (codes par nombre).
Sortie non nulle s'il reste une URL absente. Aucune URL n'est mise en cache : une URL reprise d'un chapitre
precedent se recontrole.
"""
import argparse
import collections
import datetime
import pathlib
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request

URL = re.compile(r"https?://[^\s)\]>\"'`|]+")
CLOTURE = ".,;:!?}*_"
AGENT = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36")
REFUSEES = {400, 401, 403, 405, 429, 451}
ABSENTES = {404, 410}


def urls(textes):
    vues = []
    for t in textes:
        for brute in URL.findall(t):
            u = brute
            while u and u[-1] in CLOTURE:
                u = u[:-1]
            if u.count("(") < u.count(")"):
                u = u[:-1]
            if u and u not in vues:
                vues.append(u)
    return vues


def interroger(url, delai):
    """Rend (code ou None, detail)."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,application/xhtml+xml,*/*",
                                               "Accept-Language": "fr,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=delai) as r:
            r.read(4096)
            return r.status, ""
    except urllib.error.HTTPError as e:
        return e.code, ""
    except urllib.error.URLError as e:
        raison = e.reason
        if isinstance(raison, socket.gaierror):
            return None, "domaine inconnu"
        return None, str(raison)[:80]
    except (socket.timeout, TimeoutError):
        return None, "delai depasse"
    except (ssl.SSLError, ConnectionError, OSError) as e:
        return None, str(e)[:80]


def classer(code, detail):
    if code is None:
        return "absente" if detail == "domaine inconnu" else "muette"
    if code in ABSENTES:
        return "absente"
    if code in REFUSEES:
        return "refusee"
    if code >= 500:
        return "muette"
    return "ok"


def phrase(resultats):
    codes = collections.Counter(str(c) if c is not None else "sans reponse" for _, c, _, _ in resultats)
    morceaux = [f"{n} en {c}" if c != "sans reponse" else f"{n} sans reponse"
                for c, n in sorted(codes.items(), key=lambda x: (-x[1], x[0]))]
    absentes = sum(1 for r in resultats if r[2] == "absente")
    fin = "aucune absente" if not absentes else f"{absentes} absente(s) a remplacer ou retirer"
    return (f"Controle HTTP du {datetime.date.today().isoformat()} : {len(resultats)} URL, "
            f"{', '.join(morceaux)} ; {fin}.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fichiers", nargs="+")
    p.add_argument("--delai", type=float, default=20)
    p.add_argument("--pause", type=float, default=1.0)
    p.add_argument("--tsv", help="ecrire aussi le detail (url, code, classe, detail) dans ce fichier")
    a = p.parse_args(argv)
    textes = [pathlib.Path(f).read_text(encoding="utf-8") for f in a.fichiers]
    liste = urls(textes)
    resultats = []
    for i, u in enumerate(liste):
        if i and a.pause:
            time.sleep(a.pause)
        code, detail = interroger(u, a.delai)
        resultats.append((u, code, classer(code, detail), detail))
    for u, code, classe, detail in resultats:
        if classe != "ok":
            print(f"{classe}\t{code if code is not None else '-'}\t{u}\t{detail}")
    if a.tsv:
        with open(a.tsv, "w", encoding="utf-8") as f:
            f.write("url\tcode\tclasse\tdetail\n")
            for u, code, classe, detail in resultats:
                f.write(f"{u}\t{code if code is not None else ''}\t{classe}\t{detail}\n")
    print(phrase(resultats))
    return 1 if any(r[2] == "absente" for r in resultats) else 0


if __name__ == "__main__":
    sys.exit(main())
