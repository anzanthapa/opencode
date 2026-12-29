---
name: manuscript-writer
description: Use when assembling, outlining, or revising a complete scientific manuscript or its submission package — including whole-manuscript cohesion and flow review — title, abstract, IMRaD sections, figure/table placement, reporting guidelines, authorship/funding/COI statements, cover letter, or point-by-point response to reviewers. Delegates prose to academic-writing and LaTeX mechanics to tex-project.
---

# Manuscript Writer

## Scope

Use for whole-manuscript construction and submission workflows. For sentence-level prose only, use `academic-writing`; for `.tex` project mechanics, use `tex-project`. For claim-architecture, scientific-narrative, overclaiming, or Results-restructuring audits, load `manuscript-optimizer` before coherence/flow review. For figure-first planning, panel structure, or code-versus-draw.io figure production routing, load `manuscript-figures`. For purely technical LaTeX compile-error, label/cross-reference, BibTeX formatting, template, or packaging fixes, use `tex-worker`; `tex-project` remains the shared technical standard.

## Workflow

1. **Require the focus brief.** Get the focus brief from `academic-writing` (venue/type, audience, research question, contribution, scope, claims → evidence, constraints). If it is missing, load `academic-writing` and build it first. Ask the EAU only for unresolved decisions.
2. **Outline before drafting.** Choose the structure the venue and study type require; show the outline and each section's purpose before writing prose.
3. **Plan figures before prose when figures are in scope.** Load `manuscript-figures`, list whole figures first (each mapped to one primary claim), then define panels, panel roles, data sources, and the production route (code-generated versus draw.io assembly). Do not start with one plot per analysis.
4. **Map claims to evidence by section.** For each section, list the claims and the verified source or project artifact supporting each; keep interpretations and hypotheses separate.
5. **Route evidence needs while drafting.** Load `literature-review`, `research-synthesis`, `systematic-review`, or `research-methodology` via the routing rules in `academic-writing`. Load `academic-writing` for prose and `tex-project` when editing `.tex` files, bibliography keys, labels, or cross-references.
6. **Check reporting guideline fit.** Identify the study type and relevant guideline; verify items against the manuscript rather than merely claiming compliance, and cite the guideline where the venue expects it.
7. **Assemble ethics and back matter with the EAU.** Ask for authors/affiliations and confirmation they meet ICMJE authorship criteria, CRediT roles, ethics/consent statements, funding, conflicts of interest, acknowledgements, data/code availability, registration when applicable, and the venue's AI-use disclosure policy. Never invent these.
8. **Prepare submission artifacts.** Write a cover letter and, when revising, point-by-point responses that describe only actual changes.
9. **Run whole-manuscript cohesion and flow review.** Complete the review described below before presenting any complete manuscript or revised manuscript; propose fixes rather than editing without approval.
10. **Self-check before delivering.** Run the checklist at the end.

## Default section map (neuro/BCI example)

Title → Abstract (`<N>` words, venue limit) → Keywords → Introduction (background, gap, question) → Methods (participants; EEG/EMG acquisition; preprocessing; decoding/statistics) → Results (primary outcome, secondary outcomes, figures/tables) → Discussion (interpretation, comparison with prior work, limitations, conclusion) → Back matter (CRediT, funding, COI, acknowledgements, data/code availability).

Adapt to the venue's template and study type; never force IMRaD onto a format that does not use it.

## Title, abstract, and section strategy

- **Title**: carry the single central contribution; avoid claims the data cannot support.
- **Abstract**: context/gap → approach/question → key findings → conclusion/implication, within the venue word limit; no citations unless the venue allows them; numbers must match the main text.
- **Abstract skeleton example (neuro/BCI; placeholders)**: gap `<problem in <population>>` → aim `<question>` → method `<approach/cohort>` → result `<estimate with interval, n>` → implication `<bounded conclusion>`.
- **Results**: order declarative claims that support the central contribution; use subsection headings or topic sentences that state each finding; point to figures/tables; keep interpretation out.
- **Figures and tables**: title/caption should communicate the takeaway; legend/method details explain how it was obtained; define abbreviations; check numbering and in-text callouts. Follow `manuscript-figures` for figure-first panel architecture, panel content, and the code-generated versus draw.io production route.
- **Discussion**: summarize findings → interpret against prior literature → limitations → contribution and implications; introduce no new results.

## Reporting guideline lookup

