# Gemini-App-Skills-Claude-Plugin: agent notes

Public Claude Code plugin `gemini-skill-builder`. Release tier: small

Tags and release titles follow `v<major>.<counter>` with a one-digit counter (`v1.0`, `v1.1`, …).
`.claude-plugin/plugin.json` carries the manifest form (`v1.0` → `1.0.0`, `v1.1` → `1.1.0`).

- `references/builder-mechanics.md` is the single place for selectors and UI facts. When the
  Gemini skills UI changes, fix it there with a dated "verified YYYY-MM-DD" note; skills point to it.
- Keep it generic: no account emails, skill names other than the throwaway test name, Gem IDs,
  or personal details. Per-user settings live in the user-data overlay (see README, "Settings").
- Test mechanics only on a throwaway skill named `zz-test-skill-builder`, and delete it afterwards.
  Never edit or delete a real skill or Gem while mapping the UI.
- Python scripts are stdlib-only and run with `uv run`.
