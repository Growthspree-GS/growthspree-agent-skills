---
name: "app-store-optimization"
description: "GrowthSpree ASO skill. Use for any App Store or Google Play listing, keyword, ranking, review or app A/B test question, before writing metadata. Scores the listing with aso_scorer.py, checks keywords, competitors, title and subtitle limits and reviews with its ASO scripts, and ties store metrics to SQLs, opportunities and revenue with aso_pipeline.py."
license: "MIT (see LICENSE: upstream copyright Alireza Rezvani, modifications GrowthSpree)"
metadata:
  owner: "GrowthSpree"
  library: "growthspree-agent-skills"
  version: "1.0.0"
  upstream:
    repository: "https://github.com/alirezarezvani/claude-skills"
    path: "marketing-skill/skills/app-store-optimization"
    commit: "40b19f35dbeb989f87fae219f700cbc7af635a61"
    license: "MIT"
  provenance: "PROVENANCE.md"
  triggers:
    - ASO
    - app store optimization
    - app store ranking
    - app keywords
    - app metadata
    - play store optimization
    - app store listing
    - improve app rankings
    - app visibility
    - app store SEO
    - mobile app marketing
    - app conversion rate
---

# App Store Optimization (ASO) — GrowthSpree

GrowthSpree's skill for Apple App Store and Google Play optimisation: keyword research, metadata,
competitor analysis, launches, A/B tests, reviews, localisation, and measuring what the store
funnel contributes to pipeline. Maintained in the GrowthSpree agent-skills library; adapted from
an MIT-licensed upstream skill (see [PROVENANCE.md](PROVENANCE.md)).

**Working rules**

- The scripts never fetch store data. Ask for exports or pasted listing data (App Store Connect,
  Google Play Console, your ASO or attribution tool, the CRM), or state clearly that figures are estimates.
- Run scripts by their full path, `python <this skill's folder>/scripts/<tool>.py --input data.json --json`.
  They don't depend on the working directory, so there's no need to `cd`. Paths in the tables below
  are relative to this folder. Every tool supports `--help`, `--demo`, `--input FILE|-` (a file, or
  JSON on stdin) and `--json`. Exit code `1` means "completed with warnings": read and report them.
  For quick checks, some tools take flags directly (for example `metadata_optimizer.py --platform ios --title "..."`).
- Input shapes are in each tool's `--help` and in [examples/](examples/).

---

## Keyword Research Workflow

Discover and evaluate keywords that drive app store visibility.

### Workflow: Conduct Keyword Research

1. Define target audience and core app functions:
   - Primary use case (what problem does the app solve)
   - Target user demographics
   - Competitive category
2. Generate seed keywords from:
   - App features and benefits
   - User language (not developer terminology)
   - App store autocomplete suggestions
3. Expand keyword list using:
   - Modifiers (free, best, simple)
   - Actions (create, track, organize)
   - Audiences (for students, for teams, for business)
4. Evaluate each keyword:
   - Search volume (estimated monthly searches)
   - Competition (number and quality of ranking apps)
   - Relevance (alignment with app function)
5. Score and prioritize keywords:
   - Primary: Title and keyword field (iOS)
   - Secondary: Subtitle and short description
   - Tertiary: Full description only
6. Map keywords to metadata locations
7. Document keyword strategy for tracking
8. **Validation:** Keywords scored; placement mapped; no competitor brand names included; no plurals in iOS keyword field

### Keyword Evaluation Criteria

| Factor | Weight | High Score Indicators |
|--------|--------|----------------------|
| Relevance | 35% | Describes core app function |
| Volume | 25% | 10,000+ monthly searches |
| Competition | 25% | Top 10 apps have <4.5 avg rating |
| Conversion | 15% | Transactional intent ("best X app") |

### Keyword Placement Priority

| Location | Search Weight |
|----------|---------------|
| App Title | Highest |
| Subtitle (iOS) | High |
| Keyword Field (iOS) | High |
| Short Description (Android) | High |
| Full Description | Medium |

See: [references/keyword-research-guide.md](references/keyword-research-guide.md)

---

## Metadata Optimization Workflow

