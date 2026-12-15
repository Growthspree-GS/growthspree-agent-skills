# growthspree-marketing-skills

GrowthSpree's marketing skills plugin for Claude Code. Each skill lives in `skills/<name>/` with its
own `SKILL.md`, tools and references, and works without the others.

| Skill | Use it for |
|-------|-----------|
| [app-store-optimization](skills/app-store-optimization/) | Apple App Store and Google Play optimisation: keyword research, metadata validation, competitor gaps, A/B test planning and significance, review analysis, launch checklists, localisation ROI, and measuring how the store funnel turns into SQLs, opportunities and revenue |

Install from the repository root:

```bash
claude plugin marketplace add ./
claude plugin install growthspree-marketing-skills@growthspree-agent-skills
```

Skills appear namespaced, for example `growthspree-marketing-skills:app-store-optimization`. Tools
are standard-library Python; run any of them with `--help` to see its input format.

The plugin icon (`.claude-plugin/icon.png`, 1024×1024) is the GrowthSpree "G" mark in brand gold
(`#d4a653`) on brand navy (`#112359`). It was made from `assets/brand/apple-touch-icon.png` on the
GrowthSpree website by upscaling the mark's shape mask and re-sharpening its edges.
