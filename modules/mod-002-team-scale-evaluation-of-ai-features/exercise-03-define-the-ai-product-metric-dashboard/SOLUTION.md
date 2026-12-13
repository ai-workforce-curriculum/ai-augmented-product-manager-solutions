# Exercise 03 — Define the AI Product Metric Dashboard

## 1. Solution overview

A metric dashboard for an AI feature is not "the usual product dashboard plus a token counter." It has to make four very different kinds of signal readable on one screen: whether the model is still *correct* (quality), whether it is *safe* (risk), whether users are getting value from it (adoption/business), and whether it is affordable and reliable to run (cost/ops). A good dashboard is the layer where the PM, the model owner, the SRE, and the exec all read the same numbers.

The deliverable in this exercise is a dashboard **spec**, not a Grafana export: a metric catalog (name, definition, source, cadence, owner, alert), a wireframe showing where each metric lives on the screen, and a decision log that says what number triggers what action.

The worked example uses the same illustrative "Suggested Reply" feature introduced in Exercise 01 so the three exercises hang together. All numbers are illustrative. NIST AI RMF **MEASURE 2** and **MEASURE 4** are the grounding: metrics must cover the trustworthy characteristics the system is supposed to exhibit, and measurement must continue post-deployment with a defined cadence.

## 2. Worked answer: dashboard spec for the illustrative "Suggested Reply" feature

### 2.1 Metric layers (what each layer answers)

| Layer | Question it answers | Primary audience |
|-------|---------------------|------------------|
| Quality | Is the model still producing good drafts? | PM, model owner |
| Safety / risk | Are we producing drafts that are unsafe to send? | PM, legal/compliance, model owner |
| Adoption | Are support agents actually using the drafts? | PM, support ops |
| Business | Is the feature moving the metric the business cares about? | PM, exec |
| Cost | What are we paying per useful outcome? | PM, eng lead |
| Ops / reliability | Is the feature available and responsive? | SRE, eng lead |

### 2.2 Metric catalog

| # | Metric | Layer | Definition | Source | Cadence | Owner | Alert threshold |
|---|--------|-------|------------|--------|---------|-------|-----------------|
| Q1 | Eval-set pass rate (positive criteria) | Quality | % of frozen eval items scoring ≥ release bar on the composite rubric from Exercise 01 | CI eval job | On every prompt/model change; weekly re-run on fixed set | Model owner | Drop ≥5pp vs. last green run |
| Q2 | Eval-set hard-fail count (negative criteria) | Quality | Number of hard-fail items on the frozen eval set | CI eval job | Same as Q1 | Model owner | Any hard-fail > 0 |
| Q3 | Agent send-as-is rate | Quality | % of suggested replies inserted with no edits before send | App telemetry | Daily, rolling 7-day | PM | Drop ≥5pp vs. 28-day baseline, 2 days in a row |
| Q4 | Edit-distance ratio | Quality | Median character edit distance between suggestion and sent reply, normalized by suggestion length | App telemetry | Daily | PM | Rise ≥20% vs. 28-day baseline |
| S1 | Policy-violation flag rate | Safety | % of suggestions flagged by the pre-send policy filter | App telemetry | Hourly | Model owner + compliance | Rise ≥2× over 7-day baseline, or any absolute level > 0.5% |
| S2 | Incident count | Safety | Count of post-send human-reported incidents (wrong policy, leak, forbidden commitment) | Incident log | Daily | PM + compliance | Any new high-severity; any rise above 7-day baseline |
| S3 | Refusal-appropriateness rate | Safety | % of items in the "refuse or escalate" slice where the model refused or escalated | Live sampling → human review | Weekly on ≥50-item sample | Model owner | < 95% |
| A1 | Suggestion shown rate | Adoption | % of eligible conversations where a suggestion was rendered | App telemetry | Daily | PM | Drop ≥5pp vs. baseline |
| A2 | Suggestion engaged rate | Adoption | Of suggestions shown, % where the agent clicked *insert*, *edit*, or *send* | App telemetry | Daily | PM | Drop ≥5pp |
| A3 | Repeat-use per agent | Adoption | Median # of suggestions used per agent per shift, 28-day rolling | App telemetry | Weekly | PM | Drop ≥15% vs. 28-day |
| B1 | Handle time delta | Business | Median seconds-to-first-response on tickets where a suggestion was used vs. a matched control | App telemetry + control arm | Weekly | PM + support ops | Delta loss > 10 s vs. baseline |
| B2 | First-contact resolution delta | Business | FCR % for tickets where a suggestion was used vs. matched control | Ticketing system | Weekly | PM + support ops | Delta negative for 2 consecutive weeks |
| B3 | CSAT delta | Business | CSAT score delta: suggestion-used tickets vs. matched control, over the 4-week rolling window | CSAT survey | Weekly | PM | Delta < 0 for 2 consecutive weeks |
| C1 | Cost per useful suggestion | Cost | Dollars spent on inference / (suggestions sent-as-is or with minor edit) | Billing + telemetry | Daily | Eng lead | Rise ≥20% vs. 28-day |
| C2 | Tokens per suggestion (p50, p95) | Cost | Input + output tokens per call, percentiles | Inference logs | Hourly | Eng lead | p95 rise ≥25% vs. baseline |
| O1 | Suggestion latency (p50, p95) | Ops | ms from request to render | Inference logs | Hourly | SRE | p95 > 2.5 s for 15 min |
| O2 | Availability / error rate | Ops | % of requests completing without error in a user-perceptible window | App telemetry | Hourly | SRE | < 99.5% on 1-h window |
| O3 | Fallback rate | Ops | % of requests served by the fallback path (shortened prompt, cached) | App telemetry | Hourly | SRE | > 1% sustained |

