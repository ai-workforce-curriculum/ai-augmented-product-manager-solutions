# Exercise 01 — Build the Same Prototype in Three Tools and Compare

## 1. Solution overview

The point of the exercise is **not** to pick the "best" prototyping tool. It is to teach the PM that a prototype's *shape* is set by the tool, not by the idea — and that choosing the tool is therefore a scoping decision the PM owns. Three tools, one feature, one afternoon, three honest write-ups.

The three tool classes to compare are chosen so the gradient is wide enough that the differences are obvious:

1. **Code-gen agent** — a coding agent (Claude Code, Cursor Agents, GitHub Copilot Workspace, Aider) producing a real repo of real code against a brief. The output is a running program; the artifact that persists is a git branch.
2. **No-code builder** — a prompt-to-app builder (Lovable, v0, Replit Agent, Bolt) producing a hosted web app from a natural-language spec. The output is a URL; the artifact that persists is a live preview and a project file.
3. **Spreadsheet-plus-glue** — a spreadsheet (Google Sheets / Excel) plus App Script / Office Scripts and, optionally, a workflow tool (Zapier, n8n, Retool) wired to one model API. The output is a form or a sheet with a button; the artifact that persists is the file and the scripts attached to it.

The worked answer below runs all three against the illustrative **AI Ticket Drafter** (continued from mod-003: a tool that converts a Slack thread into a draft engineering ticket in `ENG-TICKET-v2` format). All times, model behaviors, and numbers are fabricated for teaching; substitute your own feature and your own measurements when you run the exercise.

Grounding: NIST AI RMF **MAP** (MAP 1 *context is established*, MAP 2 *purpose is understood*) frames tool choice as a context decision, not a preference; **GOVERN 3** (*accountable responsibilities are established*) names the PM as the owner of that choice; **MANAGE 1** (*risks are prioritized based on impact*) justifies the blast-radius lens used in the rubric below.

## 2. Worked answer and implementation

### 2.1 Fixed inputs — same brief, same bar, three tools

To make the comparison fair, hold three things constant across all three tools:

- **One brief.** The five-slot brief from mod-003 exercise-02, excerpted to one page. No fresh thinking between tool runs.
- **One bar for "working."** The smallest demo the PM would show in the Monday stand-up: paste a Slack thread, see a draft ticket preview with all seven `ENG-TICKET-v2` fields rendered; refuse on empty input; strip `name+tag@example.com`-style emails before any model call.
- **One timebox per tool.** Two hours, hard stop. Over means the tool failed the task, not that the PM worked longer in some tools than others.

What you vary across tools: the implementation itself, the surface (code / hosted URL / spreadsheet), the backing model, and the deploy path.

### 2.2 Build 1 — Code-gen agent (worked write-up — illustrative)

**Setup (minutes 0–10).** Clone an empty repo. Open the coding agent against it. Paste the five-slot brief into the agent as the initial prompt plus: *"Build a minimal CLI that reads a text file of a Slack thread and prints a JSON draft ticket in `ENG-TICKET-v2`. Use environment variable `MODEL_API_KEY`. No framework beyond stdlib + the model SDK."*

**Prompt-by-prompt log (illustrative).**

| Minute | Prompt (summary) | Agent behavior | PM's correction |
|-------:|-------------------|----------------|-----------------|
| 10 | Initial brief | Agent scaffolded `drafter/cli.py`, `drafter/schema.py`, and a test | — |
| 25 | "Add PII strip before model call. Must handle `name+tag@example.com`." | Agent wrote a regex, forgot the `+` alias | Added failing test with plus-aliased email; agent fixed regex on retry |
| 45 | "If the input is empty, do not call the model; return a short usage message." | Correct | — |
| 55 | "Model returned a title of 112 chars. Enforce 80-char cap and mark `confidence='low'`." | Agent truncated at 80, forgot to downgrade confidence | Added test; agent fixed |
| 80 | "Add a smoke test with a 10-message fixture thread." | Correct; test passed | — |
| 95 | Manual run against three real threads from the pilot cohort | 3/3 rendered all seven fields; 1/3 missed `non_goals`, defaulted to empty array | Open issue — matches mod-003 exercise 04 observation O2; out of scope for v0 build |

**Working prototype (minute 95):** CLI, 220 LOC, 6 unit tests, 1 smoke test. Reads a `.txt`, writes `ENG-TICKET-v2.json`. Not hosted. Not shareable except as a repo.

**What persists:** a git branch other engineers can read, extend, and delete. A diff is reviewable.

