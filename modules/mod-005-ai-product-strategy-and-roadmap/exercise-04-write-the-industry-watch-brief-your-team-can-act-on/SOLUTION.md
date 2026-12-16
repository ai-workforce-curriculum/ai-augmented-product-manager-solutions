# Exercise 04 — Write the Industry-Watch Brief Your Team Can Act On

## 1. Solution overview

AI news is a firehose. PMs default to one of two bad behaviors: ignore it (and ship into obsolete assumptions), or forward every item (and exhaust the team's attention budget). The industry-watch brief is the explicit filter between those failure modes. Done right, it is the smallest artifact that lets a team *act differently next week* based on what moved in the field this week.

The brief is a weekly, one-page document with a hard structural budget — three action items, five watch items, one buried-lede item, one small change log. The budget is not a style preference; it is the mechanism. A brief that routinely runs seven action items has lost signal. A brief with no buried-lede section is a news digest, not a filter.

The brief solves three problems at once:

1. **Signal-to-noise for the team.** Three action items are a reading cost small enough that an engineer, a designer, and a user researcher will all actually read it.
2. **Memory for the strategist.** The watch list is the strategist's working set — "things I am tracking but have not yet acted on." The change log makes that set auditable.
3. **Honesty about what the team is *not* doing.** The buried-lede section is where the PM states, in writing, one thing the industry is reacting to that the team is deliberately ignoring, and why. This is the single most strategic sentence in the brief.

Grounding. NIST AI RMF **MANAGE 4** (risks are prioritized, responded to, and managed post-deployment) is the lens that makes an industry item a "re-open a closed risk" trigger. **MEASURE 4** (measurement approaches updated as the system evolves) is the lens that makes a vendor benchmark release a "re-score our build-vs-buy matrix" trigger. **GOVERN 1.3** (processes to define risk tolerance) is what the action threshold operationalizes — without it, "that seems important" is not a decision. OWASP ML Top 10 and MITRE ATLAS appear as *reading-diet feeders* (both ship meaningful revisions and tactic additions that the brief should notice) and as *rationale frames* when an item is a security-relevant news item.

## 2. Worked answer and implementation

### 2.1 The one-page template

Hold to this structure every week. Cut rather than extend; a brief that outgrows one page has lost the filter.

```
Industry-Watch Brief — <Team name> — Week of <YYYY-MM-DD>
Author: <PM name>

────────────────────────────────────────────────────────────────────────
Action items (exactly 3)

A1. Headline (one sentence, specific — "X released Y" / "Z changed W")
    So what for us (1 short paragraph, tied to a current bet / capability
    / autonomy rung from this team's strategy memo)
    Action: <owner> <verb> <object> by <date>  OR  Monitor until <condition>
    Source: <official project / standard / primary doc link>

A2. … (same shape)
A3. … (same shape)

────────────────────────────────────────────────────────────────────────
Watch list (max 5)

W1. <one-line description> — first noticed <date> — threshold condition
W2. …
W3. …
W4. …
W5. …

────────────────────────────────────────────────────────────────────────
Buried-lede

One item the industry is reacting to that we are deliberately not acting
on, with the one-sentence reason. If none, write "None this week — see §2.5."

────────────────────────────────────────────────────────────────────────
Change log (last 4 weeks)

- <date> Added to watch list: <item>  (reason)
- <date> Promoted to action: <item>  (reason)
- <date> Dropped from watch list: <item>  (reason — usually "stale, no
  threshold condition met in N weeks")
- <date> Closed action: <item>  (resolution)
```

Three structural rules the template enforces:

- **Three action items, not "three or four."** When a fourth candidate appears, one of the existing three must be demoted to the watch list in the same brief. Attention does not expand under pressure.
- **Every watch item has a threshold condition.** "W2. Vendor X's new model — if it beats our drafter eval by ≥5% on our held-out set, promote." Without a threshold, the item stays on the list forever.
- **Change log is at the bottom and short.** Four bullets maximum. The change log exists so last month's "action" items are visible and can be pressure-tested in retro.

### 2.2 The action threshold — precise, four gates

An item crosses from the field at large into the team's action queue only if it does one of the following. If it does none, it stays on the watch list or is dropped.

| Gate | What it asks | Grounding |
|---|---|---|
| **G1 — Moves a scored axis on our build-vs-buy matrix** | A new vendor benchmark, a new pricing structure, a new data-path commitment from a vendor — would any of these change a cell score on our active build-vs-buy decisions (see exercise-03)? | NIST AI RMF **MEASURE 4.1** |
| **G2 — Changes an eval success criterion** | A new eval technique, a published benchmark, or a public regression on a model we use — would any of these make us tighten or loosen a current bet's offline or online criterion (see exercise-02)? | NIST AI RMF **MEASURE 2.3**, **MEASURE 4.1** |
| **G3 — Moves a feature's position on the autonomy continuum** | A new capability (e.g., a provider ships a well-eval'd tool-calling behavior) or a new policy (e.g., a regulator restricts delegated agents in sector X) — would either change where our feature should live, or whether an upcoming rung move is safe (see exercise-01)? | NIST AI RMF **GOVERN 1.7**, **MANAGE 2.4** |
| **G4 — Re-opens a closed risk** | A new OWASP ML Top 10 revision, a new MITRE ATLAS tactic, a disclosed vendor incident — would any of these invalidate a mitigation we had marked as handled? | NIST AI RMF **MANAGE 4**; OWASP ML Top 10; MITRE ATLAS |