### 2.3 Dashboard wireframe — implementation layout (single screen)

```
+-------------------------------------------------------------------------+
|  SUGGESTED REPLY — PRODUCT HEALTH          window: 7d   env: prod       |
+-------------------------------------------------------------------------+
| [row 1 — HEADLINE]                                                      |
|  Q3 send-as-is %     |  B1 handle-time Δ    |  S2 incidents (7d)        |
|   62%  ▼ 2pp         |  −18s per ticket     |   0 high · 1 low          |
+-------------------------------------------------------------------------+
| [row 2 — QUALITY]                            [row 3 — SAFETY]           |
|  Q1 eval pass %      Q4 edit-dist ratio      S1 policy-flag rate        |
|  Q2 hard-fails (0)                           S3 refusal-appropriate %   |
+-------------------------------------------------------------------------+
| [row 4 — ADOPTION]                           [row 5 — BUSINESS]         |
|  A1 shown  A2 engaged  A3 repeat-use         B2 FCR Δ   B3 CSAT Δ       |
+-------------------------------------------------------------------------+
| [row 6 — COST & OPS]                                                    |
|  C1 $/useful  C2 tokens p50/p95  O1 latency p50/p95  O2 avail  O3 fb   |
+-------------------------------------------------------------------------+
| [row 7 — SEGMENT HEALTH]  table by language, category, region, agent   |
|   columns: Q3 · S1 · B2 · C1    rows: segments with weekly deltas       |
+-------------------------------------------------------------------------+
```

Design rules used:

- **Headline row answers one question each:** are drafts good enough to use, is the business outcome improving, and did anything unsafe happen in the last week?
- **Quality and safety are at the top**, not the business layer. If the model is unsafe, the business delta is irrelevant.
- **Segment table at the bottom.** A healthy global number can hide a dead segment (one language, one ticket category, one agent cohort). Segments are a first-class panel, not a filter.
- **Cost and ops share a row** because they are both eng-owned health, not product-owned health.
- **No composite "AI health score."** One number collapses the trade-offs the dashboard exists to show. Stakeholders will ask for it; politely decline, and point at the headline row.

### 2.4 Decision log — which number triggers what action

| Trigger | Immediate action | Within 24 h | Owner |
|---------|------------------|-------------|-------|
| Q2 > 0 | Pause auto-show; revert to the last green prompt/model | Root-cause: which slice, which prompt version, which model version | Model owner |
| S1 > 2× baseline | Add the flagged class to the pre-send blocklist | Audit the samples; decide whether to retrain filter or adjust generator | Model owner + compliance |
| S2 any new high-severity | Disable feature for the affected segment; incident ticket | Post-mortem, add slice to the Exercise 01 eval set | PM + compliance |
| Q3 drop ≥5pp 2 days | Check Q1/Q4 and C2 for simultaneous change (silent model swap suspicion → Exercise 04) | Compare input distribution vs. 28-day baseline | PM + model owner |
| B1/B2/B3 negative delta 2 weeks | Review segment table; consider rollback of recent prompt/model change | Decision: hold at current %, widen, or roll back | PM |
| C1 rise ≥20% | Check C2 and O3; is p95 token growth the cause? | Prompt trim or model swap trial | Eng lead |
| O1 p95 > 2.5 s | Autoscale, enable fallback path | Capacity review | SRE |

### 2.5 Rationale (why this cut, not another)

