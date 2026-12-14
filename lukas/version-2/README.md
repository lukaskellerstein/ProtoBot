# ProtoBot V1 → V2 in pictures

> **Status: explanation, 2026-11-02.** V2 is John's proposal in
> `docs/architecture/ProtoBotV2.md` at `6f4d713` (PR #331). It is not
> adopted. V1 stays the current contract. Citations are `V2:<line>` into
> that file.

Read the pictures in this order. First V1 as we drew it, then V2 drawn the
same way, then the map of what moved where.

| # | Read | What it shows |
| --- | --- | --- |
| 1 | [V1 in one picture](#1-v1-in-one-picture) (below) | The V1 pipeline we already drew |
| 2 | [V2 in one picture](#2-v2-in-one-picture) (below) | The V2 pipeline, same style |
| 3 | [What moved where](#3-what-moved-where) (below) | Each V1 part and where it went |
| 4 | [`architecture.md`](architecture.md) | V2 components, the same way [`../version-1/architecture.md`](../version-1/architecture.md) draws V1 |
| 5 | [`explanation.md`](explanation.md) | The whole V2 process with the invisible parts drawn in, the counterpart of [`../wx.lukas-explanation.md`](../wx.lukas-explanation.md) |
| 6 | [`scenarios/`](scenarios/README.md) | A new project and a new request, walked through in V2 |
| 7 | [`spec-kit-comparison.md`](spec-kit-comparison.md) | GitHub Spec Kit against V2, and how to integrate them |
| 8 | [`nex-comparison.md`](nex-comparison.md) | What V2 can borrow from Nex, and what Nex can borrow from V2 |
| 9 | [`process-a.html`](process-a.html) | Version A: the V2 process as written, animated: each step, where it runs, what data moves |
| 10 | [`process-b.html`](process-b.html) | Version B: A plus the agreed changes B1 to B8 |
| 11 | [`process-c.html`](process-c.html) | Version C: a redesign of the flow, not a patch: five workflows with their own clocks, the Nex shape with V2's rules; the 14 holes in A and what closes each; the merge queue replaces the run on main |

---

## 1. V1 in one picture

A short form of the V1 pipeline in
[`../wx.lukas-explanation.md`](../wx.lukas-explanation.md#5-the-whole-pipeline-in-one-picture).
Content is in Git, state is in the WMS, and one approved change set becomes
one build work item.

```mermaid
flowchart TB
    RQ["Request<br/>WMS record"]
    DT["Drafting Table<br/>Sketching + Dimensioning"]
    CS["Change set<br/>add / revise / retire + impact"]
    PR{"Change-set PR merge<br/>THE human gate"}
    MAT["Materializer<br/>merge hook, rerun impact,<br/>freeze the contract"]
    WI["Build work item<br/>waiting / ready / building ...<br/>lease + fencing token"]
    subgraph JS["Job Site, autonomous"]
        WA["Worker A<br/>tests"]
        WB["Worker B<br/>code"]
        TR["Triage<br/>bad test or bad code?"]
        INS["Inspectors x3<br/>+ mutation audit"]
        LED[("Finding Ledger")]
    end
    MRG["Merge wi/ branch to main<br/>+ evidence + completion record"]
    BLK["Work item blocked<br/>human decides"]

    RQ --> DT --> CS --> PR --> MAT --> WI
    WI -->|"claim with CAS"| WA & WB
    WA --> TR
    WB --> TR
    TR -->|"sanitized fix"| WA & WB
    TR -->|"all tests pass"| INS
    INS -.-> LED
    INS -->|"defects"| TR
    INS -->|"clean"| MRG
    WA & WB & INS --> BLK
    BLK -->|"linked change set"| CS
```

What to notice:

- **Two stores of truth.** Git holds content. The WMS holds lifecycle
  state: `waiting`, `ready-for-building`, `building`, `inspecting`,
  `blocked`, `merging`, `completed`, `abandoned`.
- **One delivery unit.** One change set becomes one frozen work item. The
  first change set is the whole Schematic, and nothing splits it
  ([`../lukas-feedback.md`](../lukas-feedback.md) item 3).
- **Two blind Workers.** Worker A writes tests and Worker B writes code.
  Each one sees only its own projection of the repository.
- **Many checks after the code.** Triage, three Inspectors, a mutation
  audit and a Finding Ledger.

---

## 2. V2 in one picture

The same flow in V2 (V2:405-448). Content is in Git, coordination is in
GitHub Issues, and evidence is a CI artifact. There is no delivery unit.
The code converges on the whole current spec.

```mermaid
flowchart TB
    SI["Source issue<br/>prose ask, a hint only"]
    DA["Drafting agent<br/>EARS + source-ask checklist"]
    SPR{"Spec PR merge<br/>THE human gate"}
    EV["Main evidence workflow<br/>full suite, evidence report<br/>for this exact SHA"]
    subgraph CO["Coordinator, one run at a time"]
        PRE["pre-script<br/>snapshot"]
        AG["agent<br/>plans from the snapshot"]
        POST["post-script<br/>applies labels"]
    end
    MI[("Managed issues<br/>requirement-ID scopes")]
    subgraph FS["Fullsend, in parallel"]
        C1["Coder<br/>issue #101"]
        C2["Coder<br/>issue #102"]
        RV["Reviewer"]
    end
    IPR{"Implementation PR<br/>full suite + reviewer,<br/>auto-merge"}
    CLS["Coordinator closes issues<br/>only from main evidence"]

    SI --> DA --> SPR -->|"merge = approval"| EV
    EV -->|"workflow_run, also on red"| PRE --> AG --> POST --> MI
    MI -->|"assignment-active +<br/>ready-to-code"| C1 & C2
    C1 & C2 --> IPR
    RV -.->|"judges code and tests<br/>against EARS text"| IPR
    IPR -->|"merge"| EV
    POST --> CLS
    CLS -.->|"a gap the spec misses"| SI
```

What to notice:

- **Three stores, three jobs.** Git holds the spec, the evidence report
  holds the measurement, Issues hold coordination (V2:190-203).
- **No frozen unit.** The coordinator compares the whole spec with the
  last `main` evidence after every merge, and creates or splits issues to
  close the gap (V2:666-689).
- **One coder, one reviewer.** Fullsend's own agents. The coder writes
  code and tests together. The reviewer judges both against the EARS text
  (V2:782-826).
- **Two gates, one human.** The spec PR needs a human. An implementation
  PR that touches no protected path merges on its own (V2:1028-1030).

---

## 3. What moved where

Every V1 part on the left, and what V2 does with it on the right. Solid
arrows are V2's own table (V2:958-969). Dashed arrows are my reading of the
nearest V2 part; V2 does not state them.

```mermaid
flowchart LR
    subgraph V1["V1"]
        dt1["Drafting Table"]
        em1["ears-manager"]
        wms1["WMS Adapter<br/>+ lifecycle + leases"]
        mat1["Materializer"]
        vr1["Validation Rules"]
        cs1["Change sets<br/>+ impact assessment"]
        scm1["Source Control Manager"]
        cat1["Test catalog"]
        wab1["Worker A + Worker B<br/>dual-model isolation"]
        tri1["Triage + projections"]
        ins1["Inspectors + Finding Ledger"]
        cw1["conflicts-with"]
        tk1["Toolkit packaging, Kits,<br/>Web mode, OAuth, Gate"]
        ec1["Evaluation corpus"]
    end
    subgraph V2["V2"]
        dt2["Drafting agent<br/>writes files, opens the PR"]
        val2["Validator<br/>reworked, network-free"]
        iss2["GitHub Issues<br/>+ labels"]
        co2["Coordinator<br/>pre / agent / post"]
        gate2["Split gate<br/>+ check profiles"]
        tag2["@req tags<br/>+ evidence report"]
        cod2["Fullsend coder"]
        rev2["Fullsend reviewer"]
    end
    DROP["Dropped"]
    OPEN["Open question<br/>V2 section 14.5"]
    DEF["Deferred"]

    dt1 -->|"kept, no WMS"| dt2
    em1 -->|"reworked"| val2
    wms1 -->|"replaced"| iss2
    mat1 -->|"replaced"| co2
    cat1 -->|"replaced"| tag2
    cs1 --> DROP
    scm1 --> DROP
    tri1 --> DROP
    cw1 --> DROP
    tk1 --> OPEN
    ec1 --> DEF
    vr1 -.->|"not mentioned"| gate2
    wab1 -.->|"not mentioned"| cod2
    ins1 -.->|"not mentioned"| rev2
```

The three dashed rows are the biggest open point. V1 built its trust on
them: no single model writes both the code and the tests that judge it.
V2 replaces that with one reviewer and calls it "a deliberate assurance
tradeoff" (V2:817-821). The proposal does not say that V1's isolation is
gone. It only stops talking about it.
