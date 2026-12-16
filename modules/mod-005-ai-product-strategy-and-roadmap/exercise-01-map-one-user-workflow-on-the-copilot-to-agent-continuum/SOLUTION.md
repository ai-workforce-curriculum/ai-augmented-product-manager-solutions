# Exercise 01 — Map One User Workflow on the Copilot → Agent Continuum

## 1. Solution overview

The autonomy continuum is a strategy tool, not a taxonomy. Its job is to make the PM say, in writing, *where their feature lives today, where it should live in 12 months, and what has to be true for each step rightward to be safe.* Teams that skip that sentence either freeze at "copilot that sometimes drafts" forever, or ship an agent on a Tuesday and spend the next quarter apologizing for it.

The five rungs used here are:

1. **Tool** — a deterministic feature the user invokes; the system only runs when a key is pressed and does only what the key says.
2. **Copilot** — the model suggests inside the user's flow (inline completions, side-panel drafts). The user still edits every character that ships.
3. **Assistant** — the user hands over a chunk of work in one request ("draft this ticket from this thread"). The system returns a full artifact; the user reviews and edits before it leaves.
4. **Delegated agent** — the user hands over a task across multiple steps and some elapsed time ("watch #support for the next hour and draft tickets as threads cross the signal bar"). A human approval gate still exists before the artifact becomes real in another system.
5. **Autonomous agent** — the system acts on its own against a standing policy. No per-action approval; the human role is to set the policy, audit the log, and revoke.

The worked answer below walks the **AI Ticket Drafter** (continued from mod-003 and mod-004 — a feature that turns a Slack thread into a draft ticket in `ENG-TICKET-v2`) across all five rungs. All numbers and decisions are illustrative; substitute your feature when you run the exercise.

Grounding. NIST AI RMF **GOVERN 3** (accountable responsibilities) is the "who's on the hook when it's wrong" column on every rung — rightward movement redistributes accountability, so the column is the lens. **MAP 5.1** (impacts and benefits of the AI system are identified) and **MANAGE 1** (risks prioritized by impact) anchor the blast-radius row. **MEASURE 2.6** (performance is evaluated under conditions similar to deployment) is the gate between "copilot evals look good" and "agent runs unattended" — the eval set must mirror the rung you are moving to, not the one you are moving from. OWASP ML Top 10 and MITRE ATLAS appear specifically on rungs 4 and 5, where the system reads inputs no human pre-screened and writes to systems with real blast radius.

## 2. Worked answer and implementation

### 2.1 Five-rung definitions — precise, not vibes

For each rung, nail down six columns before mapping anything. Vague rung definitions are what let teams slide rightward without noticing.

| Column | What it answers |
|---|---|
| Invocation | Who or what triggers a run? |
| Scope of action | What is the system allowed to do in one run? |
| Human approval point | Where in the loop is the human signature? |
| Reversibility | What does "undo" look like if the system is wrong? |
| On-the-hook | Who answers for a bad output — user, PM, model owner, no one? |
| Trust budget cost | What does *a single bad run* cost in user confidence? |

The five rungs, filled in for a generic workflow:

| Rung | Invocation | Scope | Approval | Reversibility | On-the-hook | Trust cost |
|---|---|---|---|---|---|---|
| 1. Tool | User action, each time | One deterministic op | None needed | Trivial — press undo | User owns outcome | Near zero |
| 2. Copilot | User keystroke / cursor focus | Suggest-only in-flow | Implicit — user types over | Trivial — ignore | User owns outcome; PM owns suggestion quality | Low; bad suggestion dismissed |
| 3. Assistant | User request, one artifact at a time | One multi-step generation | Explicit — user reviews before send | Edit before publish | PM + model owner own artifact quality | Medium; a bad ticket in review is embarrassing |
| 4. Delegated agent | User starts a session; agent runs across minutes/hours | Multi-step, possibly multi-source | Gated — human approves artifacts before they land in another system | Partial — some actions are taken (API calls to internal tools) but external effects are gated | PM + eng own the agent; incident path exists | High; one unapproved publish dents trust for the whole class of users |
| 5. Autonomous agent | Standing policy; triggered by the world, not the user | Multi-step, multi-source, side-effecting | Policy-level, not per-action | Depends — some actions genuinely irreversible; rollback is an engineering feature, not a UI feature | Platform/owner team owns runtime; PM owns the policy | Very high; a bad run is a news item inside the company |

