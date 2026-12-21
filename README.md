# GrowthSpree Agent Skills test

GrowthSpree's library of agent skills for B2B SaaS growth marketing, packaged as Claude Code plugins.
Each skill is a self-contained folder with a `SKILL.md` (agent instructions) and optional
standard-library Python tools, references and templates.

## Skills

| Plugin | Skill | What it does |
|--------|-------|--------------|
| `growthspree-marketing-skills` | [`app-store-optimization`](marketing-skill/skills/app-store-optimization/) | App Store / Google Play keyword research, metadata, competitor analysis, A/B tests, reviews, launches, localisation, and store-funnel-to-pipeline measurement |

## Install (Claude Code)

```bash
# from a clone of this repository
claude plugin marketplace add ./
claude plugin install growthspree-marketing-skills@growthspree-agent-skills
```

Or copy a single skill folder into `.claude/skills/` (project) or `~/.claude/skills/` (personal). The
skills don't depend on each other.

## Repository

| Path | Purpose |
|------|---------|
| `.claude-plugin/marketplace.json` | Marketplace listing all plugins |
| `marketing-skill/` | Marketing plugin (`growthspree-marketing-skills`) |
| [CONVENTIONS.md](CONVENTIONS.md) | Skill rules and the step-by-step import procedure |
| [IMPORTED_SKILLS.md](IMPORTED_SKILLS.md) | Register of every skill adapted from an external source |
| [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | Upstream copyright and licence notices |
| `scripts/validate_skills.py` | Repository validator (structure, frontmatter, links, licences, provenance, CLIs) |

## Validate

```bash
python scripts/validate_skills.py
python -m unittest discover -s marketing-skill/skills/app-store-optimization/scripts/tests
claude plugin validate . --strict
claude plugin validate marketing-skill --strict
```

## Licensing

Skills adapted from open-source projects keep their original licence and copyright notices; see each
skill's `LICENSE` and `PROVENANCE.md`, and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The
licence for GrowthSpree-original work in this repository has not been set yet.
