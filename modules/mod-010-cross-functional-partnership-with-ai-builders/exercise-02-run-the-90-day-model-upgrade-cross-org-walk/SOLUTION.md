# Exercise 02 — Run the 90-Day Model-Upgrade Cross-Org Walk

## 1. Solution overview

Swapping a production AI feature from model A to model B — a provider upgrade, a different family, a fine-tune, a self-hosted migration — is the single most common cross-org muscle an AI PM develops. A team that has only run one-off experiments will underestimate it in every direction: the eval is bigger, the stakeholder surface is wider, the rollback is less obvious, and the cost of getting it wrong (regressions in production, an incident the PM did not see coming, a vendor renegotiation that has to redo) is high.

The 90-day cross-org walk is the artifact that turns a vague "we should try the new model" into a plan that every function in the org can sign off on and execute. It is **not** a project plan ("ship it by Q2"); it is **not** an eval design ("we'll run pairwise"); it is a cross-functional sequence that names, in writing, what happens, who owns it, what is measured, what rolls it back, and who is told when.

The worked answer walks the **AI Ticket Drafter v1** feature (from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 and ex-01 of this module) through a 90-day upgrade from its launch model (an instruction-tuned hosted LLM, pinned to a specific version at v1 launch) to a candidate successor (a newer version from the same provider that promises lower cost and better long-context handling). The walk is designed so the same shape applies to almost any upgrade: same-provider version bump, cross-provider swap, hosted → self-hosted, fine-tuned-in-house model replacing a generic one.

The seven moves of the walk, in order:

1. **Decide to walk at all.** Is the upgrade worth the cost? Written yes/no with a named trigger.
2. **Freeze the baseline.** Lock the current model, the eval set, and the measurement regime before anything moves.
3. **Line up the stakeholders.** Six functions, each with a named owner and a named deliverable in weeks 1–12.
4. **Build the comparison.** Offline eval, online shadow, canary, A/B — in that order, with gates between.
5. **Walk the rollout.** From 0% → 1% → 10% → 50% → 100% with hold points and rollback criteria at each.
6. **Run the comms.** Pilot cohort, support, exec sponsor, finance, legal — each with a template and a cadence.
7. **Close the walk.** Decommission the old model's resources; archive the baseline eval; write the learning memo.

Grounding. The walk is anchored to NIST AI RMF **GOVERN 1.4** (processes for system lifecycle), **GOVERN 6.1** (third-party AI risks), **MAP 3.5 / MEASURE 2.3 / MEASURE 2.6** (pre-deployment assurance under deployment-like conditions), **MANAGE 2.2 / MANAGE 2.4 / MANAGE 3.1** (sustaining value, deactivating mechanisms, third-party monitoring). Risk anchors in §2.4 and §2.6 use **OWASP Machine Learning Security Top 10** (notably **ML06 AI Supply Chain Attacks**) and **MITRE ATLAS** (notably **AML.T0051 LLM Prompt Injection**). Only these three sources are authoritative; feature-level facts (cost %, eval sizes, traffic %, pilot sizes, incident counts, vendor names) are instructional context and must be re-sourced by any team adapting the walk.

## 2. Worked answer and implementation

### 2.1 The decision frame — upgrade or not?

The first move is to refuse to run the walk unless the decision is defensible. Teams start model upgrades for three reasons, and only two of them should start a 90-day walk.

| Reason | Walk? | Why |
|---|---|---|
| Provider deprecation of the current model on a dated schedule | **Yes, mandatory.** | Not optional; the question is only *how soon*. Walk is run tight. |
| Measured, replicable quality delta on the offline eval (≥0.3 pts on the 50-ticket set, or ≥2 pts on recall, or ≥20% cost reduction at non-regressing quality) | **Yes, elective.** | The walk is on by the team's choice; its scope is set by the size of the delta. |
| Vendor marketing / internal hype / "the new model is out" | **No.** | Not a reason. Run a one-day spike against the eval; if the delta is real, elevate to the elective yes. |

For the Drafter example, the trigger is **elective**: the new provider version is roughly 40% cheaper per token at the Drafter's input shape, and an internal one-day spike showed a +0.2 draft-quality score and a modest p95 latency drop. The size of the quality delta (small) and the size of the cost delta (large) together define the walk: the PM will spend the first fortnight confirming the quality delta is real, not spending it designing user-visible changes.

The decision artifact, before week 1 starts:

```
──────────────────────────────────────────────────────────────────────
Drafter v1 — Model Upgrade Walk: Go / No-Go
Owner (PM):        <name>     Decision date: 2026-M-DD
──────────────────────────────────────────────────────────────────────
Trigger:
    Elective. Provider's newer version promises ~40% cost reduction at
    non-regressing quality for our input shape. One-day spike on 10%
    of the eval set shows +0.2 draft quality and 15% p95 reduction;
    needs confirmation on the full set.

Upgrade value (expected):
    Cost:      ~$6k/yr saved at projected scale volume (from §4 of
               the ML-engineer-ready spec).
    Quality:   small positive; retire if delta disappears on full
               eval (gate A, week 2).
    Risk:      new model may regress on injection resistance (G1);
               hard-gate at week 2.

No-upgrade value (explicit):
    - Current model is pinned and known; incidents since launch = 0.
    - Teams running other features on the same model have no plans
      to swap.
    - Vendor confirmed no near-term deprecation; walk is elective.

Decision:  GO, 90-day cross-org walk. Stop criteria at each gate are
           in the schedule (§2.3).
──────────────────────────────────────────────────────────────────────
```

Two defensible moves:

- **"No upgrade" is a named option with its own line.** Writing out what no-upgrade gets you is the only way to prevent the walk from becoming a one-way door the moment it starts.
- **Hard gates are referenced from the decision frame.** The decision is not "ship the new model"; it is "run a 90-day process whose outcome is one of {ship, stop at week 2, stop at week 4, stop at canary, stop at A/B}."

### 2.2 The baseline freeze (before week 1)

Nothing moves until the baseline is frozen. The baseline has four parts; each one is a failure if it is not nailed down before the walk starts.

1. **Model pin.** The current model, provider, version, and API parameters (temperature, top-p, system prompt hash, max-tokens) are recorded in a frozen config in the repo. The walk compares against *that* config, not against whatever the current provider endpoint happens to return today.
2. **Eval set.** The 50-ticket reference set, the 20-pattern injection set, the 30 seeded-PII threads, and the measurement rubric are all version-tagged. Not "on main"; tagged.
3. **Production baseline.** Real-world metrics (file rate, edit rate, time-to-filed, p95 latency, cost/call, feedback counts) averaged over the 30 days before week 1. These are the numbers the walk will be scored against; an unmeasured baseline is an unwinnable walk.
4. **Incident log.** All incidents involving the current model since launch, with severity and root cause. The walk will not reduce incidents under the new model to zero; the question is whether it changes the shape, and the baseline has to be known.

Deliverables, concrete:

- `/eval/drafter/v1/` tagged `walk-start`.
- `/config/drafter-model.pinned.json` with the frozen config.
- `/responsible-ai/drafter/baseline-2026-MM-DD.md` with the 30-day numbers.
- `/runbooks/drafter.md` updated with the current incident log.

Anchor. NIST AI RMF **MEASURE 2.3** — assurance criteria are measured for conditions similar to deployment. The eval that scores the new model must be the same one that scored the current model; otherwise the delta is unknowable.

### 2.3 The 90-day schedule

The schedule below uses 2-week blocks for a 13-week program (one buffer week absorbed). Each block has (a) the owning function, (b) the deliverable, (c) the gate at the end of the block, (d) the rollback if the gate fails.

