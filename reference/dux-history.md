# Dux Shell, formerly DankMaterialShell (history, verified 2026-12-14)

Dux Shell is the project that used to be called DankMaterialShell. They are one
project. History only; everything else in this repo says "Dux" and keeps the
acronym **DMS** (binary `dms`, `dms ipc`, `dms-colors.json`, plugin API names).

| Fact | Source |
|------|--------|
| "DankMaterialShell is now Dux Shell"; Dank Linux became Dux Labs; org `duxlabs-dev`; "Dux" was chosen partly because it starts with a D so binaries need no rename | https://duxlabs.dev/blog/v2-0-release |
| Repo `AvengeMedia/DankMaterialShell` -> `duxlabs-dev/dux-shell`: both URLs resolve to GitHub repo id 1017466877, `fork: false`, 301 redirect from the old URL, one shared history (created 2025-07-10) | `gh api repos/...`, `curl -I` |
| v2.0.0 (2026-10-20): "moves the project from AvengeMedia to Dux Labs. Package names, binary names and systemd units are unchanged." Companion repos renamed: dgop -> dux-gop, danksearch -> dux-search, dankcalendar -> dux-calendar, dank-greeter -> dux-greeter; Dux Files is new | github.com/duxlabs-dev/dux-shell release v2.0.0 |
| App ID `com.danklinux.dms` -> `dev.duxlabs.shell` (desktop files and icon renamed too). Window rules you wrote for the old id must be updated; the shell's own managed rules update automatically | blog above; release notes |
| Config/state/cache move from `DankMaterialShell` to `dms` on first run, old paths left as symlinks | release notes; `Common/Paths.qml:19-22` |
| Shared QML submodule `dank-qml-common` -> `dux-qml-common`; `Dank*` widgets are deprecated shims for `D*` (`qs.DCommon.Widgets`) | release notes; docs plugin-development page |
| 2.0.1 was announced to move installs/updates to the new repositories; no `v2.0.1` tag exists. `dms migrate dux` landed in `095d1c6fd` (2026-10-30) and is in v2.1.0+ (flags `--dry-run`, `-y`) | blog; `git tag --contains 095d1c6fd`; `docs/dms/cli-migrate.mdx` |
| Rename commit: `789a968cd` "branding: rebrand to dux", 2026-10-20 (series of same-day follow-ups) | `git log` on a full clone |
| The runtime is a Quickshell fork, `dux-qt-base` (`libdux-qt-base.so.0`), based on upstream master after v0.3.2 | dux-qt-base UPSTREAM.md |
| Docs live at https://duxlabs.dev/docs (v2.1 current, 2.2 "Next", older 2.0/1.6); the old danklinux.com docs are superseded | duxlabs.dev/docs |
| niri's own docs list "Dux Modular Shell" (github.com/duxlabs-dev/dux-shell) as a complete shell that supports niri | niri `docs/wiki/Integrating-niri.md` |

Naming rule: "Dux" for the org, repos and suite apps (Dux Files/Calendar/Greeter/Search/GOP);
"DMS" for the shell product, CLI and plugin API. Old "DankMaterialShell"/`Dank*` text in forums or old
READMEs describes the same code.

Not verified: whether danklinux.com still serves docs.
