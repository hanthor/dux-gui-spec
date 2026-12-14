---
name: standalone-quickshell-apps
description: Kiosk, session-owning and standalone Quickshell apps that run outside the DMS shell (installers, first-boot wizards, greeters, single-purpose tools shipped as Flatpak) - toplevel vs layer-shell, window identity and niri window rule, in-window modal overlays and focus, vendoring tokens vs DCommon, and how to get dms-colors.json and reduce-motion without the shell. Use when an app is its own Quickshell instance (not a plugin, not Dux Files), owns the whole screen, or must take its look from DMS without running inside it.
---

# Skill: kiosk / session / standalone Quickshell apps

Labels: **verified** = read in Dux/niri/Quickshell source or docs (citation given); **rule** = this spec's decision; **unverified** = not confirmed, treat as a hypothesis. Born from the first real audit (TunaOS installer, Niri frontend).

## 1. Toplevel or layer-shell?
| Choose | When | Cost |
|--------|------|------|
| **`FloatingWindow` (xdg-toplevel)** - default, **rule** | installer, wizard, settings-like tool, anything the user may Alt-Tab away from, inspect, or that needs a window identity | none: tiles/maximizes like any app; niri window rules apply (verified: [../../components/floating-window.md](../../components/floating-window.md)) |
| **layer-shell `Overlay` + `keyboardFocus: Exclusive`** | the screen must be covered including fullscreen windows and nothing else may take input (greeter-like, no other windows exist) | no app-id (only a `namespace`, so only `layer-rule` matches); no tiling, no move/close by the compositor; you own multi-output; Exclusive swallows all keys, so a bug can trap the user (verified behaviours: [../../tokens/layer-shell.md](../../tokens/layer-shell.md)) |
| `WlSessionLock` | you are a screen locker | see [../../components/session-lock.md](../../components/session-lock.md); not for installers |

An installer runs in a live session where niri already owns the screen: use the toplevel plus a window rule (section 3). Reach for layer-shell only if a toplevel genuinely cannot do the job, and then still set a `namespace` and release Exclusive on exit ([layer-shell-surfaces](../layer-shell-surfaces/SKILL.md)).
Note: Quickshell's toplevel type is `FloatingWindow`; `ApplicationWindow` is the Qt Quick Controls type (plain Qt route, see [qt-qml-app-on-niri](../qt-qml-app-on-niri/SKILL.md)).

## 2. In-window overlays (confirm cards, spinners, error sheets)
Overlays that live inside the window are plain Items, not new surfaces. **Rule:**
- Put a full-window scrim (`MouseArea { anchors.fill: parent; hoverEnabled: true }` swallowing clicks) under the card; the card is a `FocusScope`.
- On open: remember `Window.activeFocusItem`, call `forceActiveFocus()` on the card's first control. On close: return focus to the remembered item (dux-look-and-feel keyboard rule: "focus returns on close", [../dux-look-and-feel/SKILL.md](../dux-look-and-feel/SKILL.md)).
- Trap Tab inside the card (`KeyNavigation.tab` loop, or disable `enabled:` on the content behind: a disabled Item cannot take focus).
- `Keys.onEscapePressed` closes the topmost overlay only (Esc steps back one level, verified in the core-app keyboard conventions); a non-dismissable overlay (install in progress) must say so on screen, not silently eat Esc.
- Card: radius `cornerRadiusXL` 28, max width `dialogMaxWidth` 560, padding `spacingL` (the dialog row of [../../tokens/design-tokens.md](../../tokens/design-tokens.md)); cards inside it use 12. This is the spec's answer for an in-window modal; Dux core apps measured here have no in-window modal card to copy.
- Qt Quick Controls `Popup` needs an `Overlay` from an `ApplicationWindow`/`Window`; whether it works under Quickshell's `FloatingWindow` was **not verified**: the FocusScope pattern above avoids the question.

