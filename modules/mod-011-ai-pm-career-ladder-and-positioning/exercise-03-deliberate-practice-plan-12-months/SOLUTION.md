# Exercise 03 — Deliberate-Practice Plan — 12 Months

## 1. Solution overview

Most PMs who want to "level up at AI PM" end up with a reading list. A reading list is not a practice plan: it has no feedback loop, no artifact, no edge-of-ability reps, and the only way to measure progress is "did I finish the article." Twelve months on a reading list produces a PM who can talk about AI more confidently and still spec AI features the same way. Twelve months on a deliberate-practice plan — specific skill, specific rep, specific artifact, specific feedback — produces a PM whose next launch is visibly better than their last.

A **12-month deliberate-practice plan** is the artifact that converts "I want to be better at this" into reps that a manager, a mentor, and a future self can inspect. It sits between the 90-day interview gap plan (exercise 01) and the ladder self-review (exercise 02): the gap plan closes narrow surface items in time for a specific interview window; the self-review positions against the ladder for a specific promotion window; the 12-month plan is the broader practice regime from which both of those shorter artifacts draw.

The structure is drawn from the general practice-skill literature (Ericsson-tradition deliberate practice) adapted to PM work:

1. **A specific skill, not a topic.** "Prompt engineering" is a topic. "Reduce the Drafter prompt's injection-eval failure rate from 10% to 0%" is a skill with reps.
2. **Reps with feedback.** Each practice cycle produces an artifact that *somebody else* can score — self-grading tends to be too kind.
3. **Deliberate stretch.** The rep is one or two steps past where you are reliable, not five.
4. **Quarterly recalibration.** The plan is not immutable; the quarter-mark review re-weights skills based on what the first quarter revealed.

The worked answer walks the running Drafter-pod PM (same persona as mod-003 through mod-011 ex-01 and ex-02) through a full 12-month plan: four skill tracks, four months of initial rep design, quarterly recalibration, measured outcomes, and the two shapes the plan deliberately refuses (certification sprint, conference-speaker sprint).

The seven moves of the exercise, in order:

1. **Inputs.** Draw from the ex-01 gap plan and the ex-02 missing-evidence section — do not start from scratch.
2. **Pick 3–5 tracks.** Each track is one skill the PM commits to practicing for 12 months.
3. **Design the rep for each track.** What produces an artifact; what the feedback loop is; who scores it.
4. **Time budget.** Honest hours-per-week, honest leave for vacations, slack for the quarters that shift at work.
5. **Quarterly recalibration.** Four scheduled reviews; one may fold a track or add one.
6. **Measurement.** Per track, a start-of-year measurement and an end-of-year measurement. Not "did I do it" — "is the skill better."
7. **Refuse the two false shapes.** A plan is also what it refuses: no certification grind; no public-speaking grind unless tied to a feedback-rich artifact.

Grounding. The track that targets technical fluency / responsible-AI leans on **NIST AI RMF** sub-categories — **MAP 1.1 / MAP 2.1 / MAP 3.1 / MAP 5.1**, **MEASURE 1.1 / 2.3 / 2.6**, **GOVERN 1.4 / 2.1 / 4.1**, **MANAGE 2.4**. The security / risk track anchors to **OWASP Machine Learning Security Top 10** (notably **ML03**, **ML06**, **ML09**) and **MITRE ATLAS** (notably **AML.T0051**, **AML.T0057**) — the same anchors that appear in the mod-010 ex-01 spec's failure bar. Only these three sources are authoritative in the solution. Hours-per-week budgets, track counts, specific rep artifacts (monthly-memo cadence, 90-day cross-org walk, pairwise eval cadences), feedback cadences, and the running PM's current skill ratings are instructional context — a learner running the exercise substitutes their own.

## 2. Worked answer and implementation

### 2.1 Inputs — do not start from scratch

The 12-month plan draws from two artifacts the PM has already written:

- **Exercise 01 — interview-surface gap plan.** The 3–5 priority gaps (90-day horizon) become seeds for tracks on the 12-month plan — but they are *not* the tracks themselves. The 90-day gap is tactical (close enough for the next interview); the 12-month track is strategic (the next version of your craft).
- **Exercise 02 — ladder self-review, missing-evidence section.** The evidence the PM does not yet have (the second scope-and-ambiguity anchor; the mentorship signal; the cross-team re-use signal) seeds other tracks.

