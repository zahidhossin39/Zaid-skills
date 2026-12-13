---
name: clean-up-skills
description: Tidy up the AI skills installed on this computer. Finds skills that do the same job, skills that are broken or useless, and skills that only work in another app, then merges the good parts into the best skill and moves the rest to a restorable trash, a few skills at a time with the user's approval. Use when the user says "clean up my skills", "too many skills", "remove duplicate skills", "which skills do I not need", "merge similar skills", "audit my skills", or wants to make their skills fewer and stronger.
---

# Clean up skills

Help the user end up with fewer, stronger skills. Many users are not technical, so
every message to them is plain English: short sentences, no jargon, and a one-line
"why" behind every proposal so they can decide for themselves.

Nothing is ever permanently deleted. Removed skills go to a trash folder and can be
put back with one command. That is what makes it safe to be decisive.

The helper script does the mechanical work. Run it with Python from this skill's folder:
`python <this-skill-folder>/scripts/skilltool.py <command>`. Run it with no command to see all commands.

## Step 1: Agree the ground rules (one short round)

Ask, with your recommended answer for each:

1. **Scope**: all installed skills (recommended), or only some groups?
2. **What counts as removable** (they can pick several):
   - a duplicate of a better skill
   - says only what the AI already does by itself
   - broken, or built only for another app (e.g. it needs the Cursor editor)
   - a topic they will never need

   Recommend the first three. Skills they "won't use right now but maybe later" stay installed.
3. **Batch size**: 5-10 skills per round, grouped by topic (recommended).

If `~/.skill-registry/cleanup-log.md` or `~/.skill-cleanup/cleanup-log.md` exists, read it first. It
holds past decisions ("kept X because Y"). Don't re-propose something already decided unless the skill changed.

## Step 2: Take stock

Run `skilltool.py inventory`. It lists every skill, where it is installed, its source, its size,
and warnings:
- **COPIES DIFFER**: two copies of the same skill have different content.
- **BROKEN LINK**: a shortcut points at a folder that is gone.

Group the skills by topic (security, writing, video, planning, ...). Show the user the
groups as the plan for the rounds, starting with the groups most likely to have overlap.

## Step 3: For each round, read everything, then propose

Read every file of every skill in the round (`skilltool.py read <name>`), not just the
description. Overlap and broken parts hide in the body and the extra files.

For each skill decide one of these, with a reason you can back with something you read:

- **Keep**: unique and useful.
- **Keep and fix**: useful, but has a broken link, an outdated file name, a wrong path, or a contradiction with another skill.
- **Merge, then remove**: another skill does the same job better. Move its few unique good parts into that skill first.
- **Remove**: nothing unique left, or it can't work here.

Judgement calls that came up before and held up:
- **One skill, several app folders**: each AI app reads its own folder (`.claude/skills`, `.agents/skills`, `.gemini/config/skills`, `.codex/skills` and others). The inventory lists every copy. A change or removal must reach all of them, or the app reading the forgotten folder keeps the old version. `trash` already handles every folder. For edits, copy the finished skill over each real copy.
- **Two skills with the same name in different places**: for example one in `.claude/skills` (Claude Code) and one in `.agents/skills` (other apps like Antigravity). They are the same skill installed for two apps, not a duplicate. Keep both copies in sync instead.
- **A skill inside a plugin**: it updates and uninstalls with its plugin. Don't edit or trash it one by one; suggest disabling the plugin if the whole plugin is unwanted.
- **A copy also lives inside one project folder**: that alone doesn't make the global one removable. Project folders get deleted, so ask first.
- **Similar names, different jobs**: e.g. "choose between options" vs "attack a decision already made", or a general teacher vs a programming-only teacher. Keep both and say why in one line.
- **Settings that only work in one app** (special agent types, model names, editor folders): if the user doesn't use that app, remove the skill or port it, and ask which.
- **Two skills giving opposite instructions** (different folders or rules for the same thing): pick one owner and point the other at it.
- **A skill that came from GitHub**: before merging anything into it, check whether a newer version exists (the `check-skill-updates` skill does this). Merging into an old copy wastes work, because the update may have changed the same text.

### Show the proposal in this exact shape

Before asking for approval, write it out in plain English:

```
### Remove
1. <skill>: <one line: what it does, and why it's not needed>

### Merge (what goes where)
- <skill A> -> <skill B>: <the specific good parts that move, in plain words>

### Keep and fix
- <skill>: <what's broken and the fix>

### Keep as is
- <skill>: <one line why>

Result: <N> skills become <M>.
```

Write "Merge: none" when there is nothing to merge. Then ask for approval with multi-select
options, one per change, so the user can tick only some. Never apply anything they didn't tick.

## Step 4: Apply what was approved

In this order, so nothing is lost:

1. **Save an untouched copy** of every skill you are about to edit: `skilltool.py snapshot <name>`.
   If that skill later gets an update, this copy lets the update keep the user's changes.
2. **Merge**: edit the receiving skill. Keep its voice and structure, add only the unique
   parts, and fix any links you moved.
3. **Edit every copy**: if a skill has more than one real folder (see the inventory), edit all of them, or copy the edited one over the others.
4. **Remove**: `skilltool.py trash <name> ...`. It moves every copy and shortcut at once and prints a trash entry name for each skill.
5. **Fix what pointed at the removed skills**: `skilltool.py refs --names a,b,c` lists other
   skills that still mention them, plus any broken links. Update each mention to the skill that replaced it.
6. **Log it**: `skilltool.py log "Removed X (dup of Y, merged its checklist into Y). Kept Z: unique."`
   Write one line per decision, including what you kept and why.

If the Skillforge app's tools are available (`mcp__skillforge__*`), its delete and restore do the
same as `trash` and `restore`, and its Trash view shows the same entries. Either way works.

Then report in 2-4 plain lines: what was removed, what got stronger, and what's next.

## Step 5: Repeat, then finish

Do the next group. When all groups are done, offer:
- **Grouping**: put skills they don't use daily into groups they can switch off, if their tool supports that (Skillforge loadouts, for example).
- **Emptying the trash**: after a few days of not missing anything, `skilltool.py list-trash` shows what's there. Permanent deletion is the user's own action; tell them where the folder is.

## Undo

`skilltool.py list-trash`, then `skilltool.py restore <entry>` puts every copy and shortcut back exactly where it was.
