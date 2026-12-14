#!/usr/bin/env python3
"""Turn pr-comments.md into one GitHub review on PR #331: the body, plus one inline comment per "## L<line>" section.

Preview:  python3 lukas/version-2/wizard/review.py          (prints the payload, posts nothing)
Post:     python3 lukas/version-2/wizard/review.py --post   (one review, event COMMENT)
"""
import json
import pathlib
import re
import subprocess
import sys

REPO = "redhat-et/protobot"
PR = 331
PATH = "docs/architecture/ProtoBotV2.md"
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "pr-comments.md"

text = SRC.read_text()
text = re.sub(r"<!--.*?-->", "", text, flags=re.S)  # the note for the editor is not part of the review
parts = re.split(r"^## ", text, flags=re.M)[1:]  # drop the title
body = None
comments = []
for p in parts:
    head, _, rest = p.partition("\n")
    rest = rest.strip()
    if head.strip() == "Body":
        body = rest
        continue
    m = re.match(r"L(\d+)\b", head.strip())
    if not m:
        sys.exit(f"review: a section is neither Body nor L<line>: {head!r}")
    comments.append({"path": PATH, "line": int(m.group(1)), "side": "RIGHT", "body": rest})
if body is None:
    sys.exit("review: no Body section")

head_sha = subprocess.run(["gh", "pr", "view", str(PR), "--repo", REPO, "--json", "headRefOid", "--jq", ".headRefOid"],
                          capture_output=True, text=True, check=True).stdout.strip()
payload = {"commit_id": head_sha, "event": "COMMENT", "body": body, "comments": comments}

if "--post" not in sys.argv:
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    print(f"\n{len(comments)} inline comments on {PATH}, lines {[c['line'] for c in comments]}, head {head_sha[:7]}. Nothing posted.", file=sys.stderr)
    sys.exit(0)

r = subprocess.run(["gh", "api", "-X", "POST", f"repos/{REPO}/pulls/{PR}/reviews", "--input", "-"],
                   input=json.dumps(payload), capture_output=True, text=True)
if r.returncode != 0:
    sys.exit(f"post failed:\n{r.stderr}\n{r.stdout}")
out = json.loads(r.stdout)
print(f"posted review {out.get('id')} ({out.get('state')}) with {len(comments)} inline comments: {out.get('html_url')}")
