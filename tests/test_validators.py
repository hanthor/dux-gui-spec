"""Tests for scripts/validate-plugin.py, validate-theme.py and validate-docs.py.

CI only runs each validator against this repository's own (clean) tree, so none of
the failure branches were ever exercised. These cases feed each validator a small
broken input and assert the finding it must report.

Stdlib only:  python3 -I -m unittest discover -s tests -p 'test_validators.py'
"""
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings
from contextlib import redirect_stdout

# validate-theme.py leaves its json file handle to the GC; that is not what these tests assert.
warnings.simplefilter("ignore", ResourceWarning)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "scripts")


def load(name):
    spec = importlib.util.spec_from_file_location(
        name.replace("-", "_"), os.path.join(SCRIPTS, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


plugin = load("validate-plugin")
theme = load("validate-theme")


class TmpDirCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="dux-validators-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def write(self, rel, text):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path


# ---------------------------------------------------------------- validate-plugin

GOOD_PLUGIN = {
    "id": "myWidget",
    "name": "My Widget",
    "description": "A widget",
    "version": "1.2.3",
    "author": "Me",
    "type": "widget",
    "capabilities": ["dankbar-widget"],
    "component": "./Widget.qml",
}


class PluginCase(TmpDirCase):
    def make(self, **over):
        manifest = dict(GOOD_PLUGIN)
        manifest.update(over)
        for k in [k for k, v in over.items() if v is None]:
            del manifest[k]
        d = os.path.join(self.tmp, "plug")
        os.makedirs(d, exist_ok=True)
        for qml in ("Widget.qml", "Settings.qml", "Check.qml", "Launcher.qml"):
            open(os.path.join(d, qml), "w").close()
        with open(os.path.join(d, "plugin.json"), "w", encoding="utf-8") as fh:
            json.dump(manifest, fh)
        return d

    def findings(self, **over):
        return plugin.check(self.make(**over))

    def assertFinding(self, errs, needle):
        self.assertTrue(any(needle in e for e in errs), f"{needle!r} not in {errs}")

    def test_good_manifest_is_clean(self):
        self.assertEqual(self.findings(), [])

    def test_shipped_template_is_clean(self):
        self.assertEqual(plugin.check(os.path.join(ROOT, "templates", "dms-widget-plugin")), [])

    def test_missing_plugin_json(self):
        errs = plugin.check(self.tmp)
        self.assertEqual(errs, [f"{self.tmp}: no plugin.json"])

    def test_invalid_json(self):
        self.write("plug/plugin.json", "{not json")
        errs = plugin.check(os.path.join(self.tmp, "plug"))
        self.assertEqual(len(errs), 1)
        self.assertIn("invalid JSON", errs[0])

    def test_top_level_must_be_object(self):
        self.write("plug/plugin.json", "[1, 2]")
        errs = plugin.check(os.path.join(self.tmp, "plug"))
        self.assertIn("top level must be an object", errs[0])

    def test_each_required_field_reported(self):
        for k in plugin.REQUIRED:
            with self.subTest(field=k):
                self.assertFinding(self.findings(**{k: None}), f"missing required field '{k}'")

    def test_empty_strings_rejected(self):
        for k in ("name", "description", "author"):
            with self.subTest(field=k):
                self.assertFinding(self.findings(**{k: ""}), f"'{k}' must be a non-empty string")

    def test_id_must_be_camel_case(self):
        for bad in ("1abc", "my-widget", "my_widget", "", 7):
            with self.subTest(id=bad):
                self.assertFinding(self.findings(id=bad), "'id' must be camelCase")
        self.assertEqual(self.findings(id="Upper"), [])

    def test_version_semver(self):
        for bad in ("1.0", "v1.0.0", "1.0.0.0", 1):
            with self.subTest(version=bad):
                self.assertFinding(self.findings(version=bad), "'version' must be semver")
        for good in ("0.1.0", "1.0.0-rc.1", "1.0.0+build.5", "1.0.0-beta+exp.sha"):
            with self.subTest(version=good):
                self.assertEqual(self.findings(version=good), [])

    def test_type_enum(self):
        self.assertFinding(self.findings(type="panel"), "'type' must be one of")
        for t in sorted(plugin.TYPES - {"launcher"}):
            with self.subTest(type=t):
                self.assertEqual(self.findings(type=t), [])

    def test_capabilities_shape(self):
        for bad in ([], "widget", [1], None):
            with self.subTest(caps=bad):
                errs = self.findings(capabilities=bad)
                self.assertTrue(errs)
        self.assertFinding(self.findings(capabilities=[]), "'capabilities' must be a non-empty array")

    def test_component_or_components_required(self):
        self.assertFinding(self.findings(component=None), "need 'component'")

    def test_component_and_components_are_exclusive(self):
        errs = self.findings(components={"widget": "./Widget.qml"})
        self.assertFinding(errs, "not both")

    def test_qml_path_rules(self):
        for key in ("component", "settings", "startupCheck"):
            for bad in ("Widget.qml", "./Widget.js", "/abs/Widget.qml", 3):
                with self.subTest(key=key, value=bad):
                    self.assertFinding(self.findings(**{key: bad}),
                                       f"'{key}' must start with ./ and end with .qml")

    def test_missing_referenced_file(self):
        d = self.make(component="./Gone.qml")
        self.assertIn(f"{d}: referenced file not found: ./Gone.qml", plugin.check(d))

    def test_every_referenced_file_is_checked(self):
        d = self.make(settings="./NoSettings.qml", startupCheck="./NoCheck.qml")
        errs = plugin.check(d)
        self.assertFinding(errs, "./NoSettings.qml")
        self.assertFinding(errs, "./NoCheck.qml")

    def test_components_object(self):
        d = self.make(component=None, components={"widget": "./Widget.qml", "bad": "Nope.txt"})
        errs = plugin.check(d)
        self.assertFinding(errs, "components.bad must start with ./ and end with .qml")
        self.assertEqual(self.findings(component=None, components={"widget": "./Widget.qml"}), [])

    def test_components_must_be_non_empty_object(self):
        for bad in ({}, ["./Widget.qml"], "x"):
            with self.subTest(components=bad):
                self.assertFinding(self.findings(component=None, components=bad),
                                   "'components' must be a non-empty object")

    def test_launcher_requires_trigger(self):
        self.assertFinding(self.findings(type="launcher"), "launcher plugins require a 'trigger'")
        self.assertEqual(self.findings(type="launcher", trigger="x"), [])

    def test_launcher_component_requires_trigger(self):
        errs = self.findings(component=None, components={"launcher": "./Launcher.qml"})
        self.assertFinding(errs, "launcher plugins require a 'trigger'")

    def test_requires_dms_format(self):
        for bad in (">=1.7", "1.7.0", "^1.7.0", 2):
            with self.subTest(value=bad):
                self.assertFinding(self.findings(requires_dms=bad), "'requires_dms' must look like")
        for good in (">=1.7.0", ">2.0.0", "<=3.1.4", "=1.0.0", "<0.9.0"):
            with self.subTest(value=good):
                self.assertEqual(self.findings(requires_dms=good), [])

    def test_permissions_enum(self):
        self.assertFinding(self.findings(permissions=["root"]), "'permissions' entries must be in")
        self.assertFinding(self.findings(permissions="process"), "'permissions' entries must be in")

    def test_settings_component_needs_settings_write(self):
        errs = self.findings(settings="./Settings.qml", permissions=["settings_read"])
        self.assertFinding(errs, "lacks 'settings_write'")
        self.assertFinding(self.findings(settings="./Settings.qml"), "lacks 'settings_write'")
        self.assertEqual(self.findings(settings="./Settings.qml", permissions=["settings_write"]), [])

    def test_deprecated_requires_is_a_warning(self):
        errs = self.findings(requires=["x"])
        self.assertEqual(len(errs), 1)
        self.assertIn(": warning: 'requires' is deprecated", errs[0])

    def test_findings_are_prefixed_with_plugin_dir(self):
        d = self.make(name="")
        self.assertTrue(all(e.startswith(d + ": ") for e in plugin.check(d)))

    # main(): exit codes and output
    def run_main(self, *dirs):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = plugin.main(["validate-plugin.py", *dirs])
        return rc, buf.getvalue()

    def test_main_usage(self):
        rc, out = self.run_main()
        self.assertEqual(rc, 2)
        self.assertIn("Usage: validate-plugin.py", out)

    def test_main_clean(self):
        d = self.make()
        rc, out = self.run_main(d)
        self.assertEqual(rc, 0)
        self.assertIn(f"  ok {d}", out)

    def test_main_warning_only_exits_zero(self):
        d = self.make(requires=["x"])
        rc, out = self.run_main(d)
        self.assertEqual(rc, 0)
        self.assertIn("warning", out)
        self.assertNotIn("  ok ", out)

    def test_main_failure_exits_one_and_checks_every_dir(self):
        good = self.make()
        bad = os.path.join(self.tmp, "empty")
        os.makedirs(bad)
        rc, out = self.run_main(bad, good)
        self.assertEqual(rc, 1)
        self.assertIn(f"  x {bad}: no plugin.json", out)
        self.assertIn(f"  ok {good}", out)


# ----------------------------------------------------------------- validate-theme

def good_theme():
    path = os.path.join(ROOT, "templates", "dux-theme", "theme.json")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


class ThemeCase(TmpDirCase):
    def check(self, t):
        path = self.write("theme.json", json.dumps(t))
        return theme.check(path)

    def assertFinding(self, errs, needle):
        self.assertTrue(any(needle in e for e in errs), f"{needle!r} not in {errs}")

    def test_template_theme_is_clean(self):
        self.assertEqual(self.check(good_theme()), [])

    def test_unreadable_and_invalid_files(self):
        missing = os.path.join(self.tmp, "nope.json")
        self.assertEqual(len(theme.check(missing)), 1)
        self.assertTrue(theme.check(missing)[0].startswith(missing + ": "))
        bad = self.write("bad.json", "{oops")
        self.assertEqual(len(theme.check(bad)), 1)

    def test_id_rules(self):
        for bad in ("Upper", "1abc", "my-theme", "", None):
            with self.subTest(id=bad):
                t = good_theme()
                t["id"] = bad
                self.assertFinding(self.check(t), "id must be camelCase starting lowercase")

    def test_text_fields_must_be_non_empty_strings(self):
        for k in ("name", "author", "description"):
            for bad in ("", 5):
                with self.subTest(field=k, value=bad):
                    t = good_theme()
                    t[k] = bad
                    self.assertFinding(self.check(t), f"{k} must be a non-empty string")
            with self.subTest(field=k, value="deleted"):
                t = good_theme()
                del t[k]
                self.assertFinding(self.check(t), f"{k} must be a non-empty string")

    def test_version_must_be_x_y_z(self):
        for bad in ("1.0", "1.0.0-rc1", "v1.0.0"):
            with self.subTest(version=bad):
                t = good_theme()
                t["version"] = bad
                self.assertFinding(self.check(t), "version must be X.Y.Z")

    def test_missing_variant(self):
        for mode in ("dark", "light"):
            with self.subTest(mode=mode):
                t = good_theme()
                del t[mode]
                self.assertFinding(self.check(t), f"missing '{mode}' variant")

    def test_non_object_variant(self):
        t = good_theme()
        t["dark"] = ["#000000"]
        self.assertFinding(self.check(t), "missing 'dark' variant")

    def test_color_count_is_nineteen(self):
        self.assertEqual(len(theme.COLORS), 19)
        self.assertEqual(len(set(theme.COLORS)), 19)

    def test_every_color_is_required_in_both_variants(self):
        for mode in ("dark", "light"):
            for c in theme.COLORS:
                with self.subTest(mode=mode, color=c):
                    t = good_theme()
                    del t[mode][c]
                    errs = self.check(t)
                    self.assertFinding(errs, f"{mode}.{c} missing")

    def test_hex_format(self):
        for bad in ("#fff", "ffffff", "#gggggg", "#12345678", 123, None):
            with self.subTest(value=bad):
                t = good_theme()
                t["dark"]["outline"] = bad
                self.assertFinding(self.check(t), "dark.outline must be a 6-digit hex color")

    def test_uppercase_hex_accepted(self):
        t = good_theme()
        t["light"]["outline"] = "#ABCDEF"
        self.assertEqual(self.check(t), [])

    def test_low_contrast_pairs_flagged(self):
        for fg, bg in theme.PAIRS:
            with self.subTest(pair=(fg, bg)):
                t = good_theme()
                t["dark"][fg] = "#777777"
                t["dark"][bg] = "#808080"
                errs = self.check(t)
                self.assertFinding(errs, f"dark: contrast {fg} on {bg}")
                self.assertFinding(errs, "(< 4.5)")

    def test_contrast_is_checked_per_variant(self):
        t = good_theme()
        t["light"]["surfaceText"] = t["light"]["surface"]
        errs = self.check(t)
        self.assertFinding(errs, "light: contrast surfaceText on surface is 1.0:1")
        self.assertFalse(any(e.find("dark: contrast") >= 0 for e in errs))

    def test_contrast_threshold_is_inclusive_at_4_5(self):
        # #767676 on white is the classic AA boundary (4.54:1); #777777 is 4.48:1.
        t = good_theme()
        t["light"]["surface"] = "#ffffff"
        t["light"]["surfaceText"] = "#767676"
        self.assertEqual(self.check(t), [])
        t["light"]["surfaceText"] = "#777777"
        self.assertFinding(self.check(t), "light: contrast surfaceText on surface is 4.5:1 (< 4.5)")

    def test_contrast_skipped_when_a_color_is_malformed(self):
        t = good_theme()
        t["dark"]["surfaceText"] = "red"
        errs = self.check(t)
        self.assertFinding(errs, "dark.surfaceText must be a 6-digit hex color")
        self.assertFalse(any("contrast" in e for e in errs))

    def test_ratio_known_values(self):
        self.assertAlmostEqual(theme.ratio("#000000", "#ffffff"), 21.0, places=6)
        self.assertAlmostEqual(theme.ratio("#ffffff", "#ffffff"), 1.0, places=6)
        self.assertAlmostEqual(theme.ratio("#ffffff", "#000000"), theme.ratio("#000000", "#ffffff"))

    def test_cli_exit_codes(self):
        good = self.write("good.json", json.dumps(good_theme()))
        t = good_theme()
        t["version"] = "x"
        bad = self.write("bad.json", json.dumps(t))
        script = os.path.join(SCRIPTS, "validate-theme.py")

        def run(*args):
            return subprocess.run([sys.executable, "-I", script, *args],
                                  capture_output=True, text=True, cwd=self.tmp)

        r = run(good)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, f"ok {good}"))
        r = run(bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("version must be X.Y.Z", r.stdout)
        r = run(good, bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn(f"ok {good}", r.stdout)
        r = run()
        self.assertEqual(r.returncode, 2)
        self.assertIn("Usage:", r.stdout)


# ------------------------------------------------------------------ validate-docs

GOOD_SKILL = ("---\nname: {name}\ndescription: Use when you need {name}.\n---\nbody\n")
GOOD_AUDIT = ("# Audit\n\n**Source**: https://example.org/x\n\nSee `main.qml:12` for it.\n")


class DocsCase(TmpDirCase):
    """validate-docs.py resolves ROOT from its own location and runs at import, so
    each case copies the script into a throwaway tree and runs it there."""

    def setUp(self):
        super().setUp()
        self.write("scripts/.keep", "")
        shutil.copy(os.path.join(SCRIPTS, "validate-docs.py"),
                    os.path.join(self.tmp, "scripts", "validate-docs.py"))
        self.write("SKILL.md", "---\nname: root\ndescription: Use when routing.\n---\nrouter\n")
        self.write("skills/alpha/SKILL.md", GOOD_SKILL.format(name="alpha"))
        self.write("audits/TEMPLATE.md", "# template\n")
        self.write("audits/one.md", GOOD_AUDIT)

    def run_docs(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(self.tmp, "scripts", "validate-docs.py")],
                           capture_output=True, text=True)
        return r.returncode, r.stdout

    def assertOnly(self, out, needle):
        findings = [ln for ln in out.splitlines() if ln.startswith("x ")]
        self.assertEqual(len(findings), 1, out)
        self.assertIn(needle, findings[0])

    def test_clean_tree(self):
        rc, out = self.run_docs()
        self.assertEqual((rc, out.strip()), (0, "validate-docs: clean"))

    def test_this_repository_validates(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "validate-docs.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_skill_without_frontmatter(self):
        self.write("skills/alpha/SKILL.md", "no frontmatter\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "skills/alpha/SKILL.md: missing frontmatter")

    def test_skill_name_must_match_directory(self):
        self.write("skills/alpha/SKILL.md", GOOD_SKILL.format(name="beta"))
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "name 'beta' != directory 'alpha'")

    def test_skill_description_needs_trigger(self):
        self.write("skills/alpha/SKILL.md", "---\nname: alpha\ndescription: Does things.\n---\nx\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "description needs a trigger")

    def test_both_trigger_spellings_accepted(self):
        for phrase in ("Use when x", "Use to x"):
            with self.subTest(phrase=phrase):
                self.write("skills/alpha/SKILL.md", f"---\nname: alpha\ndescription: {phrase}.\n---\nx\n")
                self.assertEqual(self.run_docs()[0], 0)

    def test_multiline_description_is_joined(self):
        self.write("skills/alpha/SKILL.md",
                   "---\nname: alpha\ndescription: Does things\n  and more. Use when needed.\n---\nx\n")
        self.assertEqual(self.run_docs()[0], 0)

    def test_skill_length_limit(self):
        body = "line\n" * 140  # 4 frontmatter lines + 140 = 144 > 140
        self.write("skills/alpha/SKILL.md", GOOD_SKILL.format(name="alpha") + body)
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "lines (> 140); split or trim")

    def test_skill_at_exactly_140_lines_passes(self):
        text = GOOD_SKILL.format(name="alpha") + "line\n" * (140 - 5)
        self.assertEqual(len(text.splitlines()), 140)
        self.write("skills/alpha/SKILL.md", text)
        self.assertEqual(self.run_docs()[0], 0)

    def test_root_skill_needs_frontmatter(self):
        self.write("SKILL.md", "router without frontmatter\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "SKILL.md: missing frontmatter")

    def test_root_skill_stays_a_router(self):
        self.write("SKILL.md", "---\nname: root\ndescription: Use when x.\n---\n" + "row\n" * 80)
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "router must stay <= 80 lines")

    def test_broken_relative_link(self):
        self.write("README.md", "[gone](missing.md)\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "README.md: broken link -> missing.md")

    def test_link_with_anchor_resolves_the_file_part(self):
        self.write("README.md", "[ok](audits/one.md#top) [bad](nope.md#top)\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "broken link -> nope.md#top")

    def test_links_resolve_relative_to_the_file(self):
        self.write("audits/two.md", GOOD_AUDIT + "[up](../SKILL.md) [bad](SKILL.md)\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "audits/two.md: broken link -> SKILL.md")

    def test_skipped_link_kinds(self):
        self.write("README.md",
                   "[a](https://x.org) [b](http://x.org) [c](mailto:a@b.c) [d](#frag)\n"
                   "```\n[fenced](missing.md)\n```\n")
        self.assertEqual(self.run_docs()[0], 0)

    def test_node_modules_and_git_markdown_ignored(self):
        self.write("node_modules/pkg/README.md", "[x](missing.md)\n")
        self.write(".git/notes.md", "[x](missing.md)\n")
        self.assertEqual(self.run_docs()[0], 0)

    def test_audit_needs_source_url(self):
        self.write("audits/one.md", "# Audit\n\nSee `main.qml:12`.\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "audits/one.md: missing **Source**: <url> header")

    def test_audit_source_without_url_is_rejected(self):
        self.write("audits/one.md", "**Source**: somewhere\n`main.qml:12`\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "missing **Source**")

    def test_audit_needs_file_line_citation(self):
        self.write("audits/one.md", "**Source**: https://example.org/x\nno citations\n")
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertOnly(out, "audits/one.md: no file:line citations")

    def test_audit_template_and_readme_are_exempt(self):
        self.write("audits/TEMPLATE.md", "empty\n")
        self.write("audits/README.md", "empty\n")
        self.assertEqual(self.run_docs()[0], 0)

    def test_findings_are_counted(self):
        self.write("audits/one.md", "nothing\n")  # two findings
        self.write("README.md", "[gone](missing.md)\n")  # one more
        rc, out = self.run_docs()
        self.assertEqual(rc, 1)
        self.assertIn("validate-docs: 3 finding(s)", out)


if __name__ == "__main__":
    unittest.main()