Optimize app store listing elements for search ranking and conversion.

### Workflow: Optimize App Metadata

1. Audit current metadata against platform limits:
   - Title character count and keyword presence
   - Subtitle/short description usage
   - Keyword field efficiency (iOS)
   - Description keyword density
2. Optimize title following formula:
   ```
   [Brand Name] - [Primary Keyword] [Secondary Keyword]
   ```
3. Write subtitle (iOS) or short description (Android):
   - Focus on primary benefit
   - Include secondary keyword
   - Use action verbs
4. Optimize keyword field (iOS only):
   - Remove duplicates from title
   - Remove plurals (Apple indexes both forms)
   - No spaces after commas
   - Prioritize by score
5. Rewrite full description:
   - Hook paragraph with value proposition
   - Feature bullets with keywords
   - Social proof section
   - Call to action
6. Validate character counts for each field
7. Calculate keyword density (target 2-3% primary)
8. **Validation:** All fields within character limits; primary keyword in title; no keyword stuffing (>5%); natural language preserved

### Platform Character Limits

| Field | Apple App Store | Google Play Store |
|-------|-----------------|-------------------|
| Title | 30 characters | 30 characters |
| Subtitle | 30 characters | N/A |
| Short Description | N/A | 80 characters |
| Keywords | 100 characters | N/A |
| Promotional Text | 170 characters | N/A |
| Full Description | 4,000 characters | 4,000 characters |
| What's New | 4,000 characters | 500 characters |

### Description Structure

```
PARAGRAPH 1: Hook (50-100 words)
├── Address user pain point
├── State main value proposition
└── Include primary keyword

PARAGRAPH 2-3: Features (100-150 words)
├── Top 5 features with benefits
├── Bullet points for scanability
└── Secondary keywords naturally integrated

PARAGRAPH 4: Social Proof (50-75 words)
├── Download count or rating
├── Press mentions or awards
└── Summary of user testimonials

PARAGRAPH 5: Call to Action (25-50 words)
├── Clear next step
└── Reassurance (free trial, no signup)
```

See: [references/platform-requirements.md](references/platform-requirements.md)

---

## Competitor Analysis Workflow

Analyze top competitors to identify keyword gaps and positioning opportunities.

### Workflow: Analyze Competitor ASO Strategy

1. Identify top 10 competitors:
   - Direct competitors (same core function)
   - Indirect competitors (overlapping audience)
   - Category leaders (top downloads)
2. Extract competitor keywords from:
   - App titles and subtitles
   - First 100 words of descriptions
   - Visible metadata patterns
3. Build competitor keyword matrix:
   - Map which keywords each competitor targets
   - Calculate coverage percentage per keyword
4. Identify keyword gaps:
   - Keywords with <40% competitor coverage
   - High volume terms competitors miss
   - Long-tail opportunities
5. Analyze competitor visual assets:
   - Icon design patterns
   - Screenshot messaging and style
   - Video presence and quality
6. Compare ratings and review patterns:
   - Average rating by competitor
   - Common praise themes
   - Common complaint themes
7. Document positioning opportunities
8. **Validation:** 10+ competitors analyzed; keyword matrix complete; gaps identified with volume estimates; visual audit documented

### Competitor Analysis Matrix

| Analysis Area | Data Points |
|---------------|-------------|
| Keywords | Title keywords, description frequency |
| Metadata | Character utilization, keyword density |
| Visuals | Icon style, screenshot count/style |
| Ratings | Average rating, total count, velocity |
| Reviews | Top praise, top complaints |

### Gap Analysis Template

| Opportunity Type | Example | Action |
|------------------|---------|--------|
| Keyword gap | "habit tracker" (40% coverage) | Add to keyword field |
| Feature gap | Competitor lacks widget | Highlight in screenshots |
| Visual gap | No videos in top 5 | Create app preview |
| Messaging gap | None mention "free" | Test free positioning |

---

## App Launch Workflow

Execute a structured launch for maximum initial visibility.

### Workflow: Launch App to Stores

1. Complete pre-launch preparation (4 weeks before):
   - Finalize keywords and metadata
   - Prepare all visual assets
   - Set up analytics (Firebase, Mixpanel)
   - Build press kit and media list
