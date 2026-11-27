---
name: list-skills
description: List the skills in the Gemini app (gemini.google.com/customize/skills) - installed, not installed, and Google's pre-made ones - with their descriptions, read from a signed-in browser. Read-only. Use on "what Gemini skills do I have", "list my Gemini app skills", "is there a Gemini skill called X".
---

# List Gemini app skills

Read-only. Mechanics: `references/builder-mechanics.md` ("Skills list").

1. Load the Claude in Chrome tools in one `ToolSearch select:` call; open a new tab at
   `https://gemini.google.com/customize/skills`. Wait ~2 s for the cards.
2. Run the "list skills by section" snippet with `javascript_tool`. Don't use
   `get_page_text` for this: it also returns the chat-history sidebar.
3. If the user asked about one skill, filter by exact name. An empty Installed section when the
   user has skills means the read failed (page not loaded, wrong account), not that there are
   none: reload once and check the account.

Reply with a short table: name, section (Installed / All), description (first ~100 chars).
Mark Google's pre-made skills as such (title-case names with spaces, an "Add" button, under
All). Close the tab.
