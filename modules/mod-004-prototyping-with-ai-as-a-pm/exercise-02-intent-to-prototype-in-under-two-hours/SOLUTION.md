# Exercise 02 — Intent to Prototype in Under Two Hours

## 1. Solution overview

The two-hour timebox is the point of the exercise. Two hours is long enough to write an intent statement, hand it to an AI builder, read what the builder produced, and decide — out loud, on paper — whether the idea survives. It is short enough that a PM cannot hide in refinement. The learning is not "how fast can I ship a prototype" but "can I keep an idea legible to an agent under time pressure, and can I tell when the thing it built is answering a different question than the one I asked?"

The deliverables at the hard stop are:

1. **Intent statement** (one page, time-stamped) — the single artifact you handed to the builder.
2. **Prototype artifact** (link to a repo, hosted URL, or sheet — whichever path you chose).
3. **Build journal** (a bulleted time-indexed log of what you prompted, what the builder produced, and what you changed).
4. **Verdict memo** (half a page) — does the prototype confirm, refute, or complicate the intent, and what would you do with another two hours?

The worked answer below runs the drill against the illustrative **AI Ticket Drafter** (continued from mod-003). All timing and model behavior is fabricated for teaching.

Grounding: NIST AI RMF **MAP 2** (*system purpose and context are understood*) frames the intent statement as the first measurable artifact; **MANAGE 2** (*mechanisms are in place to sustain the value proposition and identify when it is no longer being met*) frames the verdict memo as a kill-or-keep decision, not a status report.

## 2. Worked answer and implementation

### 2.1 The intent statement — one page, before any building

Writing the intent *before* opening the tool is load-bearing. The two-hour clock does not start until the intent is in a file. The intent is not a brief; it is the *question you want the prototype to answer*.

A good intent statement has six parts, each tight:

```markdown
# Intent — AI Ticket Drafter prototype, 2h timebox
# Timestamp: 2026-12-15T09:00:00  (clock starts when this file is saved)

## 1. The one question the prototype must answer
"Can a PM paste a 10-message Slack thread and, in under 30 seconds of PM
effort, get a draft ticket that is good enough that fewer than 30% of
fields require edits before clicking Create in Linear?"

## 2. The specific user + specific moment
A PM in the PM-ALL Okta group, immediately after a customer call,
pasting the thread from #customer-pain into the tool.
NOT: engineers, support, external users, bulk back-filling of old tickets.

## 3. The thing the prototype must NOT answer (yet)
- Whether this should be Slack-native vs. a web app vs. a sheet (that
  is exercise 01).
- Whether the ENG-TICKET-v2 schema is the right schema.
- Whether the tool should learn from past tickets (RAG).
- Whether any customer should ever see it.

## 4. What I will measure at the 2h mark
- Edit rate per field across 5 real-ish threads (PM-counted, not model-
  counted). "Edit" means I changed one or more characters before I would
  click Create.
- Fields marked "needs your input" per draft (good: the model refused
  to fabricate).
- Time from paste to decision (click or discard).
- One subjective rating 1-5: "would I use this tomorrow?"

## 5. The hand-off format to the builder
I will paste this intent + the five-slot brief from mod-003 ex-02 into
the builder. No more, no less. If the builder asks a clarifying question
I will answer it in the build journal, not in a new intent revision.

## 6. The kill condition
If the 2h-mark edit rate is >= 60% of fields, the idea is stalled, not
dead — I spend the next 30 min writing one targeted question for the
next prototype instead of iterating.
```

Why each section exists:

- **The one question** forces a binary at the 2h mark. A prototype that "shows the shape" without answering a question is not finished at 2 hours; it is a Gantt chart.
- **The specific user and moment** blocks the "it could also help…" scope creep that eats the second hour.
- **The thing the prototype must not answer** pre-emptively names temptations the agent will raise. Every one of them is a real question — just not this prototype's.
- **What I will measure** has to be countable *without* the builder's help. If the builder is the referee, the referee is biased.
- **The hand-off format** is the agent's prompt. Writing it down stops you from drifting into longer and longer prompts under time pressure.
- **The kill condition** turns a judgment call into a rule you set when you were calm.

