# Exercise 02 — PM Ladder Positioning Self-Review

## 1. Solution overview

A PM career ladder is a flat document — a grid of levels (IC2, IC3, IC4 …) crossed with competencies (product sense, execution, impact, leadership) — and every PM will at some point be asked to position themselves on it. The question is asked with different framing ("where do you think you are?", "what's your next level look like?", "am I ready to be promoted?"), and it is asked by different people (manager, skip-level, promotion committee, next-company interviewer), but the answer the PM gives is the same shape every time: a self-positioning with evidence. The AI-PM twist is that the ladder most PMs have access to was written before AI was in every roadmap, so the "AI-ness" of the PM's work must be mapped back onto a ladder that does not, by construction, speak about it.

A **ladder positioning self-review** is the artifact that does this well. It is not a promotion packet (that is written by the manager, after this exercise, with different evidence and a different audience) and not a resume (that is written outward, for the market, with no ladder in sight). It sits in between: a PM-authored, honest-to-the-point-of-uncomfortable document that answers three questions in writing:

1. On the ladder as written, where am I?
2. For every competency, what evidence proves that placement — specifically from AI work?
3. What is the single level-up move that unblocks the next level, and what is the evidence I don't yet have?

The worked answer walks the running Drafter-pod PM (same persona as mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 / mod-011 ex-01) through a self-review against a six-level applied-PM ladder (IC2–IC7, Head/Director). The ladder is instructional; the method is reusable.

The seven moves of the self-review:

1. **Pick the ladder.** Your company's, a publicly available reference, or a composite. Name it, don't invent it mid-exercise.
2. **Translate every competency into an AI-work equivalent.** The ladder was written without AI in mind; the PM's job is the mapping.
3. **Position on the ladder.** Per competency, not per level. The self-placement is a vector, not a single level.
4. **Produce the evidence table.** For every placement, one named artifact; for a level-up argument, two.
5. **Identify the level-up move.** A single, writable, done-in-six-months artifact — not a laundry list.
6. **Name the missing-evidence gap.** The evidence you don't have that the next level requires. This is where the exercise earns its cost.
7. **Decide the audience and cadence.** Who reads the review, when, and what they're expected to say.

Grounding. The "AI-aware" competency mapping leans on **NIST AI RMF** sub-categories: the ladder's *product-sense* and *impact* competencies map to **MAP 1.1** (purpose and context) and **MAP 3.1 / MEASURE 1.1** (benefits and metrics); *execution* maps to **GOVERN 1.4** (lifecycle processes) and **MANAGE 2.4** (deactivation mechanisms); *stakeholder leadership* maps to **GOVERN 2.1** (roles and responsibilities); the "AI technical fluency" dimension names **OWASP Machine Learning Security Top 10** (notably **ML03**, **ML06**, **ML09**) and **MITRE ATLAS** (notably **AML.T0051**, **AML.T0057**) as the vocabulary a PM at IC5+ is expected to use without translation. Only these three sources are authoritative in the solution. Ladder level names, level-expectation text, the running PM's placement vector, company-size norms, and the mapping between company-specific and public ladders are instructional context — any PM running the exercise substitutes their own ladder.

## 2. Worked answer and implementation

### 2.1 Picking the ladder (and refusing to invent one)

The PM's first temptation is to write a custom AI-PM ladder from scratch. This is almost always the wrong move: the ladder the PM lives inside — the one their manager and promotion committee read — is the one they'll be reviewed against, and a self-review against an invented ladder is a self-review against a counterfactual.

The hierarchy of ladder sources, in order of preference:

| Source | When | Caution |
|---|---|---|
| Your current company's published PM ladder | Default. If it exists, use it, even if it's missing AI-specific language. | Many ladders describe "senior PM" in two paragraphs; the self-review surfaces where the ladder is underspecified. |
| A sister team's / recently-rewritten ladder | If yours is being rewritten or hasn't been published, borrow the closest internal equivalent. | Flag it: your manager will read your placement against the ladder *they* use, not the one you borrowed. |
| A public reference ladder | When no internal ladder exists (startup <50 people, PM org just forming). Use a well-known public reference and name it. | Public ladders over-index on big-company shapes; don't adopt one wholesale if your company is smaller. |
| Composite / custom | Last resort. Write one only after reading at least three others. | Easy to pattern-match "I'm an IC6" from a composite that was built to flatter yourself. |

