#!/usr/bin/env python3
"""Validate repo docs: skill frontmatter, internal links, router size, audit headers.

Checks
  1. every skills/<name>/SKILL.md has YAML frontmatter with `name` (== dir name)
     and a `description` containing a trigger ("Use when" / "Use to").
  2. root SKILL.md has frontmatter and stays a router (<= 80 lines).
  3. every relative markdown link in *.md resolves to an existing file.
  4. every audits/*.md (except TEMPLATE/README) has a Source line with a URL and
     at least one file:line style citation.
  5. skills stay short (<= 140 lines each).
Stdlib only. Exit 0 clean, 1 findings.
"""
import glob
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
errs = []


def rel(p):
    return os.path.relpath(p, ROOT)


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    fm = {}
    key = None
    for line in m.group(1).split("\n"):
        mm = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if mm:
            key = mm.group(1)
            fm[key] = mm.group(2).strip()
        elif key and line.startswith((" ", "\t")):
            fm[key] += " " + line.strip()
    return fm


for p in sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md"))):
    d = os.path.basename(os.path.dirname(p))
    fm = frontmatter(p)
    if fm is None:
        errs.append(f"{rel(p)}: missing frontmatter")
        continue
    if fm.get("name") != d:
        errs.append(f"{rel(p)}: name '{fm.get('name')}' != directory '{d}'")
    desc = fm.get("description", "")
    if not re.search(r"\bUse (when|to)\b", desc):
        errs.append(f"{rel(p)}: description needs a trigger ('Use when ...')")
    n = len(open(p, encoding="utf-8").read().splitlines())
    if n > 140:
        errs.append(f"{rel(p)}: {n} lines (> 140); split or trim")

root_skill = os.path.join(ROOT, "SKILL.md")
if frontmatter(root_skill) is None:
    errs.append("SKILL.md: missing frontmatter")
if len(open(root_skill, encoding="utf-8").read().splitlines()) > 80:
    errs.append("SKILL.md: router must stay <= 80 lines")

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
for p in glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True):
    if "/.git/" in p or "/node_modules/" in p:
        continue
    text = open(p, encoding="utf-8").read()
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore code fences
    for target in LINK.findall(text):
        if re.match(r"^(https?:|mailto:|#)", target):
            continue
        path = target.split("#")[0]
        if not path:
            continue
        full = os.path.normpath(os.path.join(os.path.dirname(p), path))
        if not os.path.exists(full):
            errs.append(f"{rel(p)}: broken link -> {target}")

for p in sorted(glob.glob(os.path.join(ROOT, "audits", "*.md"))):
    b = os.path.basename(p)
    if b in ("TEMPLATE.md", "README.md"):
        continue
    t = open(p, encoding="utf-8").read()
    if not re.search(r"\*\*Source\*\*:.*https?://", t):
        errs.append(f"{rel(p)}: missing **Source**: <url> header")
    if not re.search(r"`[^`\s]+\.[a-z]+:\d+", t):
        errs.append(f"{rel(p)}: no file:line citations")

for e in errs:
    print("x " + e)
print("validate-docs: " + ("clean" if not errs else f"{len(errs)} finding(s)"))
sys.exit(1 if errs else 0)
