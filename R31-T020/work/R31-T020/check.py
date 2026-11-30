#!/usr/bin/env python3
"""R31-T020: verify the worked exercise for 4-managing-organization.asc.
Operation: publish main and topic to an organisation-style bare remote."""
import os, subprocess, sys, tempfile, pathlib

ENV = {**os.environ, "GIT_AUTHOR_NAME": "Course Student", "GIT_AUTHOR_EMAIL": "student@example.invalid",
       "GIT_COMMITTER_NAME": "Course Student", "GIT_COMMITTER_EMAIL": "student@example.invalid",
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}

def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True,
                          capture_output=True, text=True).stdout.strip()

def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        work, bare = tmp / "work", tmp / "org.git"
        work.mkdir()
        git(work, "init", "-b", "main")
        (work / "notes.txt").write_text("alpha\n")
        git(work, "add", "notes.txt"); git(work, "commit", "-m", "A")
        a = git(work, "rev-parse", "HEAD")
        with open(work / "notes.txt", "a") as f: f.write("beta\n")
        git(work, "commit", "-am", "B")
        b = git(work, "rev-parse", "HEAD")
        (work / "todo.txt").write_text("one\n")
        git(work, "add", "todo.txt"); git(work, "commit", "-m", "C")
        c = git(work, "rev-parse", "HEAD")
        git(work, "branch", "topic", b)
        git(tmp, "init", "--bare", "-b", "main", str(bare))
        url = bare.as_uri()
        assert url.startswith("file://")

        # Prediction: before the push there are no remote-tracking refs.
        assert git(work, "branch", "-r") == ""
        status_before = git(work, "status", "--porcelain")
        index_before = git(work, "ls-files", "--stage")

        # The operation
        git(work, "remote", "add", "org", url)
        git(work, "push", "org", "main", "topic")

        # Fact 1: the remote now holds main at C and topic at B (named objects).
        assert git(bare, "rev-parse", "refs/heads/main") == c
        assert git(bare, "rev-parse", "refs/heads/topic") == b
        # Fact 2: local remote-tracking refs were created and match.
        assert git(work, "rev-parse", "refs/remotes/org/main") == c
        assert git(work, "rev-parse", "refs/remotes/org/topic") == b
        # Fact 3: local branches, HEAD, index and worktree are untouched.
        assert git(work, "rev-parse", "main") == c
        assert git(work, "rev-parse", "topic") == b
        assert git(work, "symbolic-ref", "--short", "HEAD") == "main"
        assert git(work, "ls-files", "--stage") == index_before
        assert git(work, "status", "--porcelain") == status_before == ""
        # Fact 4: history is A <- B <- C and the author is the course student.
        assert git(work, "rev-list", "--reverse", "main").split() == [a, b, c]
        assert git(work, "log", "-1", "--format=%an <%ae>") == "Course Student <student@example.invalid>"
        # Fact 5: remote object count matches (3 commits reachable).
        assert len(git(bare, "rev-list", "--all").split()) == 3

        print("A =", a); print("B =", b); print("C =", c)
        print("git version:", git(work, "--version"))
        print("python:", sys.version.split()[0])
        print("OK: all assertions passed")

if __name__ == "__main__":
    main()
