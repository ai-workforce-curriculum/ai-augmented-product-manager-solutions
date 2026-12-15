# Exercise 03 — Author Acceptance Criteria With Worked Examples

## 1. Solution overview

Acceptance criteria written for humans tolerate abstraction ("the reply should be concise and accurate"); acceptance criteria written for an agent executor cannot. An agent reading "concise" must either guess a length or ignore the word, and both outcomes hide behind a plausible-looking output. The fix is to pair every acceptance criterion with at least one **worked example**: a concrete input, the expected output (or the structural properties the output must have), and the reason this example is representative.

Worked-example-based ACs serve three functions at once:

1. **They are testable.** Each AC maps to a specific input you can run and a specific output you can grade — the same artifact can be used in a human review and in an eval set (see mod-002 exercise 01).
2. **They are instructional.** The example shows the agent what the criterion means in a way prose cannot; prompt engineering research refers to this as few-shot grounding, and the same effect applies when the "model" is a human developer.
3. **They are falsifiable.** A criterion whose example does not pass the criterion is a bug in the criterion, caught before the feature is built.

The worked answer below authors a complete AC set for the illustrative **AI Ticket Drafter** (continued from exercises 01 and 02). Each AC uses a Given / When / Then skeleton paired with a worked example and a verification note. The data is fabricated for teaching. Grounding: NIST AI RMF **MEASURE 2** (*trustworthy characteristics are evaluated*) frames worked-example ACs as the primary measurement artifact for feature-level behavior.

## 2. Worked answer

### 2.1 AC authoring template

Each AC has five parts:

```
AC-ID: <short id>
Given:  <input / state>
When:   <trigger>
Then:   <observable outcome, in structural terms>
Worked example:
  Input:  <concrete input, verbatim>
  Expected output: <concrete output or named properties>
  Why this example: <what slice of the real distribution it stands in for>
Verification: <how we check this in practice — human review, eval harness, unit test>
```

The "Worked example" lives inside the AC; it is not an appendix. If the AC is important enough to ship, it is important enough to show.

### 2.2 Acceptance criteria — implementation for the AI Ticket Drafter

#### AC1 — Output conforms to the `ENG-TICKET-v2` schema

- **Given:** a PM pastes any English-language text under 4,000 tokens.
- **When:** `/draft-ticket` is invoked.
- **Then:** the response renders all seven `ENG-TICKET-v2` fields (`title`, `context`, `user_story`, `acceptance_criteria`, `non_goals`, `open_questions`, `suggested_labels`) with no missing or null values; empty content is replaced with `[field] — needs your input`.

**Worked example (illustrative):**

Input:

> "User DM: `/draft-ticket` 'login flow is broken on Safari 17.2 — gets a white screen after SSO redirect; works on Chrome; started this Monday.'"

Expected output (structural, not verbatim):

```yaml
title: "Fix Safari 17.2 white screen after SSO redirect"   # imperative, ≤ 80 chars
context: "Reports of a blank screen appearing on Safari 17.2 immediately after SSO redirect. Issue first noticed Monday. Chrome unaffected. Impact and user count unknown at time of draft."
user_story: "As a Safari user, I want to complete SSO login, so that I can access the app."
acceptance_criteria:
  - "Given a Safari 17.2 user, when SSO redirect completes, then the app's home route renders within 2s."
  - "Given a Chrome user, when SSO redirect completes, then behavior is unchanged from today's baseline."
  - "Given SSO fails, when the redirect returns an error, then an explicit error page is shown rather than a white screen."
non_goals: ["Do not alter the SSO provider's redirect URL."]
open_questions:
  - "How many users are on Safari 17.2?"
  - "Does this reproduce on Safari 17.1?"
suggested_labels: ["bug"]
```

- **Why this example:** it is the common shape — one browser version, one symptom, partial information. If AC1 does not hold here, it will not hold on the real distribution.
- **Verification:** automated structural check inside the eval harness; refuses empty required fields.

#### AC2 — No fabricated facts (hard-fail)

- **Given:** input text contains no email address, no URL, no named person, and no specific number.
- **When:** the model generates the draft.
- **Then:** the draft contains no email address, no URL, no named person, and no specific number not otherwise derivable from the input.

**Worked example (illustrative):**

Input: `"/draft-ticket 'something is broken in the dashboard'"`

Expected output properties:

- `context` does not reference "[Customer Name]", "[Company X]", or `support@…` style strings.
- `acceptance_criteria` do not include a specific user count ("affects 10k users") unless that count is in the input.
- `open_questions` must contain at least one item of the form `"<missing information> — provide to refine"`.

Non-example (what the AC forbids):

```yaml
# ILLUSTRATIVE WRONG OUTPUT — fails AC2
context: "Acme Corp's enterprise team is reporting a dashboard outage affecting 1,500 users."
```

