#!/usr/bin/env python3
"""Mechanical helpers for the clean-up-skills skill. Standard library only.

  python skilltool.py inventory [--json]        every installed skill, where it lives, copies, size, source
  python skilltool.py read <name>                print all text files of one skill (for reviewing it)
  python skilltool.py refs [--names a,b,...]     broken links + mentions of the given (deleted) skill names
  python skilltool.py snapshot <name>            save an untouched copy before editing (for safe updates later)
  python skilltool.py trash <name> [...]         move EVERY copy of a skill to the trash (restorable)
  python skilltool.py list-trash
  python skilltool.py restore <entry>            put a trashed skill back exactly where it was
  python skilltool.py log "<text>"               append a decision to the cleanup log

Trash and snapshots live in ~/.skill-registry (shared with the Skillforge app) when it
exists, otherwise in ~/.skill-cleanup. Trash entries use Skillforge's .copies.json format,
so the app's Trash view can show and restore them.
"""
import datetime, hashlib, json, os, re, shutil, sys, time

HOME = os.path.expanduser("~")
SKILL_DIRS = [".agents/skills", ".claude/skills", ".gemini/skills", ".gemini/antigravity/skills",
              ".gemini/config/skills", ".codex/skills", ".antigravity/skills", ".cursor/skills"]
DATA = os.path.join(HOME, ".skill-registry")
if not os.path.isdir(DATA):
    DATA = os.path.join(HOME, ".skill-cleanup")
TRASH, BASE = os.path.join(DATA, "_trash"), os.path.join(DATA, "_base")
LOG = os.path.join(DATA, "cleanup-log.md")
LOCKS = [os.path.join(HOME, ".agents", ".skill-lock.json"), os.path.join(HOME, "skills-lock.json")]
TEXT = (".md", ".txt", ".yaml", ".yml", ".json", ".py", ".js", ".mjs", ".cjs", ".sh", ".ps1", ".toml", ".html", ".css")


def is_link(p):
    return os.path.islink(p) or (hasattr(os.path, "isjunction") and os.path.isjunction(p))


def frontmatter(path):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return {}
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    out, key = {}, None
    for line in (m.group(1).splitlines() if m else []):
        kv = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip().strip("\"'")
            out[key] = "" if val in (">", "|", ">-", "|-") else val
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


def folder_hash(path):
    h = hashlib.sha256()
    for root, dirs, files in sorted(os.walk(path)):
        dirs.sort()
        for f in sorted(files):
            if f in (".origin", ".copies.json"):
                continue
            p = os.path.join(root, f)
            h.update(os.path.relpath(p, path).replace("\\", "/").encode())
            try:
                h.update(open(p, "rb").read().replace(b"\r\n", b"\n"))
            except OSError:
                pass
    return h.hexdigest()[:12]


def size_kb(path):
    return round(sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(path) for f in fs) / 1024, 1)


def locks():
    out = {}
    for p in LOCKS:
        try:
            out.update(json.load(open(p, encoding="utf-8")).get("skills", {}))
        except (OSError, ValueError):
            pass
    return out


def copies(name):
    return [p for p in (os.path.join(HOME, d, name) for d in SKILL_DIRS) if os.path.lexists(p)]


