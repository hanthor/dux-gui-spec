# Audit: DMS lock screen (ext-session-lock)

> **Kind**: shell-native (QML)
> **Source**: https://github.com/duxlabs-dev/dux-shell @ 7c1023d · **Audited**: 2026-12-14 · **Toolkit**: Quickshell `WlSessionLock`, `Services.Pam`

## Surface architecture
```
Lock.qml (Scope)
├── WlSessionLock { locked: shouldLock && !lockRetryPending }       :423-426
│   └── WlSessionLockSurface (one per output)  -> LockSurface.qml -> LockScreenContent
├── Pam.qml  (PAM stack: Common/PamStack.js, Modules/Lock/Pam.qml)
├── FadeToLockWindow / FadeToDpmsWindow / LockCurtain / LockCapture  (layer-shell helpers: dms:fade-to-lock, dms:lock-curtain, dms:lock-capture)
└── logind LockedHint via DMSService.setLockedHint                  :206-209
```

## Key patterns
### Lock state is derived, and retried
- **Where**: `Lock.qml:423-426`, `:149` ("Lock requested during unlock, staying locked"), `:199-202` (restart into a locked session: `SessionService.locked || lockedHint`)
- **Why**: a shell restart while locked must not unlock the session.

### Per-screen content with screen filtering
- **Where**: `Lock.qml:428-440` (`isActiveScreen` from `SettingsData.getFilteredScreens("lockScreen")`)
- **Why**: multi-monitor: show the prompt on selected screens, blank the rest.

### Pre-lock visuals use ordinary layer surfaces
- **Where**: `Modules/Lock/FadeToLockWindow.qml:6`, `LockCurtain.qml:25`, `LockCapture.qml:15` namespaces
- **Why**: the protocol's lock surface only exists once locked; fades before it are Overlay layer windows.

### Sleep integration
- **Where**: `Services/SessionService.qml:84-92` (`lockBeforeSleepFallback` timer; comment "Custom lockers never set WlSessionLock.secure")

## Vitals
| Property | Value |
|----------|-------|
| protocol | ext-session-lock-v1 (not layer-shell) |
| auth | PAM via Quickshell.Services.Pam |
| niri default lock | `swaylock` bind in default-config.kdl:375 |

## Novel findings
- Dependency order for a niri session: niri has no lock UI; replacing swaylock means also owning idle (`Services/IdleService.qml`) and logind hints.
- Lock screen content reuses `Theme` and widgets, so wallpaper-derived colors apply (`LockScreenBackground.qml`, `LockBackgroundBaker.qml`).

## Unverified
Behaviour when the locker crashes is the compositor's; not tested on niri.
