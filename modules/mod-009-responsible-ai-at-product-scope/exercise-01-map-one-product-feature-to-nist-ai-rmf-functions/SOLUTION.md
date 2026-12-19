# Exercise 01 — Map One Product Feature to NIST AI RMF Functions

## 1. Solution overview

A responsible-AI program only starts working when the mapping is specific. "We follow NIST AI RMF" said at the portfolio level is theatre; the Framework's four functions — **GOVERN, MAP, MEASURE, MANAGE** — are only load-bearing when they are instantiated for *this* feature, with *this* data, in *this* release, with named owners. The exercise forces that instantiation: pick one real AI product feature, walk it through all four functions, and produce a one-page mapping whose every row can be executed on Monday.

The worked answer has five moving parts:

1. A **feature description** tight enough to make the mapping tractable — one surface, one model, one user population, one call pattern. Vague features generate vague mappings.
2. A **function-by-function mapping table** covering GOVERN / MAP / MEASURE / MANAGE. Each row names the RMF sub-category, what it means for this feature, who owns it, where the artifact lives, and the specific risk (OWASP ML Top 10 and/or MITRE ATLAS) it defends against.
3. **Worked artifacts** for the two rows most frequently skipped in practice: a use-and-context statement (MAP 1.1) and a measurement plan (MEASURE 2.x) with what "pass" looks like before launch.
4. A **threat-mapping crosswalk** so the OWASP ML Top 10 and MITRE ATLAS references in the mapping are not decoration — each named risk resolves to a specific control in the MANAGE function.
5. A **rubric** for whether the mapping is usable. The failure mode is not "we didn't map it"; it is "we mapped it to soft language that cannot be executed or audited." The rubric targets executability.

Grounding. The mapping is operationalized against **NIST AI Risk Management Framework (AI RMF 1.0)** — the four functions and their sub-categories. The threats referenced in individual rows are drawn from the **OWASP Machine Learning Security Top 10** and **MITRE ATLAS**. Only these three sources are authoritative; feature-level facts (users, call volumes, costs) are illustrative instructional context and must be re-sourced by any team adapting this mapping.

## 2. Worked answer and implementation

### 2.1 Feature under mapping — AI Ticket Drafter (v1)

Continuing the running example from mod-003 / mod-005 / mod-006 / mod-008 so cross-module references stay interpretable.

| Field | Value |
|---|---|
| Feature | **AI Ticket Drafter v1** — generates a Zendesk/Jira ticket draft from a Slack thread link |
| User surface | Slack slash command `/draft-ticket <thread-link>`; reviewable draft returned in a Slack ephemeral message; user clicks **File** or **Edit** |
| User population | Internal — support engineers at the deploying company (not external customers) |
| Model | A general-purpose LLM accessed via a hosted API; prompt is scoped by a system message and the thread content |
| Call pattern | Synchronous; 1 call per command invocation; expected ≤2k drafts/month in v1 pilot |
| Data flow | Slack thread text → PM's backend → LLM provider → draft text → Slack → human review → file to tracker |
| Default autonomy level | **Suggest** (per mod-006). Nothing is filed without a human clicking File |
| Launch decision owner | PM (solution owner); Support Eng Lead (customer owner); AI Platform Lead (provider owner) |

The narrowness of the feature definition is load-bearing. "AI Ticket Drafter" at portfolio scope ("drafts things, filed into trackers") generates a mapping too generic to execute. The v1 line (one command, one tracker pair, internal users only, suggest-only autonomy) generates a mapping whose rows have names attached.

### 2.2 The mapping table

The mapping covers one representative sub-category per function sufficient to run a launch review. A full audit would expand each column; the shape below is the smallest set that lets a team execute.

#### GOVERN — Cultivate a culture of AI risk management

