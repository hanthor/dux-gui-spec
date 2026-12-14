#!/bin/bash
# lint-app.sh — automatable niri-nativeness checks for a shell plugin or a
# regular GUI app (GTK / Qt / QML / Rust). The rest needs skills/dux-audit.
#
# Usage: scripts/lint-app.sh [path-to-source]   (default: .)
# Exit:  0 = clean, 1 = findings. Findings are heuristics: read the line.
set -uo pipefail

TARGET="${1:-.}"
SPEC_DIR="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
section() { printf '\n== %s ==\n' "$1"; }
finding() { fail=1; printf '  x %s\n' "$1"; }

[ -d "$TARGET" ] || { echo "not a directory: $TARGET" >&2; exit 2; }
cd "$TARGET" || exit 2

EXCL=(--exclude-dir=build --exclude-dir=_build --exclude-dir=target --exclude-dir=.git
      --exclude-dir=node_modules --exclude-dir=vendor --exclude-dir=translations --exclude-dir=po
      --exclude-dir=test --exclude-dir=tests --exclude-dir=testdata)

# hits <regex> <advice> <max> [grep --include args...]
hits() {
  local re="$1" advice="$2" max="$3"; shift 3
  local out
  out=$(grep -rnE "${EXCL[@]}" "$@" -e "$re" . 2>/dev/null | cut -c1-180 || true)
  if [ -n "$out" ]; then
    fail=1
    echo "$out" | head -"$max" | sed 's/^/  x /'
    echo "      -> $advice"
  else
    echo "  ok"
  fi
}

SRC_INC=(--include='*.c' --include='*.h' --include='*.cpp' --include='*.cc' --include='*.hpp'
         --include='*.vala' --include='*.py' --include='*.rs' --include='*.js' --include='*.go' --include='*.qml')


# qml_literals: core apps use Theme/Metrics tokens for spacing, radius, margins, padding and icon size:
# 0 literals vs ~900 token uses across bar, dock, control center, notifications, launcher, OSD, lock, settings, Dux Files
# (reference/core-app-conventions.md). Literal 0 is fine. Only unquoted bare integers on the whole value are flagged.
qml_literals() {
  section "Hardcoded spacing/radius/size (use Theme.spacing*/cornerRadius*/iconSize*)"
  hits '^\s*(spacing|radius|[a-zA-Z]*[mM]argin|[a-zA-Z]*[pP]adding|anchors\.margins|size|iconSize)\s*:\s*[1-9][0-9]*\s*(//.*)?$' \
       'use Theme.spacingXS..XL, Theme.cornerRadius*, Theme.iconSize*; surface-specific sizes belong in one Metrics singleton (reference/core-app-conventions.md)' 10 --include='*.qml'
}

kind=""
[ -f plugin.json ] && kind="shell-plugin"
[ -z "$kind" ] && find . -name plugin.json -not -path '*/.git/*' -print -quit | grep -q . && kind="shell-plugin-tree"
echo "target: $(pwd)  kind: ${kind:-app}"