### 2.3 Build 2 — No-code builder (worked write-up — illustrative)

**Setup (minutes 0–5).** Open the no-code tool. New project. Paste the brief, trimmed to the "Decision," "Constraints C1/C3," and the `ENG-TICKET-v2` schema. Ask for: *"A single-page web app with a big text area labeled 'Paste a Slack thread,' a 'Draft Ticket' button, and a preview card that renders each `ENG-TICKET-v2` field."*

**Prompt-by-prompt log (illustrative).**

| Minute | Prompt (summary) | Builder behavior | PM's correction |
|-------:|-------------------|------------------|-----------------|
| 5 | Initial brief | Builder produced a two-page app with sign-up, landing page, and the target page | Deleted sign-up and landing; kept the target page |
| 15 | "Wire the Draft Ticket button to call a model and fill the preview card." | Builder created a server action; needed an API key. Prompted for one | Pasted an API key into the project's secret store |
| 30 | "Strip emails and phone numbers before the model call." | Builder added a regex client-side only (not server-side) | Had to prompt a second time: *"Strip on the server before the model call, not in the browser."* Builder moved it |
| 55 | Manual run against three fixture threads | 3/3 rendered; PII strip worked on the server; the preview card's "Create in Linear" button was wired to an alert, not to Linear (as expected — out of scope) | — |
| 75 | Hosted preview URL shared in Slack to two peers for a smoke review | Peer A reported the model occasionally returned Markdown that the preview card didn't parse (nested lists broke) | Added one prompt: *"Return plain strings, not Markdown, for the schema fields."* Builder updated the system prompt. Still breaks on 1/5 outputs |
| 95 | Final | Hosted at a shareable URL. No source control. Edits are destructive. | — |

**Working prototype (minute 95):** Hosted web app at a tool-supplied URL. Shareable to anyone with the link.

**What persists:** the URL and the no-code project file. The "code" exists inside the tool and is not reviewable the way a diff is; rollbacks are tool-specific.

### 2.4 Build 3 — Spreadsheet + App Script (worked write-up — illustrative)

**Setup (minutes 0–10).** New Google Sheet, two tabs: `Input` (a cell for paste) and `Draft` (a row per `ENG-TICKET-v2` field). Extensions → Apps Script. Paste a small script that reads `Input!A1`, calls the model API, parses JSON, and writes into `Draft!A2:A8`.

**Code artifact (included below for grading — illustrative, Google Apps Script).**

```javascript
// Code.gs — AI Ticket Drafter spreadsheet build (illustrative)
// Standard library + UrlFetchApp only. No external dependencies.

const SYSTEM = `You convert a pasted Slack thread into a draft engineering ticket.
Return ONLY a JSON object matching this schema:
{"title": "<= 80 chars, imperative",
 "context": "2-4 sentences, no first person",
 "user_story": "As a ..., I want ..., so that ...",
 "acceptance_criteria": ["Given/When/Then", ...],  // min 3, max 8
 "non_goals": ["..."],                              // min 1
 "open_questions": ["..."],                         // 0-5
 "suggested_labels": ["bug","feature","tech-debt","research","ops","security","docs"],
 "confidence": "low|medium|high"}
If any field cannot be filled, return the string "needs your input" for that field.
Do not add fields. Do not return Markdown.`;

function stripPII_(s) {
  // Illustrative — handle plus-aliased emails, NANP phone, 13-19 digit runs.
  return s
    .replace(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g, '<EMAIL>')
    .replace(/(\+?\d[\d\s().-]{7,}\d)/g, '<PHONE>')
    .replace(/\b\d{13,19}\b/g, '<CARD>');
}

function draftTicket() {
  const ss = SpreadsheetApp.getActive();
  const input = ss.getSheetByName('Input').getRange('A1').getValue();
  if (!input || String(input).trim().length === 0) {
    SpreadsheetApp.getUi().alert('Paste a thread into Input!A1 first.');
    return;
  }
  const scrubbed = stripPII_(String(input)).slice(0, 12000);
  const key = PropertiesService.getScriptProperties().getProperty('MODEL_API_KEY');
  const resp = UrlFetchApp.fetch('https://api.example-model.invalid/v1/respond', {
    method: 'post',
    contentType: 'application/json',
    muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + key },
    payload: JSON.stringify({ system: SYSTEM, input: scrubbed, max_output_tokens: 800 }),
  });
  if (resp.getResponseCode() !== 200) {
    SpreadsheetApp.getUi().alert('Model call failed: ' + resp.getResponseCode());
    return;
  }
  let obj;
  try { obj = JSON.parse(resp.getContentText()); }
  catch (e) {
    SpreadsheetApp.getUi().alert('Model returned non-JSON.');
    return;
  }
  const draft = ss.getSheetByName('Draft');
  const order = ['title','context','user_story','acceptance_criteria',
                 'non_goals','open_questions','suggested_labels','confidence'];
  order.forEach((k, i) => {
    const v = obj[k];
    draft.getRange(i + 2, 1).setValue(Array.isArray(v) ? v.join('\n') : v);
  });
}
```

