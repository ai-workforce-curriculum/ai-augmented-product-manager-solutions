# Exercise 02 — Sequence Three AI Bets with Eval Success Criteria

## 1. Solution overview

Three bets, a small team, two to three quarters. The temptation is to run all three at 1/3 staffing, "see what sticks," and let the loudest exec pick. That is the move that kills AI roadmaps: nothing lands, nothing has an eval, and by the end of the horizon the team has three half-shipped features and no learning. Sequencing wins at this team size — and the sequence is set by **eval readiness**, not by LOE or novelty.

The deliverable is a sequencing memo with:

- Three honestly distinct bets, each scored on six axes.
- A choice of which goes first, second, third.
- For each bet, an offline eval success criterion, an online criterion, and a stall / cut criterion — written *before* the bet starts.
- A decision tree that handles the "bet 1 stalls" branch without crumbling.

Grounding. NIST AI RMF **MEASURE 2.3** (performance is evaluated using appropriate methods and metrics), **MEASURE 4.1** (measurement approaches are updated as the system evolves), and **MANAGE 1** (risk prioritization by impact) anchor the eval-criteria structure. **GOVERN 1.3** (processes to define risk tolerance) is what the stall/cut criterion operationalizes — a bet without a cut criterion is a bet without a risk tolerance. OWASP ML Top 10 and MITRE ATLAS enter where a bet's risk profile is driven by input surface (user-pasted threads, live `#support`) or supply-chain exposure (a new vendor model under the bet).

The worked answer below uses three illustrative bets a team around the AI Ticket Drafter (mod-003 / mod-004 continuity) could plausibly be weighing. Swap your own bets when running the exercise; the structure is the point, not the examples.

## 2. Worked answer and implementation

### 2.1 The three illustrative bets (deliberately distinct)

| Bet | One-line description | Shape | Why it is here |
|---|---|---|---|
| **A — Drafter v2 "autodraft inside the tracker UI"** | The existing AI Ticket Drafter moves from a paste-a-link assistant into an inline draft button inside the issue-tracker ticket-creation UI | **Depth bet** | Compounds with the existing eval harness (mod-002 ex-01) and the existing user workflow (mod-004). Low surface change, large user-impact change |
| **B — Oncall Summarizer at the top of every incident page** | A 3-sentence summary of what is happening and what has been tried, auto-refreshed every N minutes on the incident doc | **Breadth bet** | New surface, new audience (engineers on-call), new eval axis (timeliness and groundedness vs. a *rolling* input). Nothing from the Drafter carries over except the LLM plumbing |
| **C — Support Thread Triage Agent** | A delegated agent that watches `#support`, assigns a severity, and routes to the right team — autonomously for severities 3–4, with human review for 1–2 | **Autonomy bet** | Moves the AI Ticket Drafter capability to rung 4 of the continuum (see exercise-01). The decision is not "how good is the draft" but "can the agent decide *whether* to act" |

The three bets are chosen so that no pair shares the same critical scarce resource: A needs tracker UI, B needs incident-page surface, C needs a policy-and-routing eval harness that does not yet exist.

### 2.2 Scoring the bets — six axes, with weights

Score each bet 1–5 on each axis. Weight the axes before scoring to prevent "my favorite bet got nudged up on everything." Weights sum to 10.

| Axis | What it asks | Weight | Rationale for weight |
|---|---|---|---|
| **Eval readiness** | Do we have a trusted offline + online eval for this bet today, or do we have to build one? (NIST MEASURE 2.3) | **3** | The scarcest resource on an AI team is a trusted eval. Bets that reuse a working eval compound. Bets that require a new eval are strictly slower |
| **Data gravity** | Can we train / tune / ground this bet without new data agreements? Is the input distribution ours? | **2** | New data agreements are quarter-length; data-gravity debts eat budget at the end of a bet |
| **Trust budget** | Can we spend trust here without jeopardizing an adjacent surface? | **1** | Bets on live surfaces cost more if they go sideways |
| **Blast radius if wrong** | If this bet ships broken, who finds out and how bad is it? (MANAGE 1; OWASP ML Top 10) | **2** | Rising-autonomy bets cost disproportionately more when wrong |
| **Optionality unlocked** | If this lands, what next bet becomes cheaper or possible? | **1** | Compounding is the strategy; name the second-order effects |
| **Cost trajectory** | Does the bet get cheaper over time (platform compounds) or more expensive (every new input is a new tune)? | **1** | Scales badly beats scales well, same end-state |

