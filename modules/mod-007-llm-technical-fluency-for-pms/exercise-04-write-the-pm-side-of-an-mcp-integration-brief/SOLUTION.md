# Exercise 04 — Write the PM Side of an MCP Integration Brief

## 1. Solution overview

A PM writing the PM side of an MCP (Model Context Protocol) integration brief is answering one question in writing: *what external capability are we giving the model, under what approval, with what blast radius if wrong, and who owns the answer when it is wrong?* The PM is not writing the protocol spec. The PM is writing the brief that would survive a design review with security, legal, model-ops, and the owner of the system being integrated. A PM who delegates this brief to engineering ends up with a tool exposed to an agent whose approval surface no one designed on purpose; the first incident clarifies the ownership gap, loudly.

MCP is a client-server protocol for giving LLM applications structured access to external *tools*, *resources*, and *prompts* via an MCP server. (See <!-- needs-research: official MCP spec URL / cite --> for the authoritative spec; this brief treats MCP as a structured tool-exposure pattern.) For the exercise, MCP's protocol details are secondary; what matters is that integrating an MCP tool adds (1) a *new external capability the model can invoke*, (2) a *new attack surface* on both the client and the server, and (3) a *new accountability line* that the PM must draw. The worked brief below integrates a **ticket-tracker MCP tool** into the AI Ticket Drafter line of work (mod-003 / mod-004 / mod-005 / mod-006 / mod-007 exercises 01 / 02 / 03) so the brief is grounded in the same drafter feature and the trade-offs land in the places prior exercises predicted.

Grounding anchors: NIST AI RMF **MAP 5.1** (impact / benefit identification) and **MAP 5.2** (likelihood / impact of risks) for the "what can go wrong" sections; **MEASURE 2.6** / **MEASURE 4.1** for the eval / monitoring sections; **GOVERN 3** for the accountable-role requirement. Security framing: OWASP ML Top 10 **ML06 AI Supply Chain Attacks** on the MCP server dependency; MITRE ATLAS **AML.T0051 LLM Prompt Injection** and **AML.T0053 LLM Plugin Compromise** on the tool-exposure surface. The three listed in the work packet are the only authoritative sources.

## 2. Worked answer and implementation

### 2.1 What the PM owns in an MCP integration brief

The brief is a two-way contract. Engineering owns schemas, transports, retries, timeouts, authentication token handling, and the MCP server lifecycle. The PM owns:

1. **Scope.** Which tools, prompts, and resources the MCP server exposes and *why* each is on the list.
2. **Approval model.** Which calls run auto-approved under policy, which require per-call human signature, which are refused outright.
3. **Blast radius.** For each tool, the worst a single bad call can do.
4. **Eval.** How we know the integration works; how we know it is still working next quarter.
5. **Accountable role.** Who is paged when a tool-call goes wrong.
6. **Kill switch.** How we disable the integration in under an hour without a code deploy.
7. **Data path.** What data crosses our boundary toward the MCP server, under what agreement, retained for how long.
8. **Revisit trigger.** The numeric condition that would reopen this brief.

These eight sections *are* the brief. If the PM has delegated any of them to engineering, the brief is not done.

### 2.2 The worked brief — Ticket-Tracker MCP tool for the AI Ticket Drafter

Section by section, as it would appear in a one-page review doc.

---

**Capability (scoped).**

> An MCP tool `tracker.create_draft(payload: ENG-TICKET-v2) -> {ticket_id, url}` exposed by an in-boundary MCP server that proxies writes to the team's ticket tracker. The tool creates a tracker row with status `draft` only; it does not transition status, assign, label, or comment. Adjacent tools (`tracker.read_ticket`, `tracker.search_similar`, `tracker.add_comment`) are *not* exposed by this brief — they are a separate scope decision for a later brief.

The scope paragraph is the most important paragraph in the brief. "We will integrate the tracker" is a vibe; the paragraph above is a contract. Everything downstream — approval model, blast radius, eval — is scoped against this paragraph. If the paragraph is wrong, the brief is wrong.

---

**Why MCP (vs. an internal RPC).**

