# Section Contracts

Each manuscript position has a specific job. Format details — abstract length and structure, citations in the abstract, title length, heading rules, Methods placement, and display-item limits — come from the target journal's current guide. Never import a generic format by default; record unverified format requirements as unchecked.

## Readers

Three readers decide what a paper must say:

- **Editor:** decides whether the paper goes to review; reads Title, Abstract, the opening of the Introduction, and the cover letter. The problem must matter to the journal's readers, and the advance must be clear.
- **Reviewer:** specialist who checks the evidence in Results, Methods, legends, and Supporting Information, and tests every claim in the front matter against it.
- **Broad peer:** scientist outside the subfield who reads after publication; reads Title, Abstract, figures, and the opening and closing moves of each section.

Broad positions are written for the editor and broad peer: Title, whole Abstract, first and final Introduction paragraphs, first and last sentences of each Results subsection, and the opening and closing of the Discussion. Technical positions serve the reviewer: the body of Results subsections, Methods, legends, and Supporting Information.

Broad accessibility is framing, not deleting technical terms. A broad position meets its reader when:

1. The reader meets their problem by the end of the second sentence: a specific problem they recognize as theirs, in the target reader's terms.
2. The method is introduced by what it does before how it works.
3. Success is measured against what the reader relies on, when the data allow it.
4. Findings are stated as what was predicted or recovered, with numbers kept and units the reader can judge.
5. A scientist from another field can say after one read what problem was addressed, what was found, and why it matters.

Precision is not traded for accessibility. Technical support belongs in technical positions, and no claim may exceed the evidence.

## Dependency order

Positions restate claims settled elsewhere:

> figures and evidence → Results → Discussion → Introduction → Abstract → Title

1. A request for a downstream position stays narrow. If the requested position depends on an unsettled upstream result, keep unsupported claims out or mark them pending and name the dependency.
2. When an upstream claim changes, recheck the downstream positions that restate it: Discussion opening, final Introduction paragraph, Abstract, Title, and affected legends.
3. No position claims more than its upstream supports. The Title is no stronger than the Abstract, and the Abstract is no stronger than the Results.

## Title

- **Job:** name the central finding or question at the highest level the evidence supports.
- **Depends on:** the main claim, compressed in the Abstract.
- **Meets the contract when:** the focus follows concept or finding > framework name > implementation; a broad peer knows the question or capability after one pass; terms match what intended readers search for.
- **Method papers:** the title names the task, data or setting, and key idea; a method name is optional.
- **Fails when:** a method or benchmark name is the focus although it is not the contribution; it uses an unexplained acronym, inflated umbrella term, or "novel"; it is broader than the evidence.
- **Owners:** `academic-writing` to draft; `manuscript-optimizer` to check against the claim architecture.

## Abstract

- **Job:** compress the argument so a broad peer can state the problem, main finding, and why it matters after one read.
- **Depends on:** settled Results claims, the Discussion's main answer, and the Introduction's gap.
- **Meets the contract when:** one chain runs problem → unresolved gap → approach → the findings carrying the main claim (usually one to three) → bounded implication; every sentence advances it; the problem appears by the second sentence; "Here we..." follows the gap and says what the method enables; findings lead with the strongest result and state what was predicted or recovered and what it was compared against.
- **Numbers:** keep the scale of the problem, the scale of the data or validation, and the size/direction of a gain with its comparison. Omit test statistics, metric values a broad reader cannot interpret, and exhaustive dataset/metric lists. Never strip numbers to make the abstract read lighter.
- **Fails when:** two sentences pass without a specific problem; generic background dominates; it states the authors' task as important instead of the reader's problem; it claims more than Results; it calls a difference with an interval spanning zero "parity"; it uses "novel"/"powerful" instead of a result; it ends on a generic promise.
- **Owners:** `academic-writing` to draft; `manuscript-writer` for the sentence chain; the venue for format.

## Introduction

- **Job:** make the study's question necessary.
- **Depends on:** the central question; the final paragraph also depends on Results.
- **Meets the contract when:** the first paragraph puts the reader in front of the problem early and moves to the missing capability or unresolved question, then to why it remains hard, then to what the study does and enables. Prior work is organized by what it can and cannot answer. The final paragraph states the question, approach, and primary contribution, then previews the main findings strongest first, in the reader's terms.
- **Fails when:** it opens with context that could open any paper; it is a method-by-method catalogue or chronology; the method appears before the problem; the final paragraph walks through figures or results one by one or promises what Results later walk back.
- **Owners:** `academic-writing` to draft; `manuscript-writer` for paragraph sequence; `literature-review` for gap claims and verification.

