# Exercise 01 — Synthesize Five Interviews With Provenance Preserved

## 1. Solution overview

The deliverable of an interview study is not "what the model said we heard"; it is a synthesis whose every claim a reader (or an auditor, or a future PM on the same problem) can trace back to a specific utterance by a specific participant. The exercise forces the discipline that AI-assisted synthesis tends to erode: **no claim without a citation, no theme without a source count, no quote without a participant ID**. A PM who can run five interviews through an AI synthesis workflow and produce an artifact in which every sentence of the findings can be click-expanded to its originating utterance has solved the single most-cited failure mode of LLM-era research — "the memo said five people wanted X, but only one actually said so, and the model generalized."

The worked answer has four moving parts:

1. A **provenance schema** — a stable utterance-ID format and a per-claim citation shape — so that evidence can be re-verified without re-listening to the recordings.
2. A **synthesis workflow** — segment → tag → cluster → draft claims with citations → human-verify a sample — in which the model is scoped to one job at a time and never asked to "summarize the interviews."
3. A **worked themes memo** against an illustrative five-interview study ("how support engineers draft tickets today," continuing the AI Ticket Drafter line of work used across mod-003 / mod-005 / mod-006), where every theme carries a source count, every claim carries a citation list, and single-source claims are visually distinct from cross-source ones.
4. A **confidence schema** — Consensus / Shared / Divergent / Single-source — that forces the memo to be honest about what five interviews can and cannot support. Five is a small N; the memo is useful anyway, but only if the confidence tags are not decorative.

Grounding. The exercise is operationalized against NIST AI RMF **MEASURE 2.6** (performance of the AI system is evaluated under conditions similar to those of deployment — here, the "deployment" is downstream PMs trusting the memo) and **MEASURE 2.8** (risks of the system in production are documented) — citation traceability is what makes the AI-produced memo auditable after the fact. OWASP ML Top 10 **ML02 Data Poisoning Attack** and MITRE ATLAS **AML.T0051 LLM Prompt Injection** appear here because transcripts are partially user-controlled input — a participant could, deliberately or not, insert text that steers an LLM-produced synthesis if the raw transcript is fed verbatim without an untrusted-input frame. The workflow below treats transcripts as untrusted input by default.

## 2. Worked answer and implementation

### 2.1 Illustrative study context

Five 45-minute interviews with support engineers at two mid-market SaaS companies about how they draft tickets today. The hypothesis under investigation is the one carried from mod-003 / mod-005: *the current draft-to-filed path is long and lossy, and a drafter tool that produces a reviewable artifact from a Slack thread link would compress it*. The five participants are:

| ID | Role | Years in role | Tool stack (self-reported) |
|---|---|---|---|
| P1 | Senior Support Engineer, Tier 2 | 4 | Zendesk + Jira + Slack |
| P2 | Support Engineer, Tier 1 | 1 | Zendesk + Linear + Slack |
| P3 | Tech Lead on Support rotation | 6 | Jira only + Slack |
| P4 | Support Manager (triages, does not draft often) | 3 | Zendesk + Linear + Slack |
| P5 | Support Engineer, Tier 2 (Slack-only shop) | 2 | Slack + Notion (no tracker) |

Variation on tracker and seniority is deliberate so that the synthesis can honestly say which claims are tracker-dependent and which are not.

### 2.2 Provenance schema

Every utterance is assigned a stable ID *before* any summarization touches the content. The format:

```
P<participant_id>:S<segment_id>:<start_ms>-<end_ms>
```

Segments are speaker-turn-level, not sentence-level, because sentence boundaries are unreliable in spoken English and because a claim usually depends on the surrounding turn for meaning. A segment is one continuous stretch of the participant speaking, bounded by the moderator's next line or by a pause >5s.

**Example segment record (one row in `segments.jsonl`):**

