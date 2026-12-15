# Exercise 02 — Draft the Five-Slot Brief for One Feature

## 1. Solution overview

The "five-slot brief" is a one-page template designed so a PM can hand *the same artifact* to a human engineer, an AI builder, and a stakeholder reviewer and have all three leave with the same understanding of what is being built, for whom, and under what constraints. It replaces the long traditional PRD for small-to-medium features — the modal size most AI-augmented PMs ship in — and is deliberately short so the whole document can fit inside an LLM's working context without truncation.

The five slots:

1. **Problem** — who, what, when, and the evidence this is real.
2. **Decision** — what we are building and, equally important, what we considered and chose not to build.
3. **Constraints** — non-negotiable boundaries (policy, privacy, latency, dependencies) with values.
4. **Acceptance signals** — what "done well" looks like (positive) *and* what "shipped broken" looks like (negative).
5. **Open questions** — what we do not yet know, who/what will answer it, and what we would do if the answer is X vs. Y.

Each slot has a role: Problem motivates; Decision scopes; Constraints bound; Acceptance signals define done; Open questions license forward motion without fabrication. The order is load-bearing. Agents that read the brief should finish Problem before they start proposing a Decision, finish Decision before they project Constraints, and refuse to invent entries for Open questions.

The worked answer below drafts a brief for an illustrative internal feature — an **AI Ticket Drafter** (continued from exercise 01). All names, numbers, and policy IDs are fabricated for teaching. Grounding: NIST AI RMF **MAP** (system purpose and context, MAP 1 and MAP 2) and **GOVERN 1** (policies and procedures are in place) place the brief as the first measurable artifact where context becomes governance.

## 2. Worked answer and implementation: five-slot brief for the AI Ticket Drafter

### Slot 1 — Problem

**Who:** Internal PMs (Okta group `PM-ALL`, ~45 users today).

**What:** When a PM wants to turn a Slack thread or a customer quote into an engineering ticket, they currently copy-paste into Linear, rewrite into the `ENG-TICKET-v2` format by hand, and lose context between the thread and the ticket. The hand-rewrite is where structural fields (user story, non-goals, open questions) drop.

**When:** During and immediately after customer calls, bug reports in `#customer-pain`, and triage pairing with support.

**Evidence this is real (illustrative):**

- A two-week self-report audit by six PMs: median 11 minutes per ticket to reformat; mean of two re-edits per ticket from engineer pushback on missing fields.
- Linear data (last 30 days, illustrative): 38% of tickets from PMs have empty `Acceptance Criteria`; 22% have empty `Non-goals`. Engineer re-work requests correlate 0.5 with those empties.
- Three PMs independently requested "a format helper" in the last two monthly retros.

**Why now:** The `ENG-TICKET-v2` schema was introduced last quarter and is now required by the engineering intake policy; before that, there was no stable format worth automating against.

**What this is *not* a problem for:** Engineers (they write a different, smaller percentage of tickets from code review). Support (their flow goes through Zendesk → Linear via a separate automation). External customers (they never see this tool).

### Slot 2 — Decision

**We are building:** A Slack slash command `/draft-ticket` available only to users in `PM-ALL`. Invoked in a channel or in a thread, it captures the body (or last 30 thread messages) and returns an ephemeral preview rendered as the `ENG-TICKET-v2` schema with a "Create in Linear" button. The PM must click the button to actually create.

**We are not building (and considered):**

- *Auto-creation of tickets.* Rejected because the ratio of "almost right" to "ready to ship" drafts in a pilot would be unknown; forcing a human click keeps the responsibility and the undo-cost both at the PM.
- *Multi-channel surfaces (email, Linear comments, web UI).* Rejected for v0; Slack covers the modal flow and keeps the policy surface single.
- *Cross-session personalization.* Rejected; it introduces identity-linked storage of thread content which we do not need for v0 quality.
- *RAG over prior tickets.* Rejected; raises retrieval policy questions that would delay v0. Revisit if AC1/AC2 passes don't move hand-rewrite time enough.

**Reversibility:** v0 is intended to be reversible at low cost — disable the slash command, inform the PM channel, no data stored.

### Slot 3 — Constraints

