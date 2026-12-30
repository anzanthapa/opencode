---
name: dispatching-parallel-agents
description: Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies; dispatch one bounded subagent per independent problem domain and integrate the results.
---

# Dispatching Parallel Agents

## Overview

Delegate independent work to specialized subagents with isolated context. Give each subagent a focused, self-contained task so it stays on scope and returns a usable result.

The agent names available in this setup are `coder`, `academic-writer`, `tex-worker`, and the `review-*` agents. Use the one that matches the domain. Do not refer to a built-in `general-purpose` agent.

**Core principle:** dispatch one agent per independent problem domain and let independent tasks run concurrently.

## When to Use

Use when:

- Two or more failures, files, modules, or analyses have different root causes
- Problems in different subsystems are independent
- Each problem can be understood without context from the others
- No shared state exists between tasks

Do not use when:

- Failures are related and fixing one might fix the others
- You need to understand the full system state first
- Tasks depend on each other or must run in order
- Agents would edit the same file or share mutable resources/state
- The work is exploratory and you do not yet know what is broken

## The Pattern

### 1. Identify independent domains

Group work by what is separate (for example, one test file per `coder` task, one manuscript section per `academic-writer` task, or one LaTeX error domain per `tex-worker` task). Confirm there is no shared state or sequential dependency.

### 2. Create focused tasks

Each subagent gets:

- **Specific scope:** one file, subsystem, section, or problem domain
- **Clear goal:** what must be true when done
- **Constraints:** what not to change or touch
- **Expected output:** a concise report of cause, changes, checks, and unresolved issues

### 3. Dispatch in parallel

Issue all independent `subagent` calls in the same response so they run concurrently:

```text
coder: "Fix failures in test file A"
coder: "Fix failures in test file B"
coder: "Fix failures in test file C"
# All three run concurrently.
```

Multiple dispatch calls in one response run in parallel; one per response is sequential. Each child has a fresh context, so include all context it needs in your prompt.

### 4. Review and integrate

When agents return:

- Read each summary
- Check for conflicting or overlapping changes
- Verify each result against its acceptance criteria
- Run or hand off the integrated checks/tests
- Report any unresolved or failed task

## Agent Prompt Structure

Good task prompts are:

1. **Focused:** one clear problem domain
2. **Self-contained:** all context needed to understand the problem
3. **Specific about output:** what the agent must return

```markdown
Fix the 3 failing tests in src/agents/agent-tool-abort.test.ts:

1. "should abort tool with partial output capture" - expects 'interrupted at' in message
2. "should handle mixed completed and aborted tools" - fast tool aborted instead of completed
3. "should properly track pendingToolCount" - expects 3 results but gets 0

These are timing/race condition issues. Your task:

1. Read the test file and understand what each test verifies
2. Identify root cause - timing issues or actual bugs?
3. Fix by:
   - Replacing arbitrary timeouts with event-based waiting
   - Fixing bugs in abort implementation if found
   - Adjusting test expectations if testing changed behavior

Do NOT just increase timeouts - find the real issue.

Return: Summary of what you found and what you fixed.
```

## Common Mistakes

- **Too broad:** "Fix all the tests" — split by independent test file/domain instead.
- **No context:** "Fix the race condition" — include the error messages, file paths, and test names.
- **No constraints:** the agent may refactor unrelated code — state what must not change.
- **Vague output:** "Fix it" — require a summary of root cause, changes, checks, and unresolved issues.
- **Shared files:** multiple agents editing the same file — keep same-file work sequential.
- **Related failures:** fixing one may fix the others — investigate together first.

## Verification

After agents return:

1. Review each summary and inspect changed files/evidence.
2. Check for conflicts or overlapping edits.
3. Run or hand off the full verification suite.
4. Spot-check for systematic errors and report unresolved task IDs/issues.

## Local Operating Rules

- Parallel read-only investigations/reviews are allowed; file edits still require `/codechange` approval for the exact plan and the applicable per-change confirmation gates.
- Do not run multiple subagents against the same file or shared mutable state. Sequence dependent work.
- Delegation counts toward the session's usage and any applicable concurrency limits (for example Hive parallel execution limits).
- Follow the nearest `AGENTS.md`, machine instructions, and data boundaries; never send research data outside approved roots.

---

Adapted from `obra/superpowers` `skills/dispatching-parallel-agents/SKILL.md` (MIT License; Copyright (c) 2025 Jesse Vincent). See `LICENSE` in this skill directory.