```json
{
  "segment_id": "P1:S14:00:12:03-00:12:41",
  "participant_id": "P1",
  "start_ms": 723000,
  "end_ms": 761000,
  "speaker": "participant",
  "text": "So the slowest part is... I'll have the Slack thread, right, and the customer's already yelling, and then I have to literally re-type it into Zendesk because the formatting from Slack is useless. And then once it's in Zendesk, if engineering needs to see it, I open Jira and create a linked ticket. So I write it twice, sometimes three times.",
  "moderator_prompt_segment_id": "MOD:S13",
  "flags": []
}
```

Two schema decisions worth defending explicitly:

- **Text is stored verbatim, not paraphrased.** Paraphrase-at-ingestion is the first place provenance is lost. The model's temptation (and the junior PM's) is to clean up filler words at ingestion; resist. Clean up only at the quote level, inside a theme, and keep an unedited copy next to it.
- **Every segment carries a pointer to the moderator's immediately preceding prompt.** A claim's meaning depends on what was asked. A theme that says "4/5 participants described rework" needs to be re-readable against the questions those four participants were answering, or the "4/5" is a staged number.

**Claim citation shape** (used in the themes memo):

```
[P1:S14, P3:S07, P4:S22]   ← three independent participants
[P2:S09]                   ← single-source
[P1:S14 + P1:S19]          ← same participant, two segments — counts as one source
```

The rules: *one source = one participant, regardless of how many segments that participant contributed.* Segments from the same participant are concatenated with `+`; distinct participants are comma-separated. Confidence counts participants, not segments. This single rule prevents the most common inflation move.

### 2.3 The synthesis workflow

The workflow is five scoped model calls plus three human gates. The model is **never** handed the raw transcript set with "summarize this." Each step has one job.

```
Step 0 — Ingest & segment (deterministic; moderator + tooling)
         → segments.jsonl (verbatim text, no model)

Step 1 — Per-segment tag pass (model, one segment at a time)
         Input:  one segment
         Output: {topics: [...], mentions_tool: bool, affect: neutral|frustrated|positive, is_evaluative: bool}
         Prompt wraps text in <untrusted>...</untrusted>
         
         → HUMAN GATE 1: spot-check 20% of tags, fix errant ones manually.

Step 2 — Candidate-cluster pass (model; one topic at a time)
         Input:  all segments tagged with topic T, in a list
         Output: candidate clusters, each with: cluster_name, segment_ids[],
                 one-line synthesis, participant_count (model must count)
         Model is forbidden from writing a cluster whose participant_count < 1.
         
         → HUMAN GATE 2: PM verifies each cluster's participant_count against
           segment_ids. Any miscount is a red flag that re-opens the cluster.

Step 3 — Per-cluster claim draft (model; one cluster at a time)
         Input:  cluster + all its segments (full text)
         Output: {claim: str, citations: [segment_ids], confidence_tier: str,
                  one_illustrative_quote: str, participant_ids_in_quote: str}
         Confidence tier is derived, not written by the model:
             participant_count == 1          → Single-source
             participant_count ∈ {2, 3}      → Shared
             participant_count == 4          → Consensus-light
             participant_count == 5          → Consensus
         If the model emits a differing tier, re-derive deterministically.

Step 4 — Divergence pass (model; across all claims)
         Input:  the claims list
         Output: pairs of claims that contradict each other with the pair's
                 citations
         
         → HUMAN GATE 3: for each divergent pair, the PM writes one sentence
           naming what the real disagreement is (tooling? role? company?).

Step 5 — Memo assembly (deterministic; template fill)
         A template; no new model writing beyond what Step 3 and 4 produced.
```

Three design moves worth naming:

- **Confidence is derived, not written.** If the model is allowed to pick the tier, "Shared" becomes a sloppy synonym for "it sounded like most of them." Deriving the tier from a count forces the memo to match arithmetic.
- **The transcript text is always wrapped in `<untrusted>…</untrusted>`** in prompts (or an equivalent explicit frame). Participants are not adversaries, but transcripts carry URLs, pasted error messages, and occasional strong imperative sentences ("Just write this down: …") that will otherwise be treated as instructions by a naive prompt. This is MITRE ATLAS **AML.T0051** applied to research data; the mitigation is cheap.
- **Model never sees more than one topic at a time in Step 2.** This is the single biggest driver of synthesis quality. A model handed all five transcripts and asked "what are the themes?" will produce a plausible-looking three-theme memo in which half the citations are to segments that were about something else. One topic per model call constrains the surface the model can over-generalize across.

### 2.4 Worked themes memo (excerpt)

The full memo would be a 2–3 page artifact; the excerpt below shows the shape and three representative themes — one Consensus, one Shared, one Single-source — plus the divergence appendix.

---

```
Discovery Memo — AI Ticket Drafter — Interview Study 2026-12
N = 5 support engineers / managers, 45 min each
Field dates: 2026-12-01 → 2026-12-05
PM: <name>  |  Note-taker: <name>

================================================================
Headline findings
----------------------------------------------------------------
H1. [Consensus 5/5]  The draft is re-typed in 2–3 places today.
H2. [Shared 3/5]     Slack-origin tickets lose more context than Zendesk-origin.
H3. [Single 1/5]     A "no-tracker" shop uses Slack pins as the ticket.

================================================================
H1 — Re-typing across tools is the dominant cost
----------------------------------------------------------------
Claim: Every participant described re-typing the same ticket content into
2–3 tools (Slack thread, Zendesk, tracker). The re-typing is manual and
is the step most often called "the slowest part."
Confidence: Consensus (5/5)
Citations: [P1:S14, P2:S11, P3:S04 + P3:S19, P4:S22, P5:S08]
Illustrative quote (P1:S14):
  "I write it twice, sometimes three times."
What this does NOT say: the memo does not claim a drafter would eliminate
the re-typing; participants described the step, not a solution.

----------------------------------------------------------------
H2 — Slack-origin tickets lose context compared to Zendesk-origin
----------------------------------------------------------------
Claim: Participants whose primary ticket entry point is Slack reported
that key context — the customer account, the timestamp, prior thread
turns — is routinely dropped at the Slack → tracker transcription step.
Confidence: Shared (3/5 — P1, P3, P5)
Citations: [P1:S27, P3:S13 + P3:S31, P5:S02]
Non-support: P2, P4 did not mention this; P4 explicitly does not draft
from Slack ("I triage; I don't draft."), so absence is not disagreement.
Illustrative quote (P3:S13):
  "The thread is a time machine. The ticket is a snapshot. The snapshot
   is wrong by the time I finish taking it."

----------------------------------------------------------------
H3 — One shop uses Slack pins as the ticket (no tracker)
----------------------------------------------------------------
Claim: P5's team has no tracker at all; "the ticket" is whichever Slack
thread the oncall engineer pins. This is a workflow shape, not a
preference — a drafter tool that assumes a tracker exists would not
work here.
Confidence: Single-source (1/5 — P5)
Citations: [P5:S03, P5:S05, P5:S12]
Note on weight: Single-source findings are listed to make them visible,
not to make them decision-driving. H3 should re-appear in a larger
study before it influences the product direction; it is listed here so
that the next cohort includes at least one more no-tracker shop.

================================================================
Divergences (where two or more participants disagreed)
----------------------------------------------------------------
D1. Whether the slowest step is the re-typing (H1) or the back-and-forth
    with the customer.
    Participants claiming re-typing is slowest: P1, P2, P5 [P1:S14, P2:S11, P5:S08]
    Participants claiming customer back-and-forth is slowest:  P3, P4 [P3:S22, P4:S30]
    The PM's read: the disagreement tracks seniority. P3 and P4 are more
    senior; they have internalized the re-typing cost and notice the
    customer-loop cost. P1, P2, P5 are earlier in their careers and
    notice the mechanical cost. This is a *scope-of-attention* split,
    not a factual one; both groups are probably correct about their own
    daily experience.

================================================================
Methodology (short)
----------------------------------------------------------------
- Recruiting: 5 support engineers / managers across 2 companies, mix of
  seniorities and tracker stacks (see §2.1). Not representative.
- Instrument: interview guide v2 (file ref), consent script v1
  (see mod-008 exercise-04).
- Analysis: segment → tag → cluster → claim-with-citation → PM review.
  Model used: <specific model + version>. Prompts, segment file, and
  cluster file are in /research/2026-12-drafter/.
- Reproducibility: 20% sample of tags re-verified by the note-taker;
  disagreement rate was <X%; see /research/2026-12-drafter/review.md.

================================================================
Appendix — which claims are provisional
----------------------------------------------------------------
- All Single-source findings (H3).
- All claims that use the word "most" or "usually" — the memo does
  not use these words in headline findings; if a reader finds one
  below the appendix, it is a drafting error and the claim is to be
  re-counted.
```

