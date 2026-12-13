# Zaid-skills

Every AI agent skill I use, for Claude Code, Antigravity and other agents, in one place.
The repo records where each skill came from, so a new PC can be set up in one command, and so
skills from other authors can still be updated from their GitHub repos without losing my edits.

See **[SKILLS.md](SKILLS.md)** for the full list, grouped by author.

## Layout

| Path | What it is |
|---|---|
| `skills/<name>/` | The skill as I use it (my edits included) |
| `variants/<app>/<name>/` | Only for skills whose copy in one app differs on purpose (e.g. Claude Code's ponytail copies are slash-only) |
| `skills.json` | Per skill: source repo + folder (or `own`), license, which apps get it, which copies are links. Also my plugins. |
| `licenses/` | The license of every source repo whose skills are copied here |
| `sync.py` | The tool below (Python standard library + git) |

App folders: `agents` = `~/.agents/skills`, `claude` = `~/.claude/skills`, `antigravity` = `~/.gemini/config/skills`,
plus `gemini`, `antigravity-old`, `codex`, `cursor`.

## Use

```powershell
python sync.py status    # what changed here or in the repo, and which skills have updates online
python sync.py sync      # two-way sync: changes here go to GitHub, changes from another PC come here
python sync.py update    # pull updates for downloaded skills (3-way merge keeps my edits), then sync
python sync.py install   # new PC: put every skill into the right app folders
```

**New PC:**

```powershell
git clone https://github.com/zahidhossin39/Zaid-skills skills-repo
python skills-repo\sync.py install
```

`install` also tells the update checker (`~/.skill-registry/sources.json`) where every downloaded skill
came from, and prints the commands for my Claude Code and Antigravity plugins.

**Private paths:** folders on my PC are stored as placeholders like `{{SECOND_BRAIN}}`. A local `.private.json`
(never committed) maps them to real paths, and `install` lists any a new PC still needs.

**How sync decides:** `.sync-state.json` (local, not committed) remembers each skill as it was at the last
sync on this PC. Changed here only → goes to the repo. Changed in the repo only → installed here. Changed on
both → it stops and asks for `--prefer device` or `--prefer repo`. Anything replaced or deleted on this PC is
moved to `~/.skill-registry/_trash`, never just removed. Before every commit it checks for API keys and
tokens and refuses to commit if it finds one.

## Credits

Skills under other authors' names belong to them and keep their licenses (see `licenses/` and SKILLS.md).
My own skills are marked "own" in `skills.json`.
