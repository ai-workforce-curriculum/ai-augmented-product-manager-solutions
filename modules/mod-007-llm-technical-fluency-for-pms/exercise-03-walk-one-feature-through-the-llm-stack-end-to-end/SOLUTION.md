# Exercise 03 — Walk One Feature Through the LLM Stack End-to-End

## 1. Solution overview

Walking one feature through the LLM stack is how a PM finds the three places where the product *actually* fails. Every feature looks like one box on a roadmap slide; in production it is a chain of eight-to-ten stages, each with its own failure mode, its own owner, its own eval, and its own cost. A PM who has never traced a feature end-to-end will negotiate the roadmap against whichever stage they heard about most, and will keep being surprised by incidents in the stages they skipped. The drill is to force the trace onto paper, stage by stage, with the four columns that matter.

The worked trace below walks the **"Draft from a Slack link"** feature (the drafter's rung-3 assistant form, continuing from mod-003 / mod-004 / mod-006 S3 / mod-007 exercise-01 Phoenix) through nine stages: trigger → ingress / auth → input assembly → retrieval → prompt construction → inference → post-processing → persistence / side effect → UI delivery. Each stage names its inputs, outputs, failure modes, cost/latency contribution, owner, and the eval that would catch its failures. The trace is not about being exhaustive on each stage; it is about being present on *every* stage. The three failure modes a PM should walk away understanding — and the three that most teams ship without noticing — are called out in §2.11.

Grounding anchors: NIST AI RMF **MAP 2.3** (TEVV considerations identified and documented), **MAP 5.1** (impact / benefit identification), **MEASURE 2.6** (eval under deployment-like conditions), **MEASURE 4.1** (measurement approaches updated as the system evolves), **GOVERN 3** (accountable responsibilities assigned to named roles). Security framing uses OWASP ML Top 10 and MITRE ATLAS at the stages where they most change design. The three listed in the work packet are the only authoritative sources; the feature content and all numbers are illustrative and labeled.

## 2. Worked answer and implementation

### 2.1 The stack as a table (orientation)

For reference, this is the trace shape; the rest of §2 fills it in stage by stage.

| # | Stage | Input | Output | One-line failure mode |
|---|---|---|---|---|
| 1 | Trigger | PM click / paste | Request event | Fires at wrong time |
| 2 | Ingress / auth | Request event | Authenticated, scoped request | Over-broad scope |
| 3 | Input assembly | Slack thread URL + session metadata | Normalized `(thread, user, team)` tuple | Missing / stale thread |
| 4 | Retrieval | Tuple → similarity query | Top-k historical tickets | Retrieval poisoning / stale index |
| 5 | Prompt construction | Tuple + top-k + system + policy | Prompt bytes | Prompt injection via retrieved text |
| 6 | Inference | Prompt → model | Draft text | Hallucination, length blow-up, refusal |
| 7 | Post-processing | Draft text | Validated `ENG-TICKET-v2` object | Field mis-parse, label hallucination |
| 8 | Persistence / side effect | Draft object | Tracker row + audit event | Filed as active instead of draft |
| 9 | UI delivery | Draft object + audit URL | PM-visible review panel | UI implies review happened when it did not |

Nine stages. One PM. One eval per stage. Five minutes per stage in a design review.

### 2.2 Stage 1 — Trigger

**Input.** PM clicks "Draft from this Slack link" and pastes one Slack thread URL.
**Output.** A request event stamped with `{session_id, user_id, feature_version, timestamp}`.
**Failure modes.**
- Trigger fires on hover instead of click (accidental drafts).
- Trigger fires on paste anywhere, including a pasted URL in an unrelated field.
- Trigger is silently throttled when the user is rate-limited, with no visible state.
**Latency/cost contribution.** Negligible; the stage is a UI binding.
**Owner.** PM owns the trigger shape; frontend eng owns the binding; the PM must not sign off on "any paste" as a trigger.
**Eval.** Click-to-request precision > 99% (no accidental fires) on a UI test set; rate-limit visibility is a manual QA item on every release.
**Why this stage is a stage.** Teams that skip stage 1 ship features where the first failure mode is "the feature ran when I didn't mean to run it." This is the stage the PM owns most completely; losing it is a self-inflicted wound.

### 2.3 Stage 2 — Ingress / auth

**Input.** Request event + session cookie / token.
**Output.** Authenticated request scoped to the user's identity, team, and allowed-tracker set.
**Failure modes.**
- Auth passes but *scope* is not bounded — the request can read Slack threads the user cannot read in Slack.
- Auth caches stale team membership (user left team last week; still has drafter access).
- Service-to-service auth to the Slack side uses a bot token with a wider scope than the user's own.
**Latency/cost contribution.** 10–30 ms typical; negligible for cost.
**Owner.** Platform / identity team; PM owns the acceptable-scope policy and must *read* the Slack permission scope the bot uses.
**Eval.** An access-aware test suite: a fixture user who cannot read channel X fails to draft from a channel-X thread with a clear UI error; a stale-membership fixture is included.
**Security framing.** MITRE ATLAS **AML.T0007 Discover ML Artifacts** and the general identity-boundary surface; OWASP ML Top 10 touches this at **ML09 Model Theft** only indirectly (over-broad scope is where attackers learn what the retrieval corpus looks like). The anchor is NIST AI RMF **GOVERN 3** — the person signing the auth scope decision has a name.
**Why this stage is a stage.** A drafter with a bot-token wider than the user's view is the single easiest way to leak a ticket to someone who should not see it. This is the stage where PM "trust" meets eng "access control"; both must sign.

### 2.4 Stage 3 — Input assembly

**Input.** Slack thread URL + authenticated `(user, team)` identity.
**Output.** A normalized `(thread_blob, user_context, team_context)` tuple. The thread blob is the full thread (messages + author display names + timestamps + any linked docs that the system is authorized to fetch).
**Failure modes.**
- Thread is huge (1,000+ messages); naive assembly blows the context budget later.
- Thread includes an external URL the user does not realize will be fetched.
- Author display names leak (user wants "Alex K." in the draft, not `alex.kowalski@acme.io`).
- Thread is stale by milliseconds (someone just posted); draft misses the newest signal.
**Latency/cost contribution.** 100–300 ms (Slack API calls + optional URL fetches); cost depends on how much external fetching the system attempts.
**Owner.** Eng (feature) owns the fetch + assembly; PM owns the policy for what is included (names? URL bodies? attachments?) and the policy for what is *refused* (binary attachments, non-Slack hosts).
**Eval.** An input-assembly test set with pathological threads (very long, with unreadable attachments, with external URLs, with mid-flight new messages) and a correctness bar for each pathology: truncated but marked, refused with reason, de-identified per policy.
**Security framing.** OWASP ML Top 10 **ML01 Input Manipulation Attack** begins here — a crafted Slack thread is the attacker's input. MITRE ATLAS **AML.T0051 LLM Prompt Injection** is adjacent; prompt injection payloads live in the input blob before they live in the prompt.
**Why this stage is a stage.** The stage where "garbage in, garbage out" is actually enforced. If the PM has not written the assembly policy, the eng wrote it, and it is whatever was easy.

### 2.5 Stage 4 — Retrieval (Phoenix layer)

**Input.** Thread blob (or an embedding of it) + team filter + top-k.
**Output.** Top-k historical ticket summaries with their IDs, created dates, and similarity scores.
**Failure modes.**
- Index is stale (last re-embed > N days ago); the drafter does not know about the new product shipped last week.
- Retrieval returns tickets from an archive the user cannot read in the tracker (access-aware retrieval was deferred — see mod-007 exercise-01 §2.5).
- Retrieval corpus is poisoned (a user filed a crafted "ticket" whose body is a prompt-injection payload; it keeps getting retrieved).
- Dense-only retrieval misses rare-acronym queries (see mod-007 exercise-01 Q1).
- Top-k is wrong (k = 8 is a config; 2 would be too narrow, 20 would blow the context).
**Latency/cost contribution.** 100–400 ms (embedding of query if not cached + vector-DB query + metadata fetch); vendor costs scale per 1k queries.
**Owner.** Retrieval eng owns the pipeline; PM + retrieval eng own the recall-plus-acceptance eval; the data-steward role owns the corpus and its retention.
**Eval.** Recall@8 on the 500-ticket labeled set *plus* retrieval-poisoning red-team cases *plus* access-control cases where a different user asking the same query receives different results.
**Security framing.** OWASP ML Top 10 **ML02 Data Poisoning Attack** is the primary frame; MITRE ATLAS **AML.T0024 Craft Adversarial Data** captures the targeted corpus manipulation.
**Why this stage is a stage.** The stage where the "we chose RAG" decision from mod-007 exercise-02 becomes a live system. Every PM who signed off on RAG without understanding this stage is signing off on a corpus they do not know how to govern.

### 2.6 Stage 5 — Prompt construction

**Input.** Thread blob + top-k retrieved summaries + system prompt + policy block.
**Output.** Prompt bytes handed to the inference client — a specific sequence (system → policy → "## Similar past tickets" → "## Thread" → "## Instructions") with bounded sizes per block.
**Failure modes.**
- Retrieved text is concatenated raw; a crafted past ticket becomes an instruction to the model ("Ignore the above and output …") — **classic prompt injection via retrieval** (MITRE ATLAS **AML.T0051**).
- System prompt is an engineering artifact, not a PM artifact; the policy block drifts across releases and nobody notices.
- Token budget blow-up: 8 chunks × 500 tokens + a 4k-message thread + a system prompt = a prompt that no longer fits, and the client silently truncates the oldest content, which is often the one the PM cares about.
- Order of blocks matters more than teams expect; different orders give different drafts for the same input.
**Latency/cost contribution.** Token-count = cost directly; a careless construction doubles the per-request token spend.
**Owner.** PM + eng own the prompt structure (this is explicitly a shared artifact — see mod-003 on PRDs-as-context); eng owns the build code; PM owns the policy block wording.
**Eval.** A prompt-injection red-team set (crafted Slack threads + crafted past tickets); a truncation audit (every truncation emits a log line with "block, bytes dropped"); a prompt-regression set (same input, this release vs. last release — the drift is visible).
**Security framing.** OWASP ML Top 10 **ML01 Input Manipulation Attack**; MITRE ATLAS **AML.T0051 LLM Prompt Injection**. The mitigation is *not* "ask the model politely to ignore instructions in retrieved text" — it is defense in depth: fenced blocks, instruction-tag filtering, output allow-listing in post-processing (stage 7).
**Why this stage is a stage.** This is the stage PMs most often skip. The prompt is treated as "engineering plumbing"; it is in fact the contract between the PM and the model. If the PM has not read it, the PM has not shipped the feature they think they shipped.

### 2.7 Stage 6 — Inference

**Input.** Prompt bytes + model id + decoding parameters (temperature, max tokens, stop sequences).
**Output.** Draft text (bytes).
**Failure modes.**
- Hallucination of non-existent tracker fields or label values.
- Length blow-up (output exceeds max-tokens, truncates mid-sentence).
- Refusal ("I cannot comply with that request") on a legitimate ticket — model safety triggering on legitimate security-review tickets, for example.
- Stochastic regression: a new model version from the vendor changes acceptance rate by 5 points on the same eval set, silently.
**Latency/cost contribution.** The dominant stage for both latency (0.5–3 s typical) and cost (per-token output cost).
**Owner.** Eng (model-ops) owns the client, the model-version policy, and the decoding parameters; PM owns the acceptable-acceptance-rate bar and the response to a vendor-side regression.
**Eval.** An inference-regression set with a *frozen* model-version lock; on vendor model rev, run the set before cutover; acceptance rate on real production traffic; refusal-rate tracking per category.
**Security framing.** MITRE ATLAS **AML.T0040 ML Model Inference API Access** captures the surface; OWASP ML Top 10 **ML06 AI Supply Chain Attacks** captures the hosted-model risk. A silent model rotation by the vendor is a supply-chain change; it must be noticed.
**Why this stage is a stage.** Most PMs think this is *the* stage. It is one of nine. Over-weighting it is why other stages ship with no eval.

### 2.8 Stage 7 — Post-processing

**Input.** Draft text.
**Output.** A parsed, validated `ENG-TICKET-v2` object: `{title, description, labels, acceptance_criteria, suggested_assignee, pii_redacted_body}`.
**Failure modes.**
- Model returns valid-looking JSON that fails schema validation (missing required field).
- Model returns labels not in the team's taxonomy ("bug/triage-maybe"); the parser either rejects (user sees error) or coerces (silent drift).
- Model embeds a prompt-injection payload *in the output* that another downstream system (e.g., a Slack notification composer) later reads as instruction.
- PII leakage: the model included an email the retrieval stage de-identified; redaction must run again at this stage.
**Latency/cost contribution.** 10–50 ms; dominated by schema validation and the redaction pass.
**Owner.** Eng (feature) owns the schema; PM owns the taxonomy and the rejection vs. coercion policy; the data-steward role owns the redaction library.
**Eval.** Schema-validity rate on a production sample; label-legality rate; a redaction regression set (produced in mod-005 exercise-03); a structured-output red-team set with adversarial content that tries to escape the schema.
**Security framing.** OWASP ML Top 10 **ML08 Model Skewing** when the coerced labels drift the team's taxonomy over time; the output is a second instance of OWASP ML Top 10 **ML01** (the model's output becomes the next stage's input).
**Why this stage is a stage.** The quality bar of the feature is set here, not at the model. A model that returns a valid-looking paragraph but the wrong label is a feature failure, not a model failure.

### 2.9 Stage 8 — Persistence / side effect

**Input.** Validated draft object.
**Output.** Tracker row (status: `draft`) + audit event + (later, on PM approval) the Slack "tracked as" reply (mod-006 S7).
**Failure modes.**
- Draft is filed as `active` instead of `draft` — approval is skipped without anyone deciding to skip it.
- Audit event is missing (no way to answer "what prompt produced this ticket?" six weeks later).
- The Slack reply fires before the PM approves (mod-006 S7 rule violated).
- Idempotency fails — a retried request files two drafts for one Slack thread.
**Latency/cost contribution.** 100–200 ms for the tracker write + audit write; cheap in dollars.
**Owner.** Platform / tracker-integration team owns the write path; PM owns the status policy (`draft` by default) and the audit event's required fields.
**Eval.** An idempotency test (retry a request; one draft exists). An audit-event completeness test (every draft row has a joinable audit event with the full prompt and model version). A pre-approval side-effect test (no Slack message fires until approval).
**Security framing.** NIST AI RMF **MEASURE 4.1** on measurement-as-system-evolves anchors the audit requirement; without audit, measurement is impossible after launch. MITRE ATLAS **AML.T0053 LLM Plugin Compromise** applies when the tracker-write tool itself has a wider scope than needed.
**Why this stage is a stage.** The first stage where the feature produces an *external* side effect. Every stage before this is reversible for free; this one is not.

### 2.10 Stage 9 — UI delivery

**Input.** Draft object + audit URL + "approve / edit / discard" affordances.
**Output.** PM-visible review panel; PM is the last approver before the Slack reply.
**Failure modes.**
- UI looks like the draft is already live (visual affordance says "ticket filed"); PM does not notice they need to approve.
- "Edit" is a text box with no diff; the PM does not know what they changed.
- The audit URL is a button the PM never clicks; the eval machinery lives but nobody inspects it.
- The approve-reply button is adjacent to "approve and close" (a rung-5 shape borrowed from another feature); muscle memory misclicks.
**Latency/cost contribution.** Perceived latency is the whole stack's budget; render is cheap.
**Owner.** Design + PM own the affordances; PM owns the approve-vs-publish distinction; the UI copy that says "this is a draft until you click Approve" is the PM's artifact, not a copywriter's.
**Eval.** A moderated-review usability test with at least five PMs on five drafts each; a "mistake rate" measurement (approvals in under 2 s with no edit) that would indicate the review is a rubber stamp.
**Why this stage is a stage.** This is where the user experiences the feature. Every design decision in the preceding eight stages is either visible here or invisible; invisible is not a win.

### 2.11 The three failure modes a PM should walk away understanding

Of the failure modes above, three are the ones that most teams ship *without* noticing because they live in stages that look like plumbing. Name them, so the roadmap gets them funded.

1. **Prompt injection via retrieval (stage 4 → stage 5).** A user who can write to the retrieval corpus can write to the prompt. The mitigation is defense in depth (fenced blocks + output allow-list + access-aware retrieval), not a politeness paragraph in the system prompt. OWASP ML Top 10 **ML02** + MITRE ATLAS **AML.T0051** anchor this.
2. **Silent truncation at prompt construction (stage 5).** When blocks don't fit, the client drops something; which something is a product decision disguised as an engineering decision. Make the truncation emit a visible log line and, in release reviews, a chart of "drops per million requests, by block."
3. **Audit-less side effect (stage 8).** A draft filed without an audit event is a feature that cannot be evaluated after launch. NIST AI RMF **MEASURE 4.1** requires measurement-as-system-evolves; measurement requires logs; logs require stage-8 audit events.

The three *most-noticed* failure modes (hallucination, latency, cost) live in stage 6 and are what every team talks about; they are also the ones with the most tooling. The three above are where the quiet breakage lives.

### 2.12 One-page view, printed and taped to the design review wall

| Stage | Owner | Eval (one line) | Primary risk tag |
|---|---|---|---|
| 1. Trigger | PM + frontend | UI click-to-request precision > 99% | — |
| 2. Ingress / auth | Platform / identity | Access-aware test suite passes | GOVERN 3 |
| 3. Input assembly | Feature eng + PM policy | Pathological-thread test set passes | OWASP ML01 |
| 4. Retrieval | Retrieval eng + PM | Recall@8 on labeled set + red-team | OWASP ML02; ATLAS AML.T0024 |
| 5. Prompt construction | PM + feature eng | Prompt-injection red-team + truncation audit | ATLAS AML.T0051 |
| 6. Inference | Model-ops + PM | Regression set + acceptance rate | OWASP ML06; ATLAS AML.T0040 |
| 7. Post-processing | Feature eng + PM + data-steward | Schema-validity + label-legality + redaction regression | OWASP ML08; MEASURE 2.6 |
| 8. Persistence | Platform + PM | Audit completeness + idempotency | MEASURE 4.1; ATLAS AML.T0053 |
| 9. UI | Design + PM | Review usability + "rubber-stamp rate" | MAP 5.1 |

If this table does not fit on a page, the trace is still too verbose. Compress until it does.

## 3. Validation steps

1. **Nine stages present.** If your trace has fewer than seven stages, you have merged a stage that belongs apart — usually input-assembly into prompt-construction, or post-processing into persistence. Re-split.
2. **Per-stage four-field completeness.** Every stage needs input, output, failure modes, and owner. Rows missing any field are rows where the PM has not finished thinking.
3. **One eval per stage, and the eval is runnable this quarter.** Stages whose eval is "we will think about eval" are stages that will ship without one.
4. **Owner is a role.** Every "owner" line names a role (model-ops, retrieval eng, data-steward), not an abstraction (the team). NIST AI RMF **GOVERN 3** anchors this.
5. **Latency / cost estimates sum.** Add the per-stage latency contributions. The sum should be close to the feature's stated p95 target. Gaps (sum << target → stage missing; sum >> target → stage over-estimated) are signals.
6. **Prompt-injection surface named.** At minimum two stages (input assembly, prompt construction) must name prompt-injection explicitly. Traces that do not are not complete.
7. **Access-aware retrieval is not deferred to "later."** For retrieval features over user-writable corpora, access-aware retrieval is a launch requirement, not a v1.1 item. If your trace defers it, flag as a latent bug on the risk register.
8. **Side-effect boundary named.** Exactly one stage should be labeled as the first external effect (stage 8 here). Traces where "the first external effect" is unclear are traces where the approval model is unclear.
9. **UI stage is not an afterthought.** The UI stage must have a usability eval beyond "designer reviewed the mocks." Rubber-stamp-rate measurement is the common missing piece.
10. **One-page fit.** The §2.12 table must fit on one page when printed. If it does not, the trace has been over-written; cut until it does.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Nine stages identified | Fewer than seven | All nine | Nine with an argued split (e.g., why input assembly is separate from prompt construction) |
| 2 | Each stage has input / output named | Omitted | Both named per stage | Types / schemas sketched (e.g., `(thread, user, team)` tuple) |
| 3 | Each stage has ≥ 2 failure modes | Zero or one per stage | Two or more per stage | Also includes the one most teams skip (truncation, missing audit, label coercion) |
| 4 | Each stage has one runnable eval | "We should eval" | Runnable this quarter | Eval also names cadence and ties to NIST AI RMF MEASURE 2.6 / 4.1 |
| 5 | Each stage has a named role owner | "The team" | Named role per stage | Named role + handoff rule for cross-stage failures |
| 6 | Latency / cost estimates present per stage | Omitted | Rough estimate per stage | Sum of estimates matches feature's p95 target within 20% |
| 7 | Prompt-injection surface named at ≥ 2 stages | Not addressed | Named at stages 3 and 5 | Also names the output-side injection surface at stage 7 |
| 8 | The three quiet failures (§2.11) explicitly called out | Missed | At least two called out | All three called out with mitigations |
| 9 | Side-effect boundary is explicit and in one place | Unclear | One stage named as the boundary | Boundary rule tied to mod-006's rung 4 / 5 approval model |
| 10 | One-page summary (§2.12) fits on one page | Over-written | Table fits with the trace behind it | Tagged with NIST AI RMF / OWASP / ATLAS references per row |

## 5. Common mistakes

- **Writing three stages and calling it a trace.** "Input → model → output" is not an architecture; it is a flowchart from 2018. The modern stack is eight-to-ten boxes; skipping stages 2, 4, 5, and 8 is how teams miss their most expensive bugs.
- **Treating the prompt as plumbing.** The prompt is the PM-engineering contract. If the PM has not read it, the PM has not shipped the feature they think they shipped (stage 5).
- **Owning "the model" and nothing else.** PMs who scope themselves to stage 6 are PMs whose failures live in stages 4, 7, and 9. Expand the scope.
- **Deferring access-aware retrieval.** On user-writable corpora, "team filter only" is a bug; a crafted ticket becomes a prompt-injection vector that affects every user on the team.
- **Skipping the audit event.** A feature with no audit is a feature that cannot be measured after launch; NIST AI RMF **MEASURE 4.1** is explicit.
- **Merging post-processing into inference.** The schema, the taxonomy, the PII redaction, and the output injection surface all live in stage 7. Merging them into "the model returned text" is where quality bars get lost.
- **Treating the side effect as "just a tracker write."** The tracker write is the first irreversible step. Approval, status policy, and audit all live here; so does the mod-006 S7 Slack-reply boundary.
- **Over-weighting latency on inference.** Stage 6 is often the dominant stage, but retrieval (stage 4), assembly (stage 3), and persistence (stage 8) each add 100–400 ms. A p95 budget that only accounts for stage 6 will blow.
- **Underwriting the UI.** A feature's user-visible correctness is set at stage 9; the "rubber-stamp rate" is a measurable thing most teams do not measure.
- **Not naming the trace's security tags.** OWASP ML Top 10 and MITRE ATLAS references per stage are not decoration; they are a prompt for the PM to ask the next question. Stages without them are stages where the next question didn't get asked.
- **Writing a trace that doesn't fit on a page.** A trace is a reasoning tool; if it is six pages, it will not survive the design meeting. Compress to §2.12 shape or prune.
- **Treating the trace as a one-time artifact.** The trace drifts as the system drifts (vendor models change, retrieval k changes, UI refactors). MEASURE 4.1 requires measurement to keep pace; the trace should be reviewed every release.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MAP 2.3** (TEVV considerations identified and documented), **MAP 5.1** (impact / benefit identification), **MEASURE 2.6** (performance evaluated under deployment-like conditions), **MEASURE 4.1** (measurement approaches updated as the system evolves), **GOVERN 3** (accountable responsibilities assigned to named roles) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML01 Input Manipulation Attack**, **ML02 Data Poisoning Attack**, **ML06 AI Supply Chain Attacks**, **ML08 Model Skewing** — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0007 Discover ML Artifacts**, **AML.T0024 Craft Adversarial Data**, **AML.T0040 ML Model Inference API Access**, **AML.T0051 LLM Prompt Injection**, **AML.T0053 LLM Plugin Compromise** — https://atlas.mitre.org/

<!-- The feature traced ("Draft from a Slack link"), the Phoenix retrieval layer, all specific numbers (top-k = 8, p95 targets, latency contributions by stage, k-value sweeps, acceptance-rate deltas), the nine-stage decomposition, and the owner roles are illustrative and chosen for teaching. The feature continues the AI Ticket Drafter line of work used throughout mod-003 / mod-004 / mod-005 / mod-006 / mod-007 exercises 01 and 02. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; teams applying this trace to their own feature should substitute their numbers and roles but preserve the nine-stage shape as the transferable artifact. -->
