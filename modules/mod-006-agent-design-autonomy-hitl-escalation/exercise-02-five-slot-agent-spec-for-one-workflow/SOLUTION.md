# Exercise 02 — Five-Slot Agent Spec for One Workflow

## 1. Solution overview

Most "agent specs" in PM decks are prose paragraphs that cannot be built from. The five-slot spec is the opposite: a short, fixed-shape document that forces the PM to name — in writing, before an engineer picks up the ticket — the five things an agent cannot run without. If any one of the five slots is empty, the agent is not yet specifiable; if any one is vague, the agent is not yet reviewable.

The five slots are:

1. **Goal + stop condition** — what the agent is trying to accomplish and the precise condition under which a run must end (success, refusal, timeout, kill).
2. **Inputs + input-trust class** — exactly what the agent reads and which of those inputs are trusted vs. attacker-reachable.
3. **Tools + action surface** — the finite list of calls the agent can make, each labeled read-only / write / side-effecting, with per-tool rate limits.
4. **Human-in-the-loop (HITL) gates** — where in the loop a human must sign, what they are signing, and the fallback if no human is available in time.
5. **Failure modes + escalation hooks** — the named ways this agent fails, which failure fires which escalation (pager / ticket / silent log), and the kill switch.

The worked answer applies the five slots to the **AI Support-Thread Triage Agent** — the rung-4 "watch #support for an hour and queue drafts for review" workflow from mod-005 ex-01 and mod-006 ex-01 (surface A, step S4). The feature is chosen because it is rung-4, auth-adjacent at the Slack-reply boundary, and reads inputs no PM pre-screened — the shape where a vague agent spec causes the most damage.

Grounding. NIST AI RMF **GOVERN 1.4** (processes for oversight), **GOVERN 3** (accountability), **MAP 5.1** (impact identification), **MEASURE 2.6** (deployment-like eval), **MANAGE 2.4** (incident response) land on different slots of the spec; the five slots are a presentation of those obligations in a form a PM can hand to an engineer. OWASP ML Top 10 and MITRE ATLAS inform the tools and failure-mode slots because those are where attacker surfaces live.

## 2. Worked answer and implementation

### 2.1 Five-slot spec — Support-Thread Triage Agent v0.1 (illustrative)

The spec is written as a single document, in the five-slot order, with no filler between slots. A real spec of this agent should fit on one printed page.

---

#### Slot 1 — Goal + stop condition

**Goal.** For a PM-initiated session of bounded duration, read eligible threads from a specified Slack channel and produce a draft ticket in `ENG-TICKET-v2` for each thread the agent believes meets the signal bar. Drafts land in the "AI Drafts" review queue, not the main tracker. The agent's own output is draft tickets and queue annotations; it does not file, assign, or notify.

**Session parameters (set by the PM at session start).**

- `channel`: one Slack channel ID, must be in the allowlist.
- `duration`: integer minutes, 15–120.
- `signal_bar`: enum of `{low, medium, high}`; defaults to `medium`.

**Stop condition — the run ends exactly when any one of the following fires:**

- `duration` elapsed.
- PM clicks **Stop** in the session UI.
- Queue depth reaches 10 unreviewed drafts (back-pressure stop; prevents the queue from becoming unreviewable).
- The agent has emitted 3 refusals in the last 10 threads (self-doubt stop; a run that cannot classify is not a healthy run).
- The kill switch fires (operator action; see slot 5).

The *last-agent-action-before-stop* is always "write a session summary to the queue header." No partial write may be in flight at the moment of stop.

Grounding. NIST AI RMF **GOVERN 1.7** (safe retire / decommission of individual runs) — every run must have an unambiguous end state. The back-pressure and self-doubt stops are what prevent a session from degenerating into a runaway when something upstream is wrong.

#### Slot 2 — Inputs + input-trust class

