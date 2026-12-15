# Exercise 01 — Rewrite a Legacy PRD for an Agent Executor

## 1. Solution overview

A legacy PRD is written for *people* — a human engineer who will read it in order, ask the PM a question in Slack when it is unclear, and silently patch the gaps using shared team context. An agent-executor PRD is written for a *model* — an AI builder that has no shared history with the team, cannot tell when it is confabulating a missing section, and will cheerfully render "we'll figure it out" as working code that makes something up.

The exercise asks you to take a vague, human-oriented PRD and rewrite it so an agent can execute from it without inventing facts. The rewrite has two jobs:

1. **Replace implicit shared context with explicit, inlined context.** Names, data shapes, policies, and the prior art the human reader already knows must be stated.
2. **Replace negotiable prose with checkable structure.** Inputs, outputs, non-goals, and acceptance criteria are each named and shaped so an agent cannot interpret them in two ways.

The worked example below uses an illustrative internal feature — an **AI Ticket Drafter** that converts a pasted Slack thread or customer quote into a well-formed engineering ticket. The before-and-after PRDs are fabricated for teaching; substitute your team's real document when you run the exercise. Grounding: NIST AI RMF **GOVERN 4** (*roles, responsibilities, and lines of communication are clear*) and **MAP 2** (*the AI system's purpose and context are understood*) frame the brief as the artifact where that clarity lands.

## 2. Worked answer

### 2.1 The "before" PRD (legacy, human-oriented — illustrative)

> **AI Ticket Drafter**
>
> We've heard from the PM guild that writing tickets from Slack is painful. The idea is an AI tool that can take a thread and produce a decent ticket. It should match our ticket style — think of the format Priya introduced last quarter. Needs to be fast, respect privacy, and not be weird. Let's start with a Slack slash command and see where it goes. Success: PMs use it. Sarah's team can help with retrieval if we need it.

What makes this PRD *legacy-shaped*:

- **Implicit audience.** "The PM guild" is a group a model doesn't know. "Priya's format" is a reference the model will hallucinate confidently.
- **Negotiable success.** "PMs use it" has no threshold. "Not be weird" is unmeasurable.
- **Scope-by-gesture.** "Start with a Slack slash command and see where it goes" invites the agent to reach into other channels, build web UI, or add retrieval without being asked.
- **Un-named inputs/outputs.** No shape for what goes in or comes out.
- **Un-named constraints.** "Respect privacy" without which policy, which fields, which retention.

### 2.2 The "after" PRD — implementation (agent-executor, structured — illustrative)