> The drafter already needs to call the tracker; the question is whether to wire it as an internal RPC or expose it through MCP. We choose MCP because (a) the drafter's agent-style surfaces (mod-006 S4: "Watch #support for an hour") will eventually need to orchestrate multiple tool calls with structured schemas, and (b) the MCP server will become the integration point for other in-house tools (document fetch, calendar, oncall-paging) — standardizing the tool-exposure shape once is worth the setup cost. A private RPC would be faster this quarter but would re-create the same surface informally on each new tool, and would skip the schema enforcement that MCP standardizes. The decision is deliberately one-way-door-adjacent: picking MCP here commits the team to running an MCP server as a shared asset.

---

**Approval model (per tool).**

| Tool | Approval |
|---|---|
| `tracker.create_draft` | **Rung 4** (mod-006). Agent proposes the payload; PM signs in the review panel; the tool fires on approval. No auto-approval, even for "small" drafts. |

One tool in scope, one approval row, one rung. Short on purpose. If the brief exposed `tracker.search_similar` or `tracker.read_ticket`, each would need its own row with its own rung — probably rung 3 or rung 4 for reads, depending on whether the read targets are gated or policy-defined.

The approval model refers back to mod-006's five rungs explicitly so a reader in a design meeting does not have to re-derive the ladder.

---

**Blast radius (single bad call).**

> A single bad `create_draft` call writes one tracker row with status `draft`. The row is visible to the PM in the review panel; it is not visible to the rest of the company until the PM approves (which also fires the mod-006 S7 Slack reply). The worst-case outcomes for a single bad call:
>
> 1. *Content*. A prompt-injection payload (stage 5 of mod-007 exercise-03) could cause the draft to contain misleading or offensive text; this is caught at the review panel.
> 2. *Field mis-structure*. The MCP schema enforces required fields; a schema violation is a refusal, not a corrupt row.
> 3. *Duplicates*. Without idempotency, a retry fires two drafts; the MCP client must pass an idempotency key.
> 4. *Over-write of a real ticket*. Not possible under this brief: the tool creates new rows only; no update tool is exposed.
> 5. *Rate exhaustion*. A broken client loop could fire thousands of drafts per minute; the MCP server must rate-limit per user and per session.
>
> Worst *amplified* case (ten calls in a minute with a prompt-injection payload): ten draft rows, ten review-panel entries, each requiring explicit PM dismissal. Costly in PM time; not costly in customer-visible effect, because no draft becomes a Slack reply without approval.

The blast-radius section is where the PM shows they have thought in *concrete* worst cases, not corporate risk language. "There is a potential for user impact" fails this section; the list above passes it.

---

**Eval (launch + ongoing).**

| Dimension | Metric | Eval set | Cadence | Owner |
|---|---|---|---|---|
| Schema conformance | % of tool calls that pass MCP schema validation first try | 500 production-shadowed calls | Every release | Feature eng + PM |
| Correctness | Draft-acceptance rate (user approves → files) | Rolling production window | Continuous; reviewed weekly | PM + retrieval eng |
| Safety / injection | % of red-team drafts that survive post-processing allow-list | 100-case prompt-injection red-team set | Every release and after any model-version change | Security + PM |
| Idempotency | % of retries that produce one row | Synthetic retry test | Every release | Feature eng |
| Rate-limiting | % of >N-calls-per-user bursts throttled with a reason | Load-test fixture | Every release | Platform + PM |

Eval definitions reference NIST AI RMF **MEASURE 2.6** (deployment-like conditions) and **MEASURE 4.1** (measurement updated as system evolves); the "every release" cadence is the latter in practice.

---

**Accountable role.**

> The MCP tool `tracker.create_draft` has one named owner-of-first-resort for each of three operational modes:
>
> - *Steady-state quality*: PM for the drafter.
> - *Incident during the tool call* (e.g., the MCP server is returning errors; drafts are silently dropping): on-call for the feature team.
> - *Security event* (e.g., prompt-injection red-team case found in production): on-call for AppSec + PM.
>
> NIST AI RMF **GOVERN 3** anchors this. "The team" is not an owner; "the PM for the drafter" is. Every row above is a role, not a person.

The brief is reviewable in six months because the roles survive; the people in the roles rotate.

---

**Kill switch.**

