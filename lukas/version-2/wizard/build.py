#!/usr/bin/env python3
"""Build index.html, the A-to-C wizard, from process-a.html, process-c.html and template.html.

Run from anywhere: python3 lukas/version-2/wizard/build.py
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
V2 = HERE.parent
A = (V2 / "process-a.html").read_text()
C = (V2 / "process-c.html").read_text()
T = (HERE / "template.html").read_text()
OUT = HERE / "index.html"


def grab(src, pattern, name):
    m = re.search(pattern, src, re.S)
    if not m:
        sys.exit(f"build: cannot find {name}")
    return m.group(1)


def section(src, sec_id):
    return grab(src, rf'(<section class="wrap sec" id="{sec_id}">.*?</section>)', f"section #{sec_id}")


def demote(h):
    """Inside a tab the tab title is the h2, so a section h2 becomes h3 and h3 becomes h4."""
    h = h.replace("<h3 id=", "<h4 id=").replace("<h3>", "<h4>").replace("</h3>", "</h4>")
    h = h.replace("<h2>", '<h3 class="sub">').replace("</h2>", "</h3>")
    return h


def must_replace(src, old, new, name):
    if old not in src:
        sys.exit(f"build: text to rewrite not found in {name}: {old[:60]}")
    return src.replace(old, new)


# ---------- pieces of A ----------
a_stores = grab(A, r'(<div class="stores">.*?)\n</header>', "A stores")
a_boxes = demote(section(A, "boxes")).replace('id="boxes"', 'id="a-boxes"')
a_boxes = a_boxes.replace("The same boxes as the map, grouped by where they run.", "Every box of A's map, grouped by where it runs.")
data_a = grab(A, r"(window\.V2 = \(function\(\)\{\n.*?\nreturn \{LANES, PILL, BOX, EDGE, PHASES, STEPS\};\n\}\)\(\);)", "A data")
data_a = data_a.replace("window.V2 =", "window.WA =", 1)

# ---------- pieces of C ----------
c_css = grab(C, r"<style>\n(.*?)\n</style>", "C css")
c_stores = grab(C, r'(<div class="stores">.*?)\n</header>', "C stores")
c_legend = grab(C, r'(<div class="legend"[^>]*>.*?</div>)', "C legend")
a_clock = grab(C, r'(<div class="clock">\s*<h3>A: one loop.*?</ul>\s*</div>)', "A clock")
c_clock = grab(C, r'(<div class="clock">\s*<h3>C: five workflows.*?</ul>\s*</div>)', "C clock")
holes_note = grab(C, r'(<p class="note">Four things in A stay.*?</p>)', "holes note")
c_gone = demote(section(C, "gone"))
c_gone = must_replace(c_gone, "John needs it for three reasons", "V2 needs it for three reasons", "gone")
c_clocks = demote(section(C, "clocks"))
c_clocks = must_replace(
    c_clocks,
    "None waits for the next one. This is the table Nex keeps for its cycle; here it is for C.",
    "None waits for the next one.",
    "clocks",
)
c_fullsend = demote(section(C, "fullsend"))
c_boxes = demote(section(C, "boxes")).replace('id="boxes"', 'id="c-boxes"')
c_boxes = c_boxes.replace("The same boxes as the map, grouped by where they run.", "Every box of C's map, grouped by where it runs.")
c_labels = demote(section(C, "labels"))
c_labels = re.sub(r'<h3 class="sub">Labels on the two kinds of issue</h3>\s*', "", c_labels, count=1)
data_c = grab(C, r"(window\.V2C = \(function\(\)\{\n.*?\nreturn \{LANES, PHASE_TAGS, PILL, BOX, EDGE, PHASES, STEPS\};\n\}\)\(\);)", "C data")
data_c = data_c.replace("window.V2C =", "window.WC =", 1)

# The team has not seen version B, the Nex comparison or the gap list. Rewrite every reference to them.
REWRITES = [
    ("The conflict check is B4. New against B: it also checks the decision list from step 3,",
     "The conflict check is new. It also checks the decision list from step 3,"),
    ("This is Nex\\'s scheduler, as a script over labels.",
     "The scheduler is a script over labels, not a model."),
    ("As in B7, the first agent to start is the test author. New: the admission also stamps",
     "The first agent to start is the test author, not the coder. The admission also stamps"),
    ("B7 adds the test author. New: the red-first check is a program, not a prompt rule. Nex writes \"tests must fail now\" in the prompt and checks it nowhere; C checks it, in the same check job",
     "The red-first check is a program, not a prompt rule. C checks it in the same check job"),
    ("The red-first check on the PR is N2. It turns",
     "The red-first check on the PR turns"),
    ("B1 and B2 add the link comment and the labels. C makes the closure",
     "The link comment and the labels give the ask a state a person can follow. C makes the closure"),
]
for old, new in REWRITES:
    data_c = must_replace(data_c, old, new, "C data")

# ---------- the holes, as data ----------
table = grab(C, r'(<table class="holes">.*?</table>)', "holes table")
holes = []
group = None
for line in table.splitlines():
    line = line.strip()
    m = re.match(r'<tr class="grp"><td colspan="6">(.*?)</td></tr>', line)
    if m:
        group = m.group(1)
        continue
    m = re.match(r'<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td><td class="src">.*?</td></tr>', line)
    if not m:
        continue
    code, title = m.group(1).split(" · ", 1)
    holes.append({"code": code, "t": title, "group": group, "inA": m.group(2), "wrong": m.group(3), "inC": m.group(4), "steps": m.group(5)})
if len(holes) != 13:
    sys.exit(f"build: expected 13 holes, found {len(holes)}")
holes_json = json.dumps(holes, ensure_ascii=False).replace("</", "<\\/")

# ---------- fill the template ----------
out = T
for key, val in {
    "C_CSS": c_css, "A_STORES": a_stores, "A_BOXES": a_boxes, "A_CLOCK": a_clock, "C_CLOCK": c_clock,
    "C_STORES": c_stores, "C_LEGEND": c_legend, "HOLES_NOTE": holes_note, "C_GONE": c_gone, "C_CLOCKS": c_clocks,
    "C_FULLSEND": c_fullsend, "C_BOXES": c_boxes, "C_LABELS": c_labels, "DATA_A": data_a, "DATA_C": data_c,
    "HOLES_JSON": holes_json,
}.items():
    tag = "@@" + key + "@@"
    if tag not in out:
        sys.exit(f"build: template has no {tag}")
    out = out.replace(tag, val)

left = re.findall(r"@@[A-Z_]+@@", out)
if left:
    sys.exit(f"build: placeholders left: {left}")

# Nothing the team has not seen may remain. "Next" is not "Nex".
bad = sorted(set(re.findall(r"\b(?:[BN][1-8]|G[1-5]|Nex|John|version B|process-b)\b", out)))
allowed = {"Nex"}  # one mention in the footer, on purpose
for b in bad:
    hits = [mm.start() for mm in re.finditer(r"\b" + re.escape(b) + r"\b", out)]
    if b in allowed and len(hits) == 1:
        continue
    for h in hits:
        print(f"build: unexplained reference {b!r} at {out[max(0, h - 80):h + 40]!r}", file=sys.stderr)
    sys.exit(1)

OUT.write_text(out)
print(f"wrote {OUT} ({len(out):,} bytes, {len(holes)} holes)")
