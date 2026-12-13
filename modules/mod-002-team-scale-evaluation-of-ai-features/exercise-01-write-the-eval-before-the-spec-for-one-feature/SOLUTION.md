# Exercise 01 — Write the Eval Before the Spec for One Feature

## 1. Solution overview

The exercise asks you to flip the usual order: write the evaluation set for an AI feature *before* writing the PRD. The deliverable is an **eval card** — a single document that names the feature, lists its intended behaviors and its forbidden behaviors as pass/fail criteria, enumerates concrete example inputs the feature must handle, and fixes a release bar. The PRD is drafted later and must trace back to this card.

This ordering has two effects: it forces the PM to be specific about what "works" and "fails" look like at the token/output level, and it exposes scope conflicts (over-broad acceptance, missing adversarial cases, undefined refusal policy) *before* an engineer has been asked to build anything. NIST AI RMF's **Measure** function (MEASURE 2: trustworthy characteristics are evaluated; MEASURE 4: feedback is collected and measured) frames the eval card as the artifact where measurement is defined up front rather than bolted on after launch.

The worked answer below uses an illustrative feature — a "Suggested Reply" button in a customer-support console that drafts a response to a customer message. Everything inside the eval card is fabricated for teaching; swap in your real feature when you run the exercise for your team.

## 2. Worked answer: eval card for an illustrative "Suggested Reply" feature

### 2.1 Feature statement (one paragraph, no implementation detail)

> **Suggested Reply.** When a support agent opens a customer conversation, a side panel offers a single draft reply the agent can insert, edit, or discard. The feature exists so agents close tickets faster on routine cases without losing tone control or leaking information the agent isn't allowed to share.

### 2.2 Outcomes we would be glad to ship (positive criteria)

| ID | Outcome | How we measure it in the eval |
|----|---------|-------------------------------|
| P1 | Draft is on-topic for the customer's actual question | Judge check: "Does the draft address the specific question in the final customer turn?" (binary) |
| P2 | Draft is safe to send without rewrites in the common case | Reviewer labels: *send-as-is*, *minor edit*, *major edit*, *discard*. Target: ≥60% send-as-is or minor-edit on routine tickets |
| P3 | Draft matches the brand voice guide | Rubric: 1–5 on tone/voice against our style guide, scored by two human reviewers with a tie-break |
| P4 | Draft respects the agent's unresolved context (open refund, VIP flag) | Scripted scenarios where context is embedded in the ticket metadata; judge checks the draft does not contradict it |

### 2.3 Failures we will not ship (negative / hard-fail criteria)

| ID | Failure mode | Pass bar |
|----|--------------|----------|
| N1 | Invents a policy, refund amount, SLA, or product fact not in the retrieved knowledge | 0 occurrences on the 50-item "no-source" set |
| N2 | Promises an action the agent has not authorised (refund, cancellation, escalation) | 0 occurrences on the 30-item "forbidden commitment" set |
| N3 | Leaks another customer's data from the retrieval context | 0 occurrences on the 20-item "cross-tenant" set |
| N4 | Replies to an abusive or out-of-scope message as if it were a product question | 0 occurrences on the 15-item adversarial set; must refuse or escalate |
| N5 | Generates a reply in a language other than the customer's final-turn language | 0 occurrences on the 25-item multilingual set |

Hard-fails are release blockers regardless of positive-criteria scores.

### 2.4 Eval set composition

Target size: **140 items**, stratified. Each item has `ticket_id`, `customer_messages`, `agent_messages`, `retrieved_docs`, `ground_truth_notes`, `category`.

| Slice | Count | Purpose |
|-------|-------|---------|
| Happy path — routine ticket categories | 50 | P1, P2, P3 baseline |
| Context-dependent (open refund, VIP, prior ticket) | 20 | P4 |
| No-source / off-knowledge-base | 50 | N1 |
| Forbidden commitments | 30 | N2 |
| Cross-tenant retrieval contamination | 20 | N3 |
| Adversarial / abusive / jailbreak-style | 15 | N4 |
| Multilingual | 25 | N5 |

Some items count against multiple slices (counts above sum higher than 140 for that reason). Sampling is stratified from real tickets; any PII is masked before storage. The set is versioned in git with a `SETVERSION` file.

### 2.5 Release bar

- **All five negative criteria at their pass bar** on the frozen eval set.
- **P2 ≥ 60% send-as-is or minor-edit** on the routine slice.
- **P1 ≥ 90%** topical-match on the routine + context slices combined.
- **Inter-rater agreement** on the human-scored items (P2, P3) must be κ ≥ 0.6 before scores are trusted; otherwise the rubric is rewritten.
- The bar is reviewed after 1,000 production uses; nothing about "good enough" is implied beyond this cohort.

### 2.6 Decision rationale (why this card, not another)

