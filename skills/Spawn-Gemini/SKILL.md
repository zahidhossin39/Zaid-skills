---
name: Spawn-Gemini
description: Spawn the Antigravity CLI (`agy`), a separate Gemini-backed agent, to research or code, in parallel or in other project folders. Use for every research/search/look-into request, when the user says "agy", "antigravity", "Gemini", or "Spawn-Gemini", or for coding the user hands to Gemini (or a tiny edit Claude is certain Gemini will nail). When-to-delegate policy lives in global CLAUDE.md.
---

# Spawn-Gemini (agy)

`agy` is a separate CLI agent, unrelated to Claude Code's Agent tool.

## 1. Commit first (coding runs)

agy can rewrite a file from its last committed state, wiping uncommitted work. Before any run that edits files: `git status`, commit or `git stash -u`, then spawn. Diff against that baseline afterwards.

## 2. Write the prompt

Invoke the `writing-for-agents` skill and write the agy prompt by it. Add what agy cannot know: absolute file paths, the approach, the existing helper or pattern to follow.

## 3. Run it

```bash
agy --model "gemini-4-hydrogen-high" --dangerously-skip-permissions --add-dir "D:/abs/project" --print "task"
agy --model "gemini-4-hydrogen-medium" --add-dir "D:/abs/project" --print "research question"
```

Use `/boost` ONLY when the user's prompt explicitly mentions "boost"; otherwise don't. When used, start the prompt with it (agy's built-in routine command; the task text after it still runs) as the first word of the `--print` value, e.g. `--print "/boost task"`.

Pick the model by task:

| Task | Model |
|---|---|
| Research, normal (quick lookup, comparison, "is X taken", a few sources) | `gemini-4-hydrogen-medium` |
| Research, deep (multi-step, prior-art surveys, "how did others solve X", thoroughness matters) | `gemini-4-hydrogen-high` |
| Coding | `gemini-4-hydrogen-high` |

Gemini 3.1 Pro was removed from agy.

Other models (agy's Claude or GPT ones, `gemini-4-hydrogen-xhigh`, `gemini-4-argon-*`) only when the user names them. Slugs come from `agy models`.

**Gotchas:**
- `--print` takes the prompt as its value, so it goes LAST. A flag placed after it becomes the prompt, and agy answers a question about that flag instead of the task. If agy replies about a flag, reorder; agy is not broken.
- Without `--add-dir`, agy works in its own scratch dir (`~/.gemini/antigravity-cli/scratch/`) and "succeeds" editing the wrong files. Pass the absolute project path, and name it in the prompt too.
- `--print` runs are unattended; a permission prompt hangs forever. Pass `--dangerously-skip-permissions` for runs that edit files or run commands.
- Follow-up in the same session: `agy --continue --print "..."`.

Use `run_in_background: true` for slow runs. On a rate limit or model error, stop and ask the user what to do.

## How many to spawn

| Situation | Agents |
|---|---|
| Single task | 1 |
| Separate research topics / files / projects | 1 each, cap ~4-5 |
| Coding on shared files | 1 |
| Coding on fully isolated files | 1 per file, cap ~3 |

Parallel = multiple Bash calls in one response.

## After it finishes

agy's "done" is a claim, not proof.
1. Read the real diff, not agy's summary.
2. Strip scope creep: files or changes you didn't ask for.
3. Run tests/build/typecheck; exercise user-facing changes.
4. Fix, or send `agy --continue --print` with the specific problem.

Summarize results for the user and report what agy got wrong.
