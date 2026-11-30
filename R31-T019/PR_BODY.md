## R31-T019 — powershell.asc: prerequisite clarification

**Base:** s-and-ai-ru-4/progit2 (organisation fork, not upstream) · **Branch:** R31-T019 (from student/2601010450)

### Change
`book/A-git-in-other-environments/sections/powershell.asc`: adds a "Before you start" precondition checklist (repo state, current branch, staged changes, identity config, PowerShell/PackageManagement for posh-git) and a minimal PowerShell setup example. Existing posh-git install lines (`Install-Module`, `-Scope AllUsers`, `Import-Module`) are untouched.

### Evidence
`python3 work/R31-T019/check.py book/A-git-in-other-environments/sections/powershell.asc`
- Temp repo: main, Course Student <student@example.invalid>, commits A (notes.txt "alpha"), B (append "beta"), C (todo.txt "one"); `topic` at B; file:// bare remote.
- Asserts: branch, 3-commit chain, topic == B, clean/staged state, local-only config (global config unchanged), remote has topic at B, guide contains checklist.
- Inputs, expected vs actual, tool versions: `work/R31-T019/`. Hashes captured dynamically.

### Notes
`work/R31-T019/` must be removed from any later upstream branch. Rendering check with the AsciiDoc toolchain: [ ] done.
