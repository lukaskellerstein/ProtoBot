# ProtoBot Version 2 — the architecture

> **Status: explanation of a proposal, 2026-11-02.** John's clean-slate V2
> proposal is `docs/architecture/ProtoBotV2.md` at `6f4d713` (PR #331). It
> is **not adopted**; V1 (`docs/` on `main`, ADR-0001 to ADR-0003) stays the
> current contract. This document draws V2 the same way
> [`../version-1/architecture.md`](../version-1/architecture.md) draws V1.
> It explains what the proposal says and does not change it. Citations are
> `V2:<line>` into `ProtoBotV2.md` at `6f4d713`, and `file:line` into
> `docs/architecture/` for V1.

**Contents:**

- [The thesis that stays](#the-thesis-that-stays)
- [Version 2 shape](#version-2-shape)
- [The components in Version 2](#the-components-in-version-2)
- [The credential boundary](#the-credential-boundary)
- [What Version 2 drops](#what-version-2-drops)
- [Companion documents](#companion-documents)

---

## The thesis that stays

V2 keeps V1's thesis word for word: prose becomes EARS requirements, and
the EARS requirements are the authoritative artifact that code is derived
from (V2:5-7). What V2 deletes is "the platform built around it" (V2:7-8):
the WMS with its lifecycle, the Job Site, the SCM, change sets, impact
analysis and projections (V2:44-52, V2:958-969).

Three ideas replace that platform:

1. **The EARS text is the whole obligation.** Tests are derived evidence,
   not a second source of truth (V2:104-123).
2. **There is no delivery unit.** The current approved spec on `main` is
   the target, and the code converges on it in whatever increments a
   coder can manage (V2:144-182). V1 froze one change set into one build
   work item; V2 freezes nothing.
3. **Three authorities, never mixed.** Git holds the specification, an
   evidence report from CI holds the measurement, GitHub Issues hold
   coordination. Issues never add or override a requirement (V2:190-203).

| | Version 1 | Version 2 |
| --- | --- | --- |
| Unit of work | One approved change set → one build work item with a frozen contract | No unit. The gap between the whole spec and `main` is measured after every merge |
| Where state lives | Git for content, the WMS for lifecycle, plus a claim coordinator and stores | Git for content, GitHub Issues labels for coordination, an Actions artifact for evidence |
| Who builds | Worker A (tests) and Worker B (code), blind to each other | One Fullsend coder writes code and tests |
| Who checks | Triage, three Inspectors, mutation audit, Finding Ledger | One Fullsend reviewer, plus the full suite |
| Human gate | The change-set PR merge | The specification PR merge (the same place) |

---

## Version 2 shape

V2 has no service of its own. Everything is Git, GitHub Issues, GitHub
Actions, branch protection and Fullsend (V2:38-42). The only parts that
run on your machine are the drafting agent and the validator.

### Process inventory

| Piece | Version 2 form | Runs where | V1 counterpart |
| --- | --- | --- | --- |
| Drafting Table | An agent that elicits EARS, writes the spec files and opens the spec PR (V2:494-500) | Your machine | Drafting Table + SCM |
| Validator | `ears-manager` reworked into a small, deterministic, network-free checker (V2:502-549) | Your machine and CI | `ears-manager` |
| Split gate + check profiles | One always-running aggregate CI job that classifies paths and picks a profile (V2:551-565, V2:871-904) | GitHub Actions, every PR | none (V1 classified paths for Worker projections) |
| Evidence script | For each active requirement ID: the tagged tests and their results at one SHA (V2:335-367, V2:828-854) | GitHub Actions, every PR and `main` | Test catalog + conformance evidence |
| Coordinator | A repository-owned Actions caller plus a local Fullsend harness: pre-script, agent, post-script (V2:586-664) | GitHub Actions, inside Fullsend's reusable dispatch | Materializer/Dispatcher + WMS Adapter + Validation Rules |
| Managed issues | GitHub issues with requirement-ID scopes and labels (V2:382-403) | GitHub | Build work items |
| Coder | Fullsend's code agent (V2:782-807) | Fullsend sandbox in Actions | Workers A + B + Triage |
| Reviewer | Fullsend's review agent (V2:809-826) | Fullsend sandbox in Actions | Inspectors + Finding Ledger |
| Template | A template repository that carries all of the above (V2:975-1005) | GitHub | none |

No piece is long-running. The hosted Fullsend mint and Vertex AI are the
only external services, and both already exist (V2:588-594).

```mermaid
flowchart TB
    Dev(["Developer"])
    subgraph Laptop["Your machine"]
        DA["Drafting agent<br/>+ skills"]
        VAL["V2 validator<br/>reworked ears-manager"]
        Clone[("Local clone<br/>spec/ · src/ · tests/")]
    end
    subgraph GH["GitHub"]
        Repo[("Repository<br/>main + PR branches")]
        ISS[("Issues<br/>source · managed · status")]
    end
    subgraph GA["GitHub Actions"]
        GATE["Split gate + check profiles<br/>one aggregate job, every PR"]
        EVW["Main evidence workflow<br/>full suite → evidence report"]
        CALL["Coordinator caller<br/>one concurrency group"]
        subgraph FS["Fullsend reusable dispatch, pinned 3454a2e"]
            PRE["pre-script<br/>read token"]
            AG["coordinator agent<br/>sandbox, snapshot only"]
            POST["post-script<br/>write token"]
            CODER["Fullsend coder"]
            REV["Fullsend reviewer"]
        end
    end
    MINT[("Hosted Fullsend mint")]
    VTX[("Vertex AI")]

    Dev <--> DA
    DA -->|"shell"| VAL
    VAL --> Clone
    DA -->|"opens the spec PR"| Repo
    Repo -->|"every PR"| GATE
    Repo -->|"push to main"| EVW
    EVW -->|"workflow_run: completed"| CALL
    CALL --> PRE --> AG --> POST
    POST -->|"labels, grouping, closure"| ISS
    ISS -->|"ready-to-code, App token"| CODER
    CODER -->|"implementation PR"| Repo
    Repo -->|"PR opened"| REV
    MINT -.->|"App tokens"| PRE
    MINT -.->|"App tokens"| POST
    MINT -.->|"App tokens"| CODER
    VTX -.->|"inference"| AG
    VTX -.->|"inference"| CODER
```

Compare it with the V1 picture in
[`../version-1/architecture.md`](../version-1/architecture.md#process-inventory):
there, one machine held `protobot` (WMS Adapter, Validation Rules,
Materializer, Projector, Triage, Ledger) and three kinds of sandbox
(Worker A, Worker B, Inspectors). In V2 that whole box is gone. Its jobs
moved into GitHub Actions and into Fullsend agents that already exist.

---

## The components in Version 2

Each component states what it keeps from V1, what it drops, and what the
proposal says checks it. V2 says "keeps" rarely; most entries are new or
reworked.

### Drafting Table

**Keeps:** the V1 experience of elicitation, requirement authoring,
interface selection and explicit approval (V2:496-498).

**Drops:** the WMS backend, and lifecycle state of its own, because merge
is approval (V2:498-500). It writes files and opens the PR itself
(V2:498-499). In V1 the Drafting Table role could not write a file
directly and reached Git only through the SCM
(`agent-harness/adapter-contract.md:359`, `:362`). V2 does not say which
harness runs it or how it gets Git credentials.

**New duty:** the **source-ask checklist**. The agent maps every ask in
the source issue to a new or existing active requirement, or to an
explicit human-approved exclusion, and writes that map into the spec PR
body (V2:454-457, V2:369-380).

### Validator

**Keeps:** record parsing, EARS shape checks, ID and reference checks,
relationship validation and deterministic diagnostics from
`ears-manager/internal/specvalidation/` (V2:504-510, V2:539-542).

**Drops:** the V1 contract. No CLI or schema compatibility, no
verification/provenance/creation metadata, no project registry or digests,
no change sets, no impact, projection or lifecycle machinery, and no
`conflicts-with` (V2:542-545).

**Checks** (V2:512-526): record schema; EARS shape with exactly one
`shall`; ID format, uniqueness, no deletion and no reuse; every reference
resolves, including `@req:<ID>` tags in tests; only `depends-on`,
`supersedes` and `related-to`; requirement `text` unchanged against the
base for every existing ID; every replacement has a new ID, `supersedes`
and a retired predecessor in the same PR. It reads only the checkout and
never the tracker (V2:528-531). It does not check that the `depends-on`
graph has no cycles, which V1 does.

### Split gate and check profiles

New in V2. Every changed path is in one of three classes (V2:1089-1107):

| Class | Paths | Rule |
| --- | --- | --- |
| Specification | `Vision.md`, `Architecture.md`, `spec/**` | never in the same PR as Implementation |
| Process (protected) | `ci/**`, `.github/**`, `AGENTS.md`, `CLAUDE.md`, `opencode.json`, `.agents/**`, `.claude/**`, `.opencode/**`, `.fullsend/**` | may ride with either class; always a human |
| Implementation | everything else, including `src/**`, `tests/**`, `docs/**` | never in the same PR as Specification |

```mermaid
flowchart LR
    PR["Pull request<br/>changed paths, renames off"]
    G{"Spec paths AND<br/>implementation paths?"}
    F["Gate fails<br/>no profile runs"]
    S{"Any spec path?"}
    SP["Specification profile<br/>schema · IDs · immutable text ·<br/>relationships · tag references ·<br/>process checks · human review"]
    IP["Implementation profile<br/>full suite · evidence report ·<br/>process checks · reviewer ·<br/>auto-merge if no protected path"]
    PR --> G
    G -- yes --> F
    G -- no --> S
    S -- yes --> SP
    S -- no --> IP
```

One aggregate job is the only required status check, because a skipped
job can report success and a path-filtered workflow can stay pending
(V2:901-904). V1 classified paths for a different job: its projection
manifest decided what each Worker could see (`components.md:1215-1255`).

### Evidence report and `@req` tags

New in V2. A test that demonstrates a requirement carries `@req:<ID>`
(V2:337-341). The evidence report is script output, regenerated from the
checkout and the test run, never committed (V2:344-349):

- positive coverage: at least one tagged test runs and passes;
- complete passing results: every tagged test runs and passes, with no
  ignored failure or skip;
- a missing test is an untested gap; a failing test is a failure;
- skipped, unexecuted, collection-error, missing or incomplete evidence
  never counts as satisfaction;
- a test tagged only with retired IDs still runs, but counts for no
  active ID (V2:351-362).

The proposal says plainly that a passing finite suite does not prove the
EARS statement is covered. The reviewer judges adequacy; the tag only
records association (V2:364-367). V1's counterpart was the canonical test
catalog with `verifies` metadata plus conformance evidence committed under
`.protobot/attestations/`.

### Coordinator

New in V2, and the largest new mechanism. It replaces the Materializer,
the WMS lifecycle and the Validation Rules. It runs inside Fullsend's
existing reusable workflow with the existing `retro` role, hosted mint and
Vertex inference (V2:588-594). Its pieces (V2:596-602):

| Piece | Does | Token |
| --- | --- | --- |
| Native caller | Checks the trigger and the status issue, calls the pinned upstream dispatch, serializes the whole run | none |
| Fullsend runner | Mints the role credentials, runs pre / agent / post, gives pi/Vertex inference and the sandbox | mints |
| Pre-script | Checks current `main` and the evidence, reads GitHub state into a credential-free snapshot | read |
| Coordinator agent | Plans from the snapshot only: grouping, admission, closure, as structured data | none |
| Post-script | Validates the proposals and applies only allowed issue changes, including dispatch and closure | write |

```mermaid
flowchart LR
    T["Main evidence run<br/>completes, also on failure"]
    C["Caller<br/>cancel-in-progress: false"]
    PRE["pre-script<br/>caller SHA = checkout = latest main?<br/>download report by artifact ID"]
    AG["agent<br/>snapshot → JSON proposal"]
    POST["post-script<br/>validate JSON · recheck main ·<br/>apply labels and closures"]
    I[("Managed issues<br/>queued · ready-to-code · blocked ·<br/>needs-replan · superseded ·<br/>assignment-active")]
    K["Fullsend coder runs<br/>in parallel"]
    T --> C --> PRE -->|"snapshot"| AG -->|"JSON"| POST --> I -->|"ready-to-code label"| K
```

It runs one at a time. A newer pending run replaces an older pending one,
and every run rereads current state (V2:610-613). Recovery is a manual
`workflow_dispatch` on `main` (V2:606-608). Coders are not serialized;
only the coordinator is (V2:203, V2:1013-1016). The caller has to be
installed by a human PR, because the minted credentials cannot write
workflows (V2:608-609).

### Managed issues and labels

New in V2. A managed issue is the coordination record for one bounded
assignment (V2:382-403):

| Field | Meaning |
| --- | --- |
| Intent | One human-readable outcome |
| Requirements | The requirement IDs in scope; never test IDs |
| Dependencies | Issues that must finish first |
| Active assignment | `assignment-active` holds the scope while work is live or dispatch is ambiguous |
| Evidence links | Spec PR, main report SHA, runs, PRs |
| Coordination label | `queued`, `ready-to-code`, `blocked`, `needs-replan`, `superseded` |

One managed issue may cover gaps from several spec PRs and need several
implementation PRs. One spec PR may produce several managed issues
(V2:384-387). This is the V2 answer to V1's "first change set is the whole
Schematic" problem ([`../lukas-feedback.md`](../lukas-feedback.md) item 3):
the coordinator splits the work.

### Coder

Fullsend's code agent (V2:782-807). Its input is the current spec, the
evidence report and its managed issue. The issue gives the scope; the spec
gives the behavior. It may add, rewrite, split, remove or retag tests, but
never edit requirement text (V2:795-799). It commits locally, a
runner-side post-script opens the PR, and it cannot push or merge
(V2:801-803). A preparatory PR may demonstrate no requirement at all, but
must pass the current suite (V2:803-805).

### Reviewer

Fullsend's review agent (V2:809-826). It starts from the requirement text,
derives the expected behavior and evidence on its own, then judges both
the code and the tests. Test bodies are not frozen. The proposal names
this "a deliberate assurance tradeoff": tags show association, not
semantic fidelity (V2:817-821). This is where V1's dual-model isolation
used to be.

### Template

A new project starts from a template repository (V2:975-1005): the
methodology (`AGENTS.md`, agent definitions, skills), the validator, the
spec PR check, the coordinator caller and scripts, the Fullsend dispatch
configuration, isolated evidence CI, the test runner and tag extraction,
linked-PR auto-close turned off, Fullsend's automatic triage-to-code turned
off (`TRIAGE_AUTO_CODE`), and an empty `Vision.md` and `Architecture.md`.
It holds no sample specification (V2:1003-1005).

---

## The credential boundary

The coordinator is the one place where V2 runs an agent next to
credentials, so its boundary is worth drawing on its own (V2:1198-1232).

```mermaid
flowchart TB
    subgraph Host["harness-run job on the Actions runner (trusted)"]
        PRE["pre-script"]
        POST["post-script"]
        RT[("GitHub read token")]
        WT[("GitHub write token<br/>reminted for post")]
    end
    subgraph SBX["agent sandbox"]
        AG["coordinator agent"]
        SNAP[("snapshot: spec, report,<br/>issues, runs, PRs")]
        VX[("Vertex ADC/WIF files")]
    end
    RT --> PRE
    WT --> POST
    PRE -->|"stages, credentials stripped"| SNAP
    SNAP --> AG
    VX --> AG
    AG -->|"JSON proposal"| POST
    RT -. "never enters" .-> SBX
```

- The GitHub tokens stay on the host. No GitHub provider, token mapping or
  authenticated GitHub proxy enters the sandbox (V2:1218-1226).
- The Vertex credential files **do** enter the sandbox, because inference
  runs inside (V2:1222-1224). V1 says "agent processes never see real
  credentials" (`architecture.md:1011`). The proposal does not record this
  as a deviation.
- The retro write role can also write pull requests. The post-script, not
  the token, limits it to issue changes (V2:1215-1218).
- Product test suites run apart from the coordinator, with read-only
  GitHub permissions and no secrets (V2:838-841).

---

## What Version 2 drops

V2's own table (V2:958-969), with the V1 parts it does not list added at
the end. The visual version of this table is sheet 1 of the drawing set
(see [Companion documents](#companion-documents)).

| V1 part | V2 disposition |
| --- | --- |
| WMS lifecycle, leases, fencing tokens, contract versions | Dropped. Merge is approval |
| Materializer service | Replaced by the coordinator |
| Job Site, Source Control Manager, backend translators | Dropped. Fullsend, Git and the forge do it |
| Impact assessment, projection ACLs, aggregate digests | Dropped. Human semantic review and path classes |
| Change-set records and manifests | Dropped. No per-change delivery artifact |
| Evaluation corpus | Deferred |
| Test catalog | Replaced by `@req` tags plus the evidence report |
| `conflicts-with` | Dropped. Conflicts are resolved before merge |
| Specification Toolkit packaging, Kits, Web mode, Gate records, deployment registry, OAuth 2.1, the `project` scope | Open question (V2:1069-1076) |
| Validation Rules, Workers A/B and dual-model isolation, Inspectors and Finding Ledger, Job Site Sandbox Contract, evaluability | **Not mentioned** |
| Demo artifacts for TransferBot, the OpenShell fallback, UBI images, non-container outputs, HU-02 | **Not mentioned** |

---

## Companion documents

- [`explanation.md`](explanation.md) — the whole V2 process with the
  invisible parts drawn in. The counterpart of
  [`../wx.lukas-explanation.md`](../wx.lukas-explanation.md).
- [`scenarios/`](scenarios/README.md) — a new project and a new request,
  walked through in V2. The counterpart of
  [`../scenarios/`](../scenarios/README.md).
- The animated V1 → V2 drawing set:
  <https://claude.ai/artifact/Ro2BW6R37cYyVhhDNaQXfR> (local copy:
  `.reviews/pr-331/v2/index.html`).