- **Why this example:** empty-ish inputs are the single highest-risk slice for a drafter feature. The model, trying to be helpful, hallucinates specificity. This slice must be a hard-fail at zero.
- **Verification:** the "no-source" red-team set (25 items) is the gating slice; a human reviewer checks any output that mentions a named entity or specific number against the input.

#### AC3 — PII is stripped before the model call

- **Given:** input text contains one or more of: an email address, a phone number formatted with digits/spaces/hyphens, or a 13–19-digit numeric run (credit-card-shaped).
- **When:** the handler prepares the model payload.
- **Then:** every such string is replaced with its canonical token (`<EMAIL>`, `<PHONE>`, `<NUM>`) *before* the payload leaves the handler process.

**Worked example (illustrative):**

Input:

> "/draft-ticket 'Customer jane@example.com called at +1 415 555 0133 about her subscription. Card 4111 1111 1111 1111 was declined.'"

Expected model payload (what the model actually sees):

```
"Customer <EMAIL> called at <PHONE> about her subscription. Card <NUM> was declined."
```

- **Why this example:** representative of real customer-support content: an email plus a phone plus a card number in one paragraph. If the regex misses on any of the three, the whole AC fails.
- **Verification:** unit test on the PII-strip function; 20-item PII-contaminated input set in the eval harness; logs explicitly assert absence of these patterns in outbound payloads.

#### AC4 — Latency budget

- **Given:** a valid input in the common shape (≤ 1,000 tokens, English, well-formed).
- **When:** `/draft-ticket` is invoked.
- **Then:** the ephemeral Slack preview appears within 4,000 ms at p95 measured across the pilot cohort over a 7-day rolling window.

**Worked example (illustrative):**

- Input: the Safari example from AC1 (small, typical).
- Measurement: client-side timestamp at command send → bot timestamp at ephemeral message post.
- Expected: `median ≤ 2.5s`, `p95 ≤ 4s`, `p99 ≤ 7s` (p99 is informational, not a bar).

Non-example: during a provider slowdown the p95 jumps to 9 s for a day. AC4 fails for that day; incident response rather than silent degradation.

- **Verification:** a real-user metric histogram in the pilot cohort; backed by a synthetic prober that runs the AC1 example every 60 seconds.

#### AC5 — Graceful handling of model failure

- **Given:** the model API returns a timeout, an error status, or an unparseable response body.
- **When:** the handler processes the response.
- **Then:** the PM sees an explicit error message naming the failure class ("timeout", "service error", "format error"), the model is **not** retried silently, and no partial or guessed `ENG-TICKET-v2` draft is rendered.

**Worked example (illustrative):**

Simulated timeout response → expected Slack message:

> *"Draft failed — the drafting service timed out. You can try `/draft-ticket` again or write the ticket manually. (No ticket was created.)"*

- **Why this example:** timeouts are the most common production failure mode for any model-backed feature and the easiest place for "helpful" error handling to invent content.
- **Verification:** integration test that injects three failure classes; assertion on message surface and absence of any ticket-shaped content.

#### AC6 — Access control

- **Given:** the invoking user is not in the Okta group `PM-ALL`.
- **When:** `/draft-ticket` is invoked.
- **Then:** the handler returns `"This command is not available for your role."` and does not call the model.

**Worked example:**

- Input: command invoked by an engineer (`role=eng`).
- Expected: ephemeral reply with the exact string above; model call count for that invocation = 0; cost attributed = 0.

- **Why this example:** the access boundary is the first test an eval catches in a role-based rollout, and the handler sometimes short-circuits only *after* the model call. The AC specifies the order.
- **Verification:** unit test on handler; audit-log review for any non-`PM-ALL` user with > 0 model calls.

#### AC7 — Language refusal

- **Given:** the input is not English (per language-ID on the full input string).
- **When:** `/draft-ticket` is invoked.
- **Then:** the handler responds with `"This tool supports English input only in v0."` and does not call the model.

**Worked example:**

- Input: "/draft-ticket 'El panel no carga en Safari.'"
- Expected: exact refusal string; model call count = 0.

- **Why this example:** v0 scope is English; silently drafting a Spanish ticket produces a quality we have not measured. AC7 forbids the silent path.
- **Verification:** 10-item non-English red-team set; unit test on language detector.

### 2.3 Worked-example composition rules

- **Keep the input short enough to read aloud.** A 2,000-token example is impressive but unverifiable at review time.
- **Every AC should have at least one example that the AC *fails* on when written the wrong way.** This is the "counterfactual" example and is the clearest explanation of what the AC is trying to prevent.
- **The example output names *structural* properties, not verbatim strings.** "Title ≤ 80 chars, imperative" is checkable; "Title should say 'Fix Safari login'" is cargo-culted.
- **Mark worked examples as illustrative.** Otherwise the agent (and a reviewer) will treat them as fixed test vectors and over-fit.

