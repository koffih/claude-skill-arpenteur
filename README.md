# arpenteur

A Claude Code skill that writes the complete, sourced and executable global strategy of a business,
one chapter per unattended session, then assembles it into a book with an annex of the decisions
left to people.

The *arpenteur* (surveyor) measures the land before anyone builds: the skill first reads what really
exists (the product on its server, read-only, and the owner's reusable tools), then researches the
market with a capped, serial Perplexity script and the open source landscape with `gh search`, then
writes twenty-two steps. Give it only the product name: `scripts/decouvrir.py` finds the folders, timers,
servers and notes that already feed the product on the machine.

0. inventory of what exists, of the harvesters and night jobs that feed it and of reusable harnesses
1. the whole tree of a web product's life, each branch assigned to a chapter (the safety net)
2. open source library: GitHub repositories to reuse, adapt or take apart, with a verdict each
3. market and positioning
4. legal frame of prospecting, personal data and reused content
5. supply side (adapted to the business)
6. supply partners (adapted to the business)
7. demand and partnerships
8. marketing, brand and growth loops (referral, influence, press, community, reviews, lifecycle email)
9. unified inbox and multichannel contact (browser agents for contact forms, social networks)
10. knowledge base from books, courses and found content, and RAG
11. content factory: every format, every social network one by one
12. SEO and AI answer engines, starting from the SEO engine already running
13. paid advertising
14. product, pricing, conversion, retention and support
15. operations, maintenance, security and costs
16. architecture of autonomous agents
17. management by the operator
18. execution roadmap
19. assembled book, decisions annex and coverage check of the tree
20. Word and PDF edition (with the `dossier` skill when installed)
21. lessons fed back into the skill

Two profiles: `standard` (5 000 words, 25 URLs, 4 searches per chapter) and `profond` (10 000, 40, 7),
for a book of several hundred pages.

Every chapter is held by a floor a machine decides (`scripts/verifier.py`): words, distinct source
URLs, raw research files, required files per step, no forbidden typography in any written file, no secret
pattern. Four registers are kept from step 0 so that chapters do not contradict each other: decisions
(one id per question, `scripts/decisions.py`), reference figures, the night schedule and the tree of the
product's life. URLs are checked one at a time by `scripts/controler_liens.py`. Step 20 edits the full
book and a short management edition as Word and PDF (`scripts/editer_livre.py` and `.mjs`, on top of the
`dossier` skill). Nothing is ever sent outside
and servers are only read.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/koffih/claude-skill-arpenteur/main/install.sh | bash
```

Options after `bash -s --`: `--project`, `--uninstall`, `--help`.

## Use

In Claude Code: `/arpenteur <business name>, <server alias>, <what the business does>`.
The skill frames the parameters with you, creates a strategy repository with
`scripts/initialiser.py`, and is meant to be run overnight with the
[autonomous-relaunch](https://github.com/koffih/claude-skill-autonomous-relaunch) skill, one step per session.

Requirements: Python 3, git, curl, an SSH alias with read access to the product server, and a
Perplexity API key in `~/.config/perplexity/cle.env` (`PERPLEXITY_API_KEY=...`, never committed).

Offline test: `python3 tests/test_hors_ligne.py`.

Part of the [claude-skills](https://github.com/koffih/claude-skills) catalogue. MIT licence.
