---
name: clarity-and-grace
description: Use when writing or editing prose humans will read — documentation, reports, manuscripts, abstracts, explanations, messages, or UI copy — to apply clear, concrete expression, concision, active voice, and information flow. Complements academic-writing.
---

# Clarity and Grace

Apply clear, concrete prose at three layers: stance, cognition, and mechanics. Use this for general prose quality alongside domain-specific writing rules; `academic-writing` handles academic conventions and evidence.

## 1. Stance: point something out

Write as if you are pointing out something you see to an intelligent equal.

- **Show, don't perform.** The writer's motive is to make the thing clear, not to sound impressive or ceremonial. Prefer a direct, conversational register.
- **Do not narrate the act of writing.** Avoid openings such as "This document will explain…", "In this section, we will discuss…", or "As mentioned above…". Start with the content.
- **Let structure show relationships.** Place related ideas next to each other rather than announcing that they are related. Do not tell the reader that two things are parallel or connected when position can show it.
- **Keep the reader's trust.** State what is known and what is uncertain plainly. Do not inflate significance or hedge empty claims.

## 2. Cognition: make reading easy

- **Counter the curse of knowledge.** Start from what the reader already knows. Introduce one new concept at a time; define or explain a term on first use in context.
- **Respect working memory.** A sentence should not ask the reader to hold more than about four new entities, relationships, or qualifications at once. Split overloaded sentences.
- **Put the main clause first.** Lead with the simple core; let qualifications and subordinate details trail behind it.
- **Use familiar words for complex ideas.** Technical terms are appropriate when the audience knows them; do not hide simple ideas behind abstract nouns.

## 3. Mechanics: Strunk and Williams principles

### Verbs and actors
- **Prefer active voice** when the actor matters: "The team corrected the labels" rather than "The labels were corrected by the team."
- **Make the real actor the subject and the action the verb**: "The filter removed line noise" rather than "Line noise removal was performed by the filter."
- **Turn nominalizations back into verbs**: "decide" rather than "make a decision"; "analyze" rather than "perform an analysis"; "improve" rather than "show an improvement."
- **Use positive form**: state what is, not only what is not. "The model failed on three trials" rather than "The model was not successful on three trials."

### Concreteness and concision
- **Use specific, concrete details**: name the measure, sample, number, or action instead of "certain factors" or "various issues."
- **Cut needless words**: delete empty qualifiers, redundant pairs, and padding. "Because" not "due to the fact that"; "if" not "in the event that"; "to" not "in order to."
- **Keep related words together.** Do not separate subjects, verbs, or modifiers from the words they modify.
- **Use parallel structure** for parallel ideas: "We recorded EEG, filtered artifacts, and decoded trials."

### Information flow
- **Old before new.** Put old or familiar information early in the sentence (topic position) and new or emphasized information late (stress position).
- **Keep topic strings.** Each sentence should connect to the previous one by repeating a key character or concept rather than restarting.
- **End emphasis deliberately.** The end of a sentence is a natural stress position; put the point you want remembered there.

### Sentences and punctuation
- Vary sentence length and openings; avoid monotone rhythm. Keep sentences around 20–25 words unless the material genuinely needs more, and split them when they require several passes to parse.
- Use commas to mark structure, not breath. Avoid comma splices, sentence fragments, and dangling modifiers.
- Use dashes, parentheses, and semicolons sparingly and only for a clear structural purpose.

## AI-voice patterns to remove

- **Throat-clearing**: "What this means is…", "To be clear…", "The key here is…", "In practice…". Delete it and start with the subject.
- **Agency-dodging verbs**: "allows", "enables", "ensures", "provides", "serves as". Make the real actor the subject and give it an action verb.
- **Pronoun crutches**: "This approach…", "This constraint…", "This means that…" at sentence start. Name the thing instead.
- **Empty transitions**: "Furthermore", "Moreover", "Additionally", "It is important to note that". State the logical relationship directly, or delete.
- **Filler pairs and padding**: "both X and Y" when "X and Y" suffices; ending with "as well"; "in order to".
- **Grandiose framing**: "a game-changer", "unlock the power of", "it is worth noting that", "plays a crucial role in". State the concrete claim.

## Before ↔ after examples

| Weak | Clearer |
|---|---|
| "In order to evaluate whether the proposed approach provides the ability to improve accuracy, an experiment was implemented." | "We tested whether the method improves accuracy." |
| "There was a reduction in error rate following the calibration phase." | "The calibration phase reduced the error rate." |
| "An adaptive policy was evaluated. Improved accuracy occurred with the policy." | "We evaluated an adaptive policy. The policy improved accuracy." |
| "The results are not inconsistent with the hypothesis that the intervention may be effective." | "The results support the hypothesis that the intervention works." |
| "This analysis was performed in order to determine the significance of the differences." | "We tested whether the differences were significant." |

## Workflow

1. Write the point first; add context only where the reader needs it.
2. Sentence pass: find the actor and action in each sentence, convert nominalizations, cut filler, check old-before-new order, and split overloaded sentences.
3. Paragraph pass: verify one main idea per paragraph and a clear link from the previous paragraph.
4. Check punctuation and parallelism.
5. Read the final text without the source material in mind: would a capable reader follow it on one pass?

## Boundaries

- Do not change technical terms, numbers, or scientific claims for stylistic preference; precision outranks elegance.
- Preserve direct quotations and required reporting language verbatim.
- Venue style guides and the active academic-writing skill override defaults when they conflict.
- This skill covers general prose quality; use `academic-writing` for academic argument, citation, and section conventions.
