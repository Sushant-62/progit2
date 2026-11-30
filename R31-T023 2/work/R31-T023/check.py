#!/usr/bin/env python3
"""R31-T023: git grep with explicit local/remote refs (searching.asc).

Setup (temporary repos only, file:// remote):
  main: A (notes.txt "alpha") -> B (append "beta") -> C (todo.txt "one")
  topic created at B and checked out; bare remote "origin" gets main only.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = {**os.environ, "GIT_AUTHOR_NAME": "Course Student", "GIT_AUTHOR_EMAIL": "student@example.invalid",
       "GIT_COMMITTER_NAME": "Course Student", "GIT_COMMITTER_EMAIL": "student@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}

def git(cwd, *args, ok=(0,)):
    r = subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True)
    assert r.returncode in ok, f"git {args} -> {r.returncode}\n{r.stderr}"
    return r.stdout.strip()

def rev(cwd, ref):
    return git(cwd, "rev-parse", ref)

def main():
    evidence = {"inputs": {"commits": ["A notes.txt=alpha", "B append beta", "C todo.txt=one"],
                           "branches": {"main": "C", "topic": "B"}, "current_branch": "topic",
                           "remote": "bare repo via file:// URL, only main pushed"}}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        bare, work = tmp / "remote.git", tmp / "work"
        git(tmp, "init", "--bare", "-b", "main", str(bare))
        work.mkdir()
        git(work, "init", "-b", "main")
        git(work, "config", "core.autocrlf", "false")
        (work / "notes.txt").write_text("alpha\n"); git(work, "add", "."); git(work, "commit", "-m", "A")
        a = rev(work, "HEAD")
        (work / "notes.txt").write_text("alpha\nbeta\n"); git(work, "commit", "-am", "B")
        b = rev(work, "HEAD")
        (work / "todo.txt").write_text("one\n"); git(work, "add", "."); git(work, "commit", "-m", "C")
        c = rev(work, "HEAD")
        git(work, "branch", "topic", b)
        git(work, "remote", "add", "origin", bare.as_uri())
        git(work, "push", "origin", "main")
        git(work, "fetch", "origin")
        git(work, "switch", "topic")

        before = {r: rev(work, r) for r in ("refs/heads/main", "refs/heads/topic", "refs/remotes/origin/main")}
        head_before = git(work, "symbolic-ref", "HEAD")
        status_before = git(work, "status", "--porcelain")

        # --- operation under test: git grep only ---
        wt_one = git(work, "grep", "-n", "one", ok=(1,))              # worktree (topic @ B): no match
        local_main = git(work, "grep", "-n", "one", "main")           # local branch main
        remote_main = git(work, "grep", "-n", "one", "origin/main")   # remote-tracking ref
        topic_beta = git(work, "grep", "-n", "beta", "topic")
        wt_beta = git(work, "grep", "-n", "beta")
        topic_one = git(work, "grep", "-n", "one", "topic", ok=(1,))  # topic has no todo.txt

        evidence["expected_vs_actual"] = {
            "git grep -n one": {"expected": "", "actual": wt_one},
            "git grep -n one main": {"expected": "main:todo.txt:1:one", "actual": local_main},
            "git grep -n one origin/main": {"expected": "origin/main:todo.txt:1:one", "actual": remote_main},
            "git grep -n beta topic": {"expected": "topic:notes.txt:2:beta", "actual": topic_beta},
            "git grep -n beta": {"expected": "notes.txt:2:beta", "actual": wt_beta},
            "git grep -n one topic": {"expected": "", "actual": topic_one},
        }
        evidence["object_ids_captured"] = {"A": a, "B": b, "C": c}

        # state facts
        assert rev(work, "main") == c and rev(work, "topic") == b, "branch tips wrong"
        assert git(work, "symbolic-ref", "--short", "HEAD") == "topic", "current branch must be topic"
        assert wt_one == "", "worktree (topic) must not match 'one'"
        assert local_main == "main:todo.txt:1:one"
        assert remote_main == "origin/main:todo.txt:1:one"
        assert topic_beta == "topic:notes.txt:2:beta" and wt_beta == "notes.txt:2:beta"
        assert topic_one == ""
        # intended ref (the one searched) is untouched, and unrelated refs stayed fixed
        after = {r: rev(work, r) for r in before}
        assert after == before, "git grep must not move any ref"
        assert git(work, "symbolic-ref", "HEAD") == head_before, "HEAD moved"
        assert git(work, "status", "--porcelain") == status_before == "", "worktree changed"
        assert git(work, "ls-remote", "--heads", "origin").count("refs/heads/") == 1, "remote must have only main"
        assert "topic" not in git(work, "ls-remote", "--heads", "origin"), "topic must not exist on remote"
        evidence["tool_versions"] = {"git": git(tmp, "--version"), "python": sys.version.split()[0]}
        evidence["result"] = "PASS"
    (HERE / "evidence.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print("OK: all assertions passed")

if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print("FAIL:", e, file=sys.stderr); sys.exit(1)
