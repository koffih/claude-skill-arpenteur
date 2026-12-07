---
name: arpenteur
description: Write the complete, sourced and executable global strategy of a business, one chapter per unattended session, then assemble it into a book with a register of the decisions left to people, edited as Word and PDF. Give only the product name: it discovers the owner's folders, timers, servers and notes about it. Twenty-two steps cover the whole life of a web product: inventory of the business, its harvesters, night jobs and the owner's harnesses; the full tree of a web product's life; GitHub open source library; market; legal frame; supply; supply partners; demand; marketing, brand and growth loops; unified inbox; knowledge base from books; content factory for every social network; SEO and AI engines from the existing SEO engine; paid ads; product, pricing and retention; operations, maintenance, security and costs; autonomous agents; management; roadmap; book with coverage check; edition; lessons fed back into the skill. Floors decided by a machine, read-only on servers, nothing sent outside, capped serial Perplexity research. Use when the owner wants a full strategy, a business plan or the plan of a business run by autonomous agents. French triggers (strategie globale, strategie complete, ecris la strategie de, entreprise autonome, livre de strategie, lance arpenteur sur, refais la meme strategie pour, arpenteur). Local routing (marketing bets and weekly review: moteur-acquisition; one SEO diagnosis: heraut-seo; overnight sessions: autonomous-relaunch).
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

## Given only the product name

When the owner says only "arpenteur <product>", do not ask for each parameter. Run
`python3 scripts/decouvrir.py <product>` (read-only: folders up to depth 3, systemd timers and crontab lines, SSH
aliases, skills, Claude memory, vault notes that name it), read the memory notes and vault notes it lists, and
fill the parameters yourself: site, server alias, repository path on the server, explanation, operator (the owner),
steps 4 and 5 adapted to the business, profile `profond`, local folders `auto`. Show the owner the filled
parameters in one message and start unless they object. The owner's standing directives are already in the plan
model (the whole tree of a web product, every social network one by one, content made from books and found
content, the existing SEO engine, the most powerful tools within the law); `--directives` only adds what is
specific to this product.

## Parameters

| Parameter | Example | Used for |
|---|---|---|
| business name | Acme Care | titles, book name |
| site | acmecare.example | constat, SEO chapter |
| server (SSH alias) | ACME-PROD | read-only constat |
| explanation | plateforme panafricaine d'aide a domicile (6 categories, 32 metiers) | goal of the plan |
| operator | Alex | who decides daily, who signs messages |
| repository path on the server | /opt/acme/app | step 0 |
| local folders | ~/acme-harvester ~/acme-articles | read-only inventory of what feeds the business from this machine |
| directives | tous les reseaux un par un, contenus tires des livres | what the owner insists on for this product |
| step 5 and 6 titles (options `--etape-offre`, `--etape-partenaires`) | Recrutement des helpers ; Programme ecoles partenaires | supply side, adapted to the business |
| edition brand (`--marque-edition`) | none, or a brand of the `dossier` skill | step 20: brand of the Word and PDF book (default none) |
| profile | standard or profond | floors: 5 000 words, 25 URLs, 4 searches per chapter; or 10 000, 40, 7 (15 000 words for steps 17 and 18); length target 12 000, or 18 000 (20 000 for 17 and 18) |
| language | francais | all chapters |

## Where things are

| Path | What |
|---|---|
| `scripts/initialiser.py` | creates a strategy repository: plan.md from the model, strategie.json, journal whose step table is drawn from the plan, the four registers (tree, decisions, figures, schedule), scripts, folders |
| `scripts/verifier.py` | the check: floors per chapter and per chapter override, length target (warning), required files and columns of each step, the decisions register, forbidden characters in every written .md and .csv, secret patterns |
| `scripts/decisions.py` | the single decisions register `connaissances/decisions.csv`: next id `NN-Qk`, summary, annex A written from it |
| `scripts/controler_liens.py` | serial HTTP check of the URLs of a chapter, browser agent, fails on a 404, prints the line to copy at the end of the chapter |
| `scripts/editer_livre.py`, `scripts/editer_livre.mjs` | step 20: book to `dossier` source (full book and `--direction` short edition), then Word and PDF with the `dossier` modules, sized for a 1 500 page book |
| `scripts/github_inventaire.py` | open source inventory: `gh search repos` (free), appends to connaissances/github.csv without duplicates, licence flagged; the agent fills verdict and usage |
| `scripts/perplexity.sh` | sourced research, serial (lock), capped per session and per day, key read from a file and never put in a process argument, cost journal |
| `scripts/assembler_livre.py` | assembles the book from urgent debts, synthesis, chapters with their `annexes/`, decisions annex and computed bibliography; refuses an uncovered tree branch or a registered decision missing from the annex; `--controle` fails if the book is stale |
| `modeles/plan.md` | the plan model, twenty-two steps, owner directives, out-of-bounds list, done-when conditions |
| `scripts/decouvrir.py` | finds from the product name alone what already feeds it on this machine; writes `connaissances/decouverte.md` at init |
| `modeles/journal.md` | the AUTONOMOUS_PROGRESS.md model |
| `references/etapes.md` | the session routine, the chapter skeleton, what each step must find |
| `references/lecons.md` | lessons already paid (read-only SSH, Perplexity, sources, writing) |
| `tests/test_hors_ligne.py` | offline test of every script (no network, no key: fake gh, fake curl, local HTTP server) |