The running PM uses their company's published PM ladder (illustrative, instructional):

```
──────────────────────────────────────────────────────────────────────
PM Career Ladder — Applied Product Org
──────────────────────────────────────────────────────────────────────
Levels:            IC2 (Associate PM) → IC3 (PM) → IC4 (Senior PM) →
                   IC5 (Staff PM) → IC6 (Principal PM) → IC7 (Senior
                   Principal PM) → Director (separate track).
Competencies:      (A) Product sense
                   (B) Execution and craft
                   (C) Measurable impact
                   (D) Cross-functional leadership
                   (E) Scope and ambiguity
                   (F) Technical fluency (added 2025)
Review cadence:    Semi-annual self-review + manager calibration.
──────────────────────────────────────────────────────────────────────
```

### 2.2 Translating each competency into an AI-work equivalent

The ladder was mostly written before AI-PM work was a distinct practice; "technical fluency" was tacked on as competency (F) in 2025. The self-review's first move is to map each competency into the AI vocabulary without redefining the levels. The PM writes, for each competency, a one-sentence translation:

| # | Competency | PM-ladder definition (abbreviated) | AI-work translation the PM commits to |
|---|---|---|---|
| A | Product sense | "Picks the right product bets; sees the problem clearly before the solution." | For AI work: picks the right *task framing* (classification / generation / retrieval / routing — not "AI") before picking the model; sees the data reality before the demo. |
| B | Execution and craft | "Ships. Writes crisp docs. Keeps a team moving." | For AI work: spec includes data reality, failure bar, autonomy level, kill switch; eval exists before the feature flag flips. |
| C | Measurable impact | "Metric moved, baseline-ful." | For AI work: launched metric is paired with its hard-gate counterpart (quality + injection + PII + latency), not metric-alone. |
| D | Cross-functional leadership | "Earns trust across eng, design, data, go-to-market." | For AI work: trust of ML engineers (they estimate from your spec) + Legal / Sec (they sign off without a last-minute escalation). |
| E | Scope and ambiguity | "Owns bigger, blurrier problems; invents structure." | For AI work: owns the autonomy / HITL structure (mod-006), the responsible-AI review (mod-009), and the cross-org walk (mod-010 ex-02). |
| F | Technical fluency | "Converses with engineers at the right abstraction." | For AI work: names tasks, evals, risks (OWASP ML / ATLAS) in the engineer's vocabulary; discusses cost / latency / unit-economics. |

The translation is written **in advance** of the self-rating. Writing it later tempts the PM to shape the translation around the placement they want. Writing it first forces the ladder to be the source of truth.

### 2.3 Positioning — a vector, not a level

The PM rates themselves per competency on the ladder's level scale (IC2–IC7), producing a *vector* like (IC5, IC5, IC5, IC4, IC4, IC5). The vector is more honest than a single level: most PMs are not uniformly one level across all competencies, and the uneven profile is the whole input to the level-up plan.

The rating rule uses two anchors:

- **Artifact anchor.** For a rating of ICn, the PM points to one artifact at that level from AI work in the last 12 months.
- **Peer anchor.** For a rating of ICn, the PM privately asks: "would I stand up for this placement if the promo committee was reading my packet?" If the answer is a hedge, downgrade.

The running PM's positioning:

```
──────────────────────────────────────────────────────────────────────
Self-Positioning Vector — PM Career Ladder
PM (self):   <name>            Date: 2026-MM-DD
Current level on record: IC4 (Senior PM) — 18 months.
──────────────────────────────────────────────────────────────────────

Competency                          Rating       Trend
────────────────────────────────────────────────────────
A  Product sense                     IC5         Rising
B  Execution and craft                IC5         Rising
C  Measurable impact                  IC4         Flat
D  Cross-functional leadership        IC5         Rising
E  Scope and ambiguity                IC4         Rising
F  Technical fluency                  IC5         Rising

Vector: (IC5, IC5, IC4, IC5, IC4, IC5)

Narrative: three competencies (A, B, F) are solidly at IC5 with named
artifacts. Two (D, E) are credibly IC5-trending but have only a single
anchor artifact each. One (C — measurable impact) is still IC4,
because the Drafter launch is <3 months post-GA and its business
impact is a projection, not a measured number. IC5 promotion case is
*weak until C catches up*; the level-up plan in §2.5 targets exactly
that gap.
──────────────────────────────────────────────────────────────────────
```

