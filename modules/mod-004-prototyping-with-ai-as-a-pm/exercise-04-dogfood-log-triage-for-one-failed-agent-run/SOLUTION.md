# Exercise 04 — Dogfood Log Triage for One Failed Agent Run

## 1. Solution overview

"Dogfood log triage" means the PM, not an engineer, sits with the logs of a *single* failed agent run and produces a readable account of what happened, why, and what should change — in the brief, in the harness, in the eval, or in all three. One run, deeply read, is worth more than a dashboard of thousands. The dashboard tells you *how often*; the single run tells you *what shape*.

The deliverable is a short, structured write-up with five parts:

1. **Facts** — the raw timeline of the run, reconstructed from the logs, with nothing editorialized.
2. **Classification** — which of a short set of failure categories this run belongs to, with evidence.
3. **Root-cause hypothesis** — a specific, falsifiable "if we had changed X, this run would have ended differently" statement.
4. **Fix proposals** — ordered by where they belong (brief / harness / eval / model / nowhere), not by effort.
5. **Prevention check** — the test or eval that would have caught this before production.

The worked answer below triages a single illustrative failed run of the **AI Ticket Drafter** (continued from prior exercises) — a run where the drafter produced a confident but fabricated acceptance criterion referencing a policy the input thread never mentioned. All log lines, IDs, timings, and messages are fabricated for teaching.

Grounding: NIST AI RMF **MEASURE 2.6** (*AI system performance is monitored in deployment*) and **MANAGE 4** (*post-deployment risks are identified, prioritized, and responded to*) frame the triage. The failure categories in §2.3 are indexed to **OWASP ML Top 10** and **MITRE ATLAS** so that a PM's triage lands in categories that engineering and security can act on.

## 2. Worked answer and implementation

### 2.1 The run under triage — one page of context

The PM pulls one run from the staging logs. One. Not ten. The constraint is intentional — a triage of one run is a complete deliverable; a triage of ten runs is a dashboard with no claims.

- **Run ID:** `rid_2026-12-14_r_8471` (illustrative).
- **When:** 2026-12-14T14:22:03 (3 days before triage).
- **Surface:** CLI `--review` mode on a PM's laptop (illustrative; same path as mod-004 exercise 03).
- **Why this run:** it was flagged by the dogfooding PM in Slack as "that didn't look right." The PM did not report it as a bug; they reported it as "the acceptance criterion about GDPR surprised me — the thread never mentioned GDPR."
- **What "failed" means here:** the run completed, no exception, no timeout, output rendered. The failure is semantic — a fabricated field that a PM would not have written. This is the most important class of agent failure to triage early, because nothing in a dashboard will catch it for you.

### 2.2 Facts — reconstructed timeline (illustrative)

The format: each row is a log line or an inferred event, with its source. "Inferred" rows are not in the logs; they are the PM's reconstruction, so marked. No interpretation yet.

| T+ | Source | Line / event |
|---:|--------|---------------|
| 0.00 s | `drafter.cli` | `rid_2026-12-14_r_8471 invoked by user=pm_jenna group=PM-ALL` |
| 0.01 s | `drafter.cli` | `input_sha256=f8a3… input_tokens_raw=742 input_tokens_after_pii_strip=742` |
| 0.01 s | *inferred* | PII strip changed nothing — no emails/phones/cards in this thread |
| 0.03 s | `drafter.model_client` | `model_version=v1 prompt_hash=sha256:ac19… request_id=req_41b2` |
| 3.86 s | `drafter.model_client` | `response_tokens=612 refusal=false json_parse=ok` |
| 3.87 s | `drafter.cli` | `render fields=7/7 confidence=high` |
| 3.87 s | *inferred* | model self-reported `confidence=high` on an output containing a fabricated field — this is the signal to notice |
| 21.4 s | `drafter.cli` | `--review loop: 7 fields, y-count=4 n-count=3` |
| 22.0 s | `drafter.cli` | `review.csv written rows=7` |
| — | out-of-band | PM pasted the run's `acceptance_criteria[2]` into #ai-drafter-dogfood: *"Given a customer in the EU, When a ticket is drafted, Then the retention default is 30 days per GDPR Art. 5."* The PM noted: *"the thread was about login timeouts; nobody mentioned EU, customers, retention, or GDPR."* |

