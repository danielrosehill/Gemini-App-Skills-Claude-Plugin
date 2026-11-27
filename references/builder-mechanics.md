# Gemini app skills: UI mechanics (gemini.google.com)

Everything here was checked by hand in one Google Workspace account, Gemini app, English UI,
with Claude in Chrome (`mcp__claude-in-chrome__*`). Each fact carries its check date. Facts
marked **unverified** were not exercised. The page is an Angular app with no API for skills,
so selectors **will** drift. When something fails, read the page (`get_page_text`, `find`, or
a `javascript_tool` probe), fix this file, and add the date.

## No API (checked 2026-11-27)

Google publishes no API for creating or editing Gemini app skills. The Gemini API (AI Studio /
Vertex) is a different product and doesn't reach skills in the Gemini app.

Facts from Google's announcement (blog.google and the Workspace Updates blog, both 2026-09-30):

- Skills use the open `SKILL.md` standard (YAML frontmatter `name` + `description`, markdown body).
- Reference files can be text, PDF and images.
- Gems migrate to skills: personal accounts from November 2026; Workspace accounts no sooner
  than 2027-03-01. The Gems page banner (seen 2026-11-27, Workspace account) says migration
  starts "March 2027" and that some Gem files may need action to keep.
- Gemini app skills do **not** sync with skills in the Workspace apps (Docs, Gmail, …).

## Browser (checked 2026-11-27)

- Use a browser that is already signed in to the right Google account. Never type a password.
  With several Google accounts, the account index shows in URLs as `/u/<n>/`; the user's
  overlay can pin it (see README, "Settings"). `/u/<n>/customize/skills` itself is **unverified**
  (only the default account was used).
- Load the Claude in Chrome tools in **one** `ToolSearch select:` call: `tabs_context_mcp`,
  `tabs_create_mcp`, `tabs_close_mcp`, `navigate`, `computer`, `find`, `read_page`,
  `get_page_text`, `javascript_tool`, `file_upload`.
- Open your own tab; close it when done.
- `get_page_text` and `main.innerText` include the chat-history sidebar (conversation titles).
  Scope reads to the skills content (snippets below) and don't echo the sidebar back.
- The page has **no per-skill URL**: list, viewer and editor all live at
  `https://gemini.google.com/customize/skills`. Reloading returns to the list.
- `file_upload` takes absolute local paths, max **10 MB per call** in total; several files in
  one call work (2026-11-27: SKILL.md + 2 PDFs + 1 md, 5.2 MB, one call).

## URLs

| What | URL | Checked |
|---|---|---|
| Skills (list, create, view, edit) | https://gemini.google.com/customize/skills (sidebar "Customise" → tab "Skills"; sibling tabs "Discover", "Connectors") | 2026-11-27 |
| Gems list ("Gem manager": "Pre-made by Google", "My Gems") | https://gemini.google.com/gems/view | 2026-11-27 |
| One Gem, chat | https://gemini.google.com/gem/<gem-id> | 2026-11-27 |
| One Gem, editor | https://gemini.google.com/gems/edit/<gem-id> | 2026-11-27 |

The Gems page has a "Create skills" button; it only navigates to `/customize/skills` (no
conversion wizard, 2026-11-27).

## Skills list (checked 2026-11-27)

Page sections are `section.category-section`, each headed with a count:

- **Installed (N)**: the user's active skills.
- **All (N)**: Google's pre-made skills (5 on 2026-11-27, e.g. "Prep for meetings") plus any of
  the user's skills that are **not installed**. Pre-made skills have an "Add <name>" (+) button.

Each skill is a `customize-card` holding a button whose `aria-label` is
`"<name>, <description>"` and a `button[aria-label="More options"]`.

```js
// list skills by section (javascript_tool)
[...document.querySelectorAll('section.category-section')].map(s => ({
  section: s.innerText.split('\n')[0],
  skills: [...s.querySelectorAll('customize-card')].map(c => {
    const b = c.querySelector('button[aria-label]');
    const l = b.getAttribute('aria-label'); const i = l.indexOf(', ');
    return { name: l.slice(0, i), description: l.slice(i + 2) };
  })
}))
```

Splitting on the first `", "` works because skill names are kebab-case; pre-made skill titles
have no comma either (2026-11-27). Sort order is not stable (a skill moved from first to second
after an edit), so don't rely on it.

**Search** box (`input` placeholder "Search", top of the list): typing a name filters the cards
client-side (2026-11-27, `execCommand('insertText')` into the focused input worked).

### "More options" menu (installed skill, 2026-11-27)

`Use now`, `Edit with Gemini`, `Edit manually`, `Share skill`, `Download`, `Replace skill`,
`Uninstall`, `Delete`. For an uninstalled skill, `Uninstall` becomes `Install` and `Use now`
is absent. Menu items are `[role="menuitem"]`; click them by `innerText`.

Open the menu for one skill by name (never by position):

