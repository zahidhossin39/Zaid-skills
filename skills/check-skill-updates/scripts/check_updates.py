#!/usr/bin/env python3
"""Check whether installed AI skills and Claude Code plugins are the latest version.
Standard library + git only. Nothing is changed; this only reports.

  python check_updates.py            plain-English report
  python check_updates.py --json     same data as JSON
  python check_updates.py --learn <skill> <owner/repo> <path/to/SKILL.md>
                                     remember where a hand-copied skill came from (checked from then on)
  python check_updates.py --fetch <skill> <folder>
                                     download GitHub's newest version of one skill into <folder>
                                     (for merging; does not touch the installed skill)

How it decides:
- Skills installed with `npx skills` are recorded in a lock file with the GitHub repo,
  the folder path and a fingerprint (git tree hash) of the folder as installed. The script
  asks GitHub for the current fingerprint of that folder (one request per repo). Different
  fingerprint = an update is available.
- Claude Code plugins record the git commit they were installed from. `git ls-remote`
  gives the repo's newest commit. Different commit = an update is available.
- "Changed on this computer": when an untouched copy was saved (~/.skill-registry/_base or
  ~/.skill-cleanup/_base) and the installed skill no longer matches it. Updating such a
  skill must merge, not overwrite, or the local changes are lost.

If GitHub's hourly limit is hit, it falls back to a small git clone automatically (needs git).
"""
import hashlib, json, os, subprocess, sys, urllib.request

HOME = os.path.expanduser("~")
LOCKS = [os.path.join(HOME, ".agents", ".skill-lock.json"), os.path.join(HOME, "skills-lock.json")]
SKILL_DIRS = [".agents/skills", ".claude/skills", ".gemini/config/skills", ".gemini/skills",
              ".gemini/antigravity/skills", ".codex/skills", ".cursor/skills"]  # .gemini/config/skills = Antigravity
BASES = [os.path.join(HOME, ".skill-registry", "_base"), os.path.join(HOME, ".skill-cleanup", "_base")]
PLUGINS = os.path.join(HOME, ".claude", "plugins")
DATA = next((d for d in (os.path.join(HOME, ".skill-registry"), os.path.join(HOME, ".skill-cleanup")) if os.path.isdir(d)),
            os.path.join(HOME, ".skill-cleanup"))
SOURCES = os.path.join(DATA, "sources.json")  # learned: {skill: {"source": "owner/repo", "skillPath": ".../SKILL.md"}}
EXTRA_REPOS = ["mattpocock/skills", "addyosmani/agent-skills", "heygen-com/hyperframes", "kepano/obsidian-skills",
               "greensock/gsap-skills", "anthropics/skills", "vercel-labs/agent-skills", "DietrichGebert/ponytail"]


def gh(url):
    req = urllib.request.Request(url, headers={"User-Agent": "check-skill-updates", "Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)



def local_path(name):
    for d in SKILL_DIRS:
        p = os.path.join(HOME, d, name)
        if os.path.isfile(os.path.join(p, "SKILL.md")):
            return os.path.realpath(p)
    return None


_TREES = {}


def repo_tree(repo):
    if repo not in _TREES:
        _TREES[repo] = _repo_tree(repo)
    return _TREES[repo]


def _repo_tree(repo):
    """[{path, type, sha}] for the repo's newest commit. GitHub's API first (fast); if it refuses
    (60 anonymous requests per hour), a metadata-only git clone, which has no such limit."""
    try:
        return gh("https://api.github.com/repos/%s/git/trees/HEAD?recursive=1" % repo).get("tree", [])
    except Exception:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout",
                            "https://github.com/%s.git" % repo, tmp], check=True, capture_output=True, timeout=120)
            out = subprocess.run(["git", "-C", tmp, "ls-tree", "-r", "-t", "HEAD"], check=True,
                                 capture_output=True, text=True, encoding="utf-8").stdout
        return [{"type": l.split()[1], "sha": l.split()[2], "path": l.split("	", 1)[1]} for l in out.splitlines()]


def base_path(name):
    return next((os.path.join(b, name) for b in BASES if os.path.isdir(os.path.join(b, name))), None)


def git_blobs(path):
    """{relative/path: git blob sha} for a local folder, the same fingerprint GitHub lists per file.
    Checked out on Windows a file may have CRLF where the repo has LF, so keep both forms."""
    out = {}
    for root, dirs, files in os.walk(path):
        for f in files:
            if f in (".origin", ".copies.json"):
                continue
            p = os.path.join(root, f)
            data = open(p, "rb").read()
            rel = os.path.relpath(p, path).replace("\\", "/")
            out[rel] = {hashlib.sha1(b"blob %d\0" % len(d) + d).hexdigest()
                        for d in (data, data.replace(b"\r\n", b"\n"))}
    return out


def same_as(local, remote):
    """local: git_blobs() result. remote: {rel: sha}. True when every file matches."""
    return set(local) == set(remote) and all(remote[k] in local[k] for k in remote)