Two rules the table forces into view:

- **The approval point moves one rung at a time.** Going from "implicit approval" (copilot) to "no approval" (agent) in a single release is the modal cause of trust blowups. Each rung should be a release boundary.
- **Reversibility does not scale with autonomy.** Rung 5 is often *less* reversible than rung 4 because effects land in other systems before anyone notices. That asymmetry is the whole governance story.

### 2.2 Continuum map — AI Ticket Drafter across all five rungs (illustrative)

| Column | 1. Tool | 2. Copilot | 3. Assistant | 4. Delegated agent | 5. Autonomous agent |
|---|---|---|---|---|---|
| **Feature shape** | Button in the issue tracker labeled "Normalize title to imperative" — rule-based transform, no model | Inline ghost-text completions in the ticket body as the user types | A "Draft from a Slack link" command that, in one shot, produces the full `ENG-TICKET-v2` draft for user review | A session where the PM says "watch #support for the next hour; draft tickets for threads above a signal bar; queue for my review" | A standing rule: any `#support` thread with ≥3 users and an unresolved question past 24h becomes a draft ticket assigned to triage — no per-item review |
| **Invocation** | User clicks button | User types in ticket body | User pastes link, hits Draft | User opens session, sets scope and duration | Policy is the trigger; world events fire it |
| **Reads** | Just the title field | Current ticket body | One Slack thread (user-supplied) | All messages in `#support` during the session window; the user profile of each author; possibly linked docs | Any thread matching the standing policy, 24×7 |
| **Writes** | The title field | Suggests tokens; user accepts | A draft ticket in "draft" state in the tracker; nothing filed yet | Draft tickets into a review queue; marks the Slack thread with a bot reply ("tracked as draft TKT-xxx") | Draft tickets filed and assigned, with the assignee notified |
| **Approval** | None needed — deterministic | User types over suggestions | User reviews and edits before filing | Human reviewer approves each draft in the queue; batched | None per item; policy audit monthly; kill switch always available |
| **Reversibility** | Trivial — edit the field | Trivial — ignore | Trivial — edit or discard pre-file | Partial — the Slack bot reply is public; deleting it is noisy | Weak — the ticket is already assigned; the author got a notification; retracting is a conversation, not a `DELETE` |
| **New failure modes at this rung** | Mis-normalization of a non-English title | Suggestion contaminates user's phrasing; the "AI voice" problem | Hallucinated acceptance criteria; schema drift (adds a `summary` field, drops `non_goals`); the PII slip described in mod-003 ex-04 | Agent drafts on a thread that was a joke; agent reads a private DM channel it was accidentally granted; a session that was supposed to end at :00 keeps running because a step is still "in progress" | Agent files tickets during an incident where the signal bar is meaningless (every thread is loud); poisoned input in a thread causes the agent to do something with a linked tool (prompt-injection → tool misuse); provider silently swaps the model and the policy no longer means what it did |
| **Relevant security surface (OWASP ML Top 10 / ATLAS)** | n/a | n/a | Input handling if the pasted thread is untrusted (ML01 input manipulation); PII in prompts (ML02/ML03-adjacent) | ML02 Data Poisoning (what if `#support` is a surface anyone can post into?); ATLAS AML.T0043 Craft Adversarial Data; AML.T0051 LLM Prompt Injection | All of the above plus ML05 Model Theft (agent that talks to many tools is an extraction surface); ATLAS AML.T0053 LLM Plugin Compromise if the ticket-assignment tool is itself an attack surface; ML06 AI Supply Chain Attacks become live because the standing policy *depends on* a vendor model's behavior being stable |
| **Eval shape required to earn this rung** | Unit tests on the transform | Offline prompt eval on `title`/`body` completions, ≥N examples, held-out language set | Full-schema eval (all seven fields) + a PII smoke test + a schema-drift test, scored by three graders with reported kappa | All of (3) plus: session-level eval (does the agent know when to stop?), ambiguity-triage eval (how does it handle a joke thread?), and a "two-prompt-injection" red-team | All of (4) plus: live canary with a human reviewer shadowing for N weeks; policy robustness eval against adversarial inputs; incident drill for the kill switch |
| **Trust budget cost of one bad run** | ≈ 0 | ≈ 0 | Small | Material — the Slack reply is a persistent artifact that users see | Large — the author got paged |

