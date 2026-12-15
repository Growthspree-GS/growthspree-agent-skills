<!-- GrowthSpree agent-skills library: app-store-optimization. Original GrowthSpree file (2026). See ../LICENSE. -->
# Pipeline Metrics Reference (`aso_pipeline.py`)

How to connect app-store performance to the outcomes sales and finance care about, using
`scripts/aso_pipeline.py`.

## Table of Contents

- [Why measure past installs](#why-measure-past-installs)
- [Funnel stages and data sources](#funnel-stages-and-data-sources)
- [Value ladder](#value-ladder)
- [Outputs](#outputs)
- [Flags and what to do](#flags-and-what-to-do)
- [Input template](#input-template)

## Why measure past installs

An ASO change can raise installs while bringing in users who never activate or buy. Ranking for
broad, low-intent keywords is the usual cause. Measuring each stage down to closed-won shows
whether the store is producing customers or just downloads.

## Funnel stages and data sources

All stages are optional; supply at least two. Conversion is measured against the previous stage
that has data, so gaps in the middle are tolerated.

| Key | Stage | Typical source |
|-----|-------|----------------|
| `impressions` | Store impressions | App Store Connect (App Analytics), Google Play Console (Store listing acquisition) |
| `product_page_views` | Product page views | App Store Connect, Play Console |
| `installs` | Installs / first opens | App Store Connect, Play Console, MMP (AppsFlyer, Adjust, Branch) |
| `signups` | Accounts created | Product analytics (Amplitude, Mixpanel, PostHog) or backend |
| `activated` | Accounts reaching the activation event | Product analytics |
| `pqls` | Product-qualified leads | Product analytics / CRM |
| `sqls` | Sales-qualified leads | CRM (HubSpot, Salesforce) |
| `opportunities` | Sales-accepted opportunities | CRM |
| `closed_won` | Closed-won deals | CRM |

Attribute CRM stages to the app with campaign links (App Store Connect campaign tokens, Google Play
install referrer / UTM), an MMP, or a "signed up via app" property on the contact.

Other inputs: `spend` (paid store spend plus ASO tooling for the period), `average_deal_value`,
`closed_won_revenue`, `currency`, `period`, and `previous` (same stage keys for the prior period).

## Value ladder

The value ladder gives each stage a weight relative to one sign-up, so stages can be compared and
summed into a single number for bidding or reporting:

```json
"value_ladder": {"signups": 1, "activated": 4, "pqls": 25, "sqls": 100, "opportunities": 300},
"signup_unit_value": 20
```

- Calibrate weights to the client's ACV and historical stage-to-close rates; revisit them each quarter.
- If `value_ladder` is omitted, the tool uses sign-up 1x and opportunity 300x and raises a warning.
- `signup_unit_value` converts weighted units into currency (`weighted_value`).

## Outputs

| Section | Contents |
|---------|----------|
| `stages` | Count, conversion from previous measured stage, conversion from top of funnel, cost per stage |
| `pipeline` | SQLs, opportunities, closed-won, pipeline value (opportunities × average deal value), revenue, win rate, install-to-SQL rate |
| `efficiency` | Cost per install / sign-up / SQL / opportunity / closed-won, pipeline-to-spend, revenue-to-spend |
| `value_ladder` | Weights used, per-stage contributions, weighted units and value |
| `trend` | Period-over-period change per stage (needs `previous`) |

## Flags and what to do

Flags are returned as warnings, and the tool exits with code 1.

| Flag | Meaning | Action |
|------|---------|--------|
| Funnel inversion | A stage is larger than the stage before it | Fix attribution first (web vs app sign-ups, duplicate events, missing install tracking) |
| No pipeline stages | Only store or product stages supplied | Connect store attribution to the CRM before judging ASO on business impact |
| Volume without pipeline | Store stages grew 10%+ while SQLs/opportunities/closed-won stayed within 2% or fell | Review keyword intent and listing messaging; qualify, don't just attract |
| Installs fell 10%+ | Period-over-period install drop | Check rankings, featuring, recent metadata or creative changes |
| Default value ladder | No client weights supplied | Agree and record a calibrated ladder |
| No spend | Cost metrics omitted | Add spend for the period |

## Input template

See [../examples/aso_pipeline.input.json](../examples/aso_pipeline.input.json) for a complete
example and [../examples/aso_pipeline.output.json](../examples/aso_pipeline.output.json) for its
output.
