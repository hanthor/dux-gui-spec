---
name: niri-window-rules
description: Writing niri window-rule and layer-rule blocks for an app (app-id/title matching, open-floating, column width, workspace/output, block-out-from, corner radius) and what the app must do to make rules work; includes how DMS generates and includes its own rule files. Use when shipping defaults for a niri user, debugging "my window opens wrong", or targeting a layer-shell surface.
---

# Skill: window rules and layer rules

## App side (what makes rules possible)
- Stable reverse-DNS app-id; meaningful, stable titles for dialogs (rules can match `title`).
- Parent your dialogs (auto-float). Provide a minimum size; niri may give you 1/3 of a monitor.
- Layer-shell clients: namespace `<project>:<surface>`.
- Ship a documented snippet; do not edit the user's `config.kdl`.

## Finding values
`niri msg pick-window` (click a window: app-id, title); `niri msg layers` (IPC request `Layers`) for namespaces.

## Window rule cheatsheet (Configuration:-Window-Rules.md)
```kdl
window-rule {
    match app-id=r#"^org\.example\.App$"#            // regex, matches anywhere unless anchored
    match app-id=r#"^org\.example\.App$"# title="^Preferences"
    exclude title="^Media viewer$"
    // matchers: app-id title is-active is-focused is-active-in-column is-floating is-urgent at-startup is-window-cast-target
    open-floating true                                // dialogs float anyway
    default-column-width { proportion 0.33333; }      // `default-column-width {}` lets the app choose (WezTerm workaround)
    default-window-height { fixed 500; }
    open-on-output "DP-1"      open-on-workspace "chat"     open-maximized true
    min-width 480      max-width 900                   // clamp what the app may ask for
    block-out-from "screencast"                        // password managers, messengers; "screen-capture" also blocks screenshot tools
    geometry-corner-radius 12   clip-to-geometry true
    background-effect { blur true }                    // since 26.04; window must be semitransparent
}
layer-rule {
    match namespace="^myshell:bar$"                    // layer-shell surfaces
    block-out-from "screencast"                        // `kind="hide"` is "next release" text (DMS probes `supports("layer-block-out-kind")`)
    shadow { on }   geometry-corner-radius 12   place-within-backdrop true
}
```
Rules are applied in file order, later rules win; `include` allows splitting (since 25.11).

## Dux setup per the docs (https://duxlabs.dev/docs/dms/compositors)
`~/.config/niri/config.kdl` includes, in this order: `include optional=true "dms/colors.kdl"`, `"dms/layout.kdl"`, `"dms/alttab.kdl"`,
`"dms/binds-next.kdl"` (rewritten at every DMS start; keep above binds.kdl), `"dms/binds.kdl"` (your binds). `dms setup` creates the files,
`dms setup binds` writes stock binds (`Mod+Space` launcher, `Mod+Alt+L` lock), `dms doctor` warns about missing/misordered includes.
Without systemd: `spawn-at-startup "dms" "run"`. Floating Dux windows: `window-rule { match app-id=r#"^dev\.duxlabs\.shell$"#; open-floating true }`
or Settings > Interface style > Floating windows > Open floating (stored in `dms/windowrules.kdl`); the Window rules editor validates with
`niri validate` before replacing the file. Remove old rules that target `org.quickshell` or `com.danklinux.dms`.

## How DMS does it (copy the pattern, audits/dms-niri-service.md)
- DMS owns `~/.config/niri/dms/*.kdl` (`layout`, `colors`, `windowrules`, `binds`, ...) and the user's `config.kdl` `include`s them. Generated files start with a "DO NOT EDIT" banner; custom rules go elsewhere.
- Generates a global `window-rule { geometry-corner-radius; clip-to-geometry true; tiled-state true; draw-border-with-background false }`, per-app rules for its own app-ids (`dev.duxlabs.shell`, `dev.duxlabs.files`, `dev.duxlabs.calendar`, legacy `com.danklinux.dms`), and layer-rules for `dms:*` namespaces (xray/blur excludes, screencast block-out).
- `dms config windowrules ...` and the `window-rules` IPC target edit rules (core/cmd/dms/commands_windowrules.go). Capabilities are probed (`supports("...")`) because rule keys vary by niri version.

Re-verified against niri main `87b8944` on 2026-12 ([../../reference/open-questions.md](../../reference/open-questions.md)): match = any `match`, no `exclude`; `popups {}` and the layer `layer=` matcher are 26.04; several `open-on-output` lines, `on-xdg-activate`, `grab-mouse-when-focused` are "next release".

Pitfall: rules change with niri releases (`Since:` tags in the wiki). Probe or document the minimum niri version.
