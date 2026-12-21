# Exercise 03 — Author Engineer-Agent Collaboration Norms for Your Pod

## 1. Solution overview

Coding agents (Claude Code, Cursor, Copilot, repo-scoped agents, task agents) are now inside the pod the PM runs. Engineers are using them whether or not the PM has written anything down; the question is not "should we allow agents" but "what are the norms we expect each other to follow when we do." A PM who leaves this implicit absorbs the downside (uneven PR quality, a leaked secret in a prompt log, an incident whose root cause includes "the agent generated that line and nobody read it") without the upside (faster review, more consistent patterns, a shared vocabulary).

The engineer-agent collaboration norms document is a short, pod-scoped, PM-authored (not HR-authored) artifact that names: what engineers may delegate to agents, what they must not, what the review bar is for agent-assisted PRs, how sensitive data is kept out of prompts, how incidents involving agent output are reported, and how the pod measures whether the norms are helping or hurting. It is deliberately *not* a company-wide policy (those exist upstream; link, do not duplicate), and it is deliberately *not* an engineering style guide (those exist downstream; link, do not duplicate). It sits in between: a one- to two-page artifact that fits the pod's current reality and gets re-written every two months as the agent landscape and the pod's familiarity with it shift.

The worked answer applies the norms to the **Drafter pod** — the three engineers, PM, SRE, and Support Eng Lead building the AI Ticket Drafter (running example from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 ex-01 / ex-02). The pod is deliberately a small one so the norms stay specific; the shape generalizes.

The seven sections of the norms:

1. **In-scope agent uses** — what the pod expects agents to be used for.
2. **Out-of-scope agent uses** — the shorter, more load-bearing list.
3. **Review bar** — what "I reviewed this agent-assisted PR" means.
4. **Data / secrets / IP** — what may and may not be put in prompts.
5. **Attribution** — how agent assistance is surfaced in PRs and incidents.
6. **Escalation** — how an incident whose root cause includes agent output is handled.
7. **Measurement** — how the pod decides, two months from now, whether the norms helped.

Grounding. The norms are anchored to NIST AI RMF **GOVERN 1.4** (processes for system lifecycle), **GOVERN 2.1** (roles and responsibilities), **GOVERN 4.1** (safety-first mindset), and **MANAGE 2.4** (deactivate mechanisms) — where "the system" is the human-plus-agent collaboration inside the pod, not an external product. Risk anchors in §2.4 and §2.6 use **OWASP Machine Learning Security Top 10** (**ML03** model inversion / data exfil via prompts, **ML06** supply chain, **ML09** output integrity) and **MITRE ATLAS** (**AML.T0051** LLM prompt injection, **AML.T0057** LLM data leakage). Only these three sources are authoritative; pod-level facts (pod size, agent vendor names, cadences, incident counts, measurement targets) are instructional context and must be re-sourced by any team adapting the norms.

## 2. Worked answer and implementation

### 2.1 Context — the pod and its starting posture

The Drafter pod has **six people**:

- 3 software engineers (one full-stack, one ML-leaning, one platform-leaning)
- 1 PM (the author of this document)
- 1 SRE partner, half-time
- 1 Support Eng Lead (customer owner; not writing code but reviewing PRs)

**Agent tools already in use, informally, as of document creation:**

- **Coding agents**: Claude Code (two engineers), Cursor (one engineer), GitHub Copilot in-IDE (all three).
- **Review agents**: a chat-based assistant used ad hoc for PR review notes.
- **Task agents**: none in the pod's own infrastructure yet (the Drafter is itself an agent-adjacent feature; that is the *product*, not pod tooling).

**Why norms now, not six months ago:**

- Two of the last four PRs the pod merged had hallucinated error-code names that the engineer did not catch; neither was severity-high but both were caught by the Support Eng Lead at review, late.
- One engineer accidentally pasted a customer email into an agent prompt in a terminal history that was shared to a Slack thread (not retained by the vendor, confirmed); the incident was closed as a near-miss but exposed that there is no written guardrail.
- The pod's PR review cadence has quietly dropped from a median 4 hours to a median 90 minutes since agent assistance landed; the pod does not know yet whether this is "velocity up" or "review attention down."

These three signals — a specific quality incident, a specific data incident, a specific unmeasured velocity shift — are the reason the norms exist. A norms document written without them would be a policy exercise; written with them it is a pod retrospective in the shape of a forward-looking artifact.