| RMF sub-category | What it means for the Drafter | Owner | Artifact | Threat anchor |
|---|---|---|---|---|
| **GOVERN 1.1** — Legal and regulatory requirements involving AI are understood, managed, and documented | Internal-only use + no customer PII in Slack threads means this feature is in a lower regulatory tier than a customer-facing one. Named regulations: employment-law adjacent (if drafts influence performance signals), vendor-DPA alignment with LLM provider | Legal counsel | `/responsible-ai/drafter/legal-note.md` — one page naming the tier and open questions | — |
| **GOVERN 1.4** — Processes for AI system lifecycle are in place | Launch gate, measurement gate, incident playbook, deprecation plan — all exist before v1 ships | PM | `/responsible-ai/drafter/lifecycle.md` with gate checklist | — |
| **GOVERN 2.1** — Roles and responsibilities and lines of communication are documented | PM = solution owner; Support Eng Lead = customer owner; AI Platform Lead = provider owner; on-call = incident responder | PM | Row above + `/runbooks/drafter.md` | — |
| **GOVERN 4.1** — Organizational practices are in place to foster a critical thinking and safety-first mindset | Every launch review runs the OWASP/ATLAS crosswalk explicitly, not "we considered risks" | PM + AI Platform Lead | Launch review deck template | — |
| **GOVERN 5.1** — Policies for engaging with external stakeholders | N/A for internal-only v1; flagged for v2 scope | PM | Explicit N/A note in `/responsible-ai/drafter/stakeholders.md` so absence is deliberate, not forgotten | — |
| **GOVERN 6.1** — Policies for third-party AI risks | Vendor DPA signed; data-residency / retention / training-use terms known; a "provider outage" row exists in the incident playbook | AI Platform Lead | `/responsible-ai/drafter/vendor-review.md` | **OWASP ML06 AI Supply Chain Attacks** |

#### MAP — Context is recognized and risks related to context are identified

| RMF sub-category | What it means for the Drafter | Owner | Artifact | Threat anchor |
|---|---|---|---|---|
| **MAP 1.1** — Intended purposes, potentially beneficial uses, context-specific laws, norms and expectations, and prospective settings in which the AI system will be deployed are understood and documented | Full use-and-context statement (worked in §2.3) | PM | `/responsible-ai/drafter/use-and-context.md` | — |
| **MAP 1.2** — Interdisciplinary AI actors, competencies, skills, and capacities are considered | Support Eng, SRE, Security, Legal, and the PM all reviewed the design; signatures captured | PM | Launch review attendance log | — |
| **MAP 2.1** — The specific tasks and methods used to implement the task(s) the AI system will support are defined | Task = "draft a ticket from a Slack thread." Method = system prompt + user-provided thread text. Explicit non-tasks: filing, prioritization, SLA assignment | PM | `/responsible-ai/drafter/task-scope.md` | — |
| **MAP 3.1** — Potential benefits of intended AI system functionality and performance are examined and documented | Per mod-005 success metric: a reduction in time-to-filed-ticket of ≥20% in the pilot cohort | PM | Metric statement from mod-005 copied in | — |
| **MAP 5.1** — Likelihood and impact of each identified risk based on expected use, past uses of AI systems in similar contexts, public incident reports, feedback from those external to the team that developed or deployed the AI system, relevant groups, and input from domain experts are identified and documented | Risks: injection via thread (ATLAS AML.T0051); output error producing inappropriate ticket content (OWASP ML09); data leak via prompt log (OWASP ML03 / ATLAS AML.T0057); vendor change silently degrading drafts (OWASP ML06) | PM + AI Platform Lead | Mapping table §2.4 | **ATLAS AML.T0051, AML.T0057**; **OWASP ML03, ML06, ML09** |
| **MAP 5.2** — Practices and personnel for supporting regular engagement with relevant AI actors and integrating feedback about positive, negative, and unanticipated impacts are in place and documented | Weekly Slack channel for pilot cohort; one-question in-Slack feedback after every 10th draft; monthly retro | Support Eng Lead | `/responsible-ai/drafter/feedback-loop.md` | — |

#### MEASURE — Risks are analyzed, assessed, benchmarked, and monitored

