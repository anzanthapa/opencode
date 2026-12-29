---
name: manuscript-figures
description: Use when planning, designing, revising, or rendering scientific manuscript figures and panels — building figure-first/panel architecture, specifying panel content and data sources, choosing code-generated versus draw.io assembly, and preparing publication-ready panel assets or composites. Complements manuscript-optimizer, manuscript-writer, academic-writing, and scientific-coding.
---

# Manuscript Figures

## Scope and handoff

Use this skill for figure-first architecture, panel planning, and figure production. Load `manuscript-optimizer` first for claim architecture when the manuscript itself is being structured; use `manuscript-writer` for whole-manuscript placement and submission materials, `academic-writing` for captions and prose, `scientific-coding` for analysis/plot code, and `tex-project` for LaTeX inclusion.

## Core principle: figure-first, then panels

Think from the perspective of complete figures first, and treat panels as optional components of a figure.

1. **Start from claims and evidence.** Map each proposed figure to one primary claim, question, or comparison. Decide the number and order of whole figures before deciding how many panels any figure needs. If a draft has one plot per analysis, regroup around the scientific argument.
2. **One figure, one job.** A figure should carry a single primary message. If panels support different claims, split them into separate figures; if a panel does not add necessary evidence, move it to Supporting Information or drop it.
3. **Panels only when appropriate.** Use panels when several pieces of evidence together form one argument — for example setup, representative example, quantification, control, and interpretation. Panels are not decorative and must not duplicate one another.
4. **Figure brief before rendering.** For every figure, write a short brief: tentative number/title, primary claim or question, panel list (`(a)`, `(b)`, ...), each panel's role, data source (file/table/columns or analysis), plot type, axes/units, statistics/uncertainty, annotations, shared legends/color scales, and production route. Mark panels that need new analysis as `requires analysis`; never invent data or results.
5. **Plan main figures and supporting figures separately.** Keep submission-critical evidence in main figures; move exhaustive per-condition detail, diagnostics, and sensitivity checks to supplementary figures unless they carry the central claim.

## Panel design

- Give each panel one main point and make its purpose clear in the label/title and caption note.
- Include uncertainty, sample size, or assessability/missingness where relevant; do not hide excluded or non-assessable cases. Preserve genuinely unavailable categories visibly rather than dropping them silently.
- Use consistent panel labels, terminology, abbreviations, units, method order, and colors across panels and figures. Prefer color-blind-safe palettes and keep one method-to-color mapping across the paper.
- Avoid visually misleading scales or annotations; state shared versus independent limits clearly.
- If a panel needs new computation, define the panel question and required metric before writing code, and handle scientific correctness per `scientific-coding`.

## Production route: code versus draw.io

Choose the least complicated reliable route and state it in the figure brief.

**Generate in code when straightforward:**
- Standard plots, distributions, heatmaps, matrices, timelines, multi-panel chart grids, and simple layouts can be generated completely in code (for example matplotlib).
- Code should produce both the individual panel assets when useful and the final composite figure, with saved files checked visually for clipping, overlap, missing labels, and consistency.
- Save figures without displaying them unless project rules say otherwise; keep the generating script reproducible.

**Generate panel assets for draw.io when the whole figure is complex:**
- Use draw.io (with the EAU doing the manual editing) for anatomical or conceptual schematics, workflow diagrams, mixed-media layouts (images plus plots), non-grid/freehand annotations, graphical abstracts, or layouts requiring precise manual alignment.
- Code generates the individual panel chart assets only, then provides a **panel manifest/spec**: panel letter, asset path, source data/analysis, intended size/aspect ratio, labels/annotations needed, and any shared styling requirements.
- Do not force a diagram-heavy figure into code if draw.io is the better tool, and do not claim a full assembled figure exists until it has been produced and verified. When uncertain, propose both routes and ask the EAU.

## Output and provenance

- Keep the generating code, figure brief, panel manifest, source paths/columns/settings, and exported figure files organized per project conventions.
- Export charts as vector formats (PDF/SVG) where possible plus high-DPI raster (PNG/TIFF) as the venue requires. Verify rendered outputs before calling them ready.
- Record whether each figure/panel is draft, reviewed, or final; keep figure numbers, captions, and source data consistent with the manuscript.
- Never fabricate results or present illustrative/schematic data as measured data; label illustrative elements explicitly where used.

## Figure guide Markdown (approval and four-perspective review required)

Figure-generation scripts produce the figure/panel assets only. They must **not automatically generate a figure guide document**.

After the figures are generated and verified, stop and use the `question` tool (never plain chat text) to ask the EAU whether they want a manuscript figure guide Markdown file (`FIGURE_GUIDE.md`). The question must offer clear options such as:
1. `Generate guide Markdown`
2. `No guide Markdown`
3. `Generate with changes` (with a free-text reason/request)

Do not create any guide file until the EAU selects an affirmative option. If approved, the agent must:
1. Visually inspect every generated figure/panel and read the corresponding verified source tables.
2. Analyze the actual observations (with numerical values, ranges/counts, uncertainty or assessability notes where relevant).
3. Write each figure’s intended manuscript meaning/claim, panel-by-panel interpretation, caveats, and explicit panel references and filenames.
4. Include a verified references section: real literature citations with DOI/identifier where available (never invented) plus source-data/panel references when useful.
5. Write the guide as Markdown (for example `FIGURE_GUIDE.md`) in the figure output directory, verify that it contains the promised sections, and report its exact path.
6. Keep guide claims scoped to the actual data (for example single-subject draft data) and clearly separate observations from interpretation.
7. Trigger a four-perspective review of the guide: load `four-perspective-review` and launch the four reviewer subagents (`review-neuroscientist`, `review-ml-scientist`, `review-neuroengineer`, `review-project-architect`) separately on `FIGURE_GUIDE.md`. Run one review round per assistant turn, report each verdict and blocking finding, and stop; do not revise and re-review in the same turn. Record the review outcome in the guide's `## Review record` when edits are authorized; unresolved disagreements stay visible.

## Workflow

1. Read the nearest project instructions, verified analysis outputs, and (when available) the manuscript claim architecture/focus brief.
2. Draft the figure/panel inventory: figure number/title, claim, panel list with roles, data sources, and candidate production route. Present priorities or alternatives to the EAU when figure choices are still open.
3. For each figure being produced, finalize the figure brief and route; implement straightforward code-generated panels/composites or hand off panel specs for draw.io assembly.
4. Verify rendered outputs and report exact paths, what was checked, and any panels still needing data, analysis, or manual assembly.
5. **Stop and ask via the `question` tool** whether the EAU wants a detailed Markdown figure guide (`FIGURE_GUIDE.md`); do not create it automatically.
6. If approved, inspect/analyze the figures and verified results, write the observations, plot intentions, panel references, caveats, and verified references to `FIGURE_GUIDE.md`, and report its path.
7. Trigger one round of four-perspective review of `FIGURE_GUIDE.md` using `four-perspective-review` and the four reviewer subagents; report verdicts/findings and stop for EAU decisions before revising or re-reviewing.
8. Pass caption/legend needs and verified numerical summaries to `academic-writing`/`manuscript-writer`; keep all reported numbers traceable to source outputs.

## Boundaries

- Follow `AGENTS.md`: no file creation/editing without `/codechange` for the approved plan; respect data boundaries and approval rules.
- Do not send research data or figures to external services. Draw.io editing is manually performed by the EAU unless explicitly authorized otherwise.
- Do not invent panels, data, statistics, or verification. Distinguish existing outputs from proposed/new analyses.