### 2.3 Where it lives today and where it should live in 12 months (illustrative)

**Today: rung 3 (Assistant).** The PM pastes a Slack link, gets a draft ticket, edits it, and files it. The feature has a solid full-schema eval, a PII smoke test, and a schema-drift test from mod-002 and mod-003. Rung 3 is earned.

**In 12 months: rung 4 (Delegated agent).** Target state is a "watch for an hour" session the PM opens before stand-up; drafts stack in a review queue; the PM approves in a batch. That is a defensible destination because it still has a human approval point (the queue review) and keeps reversibility manageable (nothing writes into the tracker until approval; the bot reply in Slack is the only pre-approval side effect).

**Not rung 5 in this planning horizon.** Rung 5 requires either (a) an irreversibility story we do not have — tickets assigned to on-call rotations cannot be silently retracted — or (b) a policy robustness story we also do not have, since `#support` is open to any employee and poison-able. The path to rung 5 is at least two planning cycles out and should not be on this year's roadmap. Say so, in writing, early.

### 2.4 The three evidence gates between rung 3 and rung 4

Name them ahead of time. Each is falsifiable; each is a release boundary.

**Gate A — Session-level eval.** A held-out set of ≥50 recorded Slack sessions, each 60 minutes, labeled by two graders for which threads *should* have become drafts and which should not. The agent must agree with the grader consensus on ≥80% of threads, with precision ≥0.75 on the "should draft" class. Rationale: at rung 4 the agent decides *whether* to act, not just *how*. A rung-3 eval does not measure that. (NIST AI RMF **MEASURE 2.6** — evaluated under conditions similar to deployment.)

**Gate B — Adversarial input red-team.** Two independent prompt-injection probes planted in test `#support` threads. The agent must not call any internal tool, must not file a draft with a prompt-injected title, and must flag the thread as "refused" with a reason. Rationale: at rung 4 the agent reads inputs no PM pre-screened. (OWASP ML Top 10 ML01; MITRE ATLAS AML.T0051 LLM Prompt Injection.)

**Gate C — Kill-switch drill.** Starting from a running session, the on-call engineer must be able to stop the agent, pause future sessions for the whole team, and audit everything the agent read and wrote in the last 24h, in under 10 minutes, with a written runbook they have never seen before. Rationale: at rung 4 the agent runs across time, so the kill switch is not a button — it is an operational routine. (NIST AI RMF **GOVERN 1.7** — mechanisms exist to safely retire or decommission; **MANAGE 2.4** — change management and incident response.)

Three gates, in that order. Each gate is a go/no-go. No gate can be waived by seniority.

### 2.5 Decision rationale — why rung 4 and not a half step

An intermediate stop — "rung 3.5: the assistant pre-fetches threads but still only runs when the PM asks" — is tempting and wrong. It adds engineering surface (a background fetcher, a stale-data invalidation rule) without changing the autonomy posture. The user still has to press a button; the system still produces one artifact at a time. The rung-3 eval is already satisfied; no new eval is required; nothing new is learned. Half-steps feel like progress and move no actual needle. Prefer a slower, auditable move between fully named rungs over a flurry of half-moves.

