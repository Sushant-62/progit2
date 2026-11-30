#!/bin/sh
# Run inside your clone of https://github.com/s-and-ai-ru-4/progit2
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
git fetch origin
git checkout student/2601010450
git checkout -b R31-T020
cat "$SRC/book/06-github/sections/worked-exercise-snippet.asc" >> book/06-github/sections/4-managing-organization.asc
mkdir -p work/R31-T020 && cp "$SRC"/work/R31-T020/* work/R31-T020/
python3 work/R31-T020/check.py
git add book/06-github/sections/4-managing-organization.asc work/R31-T020
git commit -m "Add worked exercise on publishing branches to an organization remote (R31-T020)"
git push -u origin R31-T020
echo "Now open a PR: base = s-and-ai-ru-4/progit2 (student/2601010450 or main as instructed), compare = R31-T020"