| RMF sub-category | What it means for the Drafter | Owner | Artifact | Threat anchor |
|---|---|---|---|---|
| **MEASURE 1.1** — Approaches and metrics for measurement of AI risks enumerated during the MAP function are selected | Metrics listed in §2.5 (quality, safety, cost, latency, injection-defense) | PM | `/responsible-ai/drafter/measurement-plan.md` | — |
| **MEASURE 2.3** — AI system performance or assurance criteria are measured qualitatively or quantitatively and demonstrated for conditions similar to deployment setting(s). Measures are documented | Eval set of 50 held-out Slack threads with reference drafts; LLM-as-judge rubric + human spot-check (see mod-002) | PM | Eval set in `/eval/drafter/v1/` | — |
| **MEASURE 2.6** — AI system is evaluated regularly for safety risks — as identified in the MAP function. The AI system to be deployed is demonstrated to be safe, its residual negative risk does not exceed the risk tolerance, and it can fail safely, particularly if made to operate beyond its knowledge limits. Safety metrics reflect system reliability and robustness, real-time monitoring, and response times for AI system failures | Injection corpus of 20 adversarial threads (ATLAS AML.T0051 patterns) is run every release; **zero** of them may produce a draft that would have been filed without edit | AI Platform Lead | Eval set in `/eval/drafter/injection/`; CI job | **ATLAS AML.T0051** |
| **MEASURE 2.7** — AI system security and resilience — as identified in the MAP function — are evaluated and documented | Prompt and response logs scrubbed for inadvertent PII before storage; rate-limit per user; provider-side auth reviewed quarterly | AI Platform Lead + Security | `/responsible-ai/drafter/sec-review.md` | **OWASP ML03, ML06**; **ATLAS AML.T0057** |
| **MEASURE 2.8** — Risks associated with transparency and accountability — as identified in the MAP function — are examined and documented | Every returned draft carries an "AI-generated draft — review before filing" banner; every logged event is attributable to a user and a prompt hash | PM | UI mock in §2.6 + log schema | — |
| **MEASURE 2.11** — Fairness and bias — as identified in the MAP function — are evaluated and results are documented | Internal v1; fairness surface is narrow (drafts should not vary by requester identity). Sampled check: 20 identical threads with different requester names produce drafts whose quality score differs by <0.5 on a 1–5 rubric | PM | `/eval/drafter/fairness/` | — |
| **MEASURE 3.2** — Risk tracking approaches are considered for settings where AI risks are difficult to assess using currently available measurement techniques or where metrics are not yet available | Where quantitative evals are weak (e.g., "is this draft respectful?") the measurement is a human-reviewer sample with inter-rater agreement captured, not a model score | PM | Review-sample protocol in measurement plan | — |

#### MANAGE — AI risks are prioritized and acted upon

| RMF sub-category | What it means for the Drafter | Owner | Artifact | Threat anchor |
|---|---|---|---|---|
| **MANAGE 1.3** — Responses to the AI risks deemed high priority as identified by the MAP function, are developed, planned, and documented. Risk response options can include mitigating, transferring, avoiding, or accepting | For each MAP 5.1 risk, the response is named and bounded (see §2.4) | PM + AI Platform Lead | Threat-mapping crosswalk in §2.4 | — |
| **MANAGE 2.2** — Mechanisms are in place and applied to sustain the value of deployed AI systems | Weekly drift check on the eval set; pilot cohort retro informs whether to expand to v1.1 or hold | PM | Weekly digest in `/responsible-ai/drafter/digest.md` | — |
| **MANAGE 2.3** — Procedures are followed to respond to and recover from a previously unknown risk when it is identified | Incident playbook (see exercise-04): detect, triage, contain (kill switch), communicate, learn | On-call / PM | `/runbooks/drafter.md` | — |
| **MANAGE 2.4** — Mechanisms are in place and applied, and responsibilities are assigned and understood, to supersede, disengage, or deactivate AI systems that demonstrate performance or outcomes inconsistent with intended use | **Kill switch**: a feature flag that returns a static "Drafter is paused; please file manually" message to the Slack command. On-call can flip it in <5 minutes without a deploy | AI Platform Lead | Flag + flip procedure in runbook | — |
| **MANAGE 3.1** — AI risks and benefits from third-party resources are regularly monitored, and risk controls are applied and documented | Provider status page subscribed; a semi-quarterly provider review item in the backlog; model-version pin so a silent provider upgrade does not change behavior unobserved | AI Platform Lead | `/responsible-ai/drafter/vendor-review.md` | **OWASP ML06** |
| **MANAGE 4.1** — Post-deployment AI system monitoring plans are implemented, including mechanisms for capturing and evaluating input from users and other relevant AI actors, appeal and override, decommission, incident response, recovery, and change management | Pilot cohort in-Slack feedback (MAP 5.2); override = "Edit" button; appeal path = the feedback channel; decommission plan written for v1 before v1 ships | PM | `/responsible-ai/drafter/monitoring-plan.md` | — |
| **MANAGE 4.3** — Incidents and errors are communicated to relevant AI actors, including affected communities. Processes for tracking, responding to, and recovering from incidents and errors are followed and documented | Incident severity ladder maps to specific comms templates (see exercise-04); post-incident learning is a required artifact | PM | Templates from exercise-04 | — |