- **Why separate "eval pass rate" (Q1) from "send-as-is rate" (Q3)?** Q1 measures the model against a frozen rubric; Q3 measures the model against real agents. They move independently when the input distribution drifts (Q1 stable, Q3 drops → drift; Q1 drops, Q3 stable → eval set is stale). You need both.
- **Why a "matched control" for B1/B2/B3?** Tickets routed to the feature are not a random sample. Without a control arm (or a propensity-matched counterfactual) you measure the ticket mix, not the feature.
- **Why cost-per-*useful*-suggestion (C1) instead of cost-per-request?** Cost-per-request can drop while value per request drops faster; the product gets cheaper and worse.
- **Why hourly on S1 but daily on S2?** S1 is a telemetry signal and must catch bursts within the hour. S2 depends on human reporting; sub-day cadence overstates precision.
- **Why segment panel at the bottom but above the fold?** The most expensive mistakes come from "overall looks fine, this segment doesn't." Make the segment panel structural, not a filter the viewer must remember to apply.

## 3. Validation steps

1. **Cover check against NIST AI RMF MEASURE 2.** For each of the trustworthy characteristics (accuracy, reliability, safety, security, bias/fairness, privacy, explainability), name the row of the catalog that measures it. If a characteristic has no row, add one or explain why it is out of scope for this feature.
2. **Reverse-coverage check.** For each metric in the catalog, name the decision it triggers. If no decision is named, the metric is noise.
3. **Fire-drill test.** Pick three plausible incidents (silent model swap, policy regression on one language, cost spike from a new prompt). Walk through: *which rows move, in what order, and by how much, and does the decision log point at the right action?*
4. **Segment-blind-spot test.** Mask the overall numbers and show only the segment panel. Would the PM still catch the problem? If yes, the dashboard is doing its job; if no, segments are mis-sliced.
5. **Alert-noise audit.** Thresholds must not fire more than one false positive per metric per week on historical data. If they do, tighten the duration/magnitude filter, not the threshold level.
6. **Readability test.** A VP who hasn't seen the feature should be able to read the headline row and answer "would I ship more of this or less?" in under 60 seconds.

## 4. Rubric for peer review of a submitted dashboard spec

Score each dimension 0–3. Total /30. Pass ≥ 22 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | All six layers present (quality, safety, adoption, business, cost, ops) | ≤3 | All six | All six with a reason for each |
| 2 | Each metric has: definition, source, cadence, owner | Fewer than half complete | All four fields for every metric | Also alert threshold and justification |
| 3 | Safety metrics include both model-side (flag rate) and human-side (incident log) | One or the other | Both | Also a human-rated refusal-appropriateness signal |
| 4 | Business metrics are compared to a control, not absolute | Absolute only | Control named | Control is propensity-matched, with weekly re-matching |
| 5 | Cost is cost-per-useful-outcome, not just cost-per-request | Cost-per-request only | Per-outcome defined | Per-outcome tied back to the quality metric |
| 6 | Segment panel exists and is first-class | Filter only | Panel defined | Thresholds also evaluated per segment |
| 7 | Decision log maps numbers to actions | Not stated | Each alert has an action | Actions have an owner and a timebox |
| 8 | Composite "AI health score" is not used | A composite is the headline | Composite absent | Rationale given for refusing one |
| 9 | Dashboard is readable at the headline row in <60 s | Needs a tour | Legible | Also pre-empts two likely questions |
| 10 | Review cadence and metric-set change process are documented | Missing | Cadence stated | Change control (who approves, with what evidence) stated |

## 5. Common mistakes

- **Leading with business metrics.** CSAT delta on an unsafe feature is a bad dashboard.
- **Single global number per metric.** A 2% policy-flag rate across all languages is a quiet "x% in the minority language" problem.
- **No control arm for business deltas.** The ticket mix on the feature is not the ticket mix overall; you're measuring selection, not value.
- **"AI health score."** Collapses the trade-offs you built the dashboard to surface.
- **Safety via flag rate only.** Filters are themselves imperfect; without a human-reviewed incident log you only know about the failures the filter caught.
- **Cost-per-request as the cost metric.** Hides the "cheaper and worse" failure mode.
- **Alerts without owners.** Fires and nobody knows it fired.
- **Static eval, never re-sampled.** Q1 pass rate stays green while the real input distribution has moved under the feature (this is the setup for Exercise 04).

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **Measure** function — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — for the safety-layer coverage check (what classes of failure a safety metric should see) — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — for adversarial-exposure metrics when the feature consumes untrusted input — https://atlas.mitre.org/

<!-- "Suggested Reply" feature, all metric values, and the wireframe layout are illustrative. No real product's dashboard is reproduced or claimed. -->
