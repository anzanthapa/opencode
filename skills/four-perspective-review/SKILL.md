---
name: four-perspective-review
description: You must use this when preparing, revising, or explicitly reviewing a research plan or protocol with scientific implications, to run independent reviews from neuroscientist, applied ML scientist, neuroengineer, and project architect perspectives and iterate until issues are resolved.
---

# Four-Perspective Plan Review

Run four independent, read-only reviews of a research plan or protocol, and iterate if reviewers find blocking issues. Each perspective reviews the plan separately in a fresh subagent session and returns its own verdict, findings, and required fixes. Reviews are advice for the EAU, never proof of scientific correctness.

## When to Use This Skill

Use for:
- a new research plan or protocol with scientific implications;
- a material revision to scientific assumptions, methods, interpretation, or conclusions;
- any plan the EAU explicitly asks to review from these four perspectives.

Skip for minor editorial or logistical edits. If a plan has no scientific implications, record `not applicable` explicitly rather than inventing findings.

## Reviewers

| Perspective | Subagent ID | Focus |
|---|---|---|
| Neuroscientist | `review-neuroscientist` | Research question and construct/measurement validity; cue vs. intention onset vs. movement onset; neurophysiological plausibility; artifacts and physiological confounds; controls and baselines; causal overreach; generalizability; what the data cannot answer |
| Applied ML scientist | `review-ml-scientist` | Participant/session/record split integrity; window, preprocessing, feature, or tuning leakage; baselines; metric-to-claim alignment; calibration and uncertainty; nested or held-out evaluation; distribution shift; ablations; compute and reproducibility |
| Neuroengineer | `review-neuroengineer` | End-to-end signal chain; referencing, grounding, noise, impedance; sampling, filtering, epoching, artifact handling; neural signal processing (ERP, spectral/time-frequency, EMG, connectivity/phase, decoding, SNR); neuro-specific data analysis (aggregation, exclusion rules, assumptions, effect sizes/CIs, multiple comparisons, reproducibility); synchronization and clock drift; units, channel identity, timestamps; hardware, interface, and latency constraints; safety; simulation-vs-hardware boundary |
| Project architect | `review-project-architect` | Scope and traceability; dependencies and sequencing; decision rules and precedence; provenance and versioning; file/run/output organization; acceptance criteria and verification plan; failure handling and checkpointing; resource/compute feasibility and scheduling constraints; alignment with STATUS and project constraints |

Each reviewer also checks, as applicable: research question, relevant assumptions, evidence, controls, confounders, leakage, uncertainty, and limitations. Reviewers stay within their perspective and flag out-of-scope concerns briefly.

## Protocol

1. **Confirm applicability and review scope.** Identify the plan document path, revision identifier, relevant project documentation, and any previous review record. Do not include research data unless the EAU approves it within the permitted roots.
2. **Launch four independent reviewers.** Call the `subagent` tool separately for each agent ID (in parallel if supported), with the same plan context and role-specific instructions. Reviewers do not communicate with each other, and the parent does not role-play their perspectives.
3. **Keep reviews read-only and bounded.** Reviewers do not edit files, run shell commands, submit jobs, or launch further subagents. They may read the provided plan and relevant project documentation and explore publicly available literature, standards, guidelines, and documentation as needed, including multiple public searches and following relevant links. Report source URLs/DOIs and what could not be verified; never include research data, participant information, unpublished results, private drafts, or confidential project details in external queries or uploads. If critical context or referenced files are missing, they list it under unresolved questions rather than guessing. Each reviewer runs once per round with a bounded step budget (`steps: 24`) and must return its structured report at the final step.
4. **Require the verdict and findings contract.**
   - `approve` — no blocking issues.
   - `approve with changes` — listed blocking issues must be fixed before implementation.
   - `reject` — fundamental flaw requiring redesign.
   - `not applicable` — no scientific implications, with reason.
   Each finding must state **blocking vs. recommended**, exact plan location, rationale/evidence, and expected fix. Reviewers also report scientific relevance, evidence/citations, and unresolved decisions for the EAU.
