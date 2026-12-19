# Exercise 01 — Read a System Design Doc and List the Three Trade-Off Questions

## 1. Solution overview

A PM who can read a system design doc and walk away with the three trade-off questions is a PM who can hold a scoping conversation with engineering without being told what is cheap, what is slow, what is risky. A PM who cannot do this ends up ratifying whatever the loudest engineer in the room prefers, and then owning the roadmap cost of that ratification. The exercise trains the reading skill directly: *not* "understand every section" and *not* "ask one more clarifying question," but a specific extraction — three decisions still in play, each phrased so the team can actually answer it.

A trade-off question is **not** a clarifying question. A clarifying question closes an ambiguity ("what does 'low latency' mean here?"); a trade-off question surfaces a choice that is reversible today and painful to reverse later ("if we pick dense retrieval over hybrid now, what is the migration cost at 10× scale, and who owns the eval that would tell us we need to switch?"). The worked answer below shows a PM reading a short, illustrative system design doc for the **AI Ticket Drafter retrieval layer** (continuing the feature line of work from mod-003 / mod-004 / mod-005 / mod-006) and extracting three trade-off questions in the right shape. The three-question limit is a feature, not a hedge: it forces the PM to prioritize by blast-radius-if-wrong, not by "what interests me."

Grounding. NIST AI RMF **MAP 2.3** ("scientific integrity and TEVV considerations are identified and documented") and **MEASURE 2.6** ("performance is evaluated under conditions similar to deployment") frame the "what would we measure" half of each trade-off question. **GOVERN 3** anchors the "who owns the decision" half. The OWASP ML Top 10 and MITRE ATLAS references appear where a specific trade-off has a security dimension that is easy to miss on a first read. The three sources listed in the work packet are the only authoritative references used; everything else — the design doc content, the "Phoenix" codename, the latency numbers, the model names, the vendor positions — is illustrative and labeled as such.

## 2. Worked answer and implementation

### 2.1 The one-page rule

A system design doc for a PM read-through is at most one page of PM-readable text. The engineer may have written ten pages of diagrams; the PM is responsible for the prose surface that would hold up in a design review with a partner team. The worked example below is the prose surface, not the whole doc. If the real doc is ten pages, the PM's reading job is to write (or ask for) a one-page summary with the three sections below, then run the extraction against that.

### 2.2 The illustrative design doc (AI Ticket Drafter — retrieval layer, codename "Phoenix")

> **Title.** Ticket Drafter retrieval layer v1 (codename: Phoenix).
>
> **Context.** The Ticket Drafter (mod-003 / mod-004) currently prompts the model with a single Slack thread and a short rule set. We want to ground drafts in similar historical tickets so the generated `ENG-TICKET-v2` draft reuses our team's wording, acceptance-criteria shapes, and labels.
>
> **Proposal.** Build a retrieval layer that, given an inbound Slack thread, surfaces the top-k historical tickets by semantic similarity, concatenates their summaries into the prompt, and returns the model's draft. Candidate stack:
> - **Embeddings.** Hosted vendor embedding endpoint (dim 1,536); batch re-embed nightly; chunk size 512 tokens with 64-token overlap on description + comments; metadata filter on `project, team, created_after`.
> - **Index.** Managed vector DB (single region, single tenant); HNSW with M=16, ef_construction=200, ef_search=64; replicated cross-AZ in region; no cross-region replica in v1.
> - **Retrieval.** Dense-only in v1 (deferred: BM25 sparse hybrid, re-ranker). Top-k = 8. Metadata pre-filter on `team`. No re-ranker in v1.
> - **Prompt.** Insert top-k ticket summaries (not full bodies) into the prompt as a `## Similar past tickets` block, in order of similarity score; truncate the block at 2k tokens.
> - **Serving.** Synchronous; p95 target 1.5 s end-to-end; cache embeddings of inbound threads for 24 h.
> - **Eval.** Offline recall@8 against a 500-ticket labeled set; online acceptance rate on drafts.
>
> **Non-goals (v1).** Cross-tenant retrieval. Multi-region failover. Re-ranker. Hybrid retrieval. Access-aware retrieval beyond `team` filter. Red-teaming of retrieved content.
>
> **Open questions.** (left by the engineer)
> - Hosted vs. self-hosted embeddings?
> - Keep Phoenix in-process or make it its own service?
> - Lock the vector DB to one vendor now or abstract?

