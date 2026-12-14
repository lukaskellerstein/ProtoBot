# ProtoBot V2 scenarios: how the pipeline runs in practice

The same two walkthroughs as the V1
[`../../scenarios/`](../../scenarios/README.md), redone for the V2
proposal (`docs/architecture/ProtoBotV2.md` at `6f4d713`, not adopted).
Read each V1 scenario first, then its V2 twin.

1. [Scenario 1: New project from an idea](01-new-project.md). Nothing
   exists yet. One pass from a prose ask to code on `main`. V1 twin:
   [`../../scenarios/01-new-project.md`](../../scenarios/01-new-project.md).
2. [Scenario 2: A new request on an existing prototype](02-add-feature.md).
   The prototype exists and you want something new. What happens when the
   ask is **undefined**, **changes** a requirement, or **contradicts** one.
   V1 twin:
   [`../../scenarios/02-add-feature.md`](../../scenarios/02-add-feature.md).

Everything here is a simplified view of
[`../explanation.md`](../explanation.md), which cites the proposal line by
line. The proposal stays the source of truth.

## The four records (terminology)

What you would casually call a "feature request" is a **source issue** in
V2. It is one of four records. V1 had three, and none of them maps one to
one.

| Record | What it is | Where it lives | Nearest V1 record |
| --- | --- | --- | --- |
| **Source issue** | "I want it to do X": a prose ask, a hint for priority | GitHub Issues | Request |
| **Spec PR** | The reviewed spec diff, with the source-ask checklist in its body | Git branch + PR, then `main` | Change set |
| **Managed issue** | One assignment: a set of requirement IDs, dependencies, a label | GitHub Issues | Build work item |
| **Evidence report** | Per active requirement ID, the tagged tests and their results at one SHA | GitHub Actions artifact | Conformance evidence |

## Where every artifact lives

The rule of thumb: **the spec lives in Git, the measurement lives in CI,
coordination lives in Issues.**

```mermaid
flowchart LR
    subgraph Git["Git repo: the spec and the code"]
        V["Vision.md + Architecture.md"]
        R["spec/requirements/<br/>one EARS record per file"]
        I["spec/interfaces/<br/>named boundaries"]
        B["PR branches<br/>spec PRs and implementation PRs"]
        C["src/ + tests/<br/>tests tagged @req:ID"]
    end
    subgraph CI["GitHub Actions: the measurement"]
        E["Evidence report<br/>one per SHA, never committed"]
    end
    subgraph ISS["GitHub Issues: coordination"]
        SI["Source issues<br/>the asks"]
        MI["Managed issues<br/>queued / ready-to-code / blocked /<br/>needs-replan / superseded"]
        ST["Coordinator status issue"]
    end
```

| Artifact | Where exactly |
| --- | --- |
| Vision, Architecture | Git `main`: `Vision.md`, `Architecture.md` at the root |
| EARS requirements | Git `main`: `spec/requirements/REQ-<SCOPE>-<NNNNN>.yaml`, active and retired |
| Interfaces | Git `main`: `spec/interfaces/<name>.yaml` |
| Draft spec changes | Git: a branch with an open spec PR |
| Source-ask checklist | The spec PR body |
| Source issues | GitHub Issues |
| Managed issues and their labels | GitHub Issues |
| In-progress code and tests | Git: the coder's PR branch |
| Evidence report | GitHub Actions artifact for one SHA |
| Completed prototype (code + tests + spec) | Git `main` |

There is no `.protobot/` folder, no change-set manifest, no attestation
folder, no `wi/` branch and no WMS.
