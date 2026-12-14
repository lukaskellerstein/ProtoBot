# Scenario 1 (V2): New project from an idea

**Situation:** You have an idea, written as Markdown. Nothing else exists
yet: no repository, no spec, no code. V1 twin:
[`../../scenarios/01-new-project.md`](../../scenarios/01-new-project.md).

```mermaid
flowchart LR
    T["Template repository"]
    I["Source issue<br/>the idea as prose"]
    subgraph HUMAN["Interactive, with you"]
        D["1. Drafting"]
        S["2. Spec PR<br/>merge = approval"]
    end
    subgraph AUTO["Automatic, after every merge"]
        E["3. Main evidence<br/>+ coordinator"]
        K["4. Coders in parallel"]
        R["5. Review + auto-merge"]
    end
    O["Code on main<br/>every ID passing"]

    T --> I --> D --> S --> E
    E -- "managed issues,<br/>ready-to-code" --> K --> R
    R -- "merge" --> E
    E -- "6. all scoped IDs pass:<br/>close issues" --> O
```

V1 had four phases and one change set for the whole first build. V2 has no
phases and no frozen unit. The spec merges once, and then the loop `3 → 4 →
5 → 3` runs until every requirement has passing evidence.

---

## Step 0: The repository

| | |
| --- | --- |
| **Triggered by** | You create a repository from the V2 template |
| **Input** | The template: `AGENTS.md`, agents and skills, the validator, the CI, the coordinator caller and harness, the test runner and tag extraction, an empty `Vision.md` and `Architecture.md` |
| **Output** | A new repository. You also create the coordinator status issue, and you install the caller on `main` through a human PR, because minted tokens cannot write workflows |
| **Where it lives** | **GitHub** |

## Step 1: Drafting

| | |
| --- | --- |
| **Triggered by** | You file the idea as a source issue and start the drafting agent |
| **Input** | The source issue: a hint for priority, not a scope |
| **Output** | `Vision.md`, `Architecture.md`, interface records, and EARS requirement files, say 52 of them. Plus the source-ask checklist: each ask in the issue maps to a requirement, or to an exclusion that you approve in a comment |
| **Where it lives** | **Git**, on a spec PR branch. The checklist is in the PR body |

## Step 2: Spec PR

| | |
| --- | --- |
| **Triggered by** | The drafting agent opens the PR |
| **Input** | Specification-class paths only. Process paths may come along. No `src/` or `tests/` |
| **Output** | The split gate passes. The specification profile checks schema, IDs, immutable text, relationships and tag references. You review and merge |
| **Where it lives** | **Git** `main`. Merge is approval; nothing else records it |

**The handoff to autonomy:** merging the spec PR is the human review
boundary, as in V1. But nothing is frozen. No work item is created at this
moment. The next evidence run decides what work exists.

## Step 3: Main evidence and the coordinator

| | |
| --- | --- |
| **Triggered by** | The merge to `main`. The main evidence workflow runs the full suite, and its completion triggers the coordinator |
| **Input** | The spec at that SHA and the evidence report. No tests exist yet, so all 52 IDs are untested gaps |
| **Output** | Managed issues, say 6, each with a set of requirement IDs and dependencies. The ones with no open dependency and no overlap, say 3, get `assignment-active` and then `ready-to-code` |
| **Where it lives** | **GitHub Issues**. The report is an **Actions artifact** |

## Step 4: Coding

| | |
| --- | --- |
| **Triggered by** | The `ready-to-code` label, set with an App token. The coders do not pick work themselves |
| **Input** | The current spec, the evidence report and the coder's own managed issue |
| **Output** | One implementation PR per coder: code plus tests tagged `@req:<ID>`. The PRs never say `Closes #N` |
| **Where it lives** | **Git**, on each coder's PR branch |

## Step 5: Review and merge

| | |
| --- | --- |
| **Triggered by** | The PR opens |
| **Input** | The candidate on the latest base |
| **Output** | The split gate passes, the implementation profile runs the full suite and makes a candidate evidence report, and the Fullsend reviewer judges code and tests against the EARS text. With no protected path, the PR merges on its own |
| **Where it lives** | **Git** `main`. The merge starts Step 3 again |

## Step 6: Closure

| | |
| --- | --- |
| **Triggered by** | A coordinator run after a merge |
| **Input** | The evidence report for the latest `main` SHA, checked again just before each closure |
| **Output** | A managed issue closes when every still-active ID in its scope has adequate tests that run and pass. The source issue closes when the reviewer has verified every ask in the checklist |
| **Where it lives** | **GitHub Issues**, with the evaluated SHA and links in the closure rationale |

---

## What exists when it's done

```text
git main:
  Vision.md                     purpose, users, outcomes
  Architecture.md               components, interfaces
  spec/requirements/            REQ-APP-00001.yaml … 52 files
  spec/interfaces/              one file per named interface
  src/…  tests/…                generated code, tests tagged @req:<ID>
  ci/  .github/  .fullsend/     process, human-protected
  AGENTS.md  .agents/

GitHub Issues:
  #1   coordinator status issue (open, forever)
  #2   source issue: the idea (closed by the coordinator)
  #3…  6 managed issues (closed, each with its evaluated SHA)

GitHub Actions:
  the evidence report for the last main SHA (an artifact, not committed)
```

Compared with V1: no `.protobot/project.yaml`, no `change-sets/CS-001`, no
`attestations/` with an inspection report or demo manifest, and no `WI-001`
in a WMS.

Next: [Scenario 2: a new request on this prototype](02-add-feature.md).
