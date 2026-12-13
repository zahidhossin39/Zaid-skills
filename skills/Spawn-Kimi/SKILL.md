---
name: Spawn-Kimi
description: Spawn the Kimi Code CLI (`kimi`), a separate Moonshot-backed agent, to code or research, in parallel or in other project folders. Use ONLY when the user names it — "kimi", "Spawn-Kimi", "K3", or "K2.7".
---

# Spawn-Kimi (kimi)

`kimi` is a separate CLI agent, unrelated to Claude Code's Agent tool.

## 1. Commit first (coding runs)

Kimi edits files in place. Before any run that edits files: `git status`, commit or `git stash -u`, then spawn. Diff against that baseline afterwards.

## 2. Write the prompt

Invoke the `writing-for-agents` skill and write the kimi prompt by it. Add what Kimi cannot know: absolute file paths, the approach, the existing helper or pattern to follow.

## 3. Run it

Kimi's workspace is the shell's cwd, so `cd` into the project:

```bash
cd "D:/abs/project" && kimi -m kimi-code/k3-low -p "task"
```

| Model | Use |
|---|---|
| `kimi-code/k3-low` | default (K3, low effort) |
| `kimi-code/kimi-for-coding` | only when the user says K2.7 |

`k3-low` is a custom alias in `~/.kimi-code/config.toml` (Kimi has no effort flag; effort is set per model there).

**Gotchas:**
- `-p` already runs unattended and auto-approves edits. `--auto` / `--yolo` are rejected with `-p` ("Cannot combine --prompt with --auto").
- Extra folders: `--add-dir "D:/other"`.
- Follow-up in the same session: `kimi -c -p "..."` from the same cwd.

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

Kimi's "done" is a claim, not proof.
1. Read the real diff, not Kimi's summary.
2. Strip scope creep: files or changes you didn't ask for.
3. Run tests/build/typecheck; exercise user-facing changes.
4. Fix, or send `kimi -c -p` with the specific problem.

Summarize results for the user and report what Kimi got wrong.