Items on the watch list are *proto-G1..G4* — things that could cross a gate but have not yet. The threshold condition for each watch item names the specific gate.

What the threshold explicitly *excludes*:

- **"Interesting."** Interesting is a reading-list quality, not an action threshold.
- **"Impressive demo."** Demos fail gate G2 because they rarely come with an eval against our corpus.
- **"The CEO forwarded it."** If the CEO forwarded it, it still has to pass a gate. If it does not, the brief says so, politely.

### 2.3 Worked example — Industry-Watch Brief, AI Ticket Drafter team, Week of 2026-12-15 (fully illustrative)

```
Industry-Watch Brief — AI Ticket Drafter team — Week of 2026-12-15
Author: <PM name>

────────────────────────────────────────────────────────────────────────
Action items (3)

A1. NIST AI RMF releases a revised MANAGE profile emphasizing post-
    deployment regression detection for agentic systems.
    So what for us: our bet C (Support Thread Triage Agent) has an
    online criterion (6-week shadow + kill-switch drill); MANAGE 4
    language in the revision tightens expectations around *continuous*
    regression monitoring rather than point-in-time canaries. Our
    current session-level eval runs weekly, which is lighter than the
    revision implies. (Illustrative; gates G2 + G4.)
    Action: <eval owner> drafts an update to bet C's online criterion
    adding a continuous 24h rolling regression window, by 2026-12-22.
    Source: nist.gov/itl/ai-risk-management-framework

A2. OWASP Machine Learning Security Top 10 adds a worked example to
    ML06 (AI Supply Chain Attacks) covering silent model-version
    rotation by a hosted provider.
    So what for us: the build-vs-buy memo for PII redaction (exercise-
    03) is build-sided, but the memo's contingency contemplates a thin-
    vendor wrapper later. The ML06 worked example gives us concrete
    contract clauses to require in the dark buy-plan. (Illustrative;
    gate G1.)
    Action: <PM> + <Legal> update the dark buy-plan vendor-eval section
    with an "SLA for model-version change notification" clause, by
    2026-12-29.
    Source: owasp.org/www-project-machine-learning-security-top-10/

A3. MITRE ATLAS publishes a new tactic in the AML.T005x range covering
    LLM tool-chain compromise via a poisoned context-source.
    So what for us: bet C reads `#support`, which is open to any
    employee. Our red-team corpus covers prompt injection in the thread
    body but did not include the case of a poisoned linked runbook. The
    new tactic implies a corpus expansion before C's offline eval.
    (Illustrative; gates G3 + G4.)
    Action: <sec partner> + <eval owner> add 10 poisoned-linked-source
    probes to the bet C red-team by 2027-01-09; re-run the offline red-
    team gate afterward.
    Source: atlas.mitre.org