```
──────────────────────────────────────────────────────────────────────
Drafter Model Upgrade — 90-day cross-org walk
──────────────────────────────────────────────────────────────────────

WEEK 1–2  —  OFFLINE EVAL + BASELINE CONFIRM
    Owner:       ML eng (eval), PM (interpretation)
    Deliverable: Full 50-ticket eval + 20-pattern injection eval +
                 30-PII eval on new model, scored by the same rubric
                 used at launch. Report attached to the walk doc.
    Gate A:      (i) draft quality ≥ current − 0.2, AND
                 (ii) injection resistance passes G1 (zero), AND
                 (iii) PII scrubbing passes G2 (100%).
    Fail A:      STOP walk. Produce a one-page retro; archive.

WEEK 3–4  —  COST + LATENCY MODELING + SECURITY REVIEW
    Owner:       AI Platform (cost, latency), Security (review)
    Deliverable: - Cost model at pilot and scale volume
                 - Latency profile under load (p50/p95/p99)
                 - Updated threat model (vendor DPA re-review,
                   OWASP ML06 supply-chain delta)
    Gate B:      (i) projected cost at scale ≤ 65% of current, AND
                 (ii) p95 ≤ 8s under load, AND
                 (iii) no new ML06 risk the team cannot accept.
    Fail B:      STOP or hold. If cost regresses only, walk is
                 cancelled (the only reason for this walk was cost).
                 If latency regresses, hold two weeks and retest.

WEEK 5–6  —  SHADOW MODE IN PRODUCTION
    Owner:       ML eng (deploy), PM (comparison)
    Deliverable: Both models answer every /draft-ticket invocation;
                 only the current model's draft is shown to the user;
                 the new model's draft is logged and judged
                 asynchronously against the same rubric. No user-
                 facing change.
    Gate C:      (i) drift between offline eval and shadow quality
                 is <0.2 pts (if larger, the offline eval was wrong
                 about something — the shadow is what matters), AND
                 (ii) no new failure mode surfaced in shadow logs.
    Fail C:      HOLD. Investigate. If the new failure is an injection
                 regression not seen offline, STOP.

WEEK 7–8  —  CANARY (1% of pilot cohort)
    Owner:       PM (user comms), ML eng (deploy), Support Eng Lead
                 (sponsor)
    Deliverable: Feature flag routes 1% of pilot cohort to the new
                 model; the pilot users are told, in a single Slack
                 message, "some drafts you get this week are from a
                 new model variant; please click 'Report bad draft' if
                 anything feels off." Edit rate, file rate, feedback
                 count are captured for both arms.
    Gate D:      After ≥1,000 invocations in the canary arm:
                 (i) edit rate +/- <5 pts vs. baseline, AND
                 (ii) file rate +/- <3 pts vs. baseline, AND
                 (iii) zero severity-high feedback events.
    Fail D:      Flip canary to 0%. Return to shadow. One retro.

WEEK 9–10  —  A/B AT 10% → 50%
    Owner:       ML eng, PM, Support Eng Lead
    Deliverable: Expand to 10% for a full week; if quality holds,
                 expand to 50% for a full week. Publish daily digest
                 to #drafter-upgrade (PM-owned).
    Gate E:      At each step: all Gate D metrics within tolerance;
                 no new incidents in the arm; cost on track to
                 projected delta.
    Fail E:      Roll back the increment; return to the prior stable
                 share; triage what moved.

WEEK 11  —  100% + BAKE
    Owner:       ML eng, PM
    Deliverable: Full cutover. Both models still deployed; feature
                 flag can flip back in <5 minutes. Weekly digest
                 continues.
    Gate F:      After one full week at 100%:
                 (i) all stability metrics within walk-start
                     tolerance, AND
                 (ii) weekly drift eval on fixed set unchanged, AND
                 (iii) incident count ≤ baseline + 0 for the week.
    Fail F:      Roll back to prior split. PM pages exec sponsor
                 within 1 h; schedule a retro within 48 h.

WEEK 12  —  DECOMMISSION OLD MODEL + LEARNING MEMO
    Owner:       AI Platform (decommission), PM (memo)
    Deliverable: - Old model configuration marked deprecated-in-
                   repo (not deleted); feature flag retired on a
                   30-day wait; vendor allocation reduced; eval set
                   `walk-start` tag preserved indefinitely.
                 - Learning memo (§2.7) published.
    Gate G:      Decommission runbook executed end-to-end at least
                 once in staging, including flip-forward and flip-
                 back, before any prod reduction of the old model.
    Fail G:      Pause decommission; the new model stays at 100% but
                 the old model stays warm. No memo yet.
──────────────────────────────────────────────────────────────────────
```

Design notes worth defending:

- **Each block owns one function's work.** Weeks 1–2 are ML eng's; weeks 3–4 are AI Platform and Security's; weeks 5–6 are ML eng's with PM scoring; weeks 7–8 add Support Eng Lead. A week that belongs to everyone belongs to no one.
- **Every gate is binary with a named rollback.** A gate that reads "we'll decide based on signal" is a gate that never trips. Each gate has a threshold; failure has a specific next move.
- **The walk includes a block to decommission the old model.** Walks that ship the new model and silently leak money by keeping the old one warm are the norm; the walk's week 12 exists to prevent that.
- **The 90 days are a ceiling, not a floor.** The walk can STOP at gate A on week 2 if the quality delta disappears. That outcome is a success of the walk, not a failure; it is why the walk exists.

