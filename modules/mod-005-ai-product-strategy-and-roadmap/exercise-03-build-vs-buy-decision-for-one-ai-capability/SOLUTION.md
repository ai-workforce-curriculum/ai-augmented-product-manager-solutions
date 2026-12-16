# Exercise 03 — Build-vs-Buy Decision for One AI Capability

## 1. Solution overview

Build-vs-buy for an AI capability is not a cost calculation. It is a *governance* decision dressed up as a procurement decision, and treating it as a cost comparison is how teams end up with a vendor dependency they cannot audit, cannot evaluate, and cannot leave. The PM's job is to run the decision on axes that cost accountants do not run — data gravity, governance transferability, eval ownership, vendor supply-chain risk — and to produce a written decision that would hold up in a cross-functional review six months later.

The worked answer below runs one illustrative decision: **PII redaction for the AI Ticket Drafter** (continued from mod-003 / mod-004). PII redaction is the sharpest teaching example because:

- Vendors exist for this exact capability (many of them).
- The redaction has to happen *before* the model call, so the capability lives on the hot path of a feature that handles sensitive input.
- The data-path consequences of "buy" and "build" are measurably different — "buy" sends scrubbed-or-unscrubbed data to a third party; "build" keeps data inside the boundary.
- It is small enough that both build and buy are tractable, so the exercise is not dominated by one option's size.

Grounding. NIST AI RMF **MAP 3** / **MAP 4** / **MEASURE 2.7** chain on data provenance and privacy anchor the data-gravity axis. **GOVERN 2** (accountability structures) and **GOVERN 3** (accountable responsibilities) define what "who owns this when it breaks" means, and whether contract language can transfer that. OWASP ML Top 10 **ML06 AI Supply Chain Attacks** is the governance frame for vendor risk; MITRE ATLAS **AML.T0010 ML Supply Chain Compromise** is the threat frame.

## 2. Worked answer and implementation

### 2.1 Scope the capability precisely before scoring anything

The capability is not "PII redaction." It is:

> *A pre-inference transform applied to every string that leaves our boundary toward a hosted language model, scrubbing emails (including plus-aliased), NANP phone numbers, 13–19 digit card-shaped runs, and a configurable list of customer-specific identifier patterns; returning both the redacted string and a map of redaction tokens for post-inference re-insertion in UI contexts where re-inflation is required; running inline (p95 < 50 ms); and emitting a structured audit event per call.*

Compare that to the five-word version. A build-vs-buy decision scored against "we need PII redaction" is not a decision — it is a vibe. Scope precisely before scoring.

### 2.2 Six decision axes

Each axis has a weight. Set the weights *before* scoring. Weights sum to 10 so the total is readable as a percentage.

| Axis | What it asks | Weight | Rationale for weight |
|---|---|---|---|
| **Data-gravity** | Does the data have to leave our boundary for this to work? What agreements, contracts, or regulatory statements govern that? (NIST MAP 3 → MAP 4 → MEASURE 2.7) | **3** | Data-path mistakes are the hardest to unwind. Legal review is the pacing constraint on half of AI product work; assume it dominates |
| **Governance / accountability** | When this component is wrong, who is accountable, and can accountability be transferred by contract in a way that survives a post-incident review? (NIST GOVERN 2, 3) | **2** | A vendor SLA on uptime is not an accountability transfer for a redaction miss. The cost of unclear accountability shows up at the worst time |
| **Eval ownership** | Can we hold the vendor to our eval, or does our eval become their roadmap input? Can we rerun the eval against the version in prod this week? | **2** | A capability we cannot evaluate against our own corpus is not a capability we control |
| **Switching cost / vendor supply-chain risk** | If the vendor shuts down, is acquired, raises prices 3×, or silently rotates the underlying model, how many weeks of work is it to migrate? (OWASP ML06; MITRE ATLAS AML.T0010) | **1** | Vendor changes are rarer than data-path problems, but the blast radius when they hit is large. Weight is low because mitigations (contract clauses, exit plans) exist; set to 2 for a critical capability |
| **Cost trajectory, not cost point** | Which curve wins over the planning horizon: a vendor whose unit price drops annually, or an internal team whose cost rises with scope? | **1** | Steady-state cost is secondary to data-path and eval; keep the axis so cost is not forgotten, but do not let it dominate |
| **Differentiation** | Is this capability our product's differentiator or table-stakes infrastructure? Differentiator → strong build bias; table-stakes → strong buy bias | **1** | Strategic on average, but on *this* capability, PII redaction is not a differentiator — it is a prerequisite |