## How to run it

### 0. Frame with the owner (once, before the night)

- Agree on the parameters above, one question at a time. Steps 5 and 6 (options `--etape-offre` and `--etape-partenaires`) are the ones to adapt: for a
  marketplace they are the supply side and the partners who feed it (home help: helpers, then training schools); for a
  product company, production and suppliers; for a service firm, hiring and referral partners.
- Check the read-only access to the server and that the Perplexity key file exists (do not read it).
- Create the repository under the home folder (LibreOffice in a snap cannot write under /tmp at step 20):

```bash
python3 ~/.claude/skills/arpenteur/scripts/initialiser.py ~/workspace/<nom>-strategie \
  --nom "<Nom>" --site <site> --serveur <ALIAS> --gerant "<Prenom>" \
  --explication "<ce que fait le business>" --depot <chemin/du/depot> \
  --dossiers-locaux "<dossiers de cette machine>" --profil <standard|profond> \
  --etape-offre "<titre de l'etape 5>" --etape-partenaires "<titre de l'etape 6>" [--marque-edition none]
cd ~/workspace/<nom>-strategie && git init && git add -A && git commit -m "Plan de la strategie"
```

- The owner reads `plan.md` and edits it if needed: it is theirs from now on. Agents never edit it.

### 1. Run the steps

Usually with the `autonomous-relaunch` skill (one session per step, focus "suivre plan.md, une seule etape par
session", check `python3 scripts/verifier.py`). Each session follows `references/etapes.md` and starts by
reading `references/lecons.md`. Twenty-two steps take about twenty-two sessions; a runner capped at eight sessions
a night takes three nights. The deep profile costs about 7 Perplexity calls per chapter (roughly 0.2 to 0.5 USD each).
Observed on a dance platform strategy (December 2026, deep profile): 145 calls, 46 USD, 22 sessions over two
nights, a 509 000 word book edited at 1 494 pages, hence the length target and the short edition.
The script caps 25 calls per session (key `ARPENTEUR_SESSION` if the runner sets it, else the current commit)
and 200 per day.

### 2. Close

- Step 19 checks that every branch of the tree is covered (by groups of chapters), writes the urgent debts and the
  synthesis, draws the decisions annex from the register, then assembles the book; step 20 edits the full book and
  a short management edition as Word and PDF with the `dossier` skill; step 21 writes `retour-arpenteur.md`, then `Plan status: complete`.
- **Feed the lessons back.** Read `retour-arpenteur.md` and apply what holds to this skill (plan model, step
  table, lessons, tests), run `tests/test_hors_ligne.py`, commit. The next product starts from a smarter skill.
- Report to the owner: the book path and its size, the short edition, the urgent debts
  (`livre/parties/urgences.md`), the first ten decisions, the total research cost (sum of
  `recherche/journal.tsv`), and the known problems from the journal.

## The floor

Set in `strategie.json` (`plancher`, and `plancher_chapitres` for one chapter): by default 5 000 words, 25
distinct URLs and 4 raw research files per chapter; the deep profile doubles it. `exigences` lists the files a
step must produce (the decisions, figures and schedule registers at step 0, 150 branches of the tree, 80 judged repositories, 6 templates, 200 knowledge sources, 40 post examples). It is a minimum, not a target: aim for 8 000 to 12 000 words in the standard profile, 12 000 to 18 000 in the deep one (20 000 for steps 17 and 18), and move long tables and raw surveys to `annexes/NN-<slug>.md` (the check warns above `cible`). Never lower the floor to pass a chapter;
complete the chapter. A chapter number listed in `hors_plancher` is still checked for typography and secrets.

## What this skill does not do

- It does not send, publish, deploy or sign up for anything; the strategy prepares, people act.
- It does not decide for the operator: every chapter ends with what the operator decides, and the book gathers
  those decisions in one annex.
- It does not replace a lawyer or an accountant: the legal chapter says what must be validated and by whom.
