#!/usr/bin/env python3
"""Zaid's skills: one repo for every AI skill used on this PC (Claude Code, Antigravity and other agents).

  python sync.py status            what differs between this PC and the repo, and which skills have updates online
  python sync.py sync              pull the repo, then sync both ways and push:
                                     changed on this PC -> copied into the repo
                                     changed in the repo (another PC) -> installed on this PC
  python sync.py install           new PC: install every skill into the apps listed for it (then runs sync)
  python sync.py update            update downloaded skills from their GitHub repos with a 3-way merge
                                   (your edits are kept), then sync
Flags:  --no-push   commit but do not push        --dry-run   only show what would happen
        --prefer device|repo       which side wins when a skill changed on both sides since the last sync

skills.json records, for every skill: where it came from (GitHub repo + folder, or "own"), its license,
which apps get it, which app copies are links (junctions) and which apps have their own variant.
.sync-state.json (not committed) remembers what each skill looked like at the last sync on this PC,
which is how a change here is told apart from a change made on another PC.
Standard library + git only.
"""
import datetime, hashlib, json, os, re, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
MANIFEST, STATE = os.path.join(ROOT, "skills.json"), os.path.join(ROOT, ".sync-state.json")
# .private.json (never committed): {"{{PLACEHOLDER}}": "real path on this PC"}. The repo only ever holds the
# placeholder; installing on this PC puts the real path back. A new PC fills in its own values.
PRIVATE = {}
REG = os.path.join(HOME, ".skill-registry")
APPS = {"agents": ".agents/skills", "claude": ".claude/skills", "antigravity": ".gemini/config/skills",
        "gemini": ".gemini/skills", "antigravity-old": ".gemini/antigravity/skills",
        "codex": ".codex/skills", "cursor": ".cursor/skills"}
SKIP = {".git", "__pycache__", "node_modules", ".copies.json", ".merge.json"}
SECRETS = re.compile(rb"(sk-ant-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{32,}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}"
                     rb"|AIza[0-9A-Za-z_-]{35}|xox[bap]-[A-Za-z0-9-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
UPD = next((d for d in (os.path.join(ROOT, "skills", "check-skill-updates", "scripts"),
                        os.path.join(HOME, ".agents", "skills", "check-skill-updates", "scripts"))
            if os.path.isfile(os.path.join(d, "update_skill.py"))), "")  # repo copy, or this PC's before the first sync
ARGS = sys.argv[1:]
DRY, NOPUSH = "--dry-run" in ARGS, "--no-push" in ARGS
PREFER = ARGS[ARGS.index("--prefer") + 1] if "--prefer" in ARGS else None


# ---------- files ----------
def _swap(files, pairs):
    out = {}
    for k, v in files.items():
        if b"\0" not in v[:8000]:
            for a, b in pairs:
                v = v.replace(a, b)
        out[k] = v
    return out


def redact(files):
    """Real paths -> placeholders (both slash styles), for anything that goes into the repo."""
    return _swap(files, [(form.encode(), ph.encode()) for ph, real in PRIVATE.items()
                         for form in {real, real.replace("\\", "/")}])


def unredact(files):
    return _swap(files, [(ph.encode(), real.encode()) for ph, real in PRIVATE.items()])


def read_dir(p):
    out = {}
    for root, dirs, files in os.walk(p):
        dirs[:] = sorted(d for d in dirs if d not in SKIP)
        for f in files:
            if f not in SKIP:
                fp = os.path.join(root, f)
                out[os.path.relpath(fp, p).replace("\\", "/")] = open(fp, "rb").read()
    return out


def norm(b):
    return b if b"\0" in b[:8000] else b.replace(b"\r\n", b"\n")


def digest(files):
    h = hashlib.sha1()
    for k in sorted(files):
        h.update(k.encode() + b"\0" + norm(files[k]) + b"\0")
    return h.hexdigest()


def is_link(p):
    return os.path.islink(p) or (hasattr(os.path, "isjunction") and os.path.isjunction(p)) or \
        os.path.normcase(os.path.realpath(p)) != os.path.normcase(os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p)))


def unlink(p):
    os.unlink(p) if os.path.islink(p) else os.rmdir(p)  # rmdir removes a junction, never its target


