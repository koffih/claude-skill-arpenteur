# arpenteur

A Claude Code skill that writes the complete, sourced and executable global strategy of a business,
one chapter per unattended session, then assembles it into a book with an annex of the decisions
left to people.

The *arpenteur* (surveyor) measures the land before anyone builds: the skill first reads what really
exists (the product on its server, read-only, and the owner's reusable tools), then researches the
market with a capped, serial Perplexity script and the open source landscape with `gh search`, then
writes seventeen steps:

0. inventory of what exists, of the harvesters that feed it and of reusable harnesses
1. open source library: GitHub repositories to reuse, adapt or take apart, with a verdict each
2. market and positioning
3. legal frame of prospecting, contact forms and personal data
4. supply side (adapted to the business)
5. supply partners (adapted to the business)
6. demand and institutional partnerships
7. unified inbox and multichannel contact (browser agents for contact forms, social networks)
8. knowledge base and RAG
9. content, video and six social networks
10. SEO and AI answer engines
11. paid advertising
12. architecture of autonomous agents
13. management by the operator
14. execution roadmap
15. assembled book and decisions annex
16. Word and PDF edition (with the `dossier` skill when installed)

Two profiles: `standard` (5 000 words, 25 URLs, 4 searches per chapter) and `profond` (10 000, 40, 7),
for a book of several hundred pages.

Every chapter is held by a floor a machine decides (`scripts/verifier.py`): words, distinct source
URLs, raw research files, required files per step, no forbidden typography, no secret pattern. Nothing is ever sent outside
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
