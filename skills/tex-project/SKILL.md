---
name: tex-project
description: Use when editing, structuring, debugging, or reviewing a LaTeX/TeX manuscript project — document class and journal templates, main.tex and modular sections, BibTeX/biblatex keys, labels and cross-references, figures/tables, compile warnings, anonymized or supplementary variants, and submission packaging.
---

# TeX Project

## Rules

- Inspect the project read-only first (`ls`, `cat`, `grep`/`rg`) and read the nearest `AGENTS.md` before changing anything.
- Preserve the existing structure, document class, template, macros, and citation keys unless the EAU approves a change.
- Never invent citations, bibliography entries, labels, paths, or results. Placeholders such as `<citation-key>` must be flagged for verification.
- Do not run compilation or install TeX packages without the required AGENTS.md approvals; compile commands are EAU hand-offs.
- Access only approved paths; never send research data to external services or move data outside approved roots.
- Keep edits minimal and limited to the approved plan.

## Toolchain check

Do not assume TeX tools are installed. Check read-only, for example:

```bash
command -v pdflatex latexmk biber bibtex xelatex lualatex tectonic
```

- Detect the engine and bibliography backend from the template's class/package options (`biblatex` with `biber` vs `bibtex`) instead of assuming a fixed compile sequence.
- Compile with the project's defined build command or Overleaf setting; do not invent a sequence.

## Syntax and escaping checks

Escape LaTeX special characters in running text: `&` → `\&`, `%` → `\%`, `$` → `\$`, `#` → `\#`, `_` → `\_`, `{` → `\{`, `}` → `\}`, `~` → `\textasciitilde{}`, `^` → `\textasciicircum{}`, `\` → `\textbackslash{}`. Use `\url{...}`/`\href{...}` for URLs instead of unescaped raw text.

Check that braces balance and every `\begin{env}` has a matching `\end{env}`; do not add packages or change the preamble without approval. Example: `R \& D were 50\% complete; see \url{https://example.org}.`

## Minimal project tree example (neuro/BCI)

```text
manuscript/
├── main.tex
├── sections/
│   ├── 01-introduction.tex
│   ├── 02-methods.tex
│   └── 03-results.tex
├── figures/
│   └── erp-waveforms.pdf
└── references.bib
```

## Labels, references, and citations

```latex
% main.tex
\input{sections/01-introduction}

\begin{figure}
  \includegraphics{figures/erp-waveforms.pdf}
  \caption{Grand-average ERP waveforms at <electrode>.}
  \label{fig:erp-waveforms}
\end{figure}

See Figure~\ref{fig:erp-waveforms}.
```

```latex
% In a section file
Prior work reported <finding> \cite{<citation-key>}.
```

## BibTeX citation standard

**Citation key**: `YYYY_AuthorLastName_MainGist`
- `YYYY`: four-digit publication year.
- `AuthorLastName`: first author's family name, ASCII, no spaces (e.g., `Shakeel`).
- `MainGist`: ASCII letters/digits only, no spaces or hyphens; a title-derived acronym or concatenated TitleCase words (e.g., `MRCPBP` or `MovementRelatedCorticalPotentials`).
- **Length**: the full citation key may be up to 75 characters when needed; keep it readable while following this pattern.
- If the year is missing or the key already exists: skip the entry and report it to the EAU; never invent a year or auto-rename/suffix a key.

**Field order** (conventional BibTeX order): `author, title, journal/booktitle, year, volume, number (if present), pages, DOI, url, ISSN/ISBN`. Keep optional project fields such as `type` only when already part of the project or export. Never invent missing DOI, url, or ISSN/ISBN fields.

**Metadata rules**: verify entries from DOI/Crossref/PubMed/arXiv; use `Last, First and Last, First` author syntax; preserve published title case with braces where needed; never silently rewrite existing entries; use the template's bibliography style/backend and validate via an EAU hand-off.

### Examples (canonical examples)

```bibtex
@article{2015_Shakeel_MRCPBP,
   author = {Shakeel, Aqsa and Navid, Muhammad Samran and Anwar, Muhammad Nabeel and Mazhar, Suleman and Jochumsen, Mads and Niazi, Imran Khan},
   title = {{A Review of Techniques for Detection of Movement Intention Using Movement-Related Cortical Potentials}},
   journal = {Computational and Mathematical Methods in Medicine},
   year = {2015},
   volume = {2015},
   pages = {346217},
   DOI = {10.1155/2015/346217},
   url = {https://doi.org/10.1155/2015/346217},
   ISSN = {1748-670X},
}

@article{2021_Cao_HybridSharedControlBCI,
   author = {Cao, Linfeng and Li, Guangye and Xu, Yang and Zhang, Heng and Shu, Xiaokang and Zhang, Dingguo},
   title = {A brain-actuated robotic arm system using non-invasive hybrid brain–computer interface and shared control strategy},
   journal = {Journal of Neural Engineering},
   year = {2021},
   volume = {18},
   number = {4},
   pages = {046045},
   ISSN = {1741-2552},
   type = {Journal Article}
}
```

## Compile-warning triage

| Symptom | First checks |
|---|---|
| `LaTeX Warning: Reference ... undefined` | Check `\label` spelling/prefix and matching `\ref` key; run the project's full compile cycle so cross-references settle; never define fake labels. |
| `LaTeX Warning: Citation ... undefined` | Check the exact `\cite{}` key against `references.bib` (case-sensitive); run the required bibliography tool (BibTeX/biber) as the project defines; verify the entry. |
| `Completed ... with errors` | Read the first error in the log before later cascading errors; fix the root cause rather than silencing errors. |
| `Overfull \hbox` | Locate the reported line; inspect long unbreakable words, URLs, or equations; fix the layout with an approved minimal change. |
| `LaTeX Error: File ... not found` | Check path, case, and extension in `\input`/`\includegraphics`; do not move files without approval. |
| `Label ... multiply defined` | Find duplicate `\label` keys and give each a unique name; update all `\ref` uses. |

## Compile hand-off example

When a compile or warning check is needed, present the exact project-appropriate command to the EAU and wait for the output. For example:

**🟨 RUN THIS**
```bash
latexmk -pdf main.tex
```

State what it changes (writes the PDF and auxiliary files). Use the project's own build command if one exists, or the Overleaf project if the manuscript lives there. Never run compile commands yourself, and never install TeX packages without explicit EAU approval.

Cleanup commands such as `latexmk -C` delete generated files; never run them. If cleanup is needed, present it as an EAU hand-off stating exactly what will be deleted and wait for approval.

## Template, anonymization, and packaging checks

- **Journal template**: inspect the class/options and any template comments; adapt content to the template instead of restructuring the template unless approved.
- **Anonymized variant**: only when the approved plan includes it; check title/author fields, acknowledgements, funding, self-identifying citations, and embedded metadata/comments; do not copy or move files without the required approval.
- **Submission packaging**: verify required figure formats, bibliography files, and separate supplement files against the venue's list; report missing items rather than guessing.

## Per-change confirmation gate
- `/codechange` (AGENTS.md) is still required first.
- Whenever the EAU asks the agent to make a change itself, before each individual change use the `question` tool showing the exact file and exact change, and ask: "Do you really want to make this change?"
- Offer exactly three answers:
  1. `Yes`
  2. `No`
  3. `No and why?` — the EAU states the reason; record it and stop that change.
- Apply the change only on `Yes`. Never treat this gate as replacing `/codechange` or any other AGENTS.md rule.
