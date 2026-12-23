#!/usr/bin/env python3 -I
"""Keep the repo free of paths that differ only in letter case (Ryan, 2026-12-23, Keenan's package item 4).

The cloud run (Linux) saves app db docs one file per doc id, so the picks docs PINNACLE_HOMES_USA and Pinnacle_Homes_USA
became two files. On a Mac they are one file: the tree stays dirty and the sync hook's rebase fails. The pre-commit hook
runs --fix-staged: for every group of indexed paths equal but for case, the path already in HEAD (else the first in
sort order) keeps its name and each other one becomes <stem>__<8 hex of its exact name><ext>, in the index and on disk.
Never blocks a commit.

  python3 -I scripts/case_safe.py --fix-staged
  python3 -I scripts/case_safe.py --test
"""
import hashlib, os, subprocess, sys


def git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True).stdout


def safe_name(path):
    stem, ext = os.path.splitext(path)
    return f"{stem}__{hashlib.sha1(os.path.basename(path).encode()).hexdigest()[:8]}{ext}"


def plan(paths, in_head):
    """[(old, new, keep)] renames that leave no two paths equal but for case."""
    groups = {}
    for p in sorted(paths):
        groups.setdefault(p.lower(), []).append(p)
    out = []
    for g in groups.values():
        if len(g) > 1:
            keep = next((p for p in g if p in in_head), g[0])
            out += [(p, safe_name(p), keep) for p in g if p != keep]
    return out


def blob(root, path):
    return git("ls-files", "-s", "--", path, cwd=root).split()[:2]


def write_blob(root, sha, path):
    with open(os.path.join(root, path), "wb") as f:
        f.write(subprocess.run(["git", "cat-file", "blob", sha], cwd=root, capture_output=True).stdout)


def fix_staged(root):
    paths = git("ls-files", "-z", cwd=root).split("\0")
    head = set(git("ls-tree", "-r", "-z", "--name-only", "HEAD", cwd=root).split("\0"))
    moves = plan([p for p in paths if p], head)
    for old, new, keep in moves:
        mode, sha = blob(root, old)
        git("update-index", "--add", "--cacheinfo", f"{mode},{sha},{new}", cwd=root)
        git("rm", "-q", "--cached", "--", old, cwd=root)
        write_blob(root, sha, new)
        names = os.listdir(os.path.join(root, os.path.dirname(old)))
        if os.path.basename(old) in names and os.path.basename(keep) in names:   # case-sensitive disk: drop the old file
            os.remove(os.path.join(root, old))
        write_blob(root, blob(root, keep)[1], keep)   # case-insensitive disk: the one file holds the kept path's content
        print(f"case_safe: {old} -> {new} (another path differs only in case)")
    return moves


def self_test():
    p = ["a/PINNACLE_HOMES_USA.json", "a/Pinnacle_Homes_USA.json", "a/Other.json"]
    m = plan(p, {"a/Pinnacle_Homes_USA.json"})
    assert m == [("a/PINNACLE_HOMES_USA.json", safe_name("a/PINNACLE_HOMES_USA.json"), "a/Pinnacle_Homes_USA.json")], m
    assert m[0][1].startswith("a/PINNACLE_HOMES_USA__") and m[0][1].endswith(".json")
    assert plan(p, set())[0][0] == "a/Pinnacle_Homes_USA.json", "no HEAD copy: the first in sort order keeps its name"
    assert plan(["x/A.json", "x/b.json"], set()) == []
    assert safe_name("a/X.json") != safe_name("a/x.json")
    print("case_safe self-test: ok")


if __name__ == "__main__":
    if "--test" in sys.argv:
        self_test()
    elif "--fix-staged" in sys.argv:
        try:
            fix_staged(git("rev-parse", "--show-toplevel").strip() or ".")
        except Exception as e:   # never blocks a commit
            print(f"case_safe: skipped ({e})")
    else:
        print(__doc__)
