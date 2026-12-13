#!/usr/bin/env python3
"""Update GitHub-sourced skills without losing local edits (3-way merge), in two steps.

  python update_skill.py merge <skill> [<skill> ...]     build merged copies in a work folder, report clashes
  python update_skill.py apply <skill> [<skill> ...]     install the merged copies into every copy of the skill
  python update_skill.py status                          list what is waiting in the work folder
  python update_skill.py take <skill> <file> mine|upstream   resolve all clashes in one file to one side

merge   For each skill: the old original (~/.skill-registry/_base/<skill>, or the closest of the repo's
        last 200 commits when there is none), the installed copy and GitHub's newest version are merged
        file by file into ~/.skill-registry/_work/<skill>/. A file both sides changed in the same place
        keeps clash markers (<<<<<<< mine / >>>>>>> upstream) and is listed. Nothing installed changes.
        Binary files are never line-merged: when both sides changed one, upstream wins and it is listed.
apply   Refuses while any clash marker is left. Backs every differing copy up to the trash
        (~/.skill-registry/_trash/<skill>-update-old-<time>/ with .copies.json), writes the merged
        files into every real copy (links are followed, so a junction is written once), resets
        _base/<skill> to GitHub's version, and refreshes the install fingerprint in the lock file.

Sources come from the npx-skills lock files and ~/.skill-registry/sources.json (see check_updates.py
--learn). Repos are cached in ~/.skill-registry/_cache/. Needs git.
"""
import hashlib, json, os, shutil, subprocess, sys, time

HOME = os.path.expanduser("~")
REG = os.path.join(HOME, ".skill-registry")
WORK, CACHE, TRASH, BASE = (os.path.join(REG, d) for d in ("_work", "_cache", "_trash", "_base"))
LOCKS = [os.path.join(HOME, ".agents", ".skill-lock.json"), os.path.join(HOME, "skills-lock.json")]
SKILL_DIRS = [".agents/skills", ".claude/skills", ".gemini/config/skills", ".gemini/skills",
              ".gemini/antigravity/skills", ".codex/skills", ".cursor/skills", ".antigravity/skills"]
SKIP = {".git", "__pycache__", "node_modules"}


def git(repo, *a, check=True):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True)
    if check and r.returncode:
        raise RuntimeError("git %s: %s" % (" ".join(a), r.stderr.decode(errors="replace").strip()))
    return r.stdout


def sources():
    out = {}
    for p in LOCKS:
        try:
            out.update(json.load(open(p, encoding="utf-8")).get("skills", {}))
        except (OSError, ValueError):
            pass
    try:
        for k, v in json.load(open(os.path.join(REG, "sources.json"), encoding="utf-8")).items():
            out.setdefault(k, v)
    except (OSError, ValueError):
        pass
    return out


def copies(name):
    """Every installed copy, real folders only once (a junction/symlink resolves to its target)."""
    seen, out = set(), []
    for d in SKILL_DIRS:
        p = os.path.join(HOME, d, name)
        if os.path.isfile(os.path.join(p, "SKILL.md")):
            r = os.path.normcase(os.path.realpath(p))
            if r not in seen:
                seen.add(r)
                out.append(os.path.realpath(p))
    return out


def read_dir(p):
    out = {}
    for root, dirs, files in os.walk(p):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            if f in (".copies.json", ".merge.json"):
                continue
            fp = os.path.join(root, f)
            out[os.path.relpath(fp, p).replace("\\", "/")] = open(fp, "rb").read()
    return out


def binary(b):
    return b"\0" in b[:8000]


def norm(b):
    return b if binary(b) else b.replace(b"\r\n", b"\n")


def repo_dir(repo, deep=False):
    d = os.path.join(CACHE, repo.replace("/", "_"))
    url = "https://github.com/%s.git" % repo
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(CACHE, exist_ok=True)
        # no checkout: Windows path-length limits break checkouts of big repos, and git show is enough
        subprocess.run(["git", "clone", "-q", "--no-checkout", "--depth", "200" if deep else "1", url, d],
                       check=True, capture_output=True)
    else:
        git(d, "fetch", "-q", "--depth", "200" if deep else "1", "origin")
        git(d, "update-ref", "HEAD", "FETCH_HEAD")
    if deep and git(d, "rev-parse", "--is-shallow-repository").strip() == b"true":
        git(d, "fetch", "-q", "--deepen", "199", "origin", check=False)
    return d


