# Nex and ProtoBot V2: what V2 can borrow

> **Status: comparison, 2026-11-02.** ProtoBot V2 is
> `docs/architecture/ProtoBotV2.md` at `6f4d713` (PR #331, not adopted);
> `V2:<line>` points into it. Nex is the local checkout of
> `lukaskellerstein/nex` on 2026-11-02; `nex:<path>:<line>` is relative to
> its root. Out of scope, on purpose: self-improvement, environments,
> deployment and operations.
>
> Every Nex item is marked **Built** (code exists, usually with tests) or
> **Designed** (an ADR or `nex-design.html` only). Nex's README says only
> cycle 1 runs, and many ADRs say "designed, not built". I read the key
> code myself (queue, task, build, review, triage, verify, spec check,
> requirement schema). The rest comes from a full read by a helper agent
> and is cited so you can check it.

This document does not list the overall differences. It answers one
question: **where does Nex already have a better answer for something V2
leaves thin, and where is V2 better, so the idea should flow the other
way?**

**Contents:**

- [1. The verdict](#1-the-verdict)
- [2. Where the borrowings plug in](#2-where-the-borrowings-plug-in)
- [3. The eight borrowings](#3-the-eight-borrowings)
- [4. Where V2 is better than Nex](#4-where-v2-is-better-than-nex)
- [5. Proposed order](#5-proposed-order)

---

## 1. The verdict

V2's skeleton is sound: a living spec in Git, evidence per requirement
after every merge, and one serialized coordinator. My concern matches
yours, but it is narrower than "too simple". **V2 is thin exactly where it
trusts one agent and has no fallback.** Those are four places:

| V2 trusts | With no fallback for | Nex has |
| --- | --- | --- |
| One coder to write both code and tests | Tests that are weak or gamed | A separate test author first, protected acceptance tests, a test-gaming review lens (Built) |
| The coordinator's grouping by requirement IDs | Two coders in the same files | Planned file paths per unit, an overlap check before start (Built) |
| A coder run to finish | A run that fails again and again | 3 attempts with the failure fed back, then a human gate (Built) |
| Evidence gaps to start all work | A bug that no test catches | A triage step that names the broken requirement (Built) |

Nex also has four smaller ideas that fit V2 cheaply. V2 is better than Nex
in five places, listed in [section 4](#4-where-v2-is-better-than-nex).

---

## 2. Where the borrowings plug in

The V2 pipeline, with each Nex borrowing at the place it would sit. The
numbers match [section 3](#3-the-eight-borrowings).

```mermaid
flowchart TB
    SI["Source issue"]
    N1["N1 Triage<br/>spec needed, or bug against REQ-X,<br/>or needs-info with closed questions"]
    DA["Drafting agent"]
    N7["N7 Validator rules<br/>vague words, numbers need units,<br/>type matches the sentence"]
    N8["N8 Conflict check<br/>against open spec PRs too"]
    SPR{"Spec PR merge"}
    EV["Main evidence"]
    CO["Coordinator"]
    N4["N4 Planned paths<br/>overlap check + a reason in words"]
    N3["N3 Attempt cap<br/>3 tries, fault class fed back,<br/>too-big exit, then a human"]
    TA["N6 Test author<br/>separate run, first"]
    CD["Fullsend coder"]
    N2["N2 Red-first check<br/>new tests fail on base"]
    RV["Fullsend reviewer"]
    N5["N5 Review routes<br/>patch / intent_gap / bad_plan;<br/>unfinished review is not clean"]

    SI --> N1
    N1 -- "new or changed behavior" --> DA
    N1 -- "bug against REQ-X" --> CO
    DA --> N7 --> N8 --> SPR --> EV --> CO
    CO --> N4 --> N3 --> TA --> CD --> N2 --> RV --> N5
    N5 -- "patch" --> CD
    N5 -- "intent_gap" --> SI
    N5 -- "bad_plan" --> CO
    N3 -- "too big" --> CO

    classDef nex fill:#fff3cd,stroke:#b8860b,color:#000
    class N1,N2,N3,N4,N5,TA,N7,N8 nex
```

The yellow boxes are new. Everything else is V2 as proposed.

---

## 3. The eight borrowings

### N1 · Triage that names the broken requirement

**V2 today.** A source issue is a hint. Automatic triage is off
(V2:638-641). Work starts from evidence gaps only. A bug that no test
catches has no stated starter: the code-only path exists (V2:486-490), but
nothing creates its managed issue, and a manual `/fs-code` "cannot bypass
admission" (V2:700-701).

**Nex (Built).** A read-only triage agent decides one action per ticket
(`nex:platform/prompts/triage.md:9-25`):

| Action | Meaning |
| --- | --- |
| `ready-to-spec` | New or changed behavior: write EARS first |
| `ready-to-plan` | "a bug against behavior that existing requirements already describe"; names the violated IDs |
| `needs-info` | At most 3 closed questions, "Never ask an open question" |
| `split` | 2 to 5 child tickets, one goal each |
| `duplicate` | Names the other ticket |
| `wontfix` | Out of scope, with the reason |

It also records `blocked_by`, only for hard dependencies: "two tickets that
touch the same area are not a dependency" (`triage.md:36-46`).

**Borrow.** A triage step in front of the drafting agent. Its
`bug against REQ-X` output is the missing starter: the coordinator may
create a managed issue scoped to `REQ-X` even when the evidence is green,
because the triage record says the evidence is wrong. The triage output is
coordination data, never behavior authority, so it fits V2:190-203.

### N2 · Red-first check for bug fixes

**V2 today.** The coder adds tests and code in one PR. Nothing checks that
the new test would have caught the bug.

**Nex.** The test-author prompt says "Tests must fail now … A test that
passes on an empty implementation is a bug in the test" (Built, prompt
only). No program checks it: verify runs only after the implementer
(`nex:platform/nex/temporal/workflows.py:212-227`).

**Borrow, and do better than Nex.** A deterministic CI step for PRs that
come from an N1 bug issue: run the PR's new or changed tests tagged
`@req:REQ-X` against the **base** commit. At least one must fail there and
pass on the PR. This is my proposal, not Nex code. It turns "the reviewer
judges adequacy" into a fact for the one case where a fact is cheap.

### N3 · Attempt cap, fault class and a too-big exit

**V2 today.** "No TTL, unbounded retry loop, or exactly-once claim is
needed." Failed or ambiguous runs keep `assignment-active` until a human
runs `workflow_dispatch` (V2:716-721). Nothing counts attempts, and a coder
cannot say "this issue is too big".

**Nex (Built).**

- A task gets `max_attempts`, default 3
  (`nex:platform/nex/temporal/workflows.py:1210`). Each attempt receives the
  last failure (`workflows.py:1253-1254`).
- The failure is sanitized into a **fault class**: `build`, `lint`,
  `acceptance`, `test` (`nex:platform/nex/runner/verify.py:23-35`, `83-89`).
- After the cap: a comment with the last failure, label `blocked`, and a
  human chooses `/approve-plan` or `/replan <hint>` (`workflows.py:1217-1227`).
- The implementer may exit `too_big` or `blocked`. Each opens a human gate
  (`workflows.py:1240-1252`).

**Borrow.**

- An `attempts` field on the managed issue. The post-script increments it on
  each dispatch and sets `blocked` at 3, with the last fault class.
- `too-big` as a legal coder outcome. It maps to V2's existing
  `needs-replan` label, so the coordinator splits the issue. No new label.
- The fault class in the next dispatch's input, so the coder does not start
  blind.

This keeps V2's "no retry loop" rule: the cap stops retries, it does not
add them.

### N4 · Planned paths and an overlap check with a reason

**V2 today.** Admission gives disjoint **requirement-ID** scopes. V2 says
itself that "disjoint scopes may still share code or tests" and leaves it
to Git, review and CI (V2:714-716). How much coupling to serialize is open
question 3 (V2:1056-1059).

**Nex (Built).** Each task in the plan lists `paths`. The scheduler runs
four checks before a ticket starts, and the first one that fails becomes
the `why` that people see (`nex:platform/nex/temporal/queue.py:12-14`):

1. on hold;
2. blocking tickets still open;
3. a planned path overlaps a started ticket, with globs and directory stems
   (`queue.py:31-40`). The reason reads "waits for #4: both change src/x"
   (`queue.py:91-94`);
4. no free slot, or over budget.

At build start, Nex merges main into the branch and replans when main
changed files the plan touches (`workflows.py:1443-1455`).

**Borrow.**

- The coordinator agent proposes `paths` for each managed issue. The
  post-script refuses to admit an issue whose paths overlap an active
  assignment. This is a pure function, like Nex's `plan_grants`.
- Every queued issue gets a one-line `why` in the coordinator status issue.
- Know the limit: paths are planned, not measured. In Nex the review fixer
  may write outside them (helper report,
  `nex:platform/nex/runner/taskgen.py:267-269`).
  V2 would keep CI and review as the backstop.

### N5 · Review routes, and "an unfinished review is not clean"

**V2 today.** One Fullsend reviewer (V2:809-826). The coder must not edit
requirement text (V2:799). V2 does not say how a coder or reviewer reports
"the requirement itself is unclear".

**Nex (Built).**

- The aggregator gives each finding a route: `patch`, `intent_gap` (the
  spec is ambiguous), `bad_plan` (the approach is wrong), `defer`,
  `wontfix` (helper report, `nex:platform/prompts/aggregate.md`).
- "A lens that did not finish found nothing, which is not a clean lens"
  (`workflows.py:374-402`). A missing lens turns `ready-for-human` into
  `needs-human`.

**Borrow.**

- Two routes, as structured reviewer output: `intent_gap` opens a source
  issue for a new spec PR; `bad_plan` sets `needs-replan`. This closes the
  "how is a spec gap raised?" hole.
- The rule that a review run that failed or returned no structured result
  counts as "not reviewed", never as "no findings".

The five parallel lenses and the ledger are a Fullsend question, not a V2
one.

### N6 · A separate test author, first

**V2 today.** The coder writes code and tests. Tests "are not
human-frozen" (V2:567-569), and the reviewer judges adequacy. V2 calls
this "a deliberate assurance tradeoff" (V2:817-821).

**Nex.**

- Built: a `test-author` run writes `tests/acceptance/<F>/**` before the
  implementer, on the first attempt only (`workflows.py:212-216`). By
  default it uses another vendor's model (helper report,
  `nex:platform/nex/dispatcher/config.py:50-67`).
- Built: the implementer may read the acceptance tests but not write them.
  `tests/acceptance/**` is a protected path, and CI checks the
  `Nex-Role: test-author` commit trailer (helper report,
  `nex:examples/repo-config/.github/workflows/merge-gate.yml:40-63`).
- Built: the `verification-gap` lens hunts weakened asserts, new skips and
  acceptance files touched without that trailer (helper report,
  `nex:platform/prompts/review-verification-gap.md:26-37`).
- Designed: held-out tests the implementer never sees, and a mutation score
  with floor 0.60 as a graded finding, not a block (`ADR-019`, lines 3
  and 17-43, in `nex:docs/architecture/adr/`).

**Borrow, in two sizes.**

| Size | What | Conflict with V2 |
| --- | --- | --- |
| Small | The `verification-gap` checklist in the Fullsend reviewer prompt | None |
| Large | A separate test-author dispatch per managed issue, and tests tagged `@req` changeable only with a reviewer finding | Reverses V2's "tests are not frozen" principle. Needs an explicit decision |

This is the biggest choice in this document. It brings back V1's idea that
one model must not write both the code and the test that judges it, in a
much lighter form than V1's Worker A and Worker B.

### N7 · Validator rules from Nex's spec check

**V2 today.** The validator checks structure: schema, one `shall`, IDs,
references, immutability (V2:512-526). Meaning is left to review.

**Nex (Built).** The spec checker adds three deterministic rules
(`nex:platform/nex/runner/spec_check.py:34-57`):

- a regex per EARS type, so the sentence must match its declared `type`;
- a condition word (`if`, `when`, `while`, `unless`) inside a `ubiquitous`
  requirement means the type is wrong;
- banned vague words: `user-friendly`, `fast`, `robust`, `appropriate`,
  `gracefully`, `as needed`, `etc` and others;
- a number with a unit in the text needs a `measure` block (metric,
  operator, value, unit) on the requirement
  (`nex:platform/schemas/requirements.schema.json:111-123`).

**Borrow.** The first three as validator checks. They are network-free and
deterministic, so they fit V2:528-531. The `measure` block is a schema
change; see [section 4](#4-where-v2-is-better-than-nex) for why V2 needs
care with extra fields.

### N8 · Conflict check against open spec PRs

**V2 today.** Conflicts are resolved before merge by human and agent
review (V2:574-584). When the base changes, the author updates and the
reviewer re-reviews (V2:583-584). Two spec PRs open at the same time do
not see each other.

**Nex (Built).** The spec checker resolves IDs on `origin/main` **and** on
each open `origin/spec/<feature>` branch (`spec_check.py:60-91`). The
specify agent writes `conflicts-with` against approved requirements and
open drafts. A human then answers `/supersede`, `/not-conflict <reason>`
or `/ready <feedback>` (helper report, `workflows.py:931-1020`).

**Borrow.** The drafting agent reads the open spec PRs as well as `main`,
and lists possible conflicts in the PR body. No `conflicts-with` record is
kept, so V2's rule against retained conflicts (V2:265-270) stays intact.

---

## 4. Where V2 is better than Nex

These are ideas to carry from V2 into Nex, not the other way.

| Topic | V2 | Nex |
| --- | --- | --- |
| Changing a requirement | Text is immutable; a change is a new ID + `supersedes` (V2:125-142) | Edited in place with the same ID; no version field (helper report, ADR-044) |
| Requirement → test evidence | An evidence report per active ID after every merge (V2:335-367) | `test_refs` and `catalog.json` exist, but no code reads them; drift watch is Designed (helper report) |
| What "done" means | Close only when every scoped ID's tests pass on `main`, re-checked per closure (V2:723-740) | The build PR says `Closes #n`, and on merge the ticket closes with "Requirements … are covered by acceptance tests" (`workflows.py:1468`, `1482`), a claim nothing checks |
| Whole-spec view | Every active requirement is measured after every merge, so untested ones show up | Work is ticket by ticket; no project-wide list of untested requirements |
| ID scheme | `REQ-<SCOPE>-<NNNNN>`, by area (V2:254) | `REQ-FEAT-142-003`, by the ticket that created it (`requirements.schema.json:53-57`); a long-lived rule keeps an old ticket number |

One more point about N7's `measure` block and Nex's `acceptance` examples
(`requirements.schema.json:98-126`). They are good for test authors, but in
V2 "only the requirement text is normative" (V2:111-116). If V2 adds
`acceptance` examples to the record, it must say that they are
illustrations the tests must cover at least, never extra conditions.
Otherwise V2 gets two sources of truth again.

---

## 5. Proposed order

Cheapest first. Effort is my estimate for a V2 that is not built yet.

| # | Borrowing | Effort | Touches a V2 principle? |
| --- | --- | --- | --- |
| N7 | Validator rules: type regex, condition word, banned words | S | No |
| N5 | Reviewer routes `intent_gap` / `bad_plan`; unfinished review is not clean | S | No |
| N3 | Attempt cap, fault class, `too-big` → `needs-replan` | S | No; it stops retries |
| N8 | Drafting reads open spec PRs | S | No |
| N1 | Triage with `bug against REQ-X` | M | Turns automatic triage back on, in a narrow form (V2:638-641) |
| N2 | Red-first CI check for bug PRs | M | No |
| N4 | Planned paths, overlap check, `why` in the status issue | M | Adds a field the coordinator owns |
| N6 | Separate test author, protected tagged tests | L | Yes: reverses "tests are not frozen" (V2:567-569) |

The first four close V2's open holes with almost no new machinery. N6 is
the one real design decision. It decides how much V2 trusts a single agent.
