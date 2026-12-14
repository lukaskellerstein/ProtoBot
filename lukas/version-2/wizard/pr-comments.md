# PR #331 review, draft

<!--
One GitHub review: the "Body" section is the review text, and every
"## L<line> · H<n>" section is one inline comment on
docs/architecture/ProtoBotV2.md at that line (head 6f4d713).
Edit freely. Preview the payload: python3 lukas/version-2/wizard/review.py
Post it: python3 lukas/version-2/wizard/review.py --post
-->

## Body

V2 gives one coordinator three jobs (cut the work, admit it, close it) and one clock (the evidence run on main). The 13 holes below follow from that. Each has an inline comment with the change I propose.

Full review, animated: **https://lukaskellerstein.github.io/ProtoBot/** — step 1 is V2 as written, step 2 the holes on its map, step 3 a version C, step 4 where C closes each hole.

- **H1** Nobody reads a new issue.
- **H2** One hidden run cuts all work into issues, after the merge.
- **H3** Nothing says which work starts first.
- **H4** Nobody owns the old requirements a new one changes.
- **H5** The validator passes vague requirements.
- **H6** One clock: nothing moves until main changes.
- **H7** No cap on parallel coders.
- **H8** One agent writes both the code and the tests that judge it.
- **H9** A run that ends badly has no next step.
- **H10** A wrong requirement found in the build has no way back to the spec.
- **H11** The source issue has no state.
- **H12** A placeholder status issue.
- **H13** The same commit is tested twice, and only the second run wakes the coordinator.

C keeps the spec PR as the one human gate, immutable text with `supersedes`, one report per main SHA, and closure only from it. It is still Issues, Actions and Fullsend, plus GitHub's merge queue:

```mermaid
flowchart LR
  A["Analyze · per ask<br/>triage → drafting → spec PR → plan run"] --> S["Schedule · per repo<br/>a script: settle, admit, order, 3 slots"]
  S --> I["Implement · per issue<br/>test author → red-first check → coder"]
  I --> R["Review · per PR<br/>routes: patch · intent_gap · bad_plan"]
  R --> M["Merge queue<br/>main + PR tested once; that report is the evidence"]
  M --> S
```

## L639 · H1

**H1 · Nobody reads a new issue.** Triage is off, so an ask waits unread until a person drafts it. Change: keep triage on as a read-only agent that sets one route label and names the touched requirements, with `TRIAGE_AUTO_CODE` still off. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H1)

## L668 · H2

**H2 · One hidden run cuts all work into issues, after the merge.** No rule says how, and nobody sees the cut before the scope freezes. Change: one plan run per source issue, right after its spec PR merges, at most 5 IDs per issue, posted as a comment that `/replan` can redo. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H2)

## L854 · H3

**H3 · Nothing says which work starts first.** "Priorities" are named and never used. Change: a fixed sort: `/implement` first, then a `priority:p1` to `p4` label, then the oldest spec merge. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H3)

## L536 · H4

**H4 · Nobody owns the old requirements a new one changes.** `supersedes` covers one; its neighbours stay active and can contradict. Change: the drafting session lists every active requirement on the same interface and the human decides each, and a read-only conflict check comments on the spec PR. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H4)

## L516 · H5

**H5 · The validator passes vague requirements.** "The service shall be fast." is 0 errors. Change: the sentence must match its declared EARS type, and a banned vague word fails. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H5)

## L607 · H6

**H6 · One clock.** A failed run, a closed PR or a raised priority waits for the next merge or for a person. Change: admission and closure become a scheduler script that runs on every such event and every 10 minutes. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H6)

## L472 · H7

**H7 · No cap on parallel coders.** 100 gaps start 100 runs. Change: a slot count, default 3, with a "waits for a slot" line on the issue. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H7)

## L819 · H8

**H8 · One agent writes both the code and the tests that judge it.** A misread requirement gets a test that fits, and both pass. Change: a test author writes failing tests first, a red-first check proves they fail on main, and the coder may not change them. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H8)

## L720 · H9

**H9 · A run that ends badly has no next step.** No attempt count, no fault class, and `workflow_dispatch` by a person as the only way out. Change: a fault class fed back, 3 attempts then `blocked`, and the named exits `too-big`, `spec-conflict` and `blocked`. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H9)

## L799 · H10

**H10 · A wrong requirement found in the build has no way back to the spec.** "Changes requested" sends the fix agent at the code for a problem that is in the text. Change: the reviewer routes each finding as `patch`, `intent_gap` (opens a source issue) or `bad_plan` (back to the plan run). [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H10)

## L890 · H13

**H13 · The same commit is tested twice.** The merge-group check (line 898) already tests it, main tests it again, and only that second run wakes the coordinator. Change: the merge queue's report is the evidence for the new main SHA, nothing runs on main, and main is never red (see the L157 finding). [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H13)

## L452 · H11

**H11 · The source issue has no state.** The person who asked cannot see where the ask is. Change: labels that follow the ask, and one link comment with the requirement IDs and the managed issues. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H11)

## L616 · H12

**H12 · A placeholder status issue.** It never closes, every rule must skip it, and closing it by mistake stops the coordinator. Change: every run gets a real subject; the plan run belongs to the source issue named on the spec PR, and the scheduler is a plain job that needs none. [How C closes it](https://lukaskellerstein.github.io/ProtoBot/#closed/H12)
