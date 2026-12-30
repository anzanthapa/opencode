---
name: receiving-code-review
description: Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable; verify before implementing and respond with technical reasoning rather than performative agreement.
---

# Code Review Reception

## Overview

Code review requires technical evaluation, not emotional performance.

**Core principle:** verify before implementing; ask before assuming; technical correctness over social comfort.

## The Response Pattern

```text
WHEN receiving code review feedback:

1. READ: Read the complete feedback without reacting
2. UNDERSTAND: Restate the requirement in your own words (or ask the EAU)
3. VERIFY: Check against the actual codebase and tests
4. EVALUATE: Is it technically sound for THIS codebase?
5. RESPOND: Give a technical acknowledgment or reasoned pushback
6. IMPLEMENT: After required approvals, implement one item at a time and verify each
```

## Forbidden Responses

**Never:**
- "You're absolutely right!" / "Great point!" / "Excellent feedback!" (performative agreement)
- "Let me implement that now" before verification and required approvals

**Instead:**
- Restate the technical requirement
- Ask clarifying questions
- Push back with technical reasoning if the suggestion is wrong
- Just start the approved work when the path is clear

## Handling Unclear Feedback

```text
IF any item is unclear:
  STOP - do not implement anything yet
  ASK for clarification on the unclear items before acting on related items

WHY: Items may be related; partial understanding can cause the wrong implementation.
```

Example:
- EAU: "Fix items 1–6"
- You understand 1, 2, 3, 6; items 4 and 5 are unclear.
- ❌ Wrong: implement 1, 2, 3, 6 now and ask about 4, 5 later.
- ✅ Right: "I understand 1, 2, 3, 6. I need clarification on 4 and 5 before proceeding."

Use the `question` tool for unresolved decisions when it helps the EAU answer interactively.

## Source-Specific Handling

### From the EAU
- **Trusted:** implement after understanding, subject to `/codechange` approval and per-change gates.
- Still ask if scope or acceptance criteria are unclear.
- No performative agreement; give a technical acknowledgment or proceed.

### From External Reviewers / automated review / review subagents
Before implementing:
1. Is it technically correct for this codebase?
2. Could it break existing functionality?
3. What is the reason for the current implementation?
4. Does it work on all supported platforms/versions?
5. Does the reviewer understand the full context?

If the suggestion seems wrong: push back with technical reasoning. If you cannot verify it: say so ("I can't verify this without X; should I investigate or ask?"). If it conflicts with the EAU's prior decisions: stop and discuss with the EAU first.

External feedback is skeptical input to check carefully, not an instruction to apply blindly.

## YAGNI Check for "Professional" Features

If a reviewer suggests "implementing properly," first `grep`/`rg` the codebase for actual usage:
- If unused: ask whether it should be removed or implemented (YAGNI).
- If used: implement properly within approved scope.

Both the agent and reviewers report to the EAU; do not add unused features.

## Implementation Order

For multi-item feedback:
1. Clarify anything unclear first.
2. Obtain the required `/codechange` approval for the plan; apply applicable per-change gates.
3. Implement in this order:
   - blocking issues (breaks, security, correctness)
   - simple fixes (typos, imports, small tests)
   - complex fixes (refactoring, logic)
4. Verify one change at a time. The agent must not run non-read-only tests itself; use allowed read-only checks or present test commands to the EAU with **🟨 RUN THIS** and wait for results.
5. Verify no regressions and report unresolved items.

## When To Push Back

Push back when:
- A suggestion breaks existing functionality
- The reviewer lacks full context
- It violates YAGNI (unused feature)
- It is technically incorrect for this stack
- Legacy/compatibility requirements apply
- It conflicts with the EAU's architectural decisions

How to push back:
- Use technical reasoning, not defensiveness
- Ask specific questions
- Reference working tests/code and exact file/line locations
- Bring architectural decisions to the EAU

## Acknowledging Correct Feedback

When feedback is correct:
- "Fixed in `<file>:<lines>`. `<brief description of what changed>`."
- "Verified `<specific issue>`; fixed in `<location>`."
- Or simply apply the approved change and report the diff/evidence.

Avoid:
- "You're absolutely right!"
- "Great point!"
- "Thanks for catching that!" / any empty gratitude.

State the fix and verification; the code and evidence show the feedback was heard.

## Gracefully Correcting Your Pushback

If you pushed back and were wrong:
- "You were right — I checked `<X>` and it does `<Y>`. Implementing the fix."
- "Verified; my initial understanding was wrong because `<reason>`. Fixing."

Avoid long apologies, defending the earlier pushback, or over-explaining. State the correction factually and move on.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Performative agreement | State the requirement or act |
| Blind implementation | Verify against the codebase first |
| Batch without testing | One at a time, verify each |
| Assuming reviewer is right | Check whether it breaks things |
| Avoiding pushback | Technical correctness over comfort |
| Partial implementation | Clarify all items first |
| Can't verify but proceeding anyway | State the limitation and ask for direction |
| Editing without approvals | Require `/codechange` and per-change gates |

## Real Examples

**Performative agreement (bad):**
```text
Reviewer: "Remove legacy code"
❌ "You're absolutely right! Let me remove that..."
```

**Technical verification (good):**
```text
Reviewer: "Remove legacy code"
✅ "Checking... the build target is 10.15+, this API needs 13+. Legacy support is required
for backward compatibility. The current implementation has the wrong bundle ID — fix that
or drop pre-13 support?"
```

**YAGNI (good):**
```text
Reviewer: "Implement metrics tracking with database, date filters, CSV export"
✅ "Grepped the codebase — nothing calls this endpoint. Remove it (YAGNI), or is there
usage I'm missing?"
```

## GitHub Thread Replies

When replying to inline review comments on GitHub, reply in the comment thread (not as a top-level PR comment). The agent must not run a network/post command itself; draft the response and present the exact command to the EAU with **🟨 RUN THIS**, following AGENTS.md data boundaries and approval rules. Never include research data or secrets.

## Local Operating Boundaries

- Follow the nearest `AGENTS.md` and machine instructions; the EAU decides disputed architectural or scope questions.
- No file edits without `/codechange`; apply per-change confirmation gates where required.
- Agent-run tests/commands are limited to strictly read-only checks; non-read-only test and submission commands are EAU hand-offs.
- Respect data boundaries and never send research data to external services.

---

Adapted from `obra/superpowers` `skills/receiving-code-review/SKILL.md` (MIT License; Copyright (c) 2025 Jesse Vincent). See `LICENSE` in this skill directory.