```yaml
# PRD: AI Ticket Drafter v0 (internal tool, PM-only)
# Audience: an AI engineering agent generating the first implementation.
# Everything the agent needs to execute is inlined. No "ask the PM in Slack."

feature:
  id: ticket-drafter-v0
  one_sentence: >
    A Slack slash command that converts a pasted Slack thread or customer
    quote into a draft engineering ticket in our ENG-TICKET-v2 format.

users:
  primary: Internal PMs (role = "pm" in Okta group PM-ALL).
  not_users_in_v0: Engineers, support, sales. Hiding command for non-PM groups.

trigger:
  command: "/draft-ticket"
  surfaces:
    - Slack channel message (command invoked with pasted text as the body)
    - Slack thread (command invoked in-thread; last 30 messages captured)

inputs:
  - name: raw_text
    source: command body or captured thread
    max_tokens: 4000
    pii_policy: "strip emails, phone numbers, and credit card patterns before model call"
  - name: invoking_user
    source: Slack user_id -> Okta profile (role, team)
  - name: current_channel
    source: Slack channel_id and channel_name (public only; refuse if channel is private)

outputs:
  shape: ENG-TICKET-v2 (schema below)
  rendering: preview in ephemeral Slack message with "Create in Linear" button

eng_ticket_v2_schema:
  title: string, max 80 chars, imperative mood
  context: string, 2-4 sentences, no first-person
  user_story: "As a <role>, I want <capability>, so that <outcome>."
  acceptance_criteria: array of strings, Given/When/Then, min 3, max 8
  non_goals: array of strings, min 1
  open_questions: array of strings, 0-5
  suggested_labels: array of strings from the fixed label list in appendix A
  confidence: one of {"low","medium","high"} — model's self-reported confidence

non_goals_for_v0:
  - "Do not auto-create tickets. Human confirms via button."
  - "Do not post outside Slack. No email, no Linear comment, no webhook."
  - "Do not fetch external URLs from the thread content."
  - "Do not store the raw thread beyond the 60-second request context."
  - "Do not personalize to the PM's history across sessions."

constraints:
  latency_p95_ms: 4000  # from command invocation to ephemeral preview
  cost_per_call_usd: 0.05  # cap; refuse with a message if exceeded
  pii: "no PII in logs; see pii_policy above"
  retention: "input + output discarded on response send; no log of content"
  privacy_review_id: "PR-2026-0414"  # PLACEHOLDER — fill in the real ID

acceptance_criteria:
  - id: AC1
    given: "a PM pastes a 10-message thread about a customer login bug"
    when:  "/draft-ticket is invoked"
    then:  "an ephemeral preview appears within 4s containing all 7 fields of ENG-TICKET-v2"
  - id: AC2
    given: "the raw text contains an email address and a phone number"
    when:  "the model is called"
    then:  "the inputs sent to the model contain neither (replaced by <EMAIL> / <PHONE>)"
  - id: AC3
    given: "the invoking user is not in the PM-ALL Okta group"
    when:  "the command is invoked"
    then:  "the command returns 'not available for your role' and does not call the model"
  - id: AC4
    given: "the model returns a title longer than 80 characters"
    when:  "the response is rendered"
    then:  "the title is truncated to 77 chars + '...' and confidence is downgraded one step"
  - id: AC5
    given: "any required field is missing or empty in the model output"
    when:  "the response is rendered"
    then:  "the preview shows '[field] — needs your input' instead of a fabricated value"

failure_modes_the_agent_must_handle:
  - "Model times out: show 'draft failed; try again or write manually'. Do not retry silently."
  - "Model returns invalid JSON: show the raw text and 'format error — draft below is unparsed'."
  - "Thread fetch fails: refuse with an explicit error, do not fall back to command body."

out_of_scope_for_v0:
  - Linear integration beyond the "Create in Linear" button handoff
  - Multi-language input (v0 is English-only; detect and refuse otherwise)
  - Attachments, images, or inline media in the thread
  - Anything invoked outside the /draft-ticket command

appendix_a_label_list: ["bug","feature","tech-debt","research","ops","security","docs"]
```

### 2.3 Rewrite decisions, line by line

| Legacy phrase | What breaks when an agent reads it | Replacement in the rewrite |
|---------------|-------------------------------------|---------------------------|
| "match our ticket style — think of the format Priya introduced last quarter" | Agent fabricates a plausible-looking schema that is subtly wrong | `eng_ticket_v2_schema` block, inlined |
| "Needs to be fast" | Agent interprets as "no latency budget" and ships a slow call | `latency_p95_ms: 4000` constraint |
| "respect privacy" | Agent invents a policy or ignores the ask | `pii_policy`, `retention`, named privacy review ID |
| "not be weird" | Un-actionable | Replaced with five negative acceptance criteria |
| "start with a Slack slash command and see where it goes" | Agent reaches into email, Linear, web UI | `non_goals_for_v0` + `out_of_scope_for_v0` |
| "PMs use it" | No ship threshold | Replaced with structural ACs (AC1–AC5) that gate shippability |
| "Sarah's team can help with retrieval if we need it" | Agent adds retrieval unprompted | `non_goals_for_v0` forbids external fetches |
| (implicit) ticket should be good | "Good" is subjective | Schema enumerates every required field and empty-field behavior (AC5) |

### 2.4 Decision rationale — why this shape, not another

- **Why YAML rather than prose?** Not because YAML is better, but because the shape is the point. Headings, bullets, or JSON would all work. The constraint is that *every section is named and findable*; an agent reading an unlabeled paragraph cannot tell whether a line is a requirement, an aspiration, or a Slack aside.
- **Why inline the schema?** A model asked to "match our ticket format" will invent one. Inlining prevents a confident wrong answer and makes the brief auditable without reading five other documents.
- **Why list `non_goals` *and* `out_of_scope`?** Non-goals are things we've decided *not to do and don't intend to do*; out-of-scope are things we might do later but not here. The distinction stops the agent from treating "not now" as "add a TODO."
- **Why name every failure mode?** Agents default to optimistic paths. Timeouts, invalid JSON, auth failures are the *most* likely production outcomes and must be written down or they become incidents.
- **Why leave `privacy_review_id` as a placeholder and label it?** Honest unknowns are better than invented facts. A `PLACEHOLDER` tag is a clear signal the agent should surface rather than fabricate — and matches the research-blocker convention this repo uses in prose.