Three rules the PM applied while rating:

- **A single, in-progress, un-measured launch is not an IC5 "impact" artifact.** The Drafter is live, the hard gates passed, but the ≥20% time-to-ticket drop (mod-010 ex-01 metric M2) is not yet confirmed. Honest placement is IC4 with a trend arrow.
- **"Rising" is not a rating.** The trend arrow is a prediction for the next review, not a hidden bonus half-level.
- **Downgrade on a vague artifact.** If the artifact at the claimed level is "lots of docs," the rating is one level lower. Named artifacts (the Drafter spec; the 90-day walk doc; the responsible-AI review in mod-009) are what the committee reads.

### 2.4 The evidence table

The positioning vector is defensible only if each entry has at least one named artifact from the last 12 months. For a *level-up* argument (a claim that places you above your current level of record), the bar is two.

```
──────────────────────────────────────────────────────────────────────
Evidence Table — PM Ladder Self-Review
──────────────────────────────────────────────────────────────────────

(A) Product sense  —  rated IC5
    Anchor 1: mod-010 ex-01 ML-engineer-ready spec. Framed the ask
              as "conditional text generation, NOT classification,
              NOT retrieval" — the framing survived three scoping
              challenges without change.
    Anchor 2: mod-008 discovery synthesis. Reframed the VP's ask
              ("faster tickets") into a time-to-filed-ticket metric
              with a measured baseline before any scoping.

(B) Execution and craft  —  rated IC5
    Anchor 1: Drafter v1 spec and launch (mod-003 / mod-005).
              Shipped on the quarter it was promised, including
              kill-switch and runbook.
    Anchor 2: mod-010 ex-02 90-day model-upgrade cross-org walk —
              ran the walk end-to-end with a documented rollback.

(C) Measurable impact  —  rated IC4  (held back — see §2.3)
    Anchor 1: Drafter v1 M1 hard gates (quality ≥3.5/5; 0/20
              injection pass; PII eval 100%) — all passed at GA.
    Anchor 2 (missing): Drafter v1 M2 time-to-ticket delta
              confirmed on the pilot cohort over the pilot month.
              The projection is +20% but not yet measured.
    Explicit gap: C can plausibly be rated IC5 once M2 is in.

(D) Cross-functional leadership  —  rated IC5
    Anchor 1: mod-009 ex-01 responsible-AI review signed off by
              Legal / Sec / SRE without escalation.
    Anchor 2: mod-010 ex-03 engineer-agent collaboration norms —
              co-signed by every engineer in the pod, SRE, and the
              customer owner.

(E) Scope and ambiguity  —  rated IC4
    Anchor 1: mod-006 autonomy-ladder decision for the Drafter;
              the "Suggest" choice is defended through the HITL,
              kill switch, and escalation chain.
    Anchor 2 (missing): a second blurry problem of equivalent
              scope. The Drafter is the only such artifact.
    Explicit gap: IC5 at E needs a second ambiguity-owned problem;
              the level-up plan targets it.

(F) Technical fluency  —  rated IC5
    Anchor 1: Drafter failure-bar section (mod-010 ex-01 §5) using
              OWASP ML03 / ML06 / ML09 and ATLAS AML.T0051 /
              AML.T0057 without a glossary.
    Anchor 2: mod-007 LLM-fluency exercises — can discuss cost
              and latency trade-offs for the Drafter in the ML
              engineer's vocabulary.
──────────────────────────────────────────────────────────────────────
```

Notice the "(missing)" entries — the PM names, in writing, what evidence the positioning doesn't yet have. A self-review that silently claims IC5 without a second anchor is a packet that will fail calibration; naming the missing anchor is both honest and the input to §2.5.

