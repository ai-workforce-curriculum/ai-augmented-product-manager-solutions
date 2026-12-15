# Exercise 04 — Ship the Brief → Prototype → Brief Iteration Twice

## 1. Solution overview

Briefs written in a vacuum degrade on contact with a real prototype. The brief → prototype → brief loop is the discipline that keeps them honest: you write the brief, build a prototype from it (with an AI builder or a human one), *read what the prototype did*, and then rewrite the brief to close the gaps between what you asked for and what you got. Two iterations is the minimum that produces learning, because the first iteration tends to catch obvious omissions ("you didn't say the title had to be imperative") while the second iteration catches the deeper disagreements ("your worked examples contradict your non-goals").

The exercise asks you to perform this loop twice on a single feature. The deliverables are:

1. **Brief v1** (the starting brief).
2. **Prototype v1 observations** — what the AI builder produced, what it diverged on, and why.
3. **Brief v2** — the delta-annotated rewrite and the reason for each change.
4. **Prototype v2 observations** — what the next build iteration produced, where it still diverges, and where the brief is now constraining the prototype rather than the other way around.
5. **Brief v3** — the final-for-now brief plus a short "what I learned about writing briefs" note.

The worked answer below runs the loop against the illustrative **AI Ticket Drafter** (continued from exercises 01–03). All model behaviors, metrics, and timing are fabricated for teaching. Grounding: NIST AI RMF **MANAGE 4** (*risks are identified, prioritized, and responded to post-deployment*) and **MEASURE 4.1** (*measurement approaches are updated as the system evolves*) treat the brief as a living document that measurement feeds back into.

## 2. Worked answer

### 2.1 Brief v1 (starting state — illustrative)

The v1 brief is the five-slot brief from exercise 02 plus the AC set from exercise 03. For this exercise, we excerpt the parts that are about to break:

- **Decision:** "Build a `/draft-ticket` slash command; return a draft in `ENG-TICKET-v2` format with a `Create in Linear` button."
- **Constraint C1:** p95 latency ≤ 4,000 ms.
- **AC1:** Output includes all seven `ENG-TICKET-v2` fields.
- **AC5:** Model failures are shown explicitly, never retried silently.
- **Open Q3:** Should the command capture the Slack thread or only the command body?

Everything else from exercises 02 and 03 carries over unchanged.

### 2.2 Iteration 1 — implementation: build prototype from v1

The AI builder receives Brief v1 and produces a working Slack app. Observations from reading the diff and running the pilot cohort for three days (illustrative numbers):

| # | Observation | What v1 said | What v1 did not say |
|---|-------------|--------------|----------------------|
| O1 | The builder captured the thread by default when `/draft-ticket` was invoked in-thread — including 30 messages, sometimes exceeding 4,000 tokens | "Capture command body or thread" (vague) | Which, when; token caps per source |
| O2 | 11% of previews rendered `open_questions: []` even when the input was clearly under-specified | AC1 required the field be present | That an empty array is not the same as "fully answered" |
| O3 | On model timeout (3 of ~60 invocations) the handler returned `"Something went wrong, please try again."` and the Slack UI auto-retried on the user's second click, producing duplicate drafts | AC5 forbade silent retries | What "silent" means from the user's point of view (double-click vs. background retry both count) |
| O4 | p95 latency measured 6.3 s, above the 4 s budget | C1 named 4 s | How to behave when the budget is exceeded (fail? warn? soft-cap?) |
| O5 | 6 drafts put the customer's email in the `context` field because it survived the PII strip (regex missed `jane+tag@example.com` with the `+` segment) | AC3 named the regex-shaped behaviors | That `+`-aliased emails are a shape the regex must handle |
| O6 | "Create in Linear" button created a Linear issue with the PM named as the reporter but with no project — defaulted to "Inbox" | — | Which Linear project; whether labels map through |

**Diagnosis:** O1, O2, O4, O6 are things the brief didn't say that it should have. O3, O5 are things the brief said at the wrong level of specificity (shape, not instance). None is a model bug; all six are brief bugs.

### 2.3 Brief v2 — rewrite with delta annotations

Changes from v1 are annotated inline as `# Δ v2: reason` so a reader can review the delta without re-reading the whole document.