## Results

- **Job:** establish the claims as an argument, one subsection per question.
- **Depends on:** figures, tables, analyses, and the Claim Architecture.
- **Meets the contract when:** each subsection heading states the supported finding; the subsection opens with the question/context that makes the analysis necessary and ends with what the result means for that question; each local claim runs question → minimum design → core observation with direction and magnitude → explicit interpretation when needed; each claim carries the numbers that establish it with comparison; when metrics disagree, the text says what each captures.
- **Keeps visible:** metric disagreement, null and negative results, context dependence, and the absence of a universal winner. A comparison the field expects is reported even where the method does not win it.
- **Method papers:** the first subsection presents the method and principle, anchored on Fig. 1; comparisons with baselines come early, then properties (robustness, ablations, scalability), then applications ending on the strongest result.
- **Fails when:** it follows experiment chronology or panel order; it narrates failed attempts; procedural openers are the default; implementation checks are reported as findings; a figure is cited without its question or inference; interpretation is presented as measurement.
- **Owners:** `manuscript-optimizer` while claims are moving; `academic-writing` for settled Results prose and section conventions.

## Discussion

- **Job:** state what the findings jointly establish and what changes because of them.
- **Depends on:** settled Results.
- **Meets the contract when:** it makes three moves in order:
  1. **Findings and significance:** open in the broad register with the main advance and its evidence; say what it adds to or changes in existing methods or understanding.
  2. **Why they hold and what they mean:** explain which design choice does the work and the biological or scientific value; label mechanism evidence apart from mechanistic hypothesis.
  3. **Scope and field-level implication:** state conditions under which conclusions hold, implications that extend beyond the data, and why; end with what becomes possible.
- **Limitations:** state genuine limitations once as scope in move 3, or where a limit sets a reported value. If a scope statement contradicts the opening claim, narrow the claim upstream.
- **Fails when:** it reopens with field background; it replays Results number by number; it itemizes self-criticism or repeats limitations; it ends on a caveat, plan, or software-availability statement; it closes on "paves the way" without naming what becomes possible.
- **Owners:** `academic-writing` to draft; `manuscript-writer` for passage logic and cohesion; `clarity-and-grace` for prose editing.

## Methods

- **Job:** let another expert reproduce what was done and judge whether it was valid.
- **Depends on:** the procedures and analyses actually run, not the narrative.
- **Meets the contract when:** data, preprocessing, splits and their unit, models, objectives, metrics, statistics, selection procedures, and software versions are defined unambiguously. The unit of replication and n are stated, every term used in Results is defined, and applicable reporting-guideline items are present.
- **Method papers:** the comparison setup describes which baselines, versions, and settings, how each was tuned and on what data, and how each metric is computed.
- **Fails when:** a method appears first in Results; it carries interpretation or repeated defenses of a choice; sensitivity results and implementation checks sit here instead of Supporting Information.
- **Owners:** `academic-writing` for reporting guidelines and prose; `tex-project` for LaTeX formatting; `manuscript-writer` for submission requirements.

## Figure legends and table notes

- **Job:** make each display item readable without the Results text.
- **Depends on:** the figure itself and the Results sentence citing it.
- **Meets the contract when:** it defines each panel's role and states what is plotted, groups, units, n with its unit, error bars, and the statistic; it keeps quantitative anchors omitted from the main text and agrees with panel letters, metrics, datasets, and baselines.
- **Fails when:** interpretation is stronger than the plot; it carries defensive verdicts; it was edited after Results without rechecking them.
- **Owners:** `manuscript-writer` for caption strategy; `tex-project` for LaTeX caption and float structure.

## Supporting Information

- **Job:** hold the experimental record behind main claims in the same voice as the main text.
- **Meets the contract when:** each item states the question it answers, and main text cites it by that question and the pattern that matters, not only "shows similar results."
- **Fails when:** it carries audit commentary, unused items, reader instructions, or build notes.
- **Owners:** `manuscript-writer`; `tex-project` for layout.

## Data and code availability

- **Job:** state what exists now, where it is, and what it contains.
- **Owners:** `manuscript-writer` for submission statements; never invent repository names, accession numbers, or access conditions.

---

Adapted from `Boom5426/Nature-Paper-Skills` (MIT License); see `LICENSE` and `ATTRIBUTION.md` in this skill directory.