The design doc looks competent. That is the point: the trade-offs are not in missing sections; they are in the choices the doc has *already made* and labeled as default.

### 2.3 Where to look for trade-off questions (and where not to)

A PM reading the doc above is in a rush. The framework below is the one that makes the exercise learnable rather than vibes-based.

**Where trade-offs hide:**

1. **The defaults section.** "We will use X" with no alternatives listed is almost always a choice the author made in five minutes. Check what else they considered and rejected; if nothing, that is a trade-off question.
2. **The non-goals list.** Items in "non-goals (v1)" are deliberately deferred choices; some of them are trade-offs disguised as scope decisions. The question is whether the v1 decision pre-commits the v2 implementation.
3. **The numbers.** Every number (dimension, k, chunk size, p95 target, cache TTL) is a choice; most are unmotivated. Pick the one or two that steer the architecture and ask what drives the number.
4. **The eval.** An eval definition locks the team's measurement regime; disagreements about "what is better" dissolve into eval design. NIST AI RMF **MEASURE 2.6** says the eval must match deployment-like conditions; checking that fit is a trade-off question.
5. **The data path.** Any step where data leaves the team's boundary (hosted embedding, hosted model, hosted vector DB) is a data-gravity question (mod-005 exercise-03) — likely a trade-off the doc has not weighed.

**Where trade-offs do *not* hide:**

- In clarifying questions ("what does 'draft' mean here?"). Those are PM-prep, not design trade-offs.
- In nitpicks about variable names, section ordering, missing diagrams.
- In "what if a future feature needs this?" unless the future feature is on the roadmap.

### 2.4 The three trade-off questions (worked)

The three questions below are extracted from the Phoenix doc above. Each is in the required shape: a **decision**, the **axes** it trades off, a **measurable thing** that would settle it, and an **owner** of the measurement. The "three" is a limit, not a quota — if you can find only two trade-offs worth the design meeting, bring two.

---

**Question 1 — Dense-only vs. hybrid retrieval, locked in v1 or revisited at v1.1?**

> *Decision at stake.* Phoenix v1 uses dense-only retrieval and lists hybrid (dense + BM25) as a non-goal.
>
> *Axes.* Quality (recall / precision on our eval set) vs. implementation cost (one more pipeline + a re-ranker interface) vs. optionality (if we lock dense-only, how painful is adding sparse in v1.1?).
>
> *Measurable thing.* Recall@8 and precision@8 on the 500-ticket eval set, dense-only vs. dense+BM25 with a 70/30 score blend, measured against the same labeled set. If the gap at p95 is under 2 recall points, dense-only is defensible; if the gap is larger (especially on tickets dominated by rare acronyms or product codes, which dense embeddings routinely miss), we are shipping a worse draft to defer four weeks of eng work.
>
> *Owner of the measurement.* The eval set is the artifact that would settle this; it should be owned by the PM and the retrieval eng jointly, not "whoever has time." NIST AI RMF **MEASURE 2.6** is the governance anchor — the eval must look like deployment, which means queries from real inbound Slack threads, not synthesized queries.
>
> *Why it's a trade-off and not a clarifying question.* Dense-only is defensible; hybrid is defensible; the decision is reversible with engineering effort. The team should pick deliberately, not by default.

---

**Question 2 — Hosted vs. self-hosted embeddings, and does the choice lock the vector-DB decision?**