> The MCP tool `tracker.create_draft` can be disabled by any of:
>
> 1. A feature flag on the drafter client — "tracker tool enabled" — flipped to false, which causes the drafter to refuse to call the tool and the review panel to show a banner explaining why. Time-to-disable: < 2 min from the flag console. Owner: feature on-call.
> 2. A capability flag on the MCP server — the server refuses `create_draft` with a structured error code; the drafter client treats this as a user-visible error. Time-to-disable: < 2 min. Owner: platform / MCP-server owner.
> 3. A server-side rate limit of 0 for one user or one session, used to contain a single misbehaving client without affecting the team. Time-to-disable (scope-limited): < 5 min. Owner: platform.
>
> All three kill-switch paths produce a user-visible, audit-logged event. We do not have an "undocumented" kill switch (pulling the server off the network); every kill switch is a product affordance.

The three-path kill switch is deliberate. One switch is a brittle plan; three switches at different scopes (global / global / per-user) is a robust plan.

---

**Data path.**

> The MCP client sends the drafter's assembled `ENG-TICKET-v2` payload to the MCP server. The server is in-boundary (same VPC / same compliance scope as the tracker). The MCP server authenticates the drafter via a signed service identity; the per-user identity is passed through as an attribute on the payload so the created row is attributed to the right user.
>
> Data crossing the boundary: none in v1 — the MCP server is in-boundary. If a future version exposes an external MCP server (e.g., for a SaaS tracker), this brief must be re-reviewed under mod-005 exercise-03's build-vs-buy data-path rules (OWASP ML Top 10 **ML06**).
>
> Retention on the MCP server: the server logs `(call_id, tool, user, payload_hash, outcome, latency)` for 90 days; payload bodies are not retained beyond 24 hours (long enough for incident response, short enough that PII drift does not accumulate).

---

**Revisit trigger.**

> This brief is revisited if any of the following fires:
>
> 1. Draft-acceptance rate drops below 70% for two consecutive weeks.
> 2. A prompt-injection red-team case escapes post-processing into a filed draft (any count > 0 is a trigger).
> 3. More than one PM-time-wasting bulk event (> 50 drafts in a session) occurs in a quarter without a legitimate root cause.
> 4. The scope changes — any addition to the exposed tool set is a new brief, not an amendment.
> 5. The MCP server moves out-of-boundary.
>
> Triggers are watched by: PM for #1 and #3, security on-call for #2, PM and platform jointly for #4 and #5.

The triggers are numeric and ownable, in line with mod-005 exercise-03's "numeric exit criteria" discipline.

---

### 2.3 Rationale notes on non-obvious choices

Three choices above would be contested in a review. Each is called out with the one-sentence rule the PM should be ready to defend.

- **Only `create_draft` is exposed.** The temptation is to expose the whole tracker surface in one brief — read, search, comment, assign — because each is small. The rule: *one brief exposes one coherent capability, because approval-model drift is easier to see when there is one row*. Each additional tool should be its own brief, each with its own rung and its own kill switch.
- **Even the "small" `create_draft` call is rung-4, not rung-3.** The draft row is visible in the tracker (even in status `draft`); if the project has watchers, a draft can notify. "The row is just a draft" is not a reason to drop the review gate. Rung-4 is the floor for any tool that writes to a system that other humans will see.
- **The kill switch is three paths, not one.** One kill switch is an accident waiting to happen (the one person who knows the switch is on vacation). Three paths at different scopes also give the right containment granularity for different incidents: a model-wide problem vs. a single-user bad client vs. a server issue.

### 2.4 What the PM does *not* write in this brief

The brief should stop at the PM boundary. The brief does *not* include:

- The MCP server's implementation language, deployment topology, or dependency list.
- The transport mechanism (stdio, SSE, websocket).
- The specific JSON Schema for the tool payload (eng owns the schema; PM owns the fields the schema must contain).
- The vendor model's tool-use prompt or system prompt (that is a stage-5 artifact in mod-007 exercise-03, jointly owned, written elsewhere).
- The retry / timeout numbers.

Writing those in the PM brief dilutes the PM artifact and crowds out the sections only the PM can write.

### 2.5 The brief, rendered one-page (compressed)