A note on weighting. PII redaction is a capability where data-gravity is the dominant axis (weight 3) and differentiation is the smallest (weight 1) because customers do not pay us for scrubbing their own data. For a capability where the capability *is* the product (e.g., the drafter's own generation logic), the weights invert: differentiation goes to 3, data-gravity stays at 3, and buy-side loses the governance axis to the build side. **Weights are capability-specific. Do not reuse last decision's weights.**

### 2.3 Scored matrix (illustrative)

Score build vs. buy on each axis 1–5 (5 = best for that option against that axis). The score is the *net* fit, not the raw capability — a high-quality vendor still scores low on an axis that disfavors buy for this capability.

| Axis (weight) | Build score | Build rationale | Buy score | Buy rationale |
|---|---|---|---|---|
| **Data-gravity (×3)** | **5** | Scrubbing happens inside our own service; input never leaves the boundary until after the redaction step; nothing new to agree with legal | **1** | To scrub, the vendor must first *see* the pre-redaction text, which means the sensitive data leaves our boundary to a redaction vendor whose data path we have to review end-to-end. Even with contractual zero-retention, the new third party is a new review surface |
| **Governance / accountability (×2)** | **4** | The redaction logic is an internal component; when it misses a pattern, an internal team owns the fix. GOVERN 3 clean | **2** | The vendor can be contracted to indemnify; in practice, an incident where the vendor's redaction missed a customer email is still *our* customer-facing incident and the vendor's indemnity is slow comfort |
| **Eval ownership (×2)** | **5** | We can re-run the redaction eval against the exact version in prod on demand; eval is a CI job | **2** | We can run our eval against the vendor's current API, but we cannot run it against their v3.4.1 if they have moved to v3.5 silently. The eval is a point-in-time measurement, not an owned artifact |
| **Switching cost / supply-chain (×1)** | **4** | Internal; no vendor to leave. Switching cost is intra-team refactoring, not a 90-day contract exit | **2** | Contract exit is a known pattern but not free; data residency clauses cause migration headaches. OWASP ML06 / ATLAS AML.T0010 apply if the vendor itself compromises |
| **Cost trajectory (×1)** | **2** | Build cost is ~2 eng-months upfront + ~0.25 FTE/quarter maintenance forever; cost rises if new PII shapes appear | **4** | Vendor price per 1k calls is a known commodity and tends to fall; the team pays a per-call fee instead of a salary |
| **Differentiation (×1)** | **1** | PII redaction is table-stakes; building it does not differentiate the product | **5** | Buying it frees eng to work on things that do differentiate |
| **Weighted total** | **5·3 + 4·2 + 5·2 + 4·1 + 2·1 + 1·1 = 40** | | **1·3 + 2·2 + 2·2 + 2·1 + 4·1 + 5·1 = 22** | |

Scores and rationales are illustrative. In your write-up, defend each cell in one sentence. "Everything is 3" is a cue that the axis is undefined — sharpen, do not average.

### 2.4 Decision and the non-obvious contingency

**Decision (illustrative): BUILD.** The data-gravity and eval-ownership axes together (5 of 10 weight) drive the result, and are precisely the axes a cost-only comparison would ignore. Buying this capability means every pre-model string leaves our boundary to a third party *before* it has been scrubbed — the very risk we are trying to control is the risk the purchase creates. A vendor that promises "zero retention" moves the risk, it does not remove it; we still need to review their data path, and in a post-incident review the "we buy from X" line will be a question, not an answer.

**Non-obvious contingency.** We do not pretend we will never regret the build. Attach two contingencies to the build decision:

1. **Build the pattern library, not just the service.** Make the redaction library a vendored dependency the team owns, versioned, with its own eval. If in 12 months a vendor emerges whose patterns beat ours *measured against our eval set*, the library becomes a thin adapter around the vendor API — not a rebuild. Build the tests; the implementation is a plug.
2. **Keep a "buy" plan dark for 90 days.** Write a one-page procurement plan naming two candidate vendors, the eval we would run against them, the data-path review requirements, and the legal clauses we would demand. Store it with the build. If build misses its 90-day quality bar, buy is not a fire drill — it is a documented branch.

**Three exit criteria from the current decision.** Pre-write these; a decision without an exit is not a decision.

- **Exit to buy** if the build's redaction-miss rate exceeds **0.1%** on our eval corpus for two consecutive sprints *and* at least one vendor exceeds the miss-rate bar on the same corpus with a data-path that passes legal.
- **Exit to buy** if the maintenance cost exceeds 0.5 FTE/quarter for two consecutive quarters without a corresponding expansion in the PII shape list.
- **Exit to a hybrid** (keep the library, call a vendor for specific patterns we cannot maintain — e.g., regional phone number formats from new markets) if the "new PII shape" rate exceeds one shape per sprint, which is a cost-curve stall, not a capability failure.

### 2.5 The three traps the exercise is built to make visible

**Trap 1 — "Buy to move fast now."** The attractive story is "ship this in two weeks instead of two months." The hidden story is that the vendor contract triggers a legal review, a data-path review, a vendor-risk assessment, a security questionnaire, and an InfoSec sign-off that together take ten weeks. The two-week build becomes the four-month purchase. Always estimate buy with the *organizational* cost, not the *technical* cost.

**Trap 2 — "Build to own the stack."** The attractive story is "we are special; nobody else's redaction will fit us." The hidden story is that most teams are not actually special on table-stakes capabilities; the "special" PII patterns we worry about are a small tail that a vendor would handle via a config file. Spending FTEs on a capability that does not differentiate the product is the opportunity cost that eats AI teams. Measure "specialness" by asking: *would customers notice if our redaction were replaced with a competent vendor's tomorrow?* If the answer is no, the capability is not a differentiator.

**Trap 3 — "Buy, no exit plan."** The attractive story is "the contract has an exit clause." The real exit plan is engineering: can we leave in 90 days without retraining a model, re-labeling data, or re-signing agreements with our own customers? If not, the clause is comfort, not a plan. OWASP ML06 (AI Supply Chain Attacks) and MITRE ATLAS AML.T0010 (ML Supply Chain Compromise) are the frame — vendor supply-chain risk is a product risk, not a legal risk, and the mitigation is an exit plan that is itself tested.

### 2.6 The written decision memo (template, illustrative)

The deliverable from this exercise is one page in roughly this shape. Keep it short; the matrix does most of the arguing.

```
Decision: BUILD PII redaction as an internal library; keep a documented BUY branch.
Owner: <PM name>, <Eng lead>, <Legal partner>
Effective: <date>
Review: at 90 days against the exit criteria below

Capability (scoped):
  <the paragraph from §2.1>

Axes considered (weighted):
  data-gravity (3), governance (2), eval ownership (2),
  switching cost (1), cost trajectory (1), differentiation (1)

Score summary:
  Build 40 / 50 (80%)
  Buy   22 / 50 (44%)
  See attached matrix for cell-level rationale.

Decision drivers:
  - Data path does not leave our boundary (build-side).
  - Eval re-runs are on-demand against prod (build-side).
  - Governance / accountability lands on a named internal team (build-side).
  - Cost trajectory and differentiation favor buy, but their combined weight (2/10) does not overcome the above.

Contingencies / exits:
  <the three from §2.4>

Risks named:
  OWASP ML06 (supply-chain if we later wrap a vendor); addressed by the dark buy-plan and vendor-eval playbook.
  MITRE ATLAS AML.T0010 (ML supply chain compromise); same.

Approved by: <names>
```

A decision this compressed is auditable. A decision scattered across a Slack thread, a doc from last quarter, and a vendor's slide deck is not.

## 3. Validation steps

1. **Capability scoping test.** Hand the §2.1 paragraph to an engineer who has not worked on the feature. Ask them to list the test cases they would write. If their list matches your eval set, the scope is tight. If they ask clarifying questions you had not answered, rescope before scoring.
2. **Weight justification walk.** Explain each weight in one sentence. If two axes have the same weight for different reasons, name the reasons. If a weight is "it felt right," choose again.
3. **Adversarial review of the matrix.** Give the empty matrix (axes + weights, no scores) to a skeptical colleague. Have them score build and buy independently. Converge on a joint matrix, noting the cells where you disagreed; the disagreements are where your rationale is weakest.
4. **Data-path walk-through with a security partner.** For the buy side, trace a single input character from a user's keystroke to the model and back, naming every system that touches it and every agreement that governs that touch. If any step is "we would set that up," score buy honestly — the setup is part of the buy cost.
5. **"Vendor's worst day" tabletop.** Walk the OWASP ML06 scenarios: the vendor is acquired by a competitor, the vendor rotates the underlying model silently, the vendor is breached. For each, write the 48-hour playbook. Weak playbooks are a signal to raise switching cost or write a written exit plan.
6. **Build-side maintenance math, not just build math.** Add the quarterly maintenance line to the build estimate. Add the "new PII shape found in the wild" rate. The common buy-side win is maintenance; the common build-side win is eval ownership. Both should be measured.
7. **Exit criteria pressure test.** For each exit criterion, write what number would trigger it, who would notice, and how fast. "Vendor raises prices" is a criterion; "vendor raises prices more than 25% in a renewal with less than 90 days notice" is a trigger.
8. **The six-months-later test.** Pretend a new leader reads the memo six months after the decision. Can they tell *why* the decision was made, not just what was decided? If not, the memo is a conclusion in search of reasoning — add the per-cell rationales.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Capability is scoped tightly | "We need X" | A precise paragraph with inputs, outputs, SLAs, side effects | Scope is testable — an eng could write the test cases |
| 2 | Six axes present (data-gravity, governance, eval, switching, cost, differentiation) | Fewer than four axes | All six axes with definitions | Axes are weighted; weights are capability-specific, not reused |
| 3 | Weights are justified | Flat weights | Weights with one-line rationale each | Weights derived from the capability's position on the autonomy continuum and data path |
| 4 | Scoring is defensible (not all 3s) | Scores clustered | Mixed scores with per-cell rationale | Rationales call out specific data-path or governance facts, not vibes |
| 5 | Data-path implications are explicit | Mentioned | Each side's data path is traced end-to-end | Includes legal / InfoSec review time in the buy estimate |
| 6 | Governance / accountability ties to NIST | Risk is generic | Cites GOVERN 2 / 3 or similar | Explains when accountability transfers and when it does not (SLA ≠ accountability) |
| 7 | Vendor-risk ties to OWASP ML06 and ATLAS | Not addressed | ML06 and AML.T0010 cited | Specifies at least two concrete "worst day" scenarios and a playbook sketch |
| 8 | Decision is actionable with a date and owner | "We decided build" | Named owner, date, review cadence | Memo would hold up in a cross-functional review (fits §2.6 template) |
| 9 | Exit criteria are written and triggerable | "Revisit later" | Three or more exit criteria with triggers | Triggers are numeric; owners for watching the triggers are named |
| 10 | Avoids the three traps | Falls into at least one | Names the traps and explains the mitigation | Shows at least one place the first-draft decision would have fallen into a trap, and how the memo rescued it |

## 5. Common mistakes

- **Scoring buy higher because "faster to market" without walking the data-path review time.** The technical integration is a week; the organizational integration is a quarter. Teams repeatedly estimate the former and forget the latter, then complain about the quarter.
- **Scoring build higher because "we are special" without naming the specialness.** If the specialness is "we have domain-specific patterns," check whether the vendor supports a config file. In nine cases out of ten it does.
- **Using TCO as the main comparison.** TCO is a proxy for a conclusion someone wanted. The real comparison is the axis matrix; TCO is one cell of one axis.
- **Forgetting "if we buy, who OWNS the capability?"** The answer "the vendor" is often unacceptable — a vendor cannot be paged, cannot apologize to a customer, and cannot own the follow-up. Accountability must land on a named internal role even on the buy side.
- **Treating vendor evaluation as a one-time RFP exercise.** A vendor must be re-evaluated on an ongoing cadence against the same eval set, per NIST AI RMF MEASURE 4.1. Baking "eval against vendor v3.5" into the schedule is a contract clause, not a courtesy.
- **Never writing an exit plan.** Buying a critical capability without an owned switching plan is accepting vendor lock-in as a product strategy.
- **Reusing last decision's weights.** Weights are capability-specific. The weights for "redaction" are not the weights for "code-gen agent" or "semantic search." Set them fresh.
- **Running the matrix without cell-level rationale.** "Score 4" means nothing. "Score 4 because the vendor's data path crosses an EU boundary we don't have an agreement for" is a decision.
- **Letting the loudest exec pick.** The matrix is the artifact. If a weight needs to change, change it in the open with a one-sentence rationale; do not re-score cells to get the preferred total.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors **MAP 3** and **MAP 4** (data provenance; data for the AI system is characterized), **MEASURE 2.7** (data privacy is characterized), **MEASURE 4.1** (measurement approaches updated as the system evolves), **GOVERN 2** (accountability structures), **GOVERN 3** (accountable responsibilities) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — governance frame for vendor supply-chain risk, especially **ML06 AI Supply Chain Attacks** — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — threat frame for vendor supply-chain compromise, especially **AML.T0010 ML Supply Chain Compromise** — https://atlas.mitre.org/

<!-- The capability (PII redaction for the AI Ticket Drafter), all weights, all scores, the illustrative exit criteria (0.1% miss rate, 0.5 FTE/quarter maintenance, one new shape per sprint), and the memo template content are illustrative and chosen for teaching. Real build-vs-buy decisions must use the team's actual capability scope, measured baselines, and candidate vendor list. No specific commercial PII-redaction vendor is named or endorsed; "candidate vendors" is a category. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. -->