### 2.4 The stakeholder map

Six functions, each with a named owner, a named week-1 deliverable, and a named week-12 deliverable. Owners have their own calendar entries, not "attend the walk standup."

| Function | Named owner (role) | Week-1 deliverable | Week-12 deliverable | What they block if absent |
|---|---|---|---|---|
| **Product (PM)** | the PM running the walk | Decision frame (§2.1); stakeholder map | Learning memo (§2.7) | The walk itself; every gate decision |
| **ML Engineering** | ML eng lead (named individual) | Baseline freeze + eval harness confirmation | Decommission PR | Every gate; every rollout step |
| **AI Platform** | AI Platform lead | Cost model + vendor DPA re-review | Resource reclamation + archived baseline | Cost-ceiling confirmation (Gate B); decommission (Gate G) |
| **Security** | Security partner (named individual on the team) | Supply-chain delta review (**OWASP ML06**); injection-eval sign-off (**ATLAS AML.T0051**) | Post-walk threat-model update | Gate A (injection); Gate B (new DPA) |
| **SRE / On-Call** | On-call engineer lead | Rollback runbook update; monitoring dashboard bake | Decommission staging dry-run | Gate C onward (anything in production) |
| **Support Eng Lead** | Pilot cohort owner | Pilot cohort Slack comms + "Report bad draft" triage ownership | Pilot retro | Gate C (shadow drift); Gate D–F (user-visible changes) |
| **Legal** | Privacy / contracts counsel | Confirm DPA covers the new model variant | Final sign-off on contract changes | Gate B (vendor terms) |
| **Finance** | FP&A partner for the function | Confirm the projected savings are modelled on realistic volumes | Post-walk reconciliation | Gate B (cost model); Gate G (ROI write-up) |

Three notes on the map:

- **"Named owner" means one person.** "The security team" is not an owner; "Jane, our security partner" is. The walk's standup invites one of each.
- **Legal and Finance are small-weight owners but not zero-weight.** A walk that skips either discovers at week 10 that the DPA does not cover the new variant, or that the projected 40% cost reduction was on last year's volume. Both are preventable with a week-3 touch.
- **The pilot cohort owner (Support Eng Lead) is the one stakeholder whose users are the people the walk affects.** Their posture ("we support the walk; here is how to flag issues") shapes the signal the walk sees in canary and A/B.

### 2.5 The rollout arithmetic

Gate D uses "1,000 invocations in the canary arm" and ±5 pts on edit rate. Numbers like these are not pulled from the air; they are back-of-envelope statistics the PM should be able to defend. The arithmetic below is the shape, not a formula.

