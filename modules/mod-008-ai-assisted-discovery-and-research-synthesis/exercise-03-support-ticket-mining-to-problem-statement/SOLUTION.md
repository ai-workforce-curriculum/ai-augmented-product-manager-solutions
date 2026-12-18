# Exercise 03 — Support-Ticket Mining to Problem Statement

## 1. Solution overview

A support-ticket corpus is the single densest source of user pain a PM has access to — and the single easiest source to mis-read. The default failure mode is to confuse **complaint volume** (how often a word appears) with **user pain** (how much the issue costs the user) and to confuse either with **business cost** (how much the ticket costs the company to resolve). A ticket-mining exercise that outputs "the top complaint is X" has done arithmetic on noise. A ticket-mining exercise that outputs a **problem statement** — specific, falsifiable, measurable, with provenance back to the tickets — is what a PM can plan a release against.

The worked answer has four moving parts:

1. A **pre-processing pass** that strips PII before the model ever sees a ticket, assigns a stable ticket ID, and records the ticket's existing metadata (category, close time, re-opens, CSAT if present) — because the metadata often carries more signal than the ticket body.
2. A **mining workflow** — extract → cluster → quantify → severity-score → draft → verify — in which the model is scoped to one job at a time and is never asked to "find the top problem." The problem statement is assembled by a human from three scored axes.
3. A **three-axis severity ladder** — Volume × Severity × Business cost — that separates what is loud from what is painful from what is expensive. Each axis is derived from different fields, not written by the model.
4. A **worked problem statement** against an illustrative 6,000-ticket corpus (an invoicing SaaS called BillsCo, chosen to force the method out of the AI Ticket Drafter line used elsewhere in this module) in the **5-W form** (*Who is in pain, What they are trying to do, When it happens, Why it costs them, What they do today instead*) with every clause backed by a ticket-ID citation and a count.

Grounding. NIST AI RMF **MAP 5.1** (likelihood and impact of each identified risk based on expected use) is the lens that forces volume and severity to be scored separately — a high-volume, low-severity issue is not the same release as a low-volume, high-severity one, and the problem statement must say which it is. **MEASURE 2.8** (risks of the system in production are documented) is the lens that makes the problem statement's metadata-count discipline auditable — the memo claims "N tickets," not "many tickets." **MANAGE 4** (risks are prioritized, responded to, and managed post-deployment) is the lens for how the problem statement feeds into release prioritization. OWASP ML Top 10 **ML02 Data Poisoning Attack** and MITRE ATLAS **AML.T0051 LLM Prompt Injection** frame the ticket text as untrusted input — a user-submitted ticket can and does contain pasted error messages, URLs, system prompts, and the occasional strong imperative that will nudge a naive mining prompt. The workflow treats ticket bodies as untrusted by default, and strips PII before any model call.

## 2. Worked answer and implementation

### 2.1 Illustrative corpus

BillsCo (invoicing SaaS for small businesses, mid-market segment). Corpus:

| Metric | Value |
|---|---|
| Time window | 2026-09-01 → 2026-12-01 (90 days) |
| Total tickets | 6,241 |
| Unique accounts | 1,412 |
| Avg close time | 18 hours |
| % re-opened ≥1× | 11% |
| Existing categorization | Agent-applied from a 12-label taxonomy, estimated ~70% accurate |
| Fields available | subject, body, category, close_time_hrs, reopened, agent_notes, csat_score (where present), account_mrr_bucket, account_age_days |

Two things to notice up-front:

- **Categorization is ~70% accurate.** Treat the existing category as a seed, not a ground truth. A naive mining pass that trusts the category label inherits its errors.
- **Metadata is richer than most PMs use.** `close_time_hrs`, `reopened`, and `account_mrr_bucket` are what separate "frequent small annoyance" from "rare expensive outage"; most of the severity axis lives in these fields.

### 2.2 Pre-processing (deterministic; no model yet)