```yaml
# Excerpted from the full brief. Unchanged sections omitted.

decision:
  surface: "/draft-ticket"
  capture:
    # Δ v2: O1 — explicit source precedence instead of "command body or thread"
    - "If the command body is non-empty, use it. Ignore the thread."
    - "If the command body is empty and the command was invoked in-thread,
       capture the last 15 messages (reduced from 30, see C1)."
    - "If both are empty, respond with a help message; do not call the model."

constraints:
  C1:
    value: p95 ≤ 4,000 ms
    # Δ v2: O4 — what to do when over budget; and reduce input size per O1
    budget_exceeded_behavior: >
      "If the handler's local estimator predicts the call will exceed the p95
      budget (current estimate derived from token count × model's observed
      per-token latency), truncate the thread input to the last 10 messages
      and log a 'budget-trim' event. Do not silently drop to a cheaper model."

ac3_pii:
  # Δ v2: O5 — add shapes the v1 regex missed
  patterns:
    - email: "RFC-5322-practical set, must handle plus-aliases (name+tag@example.com)"
    - phone: "international and NANP formats with and without separators"
    - credit_card: "13-19 digit runs; Luhn check to reduce false positives"
  worked_example:
    input:  "'Customer jane+tag@example.com said the card 4111 1111 1111 1111 was declined.'"
    model_payload_must_contain: "<EMAIL>"
    model_payload_must_not_contain: ["jane", "example.com", "4111"]

ac5_failure:
  # Δ v2: O3 — distinguish silent retry (background) from user double-click (foreground);
  # both now produce the same safe behavior
  rules:
    - "On model timeout or error, respond with an explicit failure message that names the class."
    - "The handler stores an idempotency key per (user, channel, command-ts). A second invocation within 60 seconds with the same key returns the same error message instead of calling the model again."
    - "No background retries. Ever."

ac_open_questions:
  # Δ v2: O2 — empty open_questions must be justified, not defaulted
  rule: "If `open_questions` is empty in the model output, the renderer adds the single item
         'No open questions were identified — review carefully before creating.' and downgrades
         `confidence` by one step."

linear_handoff:
  # Δ v2: O6 — scope the handoff explicitly; defaulting to 'Inbox' was invented behavior
  project: "Set project from the Slack channel-to-project mapping in appendix B.
            If no mapping exists, the preview shows a project picker;
            do NOT create in 'Inbox' as a fallback."
  reporter: "Invoking PM (Slack user -> Linear user via email match)."
  label_map: "ENG-TICKET-v2 suggested_labels -> Linear labels, 1:1 by name;
              unknown labels are omitted (not created on the fly)."
```

Open Q3 (thread capture) is now closed by the Decision/capture rule; it is removed from the Open Questions slot and a one-line ADR-style note is added in an appendix capturing the choice and the reason.

### 2.4 Iteration 2 — build prototype from v2

The AI builder rebuilds from v2. New observations across another three days (illustrative):

| # | Observation | v2 status | Comment |
|---|-------------|-----------|---------|
| O7 | PII strip now catches the `+`-aliased email case (AC3 passes on the 20-item PII set, 20/20) | Fix from v2 held | — |
| O8 | p95 dropped to 3.6 s after the 10-message truncation path kicked in on 18% of calls | C1 now holds | — |
| O9 | Linear handoff now surfaces the project picker 23% of the time because many channels lack a mapping | v2 behaves as specified | Reveals a *content* problem: the channel→project map in appendix B is 30% complete |
| O10 | The idempotency key path is correct, but the user-visible error message is identical for timeout vs. service error vs. format error — PMs report "the bot is flaky" | AC5 passes at the shape level | v2 required naming the class but didn't require *distinct user strings* per class |
| O11 | Drafts include `"No open questions were identified — review carefully before creating."` even for very detailed inputs where no open questions are truly needed, creating friction | v2's rule was too blunt | Need a tri-state: `[]` + confident ≠ `[]` + uncertain ≠ "didn't look hard enough" |
| O12 | PMs edit `suggested_labels` on 40% of drafts because the label list in appendix A is stale (missing "performance", "onboarding") | Not covered | Appendix A is a brief artifact, not a prototype bug — maintenance expectation was missing |

**Diagnosis:**

