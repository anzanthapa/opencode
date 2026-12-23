---
description: Review current code and its dependent files for redundancy, logic, and structure.
---

Review the code the EAU is currently working on, plus its dependencies and dependents. Use only read-only inspection; do not edit anything.

Target: `$ARGUMENTS` if provided. Otherwise infer from `git status` (modified, staged, and untracked source files). If there is no clear single target, ask the EAU which file to review; do not guess.

1. Read the target file(s) fully.
2. Trace dependencies: imports/includes/requires, relative modules, shared utilities, config files, and tests. For notebooks, parse the code cells. Include reverse dependencies (files that import the target) when easy to find.
3. Review in this order:
   - **Computational redundancy:** repeated calculations, duplicate preprocessing, repeated I/O or re-fitting, loops that can be vectorized, caching opportunities, duplicated code paths.
   - **Logic:** correctness, edge cases, control flow, data leakage, normalization placement, train/test contamination, error handling, label alignment.
   - **Structure:** modularity, function/class boundaries, coupling, naming, file layout, hardcoded config, testability, cross-file duplication.
4. Report findings by `file:line` with severity (bug, risk, cleanup) and a concrete suggested fix. Separate confirmed bugs from suggestions.
5. List the exact test/lint/verification commands for the EAU to run. Do not run non-read-only commands.

If a dependency lies outside the approved paths, ask the EAU before reading it.