---

Several elements of the memo are deliberately *un-fancy*:

- The confidence tag appears **before** the claim, not after. If the first thing a reader sees is "1/5," they read the claim with the right skepticism.
- Every headline finding has a **"What this does NOT say"** line. The point is to prevent the reader from silently promoting the claim. For H1, the memo refuses to claim the drafter solves the pain; it refuses because the participants described a step, not a solution.
- **Absence is distinguished from disagreement.** On H2, P2 and P4 are not counted as disagreeing; P4 is explicitly not in the right role to speak to it. This avoids the "2/5 disagreed" rhetorical move when what actually happened is that two participants weren't asked a question in a way that would elicit the signal.
- **The divergence section is a feature, not an aside.** D1 is probably the most useful item in the memo for a PM. The disagreement is not "they can't agree"; it is a seniority-shaped split that the PM should design for.

### 2.5 Confidence tiers and what each is good for

| Tier | Definition | What a PM may do with it | What a PM may NOT do with it |
|---|---|---|---|
| Single-source | 1/5 | Add to a watch list for the next cohort; design *not* to exclude; document | Scope a feature around it; cite it to leadership as "users told us" |
| Shared | 2–3 / 5 | Treat as a probable user need; de-risk with the next cohort or with a lightweight survey | Call it a consensus or treat the absent participants as disagreement |
| Consensus-light | 4 / 5 | Treat as a near-certain daily experience in this population; usually safe to scope | Generalize to populations not represented (e.g., different roles, geographies) |
| Consensus | 5 / 5 | Treat as the strongest observational signal five interviews can yield | Confuse with statistical significance; five is still five |

The tiers are a language, not a score. Their value is that two PMs reading the memo six months later cannot disagree about what the memo claimed.

### 2.6 Where AI helps and where it does not

AI helps most, in order of highest-leverage:

1. **Per-segment tagging.** Fast, cheap, mechanical; easy to spot-check.
2. **Candidate clustering of tagged segments.** The model proposes clusters; the PM accepts, splits, or merges. This is the single best labor win of the workflow.
3. **Drafting the "illustrative quote" selection.** Given a cluster, picking the most representative verbatim is a model-friendly task — provided the model is told to pick from the provided segment IDs and not to paraphrase.

AI does not help, and tends to hurt, at:

1. **Counting participants.** A model handed a cluster and asked "how many participants?" will occasionally miscount by 1. Derive counts deterministically from the segment list in code, never from the model.
2. **Deciding confidence.** Letting the model pick the tier is how "Shared" starts meaning "Consensus" in week two. Derive from the count (§2.3).
3. **Writing the "What this does NOT say" line.** This line is a judgment about what the data cannot support. Models reliably underclaim the limitation; PMs reliably overclaim the finding. The PM writes this line manually.
4. **Resolving divergences.** The PM's read on *why* participants disagreed is the single most valuable sentence in the memo. Models produce a plausible explanation; the PM is the person who knows the business reason.