if [ "$kind" = shell-plugin ] || [ "$kind" = shell-plugin-tree ]; then
  section "plugin manifest"
  if [ "$kind" = shell-plugin ]; then
    python3 -I "$SPEC_DIR/scripts/validate-plugin.py" . || fail=1
  else
    while IFS= read -r d; do
      python3 -I "$SPEC_DIR/scripts/validate-plugin.py" "$(dirname "$d")" || fail=1
    done < <(find . -name plugin.json -not -path '*/.git/*')
  fi

  section "QML syntax (qmlformat parse)"
  QMLFMT=$(command -v qmlformat || ls /usr/lib/qt6/bin/qmlformat 2>/dev/null || true)
  if [ -n "$QMLFMT" ]; then
    bad=0
    while IFS= read -r q; do
      "$QMLFMT" "$q" >/dev/null 2>&1 || { finding "does not parse: $q"; bad=1; }
    done < <(find . -name '*.qml' -not -path '*/.git/*')
    [ "$bad" = 0 ] && echo "  ok"
  else
    echo "  (qmlformat not installed - skipped)"
  fi

  section "Hardcoded colors (use Theme.* tokens)"
  hits '(color|border\.color|Color)\s*:\s*"#[0-9a-fA-F]{3,8}"|Qt\.rgba\(\s*[0-9.]+\s*,' \
       'use Theme.* roles (tokens/color-roles.md); user themes and matugen recolor Theme only' 10 --include='*.qml'

  section "Hardcoded font/icon sizes (use Theme.fontSize*/iconSize*)"
  hits 'font\.pixelSize\s*:\s*[0-9]+' 'use Theme.fontSizeSmall/Medium/Large (scaled by the user font scale)' 10 --include='*.qml'

  qml_literals

  section "Deprecated Dank* widgets"
  hits '^\s*Dank(Icon|Button|Slider|Toggle|TextField|ListView|GridView|Flickable|Dropdown)\s*\{' \
       'qs.DCommon.Widgets D* names (DIcon, DButton, ...); Dank* are deprecated shims upstream' 10 --include='*.qml'

  section "Browser/JS globals that do not exist in QML runtime"
  hits 'globalThis\.clipboard|navigator\.clipboard|\bwindow\.localStorage\b|\bfetch\(' \
       'use Quickshell.execDetached(["dms","cl","copy",...]) / Proc.runCommand / FileView' 10 --include='*.qml'

  section "Untranslated user-visible text"
  hits '^\s*(text|headerText|detailsText|label|description|placeholderText)\s*:\s*"[A-Za-z][^"]*"' \
       'wrap in I18n.trFor("<pluginId>", "...") (plugins) or I18n.tr (shell core)' 10 --include='*.qml'

  section "Icon names"
  bash "$SPEC_DIR/scripts/check-icons.sh" . | sed 's/^/  /' || fail=1
