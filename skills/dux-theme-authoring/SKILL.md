---
name: dux-theme-authoring
description: Create, validate and publish Dux color themes (theme.json with dark and light variants), understand how themes relate to matugen and Theme.qml, and test them. Use when asked to make a Dux/DMS theme, port a palette (gruvbox, tokyo night, ...) to Dux, or fix a theme the registry rejects.
---

# Skill: Dux theme authoring

Primary sources: https://duxlabs.dev/docs/dms/custom-themes and https://duxlabs.dev/docs/contributing-registry (v2.1, fetched 2026-12-14).

## Format
A theme maps to matugen color keywords. Two shapes are accepted locally (docs): a `dark`+`light` pair of sets, or one set of
top-level keys; optional `name`, `matugen_type` per set (default `scheme-tonal-spot`). **Registry themes** require top-level
`id` (camelCase, lowercase start), `name`, `author`, `description`, `version` (X.Y.Z) and **both** `dark` and `light`, each with
19 six-digit hex colors:
`primary primaryText primaryContainer secondary surface surfaceText surfaceVariant surfaceVariantText surfaceTint background
backgroundText outline surfaceContainerLowest surfaceContainerLow surfaceContainer surfaceContainerHigh error warning info`
(`backgroundText`, `surfaceContainerLowest/Low` are not drawn by DMS itself but exported to matugen templates for external apps; still required).
`surfaceContainerHighest` is optional locally (falls back to High). Template: [../../templates/dux-theme/theme.json](../../templates/dux-theme/theme.json).

## Workflow
1. Copy the template; pick colors from a tonal palette (M3 roles: tokens/color-roles.md). Pairs must be readable: text-on-surface >= 4.5:1.
2. `python3 -I scripts/validate-theme.py theme.json` (rules above + contrast on 4 pairs).
3. Try locally: Settings > Theme & Colors > Custom > pick the file, or in `~/.config/dms/settings.json` (or `config.d/*.json`)
   `"currentThemeName": "custom"`, `"customThemeFile": "/path/theme.json"`. Edits to the active file apply live.
4. Check the downstream targets: toggle light/dark (`dms ipc call theme toggle`), open a GTK4 and a Qt app (theming-matugen), niri borders (`dms/colors.kdl`).
5. Publish: git repo with `themes/<theme-id>/theme.json` (users add via `dms registry add <name> <url>` or Settings > Plugins > Registries),
   or PR to the official registry (dux-registry-publishing).

## How a theme becomes UI
`Theme.qml` loads the set, derives containers/hover/pressed and the DMS elevation roles (`hostSurface`, `cardSurface`, ...),
and matugen templates reuse the same roles for GTK/Qt/terminals (audits/dms-theme-matugen.md). So a theme only needs the 19 inputs;
do not try to hard-code derived roles.

## Pitfalls
- 3-digit hex or `rgba()` fail validation. Missing `light` fails registry review even if you only use dark.
- Accent-only edits belong in user settings (custom accent), not a new theme.
- Contrast is checked by you; the registry asks for it ("test color contrast").
