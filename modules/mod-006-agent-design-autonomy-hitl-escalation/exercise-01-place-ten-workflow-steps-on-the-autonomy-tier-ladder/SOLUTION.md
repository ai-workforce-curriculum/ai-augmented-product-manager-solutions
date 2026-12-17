# Exercise 01 — Place Ten Workflow Steps on the Autonomy Tier Ladder

## 1. Solution overview

The exercise is a wrist-training drill, not a philosophical one. A PM who can place ten real workflow steps on an autonomy ladder — and defend each placement with the same four columns every time — stops arguing about what "agent" means and starts shipping releases whose scope matches their risk. Teams that cannot do this reliably ship a feature as a "copilot," then quietly expand it into a rung-4 agent with the same eval and the same review surface, and are then surprised by the trust blowup.

The ladder used here reuses the five rungs from mod-005 exercise-01 (**Tool → Copilot → Assistant → Delegated agent → Autonomous agent**). Placement is forced through four columns, applied identically to every step:

1. **Invocation** — who or what triggers the step.
2. **Approval point** — where the human signature is in the loop.
3. **Reversibility** — what "undo" looks like if the step is wrong.
4. **On-the-hook owner** — who is paged / answers for a bad output.

The worked answer places ten illustrative workflow steps drawn from the AI Ticket Drafter line of work used throughout this track (mod-003 / mod-004 / mod-005), plus two steps from an adjacent on-call summarizer so the grid covers more than one surface. Every placement is defended in one sentence; every placement is grounded in NIST AI RMF **GOVERN 3** (accountability), **MAP 5.1** (impact and benefit identification), and **MEASURE 2.6** (evaluation under deployment-like conditions). Steps whose rung is driven by adversarial exposure are additionally tagged against OWASP ML Top 10 and MITRE ATLAS.

The point of the drill is not to produce "the right answer" (several placements admit a one-rung spread); the point is to produce *a defended answer* that future releases can be measured against. A rung drift from release N to release N+1 becomes visible, instead of silent.

## 2. Worked answer and implementation

### 2.1 Rung definitions (recap, one line each)

| Rung | One-line definition | Human signature |
|---|---|---|
| 1. Tool | Deterministic feature a user invokes per action | Not needed |
| 2. Copilot | Model suggests inside the user's flow; user types over it | Implicit (user edits) |
| 3. Assistant | User hands over a chunk; system returns one artifact | Explicit, pre-publish |
| 4. Delegated agent | Agent acts across steps and time; a human approval gate exists before artifacts become real in another system | Gated at the external-effect boundary |
| 5. Autonomous agent | Agent acts against a standing policy; no per-action approval | Policy-level only |

The rung definitions here are deliberately identical to mod-005 exercise-01 so that cross-module rung references stay interpretable. A team is free to merge rungs 1 and 2 if they do not build deterministic tools; they are not free to merge rungs 3 and 4, which is the move that masks autonomy drift.

### 2.2 The ten workflow steps (illustrative)

The ten steps are drawn from two adjacent surfaces so the placement grid stresses the four columns, not a single feature's happy path.

**Surface A — AI Ticket Drafter line of work** (mod-003, mod-004, mod-005):

- **S1.** Normalize a pasted ticket title to the imperative mood ("Users can't login" → "Allow users to log in").
- **S2.** Ghost-text completion in the ticket description box as the PM types.
- **S3.** "Draft from a Slack link" — paste one thread URL, receive a full `ENG-TICKET-v2` draft in the tracker (status: draft).
- **S4.** "Watch #support for an hour" — the agent reads threads during the session and stacks drafts into a review queue for the PM.
- **S5.** Standing rule: any `#support` thread with ≥3 users and an unresolved question past 24h becomes a filed, assigned ticket — no per-item review.
- **S6.** Agent calls the user-profile API to enrich each draft with the author's team and last ticket (read-only internal API).
- **S7.** Agent replies in the originating Slack thread with "tracked as TKT-xxx" after a draft is filed.

**Surface B — On-call Summarizer**:

- **S8.** The oncall engineer presses "Summarize this incident" and receives a 3-sentence summary of the incident doc — pure summarization of a single user-supplied document.
- **S9.** Auto-refresh the incident-page summary every 5 minutes against the live doc, on an incident flagged SEV-2 or higher — no engineer action required to re-run.
- **S10.** Incident triage agent reads the summary, consults a runbook catalog, and pages a secondary rotation if the symptom matches a known runbook.

Each step is placed in the next section with its four-column defense in one row.

### 2.3 Placement grid