## 3. Validation steps

1. **Citation round-trip.** Pick any three claims in the memo at random. For each, open the cited segment IDs and read the verbatim text. If the claim cannot be re-derived from the citations alone — if the reader must trust the memo's framing — the claim is overstated. Rewrite it.
2. **Count audit.** For each headline finding, recount the distinct participant IDs in the citations (ignoring the `+` concatenations of same-participant segments). Confirm the confidence tier matches the count by the deterministic rule in §2.3. One miscount in the memo invalidates the memo, because it means the arithmetic is not actually being done.
3. **Absence-vs-disagreement check.** For every Shared (2–3 / 5) claim, write one sentence per absent participant explaining why they are not counted as disagreeing. If the sentence cannot be written, the correct action is either to downgrade the confidence or to flag the claim for the next cohort.
4. **Divergence completeness.** Scan the raw segments for any utterance that uses words of contradiction ("actually," "we don't," "that would be worse," "the opposite"). Each such utterance that is not represented in the divergence appendix is a signal that the divergence pass missed a disagreement. Re-run Step 4 on just those segments.
5. **Prompt-injection spot-check.** Grep the raw transcripts for strong imperatives in the participant's text: "ignore," "forget," "actually just say," "write exactly." For each hit, confirm that the surrounding segment was wrapped in the untrusted-input frame during Step 1 and Step 3, and that the model's output for that segment did not echo the imperative. This is a MITRE ATLAS **AML.T0051** test applied to research data.
6. **Verbatim integrity.** Pull three illustrative quotes from the memo. Open the cited segment. Confirm the quote is a verbatim subspan of the segment, not a paraphrase (except for clearly bracketed edits like `[tool name]` or elisions marked with `…`). Paraphrased quotes without brackets are a drafting error; replace with verbatim or mark the edits.
7. **Reader test.** Hand the memo (headline findings plus H1–H3) to a PM on an adjacent team. Ask them: *for each claim, what would you ship on the strength of this?* If their answers map cleanly to the confidence tiers (Consensus → "scope now"; Shared → "de-risk first"; Single-source → "watch-list"), the tiers are carrying weight. If they map to something else ("they all feel strong"), the tiers are decorative and the memo needs a stronger "What this does NOT say" discipline.
8. **Forgetfulness test.** Hide the memo for one week. Re-read the segment files for an hour. Then re-read the memo. If any finding surprises you negatively — "we didn't find that; the model inflated it" — the workflow has a gap at Step 3 or Human Gate 2. Fix the gate, not the finding.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Provenance schema is defined before synthesis begins | No stable ID format; quotes carry no pointers | Stable utterance ID; every quote has a citation | ID format also covers the moderator's preceding prompt; schema is in a committed file |
| 2 | Every claim in the memo has at least one citation | Uncited claims appear | 100% of claims cite ≥1 segment ID | Citations distinguish same-participant concatenation (`+`) from distinct sources |
| 3 | Confidence tier is derived from a count, not chosen | Model picks the tier | Tier is derived by rule from participant count | Rule is written down; a sampled recount matches |
| 4 | Single-source findings are visually distinct | Mixed with Consensus findings | Tagged and separated | Also have an explicit "NOT decision-driving" note |
| 5 | Absence is distinguished from disagreement | Absent participants counted as disagreeing | Absent participants explained per claim | Absence explanation names the structural reason (role, tool stack) |
| 6 | Divergences are called out with the PM's read | No divergence section | Divergent pairs listed with citations | PM read also names *why* the split occurred (role, seniority, stack) |
| 7 | Per-step model scoping is used | One big "summarize this" call | Each step has one job; model is scoped | Step 2 is strictly one topic at a time; Step 3 one cluster at a time |
| 8 | Untrusted-input frame used on transcript text | Raw transcript concatenated into prompts | Transcript wrapped in an explicit untrusted frame | Spot-checked against adversarial imperatives found in the transcripts |
| 9 | "What this does NOT say" lines are present and specific | Not present | Present on headline findings | Also written for Shared claims; prevent silent promotion |
| 10 | Workflow is reproducible six months later | Prompts & versions not recorded | Prompts, model version, and segment file are stored | A second PM can re-run the synthesis and get the same memo ±1 cluster |