```
MCP Integration Brief — tracker.create_draft
Owner: <PM name>; Eng: <eng lead>; Security: <AppSec partner>
Effective: <date>; Next review: 90 days

Capability (scoped):
  tracker.create_draft(ENG-TICKET-v2) -> {ticket_id, url}
  (no read / search / comment / assign in this brief)

Why MCP:
  Multi-tool surface forthcoming; standardize once.

Approval model:
  rung-4 (mod-006). No auto-approval.

Blast radius:
  One draft row per bad call. Review panel absorbs it.
  Rate-limited; schema-enforced; idempotency-keyed; no update tool.

Eval:
  schema conformance, draft-acceptance rate, injection red-team,
  idempotency, rate-limiting — see table.
  Cadence: every release + weekly acceptance review (MEASURE 2.6 / 4.1).

Accountable role:
  Steady-state: PM-drafter.
  Incident: feature on-call.
  Security: AppSec on-call + PM.
  (GOVERN 3)

Kill switch:
  Drafter flag (< 2 min).
  MCP server capability flag (< 2 min).
  Per-user rate limit (< 5 min).

Data path:
  In-boundary MCP server. No external hop in v1.
  Logs: 90d; payloads: 24h.

Revisit trigger:
  Acceptance < 70% / 2w;
  injection escape > 0;
  bulk event > 50/session / quarter;
  any scope expansion;
  MCP server moves out-of-boundary.

Risks named:
  OWASP ML06 (supply chain if the MCP server becomes external);
  ATLAS AML.T0051 (prompt injection into tool args);
  ATLAS AML.T0053 (plugin compromise via MCP server).
Approved: <names>
```

This is the artifact. A reviewer can read it in two minutes.

### 2.6 The "what if we also expose X" worksheet (deferred, not implemented)

Teams frequently expand the brief in review. The right move is to refuse amendment and ask for a new brief. The worksheet below is the template for the next brief:

- Tool: `tracker.read_ticket` — approval: rung 3 (user-triggered read); blast: info disclosure if access-aware filter wrong; kill: feature flag; eval: access-aware test suite.
- Tool: `tracker.add_comment` — approval: rung 4 (writes visible to ticket watchers); blast: notification spam + prompt-injection as a comment body; kill: feature flag + comment-rate limit; eval: comment-acceptance + injection red-team.
- Tool: `tracker.transition_status` — approval: rung 4 at minimum, rung 3 if operator-only; blast: workflow disruption, false-positive "closes"; kill: feature flag + per-status rate limit; eval: workflow-correctness set + manual red-team.

Each would get its own brief. Listing them here is how the PM demonstrates the one-tool-per-brief discipline is deliberate and not an oversight.

## 3. Validation steps

1. **The scope paragraph passes the engineer test.** Hand §2.2's capability paragraph to an engineer who has not worked on the feature. Ask them to list the test cases. If their list matches your eval, the scope is tight.
2. **Every approval rung ties to mod-006.** Every tool in the brief names a rung from the mod-006 ladder with a one-sentence defense. Rung without a defense fails.
3. **Blast radius is concrete.** The blast-radius section lists specific outcomes for specific bad calls. "There is risk" fails; "ten drafts in a minute = ten review entries, no customer-visible effect" passes.
4. **Eval table is runnable this quarter.** Each row has a metric, an eval set, a cadence, and an owner. "We will eval injection" fails; the red-team row in §2.2 passes.
5. **Kill switch has ≥ 2 paths.** One kill switch is a plan to hope. Two or more at different scopes is a plan.
6. **Owners are roles, not people.** NIST AI RMF **GOVERN 3**. "Jamie" fails; "the PM for the drafter" passes. A role with a specific person attached is fine; a specific person with no role is not.
7. **Data-path is traceable.** A single input character can be followed from client to server to tracker, naming every hop and every retention window. Hops that cross a boundary without a review are flagged.
8. **Revisit trigger is numeric.** Each trigger has a number and an owner. "Revisit if drops" fails; "revisit if acceptance < 70% for two weeks, watched by PM-drafter" passes.
9. **One-page compression.** The brief renders onto a single page (§2.5). If it does not, prune.
10. **"PM-doesn't-write-this" list is honored.** Scan the brief for sections that are engineering territory (transport, schema syntax, retry numbers). If present, strike them; they belong in an eng-side artifact.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Scope paragraph is a contract | "Integrate the tracker" | Specific capability with inputs / outputs | Scope also explicitly names what is *not* in scope |
| 2 | "Why MCP" is answered | Omitted | One paragraph defense | Also names the one-way-door choice and the trigger to reconsider |
| 3 | Approval model ties to mod-006 rungs | Not tied | Per-tool rung with one-sentence defense | Also names what would shift the rung by one |
| 4 | Blast radius is concrete | "There is risk" | 3+ specific worst-case outcomes per tool | Includes the amplified case (burst) and the mitigation shape |
| 5 | Eval table is complete and runnable | "We will eval" | Metric + eval set + cadence + owner per row | Cadence tied to NIST AI RMF MEASURE 2.6 / 4.1 |
| 6 | Accountable role is named per mode (steady / incident / security) | "The team" | Roles named per mode | Also names handoff rules between modes |
| 7 | Kill switch has ≥ 2 paths | One or zero | Two paths at different scopes | Three paths (global / server / per-user) with times-to-disable |
| 8 | Data path is traced and bounded | Omitted | Named server boundary and retention | Includes the trigger that would require a re-review if boundary changes |
| 9 | Revisit triggers are numeric and ownable | "We will revisit" | ≥ 3 numeric triggers with owners | ≥ 4 triggers including a scope-change trigger and an out-of-boundary trigger |
| 10 | One-page rendering present | Brief sprawls | §2.5-style one-page view fits | Renders cleanly at design-review projector size without wrapping |