### 2.2 The norms document

```
──────────────────────────────────────────────────────────────────────
Drafter Pod — Engineer-Agent Collaboration Norms
Owner (PM):        <name>      First written: 2026-MM-DD
Co-signers:        all 3 engineers, SRE partner, Support Eng Lead
Review cadence:    every 2 months, or on any incident involving agent
                   output. Next review: 2027-MM-DD.
──────────────────────────────────────────────────────────────────────

1) In-scope agent uses (what we EXPECT agents to help with)

   IN-SCOPE — routine code work where review is cheap.
     - Boilerplate — test scaffolds, repetitive type signatures,
       straightforward refactors with a clear diff shape.
     - Documentation — docstrings, inline comments where WHY is
       already in the code, README updates.
     - Code reading — "explain this function," "what does this
       regex do," "trace this call graph."
     - Investigation — "why is this test flaky," "what does this
       stack trace likely mean," "are there similar patterns in
       this repo."
     - PR authoring aids — commit message suggestions, PR
       description drafts, re-formatting an existing description.
     - Eval harness helpers — scaffolding a new eval runner,
       adding items to the fixed-tag eval set, writing a judge
       prompt template (NOT: changing a scored judge).
     - Release notes — summarizing a diff for internal
       distribution.

   IN-SCOPE — specialized tasks where an agent amplifies review.
     - Security review of a PR the engineer has already read
       (as an assistant, not a replacement for the human review).
     - Refactoring a legacy module across many files where the
       engineer can describe the invariant that must hold.
     - Migration tasks (framework bump, dependency rename) with
       a known-good test suite that gates the change.

2) Out-of-scope agent uses (what agents must NOT be used for)

   OUT-OF-SCOPE — IP, compliance, legal boundaries.
     - Any prompt that contains customer PII, customer-identifying
       strings from Slack threads, or content from private
       channels.
     - Any prompt that contains production secrets, API keys,
       certificates, or environment variables we treat as
       secret.
     - Any prompt containing closed-source third-party code the
       pod has license obligations for (vendor SDKs under NDA).

   OUT-OF-SCOPE — judgment that is not the engineer's to
   delegate.
     - The pod's safety case for the Drafter itself (the
       responsible-AI mapping, mod-009 ex-01) — the mapping is
       PM-owned and co-signed; agent-generated rows are not
       acceptable artifacts.
     - The pod's incident-response judgments at the moment of
       the incident — an agent may help write the post-incident
       review afterwards, but may not steer the triage.
     - Performance-related writing about teammates (reviews,
       calibrations). Never. This is not an engineering
       boundary; it is an org boundary.

   OUT-OF-SCOPE — tasks where review is more expensive than
   writing from scratch.
     - Prompt-template changes in the Drafter's production
       system prompt. An agent-generated change to the system
       prompt that governs user-visible drafts is a layered
       failure: a tool whose behavior we care about, generated
       by another tool whose behavior we have not pinned.
     - Changes to the walk-start eval set (mod-010 ex-02 §2.2).
       The frozen eval is the measurement baseline; agents may
       propose additions to walk-additions, never changes to
       walk-start.

   OUT-OF-SCOPE — where provenance matters.
     - Direct commits (the author field on a commit is a human's
       name; agent-written code is still authored, co-signed, and
       reviewed by a human, per §5).

3) Review bar — what "I reviewed this PR" means

   STANDARD — every agent-assisted PR.
     A human reviewer (not the author) has:
     (a) read every changed line, not only the diff summary,
     (b) run the test suite locally OR confirmed CI's green
         covers every changed path,
     (c) re-read any new error-handling, any new I/O path, and
         any added prompt/context passed to an LLM at runtime,
     (d) left at least one review comment that is substantive
         — "approved, nothing to add" is permitted ONLY on PRs
         that are purely formatting / lockfile bumps / generated
         test additions,
     (e) confirmed the PR's "Agent assistance" tag (§5) matches
         what was actually used.

   HEIGHTENED — any PR that touches:
     - The Drafter's production system prompt or output format.
     - The eval harness or any scored rubric.
     - Authentication, authorization, logging, scrubbing, or
       vendor endpoint configuration.
     - The feature flag that gates the Drafter's kill switch.
     On these PRs, review is by TWO humans; neither reviewer may
     be the author. The second reviewer specifically re-reads the
     agent-assisted portions for hallucinated APIs, hallucinated
     flag names, hallucinated metrics.

   SELF-REVIEW ANTI-PATTERN.
     An engineer who has used an agent to write a PR has already
     read the diff with the agent; a second pass by the same
     engineer with the same agent on the same prompt does NOT
     count as review. Review requires a second human.

4) Data / secrets / IP — what may go into a prompt

   ALLOWED in prompts.
     - Code from the pod's own repositories.
     - Public documentation, open-source code, standards text
       (NIST, OWASP, MITRE references cited in this document).
     - Synthetic / fixture data in the repo under /fixtures/.
     - The pod's own internal docs that are not marked
       "customer" or "confidential."

   NOT ALLOWED in prompts.
     - Customer PII in any form — names, emails, phone numbers,
       account IDs, Slack thread contents from customer-reporting
       channels.
     - Any production secret: API keys, OAuth tokens, vendor
       credentials, database passwords, certificate material.
     - Internal documents marked "confidential," "legal," or
       "HR."
     - Incident post-mortems before they are published
       internally.

   PROCEDURE when sensitive data is accidentally included.
     (a) Stop the session. Do not continue the conversation to
         "ask the agent to forget it" — treat the input as
         committed to the vendor's logs for retention purposes.
     (b) Report to the PM within the hour, in the pod channel.
         No blame; the point is incident-count accuracy, not
         punishment.
     (c) The PM files a near-miss entry in the pod's incident
         log and, if the data is customer PII, notifies the AI
         Platform lead and Security partner within 24 h.
     (d) Rotate any credential that was pasted; revoke any
         session that was leaked.
     Anchor: OWASP ML03 / MITRE ATLAS AML.T0057.

   VENDOR DPA CHECK.
     Only agent tools whose DPA is confirmed by Legal appear in
     the pod's allowlist (link). Shadow tooling — a browser
     extension, a personal-plan ChatGPT tab — is out of scope
     for pod work. Engineers may use them for personal learning;
     they may not use them for code in this repo.

5) Attribution — surfacing agent assistance

   PR TAG.
     Every PR carries one of three tags in its description:
       [agent:none]      — written by hand; no agent assistance
                           at any point in the PR's code.
       [agent:assist]    — an agent helped (reading, drafting
                           tests, writing comments, boilerplate)
                           but the human composed the design and
                           wrote the non-trivial logic.
       [agent:primary]   — an agent generated the majority of
                           the changed lines; the human
                           curated, edited, and reviewed. This
                           tag is required for anything in the
                           HEIGHTENED review category.

   COMMIT MESSAGE.
     The commit message says what changed and why, in the
     engineer's own words. It does NOT include agent-generated
     promotional text (e.g., "Generated with ...") in the
     subject line. A footer line is allowed:
       Co-authored-by: <agent vendor / model pin>
     — only when the [agent:primary] tag applies.

   INCIDENT REPORTS.
     Any incident retrospective involving code or an artifact
     covered by this document names the agent-assistance level
     of the involved PRs. This is for pattern-finding, not for
     blame assignment.

   REPO POLICY LINK.
     Where the pod's norms extend a company-wide policy (e.g.,
     the company's agent-usage policy published by Legal), the
     PR tag is the pod's layer; the Legal policy is the outer
     layer. Link up, don't duplicate.

6) Escalation — incidents involving agent output

   SEVERITY LADDER.
     Sev-high — any of:
       - A hallucinated API, URL, metric, flag, or schema
         reached production and caused user-visible damage.
       - Agent-generated code bypassed a security control
         (auth, scrubbing, residency, kill switch).
       - Customer PII was placed in a vendor prompt log.

     Sev-medium — any of:
       - A hallucinated or wrong agent output was caught at
         code review but not by the author — three times in a
         rolling month across the pod.
       - An agent tool caused a production outage via unexpected
         behavior that the review bar should have caught.

     Sev-near-miss — any of:
       - Accidental sensitive data in a prompt, caught before
         or at session close, vendor retention terms confirm
         it is discardable or discarded.
       - A heightened-review PR merged with only one reviewer.

   OWNERSHIP.
     - Sev-high: SRE partner is paged; PM is paged; incident
       commander is the on-call engineer.
     - Sev-medium: PM owns the retrospective within one week.
     - Sev-near-miss: PM logs; no page; included in the
       two-month norms review (§7).

   RETROSPECTIVE SHAPE.
     Every retrospective of an incident involving agent output
     answers four questions:
       1. What was the agent's role (none / assist / primary)?
       2. Was the review bar met?
       3. If the review bar was met AND the agent still caused
          damage, what norm should change?
       4. If the review bar was NOT met, which specific
          sentence in §3 was violated and why?

   Anchor: NIST AI RMF MANAGE 2.3, MANAGE 2.4. The "deactivate"
   verb here is applied to the norm or to the tool, not only to
   the product.

7) Measurement — did the norms help?

   The pod reviews the norms every two months. The review reads
   the following signals and decides whether to keep, revise, or
   remove each of §1–§6.

   SIGNAL — quality.
     - Count of PRs where the primary reviewer left a hallucination
       finding (invented API, wrong metric name, non-existent
       flag). Trend. Not a gate.
     - Share of merged PRs with an agent tag, broken down by tag
       level. Trend.
     - Count of HEIGHTENED-category PRs merged with only one
       reviewer. Target: zero.

   SIGNAL — velocity.
     - Median PR review time, broken down by [agent:none] vs.
       [agent:assist] vs. [agent:primary]. If primary PRs are
       reviewed in a quarter the time of none PRs, review
       attention is probably down. Investigate.
     - Count of near-miss events on data/secrets. Target: 0 in
       a quarter; investigate anything above 1.

   SIGNAL — people.
     - Each engineer, at the two-month review, answers one
       question: "Was any norm in this document in your way
       this quarter? Which one and why?" If no engineer answers
       yes, the document is probably being ignored.
     - Each engineer: "Where did the agent clearly save time?"
       Catalogue the answers. Grow §1 from those.

   OUTCOME OF REVIEW.
     The two-month review produces a single page: for each norm,
     KEEP / REVISE / REMOVE, with one sentence per decision. The
     page is appended to the document's changelog.

──────────────────────────────────────────────────────────────────────
Changelog
    2026-MM-DD  1.0  Initial draft, co-signed by all 6 pod members.
──────────────────────────────────────────────────────────────────────
```

