#!/usr/bin/env bash
# Run from the root of your progit2 fork clone (https://github.com/s-and-ai-ru-4/progit2).
set -euo pipefail
ASC=book/A-git-in-other-environments/sections/powershell.asc
PKG="$(cd "$(dirname "$0")" && pwd)"
[ -f "$ASC" ] || { echo "run from the progit2 repo root"; exit 1; }
git fetch origin
git checkout student/2601010450
git checkout -b R31-T019
python3 - "$ASC" "$PKG/snippet/powershell-prereq.asc" <<'PY'
import re, sys
p, s = sys.argv[1:]
text, snip = open(p).read(), open(s).read()
m = re.search(r'^==== .*posh-git.*$', text, re.M | re.I)
if m:
    text = text[:m.start()] + snip + text[m.start():]
else:
    print("WARNING: no posh-git subsection found; appended at end, move it by hand")
    text = text.rstrip("\n") + "\n\n" + snip
open(p, "w").write(text)
PY
mkdir -p work/R31-T019
cp "$PKG"/work/R31-T019/check.py work/R31-T019/
python3 work/R31-T019/check.py "$ASC"
git add "$ASC" work/R31-T019
git commit -m "Add precondition checklist and setup example to PowerShell guide (R31-T019)"
git push -u origin R31-T019
echo "Now open a PR: base = s-and-ai-ru-4/progit2 (NOT progit/progit2), compare = R31-T019. Paste PR_BODY.md."
echo "Later upstream branch: git rm -r work/R31-T019"
