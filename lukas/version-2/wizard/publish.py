#!/usr/bin/env python3
"""Publish index.html to the gh-pages branch of the fork, through the GitHub API, and make sure GitHub Pages serves it.

No local git state is touched: the branch holds only the files listed here, and every revision is one commit on it.
Run from anywhere: python3 lukas/version-2/wizard/publish.py
"""
import base64
import datetime
import json
import pathlib
import subprocess
import sys
import time

REPO = "lukaskellerstein/ProtoBot"
BRANCH = "gh-pages"
HERE = pathlib.Path(__file__).resolve().parent
FILES = {
    "index.html": (HERE / "index.html").read_bytes(),
    ".nojekyll": b"",
}


def api(method, path, data=None, ok404=False):
    cmd = ["gh", "api", "-X", method, f"repos/{REPO}/{path}"]
    body = None
    if data is not None:
        cmd += ["--input", "-"]
        body = json.dumps(data)
    r = subprocess.run(cmd, input=body, text=True, capture_output=True)
    if r.returncode != 0:
        if ok404 and "404" in (r.stderr + r.stdout):
            return None
        if "unexpected end of JSON input" in r.stderr:
            return {}  # the call succeeded; the response had no JSON body (POST pages does this)
        sys.exit(f"gh api {method} {path} failed ({r.returncode}):\n{r.stderr.strip()}\n{r.stdout.strip()}")
    return json.loads(r.stdout) if r.stdout.strip() else {}


# 1. the branch, if it exists
ref = api("GET", f"git/ref/heads/{BRANCH}", ok404=True)
parent = ref["object"]["sha"] if ref else None
print(f"branch {BRANCH}: {'at ' + parent[:7] if parent else 'does not exist yet'}")

# 2. blobs and one tree that holds only our files
tree = []
for name, content in FILES.items():
    blob = api("POST", "git/blobs", {"content": base64.b64encode(content).decode(), "encoding": "base64"})
    tree.append({"path": name, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    print(f"blob {name}: {blob['sha'][:7]} ({len(content):,} bytes)")
tree_sha = api("POST", "git/trees", {"tree": tree})["sha"]

if parent and api("GET", f"git/commits/{parent}")["tree"]["sha"] == tree_sha:
    print("nothing changed: the branch already holds this content")
    commit = parent
else:
    # 3. one commit, and the branch points at it
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    msg = f"Publish the ProtoBot V2 A-to-C wizard ({stamp})\n\nBuilt by lukas/version-2/wizard/build.py from process-a.html and process-c.html."
    commit = api("POST", "git/commits", {"message": msg, "tree": tree_sha, "parents": [parent] if parent else []})["sha"]
    if ref:
        api("PATCH", f"git/refs/heads/{BRANCH}", {"sha": commit, "force": False})
    else:
        api("POST", "git/refs", {"ref": f"refs/heads/{BRANCH}", "sha": commit})
    print(f"branch {BRANCH} now at {commit[:7]}")

# 4. GitHub Pages serves the branch root
pages = api("GET", "pages", ok404=True)
if pages is None:
    pages = api("POST", "pages", {"source": {"branch": BRANCH, "path": "/"}})
    print("GitHub Pages: created")
elif pages.get("source", {}).get("branch") != BRANCH or pages.get("source", {}).get("path") != "/":
    api("PUT", "pages", {"source": {"branch": BRANCH, "path": "/"}})
    print("GitHub Pages: source changed to the branch root")
else:
    print("GitHub Pages: already serves the branch root")
url = pages.get("html_url") or f"https://{REPO.split('/')[0]}.github.io/{REPO.split('/')[1]}/"

# 5. wait for the build of this commit
deadline = time.time() + 240
status = None
while time.time() < deadline:
    b = api("GET", "pages/builds/latest", ok404=True) or {}
    status = b.get("status")
    if status == "built" and b.get("commit") == commit:
        break
    if status == "errored":
        sys.exit(f"Pages build errored: {b.get('error')}")
    time.sleep(10)
print(f"Pages build: {status}")
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", url], capture_output=True, text=True)
print(f"GET {url} -> {r.stdout.strip()}")