2. Submit for review (2 weeks before):
   - Complete all store requirements
   - Verify compliance with guidelines
   - Prepare launch communications
3. Configure post-launch systems:
   - Set up review monitoring
   - Prepare response templates
   - Configure rating prompt timing
4. Execute launch day:
   - Verify app is live in both stores
   - Announce across all channels
   - Begin review response cycle
5. Monitor initial performance (days 1-7):
   - Track download velocity hourly
   - Monitor reviews and respond within 24 hours
   - Document any issues for quick fixes
6. Conduct 7-day retrospective:
   - Compare performance to projections
   - Identify quick optimization wins
   - Plan first metadata update
7. Schedule first update (2 weeks post-launch)
8. **Validation:** App live in stores; analytics tracking; review responses within 24h; download velocity documented; first update scheduled

### Pre-Launch Checklist

| Category | Items |
|----------|-------|
| Metadata | Title, subtitle, description, keywords |
| Visual Assets | Icon, screenshots (all sizes), video |
| Compliance | Age rating, privacy policy, content rights |
| Technical | App binary, signing certificates |
| Analytics | SDK integration, event tracking |
| Marketing | Press kit, social content, email ready |

### Launch Timing Considerations

| Factor | Recommendation |
|--------|----------------|
| Day of week | Tuesday-Wednesday (avoid weekends) |
| Time of day | Morning in target market timezone |
| Seasonal | Align with relevant category seasons |
| Competition | Avoid major competitor launch dates |

See: [references/aso-best-practices.md](references/aso-best-practices.md)

---

## A/B Testing Workflow

Test metadata and visual elements to improve conversion rates.

### Workflow: Run A/B Test

1. Select test element (prioritize by impact):
   - Icon (highest impact)
   - Screenshot 1 (high impact)
   - Title (high impact)
   - Short description (medium impact)
2. Form hypothesis:
   ```
   If we [change], then [metric] will [improve/increase] by [amount]
   because [rationale].
   ```
3. Create variants:
   - Control: Current version
   - Treatment: Single variable change
4. Calculate required sample size:
   - Baseline conversion rate
   - Minimum detectable effect (usually 5%)
   - Statistical significance (95%)
5. Launch test:
   - Apple: Use Product Page Optimization
   - Android: Use Store Listing Experiments
6. Run test for minimum duration:
   - At least 7 days
   - Until statistical significance reached
7. Analyze results:
   - Compare conversion rates
   - Check statistical significance
   - Document learnings
8. **Validation:** Single variable tested; sample size sufficient; significance reached (95%); results documented; winner implemented

### A/B Test Prioritization

| Element | Conversion Impact | Test Complexity |
|---------|-------------------|-----------------|
| App Icon | 10-25% lift possible | Medium (design needed) |
| Screenshot 1 | 15-35% lift possible | Medium |
| Title | 5-15% lift possible | Low |
| Short Description | 5-10% lift possible | Low |
| Video | 10-20% lift possible | High |

### Sample Size Quick Reference

Computed with `ab_test_planner.py` for a **20% relative lift**, 80% power. Smaller lifts need far
more traffic (5% CVR at 10% lift and 95% confidence: 31,200 per variant), so run the tool with your
own baseline and minimum detectable effect: `python scripts/ab_test_planner.py --cvr 0.05 --lift 0.10`.

| Baseline CVR | Per variant (90% confidence) | Per variant (95% confidence) |
|--------------|------------------------------|------------------------------|
| 1% | 33,591 | 42,646 |
| 2% | 16,609 | 21,086 |
| 5% | 6,420 | 8,150 |
| 10% | 3,023 | 3,838 |

### Test Documentation Template

```
TEST ID: ASO-2025-001
ELEMENT: App Icon
HYPOTHESIS: A bolder color icon will increase conversion by 10%
START DATE: [Date]
END DATE: [Date]

RESULTS:
├── Control CVR: 4.2%
├── Treatment CVR: 4.8%
├── Lift: +14.3%
├── Significance: 97%
└── Decision: Implement treatment

LEARNINGS:
- Bold colors outperform muted tones in this category
- Apply to screenshot backgrounds for next test
```

