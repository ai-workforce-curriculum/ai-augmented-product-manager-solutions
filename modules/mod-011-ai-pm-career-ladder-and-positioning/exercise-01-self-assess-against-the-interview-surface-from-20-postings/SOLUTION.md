# Exercise 01 — Self-Assess Against the Interview Surface from 20 Postings

## 1. Solution overview

"AI PM" is still an unstable job title. The two-line summary on a job board hides very different jobs: a core-model PM at a frontier lab, an applied-AI PM at an enterprise SaaS, a platform PM at a bank who owns the LLM-gateway, and a growth PM "adding AI" to an existing product can all share the same posting template and expect four different candidate profiles. A PM who prepares for the interview surface by reading one or two postings in detail — or worse, by reading the *same* posting (the one at the company they most want to join) over and over — ends up studying their favorite twenty percent of the real surface, and is surprised in the other eighty percent of interviews.

The exercise is the unglamorous corrective. The PM collects **20 real postings** that match the AI-PM title shape they're targeting, extracts the common surface (what every posting asks for), the distinctive surface (what only clusters of postings ask for), and the silence surface (what postings *do not* ask for — that the PM might assume they do), then self-assesses honestly against the surface and produces a written gap plan. The output is not a resume or a portfolio; it is a worksheet whose single purpose is to make the next thirty hours of interview prep land on the right topics.

The worked answer walks the running Drafter-pod PM (same persona as mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010) through the exercise end-to-end: how they picked the 20 postings, how they extracted the surface, how they built the self-assessment matrix, how they wrote the gap plan, and — critically — the decisions they refused to make from the data (which companies to apply to, which to rule out). The structure is reusable; the specific numbers and gap items are instructional, not prescriptive.

The six moves of the exercise, in order:

1. **Frame the search.** Which AI-PM shape are we assessing against? Picking the twenty postings is half the exercise.
2. **Collect the twenty.** Source, archive date, URL, and raw text — keep the originals, not your summary.
3. **Extract three surfaces.** Common (≥60% of postings mention it), distinctive (10–59%), silence (<10% or absent).
4. **Self-assess against each surface item.** Three-level scale, with evidence from your actual PM work — not aspiration.
5. **Prioritize gaps.** The gap plan is short and ruthless; this is where the exercise earns its cost.
6. **Produce the artifact.** A single worksheet you re-read before every AI-PM interview for the next six months.

Grounding. The technical-fluency portion of the interview surface anchors to **NIST AI RMF** sub-categories — notably **GOVERN 1.1 / GOVERN 1.4 / GOVERN 4.1** (policies, lifecycle, culture), **MAP 1.1 / MAP 2.1 / MAP 3.1 / MAP 5.1** (purpose, task, benefits, impacts), **MEASURE 1.1 / MEASURE 2.3 / MEASURE 2.6** (metrics, pre-deployment assurance, safety), and **MANAGE 2.4** (deactivation) — because interviewers ask about these themes whether or not they name the framework. Security-and-risk topics anchor to **OWASP Machine Learning Security Top 10** and **MITRE ATLAS**; a candidate who can name at least ML03 / ML06 / ML09 and AML.T0051 / AML.T0057 fluently in a case walk passes the "AI-PM technical fluency" bar most postings describe implicitly. Only these three sources are authoritative in the solution. Posting counts, company names, salary ranges, role mixes, gap percentages, and the 20-posting cohort composition are instructional context and must be re-sourced by any learner running the exercise.

## 2. Worked answer and implementation

### 2.1 Framing — which AI-PM shape?

Before the PM opens LinkedIn, they write one paragraph answering the question: *what kind of AI PM am I preparing to interview as?* Twenty postings scraped at random are twenty postings for twenty different jobs; the interview surface they imply is the union of all of them, which is nobody's job.

The running PM writes this paragraph:

