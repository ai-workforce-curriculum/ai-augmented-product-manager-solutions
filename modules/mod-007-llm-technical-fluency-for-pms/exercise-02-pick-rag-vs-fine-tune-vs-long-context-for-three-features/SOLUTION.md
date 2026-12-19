# Exercise 02 — Pick RAG vs. Fine-Tune vs. Long Context for Three Features

## 1. Solution overview

The three options — retrieval-augmented generation (RAG), fine-tuning, long context — are the only architectural knobs a PM needs to recognize to hold a scoping conversation about *how* a feature will be grounded in the company's knowledge. The job of this exercise is not to teach the PM how to implement each one; it is to train the PM to pick the right one *given the feature's data shape, freshness needs, and governance constraints*, and to defend the pick in a sentence an engineer will not have to rewrite.

The default failure mode is RAG-for-everything. RAG is the lingua franca in 2026, hosted vector DBs are plentiful, and "just do RAG" is the easy answer. It is often also the wrong one — sometimes because the data is small and stable enough that an in-context block beats a retrieval round trip, sometimes because the task is a stylistic transformation that no retrieval surface will fix, sometimes because the "corpus" is actually a single long document the user supplied. A PM whose vocabulary is "RAG or not RAG" will design a worse product than a PM whose vocabulary is "which of these three, under what trigger do we revisit, and what does the eval look like."

The worked answer picks three illustrative features from the AI Ticket Drafter line of work (mod-003 / mod-004 / mod-005 / mod-006 / mod-007 exercise-01) and places each on one of the three options with a one-paragraph defense, a one-line eval definition, and a one-line "trigger to revisit" rule. The three features are intentionally chosen to land in three different cells so the exercise is instructive, not a RAG-times-three answer. Grounding anchors — NIST AI RMF **MAP 3** / **MAP 4** / **MEASURE 2.7** on data provenance and data for the AI system; **MEASURE 2.6** on deployment-like eval; **GOVERN 3** on accountable roles — appear throughout.

## 2. Worked answer and implementation

### 2.1 Definitions and decision heuristics (used identically on every feature)

Each term is defined by its *data path*, not its implementation details.

| Option | One-line definition (data-path) | Changes when corpus changes? | Changes when we fine-tune? | Changes per request? |
|---|---|---|---|---|
| **RAG** | At request time, select the most relevant chunks from an indexed corpus and insert them into the prompt. | Yes — re-embed; re-index | No | Yes — per-request retrieval |
| **Fine-tune** | Pre-training-time adaptation of the model weights on labeled or unlabeled examples. The weights are the artifact. | No — the training set is sampled, not indexed | Yes — new checkpoint | No — weights are frozen at serve time |
| **Long context** | Put the entire corpus (or a large slice of it) directly in the prompt on every call. | Yes — the prompt changes | No | No — same corpus every call |

Heuristics for which option fits:

1. **Corpus size** — if the corpus is routinely >> context window, RAG. If the "corpus" is a single document in the request (a user's upload, a Slack thread, an incident doc), long context. If the corpus *is* the task's writing style and is small enough to curate, fine-tune.
2. **Corpus freshness** — if facts change weekly, RAG (re-index). If facts almost never change but style changes rarely, fine-tune. If the "corpus" is the request itself, long context.
3. **Task shape** — grounding on retrieved facts → RAG. Stylistic / format transformation with no new facts → fine-tune. In-document reasoning → long context.
4. **Data path / governance** — if the relevant data cannot leave the boundary, prefer fine-tune of a self-hosted model, or RAG with a self-hosted embedder; long context with a hosted model is the *most* data-exposing of the three per request.
5. **Latency** — long context is the longest prompt at serve time, with p95 impact; RAG adds a retrieval round trip; fine-tune has the shortest inference prompt.
6. **Cost at scale** — per-request-token cost scales with long context (every request carries the corpus); per-request-token cost is lower for RAG (only top-k chunks); fine-tune pays once at training and amortizes.
7. **Eval ownership** — RAG eval splits into retrieval eval + generation eval; fine-tune eval is checkpoint-vs-baseline on an eval set; long-context eval is prompt-engineering-vs-baseline on the same corpus.

Any pick that violates heuristic 4 (data path) is wrong by default. Any pick that violates heuristics 1–3 (fit) is wrong unless the PM can name the reason to pay the mismatch (e.g., "we fine-tune even though the data changes, because the stylistic win is worth the retraining cadence"). Heuristics 5–7 refine between tied options; they do not override the fit question.

### 2.2 Feature A — "Draft from a Slack link" with similar-ticket grounding

**Feature.** The PM pastes one Slack thread URL into the drafter. The system returns a `ENG-TICKET-v2` draft that is grounded in the team's ~40,000 historical tickets so the draft reuses the team's wording, acceptance-criteria shapes, and labels. (Continues from mod-003 / mod-004 and from mod-007 exercise-01's "Phoenix" design doc.)

**Pick: RAG.**

**Defense (one paragraph).** The corpus is large (~40,000 tickets), grows daily, and changes meaningfully quarter-over-quarter as the team's terminology shifts; this fails fine-tune on both size and freshness (heuristics 1, 2) and fails long context by multiple orders of magnitude on heuristic 1. The task is "ground this one input in the most similar N past examples" — the canonical RAG task shape (heuristic 3). The data path can be kept inside the boundary if the embedder is self-hosted (heuristic 4; see mod-005 exercise-03 trade-offs; see mod-007 exercise-01 Q2). Latency and cost favor RAG over long context at this corpus size.

**One-line eval definition.** Recall@8 on a 500-ticket labeled similarity set, plus end-user draft-acceptance rate (the only business metric), both run against the production retriever on a rolling window. NIST AI RMF **MEASURE 2.6** is the governance anchor — eval runs on real inbound Slack queries, not synthesized ones.

**Trigger to revisit.** If the team's terminology shift rate exceeds "one new acronym per sprint" *and* the acceptance-rate gap between RAG and a stylistic fine-tune on the top-500 recent tickets exceeds 3 points on the same eval, revisit: either (a) add a style-only fine-tune layered over the RAG, or (b) move to a hybrid. We do not fire this gun early.

**Accountable role.** PM + retrieval eng own the eval; a named data-steward role owns the historical corpus and its retention. GOVERN 3 anchors this.

**Security framing.** The retrieval corpus is a new attack surface for data-poisoning (OWASP ML Top 10 **ML02 Data Poisoning Attack**); any ticket a user can create becomes a potential retrieval target. Access-aware retrieval is required before launch, not deferred (see mod-007 exercise-01 §2.5 — this is the latent bug we called out).

### 2.3 Feature B — "Normalize ticket style to our team voice"

**Feature.** Given a draft ticket that an engineer already wrote (or that the drafter produced from Feature A), re-write it in the team's canonical house style: short active sentences, acceptance criteria as "Given / When / Then," labels normalized against the team's taxonomy. The input is one ticket; the output is one ticket. No new facts; only re-shaping.

**Pick: Fine-tune** (small, instruction-style fine-tune of a smaller base model).

**Defense (one paragraph).** The task is a stylistic transformation (heuristic 3); no new facts are needed; the "corpus" that teaches the style is a curated set of ~300–500 exemplar tickets the team already considers canonical; the exemplars are not a retrieval target (there is no "retrieve similar") — they are a *style signal*. The exemplar set changes at most quarterly, matching fine-tune's retrain cadence (heuristic 2). Fine-tuning a small open base model keeps the data path inside our boundary (heuristic 4). At inference, the fine-tuned model is faster and cheaper per request than a large base model prompted with 300 style examples; the style examples live in the weights, not the prompt (heuristics 5, 6). RAG is the wrong answer here — retrieving examples of good style is neither how style transfer tends to work, nor a shape where retrieval adds information to the task; it is where retrieval adds noise. Long context is the wrong answer here — it would require stuffing ~300 style exemplars into every request, paying the token cost per call for a fixed set.

**One-line eval definition.** A held-out set of ~100 before-and-after ticket pairs; blind evaluators score style conformance on a 1–5 rubric (active voice, G/W/T presence, label legality); plus the end-user "keep" rate when the normalizer is offered as a suggestion. MEASURE 2.6 again — the held-out set is drawn from real production drafts.

**Trigger to revisit.** If the style guide changes materially (a new ticket shape, a new label hierarchy) more than once per quarter, retraining fatigue dominates and we revisit toward either (a) a prompt-only approach with the style guide in-context, or (b) a hybrid that layers a small adapter on a bigger base. If it changes less than that, the fine-tune is the lowest-maintenance option.

**Accountable role.** The fine-tune checkpoint is an artifact; it has a versioned name, an eval score, and a named owner (PM + model-ops eng). GOVERN 3 is explicit that model artifacts have accountable owners.

**Security framing.** A fine-tune pulls the training set into the model's weights; sensitive content in the training set can leak into generations (NIST AI RMF **MEASURE 2.7** on data privacy and MITRE ATLAS **AML.T0024 Craft Adversarial Data** on deliberate training-set manipulation). The exemplar set must be scrubbed of PII before training; the scrub must be a step in the training pipeline, not a manual review.

### 2.4 Feature C — "Summarize this incident"

**Feature.** The on-call engineer presses "Summarize this incident" on an incident doc and receives a 3-sentence summary of *that* doc — the input is a single live, evolving document (the incident doc in Google Docs or equivalent). (Continues from mod-006 S8 / S9.)

**Pick: Long context.**

**Defense (one paragraph).** The "corpus" is a single document: the incident doc itself. It changes minute-by-minute while the incident is live (heuristic 2); it does not exist until the incident starts (there is no index to re-embed). The task is in-document reasoning: distill what this one doc says (heuristic 3). The doc routinely fits inside a modern long-context model's window; a RAG layer on a single evolving doc introduces a retrieval surface that adds nothing — there is nothing to retrieve *from*, the doc *is* the input. Fine-tune is nonsensical here: we are not teaching a style, we are summarizing a one-shot input. Long context is the natural fit, even though it is the heaviest per-request option (heuristics 5, 6). Because the "corpus" is itself the request, the per-request token cost is already paid by the shape of the task.

**One-line eval definition.** A labeled set of ~50 past incident docs, each with a human-written 3-sentence summary; score auto-summary vs. human on faithfulness (does it contradict the doc?), coverage (does it name the fault class, the blast radius, and the mitigation status?), and length (within 3 sentences). Live eval is the on-call engineer's "re-summarize" rate — if they hit it often, the summary is wrong (NIST AI RMF **MEASURE 2.6** — deployment-like eval must include on-call behavior).

**Trigger to revisit.** If multi-doc summarization becomes a need (e.g., "summarize all related incidents from the past 30 days"), the task shape changes to "retrieve across many docs then summarize" and the pick becomes RAG (hierarchical: top-k docs → summarize). Flag this trigger explicitly so the architecture is not retrofitted in a hurry at 3 am.

**Accountable role.** PM + on-call lead own the acceptance bar; incident commander owns the fallback (if the summary is wrong, who fixes it in the moment). GOVERN 3 is why the fallback owner is named at design time, not at incident time.

**Security framing.** Incident docs frequently contain customer identifiers and system credentials; sending them to a hosted long-context model is a data-path decision requiring legal sign-off and a review that matches the incident-sensitivity tier (OWASP ML Top 10 **ML06 AI Supply Chain Attacks**; MITRE ATLAS **AML.T0025 Exfiltration via ML Inference API** for the exfiltration framing). The pick is "long context" on a self-hosted or in-boundary model for SEV-1/SEV-2 incidents; the hosted model is allowed only for a sanitized subset — and the sanitization is an owned redaction pipeline, not a prompt instruction.

### 2.5 The matrix, in one table

| Feature | Corpus size | Freshness | Task shape | Pick | Eval | Revisit trigger |
|---|---|---|---|---|---|---|
| A. Draft with similar-ticket grounding | ~40k tickets, growing | Weekly drift | Grounded recall | **RAG** | Recall@8 + draft acceptance | Terminology shift > 1 new acronym / sprint & style gap > 3 points |
| B. Style normalizer | ~300–500 curated exemplars | Quarterly | Stylistic transform | **Fine-tune** | Rubric + keep rate on held-out pairs | Style guide changes > 1× / quarter |
| C. Incident summarizer | 1 doc per request | Live-evolving per request | In-document reasoning | **Long context** | Faithfulness/coverage/length + re-summarize rate | Multi-doc need appears |

The table is the artifact. A PM who cannot produce this table for each feature on their roadmap is a PM whose "AI strategy" is undefined.

### 2.6 Why the common "RAG everywhere" default is wrong on two of three

- **Feature B** does not need retrieval because the task adds no facts; retrieval of "similar style examples" is a hobby, not an architecture.
- **Feature C** does not need retrieval because the corpus *is* the single document the user supplied; a vector DB with one document in it is a vector DB with one document in it.

Teams that default to RAG on all three will build a retrieval layer for Feature B (wasted effort, worse quality) and a retrieval layer for Feature C (unnecessary complexity on a live-evolving single-doc task). The exercise is designed to make that drift visible.

### 2.7 Three combinations the matrix does *not* consider, and why

- **RAG + fine-tune.** A fine-tuned generator reading from a RAG retriever is a legitimate pattern (e.g., teach the generator the style while the retriever provides the facts). It is layered on top of the Feature-A pick once the style component matters enough. It is not a fourth option; it is a Feature-A / Feature-B combination.
- **Long-context + RAG.** "Retrieve, then put everything in a 1 M-token window" is the move teams make when retrieval precision is poor. It is a workaround, not an architecture. The right move is to improve retrieval, not to drown the model.
- **Prompt-only ("no option").** A sufficiently small, sufficiently stable corpus can live in the system prompt; that is a trivial version of long context. We do not promote it to a fourth option because it collapses into long context at the architectural level.

Naming the combinations in writing is how the PM shows the three-cell matrix was chosen, not simplified-into-existence.

## 3. Validation steps

1. **One-cell-per-feature test.** For each feature, verify the pick is a single option, not "RAG and maybe fine-tune." If you cannot commit, you have not yet picked.
2. **Walk the four data-path questions.** For each pick, answer: does the corpus change? does the model change? does the request change what is in the prompt? does the data leave our boundary? Compare against the table in §2.1. If your answers don't match the row, the pick is wrong.
3. **Fit vs. drift test.** For each feature, write one sentence on why the pick fits the corpus *shape* (size, freshness, task), not the implementation convenience. If the sentence is "RAG is easy," re-pick.
4. **Eval definition test.** Each eval definition must name (a) the eval set, (b) the metric, (c) the business metric, (d) who runs the measurement. "We will eval" is not an eval definition.
5. **Revisit-trigger triggerability.** For each trigger, write what number would fire it and who notices. "Terminology shift" is not triggerable; "> 1 new acronym per sprint, measured by the retrieval eng's monthly review" is.
6. **Data-path legal check.** For each pick, trace a single user input character from keystroke to model and back, naming every system that touches it. Any hosted hop requires a legal review time estimate baked into the plan (see mod-005 exercise-03).
7. **Latency / cost rough-number pass.** Produce a rough per-request token-cost line and a p95 line for each pick. The numbers do not need to be precise; they need to be *present*, so the trade-off between "cheap retrieval + small prompt" and "no retrieval + big prompt" is visible on a single page.
8. **Security tag presence.** Each pick must name at least one OWASP ML Top 10 item or ATLAS tactic that most changes its design. Picks that cannot name one are under-analyzed.
9. **Second-PM portability.** Hand the matrix (without the one-paragraph defenses) to a PM on a different team. Can they rebuild the one-paragraph defense? If not, the matrix is under-defended.
10. **Release-note test.** For each feature, write one release-note sentence about what users will see. If the user-facing claim does not depend on the pick, the pick does not matter — collapse to the cheapest option.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Three distinct features; three distinct picks | Fewer than three or all same pick | Three features; at least two picks represented | Three features that land in three different cells with a clear rationale for the diversity |
| 2 | Each feature has corpus size + freshness + task shape named | Omitted | All three dimensions named per feature | Dimensions have numbers or ranges (e.g., ~40k tickets, weekly drift) |
| 3 | Each pick has a one-paragraph defense | Single sentence | Defense references heuristics 1–4 | Defense also names why the two rejected options were rejected |
| 4 | Each pick has a one-line eval | "We will eval" | Eval set + metric + business metric | Also includes who runs it and at what cadence (MEASURE 2.6) |
| 5 | Each pick has a one-line revisit trigger | "Revisit later" | Numeric trigger + who notices | Trigger also names what architecture change the fire would cause |
| 6 | Data-path / governance is addressed | Not addressed | Each pick names whether data leaves the boundary | Hosted-vs-self-hosted implications called out with legal-review time estimate (see mod-005 exercise-03) |
| 7 | Security framing applied per pick | Not applied | Each pick names one OWASP ML item or ATLAS tactic | Specific items named (ML02 ML06 AML.T0024 AML.T0025) with a mitigation idea each |
| 8 | "RAG everywhere" pitfall explicitly rejected | Picks look like they drifted to RAG by default | At least one non-RAG pick with a defense | Explicit paragraph on why "RAG everywhere" is wrong on at least one feature |
| 9 | Common combinations named and dismissed where appropriate | Not addressed | RAG+fine-tune / long+RAG / prompt-only named | Each is placed as a layering, not a fourth option, with a release trigger |
| 10 | Accountable roles named (NIST AI RMF GOVERN 3) | "The team" | Per-pick owners of the eval and the artifact | Also names the incident-time fallback owner for the pick (relevant for Feature C) |

## 5. Common mistakes

- **Picking RAG because it is familiar.** RAG is a tool, not an answer. If the task has no facts to retrieve, RAG is noise.
- **Picking fine-tune for freshness reasons.** Fine-tune ties facts into weights; weights drift stale as facts change. Fine-tune is for *style* and *format*, not for facts that update weekly.
- **Picking long context "because the model supports 1 M tokens now."** Context capacity is not an architecture choice; corpus shape is. A 1 M-token model does not turn Feature A into a long-context feature.
- **Omitting the data-path analysis.** The pick that keeps data inside the boundary is often different from the pick that is cheapest at scale. The data-path decision should be made before the cost comparison.
- **Confusing "fine-tune" with "prompt engineering."** Prompt engineering lives in the request; fine-tune lives in the weights. If what you want is "add a style guide to the system prompt," you want prompt-only (which collapses into long context); you do not want a fine-tune.
- **Ignoring retrieval-poisoning risk.** The moment the RAG corpus is user-writable, OWASP ML Top 10 **ML02 Data Poisoning Attack** applies. Access-aware retrieval is not optional on write-open corpora.
- **Picking fine-tune without an eval set.** A fine-tune without a held-out eval set is a hope. The eval set is the artifact; the checkpoint is the byproduct.
- **Writing "we chose RAG for scalability" without naming what scaled.** If the scaling you had in mind was corpus size, say that. If it was request volume, that is a different axis (and usually favors fine-tune at inference-time cost).
- **Collapsing three features into one pick for simplicity.** The matrix is meant to show different features deserve different picks. A one-pick matrix is a signal that the three features are not yet distinct enough, not that the architecture is elegant.
- **Not naming a revisit trigger.** A pick without a trigger to revisit is a decision pretending to be a destination. The trigger is what makes the decision reversible on purpose, instead of reversible under pressure.
- **Treating the pick as permanent.** All three picks degrade or need refresh. RAG indexes rot, fine-tuned checkpoints get superseded by better base models, long-context prompts drift as the "one doc" shape changes. NIST AI RMF **MEASURE 4.1** is explicit that measurement approaches must be updated as the system evolves; apply that here.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MAP 3** / **MAP 4** / **MEASURE 2.7** anchor the data-provenance and data-for-the-AI-system framing used in the pick heuristics; **MEASURE 2.6** anchors the deployment-like eval definitions; **MEASURE 4.1** anchors the "revisit trigger" discipline; **GOVERN 3** anchors the accountable-role requirement — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML02 Data Poisoning Attack** (RAG corpora the user can write to); **ML06 AI Supply Chain Attacks** (hosted embedding / hosted long-context endpoints) — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0024 Craft Adversarial Data** (training-set manipulation for fine-tune); **AML.T0025 Exfiltration via ML Inference API** (sending sensitive incident docs to a hosted long-context endpoint) — https://atlas.mitre.org/

<!-- The three features, the ~40k ticket corpus size, the ~300–500 style exemplar set, the ~50-incident labeled set, the numeric revisit triggers ("> 1 new acronym per sprint", "3-point gap"), and the illustrative eval compositions are chosen for teaching and continue the AI Ticket Drafter line of work used in mod-003 / mod-004 / mod-005 / mod-006 / mod-007 exercise-01. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. PMs applying this to their own features should substitute their corpus sizes, drift rates, and eval definitions; the three-cell matrix shape is the transferable artifact. -->