### 2.3 Why each section is here (design rationale)

| Section | What it defends against |
|---|---|
| §1 In-scope | Teams without a written in-scope list either (a) over-constrain (engineers use agents less than they safely could) or (b) under-constrain (agents are used for things reviewers cannot afford). An explicit list, grown by evidence, converges faster. |
| §2 Out-of-scope | The load-bearing section. Scope creep in AI tooling, like in AI products, is almost never named at the moment it happens. A written list means an engineer can refuse politely with a reference, not with a debate. |
| §3 Review bar | The most common pod failure is the review-bar collapse: an engineer who used an agent reads the PR with the same agent, approves, and no second human attention is applied. §3 defines "review" to require a second human and raises the bar for heightened categories. |
| §4 Data / secrets / IP | The data-incident class has a specific procedure, not a "please be careful." Procedures reduce incident-to-report latency; hopes do not. |
| §5 Attribution | Attribution is for pattern-finding (quality trends, review-attention trends), not for blame. The three-tier PR tag makes attribution cheap to add and legible on aggregation. |
| §6 Escalation | Severity ladders sort incidents into the right response bucket. Without one, severity is decided in the moment, often by the loudest voice; retrospectives then over- or under-fit. |
| §7 Measurement | A norms document that is written once and never reviewed is a norms document that is quietly ignored by week six. Two-month cadence is tight enough to catch drift, loose enough to accumulate signal. |