def same_folders(a, b):
    """a, b: git_blobs() results of two local folders."""
    return set(a) == set(b) and all(a[k] & b[k] for k in a)


def check_skills():
    lock = {}
    for p in LOCKS:
        try:
            lock.update(json.load(open(p, encoding="utf-8")).get("skills", {}))
        except (OSError, ValueError):
            pass
    try:
        learned = json.load(open(SOURCES, encoding="utf-8"))
    except (OSError, ValueError):
        learned = {}
    for name, e in learned.items():
        lock.setdefault(name, dict(e, sourceType="github", guessed=True))
    by_repo, rows = {}, []
    on_disk = {n for d in SKILL_DIRS if os.path.isdir(os.path.join(HOME, d))
               for n in os.listdir(os.path.join(HOME, d)) if os.path.isfile(os.path.join(HOME, d, n, "SKILL.md"))}
    untracked = on_disk - set(lock)
    if untracked:  # look each one up by folder name in the repos we already know about
        repos = sorted({e.get("source") for e in lock.values() if e.get("source")} | set(EXTRA_REPOS))
        for repo in repos:
            try:
                tree = repo_tree(repo)
            except Exception:
                continue
            found = {}
            for t in tree:
                parts = t["path"].split("/")
                if t["type"] == "blob" and parts[-1] == "SKILL.md" and len(parts) > 1 and parts[-2] in untracked:
                    found.setdefault(parts[-2], []).append(t["path"])
            for name, paths in found.items():
                # repos often keep extra copies for other apps (.claude/, .openclaw/, tests/): prefer the main one
                path = min(paths, key=lambda p: (p.startswith(".") or "/." in p, "test" in p, len(p)))
                lock[name] = {"source": repo, "skillPath": path, "sourceType": "github", "guessed": True}
                learned[name] = {"source": repo, "skillPath": path}
                untracked.discard(name)
        if learned:
            os.makedirs(DATA, exist_ok=True)
            json.dump(learned, open(SOURCES, "w", encoding="utf-8"), indent=1, sort_keys=True)
    for name in sorted(untracked):
        rows.append({"name": name, "kind": "skill", "status": "untracked"})
    for name, e in lock.items():
        path = local_path(name)
        if not path:
            continue
        if e.get("pypi") or e.get("manifest"):  # skills that ship their own updater: compare version numbers
            rows.append(check_versioned(name, e, path))
            continue
        if e.get("sourceType") != "github" or not e.get("source") or not e.get("skillPath"):
            rows.append({"name": name, "kind": "skill", "status": "unknown", "why": "not installed from GitHub"})
            continue
        by_repo.setdefault(e["source"], []).append((name, e, path))
    for repo, items in sorted(by_repo.items()):
        try:
            tree, err = repo_tree(repo), None
        except Exception as ex:  # offline, private repo, rate limit, renamed repo
            tree, err = [], str(ex)
        dirs = {t["path"]: t["sha"] for t in tree if t["type"] == "tree"}
        for name, e, path in items:
            folder = os.path.dirname(e["skillPath"]).replace("\\", "/")
            row = {"name": name, "kind": "skill", "repo": repo, "guessed": bool(e.get("guessed"))}
            if err:
                row.update(status="unknown", why="could not reach GitHub (%s)" % err)
                rows.append(row)
                continue
            if folder not in dirs:
                row.update(status="gone", why="this skill no longer exists in %s (removed or renamed upstream)" % repo)
                rows.append(row)
                continue
            remote = {t["path"][len(folder) + 1:]: t["sha"] for t in tree
                      if t["type"] == "blob" and t["path"].startswith(folder + "/")}
            local, base = git_blobs(path), base_path(name)
            if same_as(local, remote):
                row.update(status="latest", edited=False)
            elif len(e.get("skillFolderHash") or "") == 40:  # a git tree sha: we know what was installed
                # (some installers store a 64-char sha256 here instead, which GitHub can't compare)
                upstream_moved = dirs[folder] != e["skillFolderHash"]
                row["edited"] = (not same_folders(local, git_blobs(base))) if base else (not upstream_moved or None)
                if upstream_moved:
                    row.update(status="update", why="GitHub has a newer version")
                else:
                    row.update(status="latest", edited=True)
            elif base:  # no install fingerprint: compare against the untouched copy instead
                b = git_blobs(base)
                row["edited"] = not same_folders(local, b)
                if same_as(b, remote):
                    row.update(status="latest")
                else:
                    row.update(status="update", why="GitHub has a newer version")
            else:
                row.update(status="update", edited=None,
                           why="differs from GitHub (either a newer version, or changed on this computer)")
            rows.append(row)
    return rows


