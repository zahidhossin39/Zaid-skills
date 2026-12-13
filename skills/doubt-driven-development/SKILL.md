---
name: doubt-driven-development
description: Adversarial fresh-context review, in two modes. In-flight: a fresh reviewer tries to disprove a non-trivial decision before it stands. Ship gate: two independent reviewers grade output against the same pass/fail rubric and both must pass before it ships. Use when stakes are high (auth, security logic, migrations, irreversible operations), when working in unfamiliar code, when about to claim "this is safe/correct/scales", when stress-testing a plan for hidden failure modes, or before publishing or deploying content or code where hallucinations or errors are costly.
---

# Doubt-Driven Development

A confident answer is not a correct one. Long sessions quietly turn assumptions into "facts", and an agent reviewing its own output shares the blind spots that produced it. The fix is a **fresh-context reviewer biased to disprove, not approve**.

Two modes:

- **In-flight doubt**: one reviewer, during the work, on a single decision, while course-correction is cheap.
- **Ship gate**: two independent reviewers, on finished output, before it is published or deployed.

`code-review` is the verdict on a whole diff; this skill is for single high-stakes decisions and for output that leaves your hands.

## When to use

A decision is **non-trivial** when at least one is true:

- It adds or changes branching logic
- It crosses a module or service boundary
- It asserts something the compiler can't check (thread safety, idempotence, ordering, invariants)
- Its correctness depends on context a future reader can't see
- It is hard to undo (production deploy, data migration, public API change)

Use the **ship gate** when output will be published, deployed, or read by end users and correctness is semantic, not testable: docs, educational material, customer-facing copy, claims, statistics, API references, compliance-sensitive text.

**Don't use** for mechanical edits (renames, formatting, moves), clear unambiguous instructions, one-line obvious changes, reading/summarizing code, or when the user asked for speed. Anything a test, build, or linter can verify deterministically: run that instead, first. If TDD applies, a failing test *is* the doubt step for a behavioral claim.

## In-flight doubt

```
- [ ] 1 CLAIM     wrote the claim + why it matters
- [ ] 2 EXTRACT   artifact + contract, reasoning stripped
- [ ] 3 DOUBT     fresh reviewer with the adversarial prompt
- [ ] 4 RECONCILE classified every finding against the artifact
- [ ] 5 STOP      stop condition met
```

**1. CLAIM.** Name the decision in two or three lines:

```
CLAIM: The new cache is thread-safe under the read-heavy workload in the spec.
WHY IT MATTERS: a race corrupts user data and is hard to catch in QA.
```

If you can't write it that compactly, you have a vibe, not a decision.

**2. EXTRACT.** Give the reviewer the **artifact** (the diff or function, not the whole file; or the proposal in 3–5 sentences) and the **contract** (the requirements and constraints it must satisfy). Strip your reasoning: hand over conclusions and you get your conclusions validated. If it's too big to hold in one read, decompose first.

**3. DOUBT.** Spawn a fresh subagent with this prompt. Pass ARTIFACT + CONTRACT only, **never the CLAIM**: your conclusion biases it toward agreement.

```
Adversarial review. Find what is wrong with this artifact.
Assume the author is overconfident. Look for:
- Unstated assumptions
- Edge cases not handled
- Hidden coupling or shared state
- Ways the contract could be violated
- Existing conventions this might break
- Failure modes under unexpected input

Do NOT validate. Do NOT summarize. Find issues, or state
explicitly that you cannot find any after thorough examination.

ARTIFACT: <artifact>
CONTRACT: <contract>
```

For the highest-stakes calls, optionally add a second model (Gemini via `Spawn-Gemini`, read-only), since one model shares its own blind spots. Write the prompt to a file and pipe it via stdin; never interpolate code into a shell-quoted argument. Ask the user before running any external CLI.

If you are already inside a subagent and can't spawn one: say so and let the main session run it. A self-review fallback is not fresh-context; label it as degraded.

**4. RECONCILE.** The reviewer's output is data, not a verdict. Re-read the artifact against each finding and classify (first match wins):

1. **Contract misread**: the contract you gave was unclear. Fix the contract, re-run.
2. **Valid + actionable**: change the artifact, re-loop.
3. **Valid trade-off**: real, but cheaper to accept. State it so the user sees it.
4. **Noise**: correct given context the reviewer lacked. Note it; would that context belong in the contract?

**5. STOP** when a cycle returns only trivial or already-seen findings, after **3 cycles** (escalate to the user, don't grind a fourth), or when the user says ship it. Needing more than 3 cycles means the artifact is too big: decompose, don't lift the bound.

## Ship gate

**1. Write the rubric first.** It is the most important input; vague rubrics produce vague reviews. Every criterion needs an objective pass/fail condition:

| Criterion | Passes when | Fails on |
|---|---|---|
| Factual accuracy | Claims verifiable against sources | Invented stats, wrong versions, nonexistent APIs |
| No hallucination | No fabricated entities, quotes, URLs | Dead links, unsourced quotes |
| Completeness | Every requirement addressed | Missing sections, skipped cases |
| Compliance | Project constraints met | Banned terms, tone or regulatory breaches |
| Consistency | No internal contradictions | Section A says X, B says not-X |
| Technical correctness | Code runs, logic sound | Syntax errors, wrong complexity claims |

Add domain items as needed (code: type safety, error handling, no secrets, tests for new paths; marketing: brand voice, CTA present; regulated: required disclaimers, no outcome guarantees).

**2. Two reviewers in parallel**, each a fresh subagent with the same spec, output, and rubric, and no view of the other's review. Prompt: "You are an independent reviewer. Evaluate the output against EACH rubric criterion: PASS, or FAIL with the exact problem. Return `{verdict, checks[{criterion, result, detail}], critical_issues[], suggestions[]}`. Your job is to find problems, not to approve."

**3. Gate.** Ship only if **both** pass. An issue only one reviewer caught is still real: the other's blind spot is what this exists to catch.

**4. Fix loop.** Merge and dedupe both reviewers' critical issues, fix **only** those (no unrequested changes), then re-run **two new** reviewers (fresh, no memory of the last round, to avoid anchoring). Max 3 rounds, then escalate to the user with the open issues.

**Large batches** (100+ items): gate a random 10–15% sample (min 5). If failures share a pattern, fix that pattern across the whole batch and re-sample until a clean sample passes.

## Red flags

- Asking the reviewer "is this good?" instead of "find issues"
- Passing the CLAIM or your reasoning to the reviewer
- Treating reviewer output as authoritative without re-reading the artifact
- **Doubt theater**: 2+ cycles with substantive findings, none classified actionable. You're validating, not doubting; escalate.
- Re-running a reviewer on an unchanged artifact (you're stalling)
- Spawning a reviewer for a rename or a one-liner
- Looping past 3 cycles/rounds without escalating
- Running an external CLI without the user's go-ahead