| # | Step | Rung | Invocation | Approval point | Reversibility | On-the-hook |
|---|---|---|---|---|---|---|
| S1 | Title normalization | **1. Tool** | PM clicks the "Normalize" button | None — deterministic | Trivial — edit the field | PM owns outcome |
| S2 | Ghost-text completion in description | **2. Copilot** | PM keystrokes / cursor focus | Implicit — PM types over or ignores | Trivial — ignore suggestion | PM owns outcome; PM team owns suggestion quality |
| S3 | Draft-from-Slack-link in tracker | **3. Assistant** | PM pastes link, hits Draft | Explicit — PM reviews full artifact before filing | Trivial — edit or discard the draft (nothing left the tracker) | PM + model-owner team own artifact quality |
| S4 | Watch #support for an hour → review queue | **4. Delegated agent** | PM opens a session with scope + duration | Gated — PM batch-approves drafts in the review queue | Partial — drafts are gated, but the Slack "tracked as" reply (if emitted on approval) persists | PM + eng own agent; incident path exists |
| S5 | Standing rule → filed, assigned ticket | **5. Autonomous agent** | World event (3+ users / 24h / unresolved) | Policy-level only; monthly audit + kill switch | Weak — ticket is assigned and author pinged; retraction is a conversation, not an API | Platform/owner team on runtime; PM owns the policy |
| S6 | Agent calls user-profile API (read-only) | **4. Delegated agent** (bound to S4) | Triggered by the parent session, not standalone | None additional — the tool is within the gated session; the artifact is still queued | Read is non-side-effecting; the risk is in what the enriched artifact says | Same owner as S4; adds a tool call that must be rate-limited and logged |
| S7 | Slack reply "tracked as TKT-xxx" | **4. Delegated agent — side-effect boundary** | Triggered on approval of a draft in the queue | The approval of the draft is the approval of the reply (bundled); the reply is the external effect | Weak — the reply is public in a Slack channel; a deletion is itself a visible action | Same owner as S4 |
| S8 | "Summarize this incident" (one shot) | **3. Assistant** | On-call engineer clicks Summarize | Explicit — engineer reads before relying | Trivial — ignore; the doc is unchanged | On-call team owns outcome; model-owner team owns summary quality |
| S9 | Auto-refresh summary every 5 min on SEV-2+ | **4. Delegated agent** | Standing per-incident policy (while flag is set) | Approval is at the SEV flag decision; not per refresh | Partial — a stale or wrong summary is read by rotating staff; replacing it is cheap but readers may have already acted | Incident commander owns policy; platform owns runtime |
| S10 | Triage agent pages a secondary rotation | **5. Autonomous agent** (auth-adjacent) | Policy match on symptom → runbook | **HITL stays** for the page action even at rung 5 (see §2.5) | Weak — a paged engineer is woken up; the page is a real event with social cost | Platform owns policy; on-call lead owns the escalation list |

### 2.4 Per-step defense (one sentence each)

- **S1 — Tool.** The transform is deterministic, the input is one field, and the user signs by invoking it; adding a model would not change the rung, it would change the failure modes without changing the approval point.
- **S2 — Copilot.** The step is in-flow and suggest-only; the user's keystrokes are the approval. If you removed the keystroke gate (e.g., auto-accept after idle), the step becomes rung 3 at best.
- **S3 — Assistant.** One user request, one artifact, one explicit review before anything leaves the tracker; this is the canonical rung-3 shape.
- **S4 — Delegated agent.** The agent acts across time ("for an hour") and reads inputs no PM pre-screened; the queue is the human approval point and is what keeps the step at rung 4 rather than rung 5.
- **S5 — Autonomous agent.** The trigger is the world (thread age + reply count), not a user; the policy *is* the approval; the standing authority is what makes this rung 5 and what makes rung-5 eval requirements apply.
- **S6 — Rung 4 (bound).** A read-only internal API call does not raise the rung by itself, but the tool call is a new attack surface (MITRE ATLAS **AML.T0053** — LLM Plugin Compromise) and must be rate-limited and logged under the parent session's trace.
- **S7 — Rung 4, side-effect boundary.** The Slack reply is the first external effect in surface A; bundling its approval with the draft approval is legitimate at rung 4; emitting the reply before approval (e.g., as a "working on this" message) would push the step toward rung 5 because the external effect would precede the human signature.
- **S8 — Assistant.** A single-user-supplied-document summary is exactly the "assistant" shape; no auto-refresh, no session.
- **S9 — Rung 4.** The auto-refresh runs without per-run approval, but the approval is at the SEV flag — a human decision to enable it. If the flag were set automatically by another system, this step would be rung 5.
- **S10 — Rung 5 with mandatory HITL on page.** Paging a rotation is auth-adjacent (a person gets woken up); even if the triage decision is at rung 5, the page emission keeps an HITL gate at the on-call lead or an incident commander, because "the agent paged someone at 3am because a prompt injection told it to" is a resume-generating event (NIST AI RMF **GOVERN 3** — accountable responsibilities).

