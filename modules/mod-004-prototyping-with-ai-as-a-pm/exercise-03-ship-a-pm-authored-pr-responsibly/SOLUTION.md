# Exercise 03 — Ship a PM-Authored PR Responsibly

## 1. Solution overview

A PM-authored PR is a PR where the PM is the one who hands code to code review — not the one who ships code to production without review. The distinction is the entire exercise. "Responsibly" means the PR is **easy for an engineer to say yes or no to**, carries the context the PM used to produce it, and loses the right fight before merging (scope, risk, blast radius) rather than in a hallway afterward.

The responsible PM PR does three jobs at once:

1. **Shrinks the reviewer's job.** Small diff, single concern, explicit scope, pre-emptive answers to the three or four questions the engineer would otherwise ask.
2. **Exposes the AI-authorship surface.** The engineer needs to know what the PM wrote, what the agent wrote, and where the PM's review of the agent ended. Without that, "LGTM" is signing for someone else's work.
3. **Fails closed under uncertainty.** If any of the pre-merge gates in §2.3 has a question mark, the PR waits — it doesn't ship behind a flag it will quietly leave off.

The worked answer below walks the first PM-authored PR for the illustrative **AI Ticket Drafter** (continued from mod-003 / mod-004 ex-01 and ex-02): adding the `--review` field-level survey mode. The feature is small on purpose. "First PM PR" should always be small on purpose.

Grounding: NIST AI RMF **GOVERN 4** (*roles, responsibilities, and lines of communication are clear*) frames the PM-vs-engineer division of work; **GOVERN 5** (*accountability is maintained by a documented process*) frames the PR template as that process; **MANAGE 1** (*risks are prioritized by impact*) justifies the fail-closed gating in §2.3.

## 2. Worked answer and implementation

### 2.1 Pre-flight checks the PM runs before opening the PR

Running these *before* `git push` costs the PM 15 minutes and saves the reviewing engineer an hour.

- **Scope check.** The diff touches one concern; everything the PM added is required by one specific brief entry (cite it in the PR description). Everything else the agent produced that is not strictly required is reverted. This is the hardest check to do honestly; it is the one that most often removes 60% of the diff.
- **Reproducibility check.** The PR comes with the exact prompt + brief the PM used, in the description. A second engineer with the same prompts should be able to reproduce approximately the same diff from the same base.
- **Test-first-or-test-same check.** Every behavior change in the diff has at least one test that fails on `main` and passes on the branch. "No test" for a non-trivial behavior is a scope smell — either the behavior doesn't need to be there, or the test does.
- **"Did the agent add something I didn't ask for" sweep.** Read every file change top to bottom. Highlight anything that is in the diff and *not in the brief*. Each highlight gets either (a) a line in the PR description explaining why it was kept, or (b) a revert.
- **PII / privacy sweep.** Any new log line, new file written, new environment variable, or new outbound request gets inspected for whether it could carry PII. New outbound requests get an explicit "approved for v0" note in the PR description or they don't ship.
- **Blast-radius sweep.** The PM can state, in one sentence, who sees this change, what breaks if it is wrong, and how it rolls back. If the answer is "I don't know how to roll it back," the PR is not ready.
- **Humility sweep.** The PM can name at least one thing in the diff they don't fully understand. That thing gets called out in the PR description as *"flagged for reviewer, not trusted by author."*

### 2.2 The PR description template — filled in (worked example — illustrative)

The template is deliberately short. The point is to answer the engineer's questions before they ask, not to produce a document.

