#!/usr/bin/env python3
"""Validate a Dux theme.json against the registry rules.

Rules from https://duxlabs.dev/docs/contributing-registry (Themes): top-level `id` (camelCase, lowercase start,
alphanumeric), `name`, `author`, `description`, `version` (X.Y.Z), and both `dark` and `light`, each with the 19
six-digit hex colors below. Also warns on low text contrast (WCAG ratio < 4.5 for the *Text-on-surface pairs).
Usage: validate-theme.py theme.json [...]   Exit 0 clean, 1 findings. Stdlib only.
"""
import json
import re
import sys

COLORS = ["primary", "primaryText", "primaryContainer", "secondary", "surface", "surfaceText", "surfaceVariant",
          "surfaceVariantText", "surfaceTint", "background", "backgroundText", "outline", "surfaceContainerLowest",
          "surfaceContainerLow", "surfaceContainer", "surfaceContainerHigh", "error", "warning", "info"]
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
PAIRS = [("primaryText", "primary"), ("surfaceText", "surface"), ("surfaceVariantText", "surfaceVariant"),
         ("backgroundText", "background")]


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def check(path):
    errs = []
    try:
        t = json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"{path}: {e}"]
    if not re.match(r"^[a-z][a-zA-Z0-9]*$", str(t.get("id", ""))):
        errs.append("id must be camelCase starting lowercase, alphanumeric")
    for k in ("name", "author", "description"):
        if not isinstance(t.get(k), str) or not t[k]:
            errs.append(f"{k} must be a non-empty string")
    if not re.match(r"^\d+\.\d+\.\d+$", str(t.get("version", ""))):
        errs.append("version must be X.Y.Z")
    for mode in ("dark", "light"):
        m = t.get(mode)
        if not isinstance(m, dict):
            errs.append(f"missing '{mode}' variant")
            continue
        for c in COLORS:
            if c not in m:
                errs.append(f"{mode}.{c} missing")
            elif not HEX.match(str(m[c])):
                errs.append(f"{mode}.{c} must be a 6-digit hex color, got {m[c]!r}")
        for fg, bg in PAIRS:
            if fg in m and bg in m and HEX.match(str(m[fg])) and HEX.match(str(m[bg])) and ratio(m[fg], m[bg]) < 4.5:
                errs.append(f"{mode}: contrast {fg} on {bg} is {ratio(m[fg], m[bg]):.1f}:1 (< 4.5)")
    return [f"{path}: {e}" for e in errs]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    bad = 0
    for f in sys.argv[1:]:
        e = check(f)
        print("\n".join("  x " + x for x in e) if e else f"  ok {f}")
        bad |= bool(e)
    sys.exit(1 if bad else 0)