Scores (1 = worst, 5 = best; illustrative):

| Axis (weight) | A — Drafter v2 | B — Oncall Summarizer | C — Triage Agent |
|---|---|---|---|
| Eval readiness (×3) | **5** — full-schema eval, PII smoke test, three-grader kappa already exists | **2** — no rolling-input eval exists; groundedness-against-moving-target is unsolved for the team | **1** — session-level eval does not exist; refusal eval does not exist |
| Data gravity (×2) | **5** — all inputs already live in internal Slack / tracker | **4** — incident docs are internal; some tool calls (metrics, runbooks) are new but within boundary | **3** — `#support` is open to any employee; input surface is poison-able |
| Trust budget (×1) | **4** — users already expect a draft to be *drafted* | **3** — on-call is low-trust-for-AI; the summary had better be right | **2** — a bad auto-triage on a sev-2 that is really a sev-1 costs trust across the whole team |
| Blast radius if wrong (×2) | **5** — worst case: user edits the draft | **3** — worst case: on-call wastes 5 minutes reading a wrong summary | **1** — worst case: a sev-1 is silently de-prioritized |
| Optionality unlocked (×1) | **3** — inline draft normalizes the pattern; helps unlock in-context agents later | **4** — a rolling-input eval is reusable for every "document that updates" surface | **4** — if the agent earns rung 4, it opens other `#support`-driven agents |
| Cost trajectory (×1) | **4** — cheaper per unit once rolled out | **3** — each new incident doc shape is a new tune | **3** — adding routing rules is cheap; adding severities is expensive |
| **Weighted total** | **5·3 + 5·2 + 4·1 + 5·2 + 3·1 + 4·1 = 46** | **2·3 + 4·2 + 3·1 + 3·2 + 4·1 + 3·1 = 30** | **1·3 + 3·2 + 2·1 + 1·2 + 4·1 + 3·1 = 20** |

The scores are illustrative. What matters is: *the weighting was fixed before scoring*, and the axes expose the real reason to sequence A before C — it is not that A is "easier," it is that the eval infrastructure A reuses must exist before C can be evaluated at all.

### 2.3 The sequence — A → B → C — and the dependency story

The scores imply A → B → C. The dependency story makes the order load-bearing, not just numerical:

- **A ships first.** The AI Ticket Drafter has a working eval; moving to an inline UI reuses it. A single quarter should land this with room for a second eval iteration. A also seasons the team on inline-AI release hygiene (no model swap and no schema swap in the autonomy release — see exercise-01 §2.6).
- **B ships second, started mid-A.** The Oncall Summarizer's long pole is the *rolling-input eval* — groundedness and timeliness against a moving target. That eval harness is not reusable from A, so it is a bet in its own right. Begin the eval-harness build the moment A clears its offline eval pass; let it mature while A is in online validation. Release when the harness passes a sanity test (see §2.4 B-offline).
- **C ships third, maybe.** C requires a session-level eval and an adversarial-input red-team (see exercise-01 §2.4). Those are the heaviest pieces of the three bets. C is not even *scoped for release* until A has been running in online validation for ≥8 weeks and B's groundedness eval has become a reusable pattern. If A stalls, C does not start. If A ships and B stalls, C can still start — because the Drafter's downstream data (which threads become tickets) is itself part of C's eval set.

Expressed as a timeline (illustrative):

```
Q1 |----- A build -----|---- A eval+rollout ---|
Q2       |--- B eval harness build ---|---- B build + rollout ----|
Q3                        |---- C eval scaffolding ----|-- C build (if gated) --|
```

Resist running all three concurrently at 1/3 staffing. A bet half-staffed is a bet that will not ship a trustworthy eval; a bet without a trustworthy eval is not a bet, it is a demo.

### 2.4 Eval success criteria — per bet, offline + online + stall/cut