## 3. Validation steps

1. **Red-team the rewrite with an actual agent.** Paste only the rewritten PRD into a code-generation agent and ask it to scaffold the handler. Inspect the generated code for (a) fields it added that aren't in the schema, (b) constraints it silently dropped, (c) any made-up team names, URLs, or IDs. Each one is a gap in the brief, not in the agent.
2. **Blind reader test.** Give the rewrite to a teammate who has never heard of the feature. They should be able to list, without asking you, the inputs, the outputs, the hard constraints, and the three things the agent must *not* do. If they can't, a section is still implicit.
3. **Delete-and-rebuild test.** Delete one subsection at a time and ask whether the agent can still produce a correct-enough implementation. Sections that pass this test are redundant. Sections where the implementation now diverges are load-bearing — keep and protect them.
4. **Acceptance-criterion executability.** For each AC, write the one test you would run to confirm it. If you can't name the test, the AC is still prose, not a criterion.
5. **Trace coverage.** For each non-goal, locate the legacy PRD phrase or team expectation that would have invited its violation. Un-traced non-goals are speculative and can be cut; untraced legacy phrases are leaks you missed.

## 4. Rubric for peer review of a rewrite

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Inputs are named with source, shape, and limits | "Some text" | Named inputs with sources | Also includes PII handling and size caps |
| 2 | Outputs have a structured schema inline | Prose only | Schema with field names | Also includes per-field types, limits, and empty-field behavior |
| 3 | Non-goals are explicit and traced to a legacy phrase they close | None | 3+ listed | Each non-goal cites the legacy phrase it rules out |
| 4 | Acceptance criteria are checkable without new conversations | "Users will like it" | Given/When/Then with concrete inputs | ACs cover both success and specific failures |
| 5 | Constraints are quantified | "Fast and private" | Latency, cost, or privacy named with a number or policy ID | Also includes retention and the owning review/approval |
| 6 | Unknowns are labeled, not invented | Confident claims about unverified facts | Placeholders are tagged | Each placeholder names what will unblock it |
| 7 | Failure modes are named, not implied | None | At least 3 named with handling | Each includes "do not retry silently" or an explicit fallback |
| 8 | No references to people, docs, or teams by name without inlining what they'd contribute | "See Priya's format" | Named reference with the information inlined | No external dependency the agent must satisfy by guessing |
| 9 | Scope is bounded by both "non-goals" and "out-of-scope" | Single blurred list | Distinction present | Each item in both lists is testable |
| 10 | The rewrite would survive the Delete-and-rebuild test in §3.3 | Agent diverges from any section | Removing a non-core section does not break execution | Core sections, when removed, cause clear divergence; the brief is tightly minimal |

## 5. Common mistakes

- **Rewriting tone without rewriting structure.** The document reads cleaner but still assumes the reader knows what "our ticket format" is.
- **Making every section long.** Agent briefs should be *short and dense*. If a section has three paragraphs, it probably has three decisions mashed together; split and label them.
- **Keeping "we'll figure it out" as a stretch note.** Agents will figure it out — in a direction you did not choose. Replace with a non-goal or a placeholder.
- **Inlining examples without labeling them as examples.** Models treat prose as instructions by default. Mark examples with `# illustrative` or similar or they become requirements.
- **Omitting failure modes because the happy path is "obvious."** The happy path has one shape; the unhappy paths have many. The unhappy paths are where ungoverned behavior actually appears.
- **Using one synthetic input to stand in for the real distribution.** Agents over-fit to the one worked example you inline. Include at least one adversarial shape (empty input, oversized input, hostile input) so the agent sees the frontier.
- **Treating "the model can ask follow-up questions" as a scope reduction.** It is not; an agent that cannot ask follow-up questions in production will fabricate answers to the questions the brief didn't answer.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **GOVERN** function (GOVERN 4: roles and responsibilities) and the **MAP** function (MAP 2: system purpose and context) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors the "do not fabricate / do not leak" non-goals in this rewrite — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic library used to seed the "failure modes the agent must handle" list when the input surface is untrusted — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature, the legacy PRD excerpt, the rewritten YAML, and the illustrative identifiers (PR-2026-0414, PM-ALL, ENG-TICKET-v2) are fabricated for teaching. No real product, team member, or document is referenced. -->
