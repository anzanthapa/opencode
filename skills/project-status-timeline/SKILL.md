---
name: project-status-timeline
description: You must use this when initializing, updating, validating, or rendering a project's single-file progress timeline JSON (phases, checkpoints, statuses) for project status viewers such as the Hive Manager app, including whenever a chat message adds, completes, blocks, or re-scopes a project pipeline step, phase, or checkpoint.
---

# Project Status Timeline

Maintain one canonical, machine-readable status file per project:

```text
<project>/docs/status_timeline.json
```

The JSON is the funnel from each project to status viewers and manager apps (for example the Hive Manager app) and to any generated views. Do **not** parse `STATUS.md` by default; `STATUS.md` is optional human narrative. Views (HTML dashboard, terminal viewer) are generated from the JSON only.

The JSON is **opt-in per project**: a project without `docs/status_timeline.json` is normal. A status viewer such as Hive Manager should skip it gracefully (no error, no empty placeholder unless the UI wants one) and can offer a project dropdown listing only projects that have a valid timeline; selecting a project without the file shows that no timeline is available yet. Never create the JSON merely because a manager scans the project — only when the EAU requests status tracking/update for that project.

## When to Use This Skill

- Starting a new project that needs phase/checkpoint progress tracking.
- Completing, starting, blocking, deferring, or re-scoping a task, checkpoint, or phase.
- The EAU asks for a status timeline, project dashboard, progress snapshot, or terminal timeline.
- Validating or rendering an existing `docs/status_timeline.json`.

## Canonical Schema (schema_version 1)

Required top-level fields:

- `schema_version`: `1`
- `title`, `snapshot_date`, `current_phase_id`, `current_focus`, `honest_status`
- `kpis`: non-empty list of `{ "value": "...", "label": "..." }`
- `phases`: non-empty list of phase objects

Optional top-level fields: `project`, `goal`, `tracks` (map of track ID to display label).

Phase object: `id`, `number` (nonnegative integer), `title`, `status`, `summary`, `checkpoints` (list). Checkpoint object: `id`, `status`, `date`, `title`, `summary`, optional `track` (default `general`), optional `details` (list of evidence/artifact path strings).

Statuses: `done`, `review`, `blocked`, `next`, `pending`, `deferred`, `future`.

See `references/schema.md` for full validation rules and an example in `templates/status_timeline.example.json`. The bundled validator accepts PerNeMo's existing `docs/status_timeline.json` shape.

## Update Rules

- The JSON is the source of truth. Do not require or rewrite `STATUS.md`.
- Record only verified facts and artifact/report paths. Never include research data, secrets, credentials, or unverified results.
- Never mark work `done` unless it was actually completed and observed. Use `review` when work awaits review/approval, `next` for the immediate next action, `blocked` for blockers, and `deferred`/`future` for postponed/planned work.
- Preserve stable checkpoint/phase IDs across updates; avoid duplicate IDs.
- Set `snapshot_date` (YYYY-MM-DD) and keep `current_phase_id` pointing to an existing phase.
- Keep summaries concise; put evidence paths in `details`.
- Any edit requires an approved `/codechange` plan, as required by project/machine rules.

## Chat Pipeline Sync

Whenever the conversation adds, changes, blocks, completes, or re-scopes an overall project pipeline step, phase, task/checkpoint, goal, or blocker:

- Check whether that project has an existing `docs/status_timeline.json`. This check is part of normal chat follow-through, not only an explicit "update the timeline" request.
- If the JSON exists and the change is substantive, update it (or propose the exact minimal change and wait for `/codechange`) to reflect the new/changed step: add a phase/checkpoint with a stable new ID, accurate status (`next` for the immediate next action, `pending` for planned, `future` for later, `review` when awaiting review, `done` only when verified), evidence paths, and update `snapshot_date`/`current_focus` if needed.
- If the project has no `docs/status_timeline.json`, do not auto-create it; mention that timeline tracking is optional unless the EAU asks to initialize it.
- Ignore exploratory brainstorming that does not change the actual pipeline. Batch multiple changes from one turn into one minimal JSON update and preserve existing IDs and unrelated entries.

## Protocol

1. **Locate the project and file.** Determine the project root (do not assume cwd); default path is `<project>/docs/status_timeline.json`. Follow project/global rules (read project `AGENTS.md` if present).
2. **Initialize or update the JSON.** Create the file if missing or apply a minimal targeted update for the requested change. Keep keys/statuses exactly within the schema.
3. **Validate.** Use the bundled validator (read-only; no writes):

   Use the Python interpreter required by the active project/machine rules (for example, a machine instruction file may require a specific environment interpreter), preserving no-bytecode behavior:

   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 \
     <skill-dir>/scripts/status_timeline.py validate \
     <project>/docs/status_timeline.json
   ```

   Fix validation errors before continuing.
4. **Render optional views from the JSON only.**
   - Terminal interactive viewer (read-only; writes nothing): `show` with `--plain` for a non-interactive snapshot.
   - Standalone HTML dashboard: `render-html` writes the output file. Because it writes a file, hand the command to the EAU with the required **🟨 RUN THIS** marker unless already covered by the approved plan.

   Interactive viewer keys: `j`/`k`/arrows move; `Enter`/`Space` toggle evidence; `PgUp`/`PgDn` scroll; `t` cycle track filter; `s` cycle status filter; `r` reset; `R` reload updated JSON from disk without quitting (invalid JSON keeps current view and reports the error); `p` plain snapshot; `q` quit.
5. **Report compactly.** State: project, file path, current phase, checkpoints added/updated, blockers, next step, whether validation/rendering ran. Never claim validation/render succeeded without observed output.

## Safety and Scope

- Do not modify files without `/codechange`; do not run write commands or `render-html` for the EAU.
- Do not move or copy research data; only reference approved artifact paths.
- Do not weaken schema/status meanings to make a project look further along.
- If the project has no legitimate scientific/compute status to report, say so rather than inventing checkpoints.
- A missing `docs/status_timeline.json` is valid and means the project does not opt into timeline tracking; do not treat it as an error, and do not create it without an approved `/codechange` plan.