> *Decision at stake.* Phoenix v1 uses a hosted vendor embedding endpoint. The doc's open-questions list raises this but does not answer it, and does not mention that the embedding dim (1,536) and the embedding family effectively pin the vector-DB choice — if we change embedding family, every stored vector is dead and must be re-embedded.
>
> *Axes.* Data-gravity (every inbound Slack thread is embedded at a third party) vs. quality (vendor embeddings are strong; a small OSS model may trail by several recall points) vs. switching cost (vendors deprecate embedding model versions on their own cadence; we inherit their migration schedule) vs. cost per 1k calls.
>
> *Measurable thing.* Three numbers, not one. (a) Recall@8 on our eval set with a hosted vendor model vs. a small self-hosted model (e.g., an open encoder we can run). (b) The cost of re-embedding our full historical corpus end-to-end (time + $) — this is the number that tells us the real switching cost. (c) The data-path review time required to add a new vendor to our pre-inference path, measured from a past comparable review. The decision is between "the vendor's quality now, their migrations on their schedule" and "our quality now, our migrations on our schedule."
>
> *Owner of the measurement.* PM + eng lead + legal partner (data-path review). Legal partner is non-optional, because this is the axis where cost-only comparisons go wrong (see mod-005 exercise-03). The security framing is OWASP ML Top 10 **ML06 AI Supply Chain Attacks** — a hosted embedder is a supply-chain dependency on our inference path.
>
> *Why it's a trade-off and not a clarifying question.* The doc has made the choice; the choice is reversible but expensive to reverse. "How expensive, and under what trigger would we reverse?" is the trade-off question.

---

**Question 3 — Chunk size 512 / top-k 8, or are those numbers the eval target in disguise?**

> *Decision at stake.* The doc specifies chunk size 512 with 64-token overlap and top-k = 8 with a 2k-token truncation of the "similar tickets" block. Four numbers, no rationale.
>
> *Axes.* Quality (longer chunks preserve more context; higher k gives the model more to draw on) vs. prompt cost (every chunk consumes context budget; at 8 chunks × ~250 tokens each + overhead, Phoenix is routinely at ~2k tokens of context added to every call) vs. latency (longer prompts + bigger retrievals push p95).
>
> *Measurable thing.* A chunk-size / top-k sweep on the 500-ticket eval set, measuring recall@k, generated-draft acceptance rate (which is the only number the business cares about), and p95 latency. The sweep should be small (3 chunk sizes × 3 top-k values = 9 cells) and should be run *before* code lands, not after. If the sweep shows the chosen numbers are at or near the Pareto front, Phoenix v1 is fine; if a 256/4 cell gives the same acceptance rate at half the token cost, Phoenix has been over-dimensioned without measurement.
>
> *Owner of the measurement.* Eng (retrieval) owns the sweep; PM owns the acceptance-rate eval definition. The "generated-draft acceptance rate" is the metric the roadmap will be judged on; if it is not measured in the sweep, the sweep is academic.
>
> *Why it's a trade-off and not a clarifying question.* The numbers are defensible defaults but are also exactly the knobs that drive quality and cost. A doc that locks four knobs without a sweep has implicitly made four decisions.

---

### 2.5 The questions that almost-but-not-quite make the top three

Showing which questions were considered and dropped is how the PM demonstrates discipline on the three-item limit.

- **"Is the v1 target p95 (1.5 s) correct?"** A trade-off, but the latency target is the easiest to revisit; raising or lowering it does not rewrite the architecture. This is a clarifying question, not a top-three trade-off.
- **"Why synchronous and not async?"** Interesting, but Phoenix is user-triggered ("Draft from a Slack link," mod-006 S3). Sync is the correct default for that rung; async is a trade-off at a different rung (mod-006 S4).
- **"Do we need a re-ranker in v1?"** Collapses into Q1 (hybrid vs. dense) — a re-ranker is the usual "hybrid plus one" move. Fold it into Q1.
- **"Access-aware retrieval — why only team filter?"** A real trade-off for a later release; in v1 it is a security *gap* to track in the risk register (OWASP ML Top 10 **ML08 Model Skewing** / MITRE ATLAS **AML.T0010**-adjacent via retrieval-poisoning surface), not a trade-off question. The right PM move is to *add* access-aware retrieval to the non-goals list with a named owner for the gap, and move on. Trade-off questions are about choices with two defensible answers; "unlimited retrieval reveals tickets the requester cannot read" is not a trade-off, it is a bug on a future date.
- **"Why a single region?"** Legitimate at scale; at v1, it is a latency + availability choice, not a design one. The PM move is to ensure the multi-region plan is on a roadmap, not to re-open it inside Phoenix v1.

