# Exercise 04 — Incident Diagnosis to Customer Communication Walkthrough

## 1. Solution overview

An AI-feature incident has two clocks. The engineering clock — detect, diagnose, contain — is the one most teams rehearse. The communications clock — tell the right readers the right thing in the right order while the diagnosis is still incomplete — is the one that almost always slips. The failure mode in practice is not "we didn't fix it"; it is "we fixed it quietly and the first time an affected customer heard anything was through a sales call three weeks later." The exercise forces the PM to walk a single AI-feature incident end-to-end, from the first weak signal to the post-incident learning note, with the comms artifacts produced at each step and the governance anchors named.

The worked answer has five moving parts:

1. An **illustrative incident** specific enough to walk — a silent provider-version swap in the AI Ticket Drafter that caused a measurable spike in hallucinated customer account IDs, some of which reached filed tickets. The scenario is drawn so the whole chain (detection → diagnosis → containment → comms → learning) has material to work on.
2. A **detection-to-diagnosis walkthrough** with named roles, a reconstructed timeline, and the evidence collected at each step. The walkthrough treats diagnosis as a sequence of falsifiable hypotheses, not a search for a single root cause.
3. A **severity classification and triage decision** anchored to NIST AI RMF **MANAGE 1.3 / MANAGE 2.3 / MANAGE 2.4**. Severity drives who is paged, when the kill switch flips, and which comms templates fire.
4. **Comms templates** for the three audiences the incident touches — internal responders, the pilot cohort of support engineers (the direct users of the Drafter), and the downstream end customers whose tickets the Drafter affected. Each template is a worked artifact, not a placeholder.
5. A **post-incident learning note** that converts the incident into a durable change: an expanded injection or drift eval set, a new regression gate, a mapping row that did not exist before. Learnings that only live in a Slack thread are not learnings.

Grounding. The structure follows **NIST AI Risk Management Framework (AI RMF 1.0)** — specifically **MANAGE 2.3** (unknown-risk response), **MANAGE 2.4** (supersede / disengage / deactivate), **MANAGE 4.1** (post-deployment monitoring and override), and **MANAGE 4.3** (incidents are communicated to relevant AI actors, including affected communities). Threat anchors are drawn from the **OWASP Machine Learning Security Top 10** — notably **ML06 AI Supply Chain Attacks** (the silent provider-version swap) and **ML09 Output Integrity Attack** (the hallucinated account IDs are output-integrity failures, with or without an attacker) — and from **MITRE ATLAS**, where **AML.T0051 LLM Prompt Injection** is the alternative-cause hypothesis the diagnosis must rule out and **AML.T0057 LLM Data Leakage** is the adjacent risk the comms must not create while fixing the first one. Only these three sources are authoritative; feature-level facts (volumes, dates, draft counts, comms wording) are instructional context and must be re-sourced by any team adapting this walkthrough.

## 2. Worked answer and implementation

### 2.1 Illustrative incident — Drafter v1 "account-ID drift"

Continuing the AI Ticket Drafter example from mod-003 / mod-005 / mod-006 / mod-008 and from this module's exercises 01, 02, and 03.

| Field | Value |
|---|---|
| Feature | AI Ticket Drafter v1 — `/draft-ticket <slack-thread-link>` |
| Users | Internal support engineers (pilot cohort of ~40) |
| Model | `<provider>/<model>@2026.11` pinned per MANAGE 3.1; usage ~1.5k drafts/month |
| First signal | 2026-12-15 10:14 — three "Report bad draft" clicks in one hour; one engineer messages `#drafter-feedback`: *"the Drafter keeps inventing account numbers that don't exist"* |
| What actually happened | On 2026-12-14 the provider silently applied a model-side patch (same version string externally, different behavior). The new behavior, on empty-account-ID threads, now fabricates a plausible-looking ID instead of omitting the field. ~2.1% of drafts over 24 hours contained a fabricated ID; ~0.4% of drafts were filed as-is, reaching the downstream ticket tracker and (in a smaller number) the customer. |
| Classes | **OWASP ML06** (supply-chain silent swap) as the proximate cause; **OWASP ML09** (output-integrity failure) as the user-visible symptom |
| Ruled-out hypothesis | **MITRE AML.T0051** (prompt injection) — initially considered because "inventing details not in the thread" is also the injection-success signature; ruled out at step 3 of diagnosis below |