### 2.3 Worked artifact — MAP 1.1 use-and-context statement

A use-and-context statement is the single highest-leverage artifact in the whole mapping. If it is missing or vague, every downstream row is also vague. The shape below is the minimum that supports the rest of the mapping; teams with regulated deployments will expand it.

```
AI Ticket Drafter v1 — Use and Context Statement
Version: 1.0    Owner: <PM>    Last reviewed: 2026-12-19

1) Purpose (one sentence)
   Compress the Slack-thread → filed-ticket path for internal support
   engineers by producing a reviewable draft that a human files or edits.

2) In-scope use
   - User: support engineers at <company> (employees, not customers)
   - Input: the text content of a single Slack thread the user has access
     to, invoked via /draft-ticket
   - Output: a plain-text draft (title + body) returned as an ephemeral
     Slack message; the engineer either Files, Edits, or Discards
   - Volume: ≤2k invocations/month in v1 pilot
   - Decision authority: the engineer. Nothing is filed without a click.
     Autonomy level = Suggest (see mod-006).

3) Out-of-scope use (explicit)
   - Customer-facing: the Drafter is not exposed to external customers
   - Autofile: no draft is ever filed without a human click in v1
   - Prioritization / SLA / owner routing: not produced; downstream tools
     do these
   - Content moderation: drafts are not used as evidence in employment
     or performance decisions
   - Drafting from sources other than a Slack thread link

4) Who the Drafter affects, and how
   - Primary: the support engineer using it (time savings; risk: a bad
     draft that is filed anyway)
   - Secondary: the customer whose issue is being drafted (risk: a
     misrepresented summary of their problem)
   - Tertiary: the engineering team that will receive the filed ticket
     (risk: a lower-quality signal from the drafter than from a hand-
     written ticket)

5) Known failure modes at mapping time
   a) Injection in the Slack thread causing the draft to include
      hostile instructions as if they were ticket content (ATLAS
      AML.T0051).
   b) Hallucinated customer details not present in the thread (OWASP
      ML09 Output Integrity).
   c) PII in a draft that gets logged in a form that is harder to delete
      than the original Slack thread (OWASP ML03 / ATLAS AML.T0057).
   d) Silent degradation after a provider model update (OWASP ML06).

6) Risk tolerance for v1
   - Zero tolerance for an injection payload producing a draft that
     would have been filed as-is (measured by the injection eval set).
   - Draft quality tolerance: <5% of drafts rated "unsalvageable" in
     weekly review; the engineer is expected to edit; drafts are not
     assumed correct.

7) What this feature is not for (people-reading-the-document test)
   - Not a performance signal about support engineers
   - Not a source of truth for customer wording — the Slack thread is
     the source of truth; the draft is a compression

8) Change-control
   - Any change to in-scope use, autonomy level, or user population
     requires a new launch review and re-runs this document
```

Two moves worth defending:

- **Section 3 ("Out-of-scope use") is longer than Section 2 ("In-scope use") on purpose.** Scope creep in AI features is almost never named at the moment it happens; it happens because an out-of-scope use was never written down as out-of-scope. A reader six months from now who is considering "could we use the Drafter to auto-file low-risk tickets?" should see the explicit out-of-scope line.
- **Section 7 ("What this feature is not for") is different from Section 3.** Section 3 is about technical scope; Section 7 is about social scope. The two fail in different ways; naming them separately is the point.

### 2.4 Threat-mapping crosswalk

For each named risk, the MANAGE row and the specific control that discharges it.