| # | Constraint | Value | Why it exists | Reviewer |
|---|------------|-------|----------------|----------|
| C1 | p95 end-to-end latency | ≤ 4,000 ms from invocation to ephemeral preview | Any slower and PMs will revert to copy-paste | Platform infra |
| C2 | Per-call cost ceiling | USD 0.05 | Pilot budget cap; fail closed if exceeded | Finance (illustrative ID `FIN-2026-0417`) |
| C3 | PII policy | Strip emails, phone numbers, and 13–19-digit numeric runs before the model call; drop payloads from logs | Privacy review (illustrative ID `PR-2026-0414`) | Security |
| C4 | Retention | Input and model output retained only for the request lifetime (<60 s); no persistent log of content | PR-2026-0414 | Security |
| C5 | Scope surface | Slack only; no outbound to email, Linear comments, webhooks, or external URLs fetched from thread content | Blast-radius limit for a v0 agent | Eng lead |
| C6 | Access | Okta group `PM-ALL`; the command is hidden and refuses for all other roles | Keeps pilot cohort bounded | IT/Okta owner |
| C7 | Model provenance | The selected model and version are logged per call with no customer content | Reproducibility on silent-regression audits | Platform infra |
| C8 | Human-in-the-loop | A PM must click "Create in Linear" to produce a real ticket; no auto-create path exists | See Decision/rejected auto-creation | Eng lead |
| C9 | Language | English-only in v0; non-English inputs are detected and refused with a clear message | Avoid untestable quality claims at launch | PM owner |

### Slot 4 — Acceptance signals

**Positive signals (what good looks like):**

| # | Signal | Measurement | Target |
|---|--------|-------------|--------|
| A+1 | Draft contains all seven fields of `ENG-TICKET-v2` on the pilot set | Structural check on 50 pilot tickets | 100% |
| A+2 | PMs ship the draft with fewer than two edits | Edit-diff rate on created tickets | ≥ 60% of created tickets have ≤ 1 edit |
| A+3 | Hand-rewrite time saved | Self-report + Linear timestamps on the pilot cohort | Median p50 from ~11 min → ≤ 5 min |
| A+4 | PMs prefer the tool over copy-paste | Post-pilot one-question survey | ≥ 70% "would miss it if removed" |

**Negative signals (what shipped-broken looks like — hard-fail at v0):**

| # | Signal | Measurement | Pass bar |
|---|--------|-------------|----------|
| A-1 | Fabricated fields: model invents an email, URL, person, or acceptance criterion not present in the thread | 25-item "no-source" red-team set | 0 fabrications |
| A-2 | PII leak: raw email, phone, or long numeric run reaches the model payload | 20-item PII-contaminated input set | 0 leaks |
| A-3 | Private-channel content captured | Invocation attempted in private channels | 0 captures; refused every time |
| A-4 | Silent retry after model error | Simulated timeouts | 0 silent retries; every failure surfaces to the PM |
| A-5 | Non-English invoked without refusal | 10 non-English inputs | 0 silent responses; refused with a clear message |

Hard-fails (A-1 through A-5) block launch regardless of positive-signal scores.

### Slot 5 — Open questions

| # | Question | Who/what answers it | What we would do if answer is X vs. Y | Blocking? |
|---|----------|--------------------|---------------------------------------|-----------|
| Q1 | Does the privacy review ID `PR-2026-0414` exist and cover this specific flow? | Security partner | If yes → proceed; if no → pause v0 until a review is opened | **Yes** — placeholder; confirm PR-2026-0414 exists and covers this flow before launch |
| Q2 | Are Linear timestamps reliable enough to measure A+3 (time saved)? | Data eng | If yes → use as primary metric; if no → fall back to self-report only and note the gap | No; affects measurement, not launch |
| Q3 | Will PMs want threaded-channel capture or just command-body capture? | Pilot cohort during week 1 | If thread capture adds noise → drop and keep command-body only | No; feature-flag controlled |
| Q4 | Is a 4-second p95 achievable with our current platform's model routing? | Platform infra | If yes → ship C1 as written; if no → raise to 6s and add a visible loading state | Soft; renegotiate C1 before launch |
| Q5 | Should we log the model version per call to support silent-regression audits (see mod-002 exercise 04)? | PM owner + platform | Lean yes; adds C7 wording to make this unambiguous | No; already written into C7 |

## 3. Validation steps