> I'm an applied-AI PM with two years inside the Drafter pod (one LLM-feature launch, one 90-day model upgrade, one responsible-AI review). I am preparing to interview for applied-AI PM roles at companies with 200–5,000 employees, either shipping an LLM-powered feature inside an existing product or building a net-new AI product. I am **not** preparing for: platform-PM roles (I haven't owned an internal LLM gateway), model-safety / policy roles (I don't have the research grounding), growth-PM roles that only tangentially touch AI, or frontier-lab research-PM roles (my experience is applied).

This paragraph does three things at once:

- It defines the **search shape** (title keywords, company-size band, product shape).
- It defines the **ruled-out shapes** so the PM doesn't collect postings that pull their gap plan sideways.
- It makes the self-assessment that follows interpretable: "I rate myself 2/3 on evaluation design" means 2/3 *against the applied-AI PM surface*, not against the industry.

The ruled-out list is the move most learners skip. Without it, a platform-PM-only skill (e.g., "owns the internal LLM gateway and its SLOs") appears in 3 of 20 postings, the PM self-rates 1/3, and it becomes a top-priority gap — when the right response was to drop those postings.

### 2.2 Collecting the twenty

Twenty is the number for a reason. Fewer than 15 and the "surface" is noise from the specific postings in the sample; more than 30 and the PM spends longer collecting than extracting, and the diminishing returns are visible at ~25.

The collection rule: **archive the raw posting**, not your summary. A PM's first instinct is to read a posting and type notes; a week later the notes are all you have and you can't re-check. Store the raw text (and the URL and the capture date) in a folder that survives the company taking the posting down.

Sources the PM used, with counts:

| Source | Count | Why |
|---|---|---|
| Direct company careers pages (through referrals or interest lists) | 9 | Most honest — no aggregator template. |
| LinkedIn job search ("AI product manager", filtered to the target band) | 5 | Highest volume, lowest signal per posting. |
| Specialist AI/ML job boards | 3 | Narrower surface; easy to over-weight. |
| Role-specific communities (Discord, Slack, newsletters) | 2 | Highest signal, lowest volume. |
| Postings from companies on the PM's "interest list" | 1 | Anchor; included knowing it's a sample-of-one. |
| **Total** | **20** |  |

Three constraints the PM applies while collecting, to protect the sample:

1. **No more than four postings from any single company.** If one company's hiring page has ten AI-PM roles, four is the cap. Otherwise that company's style defines the "surface."
2. **No more than six postings from any single company-size band.** The PM's search is 200–5,000 employees; within that, they diversify.
3. **Date the capture.** Postings change, and more importantly, the surface itself moves — a posting captured 6 months ago describes a different surface than one captured yesterday. Capture dates within a ~6-week window.

### 2.3 Extracting three surfaces

The PM reads all 20 postings in one sitting, then re-reads with a coding template. The template is deliberately simple: for each posting, every **requirement** (a "must have" or "you have shipped" or a required-years line) and every **responsibility** (a "you will ..." line) is tagged with one of ten topic buckets:

| # | Bucket | What belongs here |
|---|---|---|
| T1 | **ML/LLM technical fluency** | Tokens, prompting, RAG, fine-tuning, evaluation methods, model families, latency / cost trade-offs. |
| T2 | **Eval & measurement** | Offline eval design, online A/B, human eval, pairwise LLM-as-judge, drift detection. |
| T3 | **Responsible AI & risk** | NIST AI RMF, OWASP ML, ATLAS, policy, privacy, legal, incident response, red-teaming. |
| T4 | **PM fundamentals (AI-agnostic)** | Discovery, roadmapping, PRDs, metrics, launch, prioritization, user research. |
| T5 | **Cross-functional leadership** | Working with engineers / scientists / design / legal / sales; scoping for ML engineers; stakeholder management. |
| T6 | **Strategy & market** | Market sizing, competitive, build/buy/partner, pricing, OKRs, portfolio, bets. |
| T7 | **Data & infrastructure context** | Data pipelines, labeling, warehouse, feature stores, MLOps terminology. |
| T8 | **Domain expertise** | The vertical: healthcare, fintech, support, legal, sales, dev-tools, etc. |
| T9 | **Communication & narrative** | Writing, exec presence, customer storytelling, long-form documentation. |
| T10 | **Experience signals** | Years, team-size managed, launches shipped, specific credentials ("managed a $Xm ARR line"). |

The extraction produces, for each posting, a mapping from its requirement/responsibility lines to these buckets. Aggregated across 20 postings, three surfaces emerge:

**Common surface** — items mentioned in ≥60% of postings (12+):

| Item | Count /20 | Bucket | What it usually sounds like |
|---|---|---|---|
| Ship an LLM-powered product or feature (at least one) | 18 | T1 | "Experience launching an AI/LLM-powered product" |
| Define success metrics and run A/B or offline evals | 17 | T2 | "Design and run evaluation frameworks" |
| Translate business problems into ML tasks | 15 | T1 / T5 | "Translate business needs into ML-tractable problems" |
| Write PRDs / specs clear enough for ML engineers | 15 | T4 / T5 | "Author crisp product specs for AI/ML engineers" |
| 3–5 years of PM experience (or senior-equivalent) | 14 | T10 | "Senior PM / Staff PM with 5+ years" |
| Roadmap and prioritize an AI-feature portfolio | 13 | T4 / T6 | "Own the roadmap for AI capabilities" |
| Work with cross-functional ML/engineering teams | 20 | T5 | "Partner with ML, eng, design" (literally every posting) |
| Customer discovery for AI use-cases | 12 | T4 / T8 | "Deeply understand customer workflows" |

**Distinctive surface** — items in 10–59% of postings; where the real sorting happens:

| Item | Count /20 | Bucket | Cluster signal |
|---|---|---|---|
| Hands-on with prompt engineering / RAG patterns | 11 | T1 | Applied-feature PMs; the PM's center cluster. |
| Responsible-AI / policy fluency (NIST, OWASP, legal) | 10 | T3 | Enterprise / regulated clusters. |
| Cost / latency / unit-economics for LLM features | 9 | T1 / T6 | Scale-up and finance-pressured clusters. |
| Agent design, HITL, autonomy decisions | 8 | T1 / T4 | Agent-centric products. |
| Red-teaming / adversarial eval | 7 | T2 / T3 | Security-leaning and frontier-adjacent. |
| Drift / monitoring / production AI ops | 7 | T2 / T7 | Platform-PM-leaning. |
| Vertical-domain fluency (support, fintech, health) | 6 | T8 | Vertical SaaS; the PM has one of these (support). |
| Managed a team of PMs | 4 | T10 | Director / Head cluster — out of scope per §2.1. |
| Owned an internal LLM gateway / platform SLOs | 3 | T7 | Platform cluster — out of scope per §2.1. |
| ML / data-science degree or equivalent | 2 | T10 | Research-adjacent; rare, specific. |

**Silence surface** — items mentioned in <10% of postings, **and** items the PM assumes are asked for but actually are not:

| Item | Count /20 | Silence type |
|---|---|---|
| "Can code" / build prototypes (explicit requirement) | 3 | Mostly absent — prototyping shows up as a skill but almost never a bar. |
| "Deep-learning theory" | 1 | Rare — applied PMs are not asked to re-derive attention. |
| "Formal statistics training" | 1 | Rare — eval-literate is enough. |
| Specific model-family fluency ("must know GPT-4 / Claude / Gemini") | 0 | Postings stay model-agnostic. |
| Patents / publications | 0 | Not a bar for applied PMs. |
| Public writing / community presence | 2 | Signal, not a bar. |

The silence surface is the one that saves preparation time. The running PM, left to their own guesses, would have spent a week brushing up on attention / transformer internals; the postings say that time is better spent on cost / latency / unit-economics (which 9 of 20 explicitly ask for).

### 2.4 The self-assessment matrix

Now the PM rates themselves, per surface item, on a three-level scale:

| Level | Meaning | Evidence form |
|---|---|---|
| **1 — I've read about it** | I can define the term, follow a conversation, not lead one. | Passage, chapter, or framework I've read; no artifact. |
| **2 — I've done it once** | I have one artifact in my history that demonstrates it. | Named artifact (ticket, PRD, eval, memo) with a date. |
| **3 — I've done it enough to teach it** | I have multiple artifacts; I have taught it to another PM, written about it, or made a repeatable process. | 2+ named artifacts + teaching evidence. |

The running PM fills in the matrix for the common and distinctive surfaces (the silence surface is skipped — rating yourself on things postings don't ask for is a distraction).

```
──────────────────────────────────────────────────────────────────────
Self-Assessment: Applied-AI PM Interview Surface
PM (self):      <name>        Date: 2026-MM-DD
Search shape:   applied-AI PM, 200-5000 FTE, LLM-in-product
Source:         20 postings captured 2026-MM to 2026-MM (archived)
──────────────────────────────────────────────────────────────────────

COMMON SURFACE (≥60% of postings)

#  Surface item                                           Rate  Evidence
───────────────────────────────────────────────────────────────────────
C1 Ship an LLM-powered product or feature                  3    Drafter v1 launch; mod-004 prototype; mod-008 research
C2 Define success metrics; run A/B or offline evals        3    Drafter 50-ticket eval; 90-day upgrade A/B
C3 Translate business problems into ML tasks               3    mod-010 ex-01 spec; Drafter framing doc
C4 Write PRDs / specs crisp enough for ML engineers        3    Drafter spec; mod-003 PRDs; mod-010 ex-01
C5 3-5 years of PM experience                              3    Six years (written on resume, verifiable)
C6 Roadmap and prioritize an AI-feature portfolio          2    Drafter v1 → v1.1 → v2 planning; mod-005 roadmap
C7 Work with cross-functional ML / eng teams               3    Six people at Drafter pod; mod-010 ex-02 cross-org walk
C8 Customer discovery for AI use-cases                     2    mod-008 support engineer interviews (N=12)

DISTINCTIVE SURFACE (10-59% of postings)

#  Surface item                                           Rate  Evidence
───────────────────────────────────────────────────────────────────────
D1 Hands-on with prompt engineering / RAG patterns         2    mod-007 fluency; Drafter prompt v1; no RAG shipped
D2 Responsible-AI / policy fluency (NIST, OWASP, legal)    3    mod-009 ex-01 / ex-02; Legal / Sec sign-off chain
D3 Cost / latency / unit-economics for LLM features        2    Drafter $0.05/call constraint; one upgrade trade
D4 Agent design, HITL, autonomy decisions                  3    mod-006 four autonomy levels; Drafter kill-switch
D5 Red-teaming / adversarial eval                          2    Drafter 20-pattern injection suite; one red-team
D6 Drift / monitoring / production AI ops                  2    Drafter weekly eval; no on-call rotation
D7 Vertical-domain fluency (support)                       3    Two years in support tooling
D8 Managed a team of PMs                                   OUT  Ruled out per search shape
D9 Owned an internal LLM gateway / platform SLOs           OUT  Ruled out per search shape
D10 ML / data-science degree                               1    No degree; some ML coursework
──────────────────────────────────────────────────────────────────────
```

Two rules the PM applied while rating:

- **Honest about the "1".** A "2" with no named artifact is a "1." The PM caught themselves twice rating a "2" based on "I've seen a teammate do it well" — that's a 1.
- **"Teach it" means teach it to another PM.** Not: "I've explained it in a stand-up." Teaching evidence is a document, a workshop, or a repeatable artifact (mentoring notes, a runbook you authored).

### 2.5 The gap plan

The self-assessment alone is not the deliverable. The deliverable is a **short, ruthless gap plan**: which 3–5 gaps the PM will actually address before the interview loop, and how.

The running PM's gap plan:

```
──────────────────────────────────────────────────────────────────────
Gap Plan — 90 Days Before Target Interview Loop
──────────────────────────────────────────────────────────────────────
Priority gaps (will close):

G1 [D1 Prompt engineering / RAG patterns: 2 → 3]
   Why:   11/20 postings; my best cluster; weakness blocks 55% of
          surface. One current artifact (Drafter prompt); need a
          second non-Drafter one and teaching evidence.
   How:   Build a RAG-over-eval-notes prototype (mod-004 toolkit);
          write a 2-page "RAG patterns we considered and rejected"
          memo for the Drafter pod; publish an internal brown-bag.
   Done:  Memo circulated; brown-bag held; prototype demo'd.

G2 [D3 Cost / latency / unit-economics: 2 → 3]
   Why:   9/20 postings and a near-universal topic in case walks;
          I have one trade (Drafter) but not a reusable framework.
   How:   Write the "LLM cost framework we use" one-pager; draft
          a case-walk answer ("you have a $0.20/call feature and
          a $0.05 budget — what do you do?") that I can perform
          in 7 minutes without notes.
   Done:  One-pager; dry-run with mentor; case walk timed under 7 min.

G3 [C8 Customer discovery for AI use-cases: 2 → 3]
   Why:   12/20 postings; I have one project (Drafter / mod-008);
          need a second and a reusable interview guide.
   How:   Run a 5-interview study on an adjacent workflow (ticket
          triage, not drafting); write the discovery report;
          refactor my mod-008 synthesis into a reusable template.
   Done:  Report circulated; template shared with another PM.

Priority gaps (will NOT close now, documented):

G4 [D6 Drift / monitoring / production AI ops: 2 → 3]
   Why NOT: valuable, but closing it requires on-call exposure I
            can't manufacture in 90 days; I will frame my "2" as
            a known gap in the interview rather than fake a "3."

G5 [D10 ML degree]: 1 → 1
   Why NOT: not a bar in 18/20 postings; preparing is miscalibrated.

Lessons from the ruled-out column:
   D8 (manage team of PMs) and D9 (platform / gateway) are NOT my
   next job. If a posting makes either a bar, I don't apply.
──────────────────────────────────────────────────────────────────────
```

The gap plan is short *on purpose*. Three closable gaps in 90 days is realistic; five is the ceiling. A gap plan with eight items is a gap plan nobody executes.

### 2.6 What the PM refuses to decide from the exercise

Equally load-bearing: the two decisions the PM **does not** make from the 20-posting data.

- **Which companies to apply to.** The posting sample is for *surface extraction*. The question "should I apply to Company X" needs the posting plus company research plus people-you-know — the posting alone is not a decision input.
- **Compensation targets.** Salaries in postings are ranges meant for recruiter-screen filtering, not salary negotiation; a benchmarking exercise is a different artifact that needs more postings and compensation surveys, not these 20.

Naming these refusals is part of the worked answer because learners frequently try to reuse the 20-posting artifact for both; the artifact isn't shaped for either.

## 3. Validation steps

1. **Framing sanity.** Read §2.1 aloud to another PM. They should be able to predict the rough shape of the 20 postings before you show them. If the framing surprises them, it was too broad.
2. **Collection audit.** List the 20 postings with (company, title, date, source, archive location). Count unique companies — if it's fewer than 12, your sample is clustered and the surface is noisier than it looks.
3. **Coverage check.** For every surface item at count ≥10, point to the actual postings that mention it (line reference or quoted phrase). If you can't produce three concrete citations per item, the count is a hallucination.
4. **Silence-surface check.** For every item you *assumed* would be in the surface but isn't, note it. This is where preparation time is saved; a self-assessment with no silence-surface entries is a self-assessment that did not stress-test its priors.
5. **Evidence audit on the "3"s.** For every self-rating of 3, confirm at least two artifacts + a teaching artifact exist and are linkable. One un-linkable "3" is enough to re-rate.
6. **"1 vs 2" audit.** For every "2," confirm the evidence is *yours*, not a teammate's or your manager's. A 2 earned by proximity is a 1.
7. **Gap plan budget.** For each priority gap, confirm it fits in the stated window (hours/week × 90 days) with a 20% slack buffer. A plan that uses 100% of the budget on paper uses 150% in reality.
8. **"Will NOT close" discipline.** Confirm that at least one surface item in the 2-range is on the explicit *not-closing* list. If everything is a priority, nothing is.
9. **Ruled-out consistency.** Re-read §2.1's ruled-out list against the gap plan. If a gap closes a ruled-out skill, either the ruled-out list is wrong or the gap doesn't belong.
10. **Six-week freshness test.** Date the whole artifact. Re-run the posting sweep (just the counts, not the extraction) in six weeks; if the common surface moves by ≥2 items, redo the assessment.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Framing paragraph exists and names the ruled-out shapes | No framing | Target shape stated | Target + explicit ruled-out list |
| 2 | 20 postings collected with raw text archived | <15 or no archive | 20, archived, dated | Also: ≤4-per-company cap, ≤6-per-size-band cap, ≤6-week capture window |
| 3 | Source diversity | 1 source | 3+ sources, counts given | Also: an "interest-list" anchor explicitly flagged as N=1 |
| 4 | Coding template applied to all postings | Ad hoc | 10 buckets used consistently | Also: requirement vs. responsibility split, with counts |
| 5 | Three surfaces produced with counts | Only "common" | Common + distinctive + silence | Also: cluster signals on distinctive items |
| 6 | Self-assessment rated on 3-level scale with evidence | Ratings only | Ratings + one artifact each | Ratings + 2+ artifacts + teaching evidence on each "3" |
| 7 | "Honest 1" discipline | Everything inflated | At least one honest downgrade | Two or more honest downgrades documented |
| 8 | Gap plan ≤5 items with how/done definitions | No gap plan | Plan exists | Each gap has hours budget + "done" criterion + mentor check |
| 9 | Explicit "will NOT close" items | None | At least one | Each with a reason tied to the framing |
| 10 | Artifact is dated, sourced, re-run cadence set | Undated | Dated | Dated + 6-week re-run on calendar |

## 5. Common mistakes

- **Starting from your resume.** The exercise is about the postings; the resume is for the interview itself. A self-assessment that is secretly the resume reorganized is a self-assessment that will miss every surface item the resume forgot to brag about.
- **Collecting only dream-company postings.** Four postings from the same frontier lab over-sample one company's house style. The surface becomes that company's job-description template, not the AI-PM market.
- **No ruled-out list.** Every posting adds some surface items; without a ruled-out list, platform-only or research-only items slip into the gap plan and the PM prepares for the wrong job.
- **Summarizing instead of archiving.** The PM reads postings, takes notes, and never saves the raw text. Six weeks later the "common surface" is undefendable because the original source is gone.
- **Rating "I could talk about it" as 2.** 2 requires an artifact with a date. "I could talk about it" is 1.
- **Rating "I've seen my manager do it" as 2.** Proximity is not experience. Downgrade.
- **Over-wide gap plan.** Nine priority gaps in 90 days is a reading list, not a plan. Cap at 5; aim for 3.
- **Confusing bars with signals.** "Public writing" appears in 2/20 postings — it's a signal, not a bar. A gap plan that spends 30 hours on a Substack is a gap plan that cost the three closable gaps.
- **Treating the self-assessment as a performance review.** The matrix is for the next ninety days of interview prep; it is not a career statement. Self-criticism is the point, not a personality trait.
- **Shipping the artifact once and never re-running.** The surface moves. A sweep six months old is nostalgia, not preparation; re-run the counts on the common-and-distinctive buckets quarterly.
- **Hiding the artifact.** The sheet works if the PM re-reads it the night before each interview to re-ground on the actual surface. A gap plan kept in the drawer is a gap plan that doesn't pay for itself.
- **Letting the gap plan become a learning plan.** The gap plan closes gaps against an *interview surface*, not against the full craft. Exercise 03 (deliberate practice, 12 months) is where the broader learning plan lives; this artifact is deliberately narrow.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — anchors the technical-fluency portion of the interview surface. An applied-AI PM is expected to recognize and discuss **MAP 1.1** (purpose and context), **MAP 2.1** (task and method selection), **MAP 3.1** (benefits documentation), **MAP 5.1** (impact identification), **MEASURE 1.1 / 2.3 / 2.6** (metric selection and pre-deployment assurance), **GOVERN 1.1 / 1.4 / 4.1** (policies, lifecycle, culture), and **MANAGE 2.4** (deactivation mechanisms) — even when the posting does not name the framework explicitly. https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors the security / risk surface a candidate is expected to discuss. At minimum, fluency with **ML03 Model Inversion**, **ML06 AI Supply Chain Attacks**, and **ML09 Output Integrity Attack** lets a candidate answer "what could go wrong with this feature?" without hand-waving. https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — pairs with OWASP ML on adversary-oriented surface items. **AML.T0051 LLM Prompt Injection** and **AML.T0057 LLM Data Leakage** are the two entries that come up most often in applied-AI interview case walks. https://atlas.mitre.org/

<!-- The 20-posting count, the per-company and per-band caps, the six-week capture window, the ten-bucket coding template, the common / distinctive / silence percentage thresholds (60% and 10%), the specific surface-item counts (18/20, 17/20, …), the running PM's six-year experience and Drafter history, the gap-plan budget ("3 closable gaps in 90 days, cap at 5"), and the artifact cadence ("re-run counts quarterly") are instructional context chosen so the exercise has concrete values to score against. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 / mod-009 / mod-010 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; a learner running the exercise should keep the six-move structure, the three-surface extraction, the honest-rating discipline, and the short / ruthless gap-plan shape. The specific numbers (20 postings, 10 buckets, 3 priority gaps) are defensible defaults, not hard requirements. -->