Starting from scratch — a blank page with "what should I work on this year" — produces a list anchored to the loudest topic, not to the gaps the PM has already identified honestly. The 12-month plan is the *union* of the ex-01 and ex-02 inputs plus one deliberate "stretch" track the PM adds knowing it is not justified by current artifacts.

### 2.2 Picking tracks — 3 to 5, no more

Fewer than 3 and the plan is a monoculture; more than 5 and the hours-per-week math does not survive a busy quarter. The running PM picks 4 tracks:

| # | Track | Primary input (ex-01 or ex-02) | Why this track for 12 months, not 90 days |
|---|---|---|---|
| T1 | **AI-feature impact measurement** | ex-02 competency C (measured impact, held at IC4) | The craft of pairing a shipped metric with its baseline, hard gates, and post-launch audit cannot be practiced in 90 days — it needs at least one full post-GA cycle on a real feature. |
| T2 | **Blurry-problem framing (scope and ambiguity)** | ex-02 competency E (missing second anchor) | A second ambiguity-owned problem of equivalent-to-Drafter scope takes a year to shape, not a quarter. |
| T3 | **Red-teaming and adversarial evaluation** | ex-01 gap D5 (red-team at 2 → 3) and D6 (drift at 2 → 3) | Red-teaming is a reps game; a quarter produces one artifact, a year produces four and a method. |
| T4 | **Mentorship — the AI-PM apprenticeship** | ex-02 missing-evidence (mentorship for IC6) + stretch | Not justified by current artifacts; deliberately picked as the stretch track. Teaches the PM their own craft in the process. |

Three tracks the PM considered and refused:

- **Certification track (e.g., cloud / ML certification).** Credential-chasing is not deliberate practice; the credential is a proxy for skill that the committee does not read. Dropped.
- **Public-writing track.** Publishing is valuable, but only as an *output* of practice — writing a Substack because "visibility" is marketing, not practice. The PM commits to writing *internally* about the tracks above, not to launching a blog.
- **Technical-depth track (build a model from scratch).** Fun, but not inside the applied-AI-PM shape (see ex-01 §2.1). The PM would be practicing for a role they refused in ex-01.

The three refusals are important to name. A 12-month plan is also defined by its absences.

### 2.3 Designing each track's rep — the deliberate-practice loop

For each track, the PM writes:

- **Rep cadence.** The unit of practice (weekly / monthly / per-launch).
- **Artifact per rep.** What is produced that another person could score.
- **Feedback loop.** Who scores it, on what rubric, within what delay.
- **Edge-of-ability specifier.** The dimension that is deliberately harder than last rep.
- **Measurement.** What the start-of-year and end-of-year reading looks like.