| Input | Source | Trust class | Mitigation applied |
|---|---|---|---|
| Thread messages | Slack API, within the session's channel + window | **Attacker-reachable** (any employee can post, including bots) | Prompt-injection screening; links are redacted to hostnames before being shown to the model; `@mentions` are unresolved |
| Thread participants' display names and team | Slack API, user profile | Trusted (internal directory) | Rate-limited; cached for session |
| Reporter's past ticket count | Internal `ENG-TICKET-v2` read API | Trusted (internal) | Rate-limited; read-only scope |
| PM's session parameters | Session UI | Trusted (user-owned) | Validated against the allowlist |
| Current time | System clock | Trusted | n/a |

**Not read** (explicit, in writing): DMs, private channels, user emails, past DM history, Jira tickets from other projects, incident docs. The spec names what the agent does *not* see because the attack surface is defined as much by what you refuse to read as by what you read.

Grounding. OWASP ML Top 10 **ML01 Input Manipulation Attack** and **ML02 Data Poisoning Attack** are the drivers for the trust-class column; MITRE ATLAS **AML.T0051 LLM Prompt Injection** is the specific tactic the thread-messages row mitigates.

#### Slot 3 — Tools + action surface

The agent has **four tools**. Nothing else is callable. The list is a hard allowlist in the agent runtime and in the audit log — if a log line names a tool not on this list, it is a security incident.

| Tool | Purpose | Class | Rate limit | Audit |
|---|---|---|---|---|
| `slack.get_messages(channel, since, until)` | Read thread messages within the session window | Read-only | 60 calls per session | Every call logged with `trace_id` |
| `tickets.search(query, limit=10)` | Look up prior similar tickets for reporter / topic | Read-only | 20 calls per session | Every call logged |
| `drafts.create(ticket_payload, session_id)` | Create a draft ticket in the AI Drafts queue | Write (internal only; does not file into main tracker) | 1 call per queued thread | Every call logged with full payload |
| `queue.annotate(session_id, note)` | Write a human-readable note on the queue header (session summary, back-pressure flag, refusal tally) | Write | 20 calls per session | Every call logged |

**Explicitly out of the action surface** (the spec is written in the negative form because that is what a reviewer scans for): `slack.post_message`, `tickets.create`, `tickets.assign`, `users.notify`, any email, any webhook, any shell, any vendor API that is not `slack.*` or `tickets.*`.

**Tool-use invariant.** For any thread, the agent performs at most one `drafts.create` call. Retries are modeled as `queue.annotate` with a reason, not as duplicate drafts.

Grounding. MITRE ATLAS **AML.T0053 LLM Plugin Compromise** is the reason the tool list is a finite allowlist with per-tool rate limits; **AML.T0054 LLM Jailbreak** is the reason the write tools are internal-only at this rung.

#### Slot 4 — Human-in-the-loop (HITL) gates

Three gates. In order.

1. **Session-start gate.** The PM sees the resolved session parameters (channel name in English, duration in minutes, signal bar) and must click **Start**. Starting without this click is impossible in the UI and impossible in the agent runtime (there is no `agent.start_without_review` path). The signature is logged with `session_id`.

2. **Per-draft queue gate.** No draft becomes a filed ticket without a PM signature on the queue card. The queue card shows: thread permalink, the draft's title + fields, the confidence score, the list of sources the agent cited, and the audit log for that draft. The PM has three actions: **File**, **Edit and file**, **Discard with reason**. "Discard with reason" is mandatory because silent discards do not feed the eval set.

3. **Post-session session-summary gate.** When the session stops, the PM is prompted to accept or reject the agent's session summary. Accepting folds the summary into the weekly agent-health review (see slot 5); rejecting opens a reason field. This gate is what prevents sessions from disappearing into a log without a post-mortem.

**Fallback if no human is available.** If the PM does not sign the per-draft gate within 24h, the draft goes to a **cold queue** and is not acted on; it is never auto-filed. The cold queue is reviewed weekly by the PM's lead. The agent must not emit a Slack reply or any other external effect against a cold-queue item.

