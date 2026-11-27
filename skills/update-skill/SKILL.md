---
name: update-skill
description: Update an existing skill in the Gemini app (gemini.google.com) by driving a signed-in browser - replace its instructions or description, add or remove reference files, or replace the whole skill from a local SKILL.md folder - then save and verify. Use on "update my Gemini skill", "change the instructions of Gemini skill X", "add this PDF to my Gemini skill".
---

# Update a Gemini app skill

Mechanics, selectors and snippets: `references/builder-mechanics.md`. There is no per-skill
URL, so always find the skill **by exact name** in the list, never by position.

## Choose the route

| Change | Route |
|---|---|
| Instructions or description text | **Edit manually**, set the text, Save |
| Add or remove a few files | **Edit manually** (or Add files), add or remove, Save |
| The local folder changed a lot, or name/description/instructions and files together | **Replace skill** with the whole folder |

Prefer to keep the local SKILL.md as the source of truth: edit it first, then push the change.
If the skill came from a Claude Code skill, rerun `scripts/convert_skill.py` and work from
its output.

## Edit manually

1. New tab at `https://gemini.google.com/customize/skills`. Open the skill's **More options**
   (snippet "Open the menu for one skill by name") → **Edit manually**.
2. Text: set `Skill instructions` and/or `Skill description` with the `textContent` + `input`
   event snippet (not `execCommand`, not a paste event). Pass long text as base64.
3. Remove a file: click `button[aria-label="Remove <file>"]`.
4. Add files: **Add files** → patch the picker → trusted click on the "files" link →
   `find "captured file input"` → `file_upload` → dialog **Upload**. Images can go straight
   to the dialog's image input.
5. **Save** and poll until the button reads `Saved`.

## Replace skill

More options → **Replace skill** → `file_upload` the converted folder's first batch to the
dialog's hidden file input → add further batches → **Upload**. It saves by itself ("Upload
successful! Saving metadata…"). Reload. **Then check the Installed section:** on 2026-11-27 a
replaced skill came back uninstalled, under All. If so: More options → **Install**, reload.

## Verify

Reload, open the skill from the list (read-only view) and run the "Verify the editor"
snippet: compare instructions, description and file list with what you meant to set.
Confirm it's under Installed.

## Reply

What changed, the verified field values (lengths and file names, not the full text), and
anything unverified. Close the tab.