### 2.5 The level-up move

The PM is at IC4 of record with a mostly-IC5 vector. The level-up move is **one** concrete, writable, done-in-six-months artifact that closes the two load-bearing gaps (C and E) at the same time. "Many small things across competencies" is not a level-up move; it is drift.

The running PM's level-up move:

```
──────────────────────────────────────────────────────────────────────
Level-Up Move — IC4 → IC5
Target: deliver a measured C and a second E anchor with one project.
──────────────────────────────────────────────────────────────────────

Move:      Lead the Drafter v1.1 scope — the retrieval-over-past-
           tickets extension — end-to-end: framing, cross-org walk,
           responsible-AI re-review, and (critically) the business-
           impact measurement memo for v1 at month 3 post-GA.

Why this move closes BOTH C and E:
   - C (impact): the month-3 memo is where the v1 M2 metric is
     measured and reported. A projection becomes a number.
   - E (scope and ambiguity): v1.1 is a second blurry problem of
     equivalent scope, deliberately picked to be NOT the same shape
     as v1 — retrieval forces data-reality, consent, and ranking
     decisions v1 did not need.

Scope boundary (what this move does NOT include):
   - Managing other PMs. (That is Director-track; see §2.6.)
   - Owning the vendor-gateway platform work. (That is platform PM.)
   - Any growth-funnel work on the Drafter. (Not the scope here.)

Done criteria (the review-visible outcomes):
   - Drafter v1 month-3 memo circulated to VP of Support, with the
     measured M2 delta, confidence interval, and the single-slide
     exec summary.
   - Drafter v1.1 ML-engineer-ready spec (per mod-010 ex-01 shape)
     signed off by ML eng lead and Legal.
   - Drafter v1.1 90-day cross-org walk run (per mod-010 ex-02)
     with a documented rollback event or near-miss (negative result
     is acceptable — "we rolled back cleanly" is an IC5 artifact).
   - Written retrospective comparing v1 and v1.1 framings — what
     the PM learned about AI-feature ambiguity.

Timeline:  6 months. The review that promotes the PM reads this
           packet; the PM writes the packet at month 5.

Risks:     M2 does not improve. In that case the memo reports the
           negative result honestly and explains why — a non-moving
           metric with a credible reason is still an IC5 artifact;
           a hidden non-moving metric is not.
──────────────────────────────────────────────────────────────────────
```

### 2.6 The missing-evidence gap

The PM lists, in writing, the evidence the current trajectory does *not* produce. This is the section the promo committee flags if the self-review is missing it, because its absence suggests the PM has not thought about the gaps beyond "I did a good thing, promote me."

```
Missing evidence for IC5 that the level-up move does NOT produce:
    - Evidence of a cross-team re-use of a Drafter pattern. The
      Drafter's prompt-architecture, eval harness, or kill-switch
      runbook has not been borrowed by another pod. (Not a bar at
      IC5, but valuable at IC6; noted.)
    - Evidence of mentoring another PM through an AI feature. The
      IC5 ladder expectation on (E) scope and (D) leadership
      nominates mentorship as a signal; no artifact yet. Scheduled
      to be the IC5 → IC6 move, not this one.

Missing evidence for Director-track that will NEVER be addressed:
    - Managing a team of PMs. The PM's search shape (mod-011 ex-01)
      explicitly rules this out; the ladder's Director track is not
      the PM's trajectory and this review does not pretend otherwise.
```

Naming the Director-track refusal is as important as the level-up move. Many self-reviews silently drift toward the Director column because it is the "higher" column; naming that this PM is not on that track keeps the level-up plan from drifting into people-management artifacts that would not count.

### 2.7 Audience and cadence

The last move is the mechanics of the artifact:

| Question | Answer (for the running PM) |
|---|---|
| Who reads this? | The PM's manager, before the PM's promotion case is written. The PM shares the draft; the manager pushes back on any over-claim. |
| What is the manager's job while reading? | Identify any rating the PM has over-claimed (not under-claimed); confirm the level-up move is scoped correctly; flag any evidence that would surface in committee the PM has not thought about. |
| How long? | 2 pages maximum. If it is 5 pages, the signal is diluted. |
| How often? | Semi-annually, aligned to the ladder's review cadence. On a role change or an unexpectedly big launch, out-of-cycle. |
| Where does it live? | A durable location the PM revisits (not in a buried email thread); the PM re-reads the artifact before every 1:1 that touches career. |

### 2.8 The three shapes the self-review is NOT

As with the interview-surface exercise, the artifact is defended by what it is deliberately not.

- **The promo packet.** The packet is written outward, to a committee, by the manager; it is longer, has peer quotes, and is framed as advocacy. The self-review is the input.
- **The 1:1 vent.** The self-review is written when the PM is not in a reactive moment; a self-review drafted the week after a bad sprint is almost always miscalibrated downward. If the PM is upset, it is the wrong week to write this.
- **The LinkedIn narrative.** The ladder uses your company's (or a reference) vocabulary; LinkedIn uses the market's. The two documents are not the same artifact and should not be forced into one.

## 3. Validation steps

