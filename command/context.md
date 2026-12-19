---
description: Suggest 5 files and 5 folders in the current workspace.
---

Show the EAU a focused map of the current workspace and suggest what to open next. Use only strictly read-only commands and stay within the approved paths in AGENTS.md.

Scope: `$ARGUMENTS` if provided; otherwise the current working directory, or the git repository root if the cwd is inside one.

1. Identify the workspace root and whether it is a git repository.
2. Rank candidate files and folders by relevance to the current task, using `git status --short`, recent commits, and recently modified source files where available.
3. Show exactly 5 files and 5 folders when that many exist; otherwise show all that exist. Use a compact table with one line per entry:
   - path
   - one-line reason it matters
4. Exclude `.git`, `node_modules`, `__pycache__`, `.ipynb_checkpoints`, virtualenvs, caches, and large data directories.
5. End with: "Which one should I open or review?"

Do not modify anything. Do not run non-read-only commands. If a listing would be expensive, bound it and say so. If `$ARGUMENTS` is empty, do not guess a different project.