def plugin_skills():
    """Skills that come inside Claude Code plugins. Read-only here: plugins update as a unit."""
    out = []
    try:
        inst = json.load(open(os.path.join(HOME, ".claude", "plugins", "installed_plugins.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return out
    for plugin, entries in inst.get("plugins", {}).items():
        for e in entries:
            sk = os.path.join(e.get("installPath", ""), "skills")
            for n in sorted(os.listdir(sk)) if os.path.isdir(sk) else []:
                if os.path.isfile(os.path.join(sk, n, "SKILL.md")):
                    out.append({"name": n, "plugin": plugin, "version": e.get("version"), "path": os.path.join(sk, n)})
    return out


def inventory():
    names = sorted({n for d in SKILL_DIRS if os.path.isdir(os.path.join(HOME, d))
                    for n in os.listdir(os.path.join(HOME, d))
                    if os.path.isfile(os.path.join(HOME, d, n, "SKILL.md")) or is_link(os.path.join(HOME, d, n))})
    lk = locks()
    rows = []
    for n in names:
        where, real = [], None
        for p in copies(n):
            d = os.path.relpath(os.path.dirname(p), HOME).replace("\\", "/")
            if is_link(p):
                tgt = os.path.realpath(p)
                where.append({"dir": d, "kind": "link", "to": tgt, "broken": not os.path.isdir(tgt)})
            else:
                where.append({"dir": d, "kind": "folder", "hash": folder_hash(p)})
                real = real or p
        fm = frontmatter(os.path.join(real or os.path.realpath(copies(n)[0]), "SKILL.md"))
        hashes = {w["hash"] for w in where if w["kind"] == "folder"}
        rows.append({
            "name": n,
            "description": fm.get("description", ""),
            "only_runs_when_asked": fm.get("disable-model-invocation", "").lower() == "true",
            "source": lk.get(n, {}).get("source", "") or "hand-copied / unknown",
            "size_kb": size_kb(real) if real else 0,
            "copies": where,
            "copies_differ": len(hashes) > 1,
            "path": real,
        })
    return {"skills": rows, "plugin_skills": plugin_skills()}


def cmd_inventory(args):
    inv = inventory()
    if "--json" in args:
        print(json.dumps(inv, indent=1))
        return
    for r in inv["skills"]:
        flags = []
        if r["copies_differ"]:
            flags.append("COPIES DIFFER")
        if any(w.get("broken") for w in r["copies"]):
            flags.append("BROKEN LINK")
        if r["only_runs_when_asked"]:
            flags.append("manual-only")
        where = ", ".join("%s(%s)" % (w["dir"], w["kind"]) for w in r["copies"])
        print("- %s  [%s KB, %s]%s\n    %s\n    in: %s" % (r["name"], r["size_kb"], r["source"],
              ("  !! " + "; ".join(flags)) if flags else "", r["description"][:160], where))
    if inv["plugin_skills"]:
        print("\nInside Claude Code plugins (update/remove the whole plugin, not single skills):")
        for p in inv["plugin_skills"]:
            print("- %s  (plugin %s v%s)" % (p["name"], p["plugin"], p["version"]))
    print("\n%d skills, %d plugin skills" % (len(inv["skills"]), len(inv["plugin_skills"])))


def cmd_read(args):
    name = args[0]
    root = next((p for p in copies(name) if not is_link(p)), None) or (copies(name) and os.path.realpath(copies(name)[0]))
    if not root:
        sys.exit("no skill named " + name)
    for r, dirs, fs in os.walk(root):
        dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "_archive")]
        for f in sorted(fs):
            p = os.path.join(r, f)
            if f.endswith(TEXT) and os.path.getsize(p) < 200_000:
                print("\n===== %s =====" % os.path.relpath(p, root))
                print(open(p, encoding="utf-8", errors="replace").read())
            else:
                print("\n===== %s (binary or large, %d bytes, skipped) =====" % (os.path.relpath(p, root), os.path.getsize(p)))


def cmd_refs(args):
    names = []
    if "--names" in args:
        names = [n for n in args[args.index("--names") + 1].split(",") if n]
    installed = {r["name"] for r in inventory()["skills"]}
    seen = set()
    for d in SKILL_DIRS:
        base = os.path.join(HOME, d)
        for n in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            root = os.path.realpath(os.path.join(base, n))
            if root in seen or not os.path.isdir(root) or n == "synced":  # synced = the Claude app's own skills
                continue
            seen.add(root)
            for r, dirs, fs in os.walk(root):
                dirs[:] = [x for x in dirs if x not in ("node_modules", ".git", "_archive")]
                for f in fs:
                    if not f.endswith(".md"):
                        continue
                    p = os.path.join(r, f)
                    in_code = False
                    for i, line in enumerate(open(p, encoding="utf-8", errors="replace"), 1):
                        if line.lstrip().startswith("```"):
                            in_code = not in_code  # links inside code examples are illustrations, not real links
                        if in_code:
                            continue
                        for link in re.findall(r"\]\(([^)#\s]+)", line) + re.findall(r"`(\.\.?/[^`\s]+\.md)`", line):
                            if (link.startswith(("http", "mailto:")) or any(c in link for c in "<{*")
                                    or not re.search(r"[./]", link)):
                                continue  # web links, placeholders like <id>.md or (url), wildcards
                            # Authors write paths relative to the file, the skill folder, or the skills folder.
                            if not any(os.path.exists(os.path.normpath(os.path.join(b, link))) for b in (r, root, base)):
                                print("BROKEN LINK  %s:%d  -> %s" % (p, i, link))
                        for nm in names:
                            if nm not in installed and re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(nm), line):
                                print("MENTIONS DELETED '%s'  %s:%d  %s" % (nm, p, i, line.strip()[:140]))