Writing this list down is how the PM proves the three questions were chosen, not stumbled into.

### 2.6 How to ask the questions in the design meeting

The three questions above are already formatted to be answerable. The meeting move is: read each question verbatim, ask the engineer to name the measurable thing and the owner, and *close the loop in writing* on the doc with the answer or the deferred decision — not with a Slack thread. If a question cannot be answered on the spot:

- Attach the measurable thing to the eval plan.
- Name the owner of the measurement.
- Set a date by which the measurement produces a number.
- Move on.

"We will look into it" is not an answer; it is a deferral without a receipt. NIST AI RMF **GOVERN 3** is explicit that AI-system responsibilities are assigned to named roles. "The team will look into it" is the absence of that assignment.

## 3. Validation steps

1. **The three-item limit test.** If your list has more than three items, strike until three remain, and write one sentence per cut explaining why the cut question was less important. If the cuts feel arbitrary, re-prioritize.
2. **Shape check.** For each of the three questions, verify all four parts are present: decision at stake, axes, measurable thing, owner. If any part is "TBD," the question is not yet a trade-off question.
3. **Owner-is-a-role test.** Walk the "owner" line of each question. Is it a role, not an abstraction? "The team" fails; "PM + retrieval eng" passes; "whoever notices" fails. NIST AI RMF **GOVERN 3** is the anchor.
4. **Measurable-is-a-number test.** Walk the "measurable thing" line. Can the team actually produce the number this quarter? If the measurement requires three months of production data they do not have, the question is real but not yet measurable; name the shorter proxy.
5. **Reversibility test.** For each question, write one sentence on the cost of switching direction later. If the cost is "trivial," the question is probably clarifying, not trade-off. If the cost is "a rebuild," the question is a trade-off and the doc is light.
6. **Non-goals audit.** Walk the doc's non-goals list and tag each item as (a) scope deferral, (b) deferred trade-off, or (c) latent bug. Deferred trade-offs are candidates for your three; latent bugs go on the risk register, not the question list.
7. **Numbers audit.** List every number in the doc. For each, mark whether a rationale is given. Numbers with no rationale are high-yield places to find a trade-off question — but only promote them if the number steers architecture, not configuration.
8. **Second-PM portability.** Hand your three questions (without the design doc) to a PM on a different team. Can they tell what the system does, what is at stake, and what the engineer would answer? If not, the questions are still too internal.
9. **Meeting-ready test.** Could the engineer answer each question in the design meeting in under three minutes? If not, the question is a project, not a design-meeting item; split it.
10. **The release-note rehearsal.** For each of the three questions, write the one-sentence release-note claim that depends on it. If the release note stays the same regardless of the answer, the question is not the right trade-off.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Exactly three trade-off questions | Zero, one, or more than three with no cut rationale | Three distinct questions | Three questions plus a short "cut list" with rationale |
| 2 | Each question names the decision at stake | Vague ("we should think about X") | Decision is one sentence, specific to the doc | Decision references the exact doc section that makes the default |
| 3 | Each question names the axes being traded | Only one axis mentioned | Two or more axes, each named | Axes include at least one the doc did not list (e.g., data-gravity, switching cost) |
| 4 | Each question names a measurable thing | "We should measure quality" | Named metric + eval set + roughly how to run it | Metric is numeric, runnable this quarter, and matches a deployment-like condition (NIST AI RMF MEASURE 2.6) |
| 5 | Each question names an owner that is a role | "The team" | Named roles (PM + eng lead + ...) | Owner line ties to NIST AI RMF GOVERN 3 and names the decision cadence |
| 6 | Questions are trade-offs, not clarifications | Questions are "what does X mean?" | Clear reversible choices with two defensible answers | Each question also names the reversibility cost in one sentence |
| 7 | The three are prioritized by blast-radius-if-wrong | No prioritization logic given | Blast-radius logic in one sentence per question | Also names release-note claim that depends on the answer |
| 8 | Security / supply-chain lens applied where relevant | None | At least one question names an OWASP ML item or an ATLAS tactic | Specific items named (ML06 ML08 AML.T0010) with a mitigation idea |
| 9 | Non-goals section is audited | Not addressed | Non-goals tagged as scope / deferred / latent-bug | Deferred items have a named future owner and trigger |
| 10 | Meeting-ready phrasing | Questions are internal / for the PM alone | Phrasing is answerable in a design meeting | Phrasing invites the engineer to produce a number or a deferral-with-receipt |