---

## Before/After Examples

### Title Optimization

**Productivity App:**

| Version | Title | Analysis |
|---------|-------|----------|
| Before | "MyTasks" | No keywords, brand only (8 chars) |
| After | "MyTasks - Todo List & Planner" | Primary + secondary keywords (29 chars) |

**Fitness App:**

| Version | Title | Analysis |
|---------|-------|----------|
| Before | "FitTrack Pro" | Generic modifier (12 chars) |
| After | "FitTrack: Workout Log & Gym" | Category keywords (27 chars) |

### Subtitle Optimization (iOS)

| Version | Subtitle | Analysis |
|---------|----------|----------|
| Before | "Get Things Done" | Vague, no keywords |
| After | "Daily Task Manager & Planner" | Two keywords, benefit clear |

### Keyword Field Optimization (iOS)

**Before (Inefficient - 89 chars, 8 keywords):**
```
task manager, todo list, productivity app, daily planner, reminder app
```

**After (Optimized - 97 chars, 14 keywords):**
```
task,todo,checklist,reminder,organize,daily,planner,schedule,deadline,goals,habit,widget,sync,team
```

**Improvements:**
- Removed spaces after commas (+8 chars)
- Removed duplicates (task manager → task)
- Removed plurals (reminders → reminder)
- Removed words in title
- Added more relevant keywords

### Description Opening

**Before:**
```
MyTasks is a comprehensive task management solution designed
to help busy professionals organize their daily activities
and boost productivity.
```

**After:**
```
Forget missed deadlines. MyTasks keeps every task, reminder,
and project in one place—so you focus on doing, not remembering.
Trusted by 500,000+ professionals.
```

**Improvements:**
- Leads with user pain point
- Specific benefit (not generic "boost productivity")
- Social proof included
- Keywords natural, not stuffed

### Screenshot Caption Evolution

| Version | Caption | Issue |
|---------|---------|-------|
| Before | "Task List Feature" | Feature-focused, passive |
| Better | "Create Task Lists" | Action verb, but still feature |
| Best | "Never Miss a Deadline" | Benefit-focused, emotional |

---

## Measuring ASO Impact on Pipeline

Installs are an input, not the outcome. When the app feeds a sales or product-led funnel, report
what the store contributes downstream.

### Workflow: Connect Store Metrics to Pipeline

1. Collect one period of counts per stage: impressions, product page views, installs (store
   consoles); sign-ups, activated accounts, PQLs (product analytics); SQLs, opportunities,
   closed-won and revenue (CRM, attributed to app installs).
2. Add spend for the period (Apple Search Ads, Google App campaigns, ASO tooling) and average deal value.
3. Add the previous period to get trend flags.
4. Use the client's value ladder (stage weights relative to one sign-up, calibrated to ACV).
   Without one, the tool uses sign-up 1x and opportunity 300x and warns.
5. Run `python scripts/aso_pipeline.py --input funnel.json --json`.
6. Fix data-quality flags first: a funnel inversion (for example more sign-ups than installs)
   means attribution is broken, and optimising on it is guesswork.
7. Report cost per SQL and per opportunity, pipeline-to-spend and win rate alongside the ASO score,
   and flag "volume without pipeline" when installs grow while SQLs and opportunities do not.
8. **Validation:** at least one pipeline stage present; no unexplained inversions; value ladder
   source stated; every figure tagged with its source system.

See: [references/pipeline-metrics.md](references/pipeline-metrics.md)

---

## Tools and References

### Scripts

Paths are relative to this skill folder; call them by full path. All tools: `--help`, `--demo`, `--input FILE|-`, `--json`;
exit 0 ok, 1 ok with warnings, 2 invalid input. Standard library only, no network calls.