```markdown
## What
Adds a `--review` flag to `drafter/cli.py`. In this mode, after the draft
JSON is produced, the CLI prints each `ENG-TICKET-v2` field one at a
time and asks the user (y/n) "would you edit this field before clicking
Create?" The y/n answers are written to `review.csv` in the current
working directory. No change to drafting logic.

## Why — which brief entry this closes
mod-004 Exercise 02 Intent §4 — "edit rate per field across 5 real-ish
threads (PM-counted, not model-counted)." Without a per-field prompt the
metric is not countable; this PR makes it countable.

## Blast radius
- Users affected: only PMs running the CLI locally with `--review`.
- What breaks if this is wrong: `review.csv` is written in the wrong
  shape; the measurement in Exercise 02 is bad. No production surface.
- Rollback: revert this PR; CLI returns to pre-review behavior. No data
  migration.

## What the agent wrote vs. what I wrote
- The agent wrote: `cli.py:118-147` (the `--review` loop), and the two
  tests in `test_review.py`.
- I wrote: the prompt that produced the above, the brief in §2 of this
  description, and the three manual edits in `cli.py:119` (changed the
  prompt text from "Edit this?" to "Would you edit this before clicking
  Create?"), `cli.py:124` (removed an agent-added retry on EOF — intent
  §3 of Exercise 02 says no silent retries), `cli.py:140` (changed
  `csv.writer` quoting to `QUOTE_ALL` for cells with newlines).

## Prompts I used (for reproducibility)
Pasted below are the two prompts, verbatim, in the order I sent them.
A second PM should be able to reproduce approximately this diff.

Prompt 1 → `cli.py` scaffold and `test_review.py`:
> "Add --review mode: after producing the JSON, iterate each field,
>  print it, ask (y/n) if the user would edit, write answers to
>  review.csv. No logic change to the draft itself."

Prompt 2 → the regex-safe CSV quoting fix:
> "The acceptance_criteria field can contain newlines when the list is
>  joined. Use csv.QUOTE_ALL when writing review.csv."

## Tests
- `test_review.py::test_review_prompts_each_field` — 7 prompts emitted
  for a complete draft; fails on main (new code path).
- `test_review.py::test_review_csv_has_newline_safe_quoting` — asserts
  QUOTE_ALL; fails on main.
- Manual: ran against fixture threads T1–T5 from Exercise 02; review.csv
  has 35 rows (5 × 7); numbers in the Exercise 02 journal match.

## PII / privacy
- No new outbound requests. No new log lines. The `review.csv` file
  contains the model's draft fields (same PII strip as the existing
  draft path) and a y/n column. No user identifier is captured.
- `review.csv` lives next to the CLI invocation, same disk, same user;
  no upload.

## What I don't fully understand (flagged for reviewer)
- The agent used `click.prompt` rather than `input()` because the rest
  of the CLI uses `click`. I verified by reading the import that click
  is already a project dep; I did not independently verify click's
  behavior on non-tty stdin. If the CLI is ever piped `--review`, the
  current code may hang. Not needed for v0 but worth a comment.

## Not in this PR (will not sneak in on review)
- Slack integration (mod-004 Exercise 01 question, not Exercise 02's).
- Changing the schema or drafting logic.
- Any measurement dashboard.
```

### 2.3 Pre-merge gates — must-pass, in order (fail closed)

Every gate below has to pass before the merge button is clicked. A gate that is noisy is still a gate; the right response to flakiness is to fix the gate, not to bypass it. This is the GOVERN 5 (*documented accountability process*) made concrete.

1. **CI green.** Not "green most of the time" — the specific CI run attached to the latest commit, green.
2. **At least one engineer reviewer who uses the affected surface.** A reviewer who has never run the CLI cannot catch the `click.prompt` concern in §2.2. Pick a reviewer who will.
3. **Scope reviewer approval.** One engineer explicitly approves "the diff is only what the description says." This is the check against agent-added surprises.
4. **PII reviewer approval if the PR adds any outbound request, new log, or new file written.** This PR adds `review.csv`, which is a file written — so the PM asks the privacy/security reviewer for a lightweight sign-off, documents it in the PR, and does not merge until the sign-off is in the thread.
5. **Rollback plan is in the PR description and is one command or one revert.** Not "we would figure it out."
6. **Flag default is off if a flag is used.** If the change ships behind a feature flag, the flag's default is off, and the plan to turn it on is written down. "Ship it dark" is a decision, not a hiding place.
7. **The PM has personally run the full happy path and at least one unhappy path** since the last commit on the branch. Documented as the "Manual" line under Tests.
8. **No merge within 60 minutes of pushing a new commit without reviewer re-ack.** This prevents "fixed a typo, merging now" slips where a last-minute change rides in un-reviewed.

