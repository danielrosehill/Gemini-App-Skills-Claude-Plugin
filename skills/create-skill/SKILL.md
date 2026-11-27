---
name: create-skill
description: Create a skill in the Gemini app (gemini.google.com) from a local SKILL.md folder, or convert a Claude Code skill first, by driving a signed-in browser (no API exists). Uploads SKILL.md and reference files, checks the parsed editor fields, saves, and confirms the skill is installed. Use on "make this a Gemini skill", "upload this skill to Gemini", "port this Claude skill to the Gemini app".
---

# Create a Gemini app skill

Read `references/builder-mechanics.md` first; it has the selectors, snippets and dates. Every
step is browser automation. If a selector fails, read the page and adapt; then fix the
mechanics file with today's date.

## 1. Prepare the folder locally

The source of truth stays in a folder the user owns, not only in Gemini.

1. Get the skill folder: an existing `SKILL.md` folder, a Claude Code skill
   (`skills/<name>/` in a plugin), or a brief to draft from (write `SKILL.md` first and show it).
2. Convert it into a flat upload folder:
   ```bash
   uv run "${CLAUDE_PLUGIN_ROOT}/scripts/convert_skill.py" <skill-dir> <out-dir> --force
   ```
   It keeps only `name` and `description` in the frontmatter, flattens files, renames
   unsupported text files to `.txt`, converts office files to PDF when LibreOffice exists,
   rewrites body paths to the flat names, and prints `upload_batches` (≤9.5 MB each).
   Without `CLAUDE_PLUGIN_ROOT`, use the script's path in this plugin's folder.
3. Read the report. Resolve every warning: reword Claude-only tool mentions ("use the Bash
   tool") into plain instructions, convert skipped files to PDF or MD, shorten an over-long
   description. Gemini has no shell, file system or subagents; a skill there is instructions
   plus reference files.
4. Check the name isn't taken: run `list-skills` (or the list snippet). A clash means
   `update-skill`, not a second skill.

## 2. Upload

1. Load the Claude in Chrome tools in one `ToolSearch select:` call, open a new tab at
   `https://gemini.google.com/customize/skills` (the user's account path from the overlay,
   if set). If Gemini asks to sign in, stop and ask the user to sign in.
2. **Create** → **Upload**. `find "file input in Upload skill dialog"` → `file_upload` the
   first batch (SKILL.md first in it) to that ref.
3. In "Upload additional files (optional)", check the Attachments chips. Upload any further
   batches through the "files" link (mechanics: "Add files to an existing skill"), then click
   **Upload**.

## 3. Verify the editor, then Create

Run the "Verify the editor" snippet. Name and description must match the local SKILL.md, the
instructions length must be close to the body's, and every file must be listed. Fix a field
with the "Setting text" snippet if needed. Then click **Create**
(`button[aria-label="Save skill"]`).

## 4. Confirm it exists

Reload `/customize/skills`, run the list snippet, and check the skill is under **Installed**
with the right description. If it is under **All**, install it (More options → Install).

## Reply

Name, where the local source lives, files uploaded, anything skipped or unverified, and how to
use it: type `/` + the name in a Gemini chat. Close the tab.

Never put secrets or passwords in a skill.
