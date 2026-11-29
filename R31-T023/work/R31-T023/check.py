#!/usr/bin/env python3
"""R31-T023: how `git grep` behaves when the current branch is topic and the
default branch is main. Builds a temporary repo (+ local bare remote), runs the
searches, asserts the Git state, and saves evidence next to this script."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTHOR = {"name": "Course Student", "email": "student@example.invalid"}
ENV = {
    **os.environ,
    "GIT_AUTHOR_NAME": AUTHOR["name"], "GIT_AUTHOR_EMAIL": AUTHOR["email"],
    "GIT_COMMITTER_NAME": AUTHOR["name"], "GIT_COMMITTER_EMAIL": AUTHOR["email"],
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull,
}


def git(cwd, *args, ok=(0,)):
    """Run git, return stdout; fail loudly unless the return code is in ok."""
    r = subprocess.run(["git", *args], cwd=cwd, env=ENV, text=True,
                       capture_output=True)
    if r.returncode not in ok:
        raise AssertionError(f"git {' '.join(args)} -> {r.returncode}\n{r.stderr}")
    return r.stdout.strip()


def commit(repo, msg):
    git(repo, "add", "-A")
    git(repo, "commit", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


def main():
    log = []
    with tempfile.TemporaryDirectory() as tmp:
        repo, remote = Path(tmp, "repo"), Path(tmp, "remote.git")
        repo.mkdir()
        git(tmp, "init", "--bare", "-b", "main", str(remote))
        git(repo, "init", "-b", "main")
        (repo / "notes.txt").write_text("alpha\n")
        a = commit(repo, "A: create notes.txt")
        (repo / "notes.txt").write_text("alpha\nbeta\n")
        b = commit(repo, "B: append beta")
        (repo / "todo.txt").write_text("one\n")
        c = commit(repo, "C: add todo.txt")
        git(repo, "branch", "topic", b)
        git(repo, "remote", "add", "origin", remote.as_uri())
        git(repo, "push", "origin", "main")
        git(repo, "fetch", "origin")
        git(repo, "checkout", "topic")

        refs = ["refs/heads/main", "refs/heads/topic", "refs/remotes/origin/main"]
        before = {r: git(repo, "rev-parse", r) for r in refs}
        head_before = git(repo, "symbolic-ref", "HEAD")

        # Inputs / actions: three searches, differing only in the ref named.
        wt = git(repo, "grep", "-n", "one", ok=(1,))          # working tree = topic
        loc = git(repo, "grep", "-n", "one", "main")          # local branch
        rem = git(repo, "grep", "-n", "one", "origin/main")   # remote-tracking ref
        beta = git(repo, "grep", "-n", "beta")                # topic has B's content

        expected = {
            "worktree 'one' (topic)": "",
            "main 'one'": "main:todo.txt:1:one",
            "origin/main 'one'": "origin/main:todo.txt:1:one",
            "worktree 'beta' (topic)": "notes.txt:2:beta",
        }
        actual = {
            "worktree 'one' (topic)": wt,
            "main 'one'": loc,
            "origin/main 'one'": rem,
            "worktree 'beta' (topic)": beta,
        }
        for k in expected:
            log.append(f"{k}\n  expected: {expected[k]!r}\n  actual:   {actual[k]!r}")
            assert actual[k] == expected[k], f"{k}: {actual[k]!r} != {expected[k]!r}"

        # State facts
        assert before["refs/heads/topic"] == b, "topic must sit at B"
        assert before["refs/heads/main"] == c == before["refs/remotes/origin/main"]
        assert head_before == "refs/heads/topic"
        assert not (repo / "todo.txt").exists(), "todo.txt belongs to C, not topic"
        assert git(repo, "merge-base", "main", "topic") == b
        assert git(repo, "rev-list", "--count", "main") == "3"

        # git grep is read-only: nothing moved, tree still clean.
        after = {r: git(repo, "rev-parse", r) for r in refs}
        assert after == before, "a ref changed"
        assert git(repo, "symbolic-ref", "HEAD") == head_before
        assert git(repo, "status", "--porcelain") == "", "working tree dirty"
        log.append(f"commits  A={a}\n         B={b}\n         C={c}")
        log.append("refs unchanged: " + ", ".join(refs))

    versions = [git(".", "--version"), sys.version.split()[0]]
    (HERE / "evidence.txt").write_text(
        "R31-T023 evidence\nTools: git " + versions[0] + " | python " + versions[1]
        + "\nInputs: repo with commits A,B,C; topic at B; HEAD=topic; "
        "origin = local bare repo via file://\n\n" + "\n\n".join(log) + "\n\nRESULT: PASS\n")
    print("PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print("FAIL:", e, file=sys.stderr)
        sys.exit(1)