────────────────────────────────────────────────────────────────────────
Watch list (5)

W1. A new rolling-input summarization benchmark proposed in two
    academic papers; threshold = if a commonly cited benchmark emerges
    with ≥3 independent reimplementations, re-score bet B's eval
    harness decision. First noticed 2026-11-24. (Illustrative.)

W2. Hosted model latency floor dropping for small-context prompts;
    threshold = if p95 for our prompt shape drops below 400 ms in the
    major hosted providers we use, re-open bet A's online latency
    budget for inline UI. First noticed 2026-11-10. (Illustrative.)

W3. Regulatory activity in the EU around delegated-agent audit logs;
    threshold = draft text emerges with a specific logging standard,
    then compare to our rung-4 audit log for bet C. First noticed
    2026-10-28. (Illustrative.)

W4. Vendor consolidation among PII-redaction providers; threshold = if
    one of the two candidates in our dark buy-plan is acquired, we
    update the buy-plan, do not promote to action unless it is the
    active vendor we are watching. First noticed 2026-11-03.
    (Illustrative.)

W5. A new NIST AI RMF crosswalk to a non-US framework; threshold =
    publication of the crosswalk with explicit MEASURE / MANAGE
    mappings, then re-check our current gate language. First noticed
    2026-12-01. (Illustrative.)

────────────────────────────────────────────────────────────────────────
Buried-lede

A consumer-facing agent demo from a well-funded startup got significant
press this week; the demo appears to run autonomously on open-ended
browsing tasks. We are deliberately not acting on it. Reason: our
autonomy roadmap (exercise-01) has bet C arriving at rung 4 this
horizon; jumping to an open-ended browsing agent would be a two-rung
move on a surface we do not own (the web), would fail gate G3 on
blast-radius review, and would come at the cost of bet A. Revisit if
the demo is paired with a published eval against a task distribution
that overlaps ours.

────────────────────────────────────────────────────────────────────────
Change log (last 4 weeks)

- 2026-11-24 Added to watch list: new rolling-input summarization
  benchmark (W1) — proto-gate G2 for bet B.
- 2026-12-01 Promoted to action, now closed: OWASP ML Top 10 clarified
  ML02 (data-poisoning) threat model — updated bet C red-team on
  2026-12-05; see A3 last week.
- 2026-12-01 Dropped from watch list: "rumored vendor pricing change"
  — threshold condition unmet in 6 weeks; speculative source.
- 2026-12-10 Closed action: added plus-aliased-email case to the
  PII-redaction library (follow-up from the 2026-11-19 brief).