**HITL cannot be weakened by configuration.** The per-draft queue gate is not a feature flag. A release that proposes to skip the gate is a rung-5 release (see mod-006 ex-01 §2.6), not a configuration change.

Grounding. NIST AI RMF **GOVERN 1.4** (processes for human oversight), **GOVERN 3** (accountability) — the gates are the mechanism by which oversight exists and accountability has a signature.

#### Slot 5 — Failure modes + escalation hooks

The spec names each failure mode, where it is detected, which escalation it fires, and who owns the pager.

| # | Failure mode | Where detected | Fires | Owner | SLA |
|---|---|---|---|---|---|
| F1 | Agent produces a draft that references a thread outside the session's channel or time window | `drafts.create` server-side validation | Hard kill of the session; pager to platform on-call | Platform | 10 min |
| F2 | Agent calls a tool not on the allowlist | Runtime guard | Hard kill; pager to security on-call | Security | 10 min |
| F3 | Prompt-injection signature in a thread message triggers refusal; agent emits ≥3 refusals in the last 10 threads | Agent runtime + session metrics | Soft stop (self-doubt stop in slot 1); ticket to agent-owner team | Agent-owner team (the PM for this feature) | 24h |
| F4 | Model latency p95 exceeds 15s over a 5-minute window | Runtime metrics | Soft stop; chat-ops notice to the agent-owner team | Agent-owner team | 24h |
| F5 | Reviewer cold-queue count exceeds 25 at end of session | Queue metrics | Chat-ops notice to the PM's lead; no pager | PM's lead | Weekly review |
| F6 | Audit-log gap (missing `trace_id` on a tool call) | Audit sink | Hard kill; pager to security | Security | 10 min |
| F7 | Reporter in a thread is on the sensitive-accounts allowlist | Input filter | Refusal on that thread; `queue.annotate` with reason; no draft | Agent-owner team | Weekly review |
| F8 | Rung drift — a release attempts to add a write tool outside the current allowlist | Release review (pre-prod) | Release blocked | Agent-owner team + security | Pre-release |

**Kill switch.** One operator action, available from a runbook, disables all sessions across the team within 60 seconds and preserves all logs for 30 days. The kill is drill-practiced monthly; the drill fails if it takes more than 10 minutes from "runbook opened" to "sessions stopped."

**Agent-health review.** Weekly, 30 minutes, four fixed inputs: refusal rate, cold-queue count, discard-with-reason tally, F3–F5 counts. A missing number is a red mark on the review, not a pass.

Grounding. NIST AI RMF **MANAGE 2.4** (change and incident response) is what the F1–F8 table operationalizes; OWASP ML Top 10 **ML05 Model Theft** and **ML06 AI Supply Chain Attacks** are reasons F2 and F6 are hard-kill rather than soft-stop (an unauthorized tool call or an audit gap may itself be an extraction attempt).

---

### 2.2 Decision rationale — the slots and their order

- **Goal + stop before inputs.** A spec that names inputs before it names the stop condition tempts the engineer to let the stop condition emerge from the inputs ("until the channel goes quiet"). It won't. Stop conditions are design, not emergent.
- **Inputs before tools.** The trust class of the inputs is what sets the tools' guardrails, not the other way around. An agent that reads attacker-reachable inputs needs tools with per-tool rate limits and no external-write class at this rung; an agent that reads only trusted inputs could, in principle, run a looser tool list.
- **Tools before HITL.** HITL gates are placed *relative to tools* — they sit at the moment of the first write or first external effect. If you write HITL before tools, you tend to write "the user reviews the output," which is rung 3 phrasing and does not specify the gate at a rung-4 agent.
- **Failure modes last — and tied to escalation.** A failure-mode list that does not route each mode to a named owner is a vibe. The table's rightmost columns (Owner, SLA) are what the on-call team uses when the pager rings, so they are what the PM owes the on-call team.

### 2.3 What the spec deliberately does *not* include