- O7, O8 confirm v2 fixes. Good.
- O9 is a brief problem *below* the prototype — a content gap in an inlined artifact (appendix B). The brief is now a maintenance object.
- O10 is a v2 ambiguity: "name the class" was satisfied in logs but not in UI. Needs a user-facing differentiation rule.
- O11 is a v2 overshoot: the rule traded off a false-empty for a false-not-empty, and the second is more common.
- O12 is a scoping issue the brief should have raised: inlining a list means committing to maintaining it.

### 2.5 Brief v3 — rewrite with delta annotations

Changes from v2 are annotated `# Δ v3: reason`.

```yaml
ac_open_questions:
  # Δ v3: O11 — tri-state replaces the blunt v2 rule
  rule: >
    The model is instructed to emit one of three values for `open_questions`:
      - A list of 1–5 items when uncertainty exists.
      - The empty list when the model is confident all needed info is present.
      - The sentinel "COULD_NOT_DETERMINE" when the model cannot tell.
    The renderer:
      - Lists items when present.
      - Shows "No open questions — the input was sufficiently detailed." for empty + high confidence.
      - Shows "Open questions not evaluated; review the draft carefully." for the sentinel.

ac5_failure:
  # Δ v3: O10 — distinct user-facing strings per failure class
  user_messages:
    timeout:   "Draft failed — the drafting service timed out after 10s. Try again or write manually. (No ticket was created.)"
    service_error: "Draft failed — the drafting service returned an error (code shown in thread for infra). (No ticket was created.)"
    format_error:  "Draft failed — the model's response could not be parsed. We've captured the raw output for engineering review. (No ticket was created.)"

linear_handoff:
  appendix_b_maintenance:
    # Δ v3: O9 — maintenance is now a brief-level commitment, not an implicit assumption
    owner: "PM for Ticket Drafter"
    cadence: "Review channel→project map weekly during pilot; monthly thereafter"
    unmapped_behavior: "Already defined in v2 (project picker, not 'Inbox' fallback)"
    exit_criterion: "≤ 5% of drafts fall into the picker path for 4 consecutive weeks"

appendix_a_labels:
  # Δ v3: O12 — inlined artifacts need maintenance owners the same way C-constraints do
  owner: "Eng intake lead (co-owner with PM)"
  cadence: "Quarterly; off-cycle when the Linear label list changes materially"
  current_list_last_reviewed: "<!-- placeholder: confirm Linear label list as of this quarter before publication -->"

open_questions:
  # Reopened in v3
  - id: Q6
    question: "Does the tri-state `open_questions` output degrade the prompt's reliability on the empty-list case?"
    answered_by: "Running AC1 and A+2 (edit rate) for one more week after v3 ships"
    blocking: false
```

### 2.6 What two iterations taught about writing the brief

- **Shape-level ACs are necessary but not sufficient.** AC5 named a shape in v1 (failure messages must be explicit) and only in v3 did it specify that users should *see* the differentiation.
- **Inlined artifacts (label lists, project maps) are features, not constants.** Any inlined artifact needs an owner and a cadence or it rots silently; the brief is the right place to say so.
- **Blunt rules for edge cases over-correct.** v2 fixed the "empty open_questions" false negative with a rule that produced a false positive instead. v3 replaces with a tri-state. Tri-states tend to beat booleans on AI-feature briefs.
- **Not every open question is answerable in the brief.** Q6 in v3 is honest — the right move is to measure one more week, not to guess.
- **Observations from prototypes are the richest input a brief can get.** Both iterations' changes came from reading real diffs, not from re-thinking at a whiteboard.

## 3. Validation steps

1. **Delta audit.** For each `# Δ v2` and `# Δ v3` change, identify the observation (O1–O12) that triggered it. Any change without a matching observation is a speculative edit and should be moved to a separate "nice-to-haves" doc — not quietly merged.
2. **Convergence check.** Count observations per iteration; the second iteration should produce *fewer and smaller* brief-level findings than the first. In this worked answer, iteration 2 produced one new fix (O7/O8), two subtle ambiguities (O10/O11), and two maintenance findings (O9/O12). That is a healthy shape; iteration 3 is probably unnecessary.
3. **Reader re-test.** Give v3 to someone who has not seen v1 or v2. If they cannot tell this is a third-iteration brief, the brief is well-integrated (good). If they can tell *because* of residual inconsistencies ("why is appendix A inlined but appendix B elsewhere?"), the integration is incomplete; resolve before claiming done.
4. **Prototype-free dry run.** Walk through each AC with v3 in hand and ask: given this brief and no other context, could an AI builder reproduce the v2-prototype's behavior on O10, O11, O12 *correctly* this time? If not, v3 has a gap.
5. **Open-questions honesty.** Count open questions across versions. v1 had five, v2 had three (two closed, one new), v3 has one new (Q6). A brief whose open questions are decreasing linearly without any new ones appearing is suspicious — the second prototype usually reveals an unknown.
6. **Diff review ritual.** Treat `v1 → v2 → v3` as a document review the same way a pull request is reviewed: a teammate reads the `# Δ` comments and signs off. The sign-off is where a reviewer can catch an over-correction.