## 5. Common mistakes

- **Asking clarifying questions and calling them trade-offs.** "What does p95 mean?" is a clarifying question. "Is 1.5 s p95 the right target given it costs us N retrieval calls per request?" is a trade-off. Verify by asking: *can the answer be looked up in a glossary?* If yes, it is clarifying.
- **Confusing "the doc is missing X" with "there is a trade-off on X."** A missing section is a doc gap. A trade-off is a choice the doc has already made. Trade-off questions re-open closed defaults; doc-gap questions close ambiguities.
- **Listing more than three.** Three is a limit. Teams that produce "ten questions I have" force the engineer to triage, which is the PM's job. Do the triage before the meeting.
- **Asking questions the engineer already answered in the doc's "alternatives considered" section.** Read that section first. If an alternative is already documented and dismissed, your question is "do you still agree with the dismissal under the new numbers?" — not "have you considered X?"
- **Owner line of "the team."** NIST AI RMF **GOVERN 3** is explicit: responsibilities are assigned to named roles. "The team" is the absence of accountability. Do not ship a trade-off question whose owner is nobody.
- **Measurable thing of "we should eval."** An eval is not a measurement until the eval set is named, the metric is named, and the metric has a number attached. "Recall@8 on the 500-ticket set" passes; "we should eval" does not.
- **Trade-off questions phrased as corporate risk.** "This might be risky" is not a question. Rewrite as "under what condition is this risky, who would notice, and how fast?" — that is a trade-off question. Generic risk language is PM-theater.
- **Collapsing related questions into one mega-question.** "What about the whole retrieval design?" is not a question. Split until each item has one decision, one measurable, one owner.
- **Ignoring the data-path.** When a hosted vendor is on the inference path, data-gravity is almost always a trade-off question. Teams that skip it find out the hard way (see mod-005 exercise-03 traps).
- **Asking questions that only matter after launch.** "What if we need multi-region?" is a trade-off at scale. At v1, it is a line in the roadmap, not a design-meeting item. Keep the three questions on choices that *this week's design meeting* can close.
- **Not closing the loop in writing.** If the engineer answers the question in the meeting, the doc should be updated the same day. A trade-off closed in Slack is a trade-off that reopens in three sprints.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MAP 2.3** (scientific integrity and TEVV considerations are identified and documented), **MEASURE 2.6** (performance is evaluated under conditions similar to deployment), and **GOVERN 3** (accountable responsibilities are assigned to named roles) anchor the "measurable thing" and "owner" halves of every trade-off question — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML06 AI Supply Chain Attacks** is the frame for the hosted-embedding question; **ML08 Model Skewing** is adjacent to the retrieval-poisoning considerations deferred to v1.1 — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0010 ML Supply Chain Compromise** is the tactic frame for vendor-dependency questions on the pre-inference path — https://atlas.mitre.org/

<!-- The Phoenix design doc, the specific numbers (1,536-dim embeddings, HNSW M=16 / ef_construction=200 / ef_search=64, top-k 8, chunk size 512 with 64 overlap, 1.5 s p95, 500-ticket eval set, 24 h cache TTL), the three trade-off questions, and the "cut" question list are illustrative and chosen for teaching. The AI Ticket Drafter feature line of work is a pedagogical through-line across mod-003 / mod-004 / mod-005 / mod-006 of this track. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; PMs running this exercise on a real system design doc should substitute their team's own eval set, numbers, and ownership roles. -->