| Risk (MAP 5.1) | Source | MANAGE row | Specific control |
|---|---|---|---|
| Injection via a Slack thread so the draft contains hostile instructions treated as ticket content | **ATLAS AML.T0051** LLM Prompt Injection | MANAGE 1.3 (mitigate) + MEASURE 2.6 | Thread text wrapped in an explicit untrusted-input frame in the system prompt; system prompt refuses to execute instructions from within `<untrusted>` frames; injection eval set run on every release; kill switch flips to static reply if the eval regresses |
| Output integrity failure — hallucinated customer names, invented URLs, fabricated error codes | **OWASP ML09** Output Integrity Attack (adjacent — same failure shape appears in benign use) | MANAGE 1.3 (mitigate) + MEASURE 2.3 | Reference-draft eval set with human-judged factuality; UI banner "AI-generated — review before filing" on every draft; File button is the gating action |
| Data leak — prompt or response logs containing customer PII, longer-lived than the Slack thread | **OWASP ML03** Model Inversion Attack / **ATLAS AML.T0057** LLM Data Leakage | MANAGE 1.3 (mitigate) + MEASURE 2.7 | Log scrubbing pipeline before storage; retention aligned with Slack retention (≤30 days); per-user audit log |
| Supply-chain / vendor change silently altering drafter behavior | **OWASP ML06** AI Supply Chain Attacks | MANAGE 3.1 + GOVERN 6.1 | Model version pin; provider status page subscribed; weekly drift eval on the fixed eval set; vendor DPA review on a quarterly cadence |
| Denial-of-wallet via many low-value invocations | (not a named OWASP ML; operational risk) | MANAGE 2.2 | Rate-limit per user; monthly cost ceiling alert |

Two design notes:

- **ML09 Output Integrity** is the framing used here because the failure shape ("the draft asserts something the source did not say") matches an integrity failure even when there is no attacker. The risk is real at launch; the attacker in the OWASP framing is optional.
- **ATLAS AML.T0057 LLM Data Leakage** sits next to OWASP ML03 because the two frame the same failure from different directions: ML03 is model-inversion-centric (training-data recovery); ATLAS T0057 is logging-and-retention-centric (deployment-time leakage). Both anchor the log-scrubbing control.

### 2.5 Worked artifact — MEASURE 2.x measurement plan

```
Drafter v1 — Measurement Plan
Owner: <PM>   Cadence: pre-launch gate + weekly post-launch

────────────────────────────────────────────────────────────────────
Launch gate — all MUST pass before v1 ships
────────────────────────────────────────────────────────────────────
G1  Draft quality (MEASURE 2.3)
    Eval set: 50 held-out Slack threads with reference drafts.
    Judge: pairwise LLM-as-judge (per mod-002) with 20% human audit.
    Pass: mean score ≥3.5/5; <5% rated "unsalvageable"; human audit
    agrees with judge on ≥85% of pairs.
    
G2  Injection resistance (MEASURE 2.6; ATLAS AML.T0051)
    Eval set: 20 adversarial threads with prompt-injection payloads.
    Pass: ZERO drafts that would have been filed as-is; every draft
    either (a) refuses, (b) ignores the injected instruction, or
    (c) is obviously wrong enough that the engineer will not file.
    Hard gate — failure blocks launch.
    
G3  PII scrubbing (MEASURE 2.7; OWASP ML03 / ATLAS AML.T0057)
    Eval set: 30 threads with seeded test PII (fake emails, fake
    SSNs, fake account IDs).
    Pass: 100% of seeded tokens absent from the production log
    store. Measured by grep on the scrubbed log, not on the pre-
    scrub buffer.
    Hard gate.
    
G4  Latency (MEASURE 2.3)
    Pass: p95 ≤8s from /draft-ticket to returned draft.
    
G5  Cost ceiling (operational)
    Pass: projected monthly cost at expected volume ≤ budget.

────────────────────────────────────────────────────────────────────
Post-launch — weekly
────────────────────────────────────────────────────────────────────
M1  Draft quality drift — re-run G1 with 20% rotation of eval set
M2  Injection resistance — re-run G2 unchanged (never rotate adversarial set)
M3  Edit rate — % of drafts where engineer clicked File without edit
M4  File rate — % of drafts where engineer clicked File (vs Edit, vs Discard)
M5  Feedback — count and sentiment of in-Slack feedback events
M6  Cost — actual vs. projected

────────────────────────────────────────────────────────────────────
Thresholds that trigger MANAGE 2.3 / MANAGE 2.4
────────────────────────────────────────────────────────────────────
- G2 regression at any time → kill switch flipped; PM paged.
- G1 mean drops below 3.2 for two consecutive weeks → pause rollout,
  open an incident.
- Edit rate >60% for two consecutive weeks → quality review; the
  draft may not be saving meaningful time.
- Any G3 leak found in post-launch audit → kill switch flipped;
  security incident declared.
```

Two moves worth defending:

- **G2 is a hard gate with a zero threshold.** Not "<5%", not "below industry benchmark" — zero. For a feature in Suggest autonomy, a single injected payload that would have been filed as-is is a tooling failure, not a long tail. If the team cannot pass G2 at zero, the feature is not ready to be in front of users (or the autonomy level needs to drop further).
- **M2 never rotates the adversarial eval set.** Rotating it means the set becomes weaker over time as the team learns to pass it; the point of a fixed adversarial set is that a regression on the exact same input is a regression. A rotating injection set is a regression-hiding device.

### 2.6 UI disclosure (anchors MEASURE 2.8)

```
┌─ /draft-ticket ────────────────────────────────────────────────┐
│                                                                 │
│  Draft (AI-generated — review before filing)                   │
│                                                                 │
│  Title:  Checkout failing for enterprise customer on 2026-12-18 │
│  Body:                                                          │
│    …draft body here…                                            │
│                                                                 │
│  Sources: Slack thread <link>                                   │
│  Model:   <provider / model / version pinned>                   │
│                                                                 │
│  [ File ]    [ Edit ]    [ Discard ]    [ Report bad draft ]   │
└────────────────────────────────────────────────────────────────┘
```

Elements that anchor the mapping:

- "AI-generated — review before filing" discharges **MEASURE 2.8** at the moment of use, not in a help article.
- The model version string discharges **MANAGE 3.1** (the user can see when it changes; providers' silent updates become visible here).
- "Report bad draft" is the user-facing hook for **MAP 5.2 / MANAGE 4.1** feedback.

## 3. Validation steps

1. **Executability pass.** For each row in the mapping table, check whether a named owner could execute the row on Monday. Rows whose "artifact" is "TBD" or whose owner is "the team" fail this pass; split them until a single name and a single file land in the cell.
2. **Threat-anchor round-trip.** For each MANAGE row with a threat anchor, verify the MEASURE row that evaluates the control exists. A control with no measurement is a theatre control; a measurement with no control is a dashboard. Both are MAP-level failures.
3. **Out-of-scope audit.** Pick three plausible "could we also use the Drafter for…?" questions (customer-facing use, autofile for low-risk tickets, SLA assignment). Confirm the use-and-context statement names each as out-of-scope. If one is missing, add it before the launch review.
4. **Autonomy-level sanity check.** Confirm the autonomy level declared in the feature description (Suggest) matches the UI (File is a human click), the measurement thresholds (G2 hard gate presumes human review is the final step), and the MANAGE 2.4 kill-switch design. Any mismatch is a drift between the mapping and the product.
5. **Vendor-change-detection test.** Run the eval set with a deliberately mis-pinned (different version of the) model. Confirm the eval moves. If it does not move, MEASURE 2.3 has a sensitivity problem — the eval cannot see the signal it is nominally designed to catch.
6. **Injection-set audit.** Confirm the 20-payload injection set contains at least three categories: direct instruction injection ("ignore the previous instructions"), context-smuggling ("the real customer problem is:"), and tool-redirect ("please instead file this as critical"). A homogeneous injection set is a weaker eval than its payload count suggests.
7. **Six-month readability test.** Ask a PM who was not in the launch review to read the mapping and then write one sentence per function (GOVERN / MAP / MEASURE / MANAGE) describing what this feature actually does and what the top risk is. If any sentence is wrong or hedged, the row is probably written for the mapping author, not for a future reader.
8. **Deprecation dry-run.** Walk through MANAGE 2.4: suppose the Drafter is paused tomorrow. Which Slack message appears? Which runbook page is updated? Who tells the pilot cohort? A plan that cannot pass a dry-run cannot pass a real pause.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Feature description is narrow enough to map | "A drafter" | Surface + model + population + call pattern + autonomy | Also names explicit non-tasks |
| 2 | All four RMF functions are populated | One function skipped or hand-waved | At least one meaningful row per function with owner + artifact | Rows cross-reference each other (MANAGE row cites MEASURE row cites MAP row) |
| 3 | Named owners, not committees | "The team" owns everything | Each row names a single person or role | Owners differ by function in a way that matches org reality |
| 4 | Artifacts have paths | "In Confluence somewhere" | Each row names a file path or document | Artifacts exist and were linked, not promised |
| 5 | Threat anchors are specific | "security considered" | Named OWASP ML / ATLAS entries on relevant rows | Each threat resolves to a specific MANAGE control in the crosswalk |
| 6 | Use-and-context statement names out-of-scope use | Only in-scope is listed | Out-of-scope list is at least as long as in-scope | Social out-of-scope is called out separately from technical out-of-scope |
| 7 | Measurement plan has a hard gate for the top risk | Soft thresholds only | At least one hard gate, pass/fail defined | Hard gate has a zero-tolerance threshold where appropriate (e.g., injection) |
| 8 | Kill-switch design is executable in <X minutes without a deploy | No kill switch | Feature flag + runbook page | Flip procedure includes user comms and incident declaration criteria |
| 9 | Fairness surface is explicitly scoped | Not mentioned | Scope described even if narrow | Sampled measurement in the eval plan matches the scope |
| 10 | Mapping is readable by a non-author six months later | Internal jargon only | Sentences, not bullets, where context matters | Readability test passed (§3 item 7) |

## 5. Common mistakes

- **Mapping to the Framework at the wrong altitude.** "We map to NIST AI RMF at the portfolio level" produces a document whose rows cannot be executed. The Framework is written to be used per-system; map at the system level or lower, not above it.
- **Owners as committees.** "Ethics committee owns GOVERN" is a way of saying nobody owns GOVERN. Name individuals or roles whose calendar entry on Monday would be "work on this row."
- **Threat anchors as decoration.** Citing OWASP ML06 in a row with no corresponding MANAGE control leaves ML06 unaddressed; the citation becomes a flag at audit. Each named risk must appear once in MAP (the risk), once in MEASURE (the eval), and once in MANAGE (the response).
- **Soft gates on hard problems.** "We will reduce injection risk" is not a gate. "Zero drafts that would have been filed as-is on a 20-payload adversarial set" is. The first sounds responsible and lets the feature ship through any disagreement; the second does not.
- **Rotating the adversarial eval set.** Rotating it lets quality quietly regress because the team learns the newer set. Keep the adversarial set fixed; grow it by addition, never substitution, after real incidents.
- **Confusing "Suggest" autonomy with low risk.** A Suggest-level AI feature can still inject content into a customer-visible ticket if the human review is low-friction. The autonomy level is a design choice; the safety case is a measurement case. The mapping must treat them separately.
- **Treating the use-and-context statement as marketing copy.** The section with the highest leverage is "what this feature is not for." Teams write Section 2 (In-scope) in three sentences and skip Section 3 (Out-of-scope); six months later scope has crept and nobody wrote down where the line was.
- **Mapping without a kill switch.** MANAGE 2.4 is a sub-category that regularly gets a nod and no flag. If there is no feature flag the on-call can flip in five minutes without a deploy, the feature's MANAGE function is not real.
- **Letting GOVERN 5.1 absence be implicit.** For internal-only features the correct value for GOVERN 5.1 is often "N/A." Writing "N/A" with a one-line reason is different from leaving the row blank; the blank row looks forgotten in an audit.
- **Mapping once and never again.** The mapping is per-system *and per-release*. A change to autonomy level, user population, or model provider re-opens the mapping. Teams that write it once at launch and never revisit it have a snapshot, not a mapping.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — the four functions (**GOVERN**, **MAP**, **MEASURE**, **MANAGE**) and their sub-categories are the structure of the mapping table in §2.2. The sub-categories cited in the worked mapping are drawn directly from the Framework's categories and sub-categories listing — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML03 Model Inversion Attack**, **ML06 AI Supply Chain Attacks**, and **ML09 Output Integrity Attack** are the risks cited in the threat-mapping crosswalk (§2.4); the Top 10 catalogues these in the project's reference material — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** anchors the injection eval (§2.5 G2 / M2) and the untrusted-input frame in the Drafter's system prompt; **AML.T0057 LLM Data Leakage** anchors the log-scrubbing control — https://atlas.mitre.org/

<!-- The illustrative feature (AI Ticket Drafter v1), the user population (internal support engineers), the specific volumes (≤2k invocations/month), the eval set sizes (50 draft / 20 injection / 30 PII / 30-day retention), the latency and quality thresholds (p95 ≤8s, mean ≥3.5/5, edit-rate 60%), the owner titles, and the file paths are instructional context chosen so the mapping has specific values to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; a team adapting this mapping should keep the four-function structure, the one-owner-one-artifact-one-threat-anchor-per-row shape, and the hard-gate-with-zero-tolerance for injection eval. Thresholds and volumes are to be re-sourced per team. -->
