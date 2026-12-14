# Audit: niri's own UI (screenshot UI, hotkey overlay, dialogs) - compositor-drawn, not a toolkit

> **Kind**: compositor UI (Rust, Smithay render elements; no config GUI exists)
> **Source**: https://github.com/niri-wm/niri @ 87b8944 (v26.4.0) · **Audited**: 2026-12-14 · **Toolkit**: none (pango text + solid rects)

## Surface architecture
`src/ui/`: `screenshot_ui.rs` (1264 lines), `hotkey_overlay.rs` (1022), `mru.rs` (alt-tab, 1950), `exit_confirm_dialog.rs`, `config_error_notification.rs`, `screen_transition.rs`.
All render as compositor elements above windows, not as Wayland clients: they cannot be themed by GTK/Qt, targeted by window/layer rules, or scripted by plugins.

## Key patterns
### Screenshot UI = modal state machine with built-in binds
- **Where**: `screenshot_ui.rs:52-69` (`enum ScreenshotUi { Closed{last_selection..}, Open{selection, output_data, button, show_pointer, ...} }`), keys `:780-820`
- **Snippet**: Escape -> `CancelScreenshot`; Return -> `ConfirmScreenshot { write_to_disk: true }`; Ctrl+C -> `write_to_disk: false`; `p` -> `ScreenshotTogglePointer`; Space confirms (and starts moving the origin while the button is down, `:831`)
- **Why**: modal capture UIs should have exactly: select region, Esc cancel, Enter save, a clipboard-only variant, a pointer toggle. Hint text: "Press Space to save the screenshot. Press P to hide the pointer." (`:40-44`).
- Entry binds from `resources/default-config.kdl:656-658`: `Print { screenshot; }`, `Ctrl+Print { screenshot-screen; }`, `Alt+Print { screenshot-window; }`; path `screenshot-path "~/Pictures/Screenshots/Screenshot from %Y-%m-%d %H-%M-%S.png"` (:293), `null` disables disk saves.
- Dux integration: `dms ipc call niri screenshot|screenshotScreen|screenshotWindow` (docs, niri 25.11+) and DMS's own capture/markup (`dms screenshot`, `dms:screenshot-markup`).

### Hotkey overlay is generated from config and exposes a11y text
- **Where**: `hotkey_overlay.rs:23-28` (PADDING 8, `FONT "sans 14px"`, BORDER 4, TITLE "Important Hotkeys"), `:128-135` `a11y_text()`, `:220` actions list; per-bind titles via `hotkey-overlay-title="..."` in config (default-config.kdl:373-375)
- **Why**: shell keybind editors should reuse a title attribute and give screen readers a text twin.

### Dialog/banners share one visual language
- **Where**: `exit_confirm_dialog.rs:25-29` (KEY_NAME "Enter", PADDING 16, BORDER 8, backdrop `[0,0,0,0.4]`), `config_error_notification.rs:23-25,252-257` (message: "Failed to parse the config file. Please run niri validate to see the errors.")
- **Why**: errors point to a command (`niri validate`), not a GUI.

### Accessibility hook
- **Where**: `src/input/mod.rs:213-246` (`consumed_by_a11y`; overlays stay open when a screen reader consumed the key)

## Vitals
| Property | Value |
|----------|-------|
| font | `sans 14px` (hotkey overlay, dialogs) |
| config GUI | none; KDL files + `niri validate`; live reload |
| theming | border/focus-ring colors from config (Dux writes `dms/colors.kdl`) |

## Novel findings
- Apps cannot extend these UIs; Dux fills the gap by owning config generation (audits/dms-niri-service.md) and its own screenshot markup layer.
- No GUI means no HIG: do not look to niri for widget conventions; look to Dux (tokens/) and the toolkit.

## Unverified
Read, not run (no niri binary available here).