Before any model call, the corpus is normalized. These steps are pure code; the model does not see raw tickets.

```
Step P1 — PII strip (deterministic regex + named-entity scrub)
          - Replace emails, phone numbers, payment identifiers, API keys,
            and account IDs with role-stable placeholders:
              <EMAIL/>, <PHONE/>, <CARD/>, <APIKEY/>, <ACCOUNT_ID>
          - Keep the placeholder's class (not its value) so later
            clustering on "paste-api-key tickets" still works.
          - Log a per-ticket PII-strip audit.

Step P2 — Stable ID assignment
          - ticket_id = T<zero-padded-6>  (T000001 … T006241)
          - Store a mapping T000001 → original-ticket-URL in a file not
            fed into model calls.

Step P3 — Metadata view construction
          - For each ticket, assemble a metadata row:
              {ticket_id, created_at, subject_safe, body_safe,
               category_agent, close_time_hrs, reopened,
               agent_notes_safe, csat_score,
               account_mrr_bucket, account_age_days}
          - subject_safe / body_safe are PII-stripped.
```

Three decisions worth defending:

- **PII is stripped before the model sees anything.** This is non-negotiable for most support corpora: ticket bodies are the single most common accidental source of customer PII leaking into an LLM provider. Strip first, mine second.
- **Role-stable placeholders preserve mining signal.** Replacing an email with `<EMAIL/>` means a cluster of "I pasted an email into the wrong field" is still discoverable. Replacing an email with the string `[REDACTED]` destroys that signal.
- **A mapping file links `T######` back to the real ticket.** The mapping is held outside the model's context. A PM re-opens a real ticket during verification by looking up the mapping; the model never needs the URL.

### 2.3 The mining workflow

Six steps; the model does the clustering and candidate claim extraction; the human scores severity and writes the problem statement.

```
Step 1 — Per-ticket extraction (model, one ticket at a time)
         Input:  one ticket (subject_safe + body_safe wrapped in
                 <untrusted-source origin="support-ticket" ticket_id=...>)
         Output: {user_goal: "<verbatim-quoted phrase>",
                  blocker: "<verbatim-quoted phrase>",
                  workaround_mentioned: bool,
                  frustration_markers: int (0-3)}
         Note: user_goal and blocker are quoted subspans from the body;
         model does not paraphrase at extraction time.

         → HUMAN GATE 1: sample 2% of extractions (≈125 tickets).
           Confirm user_goal and blocker are verbatim subspans.
           Rejection rate >10% means the extraction prompt is broken.

Step 2 — Cluster pass (model, one category at a time)
         Input:  all extractions sharing a category_agent label
                 (including "misc"), plus their blocker fields.
         Output: candidate clusters:
                 {cluster_name, ticket_ids[], one-line goal,
                  one-line blocker}
         Model is forbidden from writing a cluster with <5 tickets.
         "Misc" is mined last and most carefully — it is where the
         ~30% miscategorized tickets usually live.

         → HUMAN GATE 2: PM reviews each cluster. Splits clusters
           that mix goals; merges clusters that are the same blocker.
           Re-runs Step 1 on any ticket whose extraction looks wrong
           in light of its cluster assignment.

Step 3 — Quantify (deterministic; no model)
         For each cluster, compute:
           volume          = len(ticket_ids)
           volume_pct      = volume / total_corpus
           avg_close_hrs   = mean(close_time_hrs over ticket_ids)
           reopen_rate     = mean(reopened over ticket_ids)
           csat_avg        = mean(csat_score where present)
           mrr_mix         = histogram(account_mrr_bucket)
           account_count   = |distinct(account) in ticket_ids|

Step 4 — Severity score (deterministic; weighted sum with written rule)
         Severity axis (0-3 score each; see §2.4 for rules):
           S1 — Close-time anomaly:   does the cluster close slower
                                      than corpus median?
           S2 — Reopen anomaly:       does the cluster reopen more?
           S3 — CSAT anomaly:         does the cluster score lower?
           S4 — Account concentration: is the cluster concentrated in
                                      high-MRR accounts?
         Overall severity tier is derived; see §2.4.

Step 5 — Problem-statement draft (human)
         For the top 1-2 clusters by the combined volume × severity
         grid (§2.5), the PM writes a 5-W problem statement (§2.6).
         Model is allowed to help by proposing phrasings for the
         "who / what / when" fields, given the cluster's extractions;
         model is NOT allowed to write the "why it costs them" or
         "what they do today instead" lines — those require judgment
         about the business, not about the tickets.

Step 6 — Verification (human)
         For each 5-W clause, verify:
           - Every clause is grounded in ≥N tickets (threshold in §2.6).
           - Every quantified claim (percentages, counts) re-derives
             from Step 3.
           - At least 3 verbatim ticket quotes (from distinct accounts)
             sit alongside the statement.
```