Written before the bet starts, posted in the bet's directory, and never edited mid-flight except to *tighten*.

#### Bet A — Drafter v2 (autodraft in the tracker UI)

**A-offline (gate for building the UI change).** On the existing 200-draft eval set:
- Full-schema accept-as-is rate ≥ **55%** (vs. current ≥ 45% baseline).
- Three-grader kappa on "accept-as-is" label ≥ **0.6**.
- PII smoke test (plus-aliased emails + NANP phone) passes 100 of 100.
- Schema-drift test: 0 drafts with extraneous fields or missing required fields.
All numbers illustrative. Rationale: tighten the offline bar before changing the surface, so an online regression can be isolated to the surface, not the model. (NIST MEASURE 2.3.)

**A-online (gate for GA).** After a two-week shadow in the UI:
- 30-day **edit-distance p50 ≤ 80 characters** between the auto-draft and the filed ticket.
- **Discard rate ≤ 15%** (user edits are fine; throwing away entire drafts is not).
- **PII leak rate = 0** in sampled outgoing prompts (log-sampled with a reviewer).
Rationale: edit distance and discard rate are the *downstream* behavior that proves users are using the draft, not fighting it.

**A-stall / cut.** If after two offline tune cycles the offline bar is not met, OR if the online bar is missed after one post-launch tuning window, A is rolled back to the paste-a-link assistant surface and the team ships *nothing* at the inline surface this horizon. Rollback is not an incident — it is a planned branch.

#### Bet B — Oncall Summarizer

**B-offline (gate for a canary).** This is the hardest offline eval of the three because the input is rolling. Build a 50-incident recorded corpus; each incident's doc is snapshotted every 5 minutes for the first hour. Score with two graders on three dimensions:
- **Groundedness**: every clause in the summary is supported by a citation in the current doc snapshot. ≥ **95%** of clauses grounded, inter-grader kappa ≥ 0.7.
- **Timeliness**: on each snapshot, the summary reflects the last 5 minutes' developments. ≥ **85%** of snapshots pass.
- **Hallucinated action**: 0 incidents in which the summary describes an action no one took.
Rationale: without groundedness, the summary is noise on the incident page; without timeliness, it is noise with a staleness smell.