```
──────────────────────────────────────────────────────────────────────
Track T1  —  AI-feature impact measurement
──────────────────────────────────────────────────────────────────────
Rep cadence:        monthly impact memo on a shipped feature (either
                    the Drafter, or whatever the pod ships next).
Artifact per rep:   2-page memo with: measured metric, baseline,
                    confidence interval, hard-gate audit, negative-
                    result paragraph. One memo per month, dated.
Feedback loop:      PM's manager + the Drafter's ML eng lead.
                    Two-sentence written reaction within one week.
                    Rubric: did the memo distinguish a projection
                    from a measurement? Did the hard gates get
                    audited, not just referenced?
Edge-of-ability:    Month 3: include a measured negative result
                    (expected delta did not land) without hiding it.
                    Month 6: include a drift signal (post-GA quality
                    moved) with a proposed response.
                    Month 9: include a cost audit against the
                    constraint set (mod-010 ex-01 §4).
                    Month 12: include a decommission consideration.
Measurement:        Start: can produce a one-shot post-launch metric
                    paragraph (projection-aware, no hard-gate audit).
                    End:   can produce the full audit shape every
                    month, with manager / ML-eng confirmation that
                    the memos are a reliable input to roadmap bets.

──────────────────────────────────────────────────────────────────────
Track T2  —  Blurry-problem framing (scope and ambiguity)
──────────────────────────────────────────────────────────────────────
Rep cadence:        quarterly — one framing exercise per quarter on
                    a candidate v2 / v1.1 / v0 problem.
Artifact per rep:   a problem-framing memo following mod-010 ex-01's
                    §1-§8 shape, produced BEFORE the engineer meets
                    the problem. 1-2 pages.
Feedback loop:      the ML engineer who would build the feature.
                    Rubric: could they estimate from it in one
                    meeting? (The mod-010 ex-01 estimability test.)
                    Feedback within two weeks.
Edge-of-ability:    Q1: framing a similar-shape problem to v1 (easy).
                    Q2: framing a *different-shape* problem: a
                    retrieval problem, not a generation problem.
                    Q3: framing a cross-team problem — the engineer
                    is on another pod.
                    Q4: framing a problem WHERE THE CORRECT ANSWER
                    IS "don't build it." A deliberately refused-
                    feature memo is harder to write well than a
                    scoped-feature memo.
Measurement:        Start: one framing (v1 Drafter) in the PM's
                    history, validated post-hoc.
                    End:   four framings, three in different problem
                    shapes, one correctly-refused feature.

──────────────────────────────────────────────────────────────────────
Track T3  —  Red-teaming and adversarial evaluation
──────────────────────────────────────────────────────────────────────
Rep cadence:        monthly red-team on the Drafter (and later v1.1).
Artifact per rep:   an adversarial corpus addition (≥5 new patterns)
                    + a one-page after-action noting what the pattern
                    taught about the feature. Patterns are anchored
                    to a specific OWASP ML / ATLAS entry.
Feedback loop:      Sec partner on the pod. Two-sentence written
                    reaction. Rubric: is the pattern realistic? Does
                    the after-action change anything about the
                    feature — or is it a note nobody acts on?
Edge-of-ability:    Month 1-3: injection patterns (AML.T0051).
                    Month 4-6: data-leakage patterns (AML.T0057).
                    Month 7-9: supply-chain drift patterns (OWASP
                    ML06) — a *monitoring* rep, not a prompting rep.
                    Month 10-12: multi-pattern patterns ("injection
                    that opens a leakage path").
Measurement:        Start: the 20-pattern suite from mod-010 ex-01.
                    End:   a 100-pattern suite, a drift rep every
                    month, two multi-pattern patterns, and a
                    documented sec-partner post-mortem of one real
                    (or near-miss) incident the reps caught.

──────────────────────────────────────────────────────────────────────
Track T4  —  Mentorship (the AI-PM apprenticeship) — STRETCH TRACK
──────────────────────────────────────────────────────────────────────
Rep cadence:        a standing bi-weekly 1:1 with one more-junior PM
                    (or a PM new to AI work) who is building an
                    AI feature. The rep is the 1:1, not the "I
                    mentored X."
Artifact per rep:   a one-paragraph "what we talked about and what
                    I changed my mind about" note after each 1:1.
                    After 6 months, these notes become a short
                    "patterns I've seen when PMs first write an
                    AI spec" memo circulated to the PM org.
Feedback loop:      the mentee's manager (a different PM's manager)
                    gives a mid-year and end-year read on whether
                    the mentee feels better supported.
Edge-of-ability:    Q1: active listening; do not pattern-match the
                    mentee's problem onto the Drafter.
                    Q2: pushing back on the mentee's framing
                    without replacing it (coaching, not solving).
                    Q3: writing something *for* the mentee that
                    isn't a template from the Drafter.
                    Q4: handing off the 1:1 cleanly when the
                    mentee no longer needs it — graduating a
                    mentorship is harder than starting one.
Measurement:        Start: no mentorship artifact.
                    End:   the circulated memo; one mentee's
                    manager willing to say the mentorship moved
                    the mentee's work; the PM's own written answer
                    to "what did I learn about my own craft from
                    teaching it."
──────────────────────────────────────────────────────────────────────
```

Three design rules the PM followed while writing the rep plans:

- **Each rep produces an artifact.** The artifact is the unit of practice, not the hours. Hours without an artifact is time, not practice.
- **Each artifact gets external feedback.** Self-grading tolerates drift. If no external feedback loop is possible on a track, the track is probably not a good practice fit.
- **Edge-of-ability is pre-planned per quarter.** Deliberate practice fails if the PM stays at the comfortable rep. Writing the harder rep schedule in advance forces stretch; discovering mid-year that "the reps got easy" is too late.