Any gate missing → do not merge. The gate list is explicit so that bypassing it is a visible act, not a quiet shortcut.

### 2.4 Review script — how the PM asks for review (worked example — illustrative)

The ask is short. It is calibrated to the reviewer's time, not the author's enthusiasm.

> Hey — would you review a small PM-authored PR adding a `--review` mode to the drafter CLI? It is ~60 lines of diff with two tests; brief closed is Exercise 02 Intent §4. One flagged item for you in the PR description (`click.prompt` on non-tty stdin). I am asking you specifically because you own the CLI entrypoint and will catch anything I missed. If you cannot do it today, the measurement in Exercise 02 waits — not urgent. Thanks.

Why this works: it names *what*, *why them*, *expected effort*, *a flagged concern*, and *the consequence of delay*. It does not ask for approval; it asks for review. The distinction is important — asking for approval before review has happened is a social pressure the reviewer should not have to push back on.

### 2.5 After-merge actions the PM owns

- **Watch the first ten real uses.** For an internal tool, that is a quiet morning spent reading `review.csv` files and asking the handful of PMs who tried it. For a user-facing change, it is watching the relevant dashboard for the first hour.
- **Write the "what this changed about my understanding" note.** Two bullets. One goes back into the brief; one goes on the module-level "what we learned" wall. Observing is not optional; the point of landing a small PR is to produce learning cheaply.
- **Close the loop with the reviewer.** A one-line thanks-plus-outcome in the PR thread: "Ran five PMs through it today, edit rate 46%, matches the Exercise 02 finding — the surface is good, the next question is whether this should be Slack-native." Reviewers who never hear the outcome drift toward "I don't bother reviewing PM PRs because nothing changes."
- **If anything regresses: own the revert.** PM-authored PRs that go sideways should be reverted by the PM who authored them, not by the engineer who stayed late to catch the alert.

### 2.6 Decision rationale — why this shape, not another

- **Why a small diff is non-negotiable.** A PM's first review loop is a trust-building exercise with the engineering reviewer. A 500-line PR does not produce trust even when it is correct; a 60-line PR produces trust even when it has to be revised twice. Trust is the input that makes the second and third PR fast.
- **Why "what the agent wrote vs. what I wrote."** Not for blame — for calibration. A reviewer reading "the agent wrote X, I didn't touch it" knows where to spend their attention. A reviewer reading "I made these three manual edits because of the following constraints from the brief" knows what to critique.
- **Why include the prompts verbatim.** Prompts are the PM's method. If a reviewer disagrees with the diff, they will often disagree first with the prompt; letting them see the prompt moves the conversation one step upstream, where it is cheaper.
- **Why flag what you don't understand.** Pretending to understand code you didn't write is the single fastest way to lose reviewer trust. Flagging is social-capital-positive: the reviewer learns the PM reads their diffs honestly.
- **Why fail-closed gating.** Dropping gates when the demo is on Monday is the exact moment the mistake happens. A written gate list is a brake the PM installs when calm.

## 3. Validation steps

1. **Scope diff reread.** On a fresh terminal, run `git diff main..HEAD --stat` and open each changed file. For every line that has no mapping into the PR description, either delete it or add it to the description. Repeat until the diff is explained.
2. **Second-reader cold read.** A teammate who has not seen the PR reads only the description and predicts what the diff will contain. Then they open the diff. Surprises (behavior described but absent, code present but not described) are the finding.
3. **Reproduce from the prompts.** A second PM with the same base branch runs the two prompts from §2.2 against a fresh agent session. The resulting diff should be ≤ 15% different in line count and functionally equivalent. Divergence means the prompts are under-specified; update them in the description.
4. **Rollback dry-run.** On a disposable branch, revert the PR and re-run the test suite. CI should be green at the pre-PR state. Confirms the rollback plan in §2.2 is accurate.
5. **Gate audit.** For each gate in §2.3, screenshot the thing that proves it (CI green badge, reviewer comment, privacy sign-off). Attach to the PR thread. One PR a month, audit someone else's PR against the same gate list; gates that are being skipped quietly get noticed.
6. **Post-merge watch.** Record the time of merge and the time of first user-visible symptom-of-doubt (a Slack question, a confused message). Any gap of < 15 minutes means a gate skipped. Document which.