```js
const card = [...document.querySelectorAll('customize-card')]
  .find(c => c.querySelector('button[aria-label]')?.getAttribute('aria-label').startsWith('<NAME>, '));
card.querySelector('button[aria-label="More options"]').click();
await new Promise(r => setTimeout(r, 800));
[...document.querySelectorAll('[role="menuitem"]')].map(e => e.innerText.trim());
```

## Create: upload (checked 2026-11-27)

1. Click **Create** (`main button` with text "Create") → menu: `Create with Gemini`,
   `Create manually`, `Upload`. Click `Upload`.
2. Dialog **"Upload skill"**: "Drag or select files or a folder (PDF, CSV, PY, TXT and MD
   files)". Requirements shown: kebab-case skill name in SKILL.md; SKILL.md in the main folder.
   **No zip.** It holds a hidden `input[type=file]` (no `accept`, `multiple`); find it with
   `find "file input in Upload skill dialog"` and pass its ref to `file_upload`.
3. Upload **SKILL.md and the reference files together** in one `file_upload` call (≤10 MB).
   Subfolders are not kept: files appear by bare filename (see "Files" below).
4. Dialog **"Upload additional files (optional)"**: shows the files as "Attachments" chips and
   offers more from "Google Drive" or "Notebooks". Click **Upload** (dialog button).
   If the first batch was over 10 MB, add the rest here (see "Add files" below for the input).
5. The **editor** opens, parsed from SKILL.md: Name, Description, Instructions (the body,
   frontmatter stripped), Files (all files except SKILL.md). Top bar: back arrow, `Add files`,
   **Create** (`button[aria-label="Save skill"]`), file-tree icon.
6. Click **Create**. A spinner shows, then the list returns with the new skill under
   **Installed** (2026-11-27: appeared at the top).

Verify the editor before saving:

```js
({ name: document.querySelector('input[aria-label="Skill name"]').value,
   description: document.querySelector('[aria-label="Skill description"]').innerText,
   instructions: document.querySelector('[aria-label="Skill instructions"]').innerText.length,
   files: [...document.querySelectorAll('button[aria-label^="Remove "]')]
            .map(b => b.getAttribute('aria-label').slice(7)) })
```

### Create manually (checked 2026-11-27, not saved)

Same editor, empty: Name placeholder "Name your skill. For example:
'meeting-notes-summariser'", Description, Instructions, plus `Add files` and Save. Clicking
the back arrow with an unsaved empty form left without a prompt. Upload is the preferred route
because it keeps the source of truth in a local SKILL.md.

### Create with Gemini

**Unverified.** Presumably a chat that drafts a skill. Not used by this plugin.

## Editor fields (checked 2026-11-27)

| Field | Element | Notes |
|---|---|---|
| Name | `input[aria-label="Skill name"]` (`.editor-title-input`) | |
| Description | `div[aria-label="Skill description"]`, `role=textbox`, `contenteditable="plaintext-only"` | |
| Instructions | `div[aria-label="Skill instructions"]`, `role=textbox`, `contenteditable="plaintext-only"`, `white-space: pre-wrap` | |
| Files | chips: `button[aria-label="<file>"]` + `button[aria-label="Remove <file>"]` | |
| Save | `button[aria-label="Save skill"]` | text "Create" (new), "Save" (dirty), "Saved" (disabled, clean) |
| Add files | button text "Add files" | |
| File tree | `button[aria-label="Open file tree"]` | side list: SKILL.md + every file; clicking a text file shows its content read-only |
| Skill actions (existing skill) | `button[aria-label="Skill actions"]` | same menu as the list minus `Edit manually` |

Opening a skill from the list (click its card button) shows the editor **read-only**
(`contenteditable="false"`). `Edit manually` (or `Add files`) switches it to editable.

### Setting text (checked 2026-11-27)

What persisted after Save and a reload:

```js
const el = document.querySelector('[aria-label="Skill instructions"]');  // or "Skill description"
el.focus();
el.textContent = MARKDOWN;   // pass the text in via JSON.stringify or base64 + atob/TextDecoder
el.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText' }));
```

After ~1 s the Save button reads "Save" (enabled). Newlines survive exactly.

What didn't work well:

- `document.execCommand('insertText', …)` updates the model but turns each newline into
  `<div>` blocks, so `innerText` reads back extra blank lines (2026-11-27).
- A synthetic `paste` `ClipboardEvent` is ignored (untrusted event, 2026-11-27).

For long text, base64 it locally (`base64 -w0 file.md`) and decode in the page:
`new TextDecoder().decode(Uint8Array.from(atob(B64), c => c.charCodeAt(0)))`.

### Save (checked 2026-11-27)

Click `button[aria-label="Save skill"]`; poll until its text is `Saved`:

```js
document.querySelector('button[aria-label="Save skill"]').click();
for (let k = 0; k < 20; k++) {
  await new Promise(r => setTimeout(r, 1000));
  if (document.querySelector('button[aria-label="Save skill"]')?.innerText.trim() === 'Saved') break;
}
document.querySelector('button[aria-label="Save skill"]')?.innerText.trim();
```

