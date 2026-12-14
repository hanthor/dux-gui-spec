#!/bin/bash
# check-icons.sh — verify Material Symbols names used in QML against the
# ligature list extracted from the font DCommon ships
# (reference/material-symbols-names.txt, 4284 names at extraction time).
#
# Checks `DIcon { name: "x" }`-style bindings: name:, icon:, pillIcon:,
# ccWidgetIcon:, iconName:, and launcher items' icon: "material:x".
# Names with a non-material prefix (e.g. "unicode:", "svg:") and dynamic
# expressions are skipped.
#
# Usage: scripts/check-icons.sh [dir]   Exit 0 clean, 1 unknown names, 2 bad dir.
set -uo pipefail
TARGET="${1:-.}"
[ -d "$TARGET" ] || { echo "no such dir $TARGET" >&2; exit 2; }
SPEC_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LIST="$SPEC_DIR/reference/material-symbols-names.txt"
[ -f "$LIST" ] || { echo "missing $LIST" >&2; exit 2; }

hits=$(grep -rhoE '(\bname|\bicon|pillIcon|ccWidgetIcon|iconName|startIcon|endIcon)\s*:\s*"(material:)?[a-z0-9_]+"' \
  --include='*.qml' --include='*.js' "$TARGET" 2>/dev/null |
  sed -E 's/.*:\s*"(material:)?([a-z0-9_]+)"/\2/' | sort -u)

bad=0
while IFS= read -r n; do
  [ -z "$n" ] && continue
  if ! grep -qxF "$n" "$LIST"; then
    # `name:` is also used for non-icon things; only flag when it appears
    # near an icon-ish context in at least one file.
    ctx=$(grep -rnE "(DIcon|Icon)\s*\{[^}]*name:\s*\"$n\"|(icon|pillIcon|ccWidgetIcon|iconName|startIcon|endIcon):\s*\"(material:)?$n\"" \
      --include='*.qml' --include='*.js' "$TARGET" 2>/dev/null | head -1)
    if [ -z "$ctx" ]; then
      # Multi-line `DIcon {` block: the opener and `name:` are on different lines.
      f=$(grep -rlPz "(DIcon|Icon)\s*\{[^}]*\bname:\s*\"$n\"" --include='*.qml' "$TARGET" 2>/dev/null | head -1)
      [ -n "$f" ] && ctx=$(grep -nE "\bname:\s*\"$n\"" "$f" | head -1 | sed "s|^|$f:|")
    fi
    if [ -n "$ctx" ]; then
      echo "  x unknown Material Symbol '$n' ($ctx)" | cut -c1-200
      bad=1
    fi
  fi
done <<< "$hits"
[ "$bad" = 0 ] && echo "  ok (icon names)"
exit $bad