### 2.5 Rationale notes on contested placements

Three placements deserve a longer defense because reasonable people will push on them.

- **S4 vs. S5 — "watch #support for an hour."** The temptation is to call this rung 5 because the agent decides *whether* each thread deserves a draft. The queue is what keeps it at rung 4: no draft becomes real in the tracker until a human approves it. If the queue is a UI fiction (drafts are auto-filed and the queue is "a view of already-filed drafts you can delete after the fact"), the step is actually rung 5 and the queue is a cover story. Pressure-test by asking: *at the moment the draft leaves our systems, has a human signed?* That is the rung-4/rung-5 cut.

- **S7 — the Slack reply.** This looks small and is not. The reply is the first time the agent speaks in a channel other than the PM's review surface. Before S7 exists, the agent is invisible to the rest of the company; after S7, every thread author sees it. Keeping S7 bundled with the draft approval is the right release boundary at rung 4; promoting it to a standalone "working on this" preamble is a rung move that requires its own eval (grounding, tone, refusal under prompt injection — see MITRE ATLAS **AML.T0051**).

- **S10 — pages even at rung 5.** This is the one placement where the exercise should force a hard stop. The agent can decide at rung 5 whether a symptom matches a runbook, but the actual page must be signed by a named human role. A rung-5 policy that pages on its own is an auth-adjacent surface with a resume-generating worst case; NIST AI RMF **GOVERN 3** requires a named, accountable owner, and no one can be accountable in the moment for a page emitted by policy. The design move is to keep the triage at rung 5 and keep the *emission* at rung 4 (or lower), which also localizes the kill switch to a single hop.

### 2.6 Rungs the ladder does *not* answer

The ladder sorts a step by autonomy; it does not sort it by:

- **Model risk.** A rung-2 copilot that uses a model with known jailbreak paths may need more red-teaming than a rung-4 agent running a narrowly fine-tuned model. Model risk is additive, not a rung.
- **Data sensitivity.** A rung-3 assistant that reads customer PII can cost more on a single bad run than a rung-5 agent that reads nothing sensitive. The ladder is not a sensitivity chart.
- **Trust budget position.** A rung-4 agent on a well-trusted feature can be a smaller release than a rung-3 assistant on a feature in trust debt. The ladder is not a prioritization.

Stating what the ladder does *not* answer is what prevents teams from using "we moved rightward" as a proxy for "we got better."

## 3. Validation steps

1. **Read the placement grid without the one-sentence defenses.** For each row, can you re-derive the rung from the four columns alone? If any row only makes sense with its defense, the columns are not yet carrying enough weight — rewrite the row.
2. **Column-by-column scan.** Walk down the "Approval point" column alone. It should be a strictly monotonic progression (none → implicit → explicit → gated → policy). If a row breaks the progression, either the rung is wrong or the approval point is wrong. Same for reversibility (trivial → trivial → trivial → partial → weak).
3. **Pressure-test the contested placements.** For each of S4, S7, S10, write the one-sentence rule that would shift the rung by one, as in §2.5. If you cannot write the rule, you do not yet know why the current rung is correct.
4. **Force a worst-case line.** For each rung-4 and rung-5 step, write one sentence describing the worst thing a single bad run can do. If the worst case is "the PM notices in review," the step is probably rung 3. If the worst case is "a customer sees an action," the step is probably rung 5.
5. **Owner-row completeness.** Every row must name a *role*, not an abstraction. "The team" and "model owner" are not accountable roles; "the on-call lead" and "the PM for drafter" are. NIST AI RMF **GOVERN 3** is what this test operationalizes.
6. **Security tag presence for rung 4 and rung 5.** For every rung-4 and rung-5 row, write the OWASP ML Top 10 item or ATLAS tactic that most changes its design. Rows that cannot name one should be revisited — either the row is lower-risk than you think, or you have not finished the design.
7. **Second-PM portability.** Hand the grid (without the defenses) to a PM on an adjacent team. Ask them to place one of their steps on the ladder using your four columns. If they cannot, your columns are not yet operational.
8. **Rung-drift check against last release.** For any step that already exists, compare its rung in this grid to its rung in the last release notes. If the rung moved without a release boundary, that is drift; file it. If the rung moved *with* a release boundary, your grid is working.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Ten distinct steps are listed | Fewer than ten, or several near-duplicates | Ten steps, ≥2 surfaces represented | Ten steps across ≥2 surfaces that stress all four columns |
| 2 | Four columns filled per row | Columns partially filled | Every row fills all four columns | Columns use consistent language across rows (same answer shape for "invocation" everywhere) |
| 3 | Rungs assigned with a one-sentence defense | Rungs assigned but defenses missing or generic | Each rung has a specific one-sentence defense tied to the columns | Defenses also name the rule that would shift the rung by one |
| 4 | Approval-point progression is monotonic | Non-monotonic approvals across the grid | Approvals progress none → implicit → explicit → gated → policy | Also names where the external-effect boundary falls (e.g., S7 above) |
| 5 | Reversibility degrades with the rung | Reversibility claims are generic | Per-row reversibility named, degrading with rung | Reversibility names the *time cost* of undo (edit field vs. apologize to a user) |
| 6 | On-the-hook column names a role, not an abstraction | "Everyone" or "the team" | Named role per row | Also names when accountability transfers (e.g., platform team at rung 5) |
| 7 | Rung-4 / rung-5 rows have security tags | No OWASP / ATLAS references | Every rung-4 / rung-5 row names one item | Items are specific (AML.T0051, AML.T0053, ML02) and the mitigation is written |
| 8 | Contested placements are defended | No contested placements called out | ≥2 contested placements called out with their one-sentence shift rule | ≥3 contested placements, each tied to a release-boundary rule |
| 9 | "What the ladder does not answer" is present | Not present | Called out with ≥2 examples | Called out with ≥3 examples and tied to failure modes seen in mod-002 |
| 10 | Governance grounding is specific | Mentions NIST once | Cites specific functions / subcategories at the right rows (e.g., GOVERN 3 on S10) | Governance refs recur across the grid where they apply, not only in the preamble |

