#!/usr/bin/env python3
"""Validate a DMS/Dux shell plugin directory (plugin.json + referenced files).

Rules mirror quickshell/PLUGINS/plugin-schema.json in duxlabs-dev/dux-shell
(id regex, semver, type enum, required fields, launcher => trigger, one of
component/components, permissions enum, ./*.qml paths) plus on-disk checks:
referenced QML files exist, settings component implies settings_write.

Usage: validate-plugin.py <plugin-dir> [...]     Exit 0 clean, 1 findings.
No third-party dependencies.
"""
import json
import os
import re
import sys

REQUIRED = ["id", "name", "description", "version", "author", "type", "capabilities"]
TYPES = {"widget", "daemon", "launcher", "desktop", "dash", "dashCard", "composite"}
PERMS = {"settings_read", "settings_write", "process", "network"}
ID_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9]*$")
VER_RE = re.compile(r"^\d+\.\d+\.\d+(-[a-zA-Z0-9.-]+)?(\+[a-zA-Z0-9.-]+)?$")
REQ_DMS_RE = re.compile(r"^(>=?|<=?|=|>|<)\d+\.\d+\.\d+$")
QML_PATH_RE = re.compile(r"^\./.*\.qml$")


def check(plugin_dir):
    errs = []
    path = os.path.join(plugin_dir, "plugin.json")
    if not os.path.isfile(path):
        return [f"{plugin_dir}: no plugin.json"]
    try:
        with open(path, encoding="utf-8") as fh:
            m = json.load(fh)
    except json.JSONDecodeError as e:
        return [f"{path}: invalid JSON: {e}"]
    if not isinstance(m, dict):
        return [f"{path}: top level must be an object"]

    for k in REQUIRED:
        if k not in m:
            errs.append(f"missing required field '{k}'")
    for k in ("name", "description", "author"):
        if k in m and (not isinstance(m[k], str) or not m[k]):
            errs.append(f"'{k}' must be a non-empty string")
    if "id" in m and not (isinstance(m["id"], str) and ID_RE.match(m["id"])):
        errs.append("'id' must be camelCase matching ^[a-zA-Z][a-zA-Z0-9]*$")
    if "version" in m and not (isinstance(m["version"], str) and VER_RE.match(m["version"])):
        errs.append("'version' must be semver (e.g. 1.0.0)")
    if "type" in m and m["type"] not in TYPES:
        errs.append(f"'type' must be one of {sorted(TYPES)}")
    caps = m.get("capabilities")
    if "capabilities" in m and not (isinstance(caps, list) and caps and all(isinstance(c, str) for c in caps)):
        errs.append("'capabilities' must be a non-empty array of strings")
    if "component" not in m and "components" not in m:
        errs.append("need 'component' (single surface) or 'components' (multi-surface)")
    if "component" in m and "components" in m:
        errs.append("provide 'component' or 'components', not both (upstream skill rule)")
    files = []
    for k in ("component", "settings", "startupCheck"):
        if k in m:
            if isinstance(m[k], str) and QML_PATH_RE.match(m[k]):
                files.append(m[k])
            else:
                errs.append(f"'{k}' must start with ./ and end with .qml")
    comps = m.get("components")
    if comps is not None:
        if not isinstance(comps, dict) or not comps:
            errs.append("'components' must be a non-empty object")
        else:
            for name, p in comps.items():
                if isinstance(p, str) and QML_PATH_RE.match(p):
                    files.append(p)
                else:
                    errs.append(f"components.{name} must start with ./ and end with .qml")
    has_launcher = m.get("type") == "launcher" or (isinstance(comps, dict) and "launcher" in comps)
    if has_launcher and not m.get("trigger"):
        errs.append("launcher plugins require a 'trigger'")
    if "requires_dms" in m and not (isinstance(m["requires_dms"], str) and REQ_DMS_RE.match(m["requires_dms"])):
        errs.append("'requires_dms' must look like '>=1.7.0'")
    perms = m.get("permissions", [])
    if not isinstance(perms, list) or any(p not in PERMS for p in perms):
        errs.append(f"'permissions' entries must be in {sorted(PERMS)}")
    elif "settings" in m and "settings_write" not in perms:
        errs.append("plugin has a settings component but lacks 'settings_write' (settings UI errors without it)")
    for f in files:
        if not os.path.isfile(os.path.join(plugin_dir, f[2:])):
            errs.append(f"referenced file not found: {f}")
    if "requires" in m:
        errs.append("warning: 'requires' is deprecated, use 'dependencies'")
    return [f"{plugin_dir}: {e}" for e in errs]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for d in argv[1:]:
        errs = check(d)
        hard = [e for e in errs if ": warning:" not in e]
        for e in errs:
            print("  x " + e)
        if not errs:
            print(f"  ok {d}")
        bad |= bool(hard)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
