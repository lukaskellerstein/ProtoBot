# Scenario 2 (V2): A new request on an existing prototype

**Situation:** Scenario 1 is done. V1 twin:
[`../../scenarios/02-add-feature.md`](../../scenarios/02-add-feature.md).
The prototype and its spec are on `main`, and there is history:

```text
git main:      spec/ (active + retired requirements), src/, tests/ tagged @req:<ID>
git branches:  some spec PRs still under review, some coder PRs open
GitHub Issues: open source issues, managed issues with labels
Actions:       the evidence report for the latest main SHA
```

Now you want something new: a feature, a different behavior, or a fix.

## Where does my feature request live?

As a **source issue** in GitHub Issues. There is no separate request
record and no refinement state: it is an ordinary issue. Automatic Fullsend
triage is off, so nothing starts coding from it (V2:638-641). Spec content
only enters Git when the drafting agent turns the ask into a spec PR.

## Who decides what it triggers?

**You and the drafting agent, ask by ask, in the source-ask checklist.**
There is no classification field and no Validation Rules table. Each ask
in the source issue ends in one of three places (V2:369-380):

1. **An existing active requirement.** The ask is already in the spec.
   This is how V2 handles a duplicate.
2. **A new requirement.** It gets a new ID. If it replaces an old one, it
   also gets `supersedes`, and the old record is retired in the same PR.
3. **An exclusion.** You leave the ask out on purpose, with a GitHub
   comment. Trusted preflight checks that a real human with write access
   wrote it.

After the merge, you decide nothing more. The coordinator reads the gap
between the spec and the evidence, and plans the work.

```mermaid
flowchart TD
    SI["Source issue<br/>'I want feature X'"]
    Q{"For each ask:<br/>what does the spec say?"}
    EX["Exclusion<br/>your comment, checked by preflight"]
    NEW["New requirement<br/>new ID"]
    REP["Replacement<br/>new ID + supersedes,<br/>old ID retired in the same PR"]
    OLD["Existing active requirement<br/>map the ask to it"]
    SPR["Spec PR<br/>spec paths only, you merge"]
    EV{"Main evidence<br/>for that ID?"}
    OK["Nothing to build"]
    BUG["Code-only path<br/>no spec change"]
    GAP["Untested or failing:<br/>a gap"]
    CO["Coordinator<br/>managed issue, admission"]
    CD["Fullsend coder<br/>implementation PR"]
    M["Auto-merge to main<br/>evidence again"]

    SI --> Q
    Q -- "leave it out" --> EX
    Q -- "Undefined:<br/>nothing covers it" --> NEW
    Q -- "Changes:<br/>a requirement must say<br/>something else" --> REP
    Q -- "Already covered" --> OLD
    NEW --> SPR
    REP --> SPR
    SPR -->|"merge"| EV
    OLD --> EV
    EV -- "passing,<br/>the code is right" --> OK
    EV -- "passing,<br/>but the code is wrong" --> BUG
    EV -- "untested or failing" --> GAP
    GAP --> CO --> CD --> M
    BUG -.->|"who starts it?<br/>not stated"| CD
    M --> EV
```

## The three change types

### Case A: Undefined

No active requirement covers the behavior. Example: adding a "forgot
password" flow to an auth API that never mentioned it.

- **Path:** source issue → drafting → spec PR with **new IDs** → merge →
  main evidence shows them as untested gaps → coordinator → managed issue →
  coder → implementation PR → auto-merge.
- **Output in Git:** new files under `spec/requirements/`, then code and
  tests tagged with the new IDs on `main`.

### Case B: Changes

A requirement exists, but you want different behavior. Example: "the
health check should say `healthy`, not `ok`" (V2:286-315).

- **Path:** the same as Case A, but the spec PR **adds a new ID**
  (`REQ-API-00003`) with `supersedes: REQ-API-00002`, and sets the old
  record to `retired` in the same PR. The text under `REQ-API-00002` never
  changes. The validator rejects any edit, even one word (V2:125-142).