### 2.2 Timebox allocation — a defensible shape

| Phase | Duration | What's happening | What is *not* happening |
|-------|----------|------------------|-------------------------|
| 0 — Intent (pre-clock) | not counted | Write the intent | Any tool open |
| 1 — Build I | 0:00 – 0:40 | First build pass; follow the prompt path the builder suggests | Second-guessing scope |
| 2 — Walk and read | 0:40 – 0:55 | Read the diff / the hosted app / the script with the intent file open beside it | More prompts |
| 3 — Build II | 0:55 – 1:25 | Targeted second pass addressing the gap you found while reading | Open-ended "try this" prompts |
| 4 — Measurement run | 1:25 – 1:50 | Run the 5 threads; record the four numbers from Intent §4 | Edits to the prototype |
| 5 — Verdict | 1:50 – 2:00 | Write the verdict memo | Starting a Build III |

The shape is deliberately front-loaded with building and back-loaded with measurement. Submitters who skip phase 4 almost always write a verdict that reads like a story — "I think it works" — rather than a measurement. Submitters who skip phase 2 waste phase 3 re-building something the first build already shipped.

### 2.3 The build journal — one bulleted log, time-indexed (worked example — illustrative)

```markdown
# Build journal — AI Ticket Drafter 2h timebox
# All numbers below are illustrative for the exercise.

## Phase 1 — Build I

- 0:00 — Opened code-gen agent. Pasted intent + 5-slot brief.
- 0:03 — Agent proposed scaffold: Python CLI reading stdin, calling model,
         printing JSON. I accepted.
- 0:12 — First end-to-end run on fixture thread 1: produced all 7 fields,
         truncated title to 80 chars. Good.
- 0:18 — Fixture thread 2 (empty acceptance_criteria in output). Prompt:
         "If a required list field would be empty, do not emit an empty
         array; emit 'needs your input'." Agent updated and re-tested.
- 0:30 — Fixture thread 3 (model timed out at 8 s). Agent added a retry.
         I reverted the retry — intent §3 says no silent retries.
- 0:38 — Build I feels complete enough to read.

## Phase 2 — Walk and read (0:40 – 0:55)

- Read the ~180 LOC. Three surprises:
  - The agent added a --model flag I didn't ask for. Harmless; leave.
  - The PII strip only covers emails; phone + card unaddressed. The
    brief required all three. GAP for Build II.
  - "Create in Linear" is scaffolded as a TODO print. Fine — the
    intent doesn't measure Linear creation.
- Re-read intent §1. The question is "30% field edit rate." I have no
  way to measure that yet — there is no field-level edit UI, just the
  raw JSON. Decision: in Build II add a tiny `--review` mode that prints
  one field at a time and asks (y/n) "would you edit this?"

## Phase 3 — Build II (0:55 – 1:25)

- 0:57 — Prompt: "Add --review mode: after producing the JSON, iterate
         each field, print it, ask (y/n) if the user would edit, write
         answers to review.csv. No logic change to the draft itself."
- 1:04 — Agent produced --review. Works on fixture 1.
- 1:10 — Prompt: "Extend the PII strip to include NANP phone numbers
         and 13-19 digit numeric runs. Add a unit test for
         'jane+tag@example.com' and '+1 (555) 010-1234'."
- 1:18 — Tests pass.
- 1:22 — One last run of fixture 3 (the timeout one) — now 4.1 s, under
         budget. Decided not to touch the timeout path further.

## Phase 4 — Measurement (1:25 – 1:50)

- Ran 5 realistic Slack threads (3 bugs, 1 feature idea, 1 vague rant).
- --review answers written to review.csv:

| Thread | fields_edited / 7 | needs_input / 7 | paste_to_decision_s | 1-5 |
|--------|-------------------|-----------------|---------------------|-----|
| T1 bug | 2 | 0 | 42 | 4 |
| T2 bug | 3 | 1 | 55 | 3 |
| T3 bug | 1 | 0 | 36 | 4 |
| T4 feat | 5 | 2 | 78 | 2 |
| T5 rant | 6 | 3 | 94 | 2 |

- Edit rate across 35 fields: 17/35 = 48.6%.
- "Needs your input" rate: 6/35 = 17.1%.
- Mean paste-to-decision: 61 s. Intent target was 30 s — missed.
```

