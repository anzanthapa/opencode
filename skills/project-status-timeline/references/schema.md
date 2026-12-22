# Status Timeline JSON Schema (schema_version 1)

Canonical path: `<project>/docs/status_timeline.json`.

The file is optional per project. A missing file means the project does not opt into timeline tracking; a status viewer or manager app (for example Hive Manager) should skip it gracefully rather than error. The app can show a project dropdown listing projects with a valid timeline and show a "no timeline available" state for a project without one.

## Top level

| Field | Required | Notes |
|---|---|---|
| `schema_version` | yes | Must be `1` |
| `project` | no | Short project ID/name |
| `title` | yes | Dashboard title |
| `goal` | no | One-sentence project goal |
| `snapshot_date` | yes | Non-empty string, use `YYYY-MM-DD` |
| `current_phase_id` | yes | Must match a phase `id` |
| `current_focus` | yes | Current work summary |
| `honest_status` | yes | Explicitly honest status caveat |
| `tracks` | no | Object mapping track ID -> display label |
| `kpis` | yes | Non-empty list of `{value, label}` strings |
| `phases` | yes | Non-empty list of phase objects |

## Phase

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Unique non-empty string |
| `number` | yes | Nonnegative integer |
| `title` | yes | Non-empty string |
| `status` | yes | One of the allowed statuses |
| `summary` | yes | Non-empty string |
| `checkpoints` | yes | List of checkpoint objects (may be empty for a future phase) |

## Checkpoint

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Unique across the whole file |
| `track` | no | Non-empty string; defaults to `general` in viewers if omitted |
| `status` | yes | One of the allowed statuses |
| `date` | yes | Non-empty string, use `YYYY-MM-DD` |
| `title` | yes | Non-empty string |
| `summary` | yes | Non-empty string |
| `details` | no | List of non-empty evidence/artifact path strings |

## Allowed statuses

`done`, `review`, `blocked`, `next`, `pending`, `deferred`, `future`

## Track labels

If `tracks` is omitted, viewers derive track IDs from checkpoints and display the raw IDs. Provide `tracks` for nicer labels:

```json
"tracks": {
  "thapa": "Thapa2025",
  "way": "WAY-EEG-GAL",
  "models": "Models & app",
  "governance": "Shared / governance"
}
```

## Validation rules

- Required strings must be non-empty after stripping whitespace.
- Phase IDs and checkpoint IDs must be unique.
- Phase `number` must be a nonnegative integer (booleans are rejected).
- `current_phase_id` must match an existing phase ID.
- Every status must be in the allowed status list.
- `details` must be a list of non-empty strings.
- Fail loudly on the first violation with the JSON location in the error message.

## Minimal example

```json
{
  "schema_version": 1,
  "project": "ExampleProject",
  "title": "ExampleProject Status Timeline",
  "goal": "Example goal",
  "snapshot_date": "2026-12-20",
  "current_phase_id": "phase-1",
  "current_focus": "Phase 1 work in progress",
  "honest_status": "No validated results yet.",
  "tracks": {"core": "Core work"},
  "kpis": [{"value": "0", "label": "validated results"}],
  "phases": [
    {
      "id": "phase-0",
      "number": 0,
      "title": "Scoping",
      "status": "done",
      "summary": "Scope defined.",
      "checkpoints": [
        {
          "id": "p0-scope",
          "track": "core",
          "status": "done",
          "date": "2026-12-18",
          "title": "Scope documented",
          "summary": "Written scope approved.",
          "details": ["docs/scope.md"]
        }
      ]
    }
  ]
}
```