def mirror(files, dest):
    """Make folder dest hold exactly these files (a .git folder inside is kept)."""
    if os.path.lexists(dest) and is_link(dest):
        unlink(dest)
    os.makedirs(dest, exist_ok=True)
    for e in os.listdir(dest):
        if e != ".git":
            p = os.path.join(dest, e)
            shutil.rmtree(p) if os.path.isdir(p) and not is_link(p) else (unlink(p) if is_link(p) else os.remove(p))
    for k, v in files.items():
        p = os.path.join(dest, k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "wb").write(v)


def make_link(link, target):
    if os.path.lexists(link):
        if os.path.normcase(os.path.realpath(link)) == os.path.normcase(os.path.realpath(target)):
            return
        unlink(link) if is_link(link) else shutil.rmtree(link)
    os.makedirs(os.path.dirname(link), exist_ok=True)
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", link, target], check=True, capture_output=True)
    else:
        os.symlink(target, link)


def to_trash(name, paths, why):
    """Soft delete: same trash folder and record format Skillforge and the cleanup skills use."""
    real = [p for p in paths if os.path.isdir(p) and not is_link(p)]
    if real:
        t = os.path.join(REG, "_trash", "%s-%s-%s" % (name, why, time.strftime("%Y%m%d-%H%M%S")))
        rec = []
        for i, p in enumerate(real):
            shutil.copytree(p, os.path.join(t, "copy%d" % i), ignore=shutil.ignore_patterns(*SKIP))
            rec.append({"path": p, "dir": "copy%d" % i})
        json.dump({"copies": rec}, open(os.path.join(t, ".copies.json"), "w"), indent=1)
    for p in paths:
        if os.path.lexists(p):
            unlink(p) if is_link(p) else shutil.rmtree(p)


# ---------- the two sides ----------
def scan_device():
    """{skill: {"apps", "links", "variants", "files", "vfiles"}} from every app folder on this PC."""
    found = {}
    for app, rel in APPS.items():
        d = os.path.join(HOME, rel)
        if os.path.isdir(d):
            for n in sorted(os.listdir(d)):
                if os.path.isfile(os.path.join(d, n, "SKILL.md")):
                    found.setdefault(n, {})[app] = os.path.join(d, n)
    out = {}
    for n, where in found.items():
        real = {a: os.path.normcase(os.path.realpath(p)) for a, p in where.items()}
        canon = next((a for a in APPS if a in where and not is_link(where[a])), next(a for a in APPS if a in where))
        links, owners = {}, {}
        for a in [canon] + [b for b in APPS if b in where and b != canon]:  # real copy first, so links point at it
            owner = next((b for b in owners if owners[b] == real[a]), None)
            if owner and is_link(where[a]):
                links[a] = owner
            else:
                owners[a] = real[a]
        files = redact(read_dir(where[canon]))
        main = digest(files)
        vfiles = {}
        for a in owners:
            if a != canon:
                f = redact(read_dir(where[a]))
                if digest(f) != main:
                    vfiles[a] = f
        out[n] = {"apps": [a for a in APPS if a in where], "links": links, "files": files, "vfiles": vfiles,
                  "paths": where}
    return out


def repo_skill(n, m):
    e = m["skills"].get(n)
    if not e or not e.get("store", True) or not os.path.isdir(os.path.join(ROOT, "skills", n)):
        return None
    return {"apps": e["apps"], "links": e.get("links", {}), "files": read_dir(os.path.join(ROOT, "skills", n)),
            "vfiles": {a: read_dir(os.path.join(ROOT, "variants", a, n)) for a in e.get("variants", [])}}


def bundle_hash(s):
    return digest({"main/" + k: v for k, v in s["files"].items()} |
                  {"%s/%s" % (a, k): v for a, f in s["vfiles"].items() for k, v in f.items()} |
                  {"layout": json.dumps([s["apps"], s["links"]], sort_keys=True).encode()})


def load(p, default):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(p, data):
    json.dump(data, open(p, "w", encoding="utf-8", newline="\n"), indent=1, sort_keys=True, ensure_ascii=False)


