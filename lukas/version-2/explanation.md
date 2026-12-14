# ProtoBot V2: the whole process, with the invisible parts drawn in

> Written 2026-11-02 against John's V2 proposal,
> `docs/architecture/ProtoBotV2.md` at `6f4d713` (PR #331, not adopted).
> `V2:<line>` points into that file. This is the V2 counterpart of
> [`../wx.lukas-explanation.md`](../wx.lukas-explanation.md), with the
> same section numbers, so you can read the two side by side. It
> explains what the proposal says.

V2 does not use the V1 phase names. Sketching, Dimensioning, Building,
Inspecting, Sketch and Schematic do not appear in the proposal, and neither
do IdeaBot or demo artifacts. The flow is one diagram (V2:405-448) and seven
steps (V2:450-484). This document puts the parts that the diagram leaves
implicit back into one picture.

## 1. The model in three sentences

1. **Git holds the spec, CI holds the measurement, Issues hold
   coordination.** Requirement text in Git is the only obligation. An
   evidence report from CI says which tests ran and passed for which ID at
   one SHA. GitHub Issues say who works on what. Issues never add or
   override a requirement (V2:190-203).
2. **There is no delivery unit.** After every merge to `main`, spec or
   code, the coordinator compares the whole current spec with the evidence
   for that exact SHA, and turns the gap into managed issues. The first
   build is the same: every requirement starts as an untested gap
   (V2:144-182, V2:462-468).
3. **The human's involvement ends at the spec PR merge.** After it,
   grouping, dispatch, coding, review, merge and closure are automatic. A
   human comes back for four things only: a new spec PR, a process change,
   an explicit exclusion of a source ask, and manual recovery with
   `workflow_dispatch` (V2:369-380, V2:716-721, V2:856-869,
   V2:1028-1043).

The same three sentences in V1, for comparison:

| | V1 | V2 |
| --- | --- | --- |
| Stores | Git holds content, the WMS holds state | Git holds the spec, CI holds evidence, Issues hold coordination |
| Unit | requirements → one change set → one build work item | the whole spec against `main`, after every merge |
| Human | ends at the change-set approval | ends at the spec PR merge |

## 2. What "the specification" is

**The specification is every file on the specification side of the layout,
on `main`, at the latest SHA** (V2:205-226). It has no name per phase.

| Level | File | What it is |
| --- | --- | --- |
| 1. Vision | `Vision.md` | Purpose, users, outcomes |
| 2. Architecture | `Architecture.md` | Components and interfaces; it organizes constraint references |
| 3. Interface | `spec/interfaces/<name>.yaml` | A stable name, a kind such as `http`, and a description (V2:272-277) |
| 4. Requirement | `spec/requirements/REQ-<SCOPE>-<NNNNN>.yaml` | One EARS record per file (V2:233-263) |

Only level 4 is normative. Vision, Architecture and interface records
organize and explain. They "cannot impose an unstated condition or alter
requirement meaning" (V2:111-116).

One requirement record (V2:235-250):

```yaml
id: REQ-API-00002
type: event-driven
text: >-
  When an unauthenticated client sends GET /health, the service shall return
  HTTP 200 with a JSON body whose status field is "ok".
applies_to:
  interfaces:
    - health-api
  scopes:
    - api
relationships:
  - type: related-to
    target: REQ-API-00001
status: active
```

What is different from V1, concretely:

- **Fixed paths.** No `.protobot/project.yaml` points to the files. The
  layout is the contract (V2:205-226).
- **No contract format for interfaces.** V1 chose a format per interface
  type: OpenAPI or Smithy, `usage`, WIT. A V2 interface record is a name, a
  kind and prose (V2:272-277).
- **No only-writer.** In V1, `ears-manager` was the only thing allowed to
  write the spec. In V2 the drafting agent writes plain files, and the
  validator checks the result locally and in CI (V2:498-499, V2:512-531).
- **No change-set history.** Git history and the PR diff are the delta
  (V2:65-68). There is no `.protobot/change-sets/`.
- **No record of delivery.** The record has no `implemented` flag. Whether
  a requirement is met is read from the evidence report and the reviewer
  (V2:261-263).

So "a change to the specification" means one of these, always in a spec PR
that contains no implementation paths:

- add a requirement with a new ID;
- replace one: a new ID with `supersedes`, and the old record set to
  `retired` in the same PR. The text under an existing ID never changes,
  not even one word (V2:125-142);
- retire one;
- change `Vision.md`, `Architecture.md` or an interface record.

## 3. What each activity produces

All of them in order, with the automatic ones that the flow diagram only
names:

| # | Activity | Output | Lives in |
| --- | --- | --- | --- |
| 0 | Human intake | A **source issue**: a prose ask. A hint for priority, not a scope (V2:452-453) | GitHub Issues |
| 1 | Drafting | Requirement and interface files, edits to `Vision.md` and `Architecture.md`, and a **source-ask checklist** in the PR body (V2:454-457) | Git branch + PR body |
| 2 | Spec PR check | The split gate passes, then the specification profile runs: schema, IDs, immutable text, relationships, tag references (V2:871-892) | Actions check runs |
| 3 | Spec PR merge | The approved spec on `main`. Merge is approval (V2:184-188) | Git `main` |
| 4 | Main evidence run | The **evidence report** for that exact SHA. It also runs when tests fail (V2:458-461, V2:606-608) | Actions artifact |
| 5 | Reconciliation | Managed issues created, grouped or split, with dependencies and evidence links. Unassigned gaps are reported (V2:462-468, V2:666-689) | GitHub Issues |
| 6 | Admission | `assignment-active`, then `ready-to-code`, set with an App token (V2:469-472, V2:691-698) | GitHub Issues labels |
| 7 | Coding | An **implementation PR**: code plus tests tagged `@req:<ID>`, with non-closing references (V2:473-475, V2:782-807) | Git branch + PR |
| 8 | Review and implementation check | The reviewer's verdict, the full suite, an evidence report for the candidate (V2:809-826, V2:885) | PR review + Actions |
| 9 | Implementation PR merge | Code on `main`, merged on its own when no protected path changed (V2:1028-1030). Goes back to row 4 | Git `main` |
| 10 | Closure | A managed issue closes with the evaluated SHA and links in its rationale. A source issue closes when every ask is verified (V2:723-773) | GitHub Issues |

Rows 4 to 10 repeat after every merge. Rows 0 to 3 happen only when a
human wants a new behavior.

Two things worth knowing about row 1:

- The checklist maps every ask to a new or existing active requirement, or
  to an exclusion. An exclusion needs a real human comment from someone
  with write access, and trusted preflight checks it through the GitHub API
  (V2:369-380). Mapping an ask to an existing requirement is how V2 handles
  a duplicate.
- The checklist is "a planning hint, never proof of approval or
  completion" (V2:373-374). It matters again at row 10: the reviewer checks
  every ask against the code before the source issue closes.

## 4. The four records

| | Requirement | Spec PR + source issue | Managed issue | Evidence report |
| --- | --- | --- | --- | --- |
| Unit of | one obligation | one reviewed spec diff | one bounded assignment | one SHA |
| Made by | human + drafting agent | agent opens, human merges | coordinator: agent proposes, post-script applies | CI script |
| Lives in | Git, `spec/requirements/` | GitHub PR and issue | GitHub Issues | Actions artifact, never committed |
| Holds | `id`, `type`, `text`, `applies_to`, `relationships`, `status` | intent, source links, source-ask checklist, the diff | intent, requirement IDs, dependencies, `assignment-active`, evidence links, one label | per active ID: the tagged tests and their results |
| Can change | `status` and metadata; never `text` | no, Git history keeps it | only while unstarted; active ones are kept | regenerated every run |
| Source | V2:233-263 | V2:369-380 | V2:382-403 | V2:335-367 |

Three rules connect them:

- A managed issue's scope is **requirement IDs, never test IDs** (V2:385).
- One managed issue may cover gaps from several spec PRs and need several
  implementation PRs. One spec PR may produce several managed issues
  (V2:384-387). V1 had exactly one change set to one work item.
- A source issue or a managed issue is coordination context, never behavior
  authority. The current spec wins over old issue text (V2:379-380,
  V2:401-403).

A fifth record is easy to miss: the **coordinator status issue**. A human
creates it once. Fullsend's runner needs an issue URL for every run, and
this issue is that URL. It is never a work item and never closes
(V2:614-617, V2:1158-1163).

## 5. The whole pipeline in one picture

Every step in order, what each step writes, and the store it lands in.
**Solid arrows are the order of events. Dotted arrows mean "this step
writes this artifact."** Example numbers (`#40`, `#101`, `PR #210`) stand
for any source issue, managed issue and implementation PR.

```mermaid
flowchart TB
    S1["1 Human intake<br/>a prose ask"]
    S2["2 Drafting<br/>EARS, interfaces, checklist"]
    S3["3 Spec PR<br/>split gate + spec profile<br/>+ human review"]
    S4["4 Spec PR merge<br/>THE human approval gate"]
    S5["5 Main evidence workflow<br/>full suite at the exact SHA"]
    S6["6 Coordinator caller<br/>workflow_run: completed<br/>one concurrency group"]
    S7["7 pre-script<br/>SHAs agree? download report,<br/>stage a snapshot"]
    S8["8 Coordinator agent<br/>propose grouping, admission,<br/>closure as JSON"]
    S9["9 post-script<br/>validate, recheck main, apply"]
    S10["10 Fullsend coders<br/>in parallel, disjoint scopes"]
    S11["11 Implementation PR<br/>split gate + implementation profile<br/>+ Fullsend reviewer"]
    S12["12 Auto-merge<br/>no protected path changed"]

    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10 --> S11 --> S12
    S12 -->|"every merge re-measures"| S5

    subgraph ISS["GitHub Issues: coordination only, never behavior"]
        SRC["Source issue #40<br/>the prose ask"]
        MI["Managed issue #101<br/>Requirements: REQ-API-00003, ...<br/>Dependencies, evidence links,<br/>label: queued / ready-to-code /<br/>blocked / needs-replan / superseded"]
        ACT["assignment-active<br/>holds the requirement IDs"]
        CLS["Closure comment<br/>evaluated SHA + evidence<br/>and reviewer links"]
        STAT["Coordinator status issue<br/>human-created, never closes"]
    end

    subgraph SB["Git: spec PR branch, then the PR"]
        SPF["spec/requirements/REQ-*.yaml<br/>spec/interfaces/*.yaml<br/>Vision.md, Architecture.md"]
        PRB["PR body<br/>intent, source links,<br/>source-ask checklist"]
    end

    subgraph MAIN["Git: main"]
        SPEC["The approved spec<br/>all requirement files, active + retired"]
        CODE["src/ and tests/<br/>tests tagged @req:ID"]
    end

    subgraph IB["Git: implementation PR branch"]
        IMPL["Code + tagged tests<br/>non-closing references,<br/>closes_issue: false"]
    end

    subgraph ACTS["GitHub Actions: derived, never committed"]
        REP["Evidence report for SHA X<br/>per active ID: tests + results"]
        SNAP["Snapshot in the sandbox<br/>no GitHub credentials"]
    end

    S1 -.-> SRC
    S2 -.-> SPF
    S2 -.-> PRB
    S4 -->|"merge lands the spec files"| SPEC
    S5 -.->|"artifact"| REP
    S6 -.->|"runner needs its URL"| STAT
    S7 -.-> SNAP
    REP -->|"download by artifact ID"| S7
    S9 -.->|"create, split, group,<br/>queued-only rewrites"| MI
    S9 -.->|"before dispatch"| ACT
    S9 -.->|"only from main evidence"| CLS
    ACT -->|"App-token ready-to-code"| S10
    S10 -.-> IMPL
    S12 -->|"merge"| CODE

    S11 --> GAP["Spec gap found<br/>the text misses a behavior"]
    GAP -->|"a new spec PR"| S2
```

How to read it:

- Steps 5 to 9 run **after every merge to `main`**, spec or code, and also
  when tests fail (V2:606-608). In V1, the Materializer ran once, at the
  approval of one change set.
- The ordering gate is `assignment-active`. At most one active assignment
  holds a requirement ID. An issue that wants a held ID stays `queued`
  (V2:693-698). V1's gate was the `waiting` state plus a lease with a
  fencing token.
- The coordinator **pushes** work: the `ready-to-code` label starts a coder
  (V2:469-472). V1's Job Site **pulled** work from the `ready` queue, and
  "There is no external push scheduler" (`components.md:1503`).
- The road back is a new spec PR (`GAP → 2`). A bug in behavior that
  adequate requirements and tests already cover can take a code-only path
  instead (V2:486-490).

Two arrows that the proposal's own diagram does not draw:
`S6 → STAT` (every run needs the status issue, V2:614-617) and `S9 → ACT`
before `ACT → S10` (the label order that makes admission safe,
V2:695-698).

## 6. The same picture as a sequence

```mermaid
sequenceDiagram
    actor User
    participant DA as Drafting agent
    participant Repo as GitHub repo
    participant CI as Actions<br/>gate + evidence
    participant CO as Coordinator<br/>pre / agent / post
    participant ISS as GitHub Issues
    participant CD as Fullsend coder
    participant RV as Fullsend reviewer

    Note over User,DA: Interactive
    User->>ISS: Source issue: "I want X"
    User->>DA: Elicit EARS, interfaces, checklist
    DA->>Repo: Branch + spec PR (spec paths only)
    Repo->>CI: Split gate + specification profile
    User->>Repo: Review and merge (approval gate)

    Note over Repo,ISS: Automatic, after every merge to main
    Repo->>CI: Main evidence workflow, full suite
    CI->>CO: workflow_run: completed (also when red)
    CO->>CI: pre: verify SHAs, download report
    CO->>CO: agent plans from the snapshot only
    CO->>ISS: post: create / split issues, set labels

    Note over ISS,RV: Autonomous, in parallel
    CO->>ISS: assignment-active, then ready-to-code
    ISS->>CD: Fullsend dispatch (App token)
    CD->>Repo: Implementation PR (non-closing)
    Repo->>CI: Split gate + implementation profile
    Repo->>RV: Review against the EARS text
    RV->>Repo: Approve
    Repo->>Repo: Auto-merge
    Repo->>CI: Main evidence workflow again
    CI->>CO: workflow_run: completed
    CO->>ISS: Close #101 if every scoped ID passes

    opt A scoped requirement is replaced
        CO->>ISS: needs-replan, keep assignment-active
        CO->>ISS: Replan or mark superseded when work settles
    end
    opt A run fails or a PR closes unmerged
        User->>CO: workflow_dispatch on main (manual recovery)
    end
```

## 7. The coordinator's parts

V1 filed two halves under one name, the Job Site: intake (the
Materializer) and execution. V2 splits differently. The coordinator only
plans and labels. Execution is Fullsend's existing coder and reviewer.

| Part | Runs | Holds | Does |
| --- | --- | --- | --- |
| **Caller** | GitHub Actions, on `workflow_run` or `workflow_dispatch` | no token | Checks the trigger and the status issue. Calls the pinned Fullsend workflow. One concurrency group, `cancel-in-progress: false` (V2:598, V2:610-613) |
| **pre-script** | Actions runner, trusted | read token | Checks that caller SHA, checkout and latest `main` agree. Downloads the report by artifact ID. Stages a snapshot without credentials (V2:600, V2:1200-1210) |
| **Agent** | Fullsend sandbox, pi on `google-vertex/gemini-3.8-flash` | Vertex files only | Reads only the snapshot. Proposes grouping, admission and closure as structured data (V2:601, V2:1173-1180) |
| **post-script** | Actions runner, trusted | write token, reminted | Validates the JSON. Rechecks `main`. Applies only allowed issue changes (V2:602, V2:624-629) |

The design says it in one line: "Serialization covers coordination, not the
parallel coder runs" (V2:203).

What V1 did here, and what V2 does instead:

| Concern | V1 | V2 |
| --- | --- | --- |
| When planning runs | Once, at change-set approval | After every main evidence run |
| What it reads | One change-set manifest at a merge commit | The whole spec, the report, all managed issues, live runs, open PRs |
| Who starts the build | The Job Site claims a `ready` item | The post-script sets `ready-to-code` |
| Retry after a failed write | A reconciler retries the same idempotent operation | A human runs `workflow_dispatch`; no retry loop, no TTL (V2:716-721) |
| Status | Specified in `components.md` | Proposed; nothing is built, and the smoke tests are open question 4 (V2:645-651, V2:1060-1068) |

## 8. The first build: no code exists yet

V1 had one sentence for this case. V2 has none, but its rules give this
path:

1. A human creates the repository from the template. It has an empty
   `Vision.md` and `Architecture.md`, the validator, the CI, the caller and
   the coordinator harness. The human creates the status issue and installs
   the caller through a human PR, because minted tokens cannot write
   workflows (V2:975-1005, V2:608-609).
2. A human files the idea as a source issue.
3. Drafting produces the Vision, the Architecture, the interfaces and, say,
   52 requirements, with the checklist in the PR body.
4. The human merges the spec PR. The main evidence run finds no tests, so
   all 52 IDs are untested gaps (V2:356).
5. The coordinator groups the 52 IDs into, say, 6 managed issues with
   dependencies. It admits the ones that have no open dependency and do
   not overlap, for example 3, and labels them `ready-to-code`.
6. Three Fullsend coders open three PRs, each with code and tagged tests.
   The reviewer checks them, the full suite runs, and they merge.
7. Each merge starts a new evidence run. The coordinator closes the issues
   whose scoped IDs all pass, and admits the next ones.

Step 5 is V2's answer to V1's scaling problem
([`../lukas-feedback.md`](../lukas-feedback.md) item 3): the first spec is
no longer one work item. My reading, not the proposal's: the first build is
where disjoint requirement IDs share the most code, because every issue
needs the same skeleton. V2 leaves "how much coupling should be serialized
through dependencies" open (V2:1056-1059).

## 9. Evolution: a prototype exists

V1 classified every wish against the EARS: undefined, changes, contradicts.
V2 does not name a classification, but each V1 case has a V2 path:

| V1 change type | V2 path | What happens to old tests |
| --- | --- | --- |
| **Undefined** | Spec PR adds new IDs → main evidence: untested gap → coordinator → coder | none |
| **Changes** | Spec PR adds a new ID with `supersedes`, and retires the old ID in the same PR (V2:279-333) | They keep the old tag, still run, and count for no active ID. The coder retags or replaces them (V2:317-333) |
| **Contradicts** | No spec PR. If a tagged test fails on `main`, the report shows a failure and the coordinator plans it like any gap (V2:631). A bug that no test catches takes "the code-only maintenance path" (V2:486-490) | The coder adds a test that catches the bug |

Three things to notice:

- **Changes are expensive by design.** One changed word means a new ID, a
  `supersedes` link, a retired record and a coverage gap until new tests
  pass. In V1, `revise` kept the ID.
- **Running work is not cut off.** If a scoped requirement is replaced
  while a coder works on it, the coordinator stops new dispatch, sets
  `needs-replan` and keeps `assignment-active` until the live run or PR
  settles. Then it replans or marks the issue `superseded` (V2:708-712).
- **A bug with no failing test has no clear starter.** My reading:
  automatic triage is off (V2:638-641), manual `/fs-code` "cannot bypass
  admission" (V2:700-701), and the coordinator plans from evidence gaps. V2
  does not say who turns such a bug report into a managed issue.

Many changes can be in flight at once. Coders run in parallel on disjoint
scopes; only the coordinator runs one at a time (V2:1013-1016).

## 10. When the autonomous phase hits a wall

| Wall | What happens | Where the reason lands |
| --- | --- | --- |
| Two issues want the same requirement ID | The second stays `queued` until the first settles (V2:693-698) | Managed issue label |
| A scoped requirement is replaced mid-work | `needs-replan`; the assignment is kept until live work settles; then replan or `superseded` (V2:708-712) | Managed issue label |
| A coder run fails, or a PR closes unmerged | `assignment-active` stays; a human runs `workflow_dispatch` on `main` (V2:716-721) | The run and the issue |
| Evidence is missing or incomplete | Treated as unknown: no closure, no evidence-driven admission (V2:631-633) | The coordinator run; V2 names no place for the report |
| `main` moved while the post-script ran | Defer, and recheck before each closure (V2:627-628, V2:733-737) | Next coordinator run |
| `main` already fails tests in two scopes | Each PR fails the full suite on the other failure; V2 says only "Already-failing default repair is allowed" (V2:849) | Nowhere yet |
| The coder finds behavior the spec does not define | The coder must not edit requirement text (V2:799). A gap goes through a spec PR (V2:486-490). How the coder raises it is not stated | Not stated |
| Requirement infeasible as written | **No path**, the same gap as V1 ([`../lukas-feedback.md`](../lukas-feedback.md) item 4) | Nowhere |
| Loop never converges | No retry loop by design; the assignment stays until a human recovers it (V2:720-721) | The open issue |

## 11. Where every artifact lives

| Artifact | Store | Where exactly |
| --- | --- | --- |
| Vision, Architecture | Git, `main` | `Vision.md`, `Architecture.md` at the root |
| Interfaces | Git, `main` | `spec/interfaces/<name>.yaml` |
| Requirements, active and retired | Git, `main` | `spec/requirements/REQ-<SCOPE>-<NNNNN>.yaml`, one file each |
| Draft spec change | Git branch + PR | the spec PR; its body holds the intent, source links and checklist |
| Source issue | GitHub Issues | an ordinary issue; the coordinator closes it when every ask is verified |
| Managed issue | GitHub Issues | body fields plus labels |
| Coordinator status issue | GitHub Issues | one stable issue, created by a human |
| Evidence report | GitHub Actions | an artifact per SHA; never committed |
| Code and tests in progress | Git | the coder's PR branch |
| Code and tests done | Git, `main` | `src/`, `tests/`, tests tagged `@req:<ID>` |
| Review verdicts | GitHub PR reviews | from the Fullsend reviewer |
| Closure rationale | GitHub issue comment | evaluated SHA, evidence and reviewer links (V2:735-737) |
| Process | Git, `main` | `ci/`, `.github/`, `AGENTS.md`, `.agents/`, `.fullsend/` and others; always a human (V2:1097) |

Gone compared with V1: `.protobot/project.yaml`, `.protobot/change-sets/`,
`.protobot/attestations/`, the demo manifest, the Finding Ledger, request
and work-item records, and `wi/` branches.

## 12. The terms, one line each

- **Specification**: the specification-side files on `main` at the latest
  SHA: `Vision.md`, `Architecture.md`, `spec/**`.
- **Requirement record**: one EARS obligation in one YAML file; `text` is
  immutable.
- **Interface record**: a named boundary with a kind and a description.
- **Supersedes**: the link from a new requirement to the old one it
  replaces.
- **Retired**: a requirement that is no longer in force but stays in the
  repository and in history.
- **Spec PR**: a PR with Specification-class paths and no
  Implementation-class paths; a human merges it.
- **Source issue**: the prose ask; a hint, never a scope.
- **Source-ask checklist**: the map from each ask to a requirement or an
  exclusion, in the spec PR body.
- **Exclusion**: an ask a human explicitly leaves out, by a comment that
  preflight checks.
- **`@req:<ID>` tag**: the mark on a test that demonstrates a requirement.
- **Evidence report**: per active ID, the tagged tests and their results at
  one SHA; a CI artifact.
- **Positive coverage**: at least one tagged test ran and passed.
- **Complete passing results**: every tagged test ran and passed, with no
  skip.
- **Untested gap**: an active requirement with no tagged test.
- **Managed issue**: the coordination record for one assignment, scoped by
  requirement IDs.
- **`assignment-active`**: the label that holds an issue's requirement IDs
  while work is live.
- **Coordination labels**: `queued`, `ready-to-code`, `blocked`,
  `needs-replan`, `superseded`.
- **Coordinator**: caller plus pre-script, agent and post-script; plans and
  labels, never codes.
- **Coordinator status issue**: the one human-made issue every coordinator
  run reports to.
- **Admission**: the check that dependencies are done and scopes do not
  overlap, before `ready-to-code`.
- **Split gate**: the one required CI job; it fails a PR that mixes spec
  and implementation paths.
- **Path classes**: Specification, Process (protected), Implementation.
- **Check profiles**: the specification profile and the implementation
  profile that the split gate selects.
- **Coder**: Fullsend's code agent; writes code and tests in one PR.
- **Reviewer**: Fullsend's review agent; judges code and tests against the
  EARS text.
- **Template**: the repository a new project starts from.
- **Regeneration experiment**: delete `src/` and `tests/`, rebuild from the
  spec alone, and see if every ID passes; manual (V2:921-956).

V1 terms with no V2 counterpart: Sketch, Schematic, request, change set,
impact assessment, build work item, Materializer, Job Site, Worker A and
Worker B, projection, Triage, Finding Ledger, conformance evidence, demo
artifacts.
