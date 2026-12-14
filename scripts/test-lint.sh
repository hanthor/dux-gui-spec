#!/bin/bash
# test-lint.sh — every lint-app.sh rule has a bad fixture (must be flagged, with the
# expected file:rule in the output) and a good fixture (must be clean). It also covers the
# check-icons.sh, counts.sh and gen-index.sh helpers against throwaway trees.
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

# --- helper scripts: check-icons.sh, counts.sh, gen-index.sh -------------------
# Each runs against a throwaway tree under mktemp so the real README/INDEX are never touched.
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
check() { # <label> <rc expected> <rc got (pass "$rc")> [ere that must appear in $out] [ere that must NOT appear]
  local label="$1" want="$2" got="$3" re="${4:-}" no="${5:-}"
  if [ "$want" != "$got" ]; then echo "FAIL $label (rc=$got, want $want): $out"; bad=1
  elif [ -n "$re" ] && ! grep -qE -- "$re" <<<"$out"; then echo "FAIL $label (missing /$re/): $out"; bad=1
  elif [ -n "$no" ] && grep -qE -- "$no" <<<"$out"; then echo "FAIL $label (unexpected /$no/): $out"; bad=1
  else echo "ok   $label"; fi
}

# check-icons.sh: known names pass; unknown names in icon bindings are reported; non-icon
# `name:` values and non-material prefixes are skipped.
I=scripts/check-icons.sh
mkdir -p "$T/icons-good" "$T/icons-bad"
cat > "$T/icons-good/Good.qml" <<'EOT'
Item {
  DIcon { name: "home" }
  Foo { pillIcon: "settings" }
  Foo { icon: "material:search" }
  Foo { icon: "unicode:not_a_glyph" }
  Foo { name: "not_an_icon_name" }
}
EOT
cat > "$T/icons-bad/Bad.qml" <<'EOT'
Item {
  DIcon { name: "no_such_glyph_x" }
  Foo { icon: "material:bogus_two" }
  Foo { iconName: "bogus_three" }
  Foo { icon: "home" }
}
EOT
out=$("$I" "$T/icons-good"); rc=$?; check "check-icons: known names, skipped prefixes and non-icon name: are clean" 0 "$rc" 'ok \(icon names\)'
out=$("$I" "$T/icons-bad"); rc=$?; check "check-icons: unknown names are reported with file:line" 1 "$rc" "x unknown Material Symbol 'no_such_glyph_x' \(.*Bad\.qml:2:"
check "check-icons: material: prefix is stripped before lookup" 1 "$rc" "Symbol 'bogus_two'"
check "check-icons: iconName binding is checked" 1 "$rc" "Symbol 'bogus_three'"
check "check-icons: a known name is not reported" 1 "$rc" "." "Symbol 'home'"
# the list is resolved relative to the script, so a tree without it must fail loudly (rc 2)
mkdir -p "$T/nolist/scripts"; cp "$I" "$T/nolist/scripts/"
out=$("$T/nolist/scripts/check-icons.sh" "$T/icons-good" 2>&1); rc=$?; check "check-icons: missing symbol list exits 2" 2 "$rc" 'missing .*material-symbols-names\.txt'

# counts.sh: key=value output, --check detects a stale block, --write fixes only the block.
mkdir -p "$T/counts/scripts" "$T/counts/skills/a" "$T/counts/skills/b" "$T/counts/components" "$T/counts/tokens" \
  "$T/counts/reference/core-apps" "$T/counts/audits" "$T/counts/templates/t1"
cp scripts/counts.sh "$T/counts/scripts/"
touch "$T/counts/skills/a/SKILL.md" "$T/counts/skills/b/SKILL.md" "$T/counts/components/one.md" "$T/counts/components/two.md" \
  "$T/counts/tokens/tok.md" "$T/counts/reference/core-apps/app.md" "$T/counts/reference/ref.txt" \
  "$T/counts/audits/one.md" "$T/counts/audits/TEMPLATE.md" "$T/counts/audits/README.md"