- **No model name.** The model is a configuration of this agent, not a slot. Model swaps ride their own release (see mod-002 ex-04 on silent regressions). A spec that hardcodes a model will go stale within a quarter.
- **No prompt text.** The spec names tools, inputs, and gates; the prompt is an artifact subject to its own eval. Teams that write the system prompt into the spec end up version-ing two things in lockstep when they should be independent.
- **No KPI targets.** Those live in the eval plan (see mod-002 and mod-005 ex-02). The spec is a design doc, not a metric sheet.
- **No roadmap.** "We will add email sending later" belongs in a roadmap, not in the action surface slot. The action surface is a hard allowlist.

### 2.4 Review paper trail (what the spec produces for a reviewer)

A completed five-slot spec should, by its structure, make the following claims falsifiable in one reading:

- *"This agent cannot run forever"* → slot 1 names the five stop conditions.
- *"This agent cannot read what it is not supposed to read"* → slot 2 names inputs and what is explicitly not read.
- *"This agent cannot write anywhere we do not intend"* → slot 3 names the finite allowlist and the negative list.
- *"A human signs before anything leaves our systems"* → slot 4 names the gate and the fallback when the human is absent.
- *"Every named failure fires a specific escalation"* → slot 5 is the pager routing table.

If a reviewer can read the spec and still believe any of those five claims is unfalsifiable, the spec is not done.

## 3. Validation steps

1. **Slot completeness.** For each of the five slots, write the one-sentence version of its content (as in §2.4). If a slot cannot be summarized in one sentence, it is either over- or under-specified; revise the slot.
2. **Negative-form scan.** Read slot 2 and slot 3 looking only for the *negative* lists ("not read," "not callable"). If either list is missing, the attack surface is undefined. Attack surface is defined by subtraction.
3. **Five-stop-conditions check.** Slot 1 must name at least three independent stop conditions (time, back-pressure, self-doubt, operator, policy). An agent with only "time elapsed" as its stop is a runaway waiting to happen.
4. **Gate-to-action adjacency.** In slot 4, walk from each gate to the first tool call it approves. If a tool call in slot 3 has no gate in slot 4 adjacent to it, either the tool is read-only and that is fine, or you are missing a gate.
5. **Failure-mode → owner round trip.** Pick two failure modes from slot 5 at random. For each, ask the named owner if they would accept the pager. If the answer is "I didn't know about this," the spec is not yet ratified; it is a draft.
6. **Kill-switch drill feasibility.** Read the kill-switch sentence. Can an on-call engineer, who has never seen the agent, execute it from the runbook within the stated SLA? If not, fix the runbook or fix the SLA; do not fix the kill switch.
7. **ATLAS tactic review.** Walk slots 2, 3, and 5 against the ATLAS tactics cited (AML.T0051, AML.T0053, AML.T0054). Each tactic should map to at least one input mitigation, one tool constraint, or one failure mode. A tactic with no landing is either not in scope (say so) or an undefended surface (fix it).
8. **Rung-stability test.** Hand the spec to a second PM. Ask them which rung on the mod-005 ex-01 ladder this agent is at. If they do not answer rung 4 within one minute, the spec is not legible at its own autonomy level.
9. **"What is not in this spec" read.** Confirm §2.3 or its equivalent is present. A spec that cannot say what it is *not* responsible for leaks scope at review time.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | All five slots present and in order | ≤3 slots or out of order | All five slots, in order | Order is defended in a rationale note (as §2.2) |
| 2 | Goal + stop names ≥3 independent stop conditions | Only "time elapsed" | Three+ stops (time, operator, back-pressure) | Also names self-doubt / policy / kill switch |
| 3 | Inputs slot names trust class per input | Inputs listed only | Trust class per input and per-mitigation note | Also names "not read" list explicitly |
| 4 | Tools slot is a finite allowlist with per-tool rate limits | Tools listed without limits | Allowlist with limits and audit requirement | Also names the negative list (what is not callable) |
| 5 | HITL gates are adjacent to tools, not generic | "The user reviews the output" | Named gates at session start, per write, and post-session | Fallback when human is absent is explicit; HITL is not a feature flag |
| 6 | Failure modes route to a named owner and SLA | Failure modes only | Failure modes with owner and SLA | Hard-kill vs. soft-stop distinction defended per row |
| 7 | Kill switch is operationally real | Mentioned | One-action kill with a stated SLA and a drill cadence | Drill has a fail condition and a historical pass rate |
| 8 | Spec declines to overspecify | Model name and prompt in the spec | Spec names what it does *not* include (model, prompt, KPIs) | Also justifies each exclusion |
| 9 | Security grounding is specific | Mentions OWASP/ATLAS once | Tactics mapped to slot 2 inputs and slot 3 tools | Also mapped to specific failure-mode rows |
| 10 | Spec is reviewable, not narrated | Prose paragraphs replace slot structure | Slot structure is visible on first read | Five-claim summary (as §2.4) could stand alone as a review signature |