## 3. Window identity, rule, minimum size
- **app-id**: set `//@ pragma AppId <reverse.dns>` at the top of `shell.qml` (verified: Dux Files `shell.qml:5`; Quickshell parses `AppId` in `src/launch/launch.cpp:117`, [../../audits/dux-files.md](../../audits/dux-files.md)). Desktop file basename == app-id, and `StartupWMClass=<app-id>` (verified in Dux Files' desktop file; `lint-app.sh` now fails a QML app without it). Confirm with `niri msg pick-window`.
- **Minimum size**: `minimumSize` on the `FloatingWindow` (verified, floating-window.md) at 480 wide (the Dux rule; 360 only for compact apps). Back it with a niri `min-width` in the shipped rule snippet.
- **Rule snippet to ship** (do not edit the user's `config.kdl`; the live-session image can include it):
```kdl
window-rule {
    match app-id=r#"^org\.example\.Installer$"#
    open-maximized true      // or open-fullscreen for a true kiosk (niri wiki; not re-verified here)
    min-width 480
}
```
Rule keys are verified in [../niri-window-rules/SKILL.md](../niri-window-rules/SKILL.md) except `open-fullscreen`.
- Reduced chrome for a kiosk: no title bar of your own when niri decorates (`Host.ownWindowDecorations` pattern, [../decorations-csd-ssd/SKILL.md](../decorations-csd-ssd/SKILL.md)); no minimize; no tray.

## 4. Vendor DCommon, or copy tokens?
Third route next to plain Qt and Dux Files: a standalone Quickshell app, own components, shipped as Flatpak. **Rule:**
- **Single-purpose app** (installer, wizard): own `Theme.qml` singleton whose property names match Dux's (`spacingM`, `cornerRadiusL`, `fontSizeMedium`, `iconSizeL`, `reduceMotion`, ...) so the later move to DCommon is a rename of the import. Do not name widgets `Dank*` (deprecated); use `D*` names. `lint-app.sh` treats `Theme.qml`/`Style.qml`/`Colors.qml`/`Metrics.qml` as token definitions (not flagged).
- **Several apps sharing widgets or wanting the DMS-feed machinery**: vendor DCommon, built with `libdux-qt-base` as Dux Files does (Flatpak puts it in `/app/lib/<app>`; [../packaging/SKILL.md](../packaging/SKILL.md)).
- Focus ring outside the shell: `focusRingWidth` is a shell **user setting** an outside app cannot read; use the defaults, **1.5 px at offset 3**, colour `primary`.

## 5. Getting the DMS look and reduce-motion without the shell
- **Colours (verified)**: read `$XDG_CACHE_HOME/dms/dms-colors.json` with `FileView { watchChanges: true }`; inside Flatpak use `HOST_XDG_CACHE_HOME` and grant `--filesystem=xdg-cache/dms:ro` (the only override Dux documents, for dcal; Dux Files has `--filesystem=host`). Format and roles: [../../reference/core-apps/material-token-flow.md](../../reference/core-apps/material-token-flow.md). Absent file => stock palette. Dux Files' stock fallback lives at `quickshell/Common/Theme.qml:49-56`; its exact hex values are **not recorded in this spec** (the Dux source is not in this repo's checkout), so a standalone app cannot yet mirror them from here: unverified whether Material baseline purple (`#141218` family) equals it.
- **reduce-motion (unverified)**: inside the shell it is the user setting `reduceMotion` (`SettingsData.reduceMotion`, [../dux-settings-panels/SKILL.md](../dux-settings-panels/SKILL.md)) surfaced as `Theme.reduceMotion`. No Dux document says how an app outside the shell obtains it; no portal key, IPC call or file was found documenting it. Do not invent one. **Rule until Dux documents a channel**: expose one app-local switch (env var, e.g. `APP_REDUCED_MOTION=1`, plus an in-app toggle), route every duration through one function returning 0 when set (`motionMs`), and keep the name `Theme.reduceMotion` so the Dux channel can replace the source later. `lint-app.sh` fails a QML app with animations and no `reduceMotion`/`motionMs` gate.

## Checklist
- [ ] toplevel `FloatingWindow` unless layer-shell is justified in writing
- [ ] `//@ pragma AppId` == desktop basename == `StartupWMClass`; `minimumSize` 480; shipped window rule
- [ ] overlays: scrim, FocusScope, Tab trap, Esc, focus restored
- [ ] own `Theme.qml` with Dux-named tokens or vendored DCommon; no `Dank*`
- [ ] reads `dms-colors.json` (watch) with stock fallback; Flatpak override documented
- [ ] one reduce-motion gate; `scripts/lint-app.sh` clean; Flatpak without `--device=all` or the Flatpak talk-name