printf 'before\n<!-- counts:start (old) -->\nstale\n<!-- counts:end -->\nafter\n' > "$T/counts/README.md"
C="$T/counts/scripts/counts.sh"
out=$("$C"); rc=$?; check "counts: prints skill count" 0 "$rc" '^skills=2$'
check "counts: audits exclude TEMPLATE.md and README.md" 0 "$rc" '^audits=1$'
check "counts: components, templates and scripts are counted" 0 "$rc" '^components=2$'
check "counts: templates counted" 0 "$rc" '^templates=1$'
check "counts: scripts counted" 0 "$rc" '^scripts=1$'
out=$("$C" --check 2>&1); rc=$?; check "counts: --check flags a stale README block" 1 "$rc" 'stale'
out=$("$C" --write); rc=$?; check "counts: --write succeeds" 0 "$rc" 'counts block updated'
out=$("$C" --check); rc=$?; check "counts: --check passes after --write" 0 "$rc" 'up to date'
if [ "$(sed -n 1p "$T/counts/README.md")" = before ] && [ "$(tail -n1 "$T/counts/README.md")" = after ] \
   && grep -q '| Pattern skills (`skills/\*/SKILL.md`) | 2 |' "$T/counts/README.md"; then echo "ok   counts: --write keeps text outside the block"; else echo "FAIL counts: --write damaged README"; bad=1; fi

# gen-index.sh: lists the tree, --check detects drift, --write repairs it.
X="$T/index"
mkdir -p "$X/scripts" "$X/skills/alpha" "$X/skills/beta" "$X/tokens" "$X/components" "$X/reference/core-apps" "$X/audits" "$X/templates/tmpl"
cp scripts/gen-index.sh "$X/scripts/"; touch "$X/scripts/x.py"
printf -- '---\ndescription: Does things. Use when you need a | pipe\n---\n' > "$X/skills/alpha/SKILL.md"
printf -- '---\ndescription: Helper. Use to do beta work\n---\n' > "$X/skills/beta/SKILL.md"
printf '# Colour tokens\n' > "$X/tokens/color.md"; printf 'no heading here\n' > "$X/components/button.md"
printf '# App page\n' > "$X/reference/core-apps/app.md"; printf '# Real audit\n' > "$X/audits/real.md"; printf '# Skip me\n' > "$X/audits/TEMPLATE.md"
G="$X/scripts/gen-index.sh"
out=$(cd "$X" && scripts/gen-index.sh); rc=$?; check "gen-index: default prints the index" 0 "$rc" 'skills/alpha/SKILL\.md\) \| you need a \\\| pipe \|' 'TEMPLATE'
check "gen-index: 'Use to' phrasing is accepted" 0 "$rc" '\[beta\].*\| do beta work \|'
check "gen-index: heading-less file falls back to its basename" 0 "$rc" 'components/button\.md\) - button\.md'
check "gen-index: templates are listed" 0 "$rc" '\[templates/tmpl/\]\(templates/tmpl/\)'
check "gen-index: scripts are listed" 0 "$rc" '\[scripts/gen-index\.sh\]'
out=$(cd "$X" && echo old > INDEX.md && scripts/gen-index.sh --check 2>&1); rc=$?; check "gen-index: --check flags a stale INDEX.md" 1 "$rc" 'stale'
out=$(cd "$X" && scripts/gen-index.sh --write); rc=$?; check "gen-index: --write succeeds" 0 "$rc" 'INDEX.md written'
out=$(cd "$X" && scripts/gen-index.sh --check); rc=$?; check "gen-index: --check passes after --write" 0 "$rc" 'up to date'
mkdir -p "$X/skills/gamma"; printf -- '---\ndescription: Use when new\n---\n' > "$X/skills/gamma/SKILL.md"
out=$(cd "$X" && scripts/gen-index.sh --check 2>&1); rc=$?; check "gen-index: a new skill makes --check fail" 1 "$rc" 'stale'

exit $bad
