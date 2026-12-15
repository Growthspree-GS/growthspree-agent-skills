# GrowthSpree Agent-Skills Conventions

Rules for every skill in this library. `python scripts/validate_skills.py` enforces the checkable ones.

## 1. Layout

Skills are grouped into domain plugins. The layout mirrors the upstream library we import from, so
upstream changes stay easy to compare:

```
<domain>/                          e.g. marketing-skill/
├── .claude-plugin/plugin.json     one plugin per domain
├── README.md                      what the plugin contains
└── skills/<skill-name>/
    ├── SKILL.md                   required: agent entry point
    ├── LICENSE                    required for imported skills
    ├── PROVENANCE.md              required for imported skills
    ├── scripts/                   optional CLI tools (+ scripts/tests/)
    ├── references/                optional long-form docs loaded on demand
    ├── assets/                    optional templates
    └── examples/                  optional golden input/output pairs
```

Every domain plugin is listed in the root `.claude-plugin/marketplace.json`.
Do not put a `CLAUDE.md` at a plugin root: Claude Code does not load it. Put agent rules in SKILL.md.

## 2. SKILL.md

- **Frontmatter fields:** only `name`, `description`, `license` and `metadata`. Put everything else
  (owner, version, upstream, triggers) under `metadata`.
- **`name`:** lowercase kebab-case, at most 64 characters, equal to the folder name.
- **`description`:** says *when* to use the skill, at most 1,024 characters.
- **Independence:** a skill must work on its own. No required links to other skills and no
  dependency on files outside its folder. Mention related skills only if they exist in this
  library, and as optional.
- **Links:** every relative link must resolve.
- **Commands:** every command shown in SKILL.md must actually run.

## 3. Scripts

| Rule | Requirement |
|------|-------------|
| Dependencies | Python standard library only |
| CLI | `--help`, `--input FILE\|-` (JSON), `--demo`, `--json` |
| Output | `--json` prints `{"tool", "version", "warnings", "result"}` |
| Exit codes | `0` ok, `1` ok with warnings, `2` invalid input |
| Determinism | Same input gives the same output (no set ordering, no hidden "today" without saying so) |
| Self-contained | Each script runs when copied alone; no sibling imports |
| Safety | No network calls, no LLM calls, no secrets in code |
| Tests | `scripts/tests/` (unittest) and golden examples for each tool |

## 4. Licences and attribution

- Import only from sources whose licence allows modification and redistribution (MIT, Apache-2.0, BSD).
- Keep the original copyright and licence text **verbatim** in the skill's `LICENSE`. Add a
  GrowthSpree modifications line; never remove or alter the original notice.
- Every derived file starts with a header naming the upstream author, licence and repository.
  Original GrowthSpree files say so in their header.
- Add the upstream licence to `THIRD_PARTY_NOTICES.md` once per upstream source, and list the derived skill there.
- Upstream branding (author names in "Author:" lines, upstream product names, "Hey Claude—I just
  added…" prompts) must not remain outside attribution headers, `LICENSE`, `PROVENANCE.md` and
  notice files.

## Importing a skill

1. **Analyse:** read SKILL.md, scripts, references and assets. Smoke-test every script and note its
   dependencies, defects, cross-skill links and upstream infrastructure (hooks, routers, context files).
2. **Copy unchanged:** copy the upstream folder byte-for-byte into `<domain>/skills/<name>/`,
   normalise line endings to LF, and confirm the files match the upstream git blobs.
3. **Licence:** add `LICENSE` (verbatim upstream text plus a GrowthSpree line) and attribution headers.
4. **Rebrand:** update the SKILL.md title, description and `metadata` (owner, version, upstream repo,
   path and commit); update README and HOW_TO_USE; register the skill in the domain plugin.
5. **Adapt:** apply GrowthSpree changes, remove irrelevant parts, fix defects, and bring scripts up
   to section 3. Replace links to skills that are not in this library.
6. **Test:** add or extend `scripts/tests/` and golden `examples/`. Run the tests, then
   `python scripts/validate_skills.py`, then `claude plugin validate <domain> --strict` and
   `claude plugin validate . --strict`.
7. **Record:** write `PROVENANCE.md` (source table, file map with upstream blob hashes, analysis,
   modification log, limitations, validation record). Add a row to `IMPORTED_SKILLS.md` and the
   source to `THIRD_PARTY_NOTICES.md`.
8. **Review:** have a person review the diff before it is committed and published.

## 5. Changes after import

Every change to an imported skill gets a dated entry in its `PROVENANCE.md` modification log. Bump
`metadata.version` in SKILL.md, the plugin `version` and the marketplace entry when a change ships.