- The feature does ~2k invocations/month in pilot. A 1% canary over two weeks produces ~10 invocations; that is not enough signal. The walk therefore runs the canary over a **cohort-defined slice** (five specific pilot engineers' invocations), not a pure 1% traffic cut, so that ≥100 invocations accumulate in a week.
- Edit rate noise at n = 100 is ~±10 pts at the 95% level. A ±5-pt tolerance at that n is a *descriptive* tolerance, not an inferential one — i.e., "if it visually moves, we investigate," not "if a hypothesis test rejects." The PM states the tolerance's nature in the walk doc so no engineer brings a p-value to the gate meeting and nobody promises statistical significance that the sample size cannot support.
- At gate E (10% → 50%), invocations in the arm scale accordingly; by 50% over a week the arm sees ~250 invocations and the tolerance can tighten to ±3 pts.

The PM's job here is not to run the statistics. It is to state in writing what the sample size can and cannot say so the gate meetings do not discover the sample-size problem on the day of the gate.

### 2.6 Rollback mechanics

Every gate has a named rollback. Rollback is a design, not a slogan:

- **Reversibility of the deploy.** The new model is behind a feature flag; flipping the flag returns traffic to the current model within one deploy cycle (≤5 minutes). The flag is tested every two weeks in staging. If the flag cannot flip without a deploy, the walk is not ready for shadow mode (Gate C).
- **Reversibility of the data.** Prompts and responses in the new-model arm are logged separately and clearly tagged with the model pin. On rollback, the logs are retained for 30 days then subject to the same scrubbing. The walk does not discover at rollback that the new model's logs cannot be told apart from the old's; the tag is part of the deploy.
- **Reversibility of the vendor commitment.** The AI Platform lead confirms, in writing at week 3, that any vendor commitment (committed-use discounts, reservations) for the new model can be reduced or paused within the walk's duration. A commitment that cannot be reduced for 12 months is not a commitment the walk can make.
- **Reversibility of the eval.** The baseline eval, tagged `walk-start`, is never modified during the walk. New eval items added during the walk are added to a `walk-additions` set; a rollback restores the old model and the `walk-start` eval becomes the operating eval again.
- **Incident rollback.** A **severity-1 incident** caused by the new model (data leak, injection-regression, PII in a draft) flips the flag immediately, before root cause is established. The incident runbook names this; the PM does not debate severity in the moment.

Anchor. NIST AI RMF **MANAGE 2.4** — mechanisms to supersede, disengage, or deactivate AI systems that demonstrate performance or outcomes inconsistent with intended use. The walk is one long string of MANAGE 2.4 invocations, each at a smaller traffic share.

### 2.7 The comms plan

A model upgrade walk fails on communication more often than on evaluation. The comms plan has three audiences, three cadences, three templates.

```
Audience 1 — Pilot cohort (support engineers using the Drafter)
────────────────────────────────────────────────────────────────
Cadence: once at week 7 (canary start), once at week 11 (100%),
         once at week 12 (closed).
Channel: Slack, the pilot cohort channel.
Shape:
    "Heads up — some of the ticket drafts you see this week come
     from a new model variant. Nothing changed in how you review
     or file them. If any draft feels off, click 'Report bad
     draft' — that is now the main signal for the walk. We'll
     flag which drafts came from which model in the digest."

Non-goal: do not ask the cohort to score drafts manually. That
          is the eval's job; the cohort's job is normal work.

Audience 2 — Exec sponsor (VP Support), Finance, Legal
────────────────────────────────────────────────────────────────
Cadence: weekly digest (Fridays, 10 lines max).
Channel: Email, with a link to the walk doc.
Shape (template):
    "Week <N>. Status: <GO | HOLD | STOP>. Gate completed this
     week: <A|B|C|...>. Headline: <one sentence>. Next gate:
     <gate letter, date, criterion>. Risks: <≤3 bullets>."

Non-goal: narrative updates. One page, or it does not get read.

Audience 3 — The rest of eng (teams running other features)
────────────────────────────────────────────────────────────────
Cadence: once at week 2 (walk started), once at week 12 (walk
         closed); an interim update only if the walk STOPs.
Channel: internal #ai-platform channel.
Shape:
    "Drafter is walking from <old> → <new>. Weeks 1–2 confirmed
     offline-eval quality at parity. Full schedule is at <link>.
     If your feature runs on the same model, the walk's
     decommission timing may affect your pin — details in the
     memo at week 12."

Non-goal: do not broadcast every gate. The channel's job is to
          know the walk exists, not to track every step.
```

Two defensible moves:

- **The pilot cohort comms are at the start and the end, not in between.** Weekly comms to the cohort trains them to expect noise, which is the opposite of what the walk's measurement wants. The "Report bad draft" button is the interface; comms are the framing.
- **The exec digest is capped at 10 lines.** A page-long weekly update will not be read; the walk will quietly lose its sponsor. The template above is deliberately smaller than the sponsor would ask for; the discipline keeps the walk visible.

### 2.8 The learning memo (week 12 deliverable)

The walk ends with a one-page memo that answers four questions. The memo is PM-owned; it sits in `/responsible-ai/drafter/walks/2026-upgrade.md`.

1. **Did the walk hit its trigger?** Cost reduction landed at X%. Quality delta landed at Y pts. If the trigger was elective, is the walk defensible in hindsight?
2. **What did the walk discover that was not in the plan?** Every walk surfaces at least one thing the team did not know. If the memo cannot name one, the walk was shallow.
3. **What changed in operations?** Updated runbooks, pinned configs, retired resources, new eval items, new dashboards. Name each; link each.
4. **What would we do differently next time?** Three bullets, each specific. "We would start cost modeling in week 1, not week 3" is specific; "we would communicate more" is not.

The memo is read by the next PM running a walk. If it is written only for the author, the organization relearns the same lessons every quarter.

### 2.9 What breaks a walk — and what the walk breaks

Walks are also a diagnostic for the org. A walk that cannot run — because the baseline cannot be frozen, because the feature flag does not exist, because no one owns the pilot cohort — surfaces gaps that would otherwise remain hidden. Three common surfaces:

- **No feature flag.** The team cannot run Gate C (shadow) or any rollback. The walk must pause until one exists.
- **No eval set.** The team cannot run Gate A. The walk must pause until a 20-item minimum exists (for a v1 feature; scale to the feature's risk).
- **No named security partner.** The walk ships without Gate A (injection, OWASP ML06) sign-off. The team learns at the first incident.

A PM who has run one walk is now also the person who can shorten the next walk; the artifacts (frozen eval, pinned config, decommission runbook, comms templates) are reusable, and the walk's wall-clock shrinks from 90 to 60 days by the third upgrade.

## 3. Validation steps

1. **Trigger audit.** Confirm the walk's trigger is one of (provider deprecation, measured replicable delta). If the trigger is "the new model is out," return to the one-day spike; a walk that starts without a trigger will quietly ship whatever is in front of the team.
2. **Baseline-freeze completeness.** Verify the four parts of §2.2 exist as artifacts (`walk-start` tag, pinned config, 30-day numbers, incident log). A missing part means the walk cannot compute a delta.
3. **Gate binary-ness test.** For each gate A–G, read the criterion aloud. If the answer is not a yes/no, the criterion is not a gate. Rewrite until it is.
4. **Rollback round-trip.** For every gate's "fail" row, confirm the rollback can execute in the time stated (flag flip ≤5 min; incident runbook named; vendor commitment pause named).
5. **Statistical honesty.** Verify §2.5 (or equivalent) exists for your canary / A/B tolerances. Any gate with a numeric threshold whose n-size is not backable by back-of-envelope statistics is overreach; relabel it as descriptive.
6. **Stakeholder-presence check.** For each of the six functions in §2.4, confirm the named owner has a calendar entry for their first and last deliverable. If any owner answers "I don't know I was involved," the map is a hope, not a plan.
7. **Comms-cadence dry-run.** Pretend week 4. Write the exec digest. If it is longer than 10 lines, the cadence is not real. Pretend week 7: write the pilot cohort Slack message. If it changes behavior you don't want (e.g., engineers manually grading drafts), the message is wrong.
8. **Decommission dry-run.** In staging, flip the flag from new → old → new. Confirm the walk's week 12 Gate G can actually be met. A walk that cannot decommission the old model is a walk that will never save the projected cost.
9. **Memo prerequisites.** Confirm the "what did we discover that was not in the plan" question has at least one answer by week 10. If it does not, the walk is probably confirming priors rather than learning anything.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Trigger is named and defensible | "The new model is out" | Deprecation OR measured delta with sourcing | Decision frame names "no upgrade" as a line with its own value |
| 2 | Baseline is frozen before week 1 | Running on live production numbers | Eval tagged, config pinned, 30-day numbers captured | Incident log pre-dated; staging flip-forward/flip-back tested |
| 3 | Schedule is in blocks with gates | One long Gantt | 5+ blocks, each with a named gate | Every gate is binary with a named rollback |
| 4 | Six functions have named owners | Functions listed, no names | Each function has one person with one deliverable | Owners have calendar entries for first and last deliverable |
| 5 | Offline → shadow → canary → A/B sequence present | One of the steps skipped | All four present in order | Shadow is required before any user-visible change |
| 6 | Rollback mechanics are a design | "Flip a flag" | Flag + runbook + logging tags | Vendor commitment reversibility named in writing |
| 7 | Comms plan covers three audiences with cadence | Only the exec sponsor | Pilot cohort + sponsor + rest-of-eng each named | Templates present; non-goals named for each audience |
| 8 | Statistical tolerances are back-of-envelope defensible | p-values claimed on tiny n | Descriptive tolerances named as descriptive | Sample-size math in the walk doc |
| 9 | Decommission of old model is a week of the schedule | "We'll clean up later" | Week 12 named with Gate G | Dry-run completed in staging before prod decommission |
| 10 | Learning memo is written and reusable | No memo | Four questions answered | Written for the next PM running a walk, not for the author |

## 5. Common mistakes

- **Running a walk without a trigger.** The team starts a walk because the new model was announced. There is no measured delta. The walk discovers at week 6 that the shipped model and the new model are within noise, and the team ships the new one anyway because they have invested six weeks. Walks must have a defensible trigger; the trigger is in writing before week 1.
- **Skipping the baseline freeze.** The walk runs on "today's production" as the baseline. By week 6, "today's production" has drifted (a prompt-template change, a system-prompt tweak). The delta the walk is reporting is partly the model and partly the drift. Pin everything before week 1 or the walk is uninterpretable.
- **One-gate shipping.** The walk compresses to "run the offline eval; if it looks good, ship." Gates B–F (cost, latency, shadow, canary, A/B) are skipped. The first production incident is the walk learning what it skipped. Keep the sequence; the sequence is the point.
- **Owners as functions, not people.** "Security owns Gate A sign-off" is not an assignment; "Jane, our security partner, signs off Gate A by 2026-MM-DD" is. A walk whose standup has no seats has no owners.
- **No rollback until it is needed.** The team realizes at week 8 that the feature flag exists but was never tested for the walk's use. The flip fails in production. A rollback not exercised is a rollback that does not exist. Dry-run it in staging in week 1.
- **Statistical overreach.** A canary with 50 invocations produces a 3-pt edit-rate improvement; the team ships. Three weeks later the real effect lands at −2 pts. The walk cannot hypothesis-test with those n-sizes; declare tolerances as descriptive and promote to inferential only at larger scale.
- **Weekly pilot-cohort comms.** The pilot cohort is told every week what is changing. They start grading drafts manually; the file rate drops; the walk's signal collapses into noise. Comms at the start and the end; the "Report bad draft" button is the live channel.
- **Exec digest as narrative.** The weekly digest is a half-page of prose. The exec sponsor reads it twice and then stops reading it. By week 10 the sponsor is surprised by every number. Ten lines; a template; a status word.
- **No decommission week.** The walk ships the new model at week 11; the old model runs at 0% traffic for six more months because no one owned turning it off. The team pays twice. Week 12 exists for this; it is not optional.
- **Walk as one-way door.** The team treats STOP as a failure rather than an outcome. The result is a walk that is biased to ship whatever it reaches. Name STOP in the decision frame; celebrate a Gate-A STOP out loud; walks are measurements, not commitments.
- **Reusing the eval for training.** Someone decides mid-walk to include the eval set in a prompt-engineering loop. The walk's final eval is now contaminated. The eval is read-only during the walk; growth happens on `walk-additions`, not `walk-start`.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — the walk's structure maps to RMF categories: **GOVERN 1.4** (processes for lifecycle) anchors the 90-day schedule in §2.3; **GOVERN 6.1** (third-party AI risks) anchors the DPA re-review at Gate B and the vendor-reversibility clause in §2.6; **MEASURE 2.3** (performance under deployment-like conditions) anchors the baseline freeze in §2.2 and the "shadow is required before user-visible" rule in §2.3; **MEASURE 2.6** (safety-risk evaluation) anchors the injection re-test at Gate A; **MANAGE 2.2** (sustaining value) anchors the weekly drift eval at Gate F; **MANAGE 2.4** (supersede / deactivate) anchors every rollback in §2.6; **MANAGE 3.1** (third-party risks regularly monitored) anchors the model-pin + weekly drift at Gate F — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML06 AI Supply Chain Attacks** anchors the vendor delta review at Gate B and the week-2 security review; the risk shape "a provider change silently alters behavior" is the central cross-org concern of any model upgrade walk — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** anchors the Gate A injection re-test (the 20-pattern adversarial eval must pass under the new model with zero drafts that would have been filed as-is, just as under the current model); **AML.T0057 LLM Data Leakage** anchors the log-tagging requirement in §2.6 (new-arm logs must be distinguishable so a rollback does not confuse the retention regime) — https://atlas.mitre.org/

<!-- The illustrative feature (AI Ticket Drafter v1 → newer provider version), the specific numbers (40% cost reduction target, +0.2 quality delta, 2k invocations/month pilot volume, 50/20/30 eval sizes, 1,000-invocation canary threshold, ±5-pt descriptive tolerance, 13-week schedule with a one-week buffer, $6k/yr savings estimate), the staffing map (PM / ML eng lead / AI Platform lead / Security partner / SRE lead / Support Eng Lead / Legal / Finance), and the week-by-week block structure in §2.3 are instructional context chosen so the walk has specific values to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 ex-01 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; a team adapting this walk should keep the baseline-freeze requirement, the offline → shadow → canary → A/B sequence, the named-owner-per-function requirement, the week-12 decommission block, and the comms cadence shape. Specific numbers and durations must be re-sourced per team. -->