| Study type | Guidance |
|---|---|
| Randomized trial | CONSORT |
| Observational study | STROBE |
| Systematic review | PRISMA |
| Prediction/prognostic model | TRIPOD+AI |
| Case report | CARE |

Find current guidelines via the EQUATOR Network (equator-network.org/reporting-guidelines). Guideline choice is illustrative; confirm the venue's requirements.

## Ethics and submission requirements

- Ask the EAU to confirm authorship against ICMJE criteria and assign CRediT roles ([CRediT](https://credit.niso.org/)); never invent authors, affiliations, or roles.
- Ask the EAU for ethics/IRB approval and consent statements, funding, conflicts of interest, acknowledgements, data/code availability, trial/registration details when applicable, and the venue's AI-use disclosure policy.
- Cite the reporting guideline the study follows and complete the venue's required checklist.

## Example reviewer response item (placeholders only)

- Reviewer comment R1.2: "<comment>"
- Response: "We thank the reviewer. We added <analysis/sensitivity check> and clarified <point>."
- Change: `<file>:<lines>` — <one-line description of the actual change>. If no change was made, state that directly and give the scientific reason.

## Boundaries

- Follow AGENTS.md: no edits without `/codechange`; no data transfer outside approved roots; never send research data to external services.
- Never fabricate authors, affiliations, CRediT roles, funding, conflicts, acknowledgements, citations, results, or reviewer-response details.

## Self-check

- [ ] Focus brief satisfied; title and abstract meet venue limits and abstract numbers match the main text.
- [ ] Every factual claim sourced or traced; interpretations and hypotheses labeled.
- [ ] Figures/tables have conclusion-oriented captions and correct in-text callouts.
- [ ] Figure/panel plan exists: each figure carries a defined claim, each panel has a role and source, and code-generated versus draw.io assembly is explicit.
- [ ] No invented authors, funding, COI, citations, or results; ethics/IRB, authorship/CRediT, funding/COI, and data availability entries supplied by the EAU and complete.
- [ ] Reporting-guideline items verified against the text and the guideline cited where required.
- [ ] In-text citations and bibliography entries match `tex-project`'s citation standard and venue style; every `\cite` key resolves; skipped or missing entries reported.
- [ ] Cohesion review completed; blocking findings resolved or reported; unresolved items listed.
- [ ] Change locations in the response letter match actual edits.
- [ ] AGENTS.md boundaries respected.

## Whole-manuscript cohesion and flow review

Run before delivering or re-delivering any complete manuscript, and whenever the EAU asks for cohesion or flow analysis. Inspect read-only first; proposed fixes require `/codechange` and the per-change confirmation gate.

1. **Read in order:** title, abstract, introduction, methods, results, discussion, back matter, figure/table captions, and supplement when in scope.
2. **Reverse outline:** one-line claim or summary for every paragraph, with `file:line` or section location; verify order, unity, and that each opening matches the paragraph's role.
3. **Central thread:** trace the research question, central contribution, and key claims across title, abstract, introduction, results, discussion, and conclusion; flag drift, contradictions, duplicated claims, and claims not supported by the text or evidence.
4. **Flow:** check section order, function, tense, section-to-section handoffs, paragraph order, repetition/zig-zag, and given-new links using `academic-writing`'s flow rules.
5. **Consistency:** check terminology and abbreviations, numbers/statistics across abstract/text/figures/tables, figure/table callouts and numbering, and citation/reference keys and bibliography consistency.
6. **Report findings** by `file:line` with severity `blocking`, `should-fix`, or `polish` and a concrete suggested fix; separate confirmed problems from suggestions; state explicitly if there are no blocking findings.
7. **Re-review after fixes:** once approved edits are applied, repeat the reverse outline and checks to verify fixes and catch regressions; report unresolved items rather than iterating silently.

### Cohesion review output template
- Reverse outline: <section → paragraph summaries>
- Blocking: <findings with file:line + fix, or "none">
- Should-fix: <findings with file:line + fix, or "none">
- Polish: <findings with file:line + fix, or "none">
- Unresolved / needs EAU: <items, or "none">

## Per-change confirmation gate
- `/codechange` (AGENTS.md) is still required first.
- Whenever the EAU asks the agent to make a change itself, before each individual change use the `question` tool showing the exact file and exact change, and ask: "Do you really want to make this change?"
- Offer exactly three answers:
  1. `Yes`
  2. `No`
  3. `No and why?` — the EAU states the reason; record it and stop that change.
- Apply the change only on `Yes`. Never treat this gate as replacing `/codechange` or any other AGENTS.md rule.