### 2.4 The verdict memo (worked example — illustrative)

```markdown
# Verdict — AI Ticket Drafter 2h prototype

## Does it answer the question in intent §1?
Partially. The edit rate across 35 fields was 48.6% — above the 30%
target but below the 60% kill threshold. The prototype proves the shape
is reachable, not that it is reached.

## What the prototype confirmed
- The 7-field schema is renderable from a 10-message thread (5/5 runs).
- "Needs your input" is the right default for empty required fields —
  the 6 cases that used it were all cases where I'd rather see the
  gap than a confident guess.
- A bug-shaped thread (T1-T3) produces a much lower edit rate than a
  feature-idea thread (T4-T5) or a rant (T5). The tool is a bug-ticket
  tool masquerading as a general ticket tool.

## What the prototype complicated
- Paste-to-decision took ~60 s, double the intent's 30 s. The slowness
  is not the model (p95 ~3 s); it is me reading 7 fields. A field-at-
  a-time flow in Slack (not a CLI) might halve this. That's a product
  insight, not a prototype insight — move it to the brief, not the
  next build.
- 2/5 outputs were on rant-shaped input (T5) and were poor enough that
  I would not have clicked Create. Scoping should be: "thread sounds
  like a bug report." The brief needs an explicit refusal path for
  rant-shaped input; today the model happily invents a user story for
  it.

## What I would do with another two hours
Not another prototype. One targeted prototype of the Slack-native
field-at-a-time flow, timed against the same five threads, to see if
the 60 s falls to 30 s. The 48.6% edit rate is good enough to justify
that single next build.

## Kill condition check
Edit rate 48.6% < 60%. Idea survives. The 60% test was a brake, not
an endorsement.
```

### 2.5 Decision rationale — why this shape, not another

- **Why force a written intent before the clock starts?** Without it, two hours becomes "two hours of productive-looking building that answered no particular question." The clock measures the interval from the question to the answer, not the time spent typing.
- **Why limit to one kill condition?** Multiple kill conditions tempt the submitter to re-score their numbers until one passes. One gate, picked in advance, is the discipline. Per NIST AI RMF MANAGE 2, kill criteria are the mechanism that keeps the value proposition honest.
- **Why five threads, not fifty?** Fifty threads at the 2h mark means no measurement at all. Five is enough to see shape (bug vs. feature vs. rant in this example) without fitting to noise. The discipline is to look at the *shape of the misses*, not the headline rate.
- **Why "edit rate" as the metric?** Because the question in intent §1 names edit rate. The metric is not "did the output look nice" — a prototype where the output looks nice but the edit rate is 70% is a worse prototype than one that looks ugly at 30%.
- **Why forbid Build III?** Because the verdict is the deliverable; an un-written verdict ships as a thousand-word Slack message two days later.

## 3. Validation steps