### 2.4 The three specific examples the document references (and why)

The norms are not abstract: the pod built them from three real incidents (§2.1). Each shows up in the document.

- **The two PRs with hallucinated error-code names** show up in §3 HEIGHTENED (the Drafter's prompt and output format get two-reviewer treatment) and in §7 measurement (count of hallucination findings as a signal). The specific failure — an invented error code the engineer did not catch — maps to **OWASP ML09 Output Integrity Attack** (same failure shape even when no attacker is in play).
- **The pasted-customer-email near-miss** shows up in §4 with a specific procedure and in §6 as a sev-near-miss anchor. The procedure names vendor retention, credential rotation, and PM notification within the hour. Anchor: **OWASP ML03 / MITRE ATLAS AML.T0057**.
- **The review-time drop from 4 h to 90 min** shows up in §7 as a velocity signal to monitor, not as a rule. The pod is deliberately *not* mandating "review takes at least 2 h"; that is a review-theatre rule. Instead, the pod watches the metric by tag level and investigates if agent-tagged PRs are reviewed in a quarter the time of hand-written PRs.

### 2.5 Writing the document — the PM's conversations (what it cost)

The norms are an artifact; the work is the conversations the PM ran to produce it. In order:

1. **With all three engineers, together, 60 minutes.** "What are you actually using agents for? What has gone wrong?" Produced the in-scope list (§1) and the three starting-signal incidents (§2.1).
2. **With each engineer individually, 20 minutes.** "Where did an agent save you time you would defend publicly? Where did one waste your time?" Produced the §1 "specialized tasks" sub-list and the §2 "review-more-expensive-than-writing" sub-list.
3. **With Security and Legal, 30 minutes.** "What is your current company-wide policy on agent use; where does ours need to fit under it; what tools are on the allowlist?" Produced §4 DPA check and §5 repo-policy link.
4. **With SRE, 20 minutes.** "What incident class involving agent output would page you; what severity would it be?" Produced §6 severity ladder.
5. **With Support Eng Lead, 20 minutes.** "You review PRs as the customer owner; what shape of change would you want flagged?" Produced §5 PR tag and the heightened review category in §3.
6. **Draft-review with the whole pod, 45 minutes.** Read §1–§7 aloud; collect objections; adjust in place; the pod co-signs. Six people on the co-sign line is the point.

Total: about four hours of calendar for the PM, spread over a fortnight. A norms document that cost less than four hours of real conversations is almost certainly a template applied without sanding.

### 2.6 Threat anchors — what the norms are defending the pod against

The norms are not abstract safety hygiene. Each threat below maps to specific sentences in the document.

| Threat | Anchor | Which section defends | Specific control |
|---|---|---|---|
| Prompt injection into an agent's context — an engineer pastes an untrusted file, the agent's response contains hostile instructions treated as code | **MITRE ATLAS AML.T0051** | §1, §2, §3 | Agents are not asked to execute instructions embedded in files they just read; heightened-review PRs are double-reviewed; prompt-template changes in production are out-of-scope |
| Data exfiltration via prompt — customer PII in a prompt's logs outlives the source data | **OWASP ML03** / **MITRE ATLAS AML.T0057** | §4 | Explicit not-allowed list; incident procedure with vendor-retention escalation; near-miss logging |
| Supply-chain surprise — vendor model silently changes behavior, agent-authored code degrades unobserved | **OWASP ML06** | §5, §7 | PR tag enables tracking by vendor + agent tier; two-month measurement cadence catches trend changes |
| Hallucination at the API / flag / metric layer reaches production | **OWASP ML09** (the shape applies even without an attacker) | §3 HEIGHTENED, §6 | Two-reviewer rule for heightened-category PRs; sev-medium ladder for repeated hallucination findings |
| Shadow tooling use (a personal-account browser extension) that bypasses the pod's safety case | operational | §4 VENDOR DPA CHECK | Allowlist-only policy; personal tools permitted for learning, not for repo work |

### 2.7 What the norms are deliberately not

The document is deliberately scoped tightly. Three near-neighbours it does *not* become:

- **Not an HR policy.** It is not written by HR, does not create a disciplinary procedure, and does not define termination-grade conduct. Those live elsewhere (company policy, link) and should.
- **Not an engineering style guide.** It does not prescribe tab width, naming conventions, test patterns, or code-architecture rules. Those live in the pod's or company's engineering docs. The norms describe *how we collaborate with agents*, not *what good code looks like*.
- **Not a tool list.** The document references the allowlist but does not enumerate it; the allowlist is a living artifact owned by AI Platform / Security, and freezing it into the norms document guarantees staleness. The norms say "only allowlist tools"; the allowlist says "which ones."

### 2.8 Lifecycle — when to re-open the norms

The norms are re-opened on any of:

- Any sev-high incident involving agent output.
- Any new agent tool entering the pod's allowlist.
- Any material change in the Drafter's autonomy level (mod-006) or responsible-AI mapping (mod-009 ex-01).
- Any new engineer joining the pod (the co-sign is part of the onboarding checklist, not a separate meeting).
- Every two months on cadence, regardless.

A norm that persists through two consecutive review cycles unchanged is either load-bearing (keep) or ornamental (remove). The review question is which.

## 3. Validation steps

1. **Co-sign test.** Confirm every pod member — engineers, PM, SRE, Support Eng Lead — has read and co-signed the document. If any person is absent from the co-sign line, the document is PM aspiration, not pod norms.
2. **"Could you refuse?" test.** Pick an in-scope and an out-of-scope item from §1–§2. Ask an engineer to describe how they would refuse (or accept) a request that fits each. If they cannot cite the document when answering, §1–§2 are not legible.
3. **Review-bar compliance check.** Sample the last 10 PRs. Confirm each carries one of the three §5 tags. Confirm HEIGHTENED-category PRs were reviewed by two humans. Any missing tag or single-reviewer HEIGHTENED PR is the first signal to fix before the norms are two months old.
4. **Data-incident dry-run.** Ask an engineer to describe what they do if they realize, mid-session, that they pasted a customer email into an agent prompt. The answer must match §4's procedure (stop, report to PM within the hour, log near-miss, rotate / notify as needed). If the answer is "delete the message," the §4 procedure is not read.
5. **Severity-ladder audit.** Pick one real incident from the pod's log and walk it up the §6 ladder. The incident should resolve to a single severity level without ambiguity. If two levels are plausible, the ladder needs a sentence.
6. **Threat-to-section round-trip.** For each threat in §2.6, confirm the controls named are actually in §1–§6. A threat whose control is "we'll be careful" fails this validation.
7. **Measurement-signal freshness.** At the two-month review, confirm each §7 signal has a number. Trends with no numbers are mood, not measurement.
8. **"In your way" question.** At the two-month review, ask every engineer the §7 "was any norm in your way?" question. If no engineer answers yes, the document is probably being ignored; investigate rather than celebrate.
9. **Norm-change rate.** After the first two reviews, count KEEP vs. REVISE vs. REMOVE decisions. An all-KEEP outcome twice is a signal the reviews are rubber-stamping; a mixed outcome is a signal the norms are tracking reality.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | In-scope list is specific to this pod | "Agents help with tasks" | 5+ named task types | Each task type has an example from the pod's real backlog |
| 2 | Out-of-scope list is at least as long as in-scope, and names org as well as technical limits | "No PII" only | 5+ explicit prohibitions covering IP, judgment, and review-cost categories | Includes a non-engineering prohibition (e.g., performance writing) |
| 3 | Review bar defines what "I reviewed" means | "Approve after reading" | 5-step standard review bar, with heightened category | Heightened category requires two humans and is enumerated by surface |
| 4 | Data / secrets / IP procedure, not just rule | "Don't paste secrets" | Allowed / not-allowed list + incident procedure | Procedure names vendor-retention, credential rotation, PM notification |
| 5 | Attribution is cheap to add and legible to aggregate | "Mention if you used an agent" | Three-tier PR tag | Tag feeds §7 measurement; commit-message policy is specific |
| 6 | Severity ladder is three or more levels | "Report incidents" | Sev-high / medium / near-miss each with examples | Each level has named owner and named response |
| 7 | Norms reference threat anchors from authoritative sources | None cited | OWASP ML / ATLAS entries cited | Each threat round-trips to a specific section's control |
| 8 | Measurement is signals, not slogans | "We will review quarterly" | 3+ named signals with directions | At least one signal has a target or trigger (e.g., zero near-miss events) |
| 9 | Review cadence and change procedure are explicit | None stated | Every-N-months cadence + incident trigger | KEEP/REVISE/REMOVE outcome format published |
| 10 | Document is co-signed by the pod | PM only | All engineers + SRE + customer owner | Co-sign part of onboarding; new members re-co-sign on arrival |

## 5. Common mistakes

- **Writing a company-wide policy under a pod-scoped name.** The document becomes a mini-legal-review and never gets into the pod's actual workflow. Link company policy; write pod-specific norms; do not duplicate.
- **Out-of-scope list shorter than in-scope list.** The norms enumerate ten blessed uses and prohibit "PII." The actual load-bearing section — what engineers may not do — is thin, and scope creep arrives the same month.
- **"Review the PR" as the review bar.** A one-line review bar leaves a self-review loophole: the author uses an agent, re-runs the agent to approve, and nothing changes in substance. The second-human rule is the specific defense.
- **Attribution tags that are hidden or expensive.** A tag only in the commit trailer, or a tag that requires a separate form, is a tag that never gets added. Three tags in the PR description, chosen in a dropdown, land in every PR.
- **Severity ladder without ownership.** The ladder lists three levels but does not say who gets paged for which. The first sev-high arrives at 2 a.m.; the on-call engineer and PM both think the other is the primary. Ownership is in the ladder, not in a sidebar.
- **Measurement signals without numbers.** "We'll watch quality trends" is not a signal; "hallucination findings per month, by reviewer, trend line" is. Signals without numbers are invitations to lose the argument at the next review.
- **Norms that never change.** All-KEEP outcomes twice in a row are a sign the review is a ritual, not a loop. A norms doc on a healthy pod should REVISE at least one item every two months for the first year.
- **Co-sign as a PM-only act.** The PM signs; nobody else is asked to. The document becomes a wall-posting, not a shared contract. Six people on the first version; new members re-co-sign on arrival.
- **Confusing agents with coworkers.** Over-attributing judgment to agents ("the agent reviewed it") or under-attributing ("it's just autocomplete") both lead to norms that miss where review is actually happening. The attribution tiers are deliberate: *assist* means a human composed the design; *primary* means a human curated. Agents do not approve, do not file, do not merge.
- **Norms as a brake instead of a guardrail.** A pod whose norms read as prohibitions on agent use will route around them. The in-scope section is important; the out-of-scope section is important; but so is the "where did the agent clearly save time" prompt in §7 that grows §1. Norms are two-sided or they are ignored.
- **Treating sev-near-miss as not-an-incident.** Pods that only log sev-high or sev-medium miss the near-miss patterns that precede incidents. The accidental-PII paste at session close is the dress rehearsal for the one that gets committed. Log it; count it; include it in the two-month review.
- **Writing norms without a precipitating incident.** Norms written from a template, without grounding in the pod's own three signals, read as policy exercises. The engineers co-sign and ignore. Write from the pod's last three agent-adjacent incidents; adjust the shape from there.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — the norms map directly to RMF sub-categories where "the system" is the pod's human-plus-agent collaboration: **GOVERN 1.4** (processes for lifecycle) anchors §7's review cadence and §2.8's re-open triggers; **GOVERN 2.1** (roles and responsibilities, lines of communication) anchors §6's named owners and the co-sign requirement; **GOVERN 4.1** (critical thinking and safety-first mindset) anchors §3's self-review anti-pattern and §4's accidental-data procedure; **MANAGE 2.3 / MANAGE 2.4** (respond to unknown risks, supersede / deactivate) anchor §6's severity ladder and the two-month KEEP/REVISE/REMOVE decision at §7 — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML03 Model Inversion Attack** anchors §4's data-in-prompts prohibitions (prompt logs as a leakage surface); **ML06 AI Supply Chain Attacks** anchors §5's attribution tagging (trend tracking by vendor / model tier is the pod's cheapest detection of silent provider change); **ML09 Output Integrity Attack** anchors §3's heightened review bar (hallucinated APIs / flags / metrics are an integrity failure whose shape matches ML09 even without an attacker) — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** anchors §1 and §2 (agents not trusted to execute instructions embedded in files they read; prompt-template changes in production are out-of-scope); **AML.T0057 LLM Data Leakage** anchors §4's incident procedure (vendor-log retention is the governing constraint, not "the message was deleted") — https://atlas.mitre.org/

<!-- The illustrative pod (Drafter pod of six people), the specific agent tools in use (Claude Code, Cursor, Copilot), the three precipitating incidents (two hallucinated-error-code PRs; one pasted-customer-email near-miss; a review-time drop from 4 h to 90 min), the two-month review cadence, the six-conversation chain in §2.5, and the specific numbers in §3 (five-step review bar), §5 (three-tier tags), §6 (three severity levels) are instructional context chosen so the norms have specific values to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 ex-01 / ex-02 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; a team adapting these norms should keep the in-scope-vs-out-of-scope-both-explicit shape, the two-human HEIGHTENED review rule, the three-tier PR-tag attribution, the near-miss logging requirement, and the two-month KEEP/REVISE/REMOVE review. Vendor names and specific pod sizes must be re-sourced per team. -->
