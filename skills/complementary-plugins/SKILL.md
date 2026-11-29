---
name: complementary-plugins
description: List and install plugins that complement gemini-skill-builder: skill-genie. Use on "what goes with this plugin", "related plugins".
---

# Complementary plugins

Plugins that split a job with `gemini-skill-builder` or hand work to and from it.

| Plugin | Marketplace | What it adds | Repo |
|--------|-------------|--------------|------|
| `skill-genie` | `danielrosehill` | Turn a workflow into a reusable skill, or improve an existing one with what you just learned, and publish it | https://github.com/danielrosehill/Skill-Genie |

## Procedure

1. Show the table above. Mark any plugin already installed (`claude plugins list`).
2. For each one the user wants, install it:
   ```bash
   claude plugins marketplace add danielrosehill/Claude-Code-Plugins   # once per machine
   claude plugins install skill-genie@danielrosehill
   ```
3. If the user's setup discovers skills on demand instead of installing plugins (a skills catalogue or
   gateway), say so and don't install: search the catalogue for the plugin name instead.

## How they fit

- skill-genie authors a Claude skill, gemini-skill-builder converts it into a Gemini app skill.
