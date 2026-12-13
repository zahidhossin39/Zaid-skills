# Step 7 — Stress-test and score

The author doesn't grade its own work. You run the loop; the grader reads the scorecard. From `references/quality-rubric.md` read only Part 1 (preflight tests + slop scan), Part 3 (cold read and grader protocol), and Part 3b (revision rules). Part 2, the scorecard, is the grader's — pass it the path; you don't need it in context to write.

Run this sequence each pass:

| # | Do | Done when |
|---|---|---|
| 1 | Save the script to a draft file | the grader can read it by absolute path |
| 2 | **Preflight** with tools: slop scan; every factual line maps to a source sentence that says it; first-person lines sourced or `⟦confirm⟧`; hook = one idea, ≤1 number, an action; counts and timings fit; CTA where the playbook puts it; compared numbers share a basis and labels match the arithmetic | zero hits left |
| 3 | **Cold read**: a fresh *describer* subagent turns the script's visual/audio/text columns into literal descriptions (strip-meaning rule, rubric Part 3); a second fresh subagent retells from those alone. Long-form: chunked (rubric Part 3; `worked-example.md` ex. 5) | retelling in hand (mandatory whenever a subagent tool exists) |
| 4 | **Grader panel**: two fresh subagents, run in parallel, each get the inputs listed in rubric Part 3, write a gut reaction before reading the rubric, then score; never write a verdict yourself | both reports in hand |
| 5 | **Scorecard**: the pass score is the *lower* of the two totals; the verdict is "clearly better" only if both say so; the fix list is the weaknesses **both** graders name (a weakness only one names is taste — note it, don't chase it) | every number traces to a report |
| 6 | **Revise or stop** per rubric Part 3b (default 3 passes, max 5) | pass bar met, or stop rule hit and the gap reported |

Send the grader the brief's **story type** (fiction is judged on its World Bank, not fabrication) and all hook variants. Quick mode: Part 1 tests only, no cold read or grader subagents, header `QUICK`. A score reported as graded always comes from steps 3–4 actually running that pass; otherwise the package says UNGRADED DRAFT. **No subagent tool:** self-grade, label it, skip the cold read (rubric Part 3). Stay inside the run budget in Numbers.

**Done when:** the pass bar is met, or the stop rule in rubric Part 3b is hit and the gap is reported. → `steps/8-deliver.md`
