# Exercise 03 — Design the Opt-Out Flow for One AI Feature

## 1. Solution overview

An opt-out is only real when it is *findable, respected, durable, and verifiable*. Almost every bad opt-out in practice fails one of those four tests: it is buried three settings pages deep, it is honored on the main surface but leaks into background jobs, it reverts after a release, or the user cannot see that it is in effect. The exercise forces the PM to design the full flow — not a toggle, a flow — for turning off one specific AI feature, and to name what "off" actually means across every surface and system the feature touches.

The worked answer has five moving parts:

1. A **scope-of-opt-out declaration** — a one-page description of what "off" means for this feature, including the surfaces that turn off, the surfaces that do not, and the data treatment that changes versus the data treatment that does not. "Off" without scope is marketing.
2. The **user-facing flow** across three entry points — the in-feature dismissal, the settings page, and the admin / team-wide control — plus the copy at each step. Each entry point leads to the same durable state.
3. The **state machine** behind the flow, including the five states ("on," "paused by user," "opted out by user," "opted out by admin," "paused by kill switch") and the transitions between them. This is the piece that most "opt-out" designs do not have, and is why most opt-outs quietly fail.
4. **Verification surfaces** — how the user confirms they are opted out, and how the operator confirms the user is opted out. An opt-out the user cannot see is an opt-out the user does not trust.
5. A **governance mapping** connecting the flow to NIST AI RMF **MANAGE 2.4** (supersede / disengage / deactivate), **MANAGE 4.1** (appeal and override), **GOVERN 5.1 / 5.2** (stakeholder engagement and communication), and relevant OWASP ML Top 10 / MITRE ATLAS anchors — notably **OWASP ML03 / MITRE AML.T0057** (data leakage), because opting out of generation does not automatically opt out of logging.

Grounding. The structure follows **NIST AI Risk Management Framework (AI RMF 1.0)** sub-categories listed above. The threat anchors are drawn from the **OWASP Machine Learning Security Top 10** and **MITRE ATLAS**. Only these three sources are authoritative; the feature-level facts (the Drafter surfaces, pilot cohort, the specific storage window) are instructional context and must be re-sourced by any team adapting the design.

## 2. Worked answer and implementation

### 2.1 Feature under opt-out — AI Ticket Drafter v1