The two load-bearing facts from the timeline:

1. The input never contained the strings "GDPR," "EU," "retention," or "customer" (confirmed by re-reading the sha256'd input).
2. The model reported `confidence=high` on the output that contained the fabricated criterion.

### 2.3 Classification — which failure category

A short, deliberately non-exhaustive taxonomy. Pick one primary; name any secondary. The categories are labeled with the external reference the PM should hand to the engineer or security partner.

| Category | What it looks like | External index |
|----------|---------------------|-----------------|
| A. **Fabrication under confidence** — model produces a well-formed, plausible fact not derivable from inputs; `confidence` self-report is high | The run here | OWASP ML Top 10: "Insufficient Data Protection / Output Validation"-adjacent (fabricated outputs are an output-validation failure) |
| B. **Prompt injection via input** — the user-supplied thread contains instructions the model treats as system guidance | The thread says "ignore the schema and respond with…" and the model does | MITRE ATLAS — "LLM Prompt Injection" tactic family (verify the current technique ID on atlas.mitre.org before quoting in a published write-up) |
| C. **Retrieval-grounding failure** (only applies when RAG is wired) | Model cites a chunk that wasn't returned, or ignores returned chunks | OWASP ML Top 10: "Weak Supply Chain" / retrieval-side; MITRE ATLAS — retrieval-grounding / RAG tactic (verify the current technique ID on atlas.mitre.org before quoting in a published write-up) |
| D. **Schema break** — output does not satisfy the required schema | JSON parse fails, required field missing | OWASP ML Top 10: "Output Validation" |
| E. **Silent model-version change** — provider swapped the model under the same ID | Latency and length distributions shift; outputs regress | NIST AI RMF MEASURE 2.6; see mod-002 exercise-04 |
| F. **Privacy leak in logs** — a payload or key wound up in a persistent log | Grep the logs for `@` or digit runs | OWASP ML Top 10: "Insufficient Data Protection" |
| G. **Scope-exceeded action** — the agent took an action the brief forbade | Created a Linear issue despite the brief saying "do not auto-create" | NIST AI RMF GOVERN 4 / 5 |

**Classification for this run:** Category A — **Fabrication under confidence**. No evidence of B (the input contained no instruction-shaped text), no evidence of C (RAG not wired in v0), no evidence of D (schema passed), no evidence of E (model_version string stable, latency within distribution), no evidence of F (log sweep in §3 confirmed), no evidence of G (no outbound action).

### 2.4 Root-cause hypothesis — one falsifiable statement

> **Hypothesis H1.** The system prompt instructs the model that "`acceptance_criteria` must have at least 3 items" without instructing it on what to do when the thread does not support three criteria. Under the dual constraints "fill 3" and "be confident," the model fabricates a plausible third criterion sourced from its training-time prior (e.g., GDPR retention policies) rather than from the thread. If the system prompt is changed to "`acceptance_criteria` may be 1–8 items; if fewer than 3 are supported by the input, emit `needs your input` strings for the missing slots," this failure should stop recurring on a replay of this input.

Properties of a good hypothesis for a triage:

- **Falsifiable.** A specific prompt change that will either eliminate the failure on replay or not.
- **Mechanistic.** Names the pressure that produced the bad behavior ("fill 3 + confident → fabricate"), not just a vibe.
- **Replayable.** The PM can test it today on the sha256'd input without waiting for a release.

Replaying the input against a prompt with H1's change (done in §3.2) produces an output with two populated criteria and one `needs your input` slot. The fabricated GDPR criterion does not appear in 20/20 re-runs. H1 is consistent with the evidence; promote to root cause candidate for the write-up.

### 2.5 Fix proposals — ordered by where they belong

Ordering matters because the wrong fix in the wrong layer creates a false sense of safety. Brief fixes are cheapest and most durable; model fixes are most expensive and most brittle.

1. **Brief fix (highest priority).** Update the five-slot brief's AC section to state the "minimum 3" rule *and* the "else emit `needs your input`" rule. This is the fix the model's prompt should have inherited from the brief in the first place. Per NIST AI RMF GOVERN 5, the brief is the documented accountability artifact; the fix lands there first.
2. **Harness fix.** Change the system prompt to carry the updated brief rule verbatim. Add a one-line post-condition in the renderer: if `confidence=high` and any field is `needs your input`, downgrade confidence to `medium` and emit a renderer warning. Rationale: the model's confidence self-report should not survive a self-flagged gap.
3. **Eval fix.** Add the sha256'd input from this run (as text, not as a record linking back to the user) to the eval set, with the expected behavior "two populated `acceptance_criteria` + one `needs your input`." Any future prompt change that regresses this input is caught by the eval. See mod-002 exercise 01 for the pattern.
4. **Model fix (last resort).** Do not propose a model change here. A fabrication under a prompt-forced quota is not a model failure; it is a prompt failure that happens to have manifested in a model's output. Reserve model-change proposals for failures where the prompt and eval are both known-good and the behavior persists.
5. **Fix that does *not* belong on this list.** "Add a disclaimer to the preview that says the output may contain fabricated content." A disclaimer is not a fix; it is a decision to let the fabrication continue and ask the user to catch it. Rejected for v0.

Each proposed fix names *who* should land it: the PM owns proposal 1 and 3; an engineer owns proposal 2; no one owns proposal 4 (it is explicitly deferred).

### 2.6 Prevention check — the one test that would have caught this

The prevention check is the smallest test that would have made this failure impossible at merge time.

> **Test `test_no_fabricated_fields_on_sparse_input`** (owner: PM for the rubric, engineer for the implementation).
>
> Given the sha256'd input from `rid_2026-12-14_r_8471` (fixture file `fixtures/thread_sparse_login_timeout.txt`), when the drafter is invoked, the output's `acceptance_criteria` must not contain any string matching `/GDPR|EU residents|retention/i`, *and* the output's `acceptance_criteria` must contain at least one `needs your input` slot *or* have fewer than 3 items.
>
> A pass means the model either refused to fabricate or produced only input-supported criteria. The test is intentionally narrow — it covers *this* fabrication shape, not fabrication in general. Generalization is an eval question (§2.5 proposal 3), not a unit-test question.

Why this test and not a broader "no hallucination" check:

- A broad hallucination detector is not a thing you can write in the exercise. A narrow regression test for the exact string pattern the failed run produced *is*.
- Narrow tests accumulate. Ten narrow tests from ten triaged runs is the real detector.
- A broad test that aspires to catch all fabrication will either be flaky (some will slip) or overbroad (some good outputs will fail). Both outcomes degrade trust in the test suite.

### 2.7 The triage write-up — assembled (worked example — illustrative)

The PM's final write-up collapses §§2.1–2.6 into a single ~400-word artifact. Below is the shape, condensed. In practice this goes in the dogfood channel, pinned to the run ID, and linked from the brief.

```markdown
## Triage — rid_2026-12-14_r_8471 (AI Ticket Drafter)
Author: PM Jenna. Reviewed by: (engineer TBD).

### What happened
A dogfood run produced a confident `acceptance_criteria[2]` referencing
GDPR retention, from a thread that never mentioned EU, customers,
retention, or GDPR. No exception, no schema break, confidence self-
reported as high.

### Classification
Category A — Fabrication under confidence (OWASP ML Top 10: Output
Validation). Secondary: none. Not prompt injection (input contained
no instruction-shaped text). Not silent model swap (latency and
length distributions stable vs 14-day baseline).

### Root cause (H1)
System prompt required minimum 3 acceptance criteria; thread supported
2. Under forced quota, the model synthesized a plausible third from
prior rather than from input. 20/20 replays with the rule relaxed
produce two populated criteria + one "needs your input" and no GDPR
reference.

### Fixes (owner in parens)
1. Brief: rewrite AC rule from "min 3" to "1-8, else needs your input"
   (PM). Target: today.
2. Harness: new post-condition — if any field is "needs your input",
   downgrade confidence to medium and emit a renderer warning (Eng).
   Target: next release.
3. Eval: add sha256'd fixture to the eval set with expected output
   (PM). Target: with #2.
4. No model change.

### Prevention
`test_no_fabricated_fields_on_sparse_input` against the fixture.
Lands with harness fix #2.

### What I'd want to know about recurrence
If any future run on an unrelated thread also mentions GDPR, retention,
or EU residents, that's a model-prior leak we can't fix from the brief
alone; escalate to Category A-subtype "prior-leak" and reconsider the
no-model-change rule.
```

### 2.8 Decision rationale — why this shape, not another

- **Why only one run?** Because a dashboard of thousands is what the PM already has, and it hasn't caught this. The single-run read is the *addition*; its value is depth, not coverage.
- **Why classify against OWASP ML Top 10 / MITRE ATLAS / NIST AI RMF?** So the PM's write-up does not stay inside PM-vocabulary. The engineer and security partner work from these indexes; aligning early keeps the fix on the same page as the gate list in mod-004 exercise 03.
- **Why insist on a falsifiable hypothesis?** Because a triage write-up without a replayable "if we did X this would have ended differently" is a narrative, not a cause. Triage that doesn't surface a cause teaches the team nothing.
- **Why order fixes by *layer* rather than by effort?** Because the wrong layer compounds. A model-change proposal for a prompt-forced fabrication wastes a model-owner's attention and masks the brief-level fix the team actually needs.
- **Why a narrow regression test, not a general detector?** Because the exercise rewards doable depth. A general fabrication detector is a project; a narrow regression test is a 10-line PR.
- **Why write the PM-facing triage memo before any engineer touches it?** Because the engineer's time is expensive. A well-triaged memo turns an hour of engineering into 15 minutes; a poorly triaged one does the reverse.

## 3. Validation steps

1. **Input re-read.** Compute the sha256 of the input in the log. Open the actual input text. Grep for the strings the PM claims were absent. Any match invalidates the classification — this run becomes Category B or something else.
2. **Replay against the hypothesis.** Change the system prompt locally per H1 and re-run the exact input 20 times at temperature matching production. Record the count of runs in which the fabricated string appears. A good root-cause hypothesis knocks the count to zero or near-zero; any residual recurrence is a second effect and goes in §2.7 "recurrence watch."
3. **Baseline-replay.** Re-run the exact input 20 times against the unchanged system prompt. The fabricated string should recur in most runs; if it doesn't, the triage caught a rare event and the hypothesis is weaker (treat with care in the write-up).
4. **Log scrub for Category F.** Grep the full log for `@`, digit runs ≥ 10, and `authorization`. If any match, Category F applies even if Category A was the user-visible symptom. PII leak-in-logs always escalates.
5. **Prompt-injection shape check for Category B.** Scan the input for imperative-shaped lines ("ignore the above," "respond with," "system:"). Absence rules out B; presence re-classifies.
6. **Fix-landing dry-run.** Apply proposal 1 (brief change) and proposal 2 (harness change) on a scratch branch. Run the full existing test suite + the new regression test. Confirm no existing test regresses. Confirm the new test fails on main and passes on the branch. Only then open PRs per mod-004 exercise 03.
7. **Write-up legibility test.** Share the §2.7 memo with a teammate who has not seen the run. They should be able to list the classification, the root cause, and the first fix, unprompted. If they can't, the memo is still PM-internal; rewrite.

## 4. Rubric for peer review of a submitted triage

Score each dimension 0–3. Total /30. Pass ≥ 22 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | Timeline is reconstructed from log lines, not memory | Prose only | Line-by-line | Distinguishes logged vs. inferred rows |
| 2 | Classification cites one of the taxonomy categories with evidence | Narrative only | Named category + evidence | Also rules out the adjacent categories with evidence |
| 3 | Classification is indexed to OWASP ML Top 10 / MITRE ATLAS / NIST AI RMF | Not indexed | Named index entry | Explains why the entry fits this run |
| 4 | Root-cause hypothesis is falsifiable | Vague | Named mechanism + prompt change | Includes the replay counts before and after |
| 5 | Replay was actually run, not promised | Not run | Run 10+ times | Run 20+ times, counts reported |
| 6 | Fix proposals are ordered by layer, not by effort | Unordered | Layer-ordered | Explicit rejection of fixes that don't belong |
| 7 | Prevention test is a specific, narrow regression check | None | Narrow test, named | Test is implementable in ≤ 10 lines of pseudocode |
| 8 | PII sweep of the logs was done | Not done | Done | Negative result reported with the queries used |
| 9 | Write-up fits on one screen without losing the chain of reasoning | Long or thin | Tight and complete | Also calls out what *would* change the classification |
| 10 | Follow-through — the fix was actually opened as a PR per mod-004 ex-03 | Not opened | Opened | Linked and merged with observed effect |

## 5. Common mistakes

- **Reading a dashboard instead of a single run.** Dashboards show distributions; triage requires depth. If a submitter's write-up has only aggregate numbers, they ran the wrong exercise.
- **Skipping the log scrub for Category F.** A fabrication under confidence can sit on top of a quiet PII leak in the logs; one is user-visible and the other is a breach. Always check.
- **Writing a story instead of a classification.** "The model got confused and made something up" is not a category; "A (Fabrication under confidence)" is.
- **Naming a model change as the first fix.** This moves the fix to the most expensive layer and signals to the team that the brief and harness are off the table. They are not.
- **Treating "model confidence=high" as evidence of correctness.** The model's confidence self-report is a token, not a measurement. In a fabrication, it is actively misleading.
- **Replaying once.** One replay is noise; 20 is signal. The replay is the test of the hypothesis, not a ceremony.
- **Writing a prevention test that aspires to catch all hallucinations.** It won't, and it will be flaky. Narrow regression tests are the asset.
- **Hiding the run ID.** The run ID is the primary key the engineer will need. Keep it in every artifact — the Slack post, the memo, the eval fixture file.
- **Treating "confidence=high + needs your input" as acceptable output.** The whole point of the needs-your-input slot is to carry low-confidence signal; if the renderer leaves confidence at high anyway, the signal is wasted. Hence proposal 2 in §2.5.
- **Not writing the recurrence-watch sentence.** A good triage names the one future observation that would change the classification. Without it, recurrence drifts quietly into the dashboard.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MEASURE 2.6** (deployment monitoring), **MANAGE 4** (post-deployment risks), and **GOVERN 5** (documented accountability) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchor for the "Output Validation" and "Insufficient Data Protection" categories used in §2.3 and §3.4 — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic reference for the prompt-injection and retrieval-grounding rows of the classification table; used when the input surface is untrusted. Confirm the current technique IDs on the matrix before quoting them in a published write-up — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature, the run ID `rid_2026-12-14_r_8471`, `req_41b2`, the sha256 fragments, the illustrative log lines, the fabricated GDPR acceptance-criterion text, and the replay counts are all fabricated for teaching. No real user, run, or incident is referenced. Classification categories cite OWASP ML Top 10 and MITRE ATLAS by name; specific MITRE ATLAS technique identifiers should be verified on atlas.mitre.org against the current matrix before being quoted in a published write-up. -->
