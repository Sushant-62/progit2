#!/usr/bin/env python3
"""R31-T019 check: builds the prerequisite state used by the powershell.asc
checklist in a temporary repo and asserts it. Exits non-zero on any failure.

Optional: pass the path to powershell.asc as argv[1] (or set POWERSHELL_ASC)
to also verify the guide contains the checklist and setup example.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTHOR = ("Course Student", "student@example.invalid")


def run(args, cwd, env, check=True):
    r = subprocess.run(args, cwd=cwd, env=env, check=False,
                       capture_output=True, text=True)
    if check and r.returncode != 0:
        raise AssertionError(f"{args} failed ({r.returncode}): {r.stderr}")
    return r.stdout.strip()


def main():
    global_cfg_before = None
    real_global = Path.home() / ".gitconfig"
    if real_global.exists():
        global_cfg_before = real_global.read_bytes()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        repo = tmp / "repo"
        repo.mkdir()
        env = dict(os.environ,
                   HOME=str(tmp), XDG_CONFIG_HOME=str(tmp / "xdg"),
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
                   GIT_CONFIG_NOSYSTEM="1")

        def git(*a, check=True):
            return run(["git", *a], repo, env, check)

        git("init", "-b", "main")
        git("config", "--local", "user.name", AUTHOR[0])
        git("config", "--local", "user.email", AUTHOR[1])

        (repo / "notes.txt").write_text("alpha\n")
        git("add", "notes.txt"); git("commit", "-m", "A: create notes.txt")
        a = git("rev-parse", "HEAD")

        with open(repo / "notes.txt", "a") as f:
            f.write("beta\n")
        git("commit", "-am", "B: append beta")
        b = git("rev-parse", "HEAD")

        git("branch", "topic")  # topic at B

        (repo / "todo.txt").write_text("one\n")
        git("add", "todo.txt"); git("commit", "-m", "C: add todo.txt")
        c = git("rev-parse", "HEAD")

        # Optional bare remote over file://
        bare = tmp / "remote.git"
        run(["git", "init", "--bare", "-b", "main", str(bare)], tmp, env)
        git("remote", "add", "origin", bare.as_uri())
        git("push", "origin", "main", "topic")

        facts = {}
        facts["current_branch"] = git("symbolic-ref", "--short", "HEAD")
        facts["topic_is_B"] = git("rev-parse", "topic") == b
        facts["commit_count_main"] = int(git("rev-list", "--count", "main"))
        facts["commit_chain"] = git("rev-list", "--reverse", "main").split("\n") == [a, b, c]
        facts["status_clean"] = git("status", "--porcelain") == ""
        facts["staged"] = git("diff", "--cached", "--name-only")
        facts["author"] = git("log", "-1", "--format=%an <%ae>")
        facts["local_user_name"] = git("config", "--local", "user.name")
        facts["global_user_name_present"] = bool(git("config", "--global", "--get", "user.name", check=False))
        facts["notes_at_B"] = git("show", f"{b}:notes.txt")
        facts["todo_at_C"] = git("show", f"{c}:todo.txt")
        facts["todo_absent_at_topic"] = git("cat-file", "-e", "topic:todo.txt", check=False) == "" and \
            subprocess.run(["git", "cat-file", "-e", "topic:todo.txt"], cwd=repo, env=env,
                           capture_output=True).returncode != 0
        facts["remote_url_is_file"] = git("remote", "get-url", "origin").startswith("file://")
        facts["remote_has_topic_at_B"] = git("--git-dir", str(bare), "rev-parse", "topic") == b

        expected = {
            "current_branch": "main", "topic_is_B": True, "commit_count_main": 3,
            "commit_chain": True, "status_clean": True, "staged": "",
            "author": "Course Student <student@example.invalid>",
            "local_user_name": "Course Student", "global_user_name_present": False,
            "notes_at_B": "alpha\nbeta", "todo_at_C": "one",
            "todo_absent_at_topic": True, "remote_url_is_file": True,
            "remote_has_topic_at_B": True,
        }

        # Guide check (optional)
        asc = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("POWERSHELL_ASC")
        if asc:
            text = Path(asc).read_text()
            facts["guide_has_checklist"] = "Before you start" in text and "git config --local user.email" in text
            facts["guide_keeps_anchor_install"] = "Install-Module posh-git" in text
            expected["guide_has_checklist"] = True
            expected["guide_keeps_anchor_install"] = True

        # Save evidence
        versions = {"git": run(["git", "--version"], tmp, env),
                    "python": sys.version.split()[0]}
        (HERE / "tool_versions.txt").write_text("\n".join(f"{k}: {v}" for k, v in versions.items()) + "\n")
        (HERE / "inputs.json").write_text(json.dumps({
            "branch": "main", "author": list(AUTHOR),
            "commits": {"A": "create notes.txt 'alpha\\n'", "B": "append 'beta\\n'", "C": "add todo.txt 'one\\n'"},
            "topic_at": "B", "remote": "local bare repo via file://"}, indent=2) + "\n")
        (HERE / "expected.json").write_text(json.dumps(expected, indent=2, sort_keys=True) + "\n")
        (HERE / "actual.json").write_text(json.dumps(facts, indent=2, sort_keys=True) + "\n")

        for k, v in expected.items():
            assert facts[k] == v, f"{k}: expected {v!r}, got {facts[k]!r}"

    if global_cfg_before is not None:
        assert real_global.read_bytes() == global_cfg_before, "global git config changed"
    print("OK: all assertions passed")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