def tree_files(d, rev, folder):
    out = {}
    lines = git(d, "ls-tree", "-r", "-z", rev, "--", folder + "/").split(b"\0")
    for l in filter(None, lines):
        meta, path = l.split(b"\t", 1)
        mode, kind, sha = meta.split()
        if kind != b"blob":
            continue
        rel = path.decode()[len(folder) + 1:]
        if rel.lower() == "skill.md":
            rel = "SKILL.md"  # some repos ship skill.md; installed copies always use SKILL.md
        data = git(d, "cat-file", "blob", sha.decode())
        if mode == b"120000":  # symlink: install the file it points to, not the link text
            target = os.path.normpath(os.path.join(os.path.dirname(path.decode()), data.decode())).replace("\\", "/")
            r = subprocess.run(["git", "-C", d, "show", "%s:%s" % (rev, target)], capture_output=True)
            if r.returncode:
                print("  skipped %s: link to a folder or missing file (%s)" % (rel, target))
                continue
            data = r.stdout
        out[rel] = data
    return out


def distance(a, b):
    keys = set(a) | set(b)
    return sum(norm(a.get(k, b"")) != norm(b.get(k, b"")) for k in keys)


def merge3(mine, base, theirs):
    """Return (bytes, clash) for one file present on all sides."""
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        paths = []
        for n, data in (("mine", mine), ("base", base), ("up", theirs)):
            p = os.path.join(t, n)
            open(p, "wb").write(norm(data))
            paths.append(p)
        r = subprocess.run(["git", "merge-file", "-p", "-L", "mine", "-L", "base", "-L", "upstream", *paths],
                           capture_output=True)
        return r.stdout, r.returncode != 0


def do_merge(names):
    src, by_repo = sources(), {}
    for n in names:
        e = src.get(n)
        if not e or not e.get("source") or not e.get("skillPath"):
            print("%s: no GitHub source recorded (check_updates.py --learn ...)" % n)
            continue
        if not copies(n):
            print("%s: not installed" % n)
            continue
        by_repo.setdefault(e["source"], []).append((n, os.path.dirname(e["skillPath"]).replace("\\", "/")))
    report = []
    for repo, items in by_repo.items():
        need_history = any(not os.path.isdir(os.path.join(BASE, n)) for n, _ in items)
        try:
            d = repo_dir(repo, deep=need_history)
        except Exception as ex:
            for n, _ in items:
                print("%s: could not download %s (%s)" % (n, repo, ex))
            continue
        for n, folder in items:
            up = tree_files(d, "HEAD", folder)
            if not up:
                print("%s: %s no longer has %s" % (n, repo, folder))
                continue
            mine = read_dir(copies(n)[0])
            bp = os.path.join(BASE, n)
            if os.path.isdir(bp):
                base, bsrc = read_dir(bp), "_base"
            else:  # no untouched copy: use the commit closest to what is installed
                best = None
                for c in git(d, "log", "--format=%h", "-n", "200", "HEAD", "--", folder).decode().split():
                    f = tree_files(d, c, folder)
                    dist = distance(f, mine)
                    if best is None or dist < best[0]:
                        best = (dist, c, f)
                    if dist == 0:
                        break
                base, bsrc = (best[2], "commit " + best[1]) if best else ({}, "none")
            out = os.path.join(WORK, n)
            shutil.rmtree(out, ignore_errors=True)
            clashes, binary_clashes, mine_n, up_n = [], [], 0, 0
            for k in sorted(set(base) | set(mine) | set(up)):
                b, m, u = base.get(k), mine.get(k), up.get(k)
                nb, nm, nu = (norm(x) if x is not None else None for x in (b, m, u))
                mine_n += nm != nb
                up_n += nu != nb
                if nm == nu:
                    res = u if u is not None else m
                elif nm == nb:
                    res = u                      # only upstream changed (or deleted)
                elif nu == nb:
                    res = m                      # only the user changed (or deleted)
                elif m is None or u is None:
                    res = m if u is None else u  # one side deleted, other edited: keep the edit
                    clashes.append(k + " (deleted on one side, edited on the other: kept the edit)")
                elif binary(m) or binary(u) or b is None:
                    if binary(m) or binary(u):
                        res = u
                        binary_clashes.append(k)
                    else:
                        res, clash = merge3(m, b"", u)
                        if clash:
                            clashes.append(k)
                else:
                    res, clash = merge3(m, b, u)
                    if clash:
                        clashes.append(k)
                if res is None:
                    continue
                p = os.path.join(out, k)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "wb").write(res)
            meta = {"skill": n, "repo": repo, "folder": folder, "base": bsrc, "cache": d,
                    "local_changes": mine_n, "upstream_changes": up_n,
                    "clashes": clashes, "binary_upstream_won": binary_clashes}
            json.dump(meta, open(os.path.join(out, ".merge.json"), "w"), indent=1)
            report.append(meta)
            print(json.dumps({k: meta[k] for k in ("skill", "base", "local_changes", "upstream_changes",
                                                    "clashes", "binary_upstream_won")}))
    return report


