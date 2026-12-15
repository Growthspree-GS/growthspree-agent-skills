# GrowthSpree Agent Skills: repository guide for agents

- This is GrowthSpree's own skills library, not a fork. Skills adapted from upstream projects must
  keep their `LICENSE`, attribution headers and `PROVENANCE.md`. Never delete or alter an original
  copyright notice.
- Follow [CONVENTIONS.md](CONVENTIONS.md), including its "Importing a skill" checklist, for any new or imported skill.
- Any change to an imported skill needs a dated entry in its `PROVENANCE.md` modification log, and
  version bumps in SKILL.md `metadata.version`, `plugin.json` and `marketplace.json` when it ships.
- Before finishing, run `python scripts/validate_skills.py` and the skill's unit tests. If a script's
  behaviour changed on purpose, regenerate its golden examples and review the diff.
- Scripts use the Python standard library only and make no network calls.
