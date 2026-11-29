# Gemini App Skills Builder (`gemini-skill-builder`)

A Claude Code plugin for creating and managing **skills in the Gemini app**
(`gemini.google.com`, Customise → Skills) from Claude Code: upload a `SKILL.md` folder,
convert a Claude Code skill, update, list, inspect, delete, and turn a Gem into a skill.

> **Heads up: this drives a browser.** Google has no API for Gemini app skills (checked
> 2026-11-27), so these skills automate the web UI with Claude in Chrome in a browser you are
> already signed in to. It **will break** when Google changes the page. Every UI fact in
> `references/builder-mechanics.md` carries the date it was checked, and the unverified ones
> are marked, so drift is quick to find and fix.

## Skills

| Skill | Does |
|---|---|
| `create-skill` | Local SKILL.md folder (or a converted Claude Code skill) → upload → check the parsed fields → Create → confirm it's installed |
| `update-skill` | Edit instructions or description, add or remove files, or replace the whole skill; save and verify |
| `list-skills` | Installed, not-installed and pre-made skills with descriptions (read-only) |
| `inspect-skill` | One skill's name, description, instructions and files (read-only) |
| `migrate-gem` | Read a Gem (instructions, knowledge file names), build a SKILL.md folder, create the skill; the Gem is left as is |
| `delete-skill` | Delete after explicit confirmation, or uninstall instead |

`scripts/convert_skill.py` turns any skill folder into a Gemini upload folder: frontmatter cut
to `name` + `description`, files flattened, unsupported text files renamed `.txt`, office files
converted to PDF (if LibreOffice is installed), body paths rewritten, upload batches ≤9.5 MB.

```bash
uv run scripts/convert_skill.py path/to/skill out/my-skill --force
```

## Findings worth knowing (2026-11-27)

- **Skills page:** `https://gemini.google.com/customize/skills`. No per-skill URL; list,
  viewer and editor share it. Sections "Installed (N)" and "All (N)" (Google's pre-made skills
  plus your uninstalled ones).
- **Upload, not zip:** Create → Upload takes files or a folder (PDF, CSV, PY, TXT, MD; images
  as extra files). SKILL.md must be in the top folder with a kebab-case `name`. Files are kept
  flat by filename, so `references/x.pdf` becomes `x.pdf`.
- **The editor parses SKILL.md** into Name, Description, Instructions (body, frontmatter
  stripped) and Files. Nothing is saved until you click Create.
- **Text fields are `contenteditable="plaintext-only"`.** Setting `textContent` and firing
  an `input` event persists exactly; `execCommand` adds blank lines and a synthetic paste is
  ignored.
- **Adding files to an existing skill** needs a trusted click on the dialog's "files" link,
  which creates the document file input on demand. Patch `HTMLInputElement.prototype.click` first
  so no native picker opens, then upload to the captured input.
- **Replace skill** swaps the whole skill (text and files) and saves by itself, but the skill
  came back **uninstalled**. Re-install it.
- **Delete** asks "Delete skill?" ("This can't be undone…"). Uninstall is the reversible option.
- **Gems** (`/gems/view`, editor `/gems/edit/<id>`) show knowledge files by name only, so the
  files for a migrated skill come from your own copy or Drive. Google will migrate Gems to
  skills automatically (personal accounts from November 2026, Workspace no sooner than
  2027-03-01).
- Gemini app skills don't sync with skills in the Workspace apps (Google, 2026-09-30).

## Requirements

- A Google account with skills in the Gemini app (seen on a Workspace account, English UI).
- Claude in Chrome (`mcp__claude-in-chrome__*`) connected to a Chrome profile already signed in
  to Gemini. The agent never types your password.
- `uv` for the converter (stdlib only). Optional: LibreOffice for office → PDF.

## Settings (optional)

Per-user settings live outside the plugin, in the first of these that exists:
`$GEMINI_SKILL_BUILDER_HOME`, `$CLAUDE_USER_DATA/gemini-skill-builder/`,
`~/.claude-user-data/gemini-skill-builder/`. A `config.json` there may hold:

```json
{
  "account_path": "/u/1",
  "skills_source_root": "~/gemini-skills"
}
```

- `account_path`: inserted after `gemini.google.com` when you use several Google accounts
  (`https://gemini.google.com/u/1/customize/skills`; this `/u/<n>/` form is unverified for the skills page).
- `skills_source_root`: default folder for local SKILL.md sources and migrated Gems.

Without it, the skills use the browser's default account and ask where to keep sources.

## Install

```
/plugin marketplace add danielrosehill/Gemini-App-Skills-Claude-Plugin
/plugin install gemini-skill-builder@gemini-skill-builder
```

It is also listed in the `danielrosehill` marketplace
(`danielrosehill/Claude-Code-Plugins`). Or clone it and use `--plugin-dir`.

## Layout

- `skills/*/SKILL.md`: the six skills.
- `references/builder-mechanics.md`: URLs, selectors, snippets, dated facts, what's unverified.
- `scripts/convert_skill.py`: skill folder → Gemini upload folder.

## Complementary plugins

- [`skill-genie`](https://github.com/danielrosehill/Skill-Genie): Turn a workflow into a reusable skill, or improve an existing one with what you just learned, and publish it

## License

MIT