## 4. Rubric for peer review of a submitted PR + its process

Score each dimension 0–3. Total /30. Pass ≥ 22 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|-----------|-------------|-----------|---------------|
| 1 | The diff is small and single-concern | > 300 LOC or 2+ concerns | ≤ 150 LOC, single concern | Author also names what they removed to stay small |
| 2 | PR description answers the three reviewer questions before they're asked (why, blast radius, rollback) | Vague | Named | Rollback is one command |
| 3 | AI-authorship surface is explicit | "Built with AI" blanket | Per-file or per-block attribution | Includes the three or four manual edits and their reasons |
| 4 | Prompts are included verbatim and reproducible | None | Present | A second PM reproduces an equivalent diff |
| 5 | Every behavior change has a test | None | One per behavior | Tests also cover one unhappy path |
| 6 | PII / privacy sweep is documented | Missing | Done | Also lists what was *considered and ruled out*, not just what changed |
| 7 | The PM named something they don't fully understand | "I checked everything" | One item flagged | Flag names what would convince them, not just the uncertainty |
| 8 | Gate list in §2.3 is passed, with evidence | Skipped gates | All passed | Evidence attached in the PR thread |
| 9 | Review ask is calibrated to reviewer time and names why them | "LGTM please" | Named + effort stated | Also names consequence of delay |
| 10 | After-merge: observation + brief update happened | None | Observation posted | Finding was written back into the brief |

## 5. Common mistakes

- **Treating "AI wrote it" as an answer to "did you check it."** Authorship and review are independent; the PM reviews the diff regardless of who typed it first.
- **Hiding scope creep in "cleanup."** The PR adds a `--review` mode and also "cleans up" five unrelated files. Those five files belong in a different PR; cleanup is not a scope defense.
- **Omitting prompts because they feel embarrassing.** The prompt that produced the diff is methodology, not a confession. Hiding it makes the PR harder to trust.
- **Flagging nothing.** A PM who doesn't flag anything is either not reading the diff or not willing to admit uncertainty. Reviewers notice.
- **Skipping the one-engineer-who-uses-the-surface reviewer.** Auto-approve from code-owners bots is not a substitute. Pick someone who will actually run the thing.
- **Waiting until after merge to think about rollback.** Rollback is pre-merge thinking; after merge is too late.
- **Using a feature flag as a hiding place.** A flag defaulted on at merge time is just a merge. A flag defaulted off without a plan to turn it on is dead code; both are worse than not shipping.
- **Merging a last-minute fix at midnight.** The 60-minute re-ack rule exists exactly for this; it costs the PM one night, not the on-call engineer theirs.
- **Writing a victorious post-merge summary with no observation data.** Shipping is the midpoint, not the finish; the finish is the finding.

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **GOVERN 4** (roles and lines of communication), **GOVERN 5** (documented accountability process), **MANAGE 1** (risk prioritization by impact) — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — anchors the PII/privacy sweep step in §2.1 and the gate in §2.3 — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — tactic reference for reasoning about the "what breaks if this is wrong" row in the PR description; relevant whenever the PR touches a surface that accepts untrusted input — https://atlas.mitre.org/

<!-- The "AI Ticket Drafter" feature, the --review PR, the prompt text excerpts, the file paths, line numbers, test names, and the illustrative review timeline in §2.4-§2.5 are fabricated for teaching. No real repository, PR, or reviewer is referenced. -->
