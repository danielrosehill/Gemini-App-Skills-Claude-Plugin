---
name: migrate-gem
description: Recreate a Gemini Gem (gemini.google.com/gems) as a Gemini app skill - read the Gem's name, description, instructions and knowledge file names, build a SKILL.md folder locally with the knowledge files, and create the skill - before Google's automatic Gem-to-skill migration. Leaves the Gem unchanged. Use on "turn my Gem into a skill", "migrate Gem X to a skill", "convert my Gems to Gemini skills".
---

# Migrate a Gem to a skill

Mechanics: `references/builder-mechanics.md` ("Gems", then the create sections). Google
will migrate Gems to skills automatically (personal accounts from November 2026, Workspace
no sooner than 2027-03-01) and warns that some Gem files may need action. Doing it by hand
gives a clean SKILL.md with a real trigger description and keeps a local copy.

**Never save, edit or delete the Gem.** Read it only.

## 1. Find the Gem

New tab at `https://gemini.google.com/gems/view`. Under **My Gems**, find the card by name;
its link is `/gem/<id>`. Ask the user if several match.

## 2. Read it

Open `https://gemini.google.com/gems/edit/<id>` and run the Gem read snippet: name,
description, instructions (the **first** `div.ql-editor`), knowledge file names. Navigate away
without saving.

## 3. Get the knowledge files

The Gem editor shows file names only. Get the files from, in order: the user's local folder
or repo, Google Drive (search by file name with whatever Drive tool is available), or ask the
user. List any you couldn't get; don't create the skill without them unless the user says so.

## 4. Build SKILL.md

In a local folder (ask where; default `./gemini-skills/<name>/`):

- `name`: kebab-case from the Gem name (`Desk Assembly Coach` → `desk-assembly-coach`).
- `description`: say what it does **and when to use it** (trigger phrases). A Gem description
  is written for humans picking a Gem; a skill description decides when Gemini loads it, so
  rewrite it. Keep it under 1024 characters.
- body: the Gem instructions, with file mentions matched to the flat file names.
- the knowledge files next to it, in accepted types (PDF, CSV, PY, TXT, MD, images).

Show the user the SKILL.md before uploading. Run `scripts/convert_skill.py` over the folder
to check names, types and batch sizes.

## 5. Create

Follow `create-skill` from step 2 (upload, verify editor, Create, confirm under Installed).

## Reply

Gem name and ID, the new skill name, local folder, files carried over or missing, and a note
that the Gem is unchanged (the user can delete it once the skill works). Close the tab.
