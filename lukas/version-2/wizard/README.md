# The A-to-C wizard

One page that walks the team through ProtoBot V2 in five steps: version A
as written in PR #331, its 13 holes, version C, how C closes each hole, and
the details of C. It is built from `../process-a.html` and
`../process-c.html`. Do not edit `index.html` by hand.

Live: <https://lukaskellerstein.github.io/ProtoBot/> (the `gh-pages` branch
of the fork, which holds only this page).

| Step | Command, from the worktree root | What it does |
| --- | --- | --- |
| 1 | `python3 lukas/version-2/wizard/build.py` | Writes `index.html` from the two process pages and `template.html`. Fails if a reference the team has not seen (version B, Nex, the gap list) is left in the output. |
| 2 | `bash lukas/version-2/wizard/shot.sh` | Headless Chrome screenshots of every tab, light and dark, into `shots/`. Needs the sandbox off: Chrome must bind a socket. Add `--force-prefers-reduced-motion` as the 4th argument to see pins and packets at rest. |
| 3 | `python3 lukas/version-2/wizard/publish.py` | Pushes `index.html` to `gh-pages` through the GitHub API, turns on Pages if needed, waits for the build, and checks the URL. No local git state is touched. |

Deep links, for PR comments: `#today/5` (A, step 5), `#tobe/16` (C, step
16), `#holes/H8` (the hole on A's map), `#closed/H8` (the fix on C's map),
`#row-H8` (the row in the table). `?theme=dark` or `?theme=light` forces a
theme.

Where the holes sit on each map is the `HM` table in `template.html`. The
hole texts come from the holes table in `process-c.html`.