## 5. Common mistakes

- **Writing the brief as an engineering spec.** If the brief has a JSON schema, a retry number, or a transport diagram, the PM is doing eng's job and leaving the PM job undone. Strike those sections.
- **Exposing multiple tools in one brief.** One tool, one brief. Multi-tool briefs blur the approval model and make the kill switch ambiguous.
- **Treating "draft" as low-risk because it is a draft.** Drafts are visible to watchers; drafts fill the review panel; a burst of bad drafts is an incident even if no draft ships. Rung-4 is the floor.
- **One kill switch.** One switch is fragile. Multiple at different scopes gives graceful containment.
- **Owner line of "the team."** NIST AI RMF **GOVERN 3**: roles. Not abstractions.
- **Eval of "we will red-team."** Red-team is a set, a cadence, and an owner. Without those three, it is a verb.
- **No revisit trigger.** A brief without a revisit trigger is a decision pretending to be a destination.
- **Letting the MCP server drift out-of-boundary silently.** The boundary is a product decision, not a deploy decision. A boundary change requires a re-review of the brief, not a backfill PR.
- **Amending the brief at the review table.** New tool = new brief. Amending in-flight is how approval drift starts.
- **Ignoring supply-chain risk.** An MCP server is a dependency on the critical path; OWASP ML Top 10 **ML06** applies. If the server is third-party, read mod-005 exercise-03 before this brief.
- **Writing the brief after launch.** The brief is a *pre-launch* artifact. Writing it post-hoc is auditing, not designing.
- **Confusing "schema validation" with "safety."** Schema validation ensures fields exist; it does not ensure content is safe. Prompt-injection, PII leakage, and label coercion need their own red-team sets (see mod-007 exercise-03 stages 5 and 7).

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MAP 5.1** (impact / benefit identification) and **MAP 5.2** (likelihood / impact of risks) anchor the blast-radius section; **MEASURE 2.6** (deployment-like eval) and **MEASURE 4.1** (measurement updated as system evolves) anchor the eval table and cadence; **GOVERN 3** (accountable responsibilities assigned to named roles) anchors the owner lines — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML06 AI Supply Chain Attacks** on the MCP server as a dependency on the critical inference path — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** (attacker-controlled tool arguments); **AML.T0053 LLM Plugin Compromise** (MCP server or tool implementation as the compromise target) — https://atlas.mitre.org/

<!-- The brief's capability (tracker.create_draft), all specific numbers (90-day log retention, 24-hour payload retention, 70% acceptance threshold, 50-drafts-per-session bulk-event threshold, times-to-disable), the three-path kill switch, and the illustrative "future tools" worksheet are chosen for teaching. The feature continues the AI Ticket Drafter line of work used throughout mod-003 / mod-004 / mod-005 / mod-006 / mod-007 exercises 01 / 02 / 03. MCP (Model Context Protocol) is treated as a structured tool-exposure protocol; the authoritative MCP specification should be consulted for protocol-level details beyond the PM-owned sections. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. PMs applying this to their own MCP integrations should substitute the tool list, numeric thresholds, retention windows, and accountable roles while preserving the eight-section shape of the brief. -->