**Prompt-by-prompt log (illustrative).** Mostly used the agent *inside* the Apps Script editor; a few passes to the code-gen agent in a separate tab for the regex.

| Minute | What happened |
|-------:|---------------|
| 10 | Sheet + two tabs created |
| 25 | Apps Script scaffolded with the model call; API key stored in Script Properties |
| 40 | PII strip added; `+`-aliased test passed |
| 55 | Added "Draft Ticket" menu entry (`onOpen` trigger) so a PM clicks a menu instead of running the function from the editor |
| 70 | Manual run on three fixture threads: 3/3 rendered. On 1/3 the model returned Markdown bullets in `acceptance_criteria`; wrote them to the cell with line breaks; readable but slightly ugly |
| 90 | Shared the sheet to two peers for a smoke review — both could use it without instructions |

**Working prototype (minute 90):** Google Sheet, shareable with view/edit access, menu-driven.

**What persists:** the sheet. No diff. The script sits inside the sheet's bound script project; version history is the sheet's version history.

### 2.5 Comparison table — the honest head-to-head (illustrative numbers)

| Dimension | Code-gen agent | No-code builder | Spreadsheet + script |
|-----------|----------------|-----------------|----------------------|
| Time to a working demo | ~95 min | ~75 min | ~70 min |
| Lines the PM touched directly | ~15 of 220 (test fixtures + the final regex nudge) | 0 (prompts only) | ~40 (the script was edited directly a few times) |
| Who can run it | engineers with the repo and an API key | anyone with the URL | anyone with sheet access and a shared API key |
| How a reviewer inspects it | `git diff`, read the code | inspect the hosted app, read the no-code project in the tool's UI | open the Apps Script editor, read the script |
| What breaks on handoff | nothing structural — code is portable | code is locked to the vendor; porting = rebuild | script is bound to the sheet; portable but spreadsheet-shaped forever |
| Blast radius of a mistake | small — local file; `git reset` | medium — anyone with the URL can poke it; no auth by default | small — sheet access control, but users may paste real customer data without thinking |
| Where PII is handled | server-side in the CLI | server action, but had to be re-prompted to move it off the client | script-side; only pays off if the sheet is not shared broadly |
| Fit for the Monday stand-up demo | OK — screenshare the CLI | best — click the URL | OK — screenshare the sheet |
| Fit for a design partner trial | best — PM can hand off to eng to harden | OK — hosted, but hard to iterate without the tool | poor — "a PM shipped a spreadsheet to customers" is a governance smell |
| Fit for the v0 production artifact | best — closest to the real ship shape | OK with caveats — vendor lock-in, data path review | poor — not a production shape |

### 2.6 Decision rationale — how to read the table

The table is not a leaderboard. Each tool is best at a different job:

- **No-code builder** is best for the *first demo you show anyone*. The URL is social; the roadblocks are invisible. For a PM selling the idea internally, the asymmetry between "watch me screenshare a CLI" and "here is a URL, try it on your laptop" is enormous.
- **Code-gen agent** is best for *the artifact you want to keep*. The diff is the durable asset. If the pilot works, nothing is thrown away.
- **Spreadsheet + script** is best for *the workflow you already live in*. If the PM pastes threads into a sheet today anyway, the tool is next to the data.

The anti-patterns, which the exercise is designed to make visible:

- Choosing no-code because it is faster, and then trying to harden a vendor-locked app for production.
- Choosing code-gen because it is "real," and then spending the pilot explaining the CLI to design partners who don't want a CLI.
- Choosing spreadsheet because it is "simple," and then discovering the data path is a privacy review surface no one planned for.

The point the exercise should land: **the tool decision belongs upstream, in the brief, as a scoping decision tied to who the first user is and what they already use.** Per NIST AI RMF MAP 2 (context is understood), the context includes the tool.

## 3. Validation steps

