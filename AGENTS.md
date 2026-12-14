# For agents

This repository IS the instruction set. Start at **[SKILL.md](SKILL.md)** and follow its routing table: read
only the one or two files your task needs.

Working ON this repo (not using it):
- Keep progressive disclosure: `SKILL.md` routes and never teaches; each `skills/*/SKILL.md` teaches one pattern, stays under 140 lines, has YAML frontmatter (`name` == directory, `description` with "Use when ...").
- Ground every claim in a source (duxlabs.dev docs, dux-shell / niri / quickshell source with `path:line`). No invented API, widget, icon or version names; write "unverified" instead. Record gaps in `reference/unverified.md`.
- Never hand-write counts or `INDEX.md`: `scripts/counts.sh --write` (README block) and `scripts/gen-index.sh --write`.
- New audits copy `audits/TEMPLATE.md` and need a `**Source**:` URL and `path:line` citations.
- Templates under `templates/` must be run or compiled before they are listed as verified (QUICKSTART records how).
- Before committing: `scripts/validate-docs.py`, `scripts/counts.sh --check`, `scripts/gen-index.sh --check`, `shellcheck scripts/*.sh`.
- Do not publish, push or open PRs from here; the owner does.