5. **Check revisions against prior findings.** When reviewing a revised plan, reviewers must confirm whether each prior blocking finding was actually resolved and flag any regressions or new issues.
6. **Consolidate without flattening disagreement.** Preserve each perspective's verdict and findings. List blocking fixes, recommended improvements, and unresolved EAU decisions. Do not average verdicts, fabricate consensus, or claim review proves scientific correctness.
7. **Iterate when errors or blocking findings arise — one round per turn, bounded.**
   - Treat `approve with changes` or `reject` as **not approved**.
   - Run only **one review round per assistant turn**: consolidate and report the verdicts/findings to the EAU, then stop. Do not autonomously revise the plan or launch another review round in the same turn; plan edits require `/codechange`, and the next round happens only after the EAU's next message or approval.
   - Revise the plan to address blocking findings (editing requires `/codechange`). For unresolved scientific choices, ask the EAU rather than guessing.
   - Obtain a focused re-review from the perspectives that raised blocking findings; obtain a full four-perspective re-review after a `reject` or any material change to scientific assumptions, methods, interpretation, or conclusions.
   - Reviewers verify prior fixes and check for new or regression issues.
   - **Round cap:** allow at most **3 review rounds total** for a plan — the initial round plus up to **2 re-review rounds** — unless the EAU explicitly authorizes additional rounds for that plan. Stop earlier if all applicable perspectives `approve`, the EAU directs stop/proceed/defer, or the same blocking findings persist with no meaningful change or new evidence (stagnation).
   - At the cap or on stagnation without approval, stop and report unresolved blocking findings, remaining disagreements, what changed across rounds, and options to the EAU. Do not start another round without explicit EAU approval.
   - Do not reset the round count by splitting or renaming the plan/revision; a genuinely new plan may start a fresh count only with EAU approval.
   - Repeat until all applicable perspectives `approve`, or the EAU explicitly decides to proceed, accept risk, or defer. Preserve any remaining disagreement.
8. **Record the review history** under `## Review record` when editing the plan document is approved:

```markdown
## Review record

### Round N of 3 — YYYY-MM-DD — plan: <path> (revision <id>)

- Neuroscientist: <verdict>
- Applied ML scientist: <verdict>
- Neuroengineer: <verdict>
- Project architect: <verdict>

**Blocking findings:**
1. <finding, location, required fix>

**Addressed in revision / remaining:**
- <finding status and revision reference>

**Unresolved EAU decisions / disagreements:**
- <decision or disagreement>

**Re-review required:** <yes/no and why>
```

9. **Stop repeating for minor edits.** Minor editorial or purely logistical edits do not need a new four-perspective round; material scientific changes do. The EAU may also request a re-review at any time.

## Self-Audit Checklist

- [ ] Applicability and review scope stated; plan path/revision identified
- [ ] Four perspectives reviewed independently in fresh sessions
- [ ] Verdicts and findings use the required contract with exact locations
- [ ] Disagreements preserved; no fabricated consensus or fictional reviews
- [ ] Revisions checked against prior blocking findings and regressions
- [ ] Only one review round run per assistant turn; no autonomous same-turn re-review loop
- [ ] Round count within the 3-round default cap (initial + up to 2 re-reviews) or explicitly extended by the EAU; stagnation stop observed
- [ ] Review history recorded under `## Review record` with round number and cap
- [ ] Data boundaries respected; no research data sent outside permitted roots
- [ ] No claim that review proves scientific correctness

## Guardrails

- Never fabricate reviews, evidence, citations, or verdicts. If a subagent is unavailable or fails, report that explicitly and wait for the EAU.
- Never run more than one review round in a single assistant turn, exceed the 3-round default cap without explicit EAU authorization, or reset the count by relabeling the plan.
- Reviews use only plan/project documentation subject to applicable machine/project data boundaries. Never send research data outside permitted roots or to third-party services; never include research data in web queries or uploads.
- Distinguish deductive/empirical evidence, interpretations, hypotheses, and speculation. Flag unsupported assumptions and missing context instead of guessing.
- Reviewer output is advice for the EAU; the EAU makes the final decision.
