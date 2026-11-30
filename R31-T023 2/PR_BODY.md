## R31-T023 – searching: git grep with explicit local/remote refs
Adds a subsection to `searching.asc` showing `git grep` against `main` and `origin/main` while `topic` is checked out, and explains which ref is searched.

Check: `python3 work/R31-T023/check.py` (temp repo, commits A/B/C, `topic` at B, file:// bare remote). Asserts: results per ref, HEAD still `topic`, `main`/`topic`/`origin/main` unchanged, clean worktree, `topic` not on remote.
Evidence: `work/R31-T023/evidence.json`.
Instructor review requested. Fork-only; work/ stays out of upstream.
