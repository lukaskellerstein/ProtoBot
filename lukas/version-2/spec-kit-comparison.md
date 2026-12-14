# Spec Kit and ProtoBot V2

> **Status: comparison, 2026-11-02.** Spec Kit is
> [`github/spec-kit`](https://github.com/github/spec-kit) at release
> `1.2.5` (28 Oct 2026). ProtoBot V2 is `docs/architecture/ProtoBotV2.md`
> at `6f4d713` (PR #331, not adopted); `V2:<line>` points into it. Spec Kit
> facts come from the files listed in [Sources](#sources), read on
> 2026-11-02. Spec Kit ships a release every few days, so check them again
> before you decide anything.

**Contents:**

- [1. Short answers](#1-short-answers)
- [2. Spec Kit in one picture](#2-spec-kit-in-one-picture)
- [3. Side by side](#3-side-by-side)
- [4. Can Spec Kit manage the issues for us?](#4-can-spec-kit-manage-the-issues-for-us)
- [5. Integration proposal](#5-integration-proposal)
- [6. What I did not check](#6-what-i-did-not-check)
- [Sources](#sources)

---

## 1. Short answers

**Why not just use Spec Kit?** Spec Kit and V2 solve different halves of
the problem. Spec Kit is a **per-feature workflow inside one agent
session**: specify, clarify, plan, tasks, implement, converge. V2 is a
**living, project-wide spec plus a loop that runs after every merge**. Spec
Kit has no project-wide requirement set, no IDs that live longer than one
feature, no link from a test to a requirement, no test evidence and no
coordination of parallel coders. So Spec Kit can replace V2's drafting
front end. It cannot replace V2's back end.

**Why EARS records, if Spec Kit already writes requirements?** A Spec Kit
requirement is one line in a Markdown file: `FR-001: System MUST …`.
Each feature has its own `spec.md`, so my reading is that every feature
starts again at `FR-001`. Nothing checks the line by machine, and nothing
stops an edit. V2 needs each obligation to be a **record**: one file, one
global ID that a test can point to for years, text that never changes, a
status (V2:233-263). EARS is only the sentence pattern. The record is the
important part. You could keep Spec Kit's Given/When/Then style and you
would still need the record.

**Is GitHub vs GitLab the difference?** No. Spec Kit runs in any Git
repository and with many agents. Only its issue export is GitHub-only: it
uses the GitHub MCP server and stops unless `origin` is a GitHub URL. The
community catalog has Jira, Linear and Azure DevOps extensions. I found no
GitLab issue extension. V2 is GitHub-only on purpose: "GitHub is the first
and only backend" (V2:93). Tracker support is not a reason to pick either.

**Can Spec Kit manage the issues for us?** No. Its `taskstoissues` command
creates one issue per task, titled `T001: <description>`, once. It sets no
labels, no dependencies and no sub-issues. It never reads issue state back,
never starts a coder and never closes anything. It does the first small
step of what V2's coordinator does.
[Section 4](#4-can-spec-kit-manage-the-issues-for-us) has the full table.

**Is V2 "just a manager of GitHub issues that sends Fullsend to code"?**
Mostly yes. Add two parts, because they are what make "everything is
described by requirements" checkable:

- the **validator**: requirement text cannot change, IDs cannot be reused,
  every test tag points to a real ID (V2:512-526);
- the **evidence report**: after every merge, for each requirement ID,
  which tagged tests ran and passed (V2:335-367).

The coordinator reads both and turns the gap into managed issues
(V2:666-689). Fullsend does the coding and the review (V2:782-826).

---

## 2. Spec Kit in one picture

Spec Kit 1.x, core commands plus the bundled extensions. You run the
commands in the agent's chat, not in the terminal.

```mermaid
flowchart TB
    C["/speckit-constitution<br/>project principles<br/>.specify/memory/constitution.md"]
    S["/speckit-specify<br/>specs/NNN-feature/spec.md<br/>user stories, Given/When/Then,<br/>FR-### MUST, SC-###"]
    CL["/speckit-clarify<br/>resolves NEEDS CLARIFICATION"]
    P["/speckit-plan<br/>plan.md + design files"]
    T["/speckit-tasks<br/>tasks.md: T001 [P] [US1] ..."]
    A["/speckit-analyze<br/>read-only: spec vs plan vs tasks,<br/>coverage table"]
    I["/speckit-implement<br/>the agent writes code"]
    CV{"/speckit-converge<br/>code vs spec, plan, tasks"}
    PR["Review / open a PR"]
    GH["github extension<br/>/speckit.github.taskstoissues<br/>one issue per task, once"]

    C --> S --> CL --> P --> T --> A --> I --> CV
    CV -- "tasks_appended" --> I
    CV -- "converged" --> PR
    T -.->|"optional"| GH

    subgraph EXT["Bundled extensions"]
        BUG["bug: assess → fix → test<br/>verdict verified / partial / failed<br/>.specify/bugs/slug/"]
        ASS["assess: intake → research →<br/>define → shape → decide<br/>go / needs-clarification / kill"]
    end
```

What to notice:

- **One feature, one folder, one session.** `specs/003-chat-system/` holds
  its own spec, plan and tasks. The philosophy page describes no single
  project-wide spec.
- **Requirements map to tasks, not to tests.** `/speckit-analyze` builds a
  table "requirement key → task IDs". Tests are optional in the tasks
  template: "only if the feature specification explicitly requests them".
- **`/speckit-converge` does not run tests.** It reads the files named in
  the plan and tasks, searches the code by keyword, and classifies each gap
  as `missing`, `partial`, `contradicts` or `unrequested`. Its only write is
  a new `## Phase N: Convergence` section in `tasks.md`.
- **Extension points everywhere.** Presets change templates and
  terminology. Extensions add commands and `before_*` / `after_*` hooks.
  Workflows chain steps. This is where a ProtoBot integration plugs in.

---

## 3. Side by side

| Concern | Spec Kit 1.2.5 | ProtoBot V2 |
| --- | --- | --- |
| Unit of spec | One feature folder, `specs/NNN-feature/` | The whole project: `Vision.md`, `Architecture.md`, `spec/**` (V2:205-226) |
| Requirement format | Markdown: user stories with P1, P2…; Given/When/Then; `FR-###: System MUST …`; `SC-###` success criteria | One YAML record per requirement; EARS text with exactly one `shall` (V2:233-263) |
| ID scope | Per feature file (my reading) | Global, never reused (V2:125-142) |
| Changing a requirement | Edit the spec, regenerate the plan | New ID + `supersedes` + retire the old one (V2:279-333) |
| Checks on the spec | `/speckit-analyze`: an LLM report; duplication, ambiguity, coverage gaps | A deterministic validator, locally and in CI (V2:502-549) |
| Clarification | `[NEEDS CLARIFICATION: …]` markers + `/speckit-clarify` | The drafting agent elicits; no marker format (V2:494-500) |
| Plan before code | `plan.md`, `tasks.md` committed per feature | A transient plan in the coder, never committed (V2:176-178) |
| Requirement → test link | None; requirement → task only | `@req:<ID>` tag on each test (V2:337-341) |
| "Is it done?" | `/speckit-converge`: LLM reads code, runs no tests | Evidence report from the full suite + an independent reviewer (V2:344-367) |
| Issues | One-shot export of tasks | Managed issues kept in step with spec and evidence (V2:382-403) |
| Parallel coders | `[P]` marks tasks one agent may run in parallel | Admission gives disjoint requirement scopes to parallel Fullsend coders (V2:691-721) |
| Bugs | `bug` extension: assess, fix, test, with a verdict | A failing test becomes a gap; a bug with no failing test has no stated starter |
| Where it runs | Inside one agent chat; workflows can automate steps | GitHub Actions after every merge, plus Fullsend |
| Agents | Many integrations; examples use Copilot | Fullsend's runtime; drafting agent unspecified |
| Maturity | Released, widely used | A proposal; nothing built |

**Where Spec Kit is stronger:**

- A polished elicitation flow with a written clarification step.
- A constitution: project principles the analysis treats as CRITICAL when
  broken.
- A written bug process with a verdict.
- An ecosystem: presets, extensions, hooks, workflows, catalogs.
- Adoption. Many people already know the commands.

**Where V2 is stronger:**

- One living spec for the whole project, not one per feature.
- IDs and text that a machine can hold stable for years.
- A real link from each test to each requirement, and evidence per SHA.
- "Done" is measured by tests that ran, not by an LLM reading code.
- Coordination of many coders without overlap.

---

## 4. Can Spec Kit manage the issues for us?

This compares the `github` extension (`/speckit.github.taskstoissues`)
with the V2 coordinator, job by job.

| Job | Spec Kit `taskstoissues` | V2 coordinator |
| --- | --- | --- |
| Create issues | Yes: one per task, title `T001: …`, skips tasks that already have one | Yes: managed issues scoped by requirement IDs (V2:666-689) |
| Group or split work | No: one task, one issue | Yes: groups and splits requirement IDs (V2:668-670) |
| Dependencies | No links created, although the description says "dependency-ordered" | Recorded on the issue (V2:393) |
| Labels / state | None | `queued`, `ready-to-code`, `blocked`, `needs-replan`, `superseded` (V2:396) |
| Avoid two coders on one requirement | No | `assignment-active` holds the IDs (V2:693-698) |
| Start a coder | No | `ready-to-code` with an App token (V2:637) |
| React to a spec change | No | `needs-replan`, then replan or supersede (V2:708-712) |
| Close an issue | No | Only from main evidence and review (V2:723-773) |
| Runs | Once, when a human types the command | After every main evidence run (V2:606-613) |
| Tool | GitHub MCP server, GitHub remote only | Fullsend runner, GitHub only |

The simplest design without a coordinator would be: Spec Kit per feature →
`taskstoissues` → a human or a rule adds `ready-to-code` to each issue →
Fullsend codes it. That works for one feature at a time. It loses four
things:

1. **Whole-spec convergence.** Nothing checks the requirements of older
   features after a new merge.
2. **Overlap control.** Two issues can send two coders at the same code.
3. **Evidence-based closure.** An issue closes when its PR merges, not
   when the requirement's tests pass on `main`.
4. **Traceability.** Tasks are not requirements, so nothing links a test
   back to an obligation.

So my answer is: Spec Kit cannot replace the coordinator. If V2's
coordinator looks too heavy, the honest smaller option is to drop
whole-spec convergence and accept the four losses above. That is a scope
decision, not a tool choice.

---

## 5. Integration proposal

Use Spec Kit as V2's **drafting front end**, keep V2's **back end**, and
borrow four Spec Kit patterns.

```mermaid
flowchart LR
    subgraph SK["Spec Kit, with a ProtoBot preset + extension"]
        SP["/speckit-specify<br/>protobot preset:<br/>writes EARS records"]
        CQ["/speckit-clarify<br/>NEEDS CLARIFICATION"]
        HK["after_specify hook<br/>runs the V2 validator"]
        CK["/speckit.protobot.checklist<br/>source-ask checklist<br/>into the PR body"]
    end
    subgraph V2["ProtoBot V2, unchanged"]
        SPR{"Spec PR<br/>split gate + validator<br/>human merge"}
        EV["Main evidence<br/>@req tags"]
        CO["Coordinator"]
        FC["Fullsend coder<br/>may use Spec Kit plan + tasks<br/>as its transient plan"]
    end
    SP --> CQ --> HK --> CK --> SPR --> EV --> CO --> FC
    FC -->|"merge"| EV
```

### Step 1: a `protobot` preset (small)

Spec Kit presets "adapt templates, commands, terminology, or methodology".
A `protobot` preset changes what `/speckit-specify` writes:

| Spec Kit default | With the `protobot` preset |
| --- | --- |
| `specs/NNN-feature/spec.md` | New files in `spec/requirements/REQ-<SCOPE>-<NNNNN>.yaml` |
| `FR-001: System MUST …` | One EARS record per requirement, exactly one `shall` |
| User stories with Given/When/Then | Kept as context in the spec PR body, not normative (V2:111-116) |
| `[NEEDS CLARIFICATION]` | Kept: no record may merge with one open |
| Feature branch `NNN-feature` | A spec PR branch with spec paths only (V2:551-565) |

The user keeps the Spec Kit experience. V2 keeps its records.

### Step 2: a `protobot` extension (small)

- An `after_specify` hook runs the V2 validator on the new records.
- A command writes the source-ask checklist (V2:369-380) into the PR body.
- The template pins the Spec Kit version, as V2 pins every tool
  (V2:984).

The validator must also run in CI, as V2 already plans. Hooks are not
reliable in every agent: in one reported case under VS Code Copilot, the
model did not run the hook command
([spec-kit#2330](https://github.com/github/spec-kit/issues/2330)).

### Step 3: borrow four patterns into V2

| Spec Kit pattern | V2 gap it fills |
| --- | --- |
| `converge` gap classes: `missing`, `partial`, `contradicts`, `unrequested` | A fixed vocabulary for the coordinator agent's JSON output (V2:601) |
| `bug` extension: assess → fix → test, verdict `verified` / `partial` / `failed` | The bug with no failing test, which V2 leaves without a starter (V2:486-490) |
| User-story priority, "P1 alone is a viable MVP" | A grouping hint for the coordinator on a first build of many requirements |
| `/speckit-analyze` categories: duplication, ambiguity, underspecification, conflicts | A checklist for the semantic review V2 leaves to humans (V2:574-584) |

### What not to integrate

- **Spec Kit's `plan.md` and `tasks.md` as committed files.** V2 has no
  per-change artifact (V2:171-178). A coder may still use them as a
  transient plan in its own sandbox.
- **`/speckit-converge` as the "done" check.** It runs no tests. V2's
  evidence report is stronger.
- **`taskstoissues` instead of the coordinator.** See
  [section 4](#4-can-spec-kit-manage-the-issues-for-us).

---

## 6. What I did not check

- The `extension.yml` of the `github` extension, and the `git` extension.
  The fetch of the `git` folder returned no content.
- `plan-template.md`, so I do not list the plan's design files by name.
- The community extensions in detail: Jira, Linear, GitHub Issues sync,
  OpenSpec, Azure DevOps. I only saw catalog and release-note entries.
- Whether a living, project-wide spec exists as a Spec Kit extension. I
  found none, but I did not search the whole catalog.

---

## Sources

- [github/spec-kit README](https://github.com/github/spec-kit)
- [Releases](https://github.com/github/spec-kit/releases), and
  [v1.0.13](https://github.com/github/spec-kit/releases/tag/v1.0.13)
- [`templates/spec-template.md`](https://github.com/github/spec-kit/blob/main/templates/spec-template.md)
- [`templates/tasks-template.md`](https://github.com/github/spec-kit/blob/main/templates/tasks-template.md)
- [`templates/commands/converge.md`](https://github.com/github/spec-kit/blob/main/templates/commands/converge.md)
- [`templates/commands/analyze.md`](https://github.com/github/spec-kit/blob/main/templates/commands/analyze.md)
- [`templates/commands/taskstoissues.md`](https://github.com/github/spec-kit/blob/main/templates/commands/taskstoissues.md)
- [`extensions/github`](https://github.com/github/spec-kit/tree/main/extensions/github)
- [`spec-driven.md`](https://github.com/github/spec-kit/blob/main/spec-driven.md)
- [Community Jira extension](https://speckit-community.github.io/extensions/jira)
- [spec-kit#2330, hooks under VS Code Copilot](https://github.com/github/spec-kit/issues/2330)