# ---------- where a skill came from ----------
def registry_sources():
    out = {}
    for p in (os.path.join(HOME, ".agents", ".skill-lock.json"), os.path.join(HOME, "skills-lock.json")):
        for k, v in load(p, {}).get("skills", {}).items():
            out[k] = {"source": v.get("source"), "skillPath": v.get("skillPath")}
    for k, v in load(os.path.join(REG, "sources.json"), {}).items():
        out.setdefault(k, v)
    return out


def find_license(repo, folder):
    """License file nearest to the skill folder (plugin folder, then repo root). Copied into licenses/."""
    sys.path.insert(0, UPD)
    import update_skill as u
    d = u.repo_dir(repo)
    names = u.git(d, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
    parts = (folder or "").split("/")
    for i in range(len(parts), -1, -1):
        pre = "/".join(parts[:i])
        for f in names:
            if os.path.dirname(f) == pre and re.match(r"(?i)licen[cs]e(\.md|\.txt)?$", os.path.basename(f)):
                dest = "licenses/%s%s.txt" % (repo.replace("/", "__"), ("__" + pre.replace("/", "_")) if pre else "")
                if not DRY:
                    os.makedirs(os.path.join(ROOT, "licenses"), exist_ok=True)
                    open(os.path.join(ROOT, dest), "wb").write(u.git(d, "show", "HEAD:" + f))
                return dest
    return None


def describe(n, e, srcs):
    """Fill in source/path/registry/license for a skill that is new to the manifest."""
    r = srcs.get(n)
    if r and r.get("source"):
        e.setdefault("source", r["source"])
        e.setdefault("path", os.path.dirname(r.get("skillPath") or "") or None)
        e.setdefault("registry", {"source": r["source"], "skillPath": r.get("skillPath")})
    elif r:  # versioned skill (pypi / release manifest)
        e.setdefault("registry", r)
    e.setdefault("source", "own")
    if e["source"] not in ("own",) and "/" in e["source"] and not e["source"].startswith("builtin") and "license" not in e:
        e["license"] = find_license(e["source"], e.get("path"))
        if not e["license"]:
            e["store"] = False
            print("  %s: %s has no license, so it is recorded but its files are not published" % (n, e["source"]))
    return e


# ---------- plugins ----------
def plugins():
    out = {"claude": [], "antigravity": []}
    pdir = os.path.join(HOME, ".claude", "plugins")
    mps = load(os.path.join(pdir, "known_marketplaces.json"), {})
    for k, v in load(os.path.join(pdir, "installed_plugins.json"), {}).get("plugins", {}).items():
        name, mp = k.split("@", 1)
        s = mps.get(mp, {}).get("source", {})
        where = s.get("repo") or s.get("url") or mp
        out["claude"].append({"plugin": k, "version": v[0].get("version"), "marketplace": where,
                              "install": ["claude plugin marketplace add %s" % where, "claude plugin install %s" % k]})
    adir = os.path.join(HOME, ".gemini", "config", "plugins")
    if os.path.isdir(adir):
        for n in sorted(os.listdir(adir)):
            p = os.path.join(adir, n)
            url = subprocess.run(["git", "-C", p, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
            out["antigravity"].append({"plugin": n, "git": url or None,
                                       "install": ["git clone %s %s" % (url, "~/.gemini/config/plugins/" + n)] if url
                                       else ["agy plugin install %s" % n]})
    return out


# ---------- catalog ----------
def write_catalog(m):
    own = sorted(n for n, e in m["skills"].items() if e["source"] == "own")
    by = {}
    for n, e in m["skills"].items():
        if e["source"] != "own":
            by.setdefault(e["source"], []).append(n)
    L = ["# Skill catalog", "", "Generated by `sync.py` from `skills.json`. %d skills." % len(m["skills"]), "",
         "Apps: " + ", ".join("`%s` = `~/%s`" % (a, p) for a, p in APPS.items()), "",
         "## My own skills (%d)" % len(own), "", "| Skill | Apps |", "|---|---|"]
    L += ["| [%s](skills/%s) | %s |" % (n, n, ", ".join(m["skills"][n]["apps"])) for n in own]
    L += ["", "## From other authors", "", "Each keeps its author's license (linked). My edits are on top of the upstream copy.", ""]
    for src in sorted(by, key=str.lower):
        e0 = m["skills"][by[src][0]]
        link = "https://github.com/%s" % src if "/" in src and not src.startswith("builtin") else None
        lic = e0.get("license")
        L += ["### %s%s" % ("[%s](%s)" % (src, link) if link else src, " · [license](%s)" % lic if lic else ""), ""]
        for n in sorted(by[src]):
            e = m["skills"][n]
            ref = "[%s](skills/%s)" % (n, n) if e.get("store", True) else "%s (not stored: %s)" % (n, e.get("note", "see skills.json"))
            L.append("- %s — %s%s" % (ref, ", ".join(e["apps"]), " · variants: " + ", ".join(e["variants"]) if e.get("variants") else ""))
        L.append("")
    open(os.path.join(ROOT, "SKILLS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))


# ---------- writes ----------
def write_repo(n, s, m, srcs):
    e = describe(n, m["skills"].get(n, {}), srcs)
    e.update(apps=s["apps"], links=s["links"], variants=sorted(s["vfiles"]))
    for k in ("links", "variants"):
        if not e[k]:
            del e[k]
    m["skills"][n] = e
    if e.get("store", True):
        mirror(s["files"], os.path.join(ROOT, "skills", n))
    for a in APPS:
        vp = os.path.join(ROOT, "variants", a, n)
        if a in s["vfiles"] and e.get("store", True):
            mirror(s["vfiles"][a], vp)
        elif os.path.isdir(vp):
            shutil.rmtree(vp)


def drop_repo(n, m):
    m["skills"].pop(n, None)
    for p in [os.path.join(ROOT, "skills", n)] + [os.path.join(ROOT, "variants", a, n) for a in APPS]:
        shutil.rmtree(p, ignore_errors=True)


def write_device(n, s, dev):
    """Install the repo's version of a skill into every app listed for it."""
    paths = {a: os.path.join(HOME, APPS[a], n) for a in s["apps"]}
    old = dev.get(n)
    if old:
        to_trash(n, [p for a, p in old["paths"].items()], "sync-old")
        for a, p in old["paths"].items():
            if a not in paths and os.path.lexists(p):
                unlink(p) if is_link(p) else shutil.rmtree(p)
    for a in s["apps"]:
        if a not in s["links"]:
            mirror(unredact(s["vfiles"].get(a, s["files"])), paths[a])
    for a, target in s["links"].items():
        make_link(paths[a], paths[target])


def register(m):
    """Tell the update checker where each downloaded skill came from (adds, never overwrites)."""
    p = os.path.join(REG, "sources.json")
    have, known = load(p, {}), registry_sources()
    add = {n: e["registry"] for n, e in m["skills"].items() if e.get("registry") and n not in known}
    if add and not DRY:
        os.makedirs(REG, exist_ok=True)
        have.update(add)
        save(p, have)
    return len(add)


# ---------- git ----------
def git(*a, check=True):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        sys.exit("git %s failed: %s" % (" ".join(a), r.stderr.strip()))
    return r.stdout.strip()


def has_remote():
    return bool(git("remote", check=False))


def secret_check():
    bad = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            fp = os.path.join(root, f)
            data = open(fp, "rb").read()
            if SECRETS.search(data) or any(form.encode() in data for real in PRIVATE.values()
                                           for form in {real, real.replace("\\", "/")}):
                bad.append(os.path.relpath(fp, ROOT))
    if bad:
        sys.exit("Stopped: these files contain a key, token or private path, nothing was committed:\n  " + "\n  ".join(bad))


def commit_and_push(msg):
    secret_check()
    git("add", "-A")
    if not git("status", "--porcelain"):
        print("repo already up to date")
        return
    git("commit", "-q", "-m", msg)
    print("committed: " + msg)
    if has_remote() and not NOPUSH:
        git("push", "-q")
        print("pushed")


# ---------- commands ----------
def plan():
    m = load(MANIFEST, {"skills": {}})
    state = load(STATE, {})
    dev = scan_device()
    rows = []
    for n in sorted(set(dev) | set(m["skills"]), key=str.lower):
        e = m["skills"].get(n, {})
        if e.get("store", True) is False:  # recorded only (no license / built into an app)
            rows.append(("record", n) if n in dev and e.get("apps") != dev[n]["apps"] else ("same", n))
            continue
        d, r = dev.get(n), repo_skill(n, m)
        dh, rh, sh = d and bundle_hash(d), r and bundle_hash(r), state.get(n)
        if dh == rh:
            act = "same"
        elif d and not r:
            act = "remove-here" if sh and n in m.get("removed", []) else "to-repo"
        elif r and not d:
            act = "remove-repo" if sh == rh else "to-device"
        elif rh == sh:
            act = "to-repo"
        elif dh == sh:
            act = "to-device"
        else:
            act = {"device": "to-repo", "repo": "to-device"}.get(PREFER, "conflict")
        rows.append((act, n))
    return m, state, dev, rows


LABEL = {"to-repo": "changed on this PC -> repo", "to-device": "changed in repo -> this PC",
         "remove-repo": "deleted on this PC -> delete from repo", "remove-here": "deleted in repo -> move to trash here",
         "conflict": "changed on BOTH sides (rerun with --prefer device or --prefer repo)", "record": "apps changed"}


def show(rows):
    todo = [(a, n) for a, n in rows if a != "same"]
    print("%d skills, %d in sync" % (len(rows), len(rows) - len(todo)))
    for a, n in todo:
        print("  %-28s %s" % (n, LABEL[a]))
    return todo


def cmd_status():
    m, state, dev, rows = plan()
    show(rows)
    print("\nUpdates online (check-skill-updates):", flush=True)
    subprocess.run([sys.executable, os.path.join(UPD, "check_updates.py")])


def fix_drift():
    """A skill edited in one app only: copy the newest copy to its other apps.
    Differences recorded as variants in skills.json are on purpose and stay."""
    m, dev = load(MANIFEST, {"skills": {}}), scan_device()
    for n, d in dev.items():
        e = m["skills"].get(n)
        if not e:
            continue
        drift = [a for a in d["vfiles"] if a not in e.get("variants", [])]
        if not drift:
            continue
        real = [a for a in d["apps"] if a not in d["links"] and a not in e.get("variants", [])]
        newest = max(real, key=lambda a: max(os.path.getmtime(os.path.join(r, f)) for r, _, fs in os.walk(d["paths"][a]) for f in fs))
        files = read_dir(d["paths"][newest])
        stale = [a for a in real if digest(read_dir(d["paths"][a])) != digest(files)]
        print("  %-28s copies differed: newest is %s, copied to %s" % (n, newest, ", ".join(stale)))
        if not DRY:
            t = os.path.join(REG, "_trash", "%s-drift-old-%s" % (n, time.strftime("%Y%m%d-%H%M%S")))
            rec = []
            for i, a in enumerate(stale):
                shutil.copytree(d["paths"][a], os.path.join(t, "copy%d" % i), ignore=shutil.ignore_patterns(*SKIP))
                rec.append({"path": d["paths"][a], "dir": "copy%d" % i})
            json.dump({"copies": rec}, open(os.path.join(t, ".copies.json"), "w"), indent=1)
            for a in stale:
                mirror(files, d["paths"][a])


def cmd_sync():
    if has_remote() and not DRY:
        git("pull", "-q", "--ff-only")
    fix_drift()
    m, state, dev, rows = plan()
    todo = show(rows)
    if DRY or not todo:
        if not DRY:
            finish(m, state, dev, [])
        return
    srcs, done = registry_sources(), []
    for a, n in todo:
        if a in ("to-repo", "record"):
            write_repo(n, dev[n], m, srcs) if a == "to-repo" else m["skills"][n].update(apps=dev[n]["apps"])
        elif a == "to-device":
            write_device(n, repo_skill(n, m), dev)
        elif a == "remove-repo":
            drop_repo(n, m)
            m.setdefault("removed", []).append(n)
        elif a == "remove-here":
            to_trash(n, list(dev[n]["paths"].values()), "removed-in-repo")
        else:
            continue
        done.append((a, n))
    finish(m, state, scan_device(), done)


def finish(m, state, dev, done):
    m["removed"] = sorted(set(m.get("removed", [])) - set(dev))[-200:]
    for app, lst in plugins().items():  # shortcut: a PC with no plugins for an app keeps the old list (new PC)
        if lst:
            m.setdefault("plugins", {})[app] = lst
    save(MANIFEST, m)
    for a in APPS:  # drop variant folders the manifest no longer lists
        vd = os.path.join(ROOT, "variants", a)
        for n in os.listdir(vd) if os.path.isdir(vd) else []:
            if a not in m["skills"].get(n, {}).get("variants", []):
                shutil.rmtree(os.path.join(vd, n))
    write_catalog(m)
    register(m)
    for n in list(state):
        if n not in m["skills"]:
            del state[n]
    for n in m["skills"]:
        r = repo_skill(n, m)
        if r and n in dev and bundle_hash(r) == bundle_hash(dev[n]):
            state[n] = bundle_hash(r)
    save(STATE, state)
    cnt = {k: sum(1 for a, _ in done if a == k) for k in ("to-repo", "remove-repo")}
    names = ", ".join(n for a, n in done if a in ("to-repo", "remove-repo"))[:200]
    commit_and_push("Sync skills: %d changed, %d removed%s" % (cnt["to-repo"], cnt["remove-repo"], (" (%s)" % names) if names else ""))


def cmd_install():
    m = load(MANIFEST, {"skills": {}})
    dev = scan_device()
    sys.path.insert(0, UPD)
    import update_skill as u
    for n, e in sorted(m["skills"].items()):
        r = repo_skill(n, m)
        if r is None and "/" in e.get("source", "") and e.get("path") and not e["source"].startswith("builtin"):
            print("  %s: downloading from %s" % (n, e["source"]))
            if not DRY:
                files = u.tree_files(u.repo_dir(e["source"]), "HEAD", e["path"])
                r = {"apps": e["apps"], "links": e.get("links", {}), "files": files, "vfiles": {}}
        if r is None:
            print("  %s: skipped (%s)" % (n, e.get("note", "not stored")))
            continue
        if n in dev and bundle_hash(dev[n]) == bundle_hash(r):
            continue
        if n in dev and PREFER != "repo":
            print("  %s: already here and different, kept this PC's copy (use --prefer repo to replace it)" % n)
            continue
        print("  %s -> %s" % (n, ", ".join(e["apps"])))
        if not DRY:
            write_device(n, r, dev)
    print("%d skill sources registered for the update checker" % register(m))
    missing = {ph: what for ph, what in m.get("placeholders", {}).items() if ph not in PRIVATE}
    if missing:
        print("\nSome skills mention private folders. Put this PC's paths in .private.json next to sync.py, then rerun install --prefer repo:")
        for ph, what in missing.items():
            print('  "%s": "<%s>"' % (ph, what))
    print("\nPlugins (install these by hand, with the app closed):")
    for app, lst in m.get("plugins", {}).items():
        for p in lst:
            print("  [%s] %s: %s" % (app, p["plugin"], " ; ".join(p["install"])))
    if not DRY:
        cmd_sync()


def cmd_update():
    out = subprocess.run([sys.executable, os.path.join(UPD, "check_updates.py"), "--json"], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    names = [r["name"] for r in json.loads(out[out.index("["):]) if r["status"] == "update" and r["kind"] == "skill"]
    if not names:
        print("every downloaded skill is up to date")
        return cmd_sync()
    print("updates for: " + ", ".join(names))
    if DRY:
        return
    sys.path.insert(0, UPD)
    import update_skill as u
    u.do_merge(names)
    clean, clash = [], []
    for n in names:
        meta = load(os.path.join(u.WORK, n, ".merge.json"), None)
        if meta is None:
            print("  %s: merge failed, skipped" % n)
        else:
            (clash if meta["clashes"] else clean).append(n)
    if clean:
        u.do_apply(clean)
    if clash:
        print("\nNeed a decision (left in ~/.skill-registry/_work, resolve with the check-skill-updates skill): "
              + ", ".join(clash))
    cmd_sync()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    PRIVATE.update(load(os.path.join(ROOT, ".private.json"), {}))
    cmd = ARGS[0] if ARGS else ""
    {"status": cmd_status, "sync": cmd_sync, "install": cmd_install, "update": cmd_update}.get(cmd, lambda: print(__doc__))()
