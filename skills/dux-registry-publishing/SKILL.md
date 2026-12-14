---
name: dux-registry-publishing
description: Publish a Dux plugin or theme to the official registry (duxlabs-dev/dux-plugin-registry) or a custom registry - registry JSON fields, categories, compositor/distro tags, validation scripts, translations, status commands. Use when releasing a plugin or theme, or when a registry PR fails validation.
---

# Skill: publishing to the Dux registry

Source: https://duxlabs.dev/docs/contributing-registry (v2.1, 2026-12-14). Directory UI: https://duxlabs.dev/plugins is canonical (plugins.duxlabs.dev 301-redirects to it; [../../reference/open-questions.md](../../reference/open-questions.md) #3).

## Plugin entry
1. Fork `duxlabs-dev/dux-plugin-registry`. Create `plugins/<github-user>-<plugin-name>.json` (lowercase, hyphens).
2. Fields. **Required**: `id` (camelCase), `name`, `capabilities`, `category`, `repo` (GitHub URL), `author`, `description`, `dependencies` (`[]` if none),
   `compositors` (e.g. `["niri","hyprland"]` or `["any"]`), `distro` (`["any"]` or `["fedora"]`). **Optional**: `path` (monorepo subdir), `screenshot`, `i18n`.
   `id` and `name` must equal the repo's `plugin.json`.
3. `category` in: utilities, monitoring, system, appearance, productivity, media, networking.
4. `capabilities` known values: `dankbar-widget`, `control-center`, `launcher`, `daemon`, `desktop-widget`, `dash-tab`, `dash-card`, `lyrics-provider`; types in your `plugin.json` are added automatically.
5. Validate: `python3 .github/generate.py --validate` and `python3 .github/validate_links.py` (registry repo); locally first run `scripts/validate-plugin.py` and `scripts/lint-app.sh` here.
6. After merge: tracking issue, upvote ranking, maintainer badges `/broken /unmaintained /deprecated /review /similar` (authors may use `/unmaintained`, `/deprecated`).

Note the registry `capabilities` vocabulary differs from the in-repo schema examples (`dankbar-widget` in both; `control-center`, `desktop-widget`, `dash-tab`, `dash-card` appear only in registry docs): the local schema only requires a non-empty string array.

## Theme entry
`themes/<theme-id>/theme.json` only; run `python3 .github/validate_themes.py`; preview SVG is added after merge (dux-theme-authoring).

## Translations
Ship `translations/<locale>.json` (loaded automatically, no approval). Central POEditor needs a follow-up PR with `"i18n": true`.
Use `I18n.trFor("<literal id>", "Term")` (variables break extraction); never rename an English term casually (loses all translations).

## Private/custom registry
`dms registry add <name> <url>` (core/cmd/dms commands_registry) points at a git repo with `plugins/` and/or `themes/<id>/theme.json`.

## Review expectations (docs)
Concise description, README, tested compositors/distros, screenshot, contrast-checked theme.