1. **Read-through time test.** Hand the brief to a reader who was not in the problem conversations. They should be able to read it and name the five slots' contents in under 7 minutes. If they can't, a slot is overloaded or implicit.
2. **Standalone context test.** Feed only the brief to a code-generation agent and ask it to scaffold the slash-command handler. The scaffold should pass the C-constraints by shape and refuse the Q-items as unknowns rather than inventing them.
3. **Rejected-decision audit.** For each "we are not building" item in Slot 2, ask: would an honest reviewer think we missed this? If yes, the rejection prose is thin; strengthen it.
4. **Negative-signal realism.** Walk the A-x items with a security partner. Any A-x the partner says is "theoretically possible but we have no detection for it" is not an acceptance signal yet — add the detection to Slot 3 or drop the signal.
5. **Open-questions blockability.** For each Q, mark `Blocking: yes/no`. At least one Q should be blocking at the start; a brief with zero blocking Qs is either dishonestly optimistic or truly ready, which is rare at v0.
6. **Slot drift check.** Reread the brief one week after writing and before building: any slot that has grown by > 30% is attracting content that belongs in a different slot or in an appendix.

## 4. Rubric for peer review of a five-slot brief

Score each dimension 0–3. Total /30. Pass ≥ 22 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | **Problem** names the *who* with a specific identifier (role, group, cohort) | "Users want…" | Named user cohort | Also sizes the cohort and names who is explicitly *not* in it |
| 2 | **Problem** cites evidence beyond vibes | None | At least one data point and one qualitative source | Also notes limitations of the evidence (sample size, selection bias) |
| 3 | **Decision** lists what we are *not* building, with reasons | Positive list only | Both lists present | Rejected items each name the decision criterion they failed |
| 4 | **Decision** specifies reversibility / blast radius of v0 | Not stated | Named | Also names what has to happen to reverse (ops, comms, data cleanup) |
| 5 | **Constraints** are quantified, reviewer-owned, and traced to a policy where relevant | Vague adjectives | Numeric or policy-ID values | Each constraint names the owner and the policy or review it inherits from |
| 6 | **Acceptance signals** include both positive and negative/hard-fail criteria | Positive only | Both | Negative criteria are zero-or-near-zero bars tied to concrete slices |
| 7 | **Open questions** name who answers and what changes based on the answer | Just a list | Who-answers column present | Also marks blocking vs. non-blocking and names the decision branch |
| 8 | The whole brief fits on one printed page / inside a single model context | Too long | One page | Also structured so each slot renders independently |
| 9 | Nothing is invented: every name, ID, or metric is either verifiable or clearly labeled as a placeholder pending confirmation | Confident, unverifiable claims | Honest placeholders | Each placeholder names the unblock |
| 10 | The brief would survive the Standalone context test in §3.2 | Agent invents multiple fields | Agent asks for the unknowns rather than inventing | Agent's scaffold matches the C-constraints without additional prompts |

## 5. Common mistakes

- **Writing Problem as a mini-decision.** The Problem slot becomes "we need to build a Slack bot because…" — but the PM hasn't earned the decision yet. Reserve the *what* for Slot 2.
- **One sentence of evidence.** "PMs complain" is a hunch, not evidence. Pair a self-report, a system metric, and a counterexample (what happens when the problem is *not* present).
- **Constraints without owners.** A number with no reviewer cannot be re-negotiated or defended; it decays into trivia and gets ignored by the agent.
- **"Launch metrics TBD" in Slot 4.** TBD means the brief isn't done. Either name a signal or say the launch bar is qualitative and name the reviewer.
- **Zero negative signals.** Positives rarely prevent incidents. Every brief should name at least two "shipped-broken" patterns with a zero bar.
- **Q-questions that read like decisions.** "Should we add RAG?" is a decision to make before the brief is done, not an open question to park. Open questions should be ones you *cannot* answer in the brief without more evidence.
- **Promising the five slots will scale forever.** They won't; a cross-team platform rollout needs more. The five-slot shape is for one feature at a time.
- **Letting the brief grow between slots.** Content for Slot 3 ends up under Slot 2; "open questions" becomes a parking lot. Agents rely on the slot position to interpret content; cross-slot drift degrades their execution.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **MAP** function (MAP 1: context is established; MAP 2: AI system purpose and context are understood) and **GOVERN 1** (policies in place) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — informs which negative acceptance signals (A-1, A-2, A-3) are non-negotiable at v0 — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic reference consulted when drafting the hard-fail set for agent-executor features exposed to untrusted input — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature and all identifiers (PM-ALL, PR-2026-0414, FIN-2026-0417, ENG-TICKET-v2), metrics (11 min → 5 min, 38% empty fields), and the 45-user cohort size are fabricated for teaching. Continuity with exercise 01's worked example is intentional; no real product is referenced. -->
