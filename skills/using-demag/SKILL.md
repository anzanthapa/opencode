---
name: using-demag
description: Use when starting a task or conversation to check for applicable local skills before responding or acting; establishes the skill-first workflow and requires invoking relevant or requested skills.
---

# Using Local Skills (using-demag)

<SUBAGENT-NOTE>
If you were dispatched as a subagent for a specific task, follow your own agent prompt's required skill-loading list. This skill governs primary sessions and any agent that has not been given explicit skill instructions.
</SUBAGENT-NOTE>

## The Rule

**Check for and invoke relevant or requested skills BEFORE responding or acting** — including clarifying questions, exploring the codebase, or checking files. If a skill turns out not to fit the situation after you read it, you do not have to use it.

In OpenCode, skills are loaded with the `skill` tool using their exact IDs. Announce which skills you are using and follow their instructions. If a skill has a checklist, track its items.

## When a skill applies, use it

If there is even a small chance a skill applies to the task, load it and check. Do not rationalize skipping it. Read the current skill file rather than relying on memory.

If a task is explicitly covered by an agent prompt (for example `academic-writer`, `coder`, `tex-worker`), follow that prompt's required skill list in addition to this skill.

## Local skill examples

- Academic writing or manuscript prose → load `academic-writing` and `clarity-and-grace`; use `manuscript-optimizer`, `manuscript-writer`, or `manuscript-figures` as appropriate.
- Literature, references, or synthesis → load `literature-review`, and `research-synthesis`/`systematic-review`/`research-methodology` as needed.
- Coding, debugging, or scientific analysis → load `scientific-coding`; use `receiving-code-review` when handling review feedback.
- Technical LaTeX/BibTeX issues → load `tex-project` or route to `tex-worker`.
- HPC tests, sweeps, real batch runs, or GPU work on Hive → load `hive-parallel-execution`.
- Multiple independent tasks → load `dispatching-parallel-agents`.
- Research planning/design/review → `research-manager`, `first-principles`, `research-methodology`, or `four-perspective-review`.
- Project phase/status changes → check `project-status-timeline`.
- OpenCode configuration or usage questions → load `opencode`.

## Red flags

These thoughts mean stop and check for a skill:

| Thought | Reality |
|---|---|
| "This is just a simple question" | Questions are tasks. Check for applicable skills. |
| "I need more context first" | Skill check comes before clarifying questions. |
| "Let me explore the codebase first" | Skills tell you how to explore. Check first. |
| "I can check files quickly" | Check for applicable skills before acting. |
| "Let me gather information first" | Skills guide how to gather information. |
| "This doesn't need a formal skill" | If a relevant skill exists, use it. |
| "I remember this skill" | Skills change. Read the current version. |
| "This doesn't count as a task" | Any action is a task. Check for skills. |
| "The skill is overkill" | Simple tasks become complex. Use the relevant skill. |
| "I'll just do this one thing first" | Check before doing anything. |
| "This feels productive" | Undisciplined action wastes time. Skills prevent this. |
| "I know what that means" | Knowing the concept is not the same as using the skill. |

## Precedence and boundaries

- `AGENTS.md`, machine instructions, project instructions, and explicit EAU directions take precedence over skills.
- Skills never override `/codechange`, per-change confirmation gates, approval requirements, compute/offloading rules, or data boundaries.
- If a skill conflicts with AGENTS.md or a direct EAU instruction, follow the more restrictive rule and report the conflict rather than working around it.
- Do not skip required skill loading unless the EAU explicitly directs it or another controlling rule requires it.

---

Adapted from `obra/superpowers` `skills/using-superpowers/SKILL.md` (MIT License; Copyright (c) 2025 Jesse Vincent). See `LICENSE` in this skill directory.