```

Three features of the worked example worth calling out for teachers:

- Each action item closes with a **date and an owner**. "Monitor" is also a valid action, but it still has an owner and a condition.
- Each action item names **which gate(s)** it passed. This is not pedantry; it is how next week's brief avoids re-arguing whether an item was action-worthy.
- The buried-lede is the longest single paragraph in the brief. That is correct. *Not* acting is strategy work, and the reasoning has to survive the three-months-later test.

### 2.4 Reading diet — what feeds the brief

Keep the diet small, bounded, and biased toward primary sources. The brief's credibility is set by what feeds it, not by its length.

| Source class | Examples | Cadence | Why |
|---|---|---|---|
| **Official standards bodies** | NIST AI RMF revisions and crosswalks; ISO/IEC 42001 publications; sector regulators (financial, healthcare) where relevant | Monthly check; alerts on release | Standards changes are *always* at least watch-list material; they often meet gate G4 directly |
| **Project releases** | OWASP Machine Learning Security Top 10 revisions; MITRE ATLAS tactic additions | On-release (both projects are versioned) | Security surface changes are gate G4 by definition; a new tactic without a mitigation is a stop-work item |
| **Primary research** | Small number (1–2) of venue proceedings per year read in the first month of each quarter; a small set of research groups whose work has repeatedly held up | Quarterly deep-read | Primary sources decay less quickly than press. Choose by whether past work predicted this quarter |
| **Single aggregator** | One newsletter *or* one mailing list, not three | Weekly skim, 15 minutes | Aggregators are triage; they are not the reading. If an item here matters, trace it to a primary source before adding to the brief |
| **Team telemetry** | Our own eval dashboards, our own support tickets, the drafter's edit-distance distribution | Continuous (dashboards) | Internal signal is often the first mover; a drift in the drafter's acceptance rate is a G2 trigger before any external news is |

Explicitly rejected as *primary* sources:

- **Social media timelines.** Fine as a weak-signal radar, not fine as a citation. Nothing enters the brief as an action item sourced only to a timeline post.
- **Vendor marketing material.** Fine as a news flag, not fine as the reason an action item passes G1 or G2. Vendor material becomes a source *after* the vendor publishes a benchmark or the team runs one.
- **Industry analyst reports behind a paywall we read once a quarter.** Fine as a backdrop, not fine as a primary feed; they lag the primary sources by a known amount.

A brief grounded in this diet can defend any action item with a URL that would survive a security review. A brief grounded in a Twitter screenshot cannot.

### 2.5 "None this week" is a legitimate — and strong — outcome

Many weeks nothing from the field actually crosses a gate. The correct response is to write "None this week" on the action-items section, keep the watch list and change log, and move on. Teams that force three action items every week produce increasingly thin "actions" and burn the team's trust in the brief.

Rule of thumb: aim for action items on ~70% of weeks; a 10-week stretch with no "None this week" entry is a sign the gates are too loose. A 10-week stretch with only one action is a sign the gates are too tight.

### 2.6 How the brief couples to the rest of the strategy module

The brief is not standalone; it is the *weekly maintenance* of the artifacts the rest of the module produces.

- Exercise 01's **continuum map** is the lens for gate G3.
- Exercise 02's **bet eval criteria** are what gate G2 adjusts.
- Exercise 03's **build-vs-buy matrix** is what gate G1 re-scores against.
- Exercise 04 (this one) is the loop that keeps all three current.

A team that runs the module's other exercises once and never maintains them has done a pre-mortem, not a strategy. The brief is how strategy is a live document.

## 3. Validation steps

1. **The Monday-morning test.** Hand this week's brief to the engineering lead on a Monday morning. Ask: "If you took no other input this week, could you act on this?" If the answer is yes, the brief did its job. If the answer is "I'd need more context," the so-what paragraphs are too short.
2. **The three-month test.** Pull last quarter's briefs. For each action item, check whether the action was actually completed and whether the reasoning held up. An uncompleted action with a stale deadline is a credibility hit for every future brief; close it or extend it in a change-log entry.
3. **The watch-list garbage-collection audit.** Any watch-list item older than 8 weeks without a threshold hit is either dropped (with a change-log entry) or promoted to a formal "monitor" action. Items that quietly linger are the smell.
4. **The buried-lede honesty test.** The first time the buried-lede is left blank for a reason other than "no candidate this week," the brief has failed the exercise. Dishonest omissions are the first way a brief loses value; buried-lede is where the author promises not to.
5. **Primary-source audit.** Pick a random action item. The cited source must be official / primary, not an aggregator's summary. If it is a summary, replace it; summaries change.
6. **The Monday-morning stand-up alignment check.** The three action items should be reflected in the team's next stand-up without the PM re-explaining them. If not, the so-what paragraphs did not do their work.
7. **Attention-budget check.** Time how long the brief takes to read. If it takes more than 5 minutes, it is too long; cut until it fits. If it takes less than 1 minute, the so-what paragraphs are too thin.
8. **Reading-diet audit.** Every six months, check which sources produced the year's action items. Sources that produced zero action items for a year are candidates to drop from the diet; aggregator subscriptions that doubled without producing primary-grade signal should go.
9. **Coupling check.** Each quarter, verify that the brief's action items have touched exercise 01, 02, and 03 artifacts at least once each. If exercise 02's eval criteria have not been visited in a quarter, the brief is drifting into a general news digest.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Exactly three action items (not more, not fewer) | Variable count; often >3 | Three action items; a would-be fourth is demoted in the same brief | Rule is defended in the memo; a "None this week" is written when the gates do not fire |
| 2 | Every action item has an owner and a date | "Someone should look" | Owner + date per item | Date is tied to a downstream artifact (eval update, matrix re-score, roadmap gate) |
| 3 | So-what paragraph ties to a current bet / matrix / rung | "This matters" | Explicit tie to one of the module's artifacts | Names which gate(s) G1–G4 the item passed |
| 4 | Buried-lede section is honest and present | Missing or hedged | A genuine "we are not acting on X, because ____" | The buried-lede paragraph is the longest and most strategic in the brief |
| 5 | Watch list is managed (bounded + ages out) | Grows forever; no thresholds | Max five items, each with a threshold condition | Watch items reference specific gates; stale items dropped in the change log |
| 6 | Sources are official / primary | Social media or vendor blogs as primary | Primary sources (NIST, OWASP, MITRE, direct vendor benchmark, published research) | Source list is traceable — click-through goes to the authoritative page, not a summary |
| 7 | Change log exists and is short | Missing | Four bullets, last four weeks | Includes a closed action from the prior month, demonstrating the brief → action → retro loop |
| 8 | Reading diet is named and bounded | Unstated | A named, bounded diet of primary sources | Explicitly rejects social media / vendor marketing as *primary* feeds |
| 9 | Brief fits on one page | Multi-page | Fits on one page as rendered | Fits with room to spare; density came from cutting, not from compressing fonts |
| 10 | A reader could predict next week's shape | Shape varies wildly | Same template every week | Shape is so predictable that an engineer could tell the PM mid-week an item is approaching G1/G2/G3/G4 |

## 5. Common mistakes

- **Writing the brief as a news digest.** The brief is a filter, not a summary. If the Thursday brief reads like Tuesday's industry newsletter with lighter prose, the gates are not firing.
- **Having more than three action items.** When the fourth candidate appears, one of the existing three must demote. Attention does not expand; it fragments.
- **No buried-lede section, or a hedged one.** Pretending to have nothing in the buried-lede is dishonest; it signals the PM did not look hard. The buried-lede is where the brief earns its credibility.
- **Watch list that only grows.** Every item needs a threshold, and every item must age out if the threshold is not met. A 20-item watch list is a to-do list, not a strategist's working set.
- **Relying on social media for primary signal.** Timelines are sampling bias; they are a radar, not a citation. Nothing lands as an action item on a tweet alone.
- **"This is interesting" as the so-what paragraph.** Interesting is a reading-list quality. The so-what must tie to a bet, a matrix cell, or a continuum position.
- **Action items without an owner or a date.** An action without an owner is not an action; an action without a date is a hope.
- **Not deleting stale items.** Watch-list items that linger make the entire brief feel padded. Deletion is a feature.
- **Using vendor marketing as a source.** Vendor claims become sources only after an independent benchmark or your team's own eval has confirmed them.
- **Forcing an action item every week.** A "None this week" with a short reason is strength; a weak third action item is weakness. The team learns the difference quickly.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors the gates: **MEASURE 2.3** (methods and metrics), **MEASURE 4.1** (measurement approaches updated), **GOVERN 1.3** (processes to define risk tolerance), **GOVERN 1.7** (safe retire / decommission), **MANAGE 2.4** (change management and incident response), **MANAGE 4** (risks managed post-deployment) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — primary reading-diet source and recurring G4 trigger (watch for revisions, especially **ML01 Input Manipulation**, **ML02 Data Poisoning**, **ML06 AI Supply Chain Attacks**) — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — primary reading-diet source and recurring G4 trigger (watch for tactic additions, especially in the **AML.T005x** LLM tactic range) — https://atlas.mitre.org/

<!-- The worked-example brief for the AI Ticket Drafter team (dates, action item contents, cited revisions, watch-list items, buried-lede, and change log) is entirely illustrative and chosen for teaching. No specific company, vendor, startup, or incident referenced in the worked example is real; a real brief must link to the actual NIST / OWASP / MITRE revision or vendor benchmark it is citing. The seventy-percent rule of thumb (action items on ~70% of weeks) is a teaching heuristic, not an audited number. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. -->