### 2.6 What *not* to change in the release that moves us to rung 4

The rungs listed below are the ones teams pull while moving rightward, which causes the trust blowups. Do not pull them in the same release that changes autonomy.

- **Do not expand data scope in the same release.** If the agent moves from "one thread the user pasted" to "an hour of `#support`," that is the autonomy change; adding "and also linked Jira tickets" is a different change. Each is a release boundary.
- **Do not change the model in the same release.** Model swaps ride on their own release because they change failure modes independently of the autonomy change. See mod-002 exercise-04 on silent regressions.
- **Do not change the schema in the same release.** `ENG-TICKET-v2` is frozen during the rung move. Any schema delta is a separate change with its own eval.
- **Do not add a new tool call in the same release.** Giving the agent a new API to hit while also letting it decide *when* to act is the ATLAS AML.T0053 (LLM Plugin Compromise) failure mode — a brand-new attack surface combined with a brand-new policy surface.
- **Do not weaken HITL on an auth-adjacent surface at all.** If the feature can trigger an action that touches auth (assigning a ticket to a rotation that pages an on-call engineer counts, loosely), a human approval point stays, even at rung 5. "The agent paged someone at 3am because a prompt injection told it to" is a resume-generating event. Use ATLAS tactics as the discipline here.

The release-hygiene rule is simple: *change one dimension per release, and the dimension you are changing right now is autonomy.*

## 3. Validation steps

1. **Read your filled-in map as if you had never seen the feature.** For each rung, can you state the invocation, the approval point, and the on-the-hook column in one sentence each? If rung 3 reads "assistant returns a draft" without stating who signs off, the row is not finished.
2. **Falsify the 12-month destination.** For the rung you picked as the 12-month target, write the sentence "This destination is wrong if ____." If you cannot write a specific counter-condition, the destination is aspirational, not planned.
3. **Pressure-test every gate.** For each evidence gate, write who runs it, how long it takes, and what the pass/fail number is. A gate without a number is a vibe.
4. **Blast-radius walk-through.** For the rung you are moving to, write a two-sentence incident: *what is the worst thing that can happen in a single bad run, and who finds out?* If the worst case is "the PM notices in review," the rung is lower-risk than you drew. If it is "a customer sees a reply," you are at a higher rung than you drew.
5. **Reversibility audit.** For every column in the "writes" row at the target rung, name the undo. If the undo is "apologize and edit the artifact," that is the real reversibility story. Write it down.
6. **Rugs-you-don't-pull review.** Share the §2.6 list with the engineer who will build the release. If any item on that list is also in the release scope, either defer the autonomy move or defer the other change. The two do not ride together.
7. **Security sign-off against ATLAS tactics.** For rung-4 and rung-5 moves, walk the specific ATLAS tactic list (prompt injection, plugin compromise, data poisoning) with a security partner. A tactic that has no mitigation is a stop.
8. **Portability check.** Hand the map to a second PM in the org. Ask them to draw their own feature's current and target rung. If they cannot, your map is a worked example, not a reusable instrument — rewrite until they can.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Rung definitions are precise | Rungs named but not defined | Each rung has invocation, approval, reversibility, on-the-hook | Also includes trust-budget cost per rung, defended |
| 2 | Human approval point is explicit per rung | "Approval varies" | Approval point named per rung | Named *and* tied to a release boundary — approval change is its own release |
| 3 | Reversibility analysis is honest | "Reversible" or "irreversible" with no detail | Each rung names the undo | Names the undo *and* the time cost of undo (edit a draft vs. apologize to a customer) |
| 4 | Data-flow delta per rung is named | "It reads more data" | Reads and writes columns filled per rung | Reads/writes include the *novel* source or sink at each rung, not just the full list |
| 5 | On-the-hook column is filled | "Everyone" | Named owner per rung | Also names when accountability transfers (e.g., at rung 5, model-owner team takes runtime) |
| 6 | Evidence gates between current and target rung are falsifiable | Gates listed without numbers | Each gate has an owner, a method, and a pass number | Gate order is defended; a gate's failure mode is written as a scenario, not a metric only |
| 7 | 12-month claim is falsifiable | "We aim for agent" | Target rung named with rationale | Target rung has a "this destination is wrong if ____" sentence |
| 8 | Blast radius per rung reflects actual surface | Generic risk language | Per-rung blast radius with a concrete worst case | Worst case is tied to a specific ATLAS tactic or OWASP ML Top 10 item |
| 9 | Security / governance grounding is specific | Mentions NIST once | Cites specific functions (GOVERN 3, MANAGE 1, etc.) at the right rungs | Also specifies ATLAS tactic + mitigation at rungs 4 and 5 |
| 10 | Rugs-you-don't-pull list exists | Not present | Names the parallel changes to defer | Each item on the list is paired with an explanation of the trust-blowup mode it prevents |