Continuing the running example (mod-003 / mod-005 / mod-006 / mod-008 / this module's exercise-01 and exercise-02). The Drafter is invoked by `/draft-ticket <slack-thread-link>`, returns an ephemeral draft to a support engineer, and logs a prompt hash and metadata for 30 days (no customer PII) per the retention policy declared in exercise-02 §2.3.

Opt-out is relevant for three reader populations:

- **Individual support engineers** who do not want to use the Drafter for personal, procedural, or performance-concern reasons.
- **Support leads** who want to opt out an entire team (e.g., "we are not using the Drafter on enterprise-tier escalations").
- **The kill switch (operator-initiated pause)** — not literally an "opt-out" but a related disengagement; the flow must coexist with it so the user's opt-out survives a kill-switch toggle and vice versa.

### 2.2 Scope-of-opt-out declaration

```
Drafter v1 — What "Off" Means
Version: 1.0   Owner: <PM>   Reviewed: 2026-12-19

When a user has opted out:

  TURNS OFF
  ─────────
  • /draft-ticket returns a short message explaining the opt-out
    and offers to re-enable, instead of producing a draft.
  • The user's thread text is never sent to the LLM provider.
  • The user's invocations are not counted in the drafter-usage metric.
  • The user is excluded from the pilot-cohort feedback nudges.

  DOES NOT TURN OFF
  ─────────────────
  • The audit log still records that /draft-ticket was invoked and
    that it was declined because of opt-out status, so a later
    audit can tell the command was attempted. The log line carries
    no thread text.
  • If the user is referenced by a colleague's draft (e.g., their
    name appears in a Slack thread a colleague is drafting from),
    the Drafter still runs for the colleague. Opt-out is for the
    invoker, not the subject. See "limits" below.
  • Deprecation / kill-switch notices are still delivered to the
    user; opt-out is not a mute.

  DATA TREATMENT CHANGES
  ──────────────────────
  • No new prompt records are created for the user's invocations.
  • Existing prompt records from before opt-out are retained for
    the remainder of the 30-day retention window, then deleted on
    the normal schedule. Users who want their existing records
    deleted earlier can request this via <contact>.

  LIMITS (named explicitly so users can act on them)
  ──────────────────────────────────────────────────
  • Opt-out is per-user. A user's name may still appear in another
    user's draft; the control for *that* is to raise it with the
    PM — individual mention-removal is a case-by-case request,
    not a toggle.
  • Admin-level opt-out (team-wide) supersedes individual choice
    *for the team's use*; it does not revert an individual's own
    opt-out to "on." The more restrictive setting wins.
```

Two moves worth defending explicitly:

- **"Does not turn off" is a section.** Users who opt out of AI assume broadly that "nothing AI-related happens with me." That is almost never fully true (audit logs, deprecation comms, references in other users' drafts). Naming it is honest; failing to name it is where trust gets quietly damaged.
- **Logs still record the attempt and the decline.** This looks like a surveillance issue; it is the opposite. The audit log is the evidence that the opt-out was honored. A system that erases all trace of the attempt is a system where "did you honor the opt-out?" is unanswerable.

### 2.3 User-facing flow — three entry points

The three entry points converge on the same durable state. The PM's design discipline is that the user never has to find the "right" entry point; any path works.

#### Entry point A — from the feature itself (in-Slack)

```
┌─ /draft-ticket  <thread> ──────────────────────────────────────┐
│                                                                 │
│  🤖  AI draft — please review before filing.                   │
│  …draft…                                                        │
│                                                                 │
│  [ File ]  [ Edit ]  [ Discard ]  [ Report bad draft ]         │
│                                                                 │
│  ———                                                            │
│  Not useful? [ Opt out of /draft-ticket ]                      │
└────────────────────────────────────────────────────────────────┘
```

Click "Opt out of /draft-ticket" → short modal:

```
Turn off /draft-ticket for yourself?

  • The command will stop drafting for you.
  • Your invocations won't be sent to <provider>.
  • You can turn it back on anytime in Settings or by typing
    /draft-ticket --enable.
  • What this does NOT do: the command still exists for your
    teammates. Your name may still appear in a teammate's draft
    if you're mentioned in their Slack thread. If you want to
    raise that, DM <PM>.

  [ Turn it off ]  [ Cancel ]
```

After "Turn it off":

```
✓  /draft-ticket is off for you.
Receipt: opt-out-id = OPT-U42-2026-12-19-0003
Re-enable anytime: /draft-ticket --enable  or  Settings → AI
```

Design notes:

- **The "opt out" button is on the draft surface itself.** The most common moment users want to opt out is the moment they are reading a bad draft. Making them navigate to Settings to express that is friction aligned with the system's interests, not the user's.
- **The modal names the limits explicitly** ("your teammates can still use it," "your name may still appear in a teammate's draft"). Users who click opt-out with wrong expectations later feel misled; naming the limit at the modal is the honest surface.
- **The confirmation includes an opt-out ID.** It is a receipt. Users and the PM can both reference "OPT-U42-2026-12-19-0003" in any later conversation, which matters most during the inevitable "I thought I opted out of this" post-incident conversation.

#### Entry point B — Settings page

A single Settings area for AI features; one row per feature; a toggle per row with the same scope-of-off language as the modal above.

```
Settings → AI features

  ✓  AI Ticket Drafter                         [ On  / Off ]
     What it is: /draft-ticket in Slack. See help.
     What "Off" means: [ details ]
     Your current state: ON  (last changed: 2026-11-04)

  …other AI features appear here with the same shape…

  [ Export your AI activity log ]   [ Delete your retained records ]
```

Design notes:

- **The Settings row shows the current state and the last change date.** Durability is visible — if the user recalls opting out and the row says "ON (last changed: 2026-11-04 by admin)," the user can tell what happened.
- **Two action buttons at the bottom of the page:** the user can export their own AI-related log (what the system has about them) and can request earlier deletion of retained records. Both buttons discharge **GOVERN 5.2** (stakeholder communication about system handling) and **MANAGE 4.1** (override / appeal).

#### Entry point C — admin / team-wide

```
Admin → AI features → AI Ticket Drafter

  Team-wide availability:
    ( ) Available to everyone on the team     (default)
    (•) Available only to listed members
        [ user list ]
    ( ) Disabled for the team

  Notes:
   • Users on the team can independently opt out themselves; the
     admin setting controls availability, not per-user choice.
   • The more restrictive setting wins: if you disable team-wide,
     a user's "On" setting cannot override that.
   • Users will see a short message in Slack if their access
     changes: "AI Ticket Drafter availability updated by <admin>."

  [ Save ]
```

Design notes:

- **The admin flow is a different control (availability) from the user flow (consent to invoke).** Collapsing them produces the "the admin opted me in" or "the admin can't opt me out of my own choice" category of ambiguity. Keep them separate and name which wins at which boundary.
- **Users are notified when admin availability changes.** A silent admin change is a transparency failure (**MEASURE 2.8**).

### 2.4 State machine

The states and transitions are explicit so the "off" state cannot drift under a release.

```
                        ┌─────────────┐
                        │   on-fresh  │  default for new users on a team
                        └──────┬──────┘
                               │
            user disables      │       admin disables team-wide
          ┌────────────────────┼──────────────────────────┐
          │                    │                          │
          ▼                    │                          ▼
┌───────────────────┐          │               ┌───────────────────┐
│  opted-out-by-user│          │               │ opted-out-by-admin│
└────────┬──────────┘          │               └─────────┬─────────┘
         │                     │                         │
         │                     │                         │
         │ user re-enables     │ admin re-enables team   │
         ▼                     ▼                         │
                        ┌─────────────┐                  │
                        │  on-chosen  │ ◄────────────────┘
                        └──────┬──────┘
                               │
              operator kill-switch flips (feature-wide pause)
                               │
                               ▼
                   ┌────────────────────────┐
                   │  paused-by-kill-switch  │
                   └────────────────────────┘
                   │  independent of user/admin state;
                   │  on kill-switch release, state
                   │  reverts to whatever it was before.
```

Rules the state machine enforces:

1. **Opt-out is sticky across releases.** State is persisted in the user record, not in a client-side cookie, not in a per-release config file. A release that would change the default does not reset existing user state; new users (created after the release) get the new default; existing users keep their state.
2. **The more restrictive setting wins.** `opted-out-by-admin` + `on-chosen` by a user evaluates as "off." The user's choice is preserved in the record and is restored if the admin re-enables; the user does not have to opt out twice after the admin re-enables.
3. **Kill-switch is orthogonal.** When the kill switch flips, the user-facing message changes, but user state is not modified. On release of the kill switch, users return to their prior state.
4. **State changes are logged.** Each transition writes an audit entry with actor (user / admin / operator), timestamp, and prior state. The user's own history is readable via "Export your AI activity log."
5. **"On-fresh" and "on-chosen" are different states.** A user who has never interacted with the toggle is in `on-fresh`; a user who disabled and then re-enabled is in `on-chosen`. The distinction matters for migration (a future default-off change can migrate `on-fresh` users to off without overwriting an `on-chosen` choice).

### 2.5 Verification — the user can see it; the operator can confirm it

The opt-out needs two confirmation surfaces.

**User-facing (consumer of the opt-out):**

- The confirmation screen (§2.3 entry point A) shows an opt-out ID at the moment of the action.
- The Settings page shows "Current state: OFF (last changed: 2026-12-19 by you)" — reminder that this is a durable choice.
- Any `/draft-ticket` invocation while opted out returns a short message that includes the current state: `"Drafter is off for you (since 2026-12-19). Turn it back on with /draft-ticket --enable."` Users who forgot they opted out can rediscover it without a settings dive.
- Users can `Export your AI activity log` → downloadable file with their opt-out history and all logged events.

**Operator-facing (person honoring the opt-out):**

- An internal endpoint `/admin/ai-state/user/<user_id>` returns the current state record plus a hash of the last ten log lines for that user. The hash lets an auditor verify the log is consistent without reading user content.
- The CI job that runs the injection eval set (per exercise-01 §2.5) includes a test: opt a synthetic test user out, invoke the Drafter as that user, and assert that **zero bytes of thread text reach the LLM provider**. This is a wire-level test, not a settings-level test — it catches the failure mode "the toggle updates in the UI but background code still sends the thread text."

### 2.6 Governance mapping of the flow

| Element of the flow | RMF anchor | OWASP / ATLAS anchor |
|---|---|---|
| In-feature opt-out button + modal | **MANAGE 4.1** (appeal and override) | — |
| Settings page row + state visibility | **MEASURE 2.8** (transparency); **MANAGE 4.1** | — |
| Admin team-wide availability | **MANAGE 2.4** (supersede / disengage / deactivate) | — |
| Scope-of-off declaration (§2.2) | **GOVERN 5.2** (communicating about system impact and limitations) | — |
| State machine with sticky-across-releases rule | **GOVERN 1.4** (lifecycle processes) + **MANAGE 2.2** (sustain the value) | — |
| "Delete your retained records" button | **GOVERN 5.2**; **MEASURE 2.7** (security and resilience); **MANAGE 4.1** | **OWASP ML03**; **MITRE AML.T0057** |
| Wire-level opt-out test (CI) | **MEASURE 2.6** (safety demonstration); **MEASURE 2.7** | **OWASP ML03**; **MITRE AML.T0057** (the test catches the "opted out in UI, still logging in backend" leak shape) |
| Kill-switch coexistence (state orthogonality) | **MANAGE 2.4** + **MANAGE 2.3** (unknown-risk response) | — |
| Admin change notifications to users | **MEASURE 2.8** (transparency to the user when their state changes) | — |

Two anchors worth calling out:

- **The wire-level test is anchored to OWASP ML03 and ATLAS AML.T0057.** The failure mode "the UI says opted-out, but the service still sends the data" is a deployment-time data-leakage shape; it is not covered by a settings-level test. The mitigation is a test that reads what crosses the wire, not what the UI shows.
- **State is anchored in GOVERN 1.4 / MANAGE 2.2.** A lifecycle process that regenerates user state on each release is not a lifecycle process; it is a lifecycle event. The sticky-across-releases rule is the lifecycle discipline; without it, opt-out is a snapshot and users correctly stop trusting it.

### 2.7 Edge cases

| Situation | Behavior |
|---|---|
| User opts out while a draft is in-flight | The in-flight draft completes and is returned (otherwise the user sees a confusing error). The *next* invocation is blocked. The confirmation screen says "Your opt-out is in effect from your next invocation." |
| User is referenced in a teammate's thread; teammate drafts | The Drafter runs for the teammate. The opted-out user's name may appear in the draft. The opt-out does not suppress this. The scope-of-off declaration names this limit; an individual-mention-removal is a separate case-by-case request. |
| User asks to delete their retained records mid-retention | Honored. The 30-day retention window is a ceiling, not a floor. Deletion is confirmed with a receipt and reflected in "Your AI activity log" immediately. |
| User's team is admin-disabled; user tries to re-enable themselves | The toggle in Settings shows "Unavailable — team setting." Attempts to re-enable via `/draft-ticket --enable` return the admin-availability message. The user's intent is preserved; if the admin re-enables, the user's prior state applies. |
| Kill switch is flipped while user is opted out | The Drafter returns the kill-switch message, not the opt-out message. On kill-switch release, the user is still opted out. |
| User opts out and later deletes their account | The remaining retained records are purged on the normal schedule or on an expedited path if the user requested earlier deletion. The opt-out record survives for the audit log's lookback window (so a later audit can tell the user was opted out before deletion). |
| Default-off migration (future release flips default) | Users in `on-fresh` migrate to `off`. Users in `on-chosen` are not touched. A one-time Slack notice is sent to migrated users explaining the change and how to re-enable. |

## 3. Validation steps

1. **Three-click test.** From the primary feature surface, how many clicks to opt out? If more than two, the opt-out is friction-asymmetric with the "use the feature" path and should be moved. The design here is one click to the modal, one click to confirm.
2. **Wire-level test.** Opt a synthetic user out. Invoke the Drafter as that user. Assert at the network layer (proxy capture or recorded fixture) that no bytes of thread text reach the LLM provider. A UI-only test here is insufficient; deployment-time leaks hide between the toggle and the wire.
3. **State-durability test.** Opt a user out. Push the next release to staging. Confirm the user remains opted out. Then apply a configuration change that touches defaults. Confirm the user still remains opted out. This is the test that catches the "release reset opt-outs silently" failure.
4. **More-restrictive-wins test.** Opt a user in. Admin-disables the team. Confirm the user cannot use the Drafter. Admin re-enables the team. Confirm the user is back to their prior state (on), without having to click anything.
5. **Receipt test.** Opt out. Note the opt-out ID. Re-visit Settings. Confirm the state is visible and the date matches. Export the AI activity log. Confirm the opt-out event appears with the same ID. A missing receipt somewhere is a trust leak.
6. **Scope-of-off readability test.** Hand the scope-of-off declaration to someone who has never seen the Drafter. Ask: "if you opt out, what still happens?" If they cannot name at least two "does not turn off" items (logs, references in teammates' drafts, deprecation notices), the declaration is not landing — tighten the "DOES NOT TURN OFF" section until it does.
7. **Kill-switch coexistence test.** Opt a user out. Flip the kill switch. Confirm the user sees the kill-switch message, not the opt-out message, and that the state record is unchanged. Release the kill switch. Confirm the user is still opted out.
8. **Admin-change notice test.** Admin-disable the team. Confirm users receive the notification in Slack. Admin re-enable. Confirm users are notified of the change, not silently flipped back on.
9. **Mention-limit test.** Opt a user out. Have a teammate use the Drafter on a thread that contains the opted-out user's name. Confirm the draft includes the name (expected per scope-of-off). Confirm the opted-out user has a path (DM the PM) to raise it. The *absence* of an automatic suppression here is deliberate; the *presence* of the path is required.
10. **Six-month readability test.** A PM who did not design the flow reads the scope-of-off declaration, the state machine, and the settings page. Ask them to describe what "off" means in two sentences. If their sentences include "and also," the declaration is too subtle; simplify until the two sentences are tight.

## 4. Rubric or review checklist

Score each dimension 0–3 (0 = missing, 1 = weak, 2 = solid, 3 = exemplary). Total /30. Pass ≥ 21 with no dimension at 0.

| # | Dimension | 0 — missing | 2 — solid | 3 — exemplary |
|---|---|---|---|---|
| 1 | Scope-of-off declaration names both what turns off and what does not | Only "what turns off" | Both sections present and specific | "Does not turn off" section is at least as long as "turns off" and matches reality |
| 2 | Opt-out entry point exists on the feature surface itself | Opt-out only in Settings | A button on the feature | ≤ two clicks total; copy names the limits |
| 3 | Admin-level control is distinct from user-level control | One toggle for both | Two separate controls | "More restrictive wins" rule explicit in UI and behavior |
| 4 | State machine is explicit with named states | Implicit boolean | States + transitions documented | Sticky-across-releases rule is a persistence test, not a convention |
| 5 | Verification surfaces exist for user and operator | Opt-out is invisible after the click | User sees state + date; operator can query state + log | Operator surface includes a hash-based audit view, not raw content |
| 6 | Wire-level test exists in CI | Only UI / settings tests | Wire-level test with zero-byte assertion | Also run on every provider version change |
| 7 | Kill-switch and opt-out are orthogonal | They overwrite each other | State is preserved under kill-switch | Release of kill switch restores precise prior state; tested |
| 8 | Receipt (opt-out ID) is issued and visible | No receipt | ID at confirmation | ID appears again in Settings and in the exportable log |
| 9 | Admin-caused changes notify users | Silent admin change | Users see a Slack note on admin change | Note includes the admin, the reason, and the user's path to re-enable if allowed |
| 10 | Governance mapping exists | No mapping | RMF sub-categories tied to flow elements | Threat anchors (ML03 / AML.T0057) tied to the wire-level test |

## 5. Common mistakes

- **Shipping a settings toggle and calling it an opt-out.** A toggle is one surface. The opt-out is the end-to-end behavior: UI, backend, logs, admin interaction, kill-switch interaction, retention behavior. Without the rest, the toggle is a trust liability.
- **Opt-out that honors the UI but not the backend.** The user sees "Off"; a background summarizer still sends their thread text to the provider. The fix is the wire-level test (§2.5); the absence of this test is the single most common silent failure.
- **Opt-out that resets on release.** A release that re-initializes defaults overwrites user state because state lived in config, not in the user record. Users rightly conclude the opt-out is theatre. The fix is persisting state in the user record and testing durability across a staging release.
- **No receipt.** The user clicks, the screen refreshes, nothing is said. A week later the user asks "did I opt out, or did I just think about it?" and nobody can answer. Receipts are cheap and make the opt-out legible.
- **Admin and user controls tangled.** Collapsing admin availability and user consent into one toggle produces either "admin can un-opt-me" ambiguity or "user can override admin" risk. Keep them separate; state the precedence ("more restrictive wins") explicitly; ship them as two UI rows.
- **Hiding the "does not turn off" list.** Users who opted out expecting broader off-ness later find a residual trace and feel misled. Naming the limits up front is not a deterrent — users who opt out still opt out — but it moves the trust conversation to the moment of the action, not post-incident.
- **No deletion path separate from opt-out.** Opt-out stops new data creation; it does not delete existing records. A user who wants their retained records gone needs a separate button. Collapsing them is confusing (do they want to stop using the feature, or clear the past?); separating them is honest.
- **Treating kill-switch and opt-out as the same mechanism.** Kill-switch is operator-initiated and feature-wide; opt-out is user-initiated and per-user. Overloading one onto the other breaks either or both. Make them orthogonal and test the matrix.
- **Not notifying users of admin changes.** A team's AI feature is silently disabled; users are confused; some of them think they broke it. Notification is a two-line Slack message; its absence is a transparency failure (**MEASURE 2.8**).
- **No wire-level test.** The deployment path contains at least one pipeline (log scrubbing, prompt logging, usage analytics) that was written before the opt-out flow and has no idea the opt-out exists. The wire-level test is the only way this is caught before an incident.
- **No audit trail of state changes.** An opt-out that cannot be audited is an opt-out the organization cannot defend in a later review. State changes should be log entries with actor, prior state, and timestamp; the user's own view of these entries lives in "Export your AI activity log."

## 6. References

- NIST AI Risk Management Framework (AI RMF 1.0) — **MANAGE 2.4** (supersede / disengage / deactivate) anchors the admin availability control and the kill-switch coexistence; **MANAGE 4.1** (appeal and override) anchors the per-user opt-out and the receipt; **GOVERN 5.1 / 5.2** (stakeholder engagement and communication) anchor the scope-of-off declaration and the admin-change notifications; **MEASURE 2.6 / 2.7 / 2.8** anchor the wire-level test and the state-visibility surfaces; **GOVERN 1.4** (lifecycle processes) anchors the sticky-across-releases persistence rule — https://www.nist.gov/itl/ai-risk-management-framework
- OWASP Machine Learning Security Top 10 — **ML03 Model Inversion Attack** anchors the data-handling consequences of opt-out and the deletion path; the wire-level test is the direct mitigation for the "opted out in the UI, still sending data" shape of ML03's deployment-time surface — https://owasp.org/www-project-machine-learning-security-top-10/
- MITRE ATLAS — **AML.T0057 LLM Data Leakage** is the specific deployment-time failure that the wire-level opt-out test targets; the existence of a prior-state audit record (for state transitions) is the forensic artifact the AML.T0057 incident playbook would need — https://atlas.mitre.org/

<!-- The illustrative feature (Drafter v1), user population (internal support engineers), retention window (30 days), state names (on-fresh / on-chosen / opted-out-by-user / opted-out-by-admin / paused-by-kill-switch), opt-out receipt format, and copy wording are instructional context chosen so the exercise can show the full flow once. The running example is reused from mod-003 / mod-005 / mod-006 / mod-008 and this module's exercises 01 and 02 so cross-module references stay interpretable. Only the three listed sources (NIST AI RMF, OWASP ML Top 10, MITRE ATLAS) are authoritative. Teams adapting this flow should keep: the scope-of-off declaration with the "does not turn off" section, the three-entry-point convergence on a single state, the state machine (especially sticky-across-releases), the wire-level opt-out CI test, the receipts and audit log, and the "more restrictive wins" rule between admin and user. Specific durations, cohort sizes, and UI copy are to be re-sourced per team and per deployment. -->
