---
name: peer-review
description: Use when peer reviewing a manuscript or draft, either as a journal referee or as a within-lab reviewer for a colleague or student; covers reading the manuscript, the structure pass, high-value prose comments, claim verification against sources, and writing comments in the EAU's style.
---

# Peer Review (Journal and Within-Lab)

## Two modes

### Journal peer review (referee)
- Purpose: advise the editor and authors whether a submitted manuscript meets the journal's standards.
- Audience: editor (confidential comments allowed) and authors (referee report).
- Voice: independent reviewer; "the authors", "this manuscript"; no "we"; professional, direct, impersonal.
- Scope: validity, methods, claims vs evidence, rigor, statistics and reporting, novelty and advance, literature coverage, ethics/COI, fit to journal, compliance with the journal's author guidelines. Style only where it affects assessment.
- Output: referee report (summary; recommendation accept / minor revision / major revision / reject; confidence 1-5; major and minor comments; evidence and citation check; strengths; unresolved questions; scope notes; optional confidential-to-editor part).
- Assumes a submitted manuscript (title page, abstract, etc. present).
- Confidential: do not share the manuscript; never put unpublished text in external queries.

### Within-lab peer review (mentoring)
- Purpose: help a lab member improve a draft before submission (may be a first review paper).
- Audience: the author; may be shared with the student.
- Voice: "I/we" is fine; direct but encouraging; teaching tone; explains why; gives examples.
- Scope: structure, writing, terminology, big claims, literature, small fixes; many comments OK; can include learning points.
- Output: inline comments (Mark / Search / Comment / Why) plus an overall note; no accept/reject verdict.
- Expect unfinished drafts (blank sections, placeholders, stray text).

## Shared workflow

1. Confirm scope: manuscript path and version, mode (journal vs within-lab), target journal if known, prior comments, author context.
2. Ingest the manuscript. For PDFs, extract text to `/tmp/opencode` scratch with page markers and section/paragraph indexing (models may not read PDFs directly). Never put manuscript text or research data into external queries; public bibliographic identifiers only.
3. Structure pass first: front matter (title, abstract, keywords, declarations); section order and balance; misnamed or misplaced sections; empty or placeholder sections; headings; references heading; tables and figures; conclusions; scope/review-methods paragraph; duplicate or stray text (flag and ask before ignoring).
4. Prose pass, high value only: paragraph-wise then word-wise; rank High / Medium / Low; do not comment every sentence. High = changes meaning or accuracy; Medium = clarity, structure, terminology consistency; Low = typos and formatting.
5. Claim-verification pass: find strong/absolute claims ("first", "only", "most", "causes", numbers, attributions). Check against cited sources via Europe PMC, PMC, Crossref, publisher pages, ClinicalTrials.gov. Quote what the source says; check numbers and names. Mark supported / wrong / overstated / unverified (full text needed). Give DOI when the comment rests on literature. Ask as a question when unsure ("I could not find ... Am I missing something?").
6. Journal-format check (journal mode, when journal is known): article type (e.g. invited reviews), page/word limits, abstract format and limit, reference style and limit, citation style, required review-methods statement, title page and anonymised page, declarations.
7. Optional reviewer round: four `review-*` subagents in parallel, one round per turn; consolidate keeping every verdict; verify reviewer claims before using them; never fabricate consensus.
8. Write the outputs (mode-specific, below).
9. Audit: if comments are placed in a PDF, re-extract annotations (author, page, text) and confirm they are complete and right (quotes, parentheses, DOIs, tone).

## Inline comment format (within-lab; also usable for journal author comments)
- **Mark:** the exact word, phrase, sentence or paragraph the comment attaches to (choose what fits; not always a full sentence).
- **Search:** exact text to find it (Ctrl+F).
- **Comment:** the comment in the EAU's voice.
- **Why:** one concise reason.

## EAU comment style (likes and dislikes)

Likes:
- Direct first person: "I think we should...", "Just to check: ...", "Could you..."; polite, not harsh.
- Short, one point per comment; fragments are fine.
- Simple words; explain why in a phrase; give an example or a suggested rewrite.
- Parentheses for asides; '...' for quotes; "/" for slashes (e.g. eSCS/tSCS, title/abstract).
- Name the other location explicitly when referring elsewhere (page, section, paragraph).
- Hedge: "this is my understanding"; "I could not find ... Am I missing something?"; "If that is the study you meant, ...".
- Cite the DOI when the comment rests on literature.
- Ask a question when the intent is unclear instead of assuming.
- Prefer "be consistent" over recommending one term (e.g. quadriplegia/tetraplegia: pick one).
- Drop dicey or debate-prone points; keep comments that are clearly actionable.

Avoid:
- Dashes (em/en); use parentheses, quotes and slash instead.
- Fancy words (e.g. "parse", "garden-path"); use simple words.
- Repeating the same template or phrasing across comments (robotic).
- Commenting on every sentence; no sentence-by-sentence walk without priority.
- Putting numbers or claims in the commenter's mouth that the EAU did not say.
- Asserting that an uncited study is X; ask whether it is the study meant.
- Unverified claims, invented citations, or overstated claims.
- Debating minor preferences; giving a comment without a why.

## Journal referee report contract
- Summary (2-4 sentences, own words)
- Recommendation: accept / minor revision / major revision / reject
- Confidence (1-5)
- Major comments: numbered; location, issue, why it matters (evidence), suggested fix
- Minor comments
- Evidence and citation check (verified items with DOIs, inconsistencies, unverifiable)
- Strengths
- Unresolved questions
- Scope notes
- Optional: confidential comments to the editor

## Guardrails
- Never invent citations, findings, or claim you read inaccessible full text.
- Never send manuscript text or research data to external services; public bibliographic data only.
- Never edit the author's manuscript; comments only unless the EAU approves edits with /codechange.
- Reviews are advice, not proof of correctness; preserve disagreements.
- No fabricated reviewer consensus; if a subagent fails, say so.
- Distinguish observation, interpretation, and speculation.

## Scripts

- `scripts/strip_comment_dates.py` — remove `/CreationDate` and `/M` timestamps from PDF comment annotations with an append-only incremental update (input untouched; refuses to overwrite). Run: `python3 scripts/strip_comment_dates.py INPUT.pdf OUTPUT.pdf [--dry-run]`.
