---
name: new-project-memory-bootstrap
description: Preview project setup on explicit startup, on a request for Playbook or meminit, or when implementation lacks a project skeleton. Skip idea discussion and respect custom project systems.
---

# New Project Memory Bootstrap

1. Resolve the selected root, name and language from current evidence. Check for existing rules or an equivalent system before planning an install. Never install a second system.
2. Preview `meminit <project-path> <project-name>`. If the command is unavailable, use `bin/meminit` from a verified Playbook checkout. Report any broken link separately. Keep working on independent tasks without changing user settings.
3. Default to simple. Recommend `--production` for a live runtime, real users, shared state, credentials or external writes. Add `--with-projectmem` only on explicit request with `pjm` available. It leaves MCP configuration, watchers, hooks, history backfill, global inheritance and automatic capture off.
4. Apply only with explicit installation authorization and a conflict-free preview. Reuse existing authorization for the same scope. Preserve custom files and existing MCP settings.
5. Base project documents and the map on current evidence. Run installed Docs Lint before the first substantial handoff. Never import another project's memory or invent facts.