1. **Brief fidelity.** Re-read the brief after each build. For each slot the brief names (Problem / Decision / Constraints / Acceptance signals / Open questions), check whether the tool's artifact actually satisfies the Constraints and Acceptance signals. Record misses per tool.
2. **Blind reviewer test.** Share each artifact (repo URL, hosted URL, sheet link) with a teammate who has not seen the brief. Ask them to describe what the thing does and what it refuses to do. Disagreement across tools is the exercise's primary finding — a tool that produces a wrong mental model is worse than a tool that produces a slow build.
3. **PII smoke test on each build.** Paste a thread containing `jane+tag@example.com` and `+1 (555) 010-1234`. Inspect the outgoing model call (log it) and confirm neither appears. Any build that leaks is disqualified from "working" regardless of timing.
4. **Reproducibility check.** Discard each artifact and rebuild from the same brief. Compare the second build to the first. Tools where rebuild diverges substantially from build 1 are producing tool output, not prototype output — note the divergence.
5. **Handoff dry-run.** For each artifact, imagine a second person taking it over. List the first three questions they would need to ask. Tools whose list is long are high-friction regardless of their build speed.
6. **Three-threads comparison.** Run the same three real (or realistic) Slack threads through all three builds. Record which built artifacts rendered all seven fields, which required a re-prompt, which added fields. This is the only side-by-side measurement that controls for input variance.

## 4. Rubric for peer review of a submitted comparison

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | All three builds reach the same functional bar | Only one or two reach it | All three render the full schema on a realistic input | Submitter explicitly names the bar before building |
| 2 | Time-to-demo is measured, not guessed | No numbers | Minutes-per-build recorded | Also records the three biggest time sinks per tool |
| 3 | Prompt / edit log per tool | None | Partial | Full log with the pivotal re-prompts called out |
| 4 | PII smoke test passes on every build | Not attempted | Attempted; one build leaked and is disqualified | All three pass; log of the outgoing call is attached |
| 5 | Comparison table is honest about failures | Only strengths | Per-tool pros and cons | Includes the "worst use" of each tool, not only the best |
| 6 | Decision rationale maps tool choice to a downstream need | "I liked it" | Tool chosen per audience / artifact need | Tool choice is written back into the brief |
| 7 | Blast-radius assessment per tool | Not addressed | Mentioned | Includes data-path review for the surface that touched real inputs |
| 8 | Handoff dry-run named at least one blocker per tool | None | Blockers listed | Blockers are written as follow-up briefs or non-goals |
| 9 | What the submitter would keep vs. throw away | Not stated | Stated | Also names what would be re-briefed differently next time |
| 10 | Overall: the write-up would let another PM skip building themselves | Would not | Would roughly | Would, including the "do not bother with X for Y use case" judgment |

## 5. Common mistakes

- **Treating "which tool is best" as the deliverable.** It isn't; the deliverable is a defensible decision rule for *this feature, this user, this stage*.
- **Not holding the brief constant.** Rewriting the brief between tools makes the comparison meaningless — differences become "my later prompt was clearer" instead of "this tool fits this shape."
- **Burning the timebox on the second tool.** Many submitters spend 25 minutes on tool 1 and 90 on tool 2. The hard stop is the measurement; letting it slip hides the tool's cost.
- **Skipping the PII check because the demo thread looked clean.** Clean threads are a biased sample; the regex will fail in production on a shape the demo didn't include. Always include a plus-aliased email in the fixture.
- **Judging the no-code tool by code-reviewer standards.** Of course the no-code build is harder to review; that's not its job. Judge it by "can a design partner use it today without me on the call."
- **Judging the code-gen build by no-code standards.** Of course the CLI is not a URL; its job is to produce an artifact worth keeping, not a URL worth sharing.
- **Not writing down what you'd throw away.** If a tool "worked" but produced an artifact you'd scrap at the first customer, that is a finding, not an afterthought.
- **Letting the model drive the schema.** Each tool, if left alone, will drift the schema (add a `summary` field, drop `non_goals`, Markdown-encode a list). The submitter must notice and name this per tool.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — especially **MAP 1 / MAP 2** (context and purpose), **GOVERN 3** (accountable responsibilities), and **MANAGE 1** (risk prioritization by impact) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors the PII-handling and data-path review items in the rubric — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic library for reasoning about blast radius and untrusted-input surfaces when a PM-owned prototype receives real user data — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature and all three prompt-by-prompt logs, timings, and sample outputs in this document are fabricated for teaching. No specific commercial prototyping tool is endorsed; the three tool classes are named as categories. The `api.example-model.invalid` URL is a placeholder and does not resolve. -->
