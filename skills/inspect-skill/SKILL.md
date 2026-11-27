---
name: inspect-skill
description: Read one Gemini app skill in full - name, description, instructions and reference file names (and text-file contents if asked) - from gemini.google.com/customize/skills in a signed-in browser, without changing it. Use on "show me my Gemini skill X", "what does the Gemini skill X say", "dump Gemini skill X".
---

# Inspect a Gemini app skill

Read-only. Mechanics: `references/builder-mechanics.md` ("Editor fields").

1. New tab at `https://gemini.google.com/customize/skills`. Find the card whose button
   `aria-label` starts with `"<name>, "` and click that button (not More options). The editor
   opens **read-only** (`contenteditable="false"`). Don't click Edit manually, Add files or Save.
2. Read the fields with the "Verify the editor" snippet, returning the full instructions text
   this time.
3. Text-file contents, if asked: `button[aria-label="Open file tree"]`, then click the file in
   the tree; its content shows read-only. PDFs and images show by name only.
4. If the user wants a local copy, write `SKILL.md` (frontmatter `name` + `description`, body =
   instructions) into a folder they name. Say which reference files you couldn't pull.

Reply with the fields (instructions in a fenced block if short, otherwise saved to a file) and
the file list. Close the tab.