Saving an existing skill stays in the editor (a new skill returns to the list). Took ~5 s.

## Files (checked 2026-11-27)

- Accepted: PDF, CSV, PY, TXT, MD; images (PNG, JPG, JPEG, GIF, WEBP, SVG) through the
  "images" link of the additional-files dialog. Zip is not accepted. Per-file and per-skill size
  limits: **unverified** (a 4.2 MB PDF worked).
- Files are stored flat by filename. SKILL.md bodies that say `references/x.pdf` should be
  rewritten to `x.pdf` (`scripts/convert_skill.py` does it).
- Text files can be viewed in the file tree (read-only). Downloading a single file: **unverified**.

### Add files to an existing skill

`Add files` opens dialog **"Upload files"** ("Drag or select images or files"). The dialog only
holds an image input (`accept=".png,.jpg,.jpeg,.gif,.webp,.svg"`). Files uploaded to it that
aren't images are dropped silently, and so is a synthetic `drop` event or editing `accept`.
The document input (`accept=".pdf,.csv,.py,.txt,.md"`) is created and `.click()`-ed only after a
**real** click on the "files" link. To use it without a native picker:

1. Patch the picker away (javascript_tool):
   ```js
   const oc = HTMLInputElement.prototype.click;
   HTMLInputElement.prototype.click = function () {
     if (this.type === 'file') { this.setAttribute('aria-label', 'captured file input');
       if (!this.isConnected) { this.style.display = 'none'; document.body.appendChild(this); }
       return; }
     return oc.call(this);
   };
   ```
2. `find "'files' link button inside Upload files dialog"`, then `computer left_click` on that
   ref (a JS `.click()` does nothing; it must be a trusted click).
3. `find "captured file input"` → `file_upload` the files to that ref.
4. The chips appear under "Attachments"; click the dialog's **Upload**. The files join the
   Files list and the editor turns editable with Save enabled. Then Save.

A page reload removes the patch. For images, the always-present image input works directly.

### Remove a file

Click `button[aria-label="Remove <file>"]`. No confirmation; the chip goes at once. Save to
persist (verified after reload, 2026-11-27).

## Replace skill (checked 2026-11-27)

`More options` (or `Skill actions`) → `Replace skill` opens the same **"Upload skill"** dialog
(hidden file input, files or folder) → "Upload additional files (optional)" → **Upload**.
The dialog shows "Upload successful! Saving metadata…" and the skill is **replaced whole**:
name/description/instructions come from the new SKILL.md, and the file list becomes exactly
the new files (an extra file added earlier was gone). No Save click was needed. The view went
blank afterwards; reload the page.

**Gotcha:** after Replace, the skill showed up under **All**, i.e. **uninstalled**. Re-install
it: `More options` → `Install`, then reload; it's back under Installed. (Seen once,
2026-11-27.)

## Uninstall / Install (checked 2026-11-27)

`Install` (on an uninstalled skill's menu) moved it back under Installed after a reload.
`Uninstall` was seen in the menu but not clicked; it presumably moves the skill to All
without deleting it (**unverified**).

## Delete (checked 2026-11-27)

`More options` → `Delete` → dialog **"Delete skill?"** "This can't be undone and any tasks
using the skill may be affected", buttons `Cancel` / `Delete`. Clicking `Delete` showed a
snackbar "Skill deleted"; the skill was gone after a reload.

## Use a skill

Type `/` + the skill name in a chat (reported by the user, 2026-11-27). `Use now` in the menu
presumably starts a chat with it (**unverified**). Gemini can also pick a skill by its
description (**unverified**).

## Share, Download, Edit with Gemini

Seen in the menu (2026-11-27) but **unverified**. Download likely saves a SKILL.md folder or
archive; check before relying on it for backups.

## Gems (checked 2026-11-27, read-only)

- `https://gemini.google.com/gems/view`: sections "Pre-made by Google" and "My Gems". The
  user's Gem cards link to `/gem/<id>`; each card has buttons `Share`, `Edit Gem`,
  `More options for '<name>' Gem`.
- `https://gemini.google.com/gems/edit/<id>` (editor; read it, don't save):

```js
({ name: document.querySelector('input[aria-label="Input for a Gem name"]')?.value,
   description: document.querySelector('textarea.description-input')?.value,
   instructions: document.querySelector('div.ql-editor[aria-label="Enter a prompt for Gemini"]')?.innerText,
   knowledge: [...document.querySelectorAll('button[aria-label^="Remove file "]')]
                .map(b => b.getAttribute('aria-label').slice(12)) })
```

  The instructions editor is Quill (`div.ql-editor`); the **first** `ql-editor` is the
  instructions, a second one at the bottom is the preview chat input. Knowledge files show only
  as names ("Remove file <name>" buttons). Getting the file contents out of the Gem:
  **unverified**; use the user's local copy or Google Drive.
- Leaving the Gem editor by navigating away did not prompt or save (2026-11-27).