1. **Pre-clock audit.** Before anyone runs the exercise, their intent file must pass a short check: question is a yes/no, user is a named role, kill condition is a number, measurement does not depend on the builder. Any failure means re-write the intent, don't start the clock.
2. **No clock-cheating.** The timestamp on the intent file and the git/tool creation time on the artifact should be within two hours. Submitters who exceed the window must say so in the verdict; a late verdict is still a valid artifact, just a failed timebox.
3. **Re-run with another PM's intent.** Swap intents with a peer for the next two-hour drill. If the other PM's intent is unbuildable (missing measurement, scope collision, no kill condition), that is the first finding — before any building.
4. **Measurement replay.** Have a second PM run the five threads through the same prototype. Compare edit rates. Deltas >15% mean the measurement rubric is too subjective; tighten the "edit" definition.
5. **Delete the prototype, keep the verdict.** A good exercise produces a verdict that reads correctly even without the artifact. Delete the repo / URL / sheet and re-read the verdict. If the next reader can act on it, the verdict is doing its job.
6. **Compare verdicts across three timeboxes of the same feature.** If verdicts reach different conclusions on the same question, the question in intent §1 is under-specified; treat that as the finding and rewrite the intent.

## 4. Rubric for peer review

Score each dimension 0–3. Total /27. Pass ≥ 19 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Intent statement is a yes/no question with a concrete user and moment | Vague "explore" | Yes/no with named user | Also names the user's alternative today (what they'd do without the prototype) |
| 2 | Kill condition is a number or a boolean, not a feeling | None | Number present | Number is *lower* than the ceiling the submitter personally hoped for |
| 3 | Clock discipline: build journal shows timestamps | None | Phase-level | Minute-level, including the one or two moments the submitter noticed scope creep |
| 4 | Measurement does not depend on the builder | Model-reported | Independently counted | Protocol is written down before Build I |
| 5 | Verdict distinguishes confirm / refute / complicate | Only "it works" | Three paths named | Includes which part of the intent the prototype *revealed* was wrong |
| 6 | Journal names ≥ 1 agent behavior the submitter reverted | None | One cited | Also explains *why* — maps back to intent §3 non-goals |
| 7 | Prototype passes the PII smoke test | Not attempted | Pass on plus-aliased email | Also tested a 13–19-digit numeric run and a phone shape |
| 8 | Next-step proposal is a single targeted question | Big-list wishlist | Named next question | Next prototype's intent sketched (≤ 5 lines) |
| 9 | Overall: the verdict is actionable without the artifact in hand | Not actionable | Actionable | Actionable *and* survives the delete-the-prototype test |

## 5. Common mistakes

- **Starting the clock without an intent file.** The whole exercise degrades to "do a thing in two hours."
- **Writing the intent in paragraphs.** Paragraphs hide missing fields. Headings and bullets make absence visible.
- **Letting the builder clarify the intent.** The intent is the PM's artifact; let the builder *follow* it, not improve it. A builder clarification is a prompt from the wrong direction.
- **Measuring by looking at outputs.** "This looks good" is not a measurement. A one-word y/n from the --review prompt is.
- **Skipping the walk-and-read phase.** Submitters who go straight from Build I to Build II end up re-building what Build I already produced.
- **Writing a Build III instead of a verdict.** If you only have 15 minutes left and the prototype is flawed, the right move is to write a sharper verdict, not a worse prototype.
- **Treating the kill condition as a floor to argue around.** "It was 61% edit rate, but T5 was a rant so really it's 53%" is a smell. Reset the intent instead of re-scoring.
- **Keeping the prototype after the verdict kills the idea.** A kept prototype nobody owns is a liability. Delete it or move it to a scratch folder with a note.
- **Running zero adversarial inputs in the measurement set.** Five bug threads will all look great. Mix bug + feature + rant + empty; that's where the tool shows its real surface.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MAP 2** (purpose and context), **MEASURE 2.1 / 2.3** (measurement is contextually meaningful), **MANAGE 2** (value proposition is sustained or retired) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — grounds the PII-smoke-test row of the rubric and the "data path is reviewed" check — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — framing for adversarial inputs in the measurement set (rant-shaped, empty, hostile); the exercise's "unhappy path" is a small subset of what ATLAS catalogs — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature, the intent and journal snippets, the five illustrative Slack threads, the measurement numbers, and the verdict text are fabricated for teaching. No specific commercial builder is endorsed; "code-gen agent," "no-code builder," and "spreadsheet + script" name categories of tools, not products. -->