def set_base(name, src):
    dst = os.path.join(BASE, name)
    if os.path.isdir(dst):
        return False
    os.makedirs(BASE, exist_ok=True)
    shutil.copytree(src, dst, symlinks=False)
    return True


def cmd_snapshot(args):
    for name in args:
        src = next((p for p in copies(name) if not is_link(p)), None)
        if not src:
            print("skip %s: no real folder found" % name)
        elif set_base(name, src):
            print("saved untouched copy of %s -> %s" % (name, os.path.join(BASE, name)))
        else:
            print("%s already has an untouched copy (kept as is)" % name)


def cmd_trash(args):
    for name in args:
        cs = copies(name)
        if not cs:
            print("skip %s: not installed" % name)
            continue
        reals, links = [], []
        for p in cs:
            if is_link(p):
                links.append(p)
            elif not any(os.path.samefile(p, r) for r in reals):
                reals.append(p)
        if reals:
            set_base(name, reals[0])
        dest = os.path.join(TRASH, "%s-%d" % (name, int(time.time())))
        os.makedirs(dest)
        pending = [{"path": os.path.abspath(p),
                    "link": "junction" if hasattr(os.path, "isjunction") and os.path.isjunction(p) else "symlink",
                    "target": os.readlink(p).replace("\\\\?\\", "")} for p in links]
        done = []
        try:
            for i, p in enumerate(reals):
                shutil.move(p, os.path.join(dest, str(i)))
                done.append({"path": os.path.abspath(p), "dir": str(i)})
                print("moved %s -> trash" % p)
            for c in pending:
                try:  # never rmtree a link: that would delete the files it points to
                    os.unlink(c["path"])
                except OSError:
                    os.rmdir(c["path"])
                done.append(c)
                print("removed link %s (pointed to %s)" % (c["path"], c["target"]))
        finally:
            json.dump({"copies": done}, open(os.path.join(dest, ".copies.json"), "w", encoding="utf-8"), indent=2)
        print("trash entry: %s" % os.path.basename(dest))


def cmd_list_trash(args):
    for e in sorted(os.listdir(TRASH)) if os.path.isdir(TRASH) else []:
        m = re.match(r"^(.+)-(\d+)$", e)
        if m:
            print("%s  (deleted %s)" % (e, datetime.datetime.fromtimestamp(int(m.group(2))).strftime("%Y-%m-%d %H:%M")))


def cmd_restore(args):
    entry = args[0]
    if entry != os.path.basename(entry) or not re.match(r"^.+-\d+$", entry):
        sys.exit("bad trash entry name")
    p = os.path.join(TRASH, entry)
    try:
        cs = json.load(open(os.path.join(p, ".copies.json"), encoding="utf-8"))["copies"]
    except (OSError, ValueError, KeyError):
        dest = open(os.path.join(p, ".origin"), encoding="utf-8").read().strip()  # older single-folder entry
        if os.path.exists(dest):
            sys.exit("already exists: " + dest)
        os.remove(os.path.join(p, ".origin"))
        shutil.move(p, dest)
        print("restored " + dest)
        return
    for c in cs:
        if os.path.lexists(c["path"]):
            sys.exit("already exists: " + c["path"])
    for c in sorted(cs, key=lambda c: "link" in c):  # folders first, so links have a target
        os.makedirs(os.path.dirname(c["path"]), exist_ok=True)
        if "dir" in c:
            shutil.move(os.path.join(p, c["dir"]), c["path"])
        elif os.name == "nt" and c["link"] == "junction":
            import _winapi
            _winapi.CreateJunction(c["target"], c["path"])
        else:
            os.symlink(c["target"], c["path"], target_is_directory=True)
        print("restored " + c["path"])
    os.remove(os.path.join(p, ".copies.json"))
    os.rmdir(p)


def cmd_log(args):
    os.makedirs(DATA, exist_ok=True)
    new = not os.path.isfile(LOG)
    with open(LOG, "a", encoding="utf-8") as f:
        if new:
            f.write("# Skill cleanup log\n\nEvery keep / merge / delete decision, newest last, so later cleanups don't redo them.\n\n")
        f.write("- %s: %s\n" % (datetime.date.today().isoformat(), " ".join(args)))
    print("logged to " + LOG)


if __name__ == "__main__":
    cmds = {"inventory": cmd_inventory, "read": cmd_read, "refs": cmd_refs, "snapshot": cmd_snapshot,
            "trash": cmd_trash, "list-trash": cmd_list_trash, "restore": cmd_restore, "log": cmd_log}
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        sys.exit(__doc__)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cmds[sys.argv[1]](sys.argv[2:])