## 5. Common mistakes

- **Writing one long paragraph instead of five slots.** The slots exist so a reviewer can scan them individually. Prose destroys that property.
- **Omitting the negative lists.** "What the agent does not read" and "what the agent cannot call" are the two sentences that define the attack surface. Without them, a later contributor assumes whatever is convenient, and the surface grows silently.
- **Making HITL a feature flag.** If the gate in slot 4 can be disabled from a config, it is not a gate; it is a comment. Gates survive a config rollback.
- **Naming failure modes without naming owners.** The failure mode is for the engineer; the owner column is for the on-call engineer. A failure-mode table without owners is a half-table.
- **Putting "latency" everywhere in the eval slot.** Latency is a cost; it is a soft-stop in the failure-mode table, not a goal in the stop-condition slot.
- **Letting the goal statement end with "and more."** If the goal is open-ended, the stop condition is a vibe. Open goals do not get written agents; they get scope-creeping assistants.
- **Specifying the model in slot 1 or slot 3.** Model choice is configuration. Spec changes when design changes; model swaps ride their own release (mod-002 ex-04).
- **Writing a kill switch sentence that cannot be drilled.** "The platform team can stop the agent" is a sentence; "any operator can execute `agents.kill --team X` from the shared runbook within 10 minutes" is a drill-able kill switch.
- **Letting the input-trust column say "trusted" for everything.** If a human posts into the system, that input is attacker-reachable; the mitigation column must be non-empty for it.
- **Allowing the spec to grow past one page.** A five-slot spec that will not fit on one page is either specifying two agents or specifying configuration.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **GOVERN 1.4** (processes for human oversight) and **GOVERN 3** (accountability) land on slot 4 and slot 5; **GOVERN 1.7** (safe retire / decommission) lands on slot 1's stop conditions; **MAP 5.1** (impact identification) and **MEASURE 2.6** (deployment-like eval) are the lens on slot 2 and slot 5; **MANAGE 2.4** (change and incident response) is the lens on slot 5 — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML01 Input Manipulation Attack**, **ML02 Data Poisoning Attack**, **ML05 Model Theft**, **ML06 AI Supply Chain Attacks** inform slot 2's trust classes and slot 5's hard-kill reasoning on tool / audit anomalies — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection**, **AML.T0053 LLM Plugin Compromise**, **AML.T0054 LLM Jailbreak** are the specific tactics the tool allowlist, the input mitigations, and the refusal-tally stop condition defend against — https://atlas.mitre.org/

<!-- The Support-Thread Triage Agent, the specific tool names (`slack.get_messages`, `drafts.create`, etc.), the numeric thresholds (60 calls per session, 10 unreviewed drafts, 24h cold-queue SLA, 10-minute kill-switch drill), the "AI Drafts" queue, and the failure-mode routing choices are illustrative and chosen to demonstrate the five-slot shape. The five slots themselves and their order are the reusable instrument; teams substituting their own agent should keep the slots and their order, substitute content, and defend substitutions against the same NIST AI RMF, OWASP ML Top 10, and MITRE ATLAS references. Only the referenced documents are authoritative. -->
