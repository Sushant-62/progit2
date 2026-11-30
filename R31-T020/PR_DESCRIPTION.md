# R31-T020 (5 of 5): Worked exercise for "4 managing organization"

**Student:** Sushant Saurabh (2601010450) · **Branch:** R31-T020 → org fork `s-and-ai-ru-4/progit2`

## Change
Adds an original worked exercise to `book/06-github/sections/4-managing-organization.asc`:
predict, run, explain `git push org main topic` against a local bare repo (file:// URL).

## Result (checked against real Git state)
- Remote `refs/heads/main` = commit C, `refs/heads/topic` = commit B
- New remote-tracking refs `org/main` (C) and `org/topic` (B)
- Local branches, HEAD, index and worktree unchanged

## Checks
`python3 work/R31-T020/check.py` — temp repos, 5 groups of assertions, non-zero exit on failure.
Evidence in `work/R31-T020/` (inputs, expected, actual, versions). Remove `work/R31-T020/` before any upstream branch.

## Checklist
- [x] Check passes  - [ ] AsciiDoc renders (verify locally)  - [ ] Instructor review requested