## 4. Rubric for peer review of a two-iteration loop

Score each dimension 0–3. Total /30. Pass ≥ 22 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Brief v1 is complete enough to hand to an AI builder without extra conversations | Can't be built | Buildable | Buildable *and* at least one AC is deliberately unknown so iteration 1 can reveal it |
| 2 | Prototype v1 observations distinguish brief bugs from model bugs | Blames the model | Attributes most to the brief | Explicitly names which observations are brief, which are content, which are model |
| 3 | Brief v2 changes are traceable to specific observations | No traceability | `# Δ v2` annotations | Each Δ cites the observation id and the slice |
| 4 | Brief v2 does not quietly introduce speculative edits | Many speculative edits | Rare speculative edits | Zero; any proposed improvements are parked separately |
| 5 | Prototype v2 observations include at least one unexpected finding | None | At least one unexpected finding | Finding reveals a brief-level maintenance commitment |
| 6 | Brief v3 handles over-corrections from v2 | Doubles down | Softens with a tri-state or additional qualifier | Documents the over-correction explicitly in the "what we learned" section |
| 7 | Inlined artifacts (lists, maps) have owners and cadences by v3 | Still unmanaged | Named owner | Named owner, cadence, and exit criterion |
| 8 | Open questions evolve honestly (close some, add new ones) | Unchanged | Some closure | Closure + at least one new question raised by the prototype |
| 9 | "What I learned" section names at least one generalizable rule about briefs | Missing | One rule | Multiple rules with cross-exercise references |
| 10 | Iteration count is justified (not padded) | Iterations are decorative | Second iteration adds real value | Explicit convergence argument for stopping at v3 |

## 5. Common mistakes

- **Treating the loop as "write-then-polish."** The iteration is not stylistic. Each pass should contain content changes traceable to observations.
- **Letting the prototype write the brief.** The temptation after iteration 1 is to tune the brief to match whatever the prototype did. The brief is the design; the prototype is evidence. Rewrite toward the design, not away from it.
- **Mixing speculative improvements into the deltas.** "While I'm here I'll add a dark-mode preference" belongs in a different doc; the Δ annotations lose their meaning when they include non-observation-driven changes.
- **Never closing an open question.** Open questions that persist across iterations without being either answered or marked blocking signal avoidance.
- **Over-correcting on iteration 1's findings.** v2 introducing new false positives (as the worked example does with `open_questions`) is predictable; plan for v3 to walk some of it back.
- **Ignoring maintenance findings because they feel "not a brief issue."** They are. An inlined artifact is a commitment; if the brief inlines it without an owner, the brief is incomplete.
- **Stopping too early.** One iteration produces mostly obvious fixes; stopping there leaves the deeper disagreements uncaught. Stopping too late is rarer but exists — if iteration 3 adds less than iteration 2 by every count, stop.
- **Writing the "what I learned" section as generic advice.** It is only useful when the lessons are specific to this feature and this loop.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **MANAGE** function (MANAGE 4: risks are prioritized and responded to over time) and **MEASURE 4.1** (measurement approaches are updated as the system evolves) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors why the PII-shape fix in iteration 2 (O5 → v2) is a security concern, not a cosmetic one — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic reference that informs the "failure-class differentiation" requirement in v3 (an adversary benefits from identical error messages that leak no diagnostic signal — but a PM is not an adversary; here the failure-class differentiation is for the *user*, and the ATLAS reference contextualises the opposite trade-off) — https://atlas.mitre.org/

<!-- All observations (O1–O12), latency numbers, PII edge cases, Linear handoff behaviors, and the "AI Ticket Drafter" feature are fabricated for teaching. Continuity across exercises 01, 02, 03 of this module is intentional; no real prototype run, PM, or product is referenced. -->