| Script | Purpose | Usage |
|--------|---------|-------|
| [keyword_analyzer.py](scripts/keyword_analyzer.py) | Score keywords by volume, competition and relevance; keyword density | `python scripts/keyword_analyzer.py --input keywords.json --json` |
| [metadata_optimizer.py](scripts/metadata_optimizer.py) | Generate title/description/keyword-field options; validate character limits | `python scripts/metadata_optimizer.py --platform ios --title "TaskFlow - Task Manager"` |
| [competitor_analyzer.py](scripts/competitor_analyzer.py) | Compare competitor listings; keyword and rating gaps vs your app | `python scripts/competitor_analyzer.py --input competitors.json --json` |
| [aso_scorer.py](scripts/aso_scorer.py) | Overall 0-100 ASO health score with prioritised actions | `python scripts/aso_scorer.py --input listing_metrics.json --json` |
| [ab_test_planner.py](scripts/ab_test_planner.py) | Test design, sample size and duration; result significance | `python scripts/ab_test_planner.py --cvr 0.05 --lift 0.10` |
| [review_analyzer.py](scripts/review_analyzer.py) | Review sentiment, themes, issues, feature requests, reply templates | `python scripts/review_analyzer.py --input reviews.json --json` |
| [launch_checklist.py](scripts/launch_checklist.py) | Launch checklists, timeline, timing, compliance, update plan | `python scripts/launch_checklist.py --platform ios --app-name TaskFlow --launch-date 2027-02-02` |
| [localization_helper.py](scripts/localization_helper.py) | Market prioritisation and localisation ROI | `python scripts/localization_helper.py --downloads 10000 --locales de-DE,ja-JP --cost 6000` |
| [aso_pipeline.py](scripts/aso_pipeline.py) | Store funnel to SQLs, opportunities and revenue; value ladder; trend flags | `python scripts/aso_pipeline.py --input funnel.json --json` |

Worked input/output pairs for every tool are in [examples/](examples/); tests are in
[scripts/tests/](scripts/tests/).

### References

| Document | Content |
|----------|---------|
| [platform-requirements.md](references/platform-requirements.md) | iOS and Android metadata specs, visual asset requirements |
| [aso-best-practices.md](references/aso-best-practices.md) | Optimization strategies, rating management, launch tactics |
| [keyword-research-guide.md](references/keyword-research-guide.md) | Research methodology, evaluation framework, tracking |
| [pipeline-metrics.md](references/pipeline-metrics.md) | Funnel stages, value ladder, flags and data sources for `aso_pipeline.py` |

### Assets

| Template | Purpose |
|----------|---------|
| [aso-audit-template.md](assets/aso-audit-template.md) | Structured audit checklist for app store listings |

---

## Platform Notes

| Platform / Constraint | Behavior / Impact |
|-----------------------|-------------------|
| iOS keyword changes | Require app submission |
| iOS promotional text | Editable without an app update |
| Android metadata changes | Index in 1-2 hours |
| Android keyword field | None — use description instead |
| Keyword volume data | Estimates only; no official source |
| Competitor data | Public listings only |
| Store data access | Scripts never call store APIs; work from exports or pasted data |

**When not to use this skill:** web apps (use web SEO), enterprise/internal apps, TestFlight-only betas, or paid advertising strategy.

---

## Related Skills

This skill is self-contained. No other GrowthSpree library skill is required; link related skills
here as they are added to the library (for example copywriting, paid acquisition, go-to-market).

## Proactive Triggers

- **No keyword optimization in title** → App title is the #1 ranking factor. Include top keyword.
- **Screenshots don't show value** → Screenshots should tell a story, not show UI.
- **No ratings strategy** → Below 4.0 stars kills conversion. Implement in-app rating prompts.
- **Description keyword-stuffed** → Natural language with keywords beats keyword stuffing.

## Output Artifacts

| When you ask for... | You get... |
|---------------------|------------|
| "ASO audit" | Full app store listing audit with prioritized fixes |
| "Keyword research" | Keyword list with search volume and difficulty scores |
| "Optimize my listing" | Rewritten title, subtitle, description, keyword field |
| "What is ASO doing for pipeline?" | Funnel table from impressions to closed-won, cost per SQL/opportunity, flags |

## Communication

All output passes quality verification:
- Self-verify: source attribution, assumption audit, confidence scoring
- Output format: Bottom Line → What (with confidence) → Why → How to Act
- Results only. Every finding tagged: 🟢 verified, 🟡 medium, 🔴 assumed.