1. **Ladder source named.** Confirm §2.1 names which ladder is in use (company, sister-team, public reference, composite). An unnamed ladder is an invented one; discount the whole review.
2. **Translations written before ratings.** Confirm §2.2 competency translations are dated before the ratings in §2.3. If they were written simultaneously (or after), re-write them first.
3. **Vector sanity.** If the vector is uniform (all the same level), the review is probably flattering. Non-uniform vectors with explicit "trend" markers are the realistic shape; a uniform vector is a yellow flag.
4. **Named artifact per rating.** For every entry in §2.4, confirm the artifact is named, dated, and linkable. An un-linkable artifact is an inflated rating.
5. **Two anchors for level-up claims.** For every entry that claims a level above the PM's current level of record, confirm two anchors exist OR the "(missing)" line is explicit.
6. **One-move discipline.** Confirm §2.5 is a single move that closes at least one competency to a measured outcome; the test is: *can a manager scope it in one meeting?*
7. **Missing-evidence section.** Confirm §2.6 lists at least one piece of evidence the current trajectory does not produce. A self-review with no gaps is a self-review by someone who is not reading honestly.
8. **Director-track refusal (if applicable).** Confirm the review explicitly names whether the PM is on the IC track or Director track. Silence on this is where reviews drift.
9. **Length.** 2 pages or fewer. If it is 5+, strip the narrative, keep the evidence table and the level-up move.
10. **Manager round-trip.** The manager reads the review; the PM gets the manager's written reaction (not just "looks good"). Expected shape: one agreement, one push-back, one question.
11. **Six-month re-read.** The PM re-reads the review at the next ladder review cycle. If the level-up move happened and the metrics moved, the artifact earned its keep.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Ladder source named and sourced | Invented ladder | Real ladder named | Also: a note on its limitations (where it's underspecified for AI PM work) |
| 2 | Competencies translated into AI-work equivalents in writing | No translation | 4+ competencies translated | All competencies translated before rating; translations dated |
| 3 | Positioning is a vector, not a single level | One number only | Per-competency ratings | Also: trend markers, explained |
| 4 | Each rating has a named artifact | Narrative only | One artifact per rating | Two artifacts for level-up claims; artifacts linkable and dated |
| 5 | Honest downgrade present | Everything inflated | One honest downgrade | Two or more downgrades, each with a reason |
| 6 | Level-up move is one project, not a basket | 5+ initiatives | One project with done criteria | Also: scope boundary, risk, negative-result tolerance |
| 7 | Missing-evidence gap explicit | None | At least one | Also: separation of "will address later" vs. "will never address" |
| 8 | Director-track position explicit (if relevant) | Silent | Named | Also: consistency with other career artifacts (mod-011 ex-01, ex-03) |
| 9 | Technical fluency anchored to OWASP / ATLAS / NIST | Jargon-only | 2+ references used naturally in evidence | References used to explain a decision, not to garnish one |
| 10 | Artifact short, dated, audience-named, cadence-set | Undated / unaudienced | Dated and audience named | Also: re-read cadence, expected shape of manager response |

## 5. Common mistakes

- **Inventing a ladder mid-exercise.** The "custom" ladder flatters the author in subtle ways the author doesn't notice. Use the one the committee reads; if you don't like it, that's a separate (longer) conversation with your manager.
- **Writing the translations after the ratings.** The AI-work translations shape the ladder; written after, they reverse-justify a rating. Write first.
- **Uniform vector.** "IC5 across the board, trending IC6." If the PM is honestly uniform, they are unusual; nearly every self-review should be uneven, and the unevenness is the whole input to the level-up move.
- **Missing artifact for a level-up rating.** "I'm IC5 on D because I lead well." Not a line. "I'm IC5 on D because I got Legal / Sec / SRE sign-off on the Drafter without escalation" is a line. Replace adjectives with artifacts.
- **Over-claiming on a single-launch metric.** A projection is not a measurement. An M2 of "+20% expected" does not clear an IC5 impact bar; wait or state the uncertainty.
- **Laundry-list level-up plan.** Five projects in six months is not a plan; it is a wish-list. Cap at one project that moves two competencies; add a second only if it is genuinely independent.
- **No negative-result tolerance.** A level-up move that only succeeds if the metric moves is a move that penalizes honesty. Include the "metric did not move for a credible reason" outcome explicitly.
- **Drifting toward the Director column.** A review that quietly adds "started mentoring, led a working group" alongside IC artifacts is probably two reviews stitched together. Pick a track and say so.
- **Writing it in a reactive week.** A self-review drafted after a bad launch week is calibrated by that week; a review drafted after a flattering comment is calibrated upward. Write on an ordinary week.
- **Hiding the missing-evidence section.** The gap section is the section a good committee reads first. Omitting it reads as "this author did not think about what they don't have."
- **Treating the review as a packet.** It is not. The packet is written by the manager later. This is the raw input; the raw input is allowed to be shorter and less polished than the packet will be.
- **Shipping it once, never updating.** If the ladder changes (companies rewrite ladders every 12–24 months), the review is stale; if the PM's role changes, the review is stale. Both trigger a rewrite, not a touch-up.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors the AI-work translation of ladder competencies. Product sense / impact map to **MAP 1.1** (purpose and context), **MAP 3.1 / MEASURE 1.1** (benefits documented, metrics selected). Execution maps to **GOVERN 1.4** (lifecycle processes), **MANAGE 2.4** (deactivation). Cross-functional leadership maps to **GOVERN 2.1** (roles and responsibilities). Scope-and-ambiguity leans on **MAP 5.1** (impact identification) and **MEASURE 2.3 / 2.6** (safety and performance evaluation). A PM positioning themselves at IC5+ is expected to use this vocabulary without translation when evidence is discussed. https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors the "technical fluency" competency. A PM at IC5+ is expected to name **ML03 Model Inversion Attack**, **ML06 AI Supply Chain Attacks**, and **ML09 Output Integrity Attack** in a feature discussion without defining them for the room. https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — the adversary-oriented counterpart to OWASP ML Top 10. **AML.T0051 LLM Prompt Injection** and **AML.T0057 LLM Data Leakage** are the two anchors applied-AI PMs are most often asked about in ladder-calibration conversations touching risk. https://atlas.mitre.org/

<!-- The illustrative six-level IC ladder (IC2 Associate PM through IC7 Senior Principal, with a separate Director track) and its six competencies (product sense, execution and craft, measurable impact, cross-functional leadership, scope and ambiguity, technical fluency) are instructional context — a defensible shape chosen so the self-review has specific levels to position against. Any PM running the exercise substitutes their own company's ladder. The running PM's current-level-of-record (IC4), positioning vector, Drafter month-3 memo timing, and level-up move specifics are instructional context chosen so the exercise has concrete values to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 / mod-011 ex-01 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; a learner running the exercise should keep the seven-move structure, the translate-then-rate order, the vector-not-level discipline, the named-artifact bar, the single-move level-up shape, and the explicit missing-evidence section. The specific level counts, competency counts, and timelines are reasonable defaults, not hard requirements. -->
