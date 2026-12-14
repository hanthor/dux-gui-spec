# WlSessionLock (lock screen)

**Kind**: shell-native. `ext-session-lock-v1`, not layer-shell. Quickshell: `WlSessionLock { locked: ... ;
WlSessionLockSurface { ... } }` (Modules/Lock/Lock.qml:423-428, `LockSurface.qml:11`).
Authentication via `Quickshell.Services.Pam` (`Modules/Lock/Pam.qml`).
Rules: create a surface for every output; if the lock process dies the compositor stays locked
(niri's behaviour is the protocol's: unverified here); DMS's sleep-lock fallback timer notes that "custom lockers never set `WlSessionLock.secure`"
(SessionService.qml:86-88), i.e. do not use that flag to detect a lock started by someone else.
niri's default config uses `swaylock`; DMS replaces it and also sets logind `LockedHint`
(Lock.qml:206-209). Idle/DPMS fades use separate overlay windows (`dms:fade-to-lock`).