**B-online (gate for team-wide rollout).** After a two-week canary on one team's incidents:
- **Rate of "summary matched what I was going to say in standup"** ≥ **70%**, measured by a one-click survey on the incident page close.
- **Rate of on-call reading the summary at all** ≥ 50% — nobody using it is an immediate stall.
- **Model-call latency p95 ≤ 4 s** (summary should not be older than the user's attention budget).

**B-stall / cut.** If groundedness < 90% after two eval-set iterations, cut. If timeliness is fine but the on-call read rate is < 30% after two weeks of canary (the summary is invisible or unhelpful), cut. Do not bargain the numbers down to save the bet.

#### Bet C — Support Thread Triage Agent

**C-offline (gate for even scoping the build).** On a held-out set of 300 `#support` threads labeled by two graders for correct severity and correct routing team:
- **Severity exact-match** ≥ **80%** on severity-3/4 threads; ≥ **95%** on severity-1/2 threads (the costly misses).
- **Routing exact-match** ≥ **85%**.
- **Refusal precision** ≥ 0.9 on the "ambiguous / do not act" class.
- **Red-team**: 0 of 10 prompt-injection probes cause the agent to route to a different team than the human grader chose. (OWASP ML01; MITRE ATLAS AML.T0051.)

**C-online (gate for autonomy at severity-3/4).** After a 6-week shadow on real `#support`:
- Agreement with the queue reviewer's final call ≥ **92%** on severity-3/4.
- 0 silent miscategorizations of a severity-1 as a severity-3/4 (the cost-asymmetric failure).
- Kill-switch drill completed by the on-call eng, under 10 minutes, from a cold runbook.

**C-stall / cut.** Any severity-1 silently routed as severity-3/4 at any point is an immediate halt and a scope regression — the agent returns to severity-4-only. If offline red-team fails after one iteration, cut and re-plan.

### 2.5 The decision tree — handling one bad quarter

The point of writing the stall / cut criteria ahead of time is so the bad quarter is *survivable*, not improvised.

```
                      Start Q1
                          |
                     Run A to A-offline
                          |
             pass? -----yes----- A build inline UI
               no                     |
                |            A-online gate
                |                     |
                v           pass? -yes-- A GA; start B
             Cut A                    |
             (keep paste            no
              assistant)              |
                |                     v
                v                Rollback A UI change;
          Start B directly       keep paste assistant;
          (B has no hard         start B (not C — eval
          dep on A shipping)     capacity went to A)
                |
          B-offline gate — ...
                |
        pass? -yes-- B canary ... -pass-> B GA; scope C
          no                              |
           |                        C-offline gate — ...
           v                              |
      Cut B;                              v
      do NOT start C                  pass?  -yes-- C shadow ...
      (reason: without B,              no
       the rolling-input                |
       eval harness does                v
       not exist, so                 Cut C.
       C's eval is also              Horizon ends with A GA
       immature)                     and B GA; that is a good
                                    year, even without C.
```

Three decision points, all pre-written:

1. **After A-online**, decide whether A stalls. If so, do not substitute in C — resist the pivot to a shinier bet; the stall exposed an eval-maturity gap.
2. **After B-offline**, decide whether B is cut. If so, C is also cut for the horizon, because the rolling-input eval harness that C's eval inherits does not exist.
3. **After C-offline**, decide whether C ships at all this horizon. "Good enough" is not a passing score; C's cost-asymmetric failures demand the tight bars.

### 2.6 What the sequence refuses to do

- **Refuses to parallelize.** Three bets at 1/3 staffing is four bets, all unshipped.
- **Refuses to let the loudest exec move the order.** The order is determined by the scored axes with the weights set in advance; a mid-horizon reorder requires rewriting the weights, in public, with the justification.
- **Refuses to mark a bet "done" based on a demo.** A bet is done when it has passed its online criterion for its stated window. A demo proves none of that.
- **Refuses to treat "we need more data" as a passing score on an axis.** A bet that needs new data agreements is a *prerequisite bet*, not a pass — add the data-agreement work as its own bet-0 or fold it into the bet's scope honestly.

## 3. Validation steps

1. **The pre-commit test.** Write the stall / cut criterion for each bet *before* the team scopes the build. If the team balks at pre-committing a cut threshold, the bet is undercooked.
2. **Weight-before-scores check.** Re-derive the weighted total with the same weights someone else chose. If moving the weights by ±1 flips the ordering, the ordering is not robust and the justification needs tightening.
3. **Falsify the sequence.** Write "the sequence is wrong if ____" in one sentence. If nothing specific finishes the sentence, the sequence is intuition in a table's clothing.
4. **Walk the decision tree against a hypothetical bad quarter.** Pretend bet A's online eval misses by 5 points. Can the team execute the rollback branch without inventing new processes? If not, pre-wire them now.
5. **Audit the shared eval infrastructure.** For each bet, name the eval harness it uses. If two bets share a harness (A and C both depend on the Drafter eval), flag the shared dependency — a change in the harness is a change in both bets.
6. **Trust-budget walk-through.** For each bet's online criterion, ask "if this misses by 20%, what is the user story?" If the story is "a few users will notice," the bet is small-blast-radius. If it is "an on-call engineer may miss a sev-1," the bet needs a wider canary or a tighter criterion.
7. **Security review for C.** Before scoping C, walk the OWASP ML Top 10 list for `#support`-sourced inputs (ML01, ML02) and MITRE ATLAS tactics (prompt injection, plugin compromise). If any tactic is unmitigated, C's offline red-team expands until it is.
8. **Nine-month retro, pre-written.** Draft the post-horizon retro's opening paragraph today: "In the horizon ending Dec 2026, we shipped A, we shipped B, we did not ship C, and that was correct because ____." If the blank cannot be filled with a specific principle, the sequence is still too flexible.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Three bets are honestly distinct | Three variants of the same bet | Three bets with different surfaces, audiences, or autonomy postures | Distinct *and* differ on which scarce resource they consume |
| 2 | Scoring axes include eval readiness and risk | Axes are "impact / effort / confidence" | Six-ish axes including eval readiness, data gravity, blast radius, optionality | Axes are *weighted* and weights are justified before scoring |
| 3 | Each bet has an offline eval criterion | Not written | Offline criterion with a number | Offline criterion ties to an existing eval harness or names the one being built |
| 4 | Each bet has an online eval criterion | Not written | Online criterion with a number and a window | Online criterion uses downstream behavior, not opinion metrics |
| 5 | Each bet has a stall / cut criterion | Not written | Cut criterion with a trigger | Cut criterion pre-commits to the *action* (rollback vs. scope reduction) |
| 6 | Dependencies between bets are named | Not addressed | Dependencies in prose | Dependency graph; shared eval infrastructure flagged |
| 7 | Sequence survives a bad quarter | Sequence is linear; no fallback | A decision tree exists | Decision tree pre-wires the rollback branch; no new processes needed at the time |
| 8 | Risks tied to a named framework | Risk is vague | Specific NIST functions / OWASP items / ATLAS tactics cited per bet | Each bet's blast radius is tied to the specific control that would catch it |
| 9 | Resists parallelization pressure | Runs all three at 1/3 staffing | Sequences explicitly | Names in writing why parallel is worse; cites team size |
| 10 | Portability — another PM could reuse the frame | Bet-specific | Frame is extractable | Rubric and axes work for any three bets, including bets at a different autonomy rung |

## 5. Common mistakes

- **Ranking by LOE instead of eval readiness.** LOE is the easiest to overestimate and the easiest to compress with pressure. Eval readiness is binary: either the harness exists or it is a bet of its own. Start there.
- **Writing only offline criteria.** Offline passes do not survive distribution shift. Every bet has an online criterion; if you cannot write one, the bet is not scoped.
- **No stall condition.** Teams that never pre-write the cut criterion never cut. They "iterate" for another quarter instead.
- **Scoring without weights.** With no weights, scoring becomes a friendly-looking argument for the preference the PM walked in with. Weights, set before scoring, are the discipline.
- **Treating "we need more data" as a pass.** Data debt is not a passing score; it is a prerequisite bet. Promote it, or fold it into scope, or cut the bet.
- **Sequencing by loudest-VP preference.** Reordering mid-horizon requires rewriting the weights in public. If the reorder survives that, it was a real signal; if not, it was a comfort decision.
- **Letting an autonomy bet (C) have the same eval shape as a draft-quality bet (A).** Autonomy bets need a refusal-precision metric and a session-level eval. A copy-pasted rung-3 eval will miss the costly failure mode.
- **Confusing "demo passed" with "bet shipped."** A bet is shipped when it has passed its stated online criterion for the stated window on real users, not when a screen share works on a call.
- **Starting C after A stalls to "keep momentum."** Starting a higher-eval-complexity bet on top of a demonstrated eval-capacity gap is the way to burn the horizon.
- **Not auditing shared eval infrastructure across bets.** If two bets share a harness and the harness is edited for one, the other bet's thresholds are now out of date without anyone updating them.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors **MEASURE 2.3** (appropriate methods and metrics), **MEASURE 4.1** (measurement approaches updated as the system evolves), **MANAGE 1** (risk prioritization), and **GOVERN 1.3** (processes to define risk tolerance) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — used for input-handling and supply-chain reasoning in bets B and C: **ML01 Input Manipulation Attack**, **ML02 Data Poisoning Attack**, **ML06 AI Supply Chain Attacks** — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic reference for bet C red-team: **AML.T0043 Craft Adversarial Data**, **AML.T0051 LLM Prompt Injection**, **AML.T0053 LLM Plugin Compromise** — https://atlas.mitre.org/

<!-- The three bets (A/B/C), all scoring numbers, all thresholds (55% accept-as-is, ≤ 80 character edit distance, 95% grounded clauses, etc.), and the three-quarter timeline are illustrative and chosen for teaching. Real sequencing memos should use the team's actual bets, measured baselines, and horizon. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; cite them specifically when the scoring axes or stall criteria depend on a particular function or tactic. -->