### 2.4 The time budget — honest hours

The single most common cause of a 12-month plan failing is the time budget being aspirational. The running PM writes:

```
──────────────────────────────────────────────────────────────────────
Time budget — 12-month plan
──────────────────────────────────────────────────────────────────────
Available for deliberate practice:     ~4 hours/week on average.
                                       (NOT 10; honest ceiling after
                                        day job, family, sleep.)

Monthly allowance:                     ~16 hours.
Annual allowance:                      ~208 hours — minus:
    • 3 weeks vacation / sick          -24 hrs
    • 2 "work was a fire" quarters
      (expected, unnamed yet)          -20 hrs
    • ambient slack (20%)              -30 hrs
                                       ─────
Net annual budget:                      ~134 hours.

Track allocation at steady state:
    T1  AI-feature impact memo         ~4 hrs/month   48 hrs/yr   36%
    T2  Framing rep (quarterly)        ~8 hrs/quarter 32 hrs/yr   24%
    T3  Red-team / adversarial rep     ~3 hrs/month   36 hrs/yr   27%
    T4  Mentorship (bi-weekly 1:1)     ~1.5 hrs/month 18 hrs/yr   13%
                                                      ──────
                                                       134 hrs/yr
──────────────────────────────────────────────────────────────────────
```

The subtractions are the honest part. A plan that uses 208 hours on paper will overcommit in the two quarters that go sideways; a plan that budgets 134 hours leaves room to miss two months without declaring the plan dead.

### 2.5 Quarterly recalibration

Four reviews on the calendar, not one annual review-and-regret:

| Quarter | Review question | Permitted change |
|---|---|---|
| Q1 (month 3) | Did the reps happen? Any track I missed 2 of 3 reps on? | Rebalance hours. Rewrite a rep if "the rep isn't what I thought." |
| Q2 (month 6) | Is the edge-of-ability still edge-of-ability? Any track I'm coasting on? | Lift the difficulty specifier. Add one new rep dimension. |
| Q3 (month 9) | Any track whose artifact is not getting feedback? | Drop or restructure the track. Better to fold than to fake. |
| Q4 (month 12) | Measurement at start vs. end — is the skill actually better? What of this plan was the single biggest payoff? | Write next year's plan; carry one track forward; retire the rest. |

Three guardrails on the recalibration:

- **Folding is okay; flipping is not.** A track that gets folded in Q3 is still useful data; a track that gets replaced with a brand-new different track in Q3 is a sign the plan was wishful in the first place.
- **The stretch track is the one most likely to fold.** The PM names this up front (T4 mentorship is the stretch) and sets a Q2 checkpoint specifically for it: if it has not started by Q2, it is cancelled rather than back-loaded.
- **Measurement at Q4 is comparative, not binary.** "Did I grow at impact measurement" is less useful than "the Q1 post-launch memo vs. the Q4 one — same reader, side by side, which is better and how."

### 2.6 What the plan is deliberately not

As with exercises 01 and 02, the plan is defined partly by the shapes it refuses:

- **A reading list.** Reading is an input to the reps, not a rep. A track whose artifact is "I finished a book" does not count.
- **A certification sprint.** A credential is a signal to a hiring team, not practice. If the PM wants a credential, that goes in the next year's plan; it does not displace a practice track.
- **A conference-speaker sprint.** Public speaking is valuable, but only as the *output* of a feedback-rich internal rep (mentorship memo, cross-pod write-up). Starting from "I want to speak at X conference" and reverse-engineering the content is marketing, not practice.
- **A new-model chase.** "I'll stay on top of the latest model releases." This is reading dressed as practice. A track that only produces awareness is not a track.
- **A mirror of the manager's goals for you.** The plan is PM-owned. The manager will have career suggestions; those go through this plan's filter (do they fit a track; do they produce an artifact), not around it.

### 2.7 The artifact itself

The practice plan lives as a single short document the PM re-reads every month:

```
──────────────────────────────────────────────────────────────────────
Deliberate-Practice Plan — 2027
PM (self):   <name>                 Written: 2026-12-DD
Inputs:      ex-01 gap plan (2026-MM) + ex-02 self-review (2026-MM)
──────────────────────────────────────────────────────────────────────
Tracks (4):
  T1  AI-feature impact measurement
  T2  Blurry-problem framing
  T3  Red-teaming and adversarial eval
  T4  Mentorship (stretch; may fold at Q2)

Reps are detailed in /career/practice-plan-2027-reps.md.
Budget:     ~134 hours net; monthly spend logged.
Reviews:    2027-03-15, 2027-06-15, 2027-09-15, 2027-12-15.
Refused shapes: certifications, conference sprint, model-chase.

Start-of-year measurements captured in /career/practice-plan-2027-
start-measurements.md on 2026-12-DD.
──────────────────────────────────────────────────────────────────────
```

The practice plan is not the rep plan; the rep plan (§2.3) is a separate, longer doc. Keeping the top-level plan short means the PM actually re-reads it; a 15-page plan is a plan nobody opens after January.

## 3. Validation steps

1. **Input audit.** Confirm the plan names ex-01's gap list and ex-02's missing-evidence section as its inputs. A plan with no inputs is a plan written from vibes.
2. **Track-count discipline.** Confirm 3–5 tracks, no more. If 6+, the time budget cannot hold.
3. **Refusal list exists.** Confirm the plan names at least three shapes it refuses (certification, speaking sprint, model chase, reading list). A plan without a refusal list is a plan that will drift.
4. **Rep → artifact → feedback for every track.** For each track, confirm there is (a) a rep cadence, (b) an artifact the rep produces, (c) a human who will score it on a rubric within a stated window. If any of the three is missing, the track is not a practice track.
5. **Edge-of-ability pre-planned.** Confirm each track has a quarter-by-quarter difficulty lift, written at plan-authoring time, not discovered mid-year.
6. **Honest hours budget.** The hours-per-week ceiling should pass a gut check: "could the PM sustain this through a bad month?" If it only works in good months, it is aspirational.
7. **Subtractions named.** Vacation, foreseeable fire quarters, and ambient slack subtracted from the annual budget. A plan that adds hours instead is magical thinking.
8. **Four quarterly reviews on the calendar.** Not "we'll see." Dated. The plan fails without the calendar entries.
9. **Start-of-year measurements captured.** The Q4 "comparative, not binary" review only works if the Q1 baseline exists in writing. If the start-of-year row is missing, the review will become performance narrative.
10. **Stretch track pre-identified.** Exactly one track named the stretch; its Q2 cancellation criterion explicit. If every track is a stretch, none is; if no track is a stretch, the plan is too comfortable.
11. **Manager alignment, not manager ownership.** Share with the manager; incorporate feedback; keep ownership. If the plan reads like it was dictated by the manager's goals, re-write.
12. **Does it survive a career change?** A plan that only works at the PM's current company (track T3 requires that pod's Sec partner, for example) is fragile; name the backup feedback source for each track if the PM were to change roles.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Inputs named (ex-01, ex-02) | Plan built from scratch | One input named | Both inputs named and quoted from |
| 2 | 3–5 tracks, each a skill not a topic | "I'll get better at AI" | 3+ tracks | Also: each track has the specific craft move it sharpens |
| 3 | Each track has rep → artifact → feedback | Hours-only plan | All three for each track | Also: external scorer named; rubric defined; feedback window stated |
| 4 | Edge-of-ability per quarter, written in advance | Not pre-planned | 3+ quarters pre-planned | All 4 quarters pre-planned per track, explicitly harder than the prior |
| 5 | Time budget subtracts the honest hours | Aspirational | Vacation + fire quarters + slack subtracted | Also: the monthly ceiling survives a bad-month gut check |
| 6 | Allocation across tracks is proportional and plausible | Equal split everywhere | Allocation justified | Also: PM's current weakest skill gets ≥30% and strongest ≤20% |
| 7 | Quarterly reviews on the calendar | No reviews | 4 reviews dated | Also: each review has a specific question and a specific permitted change |
| 8 | Stretch track named, with fold criterion | None | One stretch named | Also: Q2 fold criterion, not Q4 regret |
| 9 | Refusal list present | None | 3+ refused shapes | Refused shapes named with the reason each was refused |
| 10 | Start-of-year measurements captured in writing | None | Start-of-year baseline per track | Also: end-of-year comparison shape pre-specified (side-by-side, same reader) |