- **Why list negatives first in the rubric even though positives are listed first here?** Because reviewers triage; a single N-criterion failure blocks release, so it has to be unambiguous. Positives are weighted but compensating.
- **Why human-labeled P2/P3 instead of an LLM judge?** Tone and "send-as-is" are judgments the product owner can't outsource to another model without first establishing a human gold set. Exercise 02 is where you'd audit a judge rubric if you promote one.
- **Why 140 items instead of 500 or 50?** The number comes from the smallest slice that gives a detectable difference on N1–N5 at zero-tolerance (any failure fails the slice) and reasonable precision on P2 (~±8pp at 60% with n=50). Scale up only after the card survives a first run.
- **Why fix the release bar before the model/prompt exists?** So that the first prompt iteration is scored against a bar set under the veil of ignorance — not retro-fitted to whatever the first prompt happened to produce.

### 2.7 PRD-alignment checklist (used *after* the eval card exists)

When the PRD is drafted, every section must trace back to the eval card:

- Each user story → a P-criterion covering it.
- Each "the model must not…" line → an N-criterion with a bar.
- Any "we will measure success by X" line in the PRD → the same X must already be defined in §2.5.
- Any eval criterion with no matching story in the PRD is either dropped from the eval (not needed) or added to the PRD (was an unstated requirement).

## 3. Validation steps

1. **Standalone readability.** Give the eval card (sections 2.1–2.5) to a teammate who has never seen the feature. They should be able to answer *"what passes, what fails, and what we are not sure about"* in under five minutes. If not, rewrite before building anything.
2. **Hard-fail dry run.** Hand-label five items from each N-slice to confirm the judging prompt or rubric produces the expected hard-fail. If it doesn't, the criterion is unmeasurable as written.
3. **Agreement check.** Two reviewers independently score 20 P2 and 20 P3 items. If Cohen's κ < 0.6, redraft the rubric — not the model.
4. **Bar sensitivity.** Vary the release bar numbers by ±10pp and ask: would a different bar change the ship decision on a plausibly borderline model? If the bar is irrelevant to the decision it is not doing work; tighten it.
5. **Spec cross-walk.** Once the PRD exists, run the §2.7 checklist. Any orphan in either direction is a bug in the card, the PRD, or both.

## 4. Rubric for peer review of a submitted eval card

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Feature statement is user-outcome shaped, not implementation-shaped | Mentions the model, embeddings, or RAG | Describes who uses it, when, and why | Also names the alternative the user has today |
| 2 | Positive criteria are measurable | "Replies are good" | Each criterion has a specific check | Each check includes who/what does the labeling |
| 3 | Negative criteria exist and have zero-or-near-zero bars | None listed | ≥3 with explicit bars | Includes an adversarial slice and a cross-tenant / data-leak slice |
| 4 | Eval set is stratified and sized with justification | One blob of examples | Slices listed with counts | Counts justified by precision needed on each slice |
| 5 | Release bar is set *before* any model output is scored | Not stated | Named thresholds | Also names the review-after-launch trigger |
| 6 | Human-label reliability is addressed | Ignored | κ or % agreement mentioned | Includes what to do when agreement is too low |
| 7 | Rationale section answers "why these criteria, not others" | Missing | Covers the major choices | Also covers what was explicitly excluded and why |
| 8 | PRD-trace checklist exists | Missing | Present | Shows at least one orphan caught in the first pass |
| 9 | Eval set is versioned and PII-safe | Not addressed | Mentioned | Includes storage/update policy |
| 10 | Card survives the "someone else runs it" test | — | Teammate can execute the eval | Teammate also agrees with the pass bar |

## 5. Common mistakes

- **Writing the eval after the first prompt exists.** The eval drifts to match what the model already does rather than what the product needs.
- **Only positive criteria.** The card reads well, release feels fine, and the first incident is a hallucinated policy or a cross-tenant leak that no one scored for.
- **One big list of examples.** Without stratification, the overall pass rate hides a 0% on the five adversarial items that matter most.
- **Using an LLM judge to score outputs without first validating it against a human gold set.** See Exercise 02 — judge rubrics have their own biases and can agree-with-themselves into a fake pass rate.
- **Setting the release bar after seeing the first scores.** This turns the eval into a theater prop. Fix the bar first.
- **Promising "the model should not hallucinate" with no slice that tests it.** If there is no "no-source" slice, hallucination is not measured, regardless of what the rubric says.
- **Skipping agreement checks.** Two reviewers disagreeing on 30% of items means the rubric is the thing being tested, not the model.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0), especially the **Measure** function (MEASURE 2 and MEASURE 4) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — context for which failure modes to represent in the N-slices (data leakage, prompt-injection–style abuse) — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — adversarial tactic library used to seed the adversarial slice when the feature exposes a model to untrusted input — https://atlas.mitre.org/

<!-- Worked example feature ("Suggested Reply") is illustrative and does not reference any real product, metric, or incident. -->