def check_versioned(name, e, path):
    """sources.json entry {"pypi": pkg, "versionFile": f, "update": cmd} or {"manifest": "skill-release.json", "update": cmd}.
    These skills are rebuilt per app by their own installer, so files never match GitHub; the version number is the truth."""
    row = {"name": name, "kind": "skill", "edited": False}
    try:
        if e.get("pypi"):
            have = open(os.path.join(path, e["versionFile"]), encoding="utf-8").read().strip()
            with urllib.request.urlopen("https://pypi.org/pypi/%s/json" % e["pypi"], timeout=20) as r:
                want = json.load(r)["info"]["version"]
        else:
            rel = json.load(open(os.path.join(path, e["manifest"]), encoding="utf-8"))
            have = rel["version"]
            req = urllib.request.Request(rel["updateManifestUrl"].replace("/development.json", "/stable.json"),
                                         headers={"User-Agent": "check-skill-updates"})  # some hosts 403 Python's default agent
            with urllib.request.urlopen(req, timeout=20) as r:
                want = json.load(r)["version"]
    except Exception as ex:
        return dict(row, status="unknown", why="could not read its version (%s)" % ex)
    if have == want:
        return dict(row, status="latest")
    return dict(row, status="update", why="v%s installed, v%s out; update with its own installer: %s" % (have, want, e.get("update", "")))


def check_plugins():
    rows = []
    try:
        inst = json.load(open(os.path.join(PLUGINS, "installed_plugins.json"), encoding="utf-8"))
        markets = json.load(open(os.path.join(PLUGINS, "known_marketplaces.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return rows
    for plugin, entries in inst.get("plugins", {}).items():
        market = plugin.split("@")[-1]
        src = markets.get(market, {}).get("source", {})
        url = src.get("url") or ("https://github.com/%s.git" % src["repo"] if src.get("repo") else None)
        for e in entries:
            row = {"name": plugin, "kind": "plugin", "version": e.get("version")}
            if not url or not e.get("gitCommitSha"):
                row.update(status="unknown", why="no git source recorded")
            else:
                try:
                    out = subprocess.run(["git", "ls-remote", url, "HEAD"], capture_output=True, text=True, timeout=30).stdout
                    head = out.split()[0] if out.strip() else ""
                    row.update(status="latest" if head == e["gitCommitSha"] else "update",
                               why="" if head == e["gitCommitSha"] else "the plugin's repo has newer commits")
                except Exception as ex:
                    row.update(status="unknown", why="could not reach the repo (%s)" % ex)
            rows.append(row)
    return rows


def report(rows):
    groups = {"update": "Updates available", "gone": "No longer on GitHub", "unknown": "Could not check",
              "latest": "Up to date", "untracked": "No source recorded (copied in by hand, so they can't be checked)"}
    for st, title in groups.items():
        sel = [r for r in rows if r["status"] == st]
        if not sel:
            continue
        print("\n%s (%d)" % (title, len(sel)))
        for r in sel:
            if st in ("latest", "untracked"):
                continue
            note = ""
            if r.get("edited"):
                note = "  [changed on this computer: update by merging, not overwriting]"
            label = "%s (plugin v%s)" % (r["name"], r["version"]) if r["kind"] == "plugin" else r["name"]
            print("- %s: %s%s" % (label, r.get("why", ""), note))
        if st in ("latest", "untracked"):
            print("  " + ", ".join(r["name"] for r in sel))


def fetch(name, dest):
    lock = {}
    for p in LOCKS:
        try:
            lock.update(json.load(open(p, encoding="utf-8")).get("skills", {}))
        except (OSError, ValueError):
            pass
    try:
        for k, v in json.load(open(SOURCES, encoding="utf-8")).items():
            lock.setdefault(k, v)
    except (OSError, ValueError):
        pass
    e = lock.get(name) or sys.exit("%s has no recorded GitHub source" % name)
    folder = os.path.dirname(e["skillPath"]).replace("\\", "/")
    tree = repo_tree(e["source"])
    files = [t["path"] for t in tree if t["type"] == "blob" and t["path"].startswith(folder + "/")]
    for f in files:
        out = os.path.join(dest, f[len(folder) + 1:])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with urllib.request.urlopen("https://raw.githubusercontent.com/%s/HEAD/%s" % (e["source"], f), timeout=30) as r:
            open(out, "wb").write(r.read())
    print("downloaded %d files of %s into %s" % (len(files), name, dest))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--learn" in sys.argv:
        i = sys.argv.index("--learn")
        try:
            learned = json.load(open(SOURCES, encoding="utf-8"))
        except (OSError, ValueError):
            learned = {}
        learned[sys.argv[i + 1]] = {"source": sys.argv[i + 2], "skillPath": sys.argv[i + 3]}
        os.makedirs(DATA, exist_ok=True)
        json.dump(learned, open(SOURCES, "w", encoding="utf-8"), indent=1, sort_keys=True)
        print("remembered: %s comes from %s (%s)" % (sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3]))
        sys.exit(0)
    if "--fetch" in sys.argv:
        i = sys.argv.index("--fetch")
        fetch(sys.argv[i + 1], sys.argv[i + 2])
        sys.exit(0)
    rows = check_skills() + check_plugins()
    if "--json" in sys.argv:
        print(json.dumps(rows, indent=1))
    else:
        report(rows)