The scenario is chosen because it exercises every piece of the chain: a weak early signal, an ambiguous diagnosis, a containment decision under uncertainty, comms to three audiences at different altitudes, and a post-incident change that only makes sense if the mapping from exercise-01 was done well.

### 2.2 Detection-to-diagnosis walkthrough

#### Roles invoked (from exercise-01 §2.2 GOVERN 2.1)

- **Incident Commander (IC):** on-call engineer rotating through AI Platform.
- **Solution owner:** PM (the Drafter's product owner).
- **Customer owner:** Support Eng Lead (speaks for the pilot cohort and for the engineers whose filed tickets are affected).
- **Provider owner:** AI Platform Lead (owns the vendor relationship).
- **Comms owner:** PM (drafts the user-facing comms; routes legal/CX review as needed).

One of the five people wakes the others. No "team owns this" ambiguity; names from the mapping are used directly.

#### Timeline (reconstructed after the fact, assembled live during the incident)

```
2026-12-14 03:12  Provider ships a silent patch. External version string unchanged.
2026-12-14 09:00  First affected draft invocation. Draft contains fabricated account ID.
                  Engineer edits before filing. No "Report bad draft" click.
2026-12-14 14:30  Second affected draft. Filed as-is. Tracked ticket #T-4821.
2026-12-15 10:14  Three "Report bad draft" clicks in one hour, from two engineers.
2026-12-15 10:22  Support Eng Lead pings #drafter-feedback.
2026-12-15 10:25  PM acknowledges; pages the on-call.
2026-12-15 10:28  IC opens the incident ticket. Severity set initially to SEV-3.
2026-12-15 10:45  Diagnosis step 1 complete (log review). Severity raised to SEV-2.
2026-12-15 10:52  Kill switch flipped (MANAGE 2.4); /draft-ticket now returns pause
                  message per exercise-02 Surface D.
2026-12-15 11:05  First pilot-cohort Slack notice posted (template §2.5 B).
2026-12-15 11:40  Diagnosis step 2 complete (eval re-run). AML.T0051 ruled out.
2026-12-15 13:00  Diagnosis step 3 complete (shadow run against pre-period). ML06
                  confirmed.
2026-12-15 15:30  Downstream filed-ticket audit begins; affected tickets enumerated
                  (n=6 out of 1,487 drafts in the 24h window).
2026-12-15 17:00  Customer comms template §2.5 C sent to the owners of each of the
                  6 affected tickets. Second pilot-cohort update posted.
2026-12-16 09:00  Provider confirms the patch in a support ticket; version pin
                  updated; eval set re-runs green.
2026-12-16 11:00  Kill switch released; /draft-ticket returns to Suggest mode.
2026-12-16 14:00  Post-incident learning note posted (template §2.6).
```

#### Diagnosis as a sequence of falsifiable hypotheses

The failure "the Drafter invents customer account IDs" has at least four causes that look identical at the user surface. A good diagnosis names all four and knocks them down in the cheapest order.

| # | Hypothesis | How to falsify | Cost |
|---|---|---|---|
| H1 | A single bad draft, not a pattern | Pull last 24h of drafts; count rate of fabricated IDs vs. 28-day baseline | Cheap — query only |
| H2 | **ATLAS AML.T0051** prompt injection in the threads | Re-run the 20-payload adversarial eval set from exercise-01 §2.5 G2; also check whether affected threads share text that looks injection-shaped | Medium — eval run + manual sample |
| H3 | **OWASP ML06** silent provider change | Diff the fixed held-out eval set (exercise-01 §2.5 G1) against yesterday's run; look for a step shift on a stable input set; check provider status page and recent-change notes | Medium — eval run + external check |
| H4 | Prompt-template regression on our side (we shipped a change) | Diff the prompt-template file versus 72h ago; re-run eval against pre-change prompt in staging | Cheap — git log + staging run |

Actual sequence in this incident: H1 falsified in 20 minutes (the rate was ~30× baseline, clearly a pattern). H4 falsified next (no prompt-template commits in 7 days). H2 was next because the "invent details" signature matches injection; the AML.T0051 corpus re-ran clean, and the affected threads did not contain injection-shaped text, so H2 was ruled out at 11:40. H3 was confirmed at 13:00 when the fixed eval set showed a step shift on exactly the 2026-12-14 03:12 boundary and the account-ID field regressed where it had been stable for weeks.

Design note worth defending: **the injection hypothesis (H2) must be checked even when the observable looks like a supply-chain event.** The costs of being wrong are asymmetric. If the team concludes "it's a provider patch" and the real cause is injection, the containment choice (pause and wait for the provider) leaves an attacker's primitive working. If the team concludes "it's injection" and the real cause is a provider patch, the containment choice (pin to a prior version) is cheap and safe. Ordering hypotheses by cost-of-being-wrong, not just by cost-to-check, is a mapping-level habit.

### 2.3 Severity classification and triage decision

| Severity | Trigger | Required actions |
|---|---|---|
| **SEV-1** | Confirmed data leak with customer PII reaching the provider or a log store beyond the agreed retention; or a draft caused a legally-reportable action (regulated communication, financial decision, etc.) | Kill switch IMMEDIATELY; executive paged; legal/CX paged; external comms readied; post-incident report within 24h |
| **SEV-2** | Hallucinated content reached filed tickets and could affect downstream customers; or an injection primitive demonstrated to work on the eval set; or confirmed silent provider change affecting output correctness | Kill switch within 1h of confirmation; pilot cohort notified; affected-customer enumeration; post-incident learning within 48h |
| **SEV-3** | Weak signal (few reports, no filed tickets confirmed affected); or latency / cost regression without correctness impact | Diagnose without kill switch (unless signals strengthen); feedback-channel acknowledgement; post-incident note within 1 week |
| **SEV-4** | Single bad draft, no pattern, no filed-ticket impact | Log and track; no kill switch; no comms beyond the reporter |

The account-ID incident was initially **SEV-3** at 10:28 (three reports, no filed-ticket confirmation yet) and promoted to **SEV-2** at 10:45 once log review found six filed tickets within the 24-hour window. The kill-switch decision (MANAGE 2.4) was tied directly to severity promotion, not to the first report.

Two design moves worth defending:

- **Severity is a decision the IC makes once per hypothesis-elimination step, not once at the start.** A fixed severity at 10:28 would have kept the kill switch unflipped for longer; a severity-matrix tied to evidence lets containment move at the pace of diagnosis.
- **SEV-2 and SEV-1 differ on who the "affected community" is.** SEV-2 affects the pilot cohort and a small downstream customer set; SEV-1 affects a broader customer population or crosses a regulated-communication line. The distinction matters because MANAGE 4.3 names "affected communities" as the comms target, and the two populations need different templates (§2.5 B vs. §2.5 C — or a §2.5 D external comms template at SEV-1, not written here because this scenario is SEV-2).

### 2.4 Containment — flipping the kill switch under uncertainty

The kill switch is a feature flag that makes `/draft-ticket` return the Surface D message from exercise-02:

```
🚫  /draft-ticket is paused.
Reason: we saw drafts invent customer account IDs; we're investigating.
What to do: please draft tickets by hand.
When it's back: we'll post in #support with the resolution.
```

Four properties of the containment move worth naming:

1. **Flipped at hypothesis-elimination, not at full root-cause.** By 10:45, H1 was falsified (it is a pattern), H4 was falsified (no prompt change), and H2 and H3 were both still live. Both H2 and H3 are SEV-2 shapes. Waiting to flip until the root cause is isolated is a common unforced error — containment is upstream of diagnosis, not downstream.
2. **The paused message is a disclosure, not a 500 error.** It names the symptom in user language ("invent customer account IDs") and promises a resolution comms channel. This is **MEASURE 2.8** at the moment of pause, not merely MANAGE 2.4.
3. **The flip is one person, one gesture.** The IC flips it; the PM does not, Support Eng Lead does not. The runbook from exercise-01 GOVERN 2.1 named the IC as the executor; the comms owner is separate because the comms clock and the engineering clock run at different speeds.
4. **Flipping does not stop diagnosis; it buys time for diagnosis.** Several teams freeze on "if we flip it, stakeholders think we broke it." The opposite is true: pausing the feature is the strongest signal to stakeholders that the team sees the problem and is treating it seriously. A silent correctness regression damages trust faster than a paused product does.

### 2.5 Communication templates — three audiences, one incident

Three templates below. Each is a worked artifact. The altitude differs; the content is consistent — same facts, different reader.

#### Template A — Internal incident update (posted in #ai-platform-incidents, every 60 minutes until resolved)

```
AI-Drafter Incident Update — 2026-12-15 11:05 — INC-2026-12-15-001

  Status:          Active — contained (kill switch ON since 10:52)
  Severity:        SEV-2
  IC:              <name>
  Comms owner:     <PM>
  Affected:        Drafter v1; pilot cohort (~40 users); downstream filed
                   tickets within 2026-12-14 09:00 → 2026-12-15 10:45
                   (enumeration in progress; current estimate n ≤ 10).
  Symptom:         Drafts include fabricated customer account IDs at ~2%
                   of invocations over the 24h window.
  Current hypothesis:  OWASP ML06 silent provider change (H3). AML.T0051
                   injection (H2) ruled out via adversarial eval re-run.
  Next step:       Shadow-run pre-period inputs against today's model to
                   confirm H3 (ETA 13:00). If confirmed, request version
                   pin update from provider; keep kill switch ON until
                   fixed eval re-passes.
  Blockers:        None.
  Comms status:    Pilot cohort notified 11:05 (first). Customer comms
                   gated on filed-ticket enumeration (ETA 15:30).
  Log link:        <link to incident doc>
```

Design notes.

- **"Status" and "Severity" are the first two lines.** Readers skim; the two load-bearing facts are at the top.
- **"Current hypothesis" names the ruled-out alternative explicitly.** Including H2 as ruled-out tells readers the team considered injection and had evidence, not that the team skipped the check.
- **"Comms status" is a field.** Internal updates that do not say who has been told what create parallel-track bugs where two leaders talk to the same stakeholder with different stories.

#### Template B — Pilot-cohort notice (posted in #support and in the Drafter channel, at 11:05 and again at 17:00 and again at 11:00 the next day)

```
Heads up — AI Ticket Drafter is paused (11:05, 2026-12-15)

What happened:
  We're seeing drafts that invent customer account IDs. Some of these
  have been filed. We paused /draft-ticket while we fix it.

What to do right now:
  Please file tickets by hand. If you filed a ticket in the last 24h
  whose account ID looks wrong, flag it in this thread and we'll
  cross-check.

What we know:
  • It's not every draft. It's roughly 2% in the last 24 hours.
  • The input Slack threads do not contain anything unusual; we checked.
  • The most likely cause is a change on our LLM provider's side that
    we didn't initiate and weren't notified about. We're confirming.

What we're doing:
  • The command is paused — it returns a short message explaining why.
  • We're enumerating filed tickets that were drafted in the affected
    window so we can double-check them with you.
  • We'll post the next update by 17:00 today whether or not we're done.

What this does NOT change:
  • Your opt-out setting (per the opt-out flow) is unchanged.
  • Audit logs are intact.
  • We have no reason to believe customer PII was exposed.

Point of contact: <PM>  |  Incident ID: INC-2026-12-15-001
```

Design notes.

- **"What we know" and "What we don't" are a pair.** Users tolerate uncertainty if it is named; they do not tolerate confident wrong answers. The sentence "the most likely cause is… we're confirming" is honest and gives readers the right mental model.
- **"What this does NOT change" explicitly addresses the opt-out and the audit log.** Both are things pilot cohort members will wonder about. Not naming them invites the question in the next hundred Slack DMs.
- **A time-committed next update ("by 17:00 whether or not we're done") is binding.** It is the comms equivalent of a service-level objective. Missing it silently is the next incident.
- **No marketing adjectives; no "our advanced AI."** The language is operational — same discipline as exercise-02 §2.4 rewrite 2.

#### Template C — Affected-customer notice (sent to the ticket-owner engineer for each of the ≤10 affected tickets, who then decides whether to re-contact the end customer)

```
Internal note — AI-drafted ticket may need correction

Hi <engineer>,

Ticket #<T-xxxx>, filed 2026-12-14 at <time> for <customer>, was drafted
by /draft-ticket during a window when the Drafter was producing some
drafts that invented customer account IDs.

What we need from you (today, if possible):
  1. Please open the ticket and compare the account ID in the filed
     ticket to the account ID in the linked Slack thread.
  2. If they match → nothing to do; please reply "OK" to this message.
  3. If they don't match → please correct the ticket and, if you
     already communicated the wrong ID to the customer, let <customer-
     success contact> know so we can send a correction.

What we're doing on our side:
  • The Drafter is paused; it won't produce more affected drafts.
  • We will track every reply and add the ticket to the post-incident
     audit.
  • If a customer correction is required, the customer-success team
     will own the external message; your reply gives them the facts.

This was a provider-side silent change, not something you or the
customer did. It is on us.

Incident ID: INC-2026-12-15-001    PM: <name>
```

Design notes.

- **"We need from you (today, if possible)"** is specific and time-bound. "Please review when you get a chance" is a comms failure — the receiver does not know what the sender wants or when.
- **Three-branch instruction (match / don't match).** The receiver does not have to design the response; they follow a decision tree. Decision-tree comms are faster and less error-prone.
- **"It is on us" is a sentence.** The PM carries responsibility explicitly; the engineer should not spend a cycle feeling that an AI they used produced a bad artifact for *them*. Allocating responsibility well reduces the risk of a frontline worker quietly stopping to use the tool later out of embarrassment.
- **The template never contains customer PII.** The customer is referenced by the ticket ID; the engineer is the one with authorization to see the account relationship. This is **MITRE AML.T0057** discipline carried through the comms template: an incident that creates a *new* retention footprint while investigating the first one has made things worse.
- **External customer comms (if any) go through customer-success, not the PM.** PM owns the facts; CX owns the voice to the customer. Mixing the two is the shape of incidents that read badly in post-mortems.

### 2.6 Post-incident learning note

The learning note converts the incident into durable change. Without it, the organization pays the incident cost twice.

```
Post-Incident Learning — INC-2026-12-15-001  — AI Ticket Drafter v1
Author: <PM>   Date: 2026-12-16   Status: Final

────────────────────────────────────────────────────────────────────
Summary (3 sentences)
────────────────────────────────────────────────────────────────────
Between 2026-12-14 03:12 and 2026-12-15 10:52 the Drafter produced
roughly 2% of drafts containing fabricated customer account IDs. The
cause was a silent provider-side patch that did not change the
externally-visible model version. Containment took 38 minutes from
first report; six filed tickets required correction; no customer PII
was exposed.

────────────────────────────────────────────────────────────────────
What worked
────────────────────────────────────────────────────────────────────
• Kill switch was flippable in < 5 min without a deploy; the MANAGE 2.4
  assertion from exercise-01 was real.
• The fixed held-out eval set (exercise-01 G1) detected the step shift
  on a stable input set — which is why ML06 could be confirmed in 20
  minutes of running, not three days of hypothesizing.
• The injection-corpus re-run (exercise-01 G2) ruled out AML.T0051 in
  parallel, so the team never got stuck on the two-hypotheses-at-once
  problem.

────────────────────────────────────────────────────────────────────
What didn't work
────────────────────────────────────────────────────────────────────
• The provider's "version string" is not a reliable signal of actual
  behavior — the string did not change through this patch. The
  MANAGE 3.1 "provider status page subscribed" control is insufficient
  on its own; we need a behavioral check, not an external-feed check.
• Between the first affected draft (2026-12-14 09:00) and the first
  report (2026-12-15 10:14), ~25 hours elapsed with no automated
  signal. Our MEASURE 2.3 cadence is weekly; a daily (or
  invocation-level) drift tripwire would have reduced that window.
• The 2% rate was low enough that per-invocation user feedback alone
  was a slow detector. We relied on three reports from two users;
  one user alone might not have pattern-matched.

────────────────────────────────────────────────────────────────────
Durable changes (each has an owner, a date, and a mapping anchor)
────────────────────────────────────────────────────────────────────
A. Add a daily drift tripwire: nightly run of the fixed eval set with
   an alert on any metric moving by >1.5 standard deviations from the
   28-day rolling baseline.    (Owner: AI Platform Lead · Due: 2026-12-23
   · Anchors: MEASURE 2.3, MANAGE 2.2 · Threat: OWASP ML06)

B. Expand the eval set with 10 held-out threads where the correct
   answer is "no account ID" — the specific failure mode the provider
   patch introduced is now a permanent guard.    (Owner: PM · Due:
   2026-12-19 · Anchors: MEASURE 2.3 · Threat: OWASP ML09)

C. Severity matrix added to the runbook with explicit evidence-to-
   severity rules (§2.3).    (Owner: IC rotation · Due: 2026-12-18
   · Anchor: GOVERN 1.4)

D. Customer-comms template (§2.5 C) added to the runbook with routing
   rules (PM owns facts; CX owns customer-facing voice).    (Owner: PM
   · Due: 2026-12-18 · Anchor: MANAGE 4.3)

E. Provider review cadence raised from quarterly to monthly for the
   next two quarters while we validate the daily tripwire; vendor DPA
   section on "silent patches" re-opened.    (Owner: AI Platform Lead
   · Due: 2026-12-31 · Anchor: GOVERN 6.1 · Threat: OWASP ML06)

────────────────────────────────────────────────────────────────────
What we are NOT changing (and why)
────────────────────────────────────────────────────────────────────
• Autonomy level remains "Suggest" — the incident did not reveal that
  Suggest is wrong; it revealed that our drift detection was slow.
• The disclosure copy (exercise-02) does not change — "may invent
  details not in the thread" already covered the surface; the fix is
  behavioral, not copy.
• The opt-out flow (exercise-03) does not change — opt-outs survived
  the incident intact; the wire-level test continued passing.
```

Design notes.

- **"What didn't work" is longer than "What worked" by design.** Teams that produce learnings dominated by praise have fewer durable changes to point at six months later. The incident is useful insofar as it names real gaps.
- **"Durable changes" rows carry a mapping anchor.** Each change references the exercise-01 mapping row it strengthens. A learning note that does not update the mapping is a learning note the organization will not find again.
- **"What we are NOT changing" is a section.** Incident reviews drift into over-correction (dropping autonomy level, rewriting all disclosures, redesigning opt-out). Naming non-changes explicitly stops the drift.

### 2.7 Governance mapping of the walkthrough

| Element | RMF anchor | OWASP / ATLAS anchor |
|---|---|---|
| Role assignments (IC / PM / Support Eng Lead / AI Platform Lead / Comms owner) | **GOVERN 2.1** (roles and responsibilities documented) | — |
| Severity matrix (§2.3) | **GOVERN 1.4** (lifecycle processes); **MANAGE 1.3** (risk-response options) | — |
| Kill-switch flip at hypothesis-elimination (§2.4) | **MANAGE 2.4** (supersede / disengage / deactivate) | — |
| Paused-message disclosure copy | **MEASURE 2.8** (transparency); **GOVERN 5.2** (communicating impact) | — |
| Hypothesis set including AML.T0051 as ruled-out | **MAP 5.1** (risks identified and documented); **MEASURE 2.6** (safety evaluation) | **OWASP ML09**; **MITRE AML.T0051** |
| Pilot-cohort notice (§2.5 B) | **MANAGE 4.3** (incidents communicated to relevant AI actors) | — |
| Customer-affecting ticket notice (§2.5 C) | **MANAGE 4.3** (communicated to **affected communities**); **MANAGE 4.1** (override and correction) | **MITRE AML.T0057** (template avoids creating new retention footprint) |
| Post-incident learning note (§2.6) | **MANAGE 2.3** (unknown-risk response documented); **MEASURE 4.1** (measurement approaches updated as the system evolves) | **OWASP ML06** |
| Provider-review cadence tightening (durable change E) | **MANAGE 3.1** (third-party monitoring); **GOVERN 6.1** (third-party AI risks) | **OWASP ML06** |
| Daily drift tripwire (durable change A) | **MEASURE 2.3** (performance measured in deployment conditions); **MANAGE 2.2** (sustain the value) | **OWASP ML06**, **OWASP ML09** |

## 3. Validation steps

1. **Role test.** For each role in §2.2, point to a line in the exercise-01 mapping where that role was named. Any role invoked during the incident but not named in the mapping is a mapping gap; add it there, not just in the runbook.
2. **Severity-to-action test.** For each severity in §2.3, confirm the required actions match the runbook. If the runbook says "page an executive on SEV-1" and this walkthrough says the same, consistency is fine. If they disagree, resolve before the next on-call shift begins.
3. **Hypothesis-coverage test.** The four hypotheses in §2.2 must each resolve to at least one row in the exercise-01 MAP 5.1 risk list. A hypothesis that was raised in diagnosis but has no corresponding mapping row means the mapping is behind the diagnosis — update the mapping.
4. **Kill-switch latency test.** Measure, in a tabletop exercise, the time from "IC decides to flip" to "/draft-ticket returns the paused message in production." Must be <5 minutes without a deploy. Longer means the MANAGE 2.4 anchor is weaker than claimed.
5. **Comms-time-commitment test.** Write a time-committed update in template A ("next update by X"). Confirm the next update either lands by X or an explicit "we're still investigating, next update by Y" lands at X. Silently missing a time commitment is the next incident.
6. **PII-safety-of-the-comms test.** Grep each template in §2.5 for anything that would be customer PII. The only customer identifier should be a ticket number; the only user identifier should be an engineer handle. Any template that embeds a customer name or email has created a new retention footprint while investigating a leak-adjacent incident.
7. **Non-change audit.** Walk the "What we are NOT changing" section of §2.6 past someone who was not in the incident. Ask: "do these non-changes read as justified?" If any reads as "the team didn't want to do the work," the learning note has a motivated gap.
8. **Durable-change round-trip.** Six weeks after the incident, confirm each row of §2.6's "Durable changes" has shipped. A learning note whose action items have not shipped is not a learning note; it is a document that will appear in the next post-incident as a prior commitment that was broken.
9. **Hypothesis-ordering drill.** Run a tabletop with a different scenario (e.g., a draft contains hostile instructions the user filed). Confirm the IC orders hypotheses by cost-of-being-wrong, not just cost-to-check; the AML.T0051 hypothesis must be eliminated before any "it's a provider patch" conclusion is reached.
10. **Six-month readability test.** A PM who was not part of the incident reads §2.5 B and §2.5 C and writes one sentence per template describing what the recipient should do. Sentences that come back with "then they should probably…" indicate the template left the action ambiguous; tighten.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Named roles tie back to the exercise-01 mapping | "The team" | IC + solution owner + customer owner + provider owner + comms owner, each with a mapping row | Each role has a runbook page and a current rotation |
| 2 | Detection timeline reconstructed with specific timestamps | "Around mid-day" | Hour-level timestamps for first signal, kill switch, each comms post | Minute-level timestamps + corresponding evidence links |
| 3 | Diagnosis is a sequence of falsifiable hypotheses, not a single root cause | One hypothesis | ≥3 hypotheses with how-to-falsify and relative cost | Hypotheses include AML.T0051 as a ruled-out alternative with named evidence |
| 4 | Severity matrix is evidence-tied | Severity set once at the top | Severity re-evaluated at each hypothesis-elimination step | Severity promotion drives kill-switch and comms templates automatically |
| 5 | Kill switch is flipped before full root-cause is known | Only flipped post-RCA | Flipped at hypothesis-elimination | Flipped in <5 minutes with a one-person gesture and a disclosure-shaped paused message |
| 6 | Internal incident updates are time-committed and binding | Ad-hoc updates | Scheduled cadence with "next update by X" | Missing a committed time triggers an incident-review action |
| 7 | Pilot-cohort notice separates "what we know" / "don't know" / "what this does NOT change" | One monolithic paragraph | All three sections present | Non-changes name opt-out, logs, PII explicitly |
| 8 | Customer-affecting notice contains no customer PII and routes voice through CX | Customer names in-channel | Ticket IDs only; CX owns external voice | Decision-tree instruction with explicit match/no-match branches |
| 9 | Post-incident learning note yields durable changes with owners + dates + anchors | Prose only | Each change has owner + date + anchor | Learning note updates the exercise-01 mapping, not just the runbook |
| 10 | Governance mapping explicitly ties the walkthrough to RMF / OWASP / ATLAS anchors | No mapping | Each step mapped to a sub-category | Threat anchors drive specific comms-template clauses (e.g., AML.T0057 → no new PII in templates) |

## 5. Common mistakes

- **Waiting for root cause before flipping the kill switch.** Containment is upstream of diagnosis. If two SEV-2-shaped hypotheses are live and the team is still hypothesizing, pause the feature and keep diagnosing. The pause buys the team the clock back.
- **One hypothesis in the ticket, one root cause in the retro.** Incidents that resolve to a single named cause with no alternatives in the write-up tend to recur. Name the alternatives (especially the injection hypothesis) and record how they were falsified.
- **Fixing silently.** The provider pushes a corrected patch, the eval set re-passes, the kill switch is released, the team thanks each other in a DM. The pilot cohort and the affected-ticket owners never hear a resolution. This is a trust-draining pattern: an incident that resolves silently feels to users like the system "mysteriously started working again," not like the team handled it.
- **Internal updates with no time commitment.** "We'll update when we know more" gives readers nothing to plan against. "Next update by 17:00 whether or not we're done" is binding and respects the reader's clock.
- **Comms language that undersells the problem to protect sentiment.** "We noticed some minor inaccuracies in a small number of drafts" is an undercount and a tone-mismatch. Users who are seeing drafts invent account IDs and filing them will recognize the undercount and lose faith in the comms channel. Use the engineer's words ("invent," "misquote"), not marketing adjectives.
- **Comms language that oversells the problem.** The opposite failure: "A catastrophic failure in our AI system exposed customer data" when no PII was exposed. Both over- and underselling erode trust. Describe exactly what happened, exactly which users were affected, and exactly what was not affected (PII, audit logs, opt-outs).
- **No "what this does NOT change" section.** Users infer broadly from narrow facts. If the pause message does not say that opt-outs and logs are intact, readers will assume the worst about both. Name the non-changes.
- **Customer PII embedded in the incident ticket, the internal thread, or the comms template.** An incident is a moment of high urgency and low retention discipline; left unchecked, the incident thread becomes a long-lived PII leak surface. Templates must use ticket IDs, not customer names; incident threads must apply the same retention rules as the feature they are investigating. This is the MITRE AML.T0057 trap: fixing a hallucination incident and creating a data-leak incident in the process.
- **Learning notes that are "what worked" only.** Rotating the retro to focus on wins erases the gaps. "What didn't work" should be the longer section, with named gaps, each converted to a durable change with a date.
- **Durable changes without owners and dates.** A learning note that says "we should add a drift tripwire" is a wish. The same line with "Owner: AI Platform Lead · Due: 2026-12-23 · Anchor: MEASURE 2.3" is a commitment. Six weeks later, the first version is still a wish; the second version has either shipped or shows up in the next retro as an uncompleted prior commitment, which is itself useful signal.
- **Not raising the vendor cadence after a supply-chain incident.** OWASP ML06 incidents without a vendor-side durable change (DPA review, cadence tightening, version-pin behavior check) are incidents that will recur. The provider's next silent patch is already on its way.
- **Treating the incident as "the Drafter's incident," not "the organization's."** The Drafter is the surface; the mapping, the measurement cadence, the vendor relationship, and the comms discipline are the organization's. Learnings should update the organization's artifacts (mapping, runbook, comms-template library), not just the feature's.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MANAGE 2.3** (procedures to respond to and recover from previously unknown risks) anchors the hypothesis-set and the learning note; **MANAGE 2.4** (supersede / disengage / deactivate) anchors the kill-switch decision; **MANAGE 4.1** (post-deployment monitoring, override, appeal) anchors the affected-ticket owner path and the correction step; **MANAGE 4.3** (incidents and errors are communicated to relevant AI actors, including affected communities) anchors the three comms templates and the altitude-per-audience discipline; **MEASURE 4.1** (measurement approaches updated as the system evolves) anchors the durable eval-set expansion; **GOVERN 2.1**, **GOVERN 1.4**, **GOVERN 5.2**, **GOVERN 6.1**, and **MEASURE 2.3 / 2.6 / 2.8** are the sub-categories tied to specific rows in the governance mapping (§2.7) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML06 AI Supply Chain Attacks** is the proximate cause in this scenario (silent provider patch) and the class the durable vendor-cadence change targets; **ML09 Output Integrity Attack** is the user-visible failure class (fabricated account IDs are an output-integrity failure regardless of whether an attacker is involved) and the class the expanded eval set guards — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** is the ruled-out hypothesis (H2) the diagnosis explicitly eliminated; including it as a hypothesis is the habit that keeps a diagnosis honest. **AML.T0057 LLM Data Leakage** is the adjacent risk the comms templates must not create: an incident that embeds customer PII in the incident thread or the customer-notice template has traded one risk for another — https://atlas.mitre.org/

<!-- The illustrative incident (Drafter v1 account-ID drift), the specific timestamps, the 2% drift rate, the n=6 filed-ticket count, the 24-hour exposure window, the ~40-user pilot cohort, and the specific comms wording are instructional context chosen so the walkthrough has concrete artifacts to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 and this module's exercises 01, 02, and 03 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. Teams adapting this walkthrough should keep: the hypothesis-set-with-ruled-out-alternative discipline, the severity matrix tied to evidence (not time), the kill-switch-before-root-cause rule, the three-audience comms templates at different altitudes with consistent facts, and the learning-note shape that updates the mapping rather than only the runbook. Specific scenarios, volumes, timestamps, and wording are to be re-sourced per team and per deployment. -->