- **Old tests:** they keep the tag `@req:REQ-API-00002`. They still run,
  but they count for no active ID. The new ID is uncovered until new tests
  pass (V2:317-333).
- **The coder's job:** change the code, add tests tagged
  `@req:REQ-API-00003`, and remove or retag the old test. My reading: the
  old test asserts `ok`, so it fails as soon as the code says `healthy`.
- **Work already running:** if a managed issue holds `REQ-API-00002`, the
  coordinator sets `needs-replan`, waits until the live run or PR settles,
  then replans or marks it `superseded` (V2:708-712).

### Case C: Contradicts (a true bug)

An active requirement exists and the code breaks it. Example: the spec
says "shall return 401 for expired tokens", but the system returns 200.

- **Key difference:** the spec is already right, so there is **no spec
  PR**, the same as in V1.
- **If a tagged test fails on `main`:** the evidence report shows a
  failure. "Failing tests in a complete report are valid gaps" (V2:631),
  so the coordinator plans it like any other gap.
- **If no test catches it:** V2 says "a bug already covered by adequate
  requirements and tests may take the code-only maintenance path"
  (V2:486-490). My reading: if no test fails, the tests are not adequate,
  and V2 does not say who turns the bug report into a managed issue.
  Automatic triage is off (V2:638-641), and a manual `/fs-code` "cannot
  bypass admission" (V2:700-701).

## Side-by-side

| | Undefined | Changes | Contradicts |
| --- | --- | --- | --- |
| What is wrong | The spec is silent | The spec says the wrong thing, by today's wishes | The code breaks the spec |
| Spec PR? | Yes: new IDs | Yes: new ID + `supersedes` + old ID retired | **No** |
| Human involved? | Yes: merges the spec PR | Yes: merges the spec PR | Only to file the bug |
| What the evidence shows | New IDs untested | New ID untested; old tests count for nothing | A failing test, or nothing |
| Who starts the code | The coordinator | The coordinator | The coordinator if a test fails; not stated otherwise |
| Output in Git | New requirement files, then code + tests | New file + retired old file, then code + retagged tests | Only the fix and a test |

The V1 version of this table is in
[`../../scenarios/02-add-feature.md`](../../scenarios/02-add-feature.md#side-by-side).
The big differences: Changes always cost a new ID in V2, and Contradicts
no longer has a direct path into a build.

## Inputs and outputs in this scenario

Case A or B, the feature path, end to end:

| Step | Input | Output | Where the output lives |
| --- | --- | --- | --- |
| Source issue | Your idea for the feature | An ordinary issue | **GitHub Issues** |
| Drafting | The issue + the current spec | New or replacing requirement files + the source-ask checklist | **Git**, spec PR branch + PR body |
| Spec PR merge | The reviewed diff | The new spec on `main` | **Git** `main` |
| Main evidence | `main` at that SHA | The evidence report: new IDs show as gaps | **Actions** artifact |
| Coordinator | Spec + report + issues + runs + PRs | A managed issue scoped to the new IDs, admitted when no other assignment holds them | **GitHub Issues** |
| Coding | The managed issue + the whole current spec | Code + tagged tests in an implementation PR | **Git**, PR branch |
| Review + merge | The candidate on the latest base | Reviewer verdict, full suite, auto-merge | **Git** `main` |
| Closure | The latest main evidence | The managed issue closes; the source issue closes when every ask is verified | **GitHub Issues** |

**One thing to notice:** in V1, the change set recorded an **applicable**
set: existing requirements that constrain the new work, for example "every
CLI subcommand shall support `--help`". V2 has no such list. Instead, "all
active requirements constrain the change" (V2:801), and the full suite
runs every test on every implementation PR. If the existing `--help`
tests do not reach the new subcommand, only the reviewer can notice.