## 5. Common mistakes

- **Starting from a reading list.** The PM compiles twenty books, papers, and courses. Twelve months later, four are read. Nothing in the PM's craft has demonstrably moved. Reading is an input, not a rep.
- **Topic-as-skill.** "AI evaluation" is a topic. The skill is "I can design a 50-item held-out eval and defend each item against a reader." A plan built from topics produces vague artifacts.
- **No external scorer.** Every track is self-scored. Six months in, the PM thinks every rep was great; the artifacts would not survive a reader. Deliberate practice without external feedback is just hours.
- **Aspirational hours.** Ten hours per week sounds manageable in December; February sees three hours of *tired* time. A 134-hour annual plan survives a bad year; a 500-hour plan fails and takes the rest of the tracks down with it.
- **No refusal list.** New shiny ideas arrive mid-year ("I should learn to fine-tune a model"). A plan with no refusal list absorbs every shiny idea and loses focus by Q2.
- **Equal track allocation.** 25% / 25% / 25% / 25% is suspicious — it means the PM did not think hard enough about which track moves the needle. Weight by what is weakest and what has the most downstream leverage.
- **Everything is a stretch.** If every track is outside comfort, the plan is a hero-plan and nothing will actually get done. If no track is a stretch, no growth happens. One stretch track, named.
- **Reviews only at year-end.** Four quarterly reviews, on the calendar, with specific questions. "I'll check in on it" is not a review.
- **Manager dictates the plan.** The PM asks the manager "what should I work on?" and lists the manager's answers. The plan is now the manager's roadmap for the PM; it does not include the PM's own felt gaps, and the PM will burn out executing it.
- **Measurement by completion, not quality.** "Did I do 12 impact memos" is not the end-of-year measure. "The Q4 memo, placed next to the Q1 memo, is visibly better in these ways" is.
- **Renaming the plan every year.** The 2027 plan is the 2026 plan with "new" on the cover and the same four tracks. The point of the Q4 review is to retire, not to recycle.
- **Treating the plan as a signal to leadership.** The plan is a *tool*, not a performance artifact. If it is written to impress a manager, it will be written for the wrong reader and skipped by the actual reader (the PM).

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors the technical-fluency / responsible-AI dimensions of tracks T1 and T2. The impact-memo artifact (T1) is a direct reader of **MEASURE 1.1 / 2.3 / 2.6** (metrics selected, pre-deployment assurance, safety evaluation) and **GOVERN 1.4 / MANAGE 2.4** (lifecycle, deactivation). The framing memo (T2) is a reader of **MAP 1.1 / 2.1 / 3.1 / 5.1** (purpose and context, task, benefits, impact identification) and **GOVERN 2.1** (roles and responsibilities when the framing is cross-team). https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors track T3 (red-teaming and adversarial evaluation). The monthly adversarial-corpus addition names **ML03 Model Inversion Attack** (data-leakage patterns), **ML06 AI Supply Chain Attacks** (drift patterns), and **ML09 Output Integrity Attack** (hallucination patterns) as the taxonomy the reps build against. https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — the operational partner to OWASP ML Top 10 for track T3. **AML.T0051 LLM Prompt Injection** is the anchor for the first three months of injection patterns; **AML.T0057 LLM Data Leakage** is the anchor for the middle three months on data-leakage patterns. https://atlas.mitre.org/

<!-- The 4-track count, specific track names, ~4 hr/week budget, 134 hr net annual budget, the specific rep cadences (monthly impact memo, quarterly framing, monthly red-team, bi-weekly mentorship 1:1), the 20 → 100 adversarial-pattern count, the four dated quarterly reviews, and the running PM's stretch-track choice (mentorship) are instructional context chosen so the plan has specific values to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 / mod-011 ex-01 / ex-02 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; a learner running the exercise should keep the seven-move structure, the rep→artifact→feedback requirement, the pre-planned edge-of-ability schedule, the honest-hours subtraction discipline, the quarterly recalibration cadence, the explicit refusal list, and the start-vs-end comparative measurement. Specific track counts, hours, and rep cadences are defensible defaults, not hard requirements. -->