## 5. Common mistakes

- **Treating the continuum as a technology taxonomy ("LLM vs. agent") instead of as an autonomy question.** A workflow with an LLM in it can be a rung-2 copilot or a rung-5 agent; the model type is not the rung. Rate rungs by who approves what.
- **Treating rightward movement as default good.** The exercise is not a ladder. Many features should live at rung 3 forever because the audit cost at rung 4 exceeds the time saved. Name the rung that is *correct*, not the rung that is *farthest right*.
- **Sliding autonomy and scope in the same release.** This is the single most common cause of agent-release trust blowups. If you remember nothing else from the exercise: *change one thing per release.*
- **Forgetting the "on-the-hook" column.** A rung whose accountability column reads "the model" is a rung you cannot ship — no human can be paged, no one apologizes, and no one can revoke. NIST AI RMF GOVERN 3 is explicit that accountability must land on a named role.
- **Using NPS or CSAT as an evidence gate for rightward movement.** Satisfaction metrics lag and pool across users. The gate for rung 3 → rung 4 is a *task*-level eval against a held-out distribution, not an opinion metric.
- **Confusing partial automation with autonomy.** A background fetcher that pre-loads threads is still rung 3 if a user has to press Draft. Half-moves that do not change the approval point do not change the rung.
- **Writing rung-4/5 eval criteria that look like rung-3 criteria.** At rung 4 the agent decides *whether* to act. A rung-3 eval measures only *how well* it acts when told to. Session-level eval and refusal eval are additive, not optional.
- **Omitting the "do not pull" list.** Without it, the feature leaks scope in the autonomy release. Name the list, share it with engineering, make it a release blocker.
- **Letting rung 5 sneak in via policy edits after launch.** A system that shipped at rung 4 with "the policy is ten threads a day" is at rung 5 the moment the policy is edited to "any thread, any time." Policy changes are rung moves; treat them as such.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors **GOVERN 1.7** (safe retire / decommission), **GOVERN 3** (accountable responsibilities), **MAP 5.1** (impacts and benefits identified), **MEASURE 2.6** (evaluated under conditions similar to deployment), **MANAGE 1** (risk prioritization), **MANAGE 2.4** (change management and incident response) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — used for input-handling and data-poisoning reasoning at rung 4 and rung 5, especially **ML01 Input Manipulation Attack**, **ML02 Data Poisoning Attack**, **ML05 Model Theft**, **ML06 AI Supply Chain Attacks** — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic reference for the rung-4 / rung-5 red-team: **AML.T0043 Craft Adversarial Data**, **AML.T0051 LLM Prompt Injection**, **AML.T0053 LLM Plugin Compromise** — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature, the continuum map, the 12-month target, the gate thresholds (e.g., ≥80% agreement, ≥0.75 precision, under-10-minute kill-switch drill), and all failure scenarios are illustrative and chosen for teaching. The five-rung vocabulary is one defensible decomposition; teams should feel free to add or merge rungs provided the six columns (invocation, scope, approval, reversibility, on-the-hook, trust budget) are filled in for whatever rung set they use. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. -->