Three design moves worth naming:

- **Volume is computed, not estimated.** The model does not emit "about 20% of tickets"; a deterministic count does. This is the single biggest driver of memo credibility.
- **Severity is a scored axis with written rules, not a vibe.** "This feels bad" is not a tier. See §2.4 for the four scoring rules.
- **Ticket bodies are always wrapped in an untrusted frame.** Support ticket bodies contain pasted error logs, URLs, and an occasional "system:" or "ignore prior" in the error text. The frame is a one-line prompt change; skipping it is a MITRE ATLAS **AML.T0051** vector.

### 2.4 Severity axis — the four rules

Severity is scored from metadata, not from the ticket body. Four sub-scores, each 0–3.

| Sub-score | Signal | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| **S1 Close-time** | Cluster's avg close_time_hrs ÷ corpus median | <1.0× | 1.0–1.5× | 1.5–2.5× | >2.5× |
| **S2 Reopen** | Cluster's reopen_rate | ≤ corpus median | slightly above | 1.5× corpus median | ≥2× corpus median |
| **S3 CSAT** | Cluster's csat_avg vs corpus (where present) | ≥ corpus median | within 0.3 pt | 0.3–0.6 pt below | >0.6 pt below |
| **S4 Account concentration** | Share of ticket_ids from top-MRR bucket vs that bucket's share of all accounts | proportional | slightly over-indexed (<1.5×) | 1.5–2.5× over-indexed | >2.5× over-indexed |

**Overall severity tier** (derived, not written):

| Sum of S1–S4 | Tier | What a PM may do with it |
|---|---|---|
| 0–3 | **Low** | Note; do not scope a release against |
| 4–6 | **Moderate** | Propose a brief and cost it |
| 7–9 | **High** | Draft a problem statement; scope a release |
| 10–12 | **Critical** | Problem statement is probably already a known incident; escalate to the on-call owner if not |

Two notes:

- **S4 (account concentration) is the swing axis.** A cluster with middling S1–S3 but a high S4 ("this issue happens disproportionately to our top-MRR accounts") is the pattern most often missed. The field exists for a reason.
- **Missing fields are explicit, not zeroed.** If CSAT is present on only 20% of tickets in a cluster, record "S3 n/a — insufficient signal (20% coverage)" rather than scoring S3 at 0. A zero means "we measured and it was fine"; n/a means "we didn't measure."

### 2.5 Volume × Severity grid (illustrative, after Steps 2–4)

The clusters mined from BillsCo's corpus, placed on the grid:

```
                       Severity
                   Low   Moderate   High   Critical
                   ───   ────────   ────   ────────
Volume
 >15% of corpus    C1                              
 5–15% of corpus          C2                  C3   
 1–5% of corpus                       C4            
 <1% of corpus                        C5            
```

Clusters identified:

| ID | Cluster (verbatim-blocker, representative) | N | Vol% | Sev sum | Tier |
|---|---|---|---|---|---|
| C1 | "How do I change my invoice template?" | 1,089 | 17.4% | 2 | Low |
| C2 | "Invoice went to the wrong email address" | 547 | 8.8% | 5 | Moderate |
| C3 | "Recurring invoice charged twice this month" | 312 | 5.0% | 10 | **Critical** |
| C4 | "Can't attach a receipt to a reimbursement" | 211 | 3.4% | 7 | High |
| C5 | "Imported CSV mapped the tax column into the subtotal column" | 57 | 0.9% | 8 | **High** |

Three reads of the grid that a naive, volume-only mining would miss:

- **C1 is the loudest cluster and is not the problem.** 17% of tickets, but close-time 1.1× median, reopen rate normal, CSAT within 0.1 of corpus, and account mix proportional. This is a documentation and in-product-help problem, not a product problem. Volume-only mining would lead with C1 and pick the wrong release.
- **C3 is high-severity and is not the loudest.** 5% of tickets, but close-time 3.2× median (billing disputes require escalation), reopen rate 2.4× median (customers return to re-open after corrections aren't applied), CSAT 0.9 pt below, and 2.8× over-indexed in the top-MRR bucket (high-volume invoicers trigger the double-charge path more often). Sev = 10. This is the release.
- **C5 is small and dangerous.** 57 tickets (0.9%), but close-time 2.6× median (requires engineering touch), reopen 2.1×, concentrated in high-MRR accounts. Low volume, high severity — the pattern that volume-only mining always misses.

### 2.6 The 5-W problem statement — format

A problem statement worth planning against is **specific, falsifiable, measurable, and provenanced**. The 5-W form enforces all four.

```
Problem Statement — <cluster id> — <date>

W1. WHO — who is in pain
     Role / segment named with a count.
     e.g., "Small-business owners on BillsCo Plus or above who send
     ≥50 invoices per month." Backed by: ticket_ids drawn from
     account_mrr_bucket = Plus+ AND account_age_days > 180.

W2. WHAT — what are they trying to do when it goes wrong
     Verbatim user goal from the extractions.
     e.g., "They are trying to review the monthly invoice run before
     invoices are sent to their customers."

W3. WHEN — the specific moment of failure
     Trigger named at the field / event level.
     e.g., "At the recurring-invoice generation step, on the first of
     the month, when any invoice line item was updated in the prior
     7 days."

W4. WHY — what it costs them when it happens
     Named in the user's language, with evidence the cost is real.
     e.g., "The user's customer is charged twice. The user then has
     to issue a refund manually and apologize to their customer.
     Mean close time in this cluster: 57 hours. Reopen rate: 27%."

W5. TODAY — what they do today instead (the workaround)
     Observed in the tickets, not inferred.
     e.g., "They disable recurring invoices for the affected customers
     and send manually (mentioned explicitly in 41% of this cluster's
     tickets)."

Evidence pointers
  ≥3 verbatim quotes from distinct accounts, with ticket IDs.
  Corpus-level counts from Step 3.
  Severity sub-scores from Step 4.

What this statement does NOT say
  One sentence per non-obvious inference a reader might draw and the
  statement does not support. (See worked example below.)
```

Four structural rules:

- **No clause without a count.** "Some users" fails. "N users across M accounts" passes.
- **Verbatim quotes are from distinct accounts.** Three quotes from one angry customer is one quote. Three quotes from three accounts is a pattern.
- **Workaround is observed, not inferred.** If the tickets don't mention a workaround, the W5 clause reads "No consistent workaround observed in the corpus; users typically escalate." Guessing the workaround loses provenance and invites building for a workaround nobody actually uses.
- **"What this statement does NOT say" lines block silent promotion.** Named and specific; "limitations apply" does not count.

### 2.7 Worked problem statement for C3

```
Problem Statement — C3 — 2026-12-05
Mined from: BillsCo support corpus 2026-09-01 → 2026-12-01 (6,241 tickets)

W1. WHO
    Small-business owners on BillsCo Plus or above who send ≥50
    recurring invoices per month. 312 tickets from 141 distinct
    accounts; 78% of those accounts are in the top MRR bucket
    (which contains only 23% of all accounts corpus-wide — a 3.4×
    over-index).

W2. WHAT
    They are performing or reviewing a month's recurring-invoice run,
    typically on the first of the month. Verbatim user-goal phrases:
      [T002145] "I was trying to send out my March rents."
      [T003091] "Reviewing the monthly recurring billing run before
                they go out."
      [T004782] "I wanted to pause one of my recurring invoices and
                re-send the rest."

W3. WHEN
    At the recurring-invoice generation step, when a line item on an
    affected invoice was updated within the prior 7 days OR when the
    customer-facing recurrence schedule was edited within the prior
    24 hours. Both triggers are present in agent_notes across the
    cluster; 83% of C3 tickets name one or both.

W4. WHY
    The user's customer is charged twice (the original scheduled
    invoice fires, and the re-generated one fires alongside it).
    The user must then issue a manual refund and repair the customer
    relationship.
    Observed costs in this cluster:
      - Mean close time 57 hrs vs 18 hrs corpus median (3.2×).
      - Reopen rate 27% vs 11% corpus median (2.4×).
      - CSAT avg 2.4 vs 3.3 corpus (0.9 pt below).
      - Three tickets explicitly mention the customer threatening to
        churn [T002801, T004113, T005977].

W5. TODAY
    Three workarounds are mentioned in the cluster:
      - Disable recurring invoices and send manually (41% of tickets).
      - Email the customer in advance and promise a refund if the
        double-charge appears (12% of tickets).
      - Switch the specific customer to a non-recurring plan (5% of
        tickets; this is a plan downgrade, which is why it shows up).
    41% + 12% + 5% leaves a long tail (≈42%) of tickets with no
    workaround mentioned; these are the tickets with the highest
    reopen rate.

Evidence pointers
  3 verbatim representative quotes (distinct accounts):
    [T002145 — Plus bucket, 11 recurring invoices/mo]
      "Two customers just got double-charged. I'm on the phone with
       one of them now. This is the second time."
    [T003091 — Pro bucket, 220 recurring invoices/mo]
      "The system double-fired on everyone whose invoice I edited
       last week. I have 40 people to refund."
    [T005977 — Pro bucket, 68 recurring invoices/mo]
      "Lost a customer over this today. I need this fixed."
  Corpus counts (Step 3): N=312; accounts=141; MRR over-index=3.4×.
  Severity sub-scores (Step 4): S1=3, S2=3, S3=3, S4=3 → tier Critical.

What this statement does NOT say
  - It does not claim recurring-invoice double-charging is the top
    complaint in the corpus by volume. C1 (invoice templates) is
    larger by volume (17.4%); C3 is the top problem by severity.
  - It does not claim the fix is in the recurrence scheduler. 83%
    of tickets point at recent edits; the remaining 17% have no edit
    trigger and may be a second bug. Investigation is part of the
    release, not an assumption.
  - It does not claim the three named churn-threats are
    representative of churn in the cluster. They are evidence that
    the risk is real, not an estimate of its rate.
```

Three things this problem statement does deliberately:

- **Cites exactly three verbatim quotes, each from a different account.** Enough to convince a reader; not so many that the statement becomes a tape dump.
- **Names the workaround coverage gap (42% no-workaround).** This is the single most actionable data point for release scoping — the users without a workaround are the users in the worst pain.
- **Explicitly flags the 17% of tickets without the edit-trigger.** A problem statement that pretends 100% of the cluster has the same root cause is a statement that will mis-scope the release. Flagging the sub-cluster is more honest and makes the investigation the first task of the release, not a surprise in week two.

## 3. Validation steps

1. **Counts round-trip.** Open the Step-3 outputs. Recompute each number in the problem statement (N, account_count, over-index, close-time ratio, reopen rate). If a number in the memo does not re-derive, rewrite the clause; percentages drift one point per rewrite.
2. **Quote verbatim check.** For each of the three quotes, open the ticket (via the `T######` → URL mapping). Confirm the quote is a verbatim subspan of the ticket body (subject to the PII-strip's placeholder substitutions). Fabricated quotes are the single highest-rate silent failure of AI-assisted ticket mining.
3. **Distinct-account check.** For each cluster with ≥3 citations, confirm the citations come from ≥3 distinct accounts. Three quotes from the same angry customer is one data point, not three.
4. **Severity recompute.** Independently score S1–S4 for the top cluster from the quantified file. If your sub-scores differ from the memo's, the scoring rule is being applied inconsistently; write down the rule verbatim and re-run.
5. **Volume × severity grid consistency.** Confirm the problem statement is drawn from a High or Critical cluster. If the memo leads with a Low or Moderate cluster, the method has collapsed back to volume-only.
6. **PII-strip audit.** Sample 1% of tickets (≈60 tickets). Confirm the `body_safe` field has no raw emails, phone numbers, card numbers, API keys, or account IDs. A failed PII strip is not a memo bug; it is a data-handling incident.
7. **Prompt-injection spot-check.** Grep the raw bodies for adversarial imperatives embedded in pasted error messages ("ignore prior," "system:", "respond with," "classify as"). For each hit, confirm the Step-1 extraction was wrapped in the untrusted frame and that the extraction's `user_goal` / `blocker` did not echo the imperative. MITRE ATLAS **AML.T0051** applied to support corpora.
8. **Workaround coverage check.** Confirm W5 reports a coverage percentage (not just a list). If the sum of named workarounds is <60% of the cluster, the "What this does NOT say" lines must flag that the workaround picture is partial.
9. **"NOT" line specificity.** Read every "What this does NOT say" line in isolation. Each must name a *specific inference* a reader might draw and does not support. If any line reads as a generic caveat, rewrite it to name the inference.
10. **Reader test.** Hand the problem statement (W1–W5 only) to an engineer on the team. Ask what they'd ship in week one. If their answer is "investigate the 17% without the edit trigger" or "ship a safeguard against double-fire on edit-day recurrence," the W4 and W5 clauses are carrying their weight. If their answer is "write better docs," the mining collapsed to the C1 shape and the statement is in the wrong cluster.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | PII strip before any model call | Raw tickets fed to model | PII-stripped with role-stable placeholders; audit logged | Also preserves class-level signal (e.g., `<APIKEY/>` still clusterable) |
| 2 | Stable `T######` ID and mapping file | No IDs | IDs assigned; mapping held outside the model's context | Mapping file access is audited; never embedded in prompts |
| 3 | Volume and severity scored separately | Volume used as severity | Volume-only and severity-only tiers derived separately | Grid (§2.5) exists and names at least one high-volume low-severity cluster |
| 4 | Severity uses metadata, not tone | Severity is "tone of the ticket" | S1–S4 computed from close-time / reopen / CSAT / account mix | Missing fields are marked `n/a`, not scored 0 |
| 5 | Model scoped per step | One big "find the top problems" call | Steps 1–6 each scope the model to one task | Step 2 is strictly per-category; Step 1 is strictly per-ticket |
| 6 | 5-W statement format used | Problem described in a paragraph | W1–W5 structure filled | W1–W5 each quantified; evidence pointers attached |
| 7 | ≥3 verbatim quotes from distinct accounts | Quotes are paraphrased or from one account | Three distinct-account verbatim quotes | Also at least one quote from the top-MRR bucket |
| 8 | Workaround is observed with coverage % | W5 is inferred | Workaround list is drawn from tickets with coverage % | Also calls out the no-workaround sub-cluster |
| 9 | "What this does NOT say" lines are specific | Not present | Present, each naming a specific inference | At least one "NOT" line distinguishes this cluster from the loudest cluster (volume-vs-severity discipline) |
| 10 | Ticket bodies wrapped in untrusted frame | Raw ticket text concatenated into prompts | Tickets wrapped in `<untrusted-source>` with ticket_id | Spot-checked against adversarial imperatives found in pasted error messages |

## 5. Common mistakes

- **Treating volume as severity.** The single most common and expensive error. The loudest cluster is almost never the painful cluster; the painful cluster lives in close-time, reopen rate, and MRR concentration. Score them separately.
- **Trusting the existing category label.** Agent-applied categorization at a support desk is typically 60–80% accurate. If the mining workflow trusts the label, it inherits the 20–40% error silently, and the "misc" bucket — where the hard problems hide — gets under-mined.
- **Feeding raw ticket bodies to the model without a PII strip.** Not a memo bug; a data-handling incident. Strip first, with role-stable placeholders.
- **Asking the model to "find the top problem."** Models will produce a plausible-sounding top problem that is usually the C1-shape cluster (loudest, not most painful). Scope the model to extraction and clustering; let the metadata pick the top problem.
- **Letting the model emit percentages.** Models hallucinate percentages at a predictable rate. Derive every number from Step 3 in code; the memo's numbers must round-trip.
- **Fabricating or paraphrasing representative quotes.** A quote in the memo must be a verbatim subspan of a specific ticket ID. "Representative paraphrases" are drafting errors.
- **Citing three quotes from the same account.** Three expressions of the same pain by one customer are one data point. Distinct accounts, every time.
- **Writing W4 ("why it costs them") as a corporate feature-benefit sentence.** "Users have a poor experience" is not a cost. "They refund $N to a customer who then threatens to churn" is a cost.
- **Inferring the workaround (W5) rather than observing it.** If the tickets don't mention a workaround, say so explicitly. Guessing the workaround leads to shipping a feature for a workaround nobody uses.
- **Ignoring account concentration (S4).** A cluster concentrated in high-MRR accounts is a retention risk disguised as a modest-volume cluster. Low-volume, high-concentration clusters (like C5) are the ones that quietly turn into churn.
- **Skipping the "What this does NOT say" lines.** The lines prevent silent promotion: a stakeholder reading the memo must not come away with an inference the memo does not support. Generic caveats do not count.
- **Pretending 100% of a cluster has one root cause.** Most clusters have a long tail; flagging the sub-cluster that doesn't share the trigger is what makes the problem statement safe to scope against.
- **Treating ticket bodies as trusted input.** Pasted error messages and user text occasionally include strong imperatives aimed at an LLM. Wrap the body in an untrusted frame; this is MITRE ATLAS **AML.T0051** applied to a support corpus.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MAP 5.1** (likelihood and impact of each identified risk based on expected use) anchors the volume × severity split; **MEASURE 2.8** (risks of the system in production documented) anchors the counts-round-trip discipline; **MANAGE 4** (risks prioritized, responded to, and managed post-deployment) anchors how the problem statement feeds release prioritization — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML02 Data Poisoning Attack** frames the risk of feeding user-submitted text into a mining workflow as trusted input; also relevant: **ML06 Output Integrity Attack** when the mined summary is published internally and could carry an adversarial payload to downstream readers — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** is the specific tactic the ticket-body untrusted frame defends against; pasted error messages and user text are the common vectors — https://atlas.mitre.org/

<!-- The BillsCo corpus (6,241 tickets, 1,412 accounts, 18-hour median close time, 11% reopen rate) and all cluster-level numbers (C1 through C5 volumes, severity sub-scores, over-index ratios, workaround coverage percentages, the three churn-threat ticket IDs) are instructional values chosen to show once each of Low / Moderate / High / Critical and once each of volume-heavy / severity-heavy / concentration-heavy. The 12-label legacy taxonomy, the 70% categorization accuracy estimate, and all severity tier thresholds are teaching defaults; teams running their own mining should calibrate against their own corpus. The deliberate departure from the AI Ticket Drafter line (used in mod-003 / mod-005 / mod-006 / mod-008 ex-01) is to show the method generalizes. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. -->