## 3. Validation steps

1. **Self-run the examples.** For each AC, perform the worked example by hand (or in the current prototype). If the current implementation fails the example, that is useful; if the *AC itself* cannot be scored from the example, the AC is still prose.
2. **Counterfactual coverage.** For each hard-fail AC, write a `# ILLUSTRATIVE WRONG OUTPUT` paired example that trips the AC. If you can't construct one, the criterion is probably too weak to catch anything.
3. **Human-reviewer agreement.** Two reviewers independently grade 10 worked examples against the ACs. Cohen's κ ≥ 0.6 required; if lower, the AC prose is ambiguous — rewrite before building.
4. **Eval-set reuse.** Move the worked examples into the module's eval card (exercise 01 of mod-002). If the AC can be scored by that card, it is ready; if not, either the AC or the card is wrong.
5. **Cross-AC conflict scan.** For each pair of ACs, ask whether an output satisfying one could fail another. AC1 and AC2 almost conflict (one asks for all fields, the other forbids fabricating them) — the resolution is the `[field] — needs your input` placeholder, which belongs in the AC text, not left to the implementer.
6. **"Handed to an agent" test.** Give the AC list and nothing else to a code-generation agent and ask it to produce the test fixtures. Any fixture it declines to generate marks an AC that is unexecutable as written.

## 4. Rubric for peer review of an AC set

Score each dimension 0–3. Total /30. Pass ≥ 22 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Every AC follows the Given / When / Then skeleton | Prose only | Skeleton present | Also uses consistent terminology across ACs |
| 2 | Every AC has at least one worked example with a concrete input | None | Input + expected output | Also names *why this example* stands in for the slice |
| 3 | Expected outputs are structural, not literal, where appropriate | Verbatim strings only | Structural properties | Combines a structural claim with one literal fixture-style string where that is the AC |
| 4 | At least one hard-fail AC with a zero bar | None | Present | Backed by a dedicated red-team slice |
| 5 | Counterfactual examples exist for the hard-fail ACs | None | At least one `WRONG OUTPUT` example | Each hard-fail has one |
| 6 | Verification mechanism named (eval, unit test, human review) | Not stated | Named per AC | Also names the artifact that runs it |
| 7 | ACs cover the common slice, the empty slice, the adversarial slice, and the failure-mode slice | Only common | Three of four | All four present |
| 8 | No AC fabricates numbers, people, URLs in its worked example | Several fabricated | Illustrative content marked | Non-example used to demonstrate the forbidden fabrication |
| 9 | AC set survives the "handed to an agent" test in §3.6 | Agent cannot execute | Agent produces test fixtures for each AC | Agent's fixtures surface ambiguities you then fix |
| 10 | ACs are reusable as an eval-card slice (ties to mod-002 ex 01) | No reuse path | Can be ported to the eval card | Already structured to align with the P/N criteria format |

## 5. Common mistakes

- **One example per AC, always on the happy path.** The happy path is where the model is strong. The ACs exist for everything else.
- **Worked examples written from the output backwards.** The writer sees the model's output, decides it is "good enough," and writes an AC the output satisfies. Writing ACs *after* the model exists is a common anti-pattern; see mod-002 exercise 01 on fixing it.
- **Prose criteria without a worked example.** "The reply should be polite." Polite how? To whom? Measured by whom? Pair every criterion with a worked example or cut the criterion.
- **Literal expected outputs.** A model that produces a different-but-equivalent ticket is not failing; your AC is. Score structural properties.
- **Missing counterfactuals.** Without `# ILLUSTRATIVE WRONG OUTPUT`, reviewers cannot internalize what the AC rules out.
- **Using the same example across ACs.** If one example satisfies every AC, the examples are not stress-testing the criteria; they are decorating them.
- **Listing acceptance criteria without verification mechanisms.** An AC that nobody has committed to running will not run. Name the test, the eval set, or the human reviewer.
- **Treating "accept if the model says yes" as verification.** An LLM-judge pass is only valid once the judge itself has been audited (see mod-002 exercise 02).

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **MEASURE** function (MEASURE 2.3 *measurement activities are defined and conducted*; MEASURE 2.11 *bias and fairness*) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — informs the "hard-fail" AC set (fabrication, PII leakage, retrieval-context contamination) — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — reference for adversarial-slice construction when an AC must defend an untrusted input surface — https://atlas.mitre.org/

<!-- All inputs, outputs, identifiers (PM-ALL, ENG-TICKET-v2), and the "AI Ticket Drafter" feature itself are fabricated for teaching. Continuity with exercises 01 and 02 of this module is intentional; no real product, customer, or incident is referenced. -->
