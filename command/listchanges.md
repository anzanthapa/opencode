---
description: Summarize pending proposed changes and resolve outstanding decisions.
---

Review the current conversation and list the pending proposed changes as numbered items, including the affected files and what would change in each. Distinguish changes already completed from those still pending, and do not invent a plan if none has been discussed.

If decisions needed to finalize the plan remain unresolved, do not present a specific `/codechange` plan yet. First use the `question` tool to ask the EAU the needed decisions interactively. For each decision, provide the 3 best options ranked best-first (label the top option "(Recommended)"), each with a short description, and rely on the tool's automatic "Type your own answer" field for the EAU's own custom answer. Wait for the EAU's answers, then present the specific plan. Once the plan is specific and all decisions are resolved, ask the EAU for `/codechange` to approve that plan.

Do not modify files or run non-read-only commands. Invoking `/listchanges` does not itself approve any changes. Follow AGENTS.md, including its scope and confirmation requirements.