## 5. Common mistakes

- **Using five rungs as a scoring scale instead of as autonomy categories.** Rung 4 is not "better than rung 3"; it is different work with different evals. Teams that use rightward motion as a goal end up with rung-4 features that have rung-3 evals.
- **Collapsing rungs 3 and 4.** This is the single most common error. "Assistant that also kind of drafts in the background" is almost always a rung-4 feature with a rung-3 approval model. If you cannot name the queue, you are at rung 4 without its gate.
- **Writing the invocation column as "the user."** At rung 4 and rung 5 the invocation is a session or a policy, not an action. "The user" is the rung-3 answer; it does not survive the ladder.
- **Leaving the owner column abstract.** NIST AI RMF **GOVERN 3** explicitly requires accountability to land on a named role. "Model team" is a placeholder; "on-call lead" is a role.
- **Forgetting that read-only tool calls still change the attack surface.** A rung-4 agent that reads an internal API is a new target for ATLAS **AML.T0053** (LLM Plugin Compromise) regardless of whether the call writes; rate limits and audit logs are the design answer.
- **Promoting the agent's own Slack / channel reply to a standalone action.** If the agent posts "working on this" before a human has signed, the step has silently become rung 5 for the purpose of external effect even if the artifact is still gated.
- **Rating an auth-adjacent step as pure rung 5.** Pages, assignments, and anything that wakes a human up should keep an HITL gate at the emission boundary. The decision can live at rung 5; the emission should not.
- **Writing a worst-case line in corporate voice ("a negative user experience").** The worst-case line is a specific sentence about who finds out and how. Generic risk language is not a defense.
- **Treating the ladder as answering data sensitivity, model risk, or priority.** It does not. §2.6 is not optional.
- **Scoring the grid before the four columns are consistent.** A rubric score on an inconsistent grid is noise. Pass the column-by-column scan first.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **GOVERN 3** (accountable responsibilities for an AI system are assigned to named roles), **MAP 5.1** (likelihood and impact of each identified risk based on expected use), and **MEASURE 2.6** (performance is evaluated under conditions similar to deployment) anchor the four columns and the rung-4 / rung-5 eval argument — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — used for the rung-4 / rung-5 input-surface reasoning, especially **ML01 Input Manipulation Attack** and **ML02 Data Poisoning Attack** — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** and **AML.T0053 LLM Plugin Compromise** are the tactics cited against the rung-4 tool-call and side-effect rows (S6, S7, S10) — https://atlas.mitre.org/

<!-- All ten workflow steps, the AI Ticket Drafter / On-call Summarizer surfaces, the queue / policy examples, the "pages even at rung 5" rule, and all numeric thresholds mentioned (session durations, SEV levels, reply counts) are illustrative and chosen for teaching. The five-rung vocabulary and the four-column defense format are a deliberate reuse of mod-005 exercise-01 so that cross-module references stay interpretable. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; teams substituting their own ten steps should defend placements against the same four columns and the same three governance anchors. -->
