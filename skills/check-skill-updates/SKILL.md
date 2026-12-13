---
name: check-skill-updates
description: Check whether the AI skills and Claude Code plugins on this computer are the latest version, explain what's new in plain English, and update them safely, keeping any changes the user made to a skill. Use when the user asks "are my skills up to date", "is this skill the latest version", "update my skills", "check for skill updates", "what's new in <skill>", or before editing or merging a skill that came from GitHub.
---

# Check skill updates

Tell the user which skills are out of date, what changed, and update them without losing
anything they changed themselves. Many users are not technical: write every report in plain
English, short sentences, with the "why" in one line.

Run the checker with Python from this skill's folder:
`python <this-skill-folder>/scripts/check_updates.py`. It changes nothing; it only looks.

## Step 1: Check

Run the checker. It sorts everything into groups. Explain each group to the user:

| Group | What it means for the user |
|---|---|
| **Updates available** | GitHub has a newer version. |
| **changed on this computer** (tag on an update) | The user (or an earlier cleanup) edited this skill. A plain update would erase those edits, so it needs a merge (Step 3). |
| **Up to date** | Nothing to do. |
| **No longer on GitHub** | The author removed or renamed it. It still works as installed; suggest looking for its replacement in the same repo. |
| **No source recorded** | Copied in by hand, so the computer doesn't know where it came from. Offer Step 5. |
| **Could not check** | Offline, or the repo is private or renamed. (GitHub's hourly limit is handled automatically with a small download.) |

How it knows (one line each if the user asks):
- Installed skills keep a fingerprint of how they looked when installed. GitHub is asked for today's fingerprint, and a different fingerprint means there's an update.
- Plugins remember the exact version they came from. A newer version upstream means there's an update.

## Step 2: Say what's new before updating anything

For the skills or plugins the user cares about, find out *what* changed so they can decide:
- **Plugin**: read the release notes or commits since the installed version (the plugin's GitHub releases page, or `git log` in `~/.claude/plugins/marketplaces/<name>` after `git fetch`).
- **Skill**: download the new version (`check_updates.py --fetch <skill> <temp-folder>`) and compare it with the installed one.

Summarize in 2-5 plain bullets per item: new abilities, changed behavior, fixes. Then ask which to update.
Don't paste raw diffs or commit lists at the user.

## Step 3: Update, the safe way

Pick the route per item:

**A plugin (Claude Code)**: run `claude plugin marketplace update <marketplace>`, then
`claude plugin update <plugin>@<marketplace>`. Tell the user to restart Claude Code. Plugins have
no local edits to protect.

**A skill not changed on this computer**: update it directly. Use `npx skills update <skill> -y`,
or the Skillforge app's `update` tool if it's available (`mcp__skillforge__update`).

**A skill changed on this computer** (or any GitHub skill, several at once): use the merge script, never overwrite.
1. `python <this-skill-folder>/scripts/update_skill.py merge <skill> [<skill> ...]` builds merged copies in `~/.skill-registry/_work/` and prints, per skill, the local and upstream change counts and any **clashes** (files both sides changed in the same place). Nothing installed changes yet.
2. For each clash, read the `<<<<<<< mine` / `>>>>>>> upstream` hunks and decide: keep the user's edit, take the author's text, or combine them. `update_skill.py take <skill> <file> mine|upstream` settles a whole file at once; edit by hand to combine. Watch for upstream re-adding something the user deliberately removed (tracking, sponsor lines): keep the removal.
3. Tell the user in plain English what you kept from them and what's new from the author, and wait for an OK.
4. `update_skill.py apply <skill> ...` backs up every differing copy to the trash, writes the merged files into every copy (Claude Code, Antigravity's `.gemini/config/skills`, and the rest), resets `_base`, and refreshes the install record so the checker shows it as up to date.

Skills that update themselves (graphify via pip, archify via its release manifest) show their own update command in the checker's report; run that instead.

The manual method, if the script can't be used:
1. Get three versions:
   - the **old original**: the untouched copy in `~/.skill-registry/_base/<skill>` or `~/.skill-cleanup/_base/<skill>`;
   - the **user's version**: the installed folder;
   - the **new version**: `--fetch` it into a temp folder.
2. What the user changed = old original → user's version. What the author changed = old original → new version.
3. Build the merged skill: start from the new version, then re-apply the user's changes. Where both
   changed the same text, keep the author's update and fold the user's addition back in, and say so.
   If a user change is now covered by the new version, drop it and tell them why.
4. Show the user, in plain English, what was kept from their version and what's new from the author. Wait for an OK.
5. Write the merged files into **every** installed copy of the skill (it may exist under
   `.agents/skills`, `.claude/skills` and others). Then replace the untouched copy in `_base` with
   the new version, so the next update compares against the right original.

If no untouched copy exists, you can't tell the user's edits from the author's. Show the user the
differences between their version and the new one, and let them pick per change.

If the Skillforge app's tools exist, `mcp__skillforge__update` returns these three versions, and
`mcp__skillforge__apply_merge` writes the result and resets the original for you.

## Step 4: Confirm

Run the checker again. The updated items should now show as up to date. Report in 1-3 lines what
was updated and anything left for later.

## Step 5 (optional): Find where hand-copied skills came from

The checker already matches hand-copied skills by name against every repo it knows about, and
remembers each match in `sources.json`. Matches are marked as guesses. Because there's no record of
what was installed, a guessed skill that differs from GitHub might be newer upstream *or* edited
locally. Compare it before updating (Step 3's merge, choosing per change).

For the skills still listed under "No source recorded":
- look inside the skill for clues first: a `version:` line, a repo URL, a README or a changelog;
- then search GitHub for the skill's name plus a distinctive phrase from its description (use the user's research tool if they have one).

When you find the original, record it so it's checked automatically from now on:
`check_updates.py --learn <skill> <owner/repo> <path/to/SKILL.md>`. Then:
- the same content means it can be reinstalled with `npx skills add <owner>/<repo> --skill <name>` so it's tracked from now on. First save the user's copy with the clean-up-skills skill's `snapshot` command, in case they edited it.
- different content means it's an old copy. Treat it like Step 3's merge.

Ask before reinstalling anything.
