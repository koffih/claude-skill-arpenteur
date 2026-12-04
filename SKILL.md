---
name: arpenteur
description: Write the complete, sourced and executable global strategy of a business, one chapter per unattended session, then assemble it into a book with a register of the decisions left to people. Fourteen steps (inventory of what exists and of the owner's reusable harnesses, market and positioning, legal frame of prospecting and data, supply side, supply partners, demand and partnerships, unified inbox, knowledge base, content and six social networks, SEO and AI answer engines, paid ads, management by the operator, execution roadmap, assembled book), each chapter held by a floor a machine decides (words, distinct source URLs, raw research files, no forbidden typography, no secret), read-only on servers, nothing sent outside, research through a capped and serial Perplexity script. Use when the owner wants a full strategy, a business plan or a go-to-market written from the real state of a product, or wants this method replayed for another business, usually through autonomous-relaunch at night. French triggers (strategie globale, strategie pour un nouveau business, ecris la strategie de, refais la meme strategie pour, plan strategique complet, strategie executable, livre de strategie, strategie d'entreprise chapitre par chapitre, arpenteur). Local routing (this skill writes the whole strategy; for marketing bets and the weekly growth review use moteur-acquisition, for one SEO diagnosis use heraut-seo, to run the sessions overnight use autonomous-relaunch).
---

# Arpenteur

The *arpenteur* (surveyor) walks the land and measures it before anyone builds. This skill does the same for
a business: it reads what really exists (the product on its server, the owner's tools), measures the market
with sourced research, then writes the strategy chapter by chapter, each one held by a floor a machine checks,
and ends with a book whose last annex lists what people must decide.

It came out of the strategy of a pan-African home help platform: thirteen chapters of 13 000 to 26 000
words, 1 900 deduplicated sources and a register of about sixty decisions, written by unattended sessions in
one night, without one message sent or one byte written on a server.

## The rules

1. **Read only, everywhere outside the strategy repository.** Servers: `ls`, `cat`, `grep`, `git log`, `SELECT`
   through standard input. No file dropped on a server, even in /tmp. No restart, no deploy.
2. **Nothing leaves.** No email, message, post, form or sign-up. Templates and scripts are drafts.
3. **No invented number.** Every figure carries its URL. An internal estimate says it is a hypothesis and gives
   its reasoning. No testimonial, user count or partner logo that does not exist.
4. **No secret in any file.** Name where a key lives, never its value. The verifier refuses secret patterns.
5. **Paid research behind a cap.** Only `scripts/perplexity.sh`, serial (it holds a lock), at most 25 calls per
   session (it counts). No other paid service.
6. **One step per session**, finished: chapter at the floor, check green, committed, journal updated.
7. **No em dash, no en dash, no emoji** in written files.

## Parameters

| Parameter | Example | Used for |
|---|---|---|
| business name | Acme Care | titles, book name |
| site | acmecare.example | constat, SEO chapter |
| server (SSH alias) | ACME-PROD | read-only constat |
| explanation | plateforme panafricaine d'aide a domicile (6 categories, 32 metiers) | goal of the plan |
| operator | Alex | who decides daily, who signs messages |
| repository path on the server | /opt/acme/app | step 0 |
| step 3 and 4 titles | Recrutement des helpers ; Programme ecoles partenaires | supply side, adapted to the business |
| language | francais | all chapters |

## Where things are

| Path | What |
|---|---|
| `scripts/initialiser.py` | creates a strategy repository: plan.md from the model, strategie.json, journal, scripts, folders |
| `scripts/verifier.py` | the check: floors per chapter (from strategie.json), forbidden characters, secret patterns |
| `scripts/perplexity.sh` | sourced research, serial (lock), capped per day, key read from a file and never put in a process argument, cost journal |
| `scripts/assembler_livre.py` | assembles the book from the chapters and two hand-written parts; `--controle` fails if the book is stale |
| `modeles/plan.md` | the plan model, fourteen steps, out-of-bounds list, done-when conditions |
| `modeles/journal.md` | the AUTONOMOUS_PROGRESS.md model |
| `references/etapes.md` | the session routine, the chapter skeleton, what each step must find |
| `references/lecons.md` | lessons already paid (read-only SSH, Perplexity, sources, writing) |
| `tests/test_hors_ligne.py` | offline test of the four scripts (no network, no key) |

## How to run it

### 0. Frame with the owner (once, before the night)

- Agree on the parameters above, one question at a time. Steps 3 and 4 are the ones to adapt: for a
  marketplace they are the supply side and the partners who feed it (home help: helpers, then training schools); for a
  product company, production and suppliers; for a service firm, hiring and referral partners.
- Check the read-only access to the server and that the Perplexity key file exists (do not read it).
- Create the repository:

```bash
python3 ~/.claude/skills/arpenteur/scripts/initialiser.py ~/workspace/<nom>-strategie \
  --nom "<Nom>" --site <site> --serveur <ALIAS> --gerant "<Prenom>" \
  --explication "<ce que fait le business>" --depot <chemin/du/depot> \
  --etape-3 "<titre de l'etape 3>" --etape-4 "<titre de l'etape 4>"
cd ~/workspace/<nom>-strategie && git init && git add -A && git commit -m "Plan de la strategie"
```

- The owner reads `plan.md` and edits it if needed: it is theirs from now on. Agents never edit it.

### 1. Run the steps

Usually with the `autonomous-relaunch` skill (one session per step, focus "suivre plan.md, une seule etape par
session", check `python3 scripts/verifier.py`). Each session follows `references/etapes.md` and starts by
reading `references/lecons.md`. Fourteen steps take about fourteen sessions; a runner capped at eight sessions
a night takes two nights.

### 2. Close

- Step 13 assembles the book and the decisions annex; the journal gets the line `Plan status: complete`.
- Report to the owner: the book path, its size, the first ten decisions, the total research cost (sum of
  `recherche/journal.tsv`), and the known problems from the journal.

## The floor

Set in `strategie.json` (`plancher`): by default 5 000 words, 25 distinct URLs and 4 raw research files per
chapter. It is a minimum, not a target: aim for 8 000 to 15 000 words. Never lower the floor to pass a chapter;
complete the chapter. A chapter number listed in `hors_plancher` is still checked for typography and secrets.

## What this skill does not do

- It does not send, publish, deploy or sign up for anything; the strategy prepares, people act.
- It does not decide for the operator: every chapter ends with what the operator decides, and the book gathers
  those decisions in one annex.
- It does not replace a lawyer or an accountant: the legal chapter says what must be validated and by whom.