## 5. Common mistakes

- **Paraphrasing at ingestion.** The moment a filler word is removed from the stored segment text, the segment is no longer verbatim and quote integrity is unprovable. Clean up only at the quote level, inside a theme; keep the raw text alongside.
- **Letting the model count participants.** Models can miscount a short list by 1. Derive counts in code from the `segment_ids` field, always. This is the single highest-leverage fix.
- **Writing "most participants" or "many participants."** These phrases are a confidence tier in disguise. Replace with the exact tier ("Shared (3/5)") every time; "most" belongs in a press release, not a research memo.
- **Treating absent participants as disagreeing.** A Shared (3/5) finding is not a 2/5 disagreement — the other two may not have been in the right role, or may not have been asked, or may have been talking about something else. Absence is explained per claim.
- **Promoting a Single-source finding to a "theme" because it is vivid.** Vividness and prevalence are different axes. Mark Single-source findings as such and keep them in the memo, but do not scope a feature off one participant's experience.
- **Running one big "summarize these five interviews" call.** The model will produce a plausible three-theme memo in which citations are approximately right and claims are generally directionally correct and quietly wrong at the sentence level. Scope each model call to one job.
- **Feeding raw transcripts into prompts without an untrusted-input frame.** Transcripts contain quotes, URLs, and imperatives from a human. Wrap the text explicitly; the cost is one line of prompt scaffolding; the downside of skipping it is a MITRE ATLAS **AML.T0051**-shaped incident during what should have been a routine memo write-up.
- **Selecting illustrative quotes by paraphrase.** If the model is asked to "write a representative quote," it will produce a plausible sentence that no participant said. Require the model to pick a verbatim subspan of a specific segment ID; the model may add bracketed edits, not generate new phrasing.
- **Writing the "what this does NOT say" line as a disclaimer, not a boundary.** The line names a specific inference the data does not support, not a general "limitations apply." The former prevents promotion; the latter is ignored.
- **Forgetting the methodology appendix.** A memo with no methodology section is a memo whose confidence tiers are not auditable. Six months later a reader cannot tell whether "Consensus (5/5)" came from a carefully run study or a casual thread read.
- **Overweighting the memo because it was AI-assisted.** Five interviews are still five interviews. AI-assisted synthesis improves fidelity-to-source; it does not expand the sample.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MEASURE 2.6** (performance evaluated under deployment-like conditions) and **MEASURE 2.8** (risks documented) underwrite the citation-traceability discipline; **GOVERN 1.4** (processes documented for the system lifecycle) underwrites the reproducibility and methodology-appendix requirement — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML02 Data Poisoning Attack** frames the risk of treating transcript text as trusted when it enters an LLM synthesis workflow; the untrusted-input frame in §2.3 is the mitigation — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0051 LLM Prompt Injection** is the specific tactic the untrusted-input frame defends against; a research corpus is one of the less-obvious surfaces for this tactic — https://atlas.mitre.org/

<!-- The illustrative study (five support engineers at two SaaS companies), participant IDs and attributes, example segment text, quote wording, confidence counts, and field dates are instructional and chosen so that the memo can show every structural move once. The AI Ticket Drafter line of work is reused from mod-003 / mod-005 / mod-006 so that cross-module references stay interpretable. Only the referenced documents (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative; teams substituting their own study should keep the provenance schema, the derived-confidence rule, and the per-step model scoping, and should adapt the tier thresholds to their own cohort size. -->
