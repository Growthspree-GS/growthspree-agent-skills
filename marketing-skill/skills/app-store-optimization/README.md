<!-- GrowthSpree agent-skills library: app-store-optimization. Derived from claude-skills by Alireza Rezvani (MIT License, Copyright (c) 2025), https://github.com/alirezarezvani/claude-skills. Modified by GrowthSpree (2026). See LICENSE and PROVENANCE.md. -->
# App Store Optimization (ASO) Skill — GrowthSpree

| | |
|---|---|
| **Skill name** | `app-store-optimization` |
| **Plugin** | `growthspree-marketing-skills` (GrowthSpree agent-skills library) |
| **Version** | 1.0.0 (2026-12-15) |
| **Owner** | GrowthSpree |
| **Origin** | Adapted from the MIT-licensed `claude-skills` repository. See [PROVENANCE.md](PROVENANCE.md) and [LICENSE](LICENSE) |

## Overview

Research, optimise and measure mobile app listings on the Apple App Store and Google Play:

1. **Research and analysis**: keyword scoring, competitor comparison, review sentiment
2. **Metadata**: title, subtitle, keyword field and description options, validated against store limits
3. **Conversion**: A/B test design, sample size, duration and significance
4. **Ratings and reviews**: themes, issues, feature requests, reply templates
5. **Launches and updates**: checklists, timelines, timing, compliance, update cadence
6. **Health score**: a 0-100 ASO score with prioritised actions
7. **Localisation**: market prioritisation and ROI estimates
8. **Pipeline impact** (GrowthSpree addition): the store funnel through activation, SQLs,
   opportunities and revenue, with value-ladder weighting and data-quality flags

[SKILL.md](SKILL.md) holds the workflows the agent follows. [HOW_TO_USE.md](HOW_TO_USE.md) has
example prompts.

## Tools

All tools are standard-library Python (3.8+, tested on 3.13), make no network calls, and share one CLI
contract: `--help`, `--demo`, `--input FILE|-` (JSON), `--json` (envelope:
`{tool, version, warnings, result}`). Exit codes: `0` ok, `1` ok with warnings, `2` invalid input.
Each script is self-contained and can be copied out and run on its own.

| Script | Purpose | Main library functions |
|--------|---------|------------------------|
| `keyword_analyzer.py` | Keyword volume/competition/relevance scoring, density | `analyze_keyword_set`, `KeywordAnalyzer` |
| `metadata_optimizer.py` | Metadata options and character-limit validation | `optimize_app_metadata`, `MetadataOptimizer.validate_character_limits` |
| `competitor_analyzer.py` | Competitor comparison and gap analysis | `analyze_competitor_set`, `CompetitorAnalyzer.identify_gaps` |
| `aso_scorer.py` | 0-100 ASO health score | `calculate_aso_score` |
| `ab_test_planner.py` | Test design, sample size, significance | `plan_ab_test`, `ABTestPlanner` |
| `review_analyzer.py` | Sentiment, themes, issues, feature requests | `analyze_reviews`, `ReviewAnalyzer` |
| `launch_checklist.py` | Launch checklists, timing, compliance, update plans | `generate_launch_checklist`, `LaunchChecklistGenerator` |
| `localization_helper.py` | Market prioritisation and ROI | `plan_localization_strategy`, `LocalizationHelper` |
| `aso_pipeline.py` | Store funnel to pipeline, value ladder, flags | `analyze_pipeline` |

```bash
cd marketing-skill/skills/app-store-optimization
python scripts/keyword_analyzer.py --help
python scripts/keyword_analyzer.py --demo
python scripts/keyword_analyzer.py --input examples/keyword_analyzer.input.json --json
```

The library functions inherited from upstream keep their original signatures, so existing Python
callers continue to work. A test enforces this.

## Folder Layout

```
app-store-optimization/
├── SKILL.md              agent instructions (entry point)
├── HOW_TO_USE.md         example prompts
├── README.md             this file
├── LICENSE               MIT: upstream notice + GrowthSpree modifications
├── PROVENANCE.md         source, file map, modification log, validation record
├── scripts/              9 CLI tools + tests/
├── references/           platform specs, best practices, keyword research, pipeline metrics
├── assets/               ASO audit template
└── examples/             golden input/output pairs for every tool
```

## Installation

Installed as part of the `growthspree-marketing-skills` plugin from the GrowthSpree marketplace
(see the repository [README](../../../README.md)). To use the skill on its own, copy this folder into
`.claude/skills/` (project) or `~/.claude/skills/` (personal). It has no dependency on any other skill.

## Testing

From the repository root:

```bash
python -m unittest discover -s marketing-skill/skills/app-store-optimization/scripts/tests -v
python scripts/validate_skills.py
```

After an intentional behaviour change, refresh the golden files with
`python marketing-skill/skills/app-store-optimization/scripts/tests/regenerate_examples.py` and review
the diff before committing.

## Limitations

- **Data:** keyword volumes are estimates (there is no official Apple or Google source). Competitor
  data is limited to public listings. All data must be supplied by the user; nothing is fetched.
- **Models:** scoring weights, benchmarks and thresholds are heuristics inherited from upstream.
  `localization_helper.py` assumes $2 revenue per download and built-in market shares (it warns
  every run). `aso_pipeline.py` defaults to a sign-up 1x / opportunity 300x value ladder unless
  client weights are supplied.
- **Platform:** Apple metadata changes need an app submission (except Promotional Text). Store
  algorithms are proprietary and change without notice. A/B tests need significant traffic.
- **Scope:** paid acquisition strategy and in-app analytics implementation are out of scope.
  Paid spend is used only as an input to pipeline efficiency.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ERROR: invalid input` (exit 2) | Run the tool with `--help` for the expected JSON shape, or compare with `examples/` |
| Exit code 1 | Not a failure: the run completed with warnings (missing fields, limits exceeded, data-quality flags) |
| `UnicodeEncodeError` on Windows | Use Python 3.7+; the tools reconfigure stdout to UTF-8 |
| Character limit validation looks wrong | Check `platform`: `apple`/`ios` or `google`/`android` |

## Version History

- **1.0.0 (2026-12-15)**: first GrowthSpree release. Imported from upstream, rebranded, CLIs added to
  all tools, bug fixes, `aso_pipeline.py`, golden examples and tests. Full detail in
  [PROVENANCE.md](PROVENANCE.md).

## License

MIT. See [LICENSE](LICENSE). The original upstream copyright notice is preserved, and GrowthSpree's
modifications are released under the same terms.
