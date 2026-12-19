---
name: first-principles
description: You must use this when asked to reason from first principles, challenge assumptions, evaluate a design or "best practice," or derive a conclusion, diagnosis, or estimate from fundamental constraints and evidence rather than analogy or convention.
---

# First Principles Thinking

A systematic approach to decomposing complex problems into fundamental constraints and evidence, then reasoning upward instead of relying on analogy or convention.

## When to Use This Skill

- Evaluating whether an architecture, analysis pipeline, or experimental design is actually right for the context
- Questioning "best practices," inherited conventions, or cargo-culted patterns
- Breaking through when conventional solutions feel inadequate
- Making foundational decisions with long-term impact
- Diagnosing why a system or analysis behaves the way it does
- Designing something new without copying existing patterns by default

## Core Process

### Phase 1: Identify the Problem's Essence

Strip away implementation details to find the core problem:

1. **State the problem in terms of outcomes** - What exactly needs to be achieved?
2. **Separate symptoms from causes** - Is this the real problem or a manifestation of it?
3. **Define success criteria** - What measurable outcomes would a good solution achieve?

**Key questions:**
- What is the fundamental job to be done here?
- If the current system or convention did not exist, what would actually be required?
- What outcome matters, independent of how we get there?

### Phase 2: Challenge All Assumptions

Identify and question every assumption:

1. **List explicit assumptions** - What are we taking as given?
2. **Surface implicit assumptions** - What conventions are we following without questioning?
3. **Test each assumption** - Is this a real constraint, or just how it has always been done?

| Category | Question to ask |
|---|---|
| Technical | "Must we use this technology, method, or pattern?" |
| Empirical / data | "Is this regularity supported by evidence? In which population or setting?" |
| Resource | "Are these limits real or perceived? What is the actual cost or feasibility?" |
| Historical / institutional | "Why was this decision made originally? Do those conditions still hold?" |

**Red flags (likely false assumptions):**
- "We've always done it this way"
- "Industry standard says..."
- "Everyone uses X for this"
- "That's too simple to work"
- "The literature says..." without a specific source, population, or effect size

### Phase 3: Establish Ground Truths

Identify the irreducible facts and constraints:

1. **Definitions and units** - What exactly do the terms and quantities mean?
2. **Mathematical / logical constraints** - Identities, inequalities, conservation laws, dimensional consistency
3. **Physical / biological invariants** - What cannot be violated by the system under study?
4. **Empirical facts** - Observations and established findings, each with provenance
5. **Stated requirements** - Real constraints imposed by the problem, not inherited habits

**Ground truth test:**
- Can this be further decomposed?
- Is it provably true, directly observed, or properly cited?
- Would violating it definitely break the requirement?

Distinguish deductive facts from empirical regularities. Empirical facts are valid primitives, but do not pretend to derive them from axioms; cite them and state their scope.

### Phase 4: Reason Upward

Build the answer from the ground truths:

1. **Start minimal** - What is the simplest approach that satisfies the ground truths?
2. **Add only what is necessary** - Each addition must justify itself against a constraint or requirement.
3. **Challenge each layer** - Does this layer earn its complexity?
4. **State dependencies** - Make clear which conclusions rest on which premises.

```text
Ground Truth → Minimal Solution → Justified Additions → Final Recommendation
      ↑               ↑                    ↑
   (proven)      (sufficient)         (each defended)
```

If a key premise is uncertain, say how the conclusion changes across plausible values of that premise.

### Phase 5: Validate the Reasoning

Ensure the conclusion is sound:

1. **Trace back** - Can every recommendation be traced to a ground truth or explicitly stated assumption?
2. **Identify weak links** - Where does the reasoning rely on assumptions or uncited claims?
3. **Run checks** - Units and dimensions, limiting cases, bounds, order-of-magnitude estimates, consistency with known results.
4. **Stress test** - What would break or falsify this conclusion? What evidence would change the answer?
5. **Reconcile with convention** - If the derived result disagrees with standard practice or analogy, find which premise explains the gap.

## Output Format

Structure the analysis compactly, scaling depth to the stakes:

```markdown
## First Principles Analysis: [Topic]

### 1. Problem Essence
**Core problem:** [One sentence]
**Success criteria:** [Measurable outcomes]

### 2. Assumptions Challenged
| Assumption | Challenge | Verdict |
|---|---|---|
| [Assumption] | [Why question it] | [Keep/Discard/Modify] |

### 3. Ground Truths
- [Irreducible fact or constraint with evidence/source]

### 4. Reasoning Chain
Ground Truth → [Step 1] → [Step 2] → Recommendation

### 5. Checks
- [Units, limiting cases, bounds, consistency]

### 6. Conclusion
**Recommended approach:** [Description]
**Key insight:** [What the analysis revealed]
**Uncertainty / weak links:** [Assumptions and how much they matter]
**Trade-offs and limitations:** [What is being accepted]
**What would change the conclusion:** [Falsifiers or missing evidence]
```

## Common Traps

### The Complexity Trap
**Symptom:** The solution is more complex than the problem warrants.
**Check:** Remove one component - does it still satisfy the core requirements? Repeat until removal breaks functionality.

### The Analogy Trap
**Symptom:** "X does it this way, so we should too."
**Check:** What problem was X solving? Is the problem identical in the relevant dimensions? Which constraints differ?

### The Legacy Trap
**Symptom:** Maintaining compatibility with decisions that no longer serve their original purpose.
**Check:** What was the original reason? Do those conditions still hold? What is the true cost of changing versus maintaining?

### The Authority Trap
**Symptom:** Accepting a claim because it is conventional or attributed to an expert.
**Check:** What is the underlying evidence or derivation? Does it apply to this setting?

## Integration with Other Thinking Tools

| Tool | When to combine | How |
|---|---|---|
| Trade-off analysis | After identifying ground truths | Evaluate options against fundamentals |
| Root-cause analysis | When assumptions surface | Dig to the underlying cause |
| Pre-mortem | Before finalizing | Stress-test the reasoning chain |
| Hypothesis testing / empirical validation | When ground truths are uncertain | Validate assumptions with data |
| Academic writing | When presenting prose output | Communicate the reasoning clearly and specifically |

## Boundaries

**Will:**
- Challenge assumptions systematically
- Identify ground truths and constraints from fundamentals
- Build reasoning chains from fundamentals
- Reveal when conventional wisdom does not apply

**Will Not:**
- Dismiss all existing solutions as wrong
- Spend unlimited time on every decision; reserve depth for important choices
- Ignore practical constraints for theoretical purity
- Guarantee an optimal solution; this improves reasoning, not certainty
- Fabricate evidence or claim verification that was not performed

## Self-Audit Checklist

- [ ] Problem stated in terms of outcomes, not solutions
- [ ] Assumptions explicitly listed and challenged
- [ ] Ground truths identified, sourced, and verified where possible
- [ ] Recommendation built up from ground truths and explicit assumptions
- [ ] Every design choice traceable to a ground truth or justified requirement
- [ ] Key checks performed (units, bounds, limiting cases, consistency)
- [ ] Uncertainty, weak links, and falsifiers stated
- [ ] Depth proportional to the stakes of the decision

---

Adapted from `awesome-skills/first-principles-skill` (MIT License; see `LICENSE`).
