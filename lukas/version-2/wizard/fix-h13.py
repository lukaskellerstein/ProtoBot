#!/usr/bin/env python3
"""One-time fix of H13 in process-c.html: V2 line 898 already checks the merge-group candidate, so the hole is the second run on main, not an untested commit."""
import pathlib
import sys

P = pathlib.Path(__file__).resolve().parent.parent / "process-c.html"
s = P.read_text()
EDITS = [
    # the holes table, row H13: title, In A, What goes wrong, In C (first sentence)
    ("<tr><td>H13 · The merged SHA is tested after it lands</td><td>A PR's checks run on its branch joined with the <code>main</code> of that moment. If <code>main</code> moves before the merge, the check is stale, and GitHub merges anyway. Squash makes a new SHA that nobody tested. So A runs the full suite on <code>main</code> after every merge, and the coordinator waits for that run.</td><td>Two PRs that pass alone can fail together, and the break is found on <code>main</code>, after it landed. Until a fix merges, <code>main</code> is red, and every new branch starts from a red base. Every merge also costs a second full run, and closure waits for it.</td><td>The break is found before <code>main</code> moves. Auto-merge",
     "<tr><td>H13 · The same commit is tested twice, and only the second run wakes the coordinator</td><td>A PR's checks run on the merge-group candidate, <code>main</code> plus the PR as one commit (V2 line 898). Then <code>main</code> runs the full suite again on the same commit, and the coordinator waits for that second run.</td><td>Every merge costs a second full run, and closure waits for it. That second run is the only clock (H6). If a red candidate ever lands by hand, <code>main</code> stays red until a fix merges, and every new branch starts from a red base.</td><td>The merge-group check is the only run. Auto-merge"),
    # the evidence table, row 1
    ("<tr><td>A merged SHA nobody tested. A PR's checks run on its head against the <code>main</code> of that moment. Squash merge makes a new SHA. Two PRs that pass alone can fail together.</td><td>The run on <code>main</code> finds the break after it landed. <code>main</code> is red until a fix merges.</td><td>The merge queue builds <code>main</code> plus the PR as one commit and runs the suite on it. <code>main</code> fast-forwards to that commit only when it is green. The break is found in the queue. <code>main</code> is never red.</td></tr>",
     "<tr><td>The same commit, tested twice. V2 checks the merge-group candidate (line 898), then runs the full suite on <code>main</code> again, on the same commit.</td><td>The second run is the one the coordinator waits for. Every merge costs two full runs.</td><td>The merge queue builds <code>main</code> plus the PR as one commit and runs the suite on it, once. <code>main</code> fast-forwards to that commit only when it is green, so <code>main</code> is never red.</td></tr>"),
    # the note under it
    ("V2 does not mention the merge queue.</p>",
     "V2 names merge-group runs (line 898), but still runs the suite on <code>main</code> and wakes the coordinator from that run.</p>"),
    # step 16, the dashed box
    ("fix:'<b>H13.</b> V2 squash-merges a PR whose checks ran on a stale base, then measures <code>main</code>. C measures the commit that <code>main</code> will become, in the queue. Two PRs that pass alone and fail together fail here, never on <code>main</code>.',",
     "fix:'<b>H13.</b> V2 already checks the merge-group candidate (line 898), then measures <code>main</code> again and waits for that second run. C keeps the one check in the queue and makes its report the evidence for the new <code>main</code> SHA. Two PRs that pass alone and fail together fail here, never on <code>main</code>.',"),
]
for old, new in EDITS:
    if s.count(old) != 1:
        sys.exit(f"fix-h13: expected exactly one match, found {s.count(old)}: {old[:70]!r}")
    s = s.replace(old, new)
P.write_text(s)
print(f"fix-h13: {len(EDITS)} edits applied to {P.name}")