else
  section "Desktop entry / app-id"
  mapfile -t desk < <(find . \( -name '*.desktop' -o -name '*.desktop.in' -o -name '*.desktop.in.in' \) -not -path '*/build/*' -not -path '*/target/*' -not -path '*/.git/*' -not -path '*/test*/*' | head -5)
  if [ "${#desk[@]}" = 0 ]; then
    if grep -rqE "${EXCL[@]}" 'init_layer_shell|gtk_layer_init_for_window|WlrLayershell|PanelWindow' "${SRC_INC[@]}" . 2>/dev/null; then
      echo "  (no .desktop file; acceptable for a pure layer-shell client, which is matched by namespace)"
    else
      finding "no .desktop file: niri window rules, launchers and portals key on app-id == desktop file basename"
    fi
  else
    for d in "${desk[@]}"; do
      echo "  found $d"
      grep -q '^Icon=' "$d" || finding "missing Icon= in: $d"
    done
  fi
  hits '(application_id|application-id|setDesktopFileName)\s*[(:=]?\s*\(?"[a-z0-9_-]+"' \
       'app-id should be reverse-DNS (org.example.App), not a bare word: window-rule matches must be unambiguous' 5 "${SRC_INC[@]}"

  section "X11 / window-position assumptions (ignored or broken on Wayland)"
  hits 'GDK_BACKEND\s*[=,]\s*"?x11|QT_QPA_PLATFORM\s*[=,]\s*"?xcb|gdk_x11_|GDK_IS_X11|XOpenDisplay|xdotool|wmctrl|\bxprop\b|XGetWindowProperty|_NET_WM_' \
       'do not force X11; niri has no global coordinates or X properties (xwayland-satellite is a fallback)' 12 "${SRC_INC[@]}" --include='*.sh' --include='*.desktop' --include='*.service'
  hits 'gtk_window_move\(|\.move\(\s*[0-9-]+\s*,\s*[0-9-]+\s*\)|setGeometry\(\s*[0-9-]+\s*,|window\.move\(' \
       'clients cannot position top-levels on Wayland; use window rules (open-floating, floating position) or layer-shell margins' 8 "${SRC_INC[@]}"

  section "Tray assumptions"
  hits 'QSystemTrayIcon|gtk_status_icon|GtkStatusIcon|AppIndicator|appindicator|StatusNotifierItem|trayicon|tray_icon|tray-icon' \
       'niri ships no tray: the app must be fully usable with no tray (close-to-tray without a visible fallback loses the window)' 8 "${SRC_INC[@]}" --include='*.toml' --include='*.json'

  section "Custom client-side decorations"
  hits 'setWindowFlags\([^)]*FramelessWindowHint|Qt::FramelessWindowHint|gtk_window_set_decorated\(\s*[a-zA-Z_]+\s*,\s*FALSE|set_decorated\(\s*(false|False)' \
       'respect xdg-decoration: do not draw fake titlebars when the compositor offers SSD (skills/decorations-csd-ssd)' 8 "${SRC_INC[@]}"

  section "Hardcoded colors (follow platform palette / color-scheme)"
  # @define-color lines are palette definitions (allowed); only raw uses are findings.
  hits '^[^@]*(#[0-9a-fA-F]{6}\b|rgba?\(\s*[0-9]+)' \
       'use @define-color named colors / palette roles so matugen (gtk dank-colors.css, qt6ct, kcolorscheme) can recolor' 8 --include='*.css' --include='*.blp' --include='*.ui' --include='*.qss' --include='*.qml'

  if find . -name '*.qml' -not -path '*/.git/*' -not -path '*/build/*' -print -quit | grep -q .; then qml_literals; fi

  section "Layer-shell clients: namespace + layer"
  ls_users=$(grep -rlE "${EXCL[@]}" 'init_layer_shell|gtk_layer_init_for_window|LayerShell|WlrLayershell|layer_shell|PanelWindow' "${SRC_INC[@]}" . 2>/dev/null | head -50)
  if [ -z "$ls_users" ]; then
    echo "  (not a layer-shell client)"
  else
    grep -rqE "${EXCL[@]}" 'set_namespace|gtk_layer_set_namespace|namespace\s*[:=(]' "${SRC_INC[@]}" . ||
      finding "layer-shell used but no namespace set anywhere (niri layer-rule match namespace=... cannot target it)"
    while IFS= read -r f; do
      echo "  uses layer-shell: $f"
      grep -nE 'KeyboardMode::Exclusive|KEYBOARD_MODE_EXCLUSIVE|WlrKeyboardFocus\.Exclusive' "$f" |
        sed "s|^|  ! $f:|" | cut -c1-160
    done < <(echo "$ls_users" | head -10)
  fi

  section "Flatpak manifest (if any)"
  mapfile -t mf < <(grep -rlE "${EXCL[@]}" --include='*.yml' --include='*.yaml' --include='*.json' '^\s*"?finish-args"?\s*:' . 2>/dev/null | head -3)
  if [ "${#mf[@]}" = 0 ]; then
    echo "  (none)"
  else
    for f in "${mf[@]}"; do
      grep -nE -- '--socket=x11\b' "$f" | grep -v fallback | sed "s|^|  x $f:|" | grep . && fail=1
      grep -nE -- '--socket=wayland' "$f" >/dev/null || finding "$f: no --socket=wayland"
      grep -nE -- '--filesystem=(home|host)\b' "$f" | sed "s|^|  ! $f:|"
      grep -nE -- '--talk-name=org\.kde\.StatusNotifierWatcher' "$f" >/dev/null && echo "  note $f: tray access requested; make sure the app works without a tray"
    done
  fi
fi

echo
if [ "$fail" = 0 ]; then
  echo "lint-app: clean. Deeper pass: skills/dux-audit/SKILL.md"
else
  echo "lint-app: findings above (heuristics). Deeper pass: skills/dux-audit/SKILL.md"
fi
exit $fail
