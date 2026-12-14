---
name: dux-audit
description: Audit a GUI app or Dux shell plugin for Dux-nativeness (on the niri compositor) across 11 categories (identity, sizing, decorations, theming, portals, keyboard, tray, layer-shell, IPC, packaging, shell conventions), report violations, fix in priority order. Use when asked to audit, review, polish or "make niri-friendly" an app or plugin, or before releasing one.
---

# Skill: Dux audit and fix loop

Budget: read only the rows you run. Quick pass first: `scripts/lint-app.sh <dir>` (then `scripts/validate-plugin.py`, `scripts/check-icons.sh` for plugins).

## Step 0 - classify
`plugin.json` present => shell plugin (QML). `PanelWindow`/layer-shell code => shell piece / layer client. Else regular app (GTK/Qt/QML/Rust); a QML app with no plugin.json is a `qml-app` (lint runs the QML rules; installers/kiosks: skills/standalone-quickshell-apps).

## Step 1 - categories
| # | Category | Look for | Reference |
|---|----------|----------|-----------|
| 1 | Identity | reverse-DNS app-id == desktop basename; Icon; StartupWMClass (Quickshell apps) | components/desktop-entry.md |
| 2 | Sizing | min size <= ~480x300; layout survives 1/3-monitor width; no fixed geometry/position calls | tokens/spacing-type-radius.md |
| 3 | Decorations | no fake title bars, no minimize reliance, corners square when tiled | skills/decorations-csd-ssd |
| 4 | Theming | named colors/Theme tokens only; portal color-scheme; works light+dark; recolors live | skills/theming-matugen, tokens/color-roles.md |
| 5 | Portals/services | file dialogs via portal; notifications freedesktop; global shortcuts via portal; polkit | skills/portals-integration |
| 6 | Keyboard | no Super/Mod chords; Escape closes transient UI; shortcuts documented; focus returns on close | skills/dux-native-ness |
| 7 | Tray | usable with no tray; no hidden-only state | components/ + dux-native-ness |
| 8 | Layer-shell | namespace, right layer, keyboard mode, fullscreen behaviour, per-output surfaces, fallback | skills/layer-shell-surfaces |
| 9 | niri integration | uses IPC/event stream not polling; probes features; no hard niri-version assumption | skills/niri-ipc-integration |
| 10 | Packaging | Flatpak finish-args minimal, no bare x11, no GDK_BACKEND; metainfo valid | skills/packaging |
| 11 | Shell conventions (plugins) | `Theme.*`, `I18n.trFor`, D* widgets, both pills, idle cost, manifest valid | skills/dux-plugin-authoring |

## Step 2 - report (one section per category)
```
## 3. Decorations - 1 violation (major)
| Severity | Location | Issue | Fix |
| major | src/win.cpp:41 | FramelessWindowHint draws fake bar under SSD | drop flag; use stock frame |
```
Severity: **critical** = unusable (no window/identity, X11-only, lost focus), **major** = clearly non-native, **minor** = polish.

## Step 3 - fix order
1 identity, 8 layer-shell, 5 portals, 3 decorations, 2 sizing, 4 theming, 6/7, 10/11, 9. One commit per category.
Re-run the lint after each; the category's grep must be empty.

## Pattern-harvest audits
For documenting a real artifact in this repo use `audits/TEMPLATE.md`.
