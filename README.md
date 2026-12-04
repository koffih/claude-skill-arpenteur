# arpenteur

A Claude Code skill that writes the complete, sourced and executable global strategy of a business,
one chapter per unattended session, then assembles it into a book with an annex of the decisions
left to people.

The *arpenteur* (surveyor) measures the land before anyone builds: the skill first reads what really
exists (the product on its server, read-only, and the owner's reusable tools), then researches the
market with a capped, serial Perplexity script, then writes fourteen steps:

0. inventory of what exists and of reusable harnesses
1. market and positioning
2. legal frame of prospecting and personal data
3. supply side (adapted to the business)
4. supply partners (adapted to the business)
5. demand and institutional partnerships
6. unified inbox and automatic follow-up
7. knowledge base
8. content and six social networks
9. SEO and AI answer engines
10. paid advertising
11. management by the operator
12. execution roadmap
13. assembled book and decisions annex

Every chapter is held by a floor a machine decides (`scripts/verifier.py`): words, distinct source
URLs, raw research files, no forbidden typography, no secret pattern. Nothing is ever sent outside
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
