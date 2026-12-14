#!/bin/bash
# test-lint.sh — every lint-app.sh rule has a bad fixture (must be flagged, with the
# expected file:rule in the output) and a good fixture (must be clean).
#   scripts/test-lint.sh        exit 1 on the first mismatch (used by CI)
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
L=scripts/lint-app.sh
F=scripts/fixtures
bad=0

expect_clean() { # <fixture> [lint args]
  local d="$1"; shift
  if "$L" "$@" "$F/$d" >/dev/null; then echo "ok   good $d"; else echo "FAIL good $d was flagged"; "$L" "$@" "$F/$d" | grep ' x '; bad=1; fi
}
expect_flag() { # <fixture> <ere that must appear in output> <label> [lint args]
  local d="$1" re="$2" label="$3"; shift 3
  local out
  out=$("$L" "$@" "$F/$d"); local rc=$?
  if [ "$rc" = 1 ] && grep -qE -- "$re" <<<"$out"; then echo "ok   bad  $d: $label"; else echo "FAIL bad  $d: $label (rc=$rc, pattern: $re)"; bad=1; fi
}
expect_absent() { # <fixture> <ere that must NOT appear> <label>
  local d="$1" re="$2" label="$3"
  if "$L" "$F/$d" | grep -qE -- "$re"; then echo "FAIL $d: $label"; bad=1; else echo "ok   $d: $label"; fi
}

# existing literal-spacing fixtures
expect_flag bad-qml-literals 'Main\.qml:[0-9]+:.*radius: 12' 'spacing/radius literals'
expect_clean good-qml-tokens

# QML rules now run for standalone apps (no plugin.json)
expect_flag bad-qml-app 'kind: qml-app' 'kind detection'
expect_flag bad-qml-app 'x \./DankUse\.qml:[0-9]+' 'Dank* shim used'
expect_flag bad-qml-app 'own copy of a deprecated shim: \./DankButton\.qml' 'Dank* shim file'
expect_flag bad-qml-app 'x \./FontLiteral\.qml:[0-9]+' 'font.pixelSize literal'
expect_flag bad-qml-app 'x \./Untranslated\.qml:[0-9]+' 'untranslated text'
expect_flag bad-qml-app 'x \./MultiProp\.qml:3:.*width: 96; height: 96' 'multi-property line'
expect_flag bad-qml-app 'x \./MultiProp\.qml:4:.*implicitWidth' 'implicitWidth literal'
expect_flag bad-qml-app 'x \./NamedColor\.qml:3:.*"white"' 'named colour'
expect_flag bad-qml-app 'x \./NamedColor\.qml:4:.*#ff0000' 'hex colour'
expect_flag bad-qml-app 'no reduceMotion/motionMs gate' 'animation without reduce-motion gate'
expect_flag bad-qml-app 'missing StartupWMClass=' 'desktop file without StartupWMClass'
expect_flag bad-qml-app 'toplevel app: layer-shell not applicable' 'layer-shell wording'
expect_absent bad-qml-app 'x \./Theme\.qml' 'token file Theme.qml is not flagged'
expect_clean good-qml-app

# hex hits: total count, capped examples, --all shows all
expect_flag bad-qml-manyhex '12 hit\(s\), showing 10' 'per-rule count + cap'
expect_flag bad-qml-manyhex 'Hex12\.qml' 'all hits with --all' --all
expect_absent bad-qml-manyhex 'x \./Theme\.qml' 'token file not in hex hits'

# Flatpak
expect_flag bad-flatpak 'x .*--device=all' 'flatpak --device=all'
expect_flag bad-flatpak 'x .*org\.freedesktop\.Flatpak' 'flatpak talk-name Flatpak'
expect_clean good-flatpak

# plugins keep working: shell plugin template is clean
if "$L" templates/dms-widget-plugin >/dev/null; then echo "ok   good templates/dms-widget-plugin"; else echo "FAIL plugin template flagged"; bad=1; fi

# check-icons.sh: multi-line DIcon blocks, .js-only names, bad directory
CI=scripts/check-icons.sh
out=$("$CI" "$F/bad-icons"); rc=$?
if [ "$rc" = 1 ] && grep -qE "unknown Material Symbol 'bogus_multiline' \(.*Multi\.qml:[0-9]+:" <<<"$out"; then echo "ok   bad  bad-icons: multi-line DIcon block"; else echo "FAIL bad  bad-icons: multi-line DIcon block (rc=$rc)"; bad=1; fi
if grep -qE "unknown Material Symbol 'bogus_js_only'" <<<"$out"; then echo "ok   bad  bad-icons: .js-only icon name"; else echo "FAIL bad  bad-icons: .js-only icon name"; bad=1; fi
if "$CI" "$F/good-icons" >/dev/null; then echo "ok   good good-icons"; else echo "FAIL good good-icons was flagged"; "$CI" "$F/good-icons"; bad=1; fi
"$CI" "$F/no-such-dir" >/dev/null 2>&1; rc=$?
if [ "$rc" = 2 ]; then echo "ok   check-icons.sh: missing dir exits 2"; else echo "FAIL check-icons.sh: missing dir exits $rc, want 2"; bad=1; fi

exit $bad