def lock_refresh(name, repo_cache, folder):
    sha = git(repo_cache, "rev-parse", "HEAD:" + folder).decode().strip()
    for p in LOCKS:
        try:
            L = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        e = L.get("skills", {}).get(name)
        if e and len(e.get("skillFolderHash") or "") == 40 and len(sha) == 40:
            e["skillFolderHash"] = sha
            json.dump(L, open(p, "w", encoding="utf-8"), indent=2)


def do_apply(names):
    for n in names:
        out = os.path.join(WORK, n)
        mp = os.path.join(out, ".merge.json")
        if not os.path.isfile(mp):
            print("%s: nothing merged yet (run merge first)" % n)
            continue
        meta = json.load(open(mp))
        new = read_dir(out)
        left = [k for k, v in new.items() if not binary(v) and b"<<<<<<< mine" in v]
        if left:
            print("%s: clash markers still in %s; resolve them first" % (n, ", ".join(left)))
            continue
        targets = copies(n)
        stale = [t for t in targets if {k: norm(v) for k, v in read_dir(t).items()} != {k: norm(v) for k, v in new.items()}]
        if stale:
            tdir = os.path.join(TRASH, "%s-update-old-%s" % (n, time.strftime("%Y%m%d-%H%M%S")))
            rec = []
            for i, t in enumerate(stale):
                shutil.copytree(t, os.path.join(tdir, "copy%d" % i), ignore=shutil.ignore_patterns(*SKIP))
                rec.append({"path": t, "dir": "copy%d" % i})
            json.dump({"copies": rec}, open(os.path.join(tdir, ".copies.json"), "w"), indent=1)
            for t in stale:
                for entry in os.listdir(t):
                    if entry == ".git":
                        continue
                    p = os.path.join(t, entry)
                    shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)
                for k, v in new.items():
                    p = os.path.join(t, k)
                    os.makedirs(os.path.dirname(p), exist_ok=True)
                    open(p, "wb").write(v)
        up = tree_files(meta["cache"], "HEAD", meta["folder"])
        bp = os.path.join(BASE, n)
        shutil.rmtree(bp, ignore_errors=True)
        for k, v in up.items():
            p = os.path.join(bp, k)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(v)
        lock_refresh(n, meta["cache"], meta["folder"])
        shutil.rmtree(out, ignore_errors=True)
        print("%s: %d/%d copies updated%s" % (n, len(stale), len(targets), " (backup in trash)" if stale else ""))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    args = [x.rstrip("/\\") for x in args]  # tolerate folder-style names like "ask-matt/"
    if cmd == "merge" and args:
        do_merge(args)
    elif cmd == "apply" and args:
        do_apply(args)
    elif cmd == "take" and len(args) == 3 and args[2] in ("mine", "upstream"):
        # resolve every clash in one merged file to one side: take <skill> <file> mine|upstream
        p = os.path.join(WORK, args[0], args[1])
        s = open(p, encoding="utf-8", newline="").read()
        import re
        pat = re.compile(r"<<<<<<< mine\n(.*?)=======\n(.*?)>>>>>>> upstream\n", re.S)
        s, k = pat.subn(lambda m: m.group(1) if args[2] == "mine" else m.group(2), s)
        open(p, "w", encoding="utf-8", newline="").write(s)
        print("%s: %d clash(es) resolved to %s" % (args[1], k, args[2]))
    elif cmd == "status":
        for n in sorted(os.listdir(WORK)) if os.path.isdir(WORK) else []:
            mp = os.path.join(WORK, n, ".merge.json")
            if os.path.isfile(mp):
                m = json.load(open(mp))
                print("%s: %d clash(es)%s" % (n, len(m["clashes"]), ": " + ", ".join(m["clashes"]) if m["clashes"] else ""))
    else:
        print(__doc__)
