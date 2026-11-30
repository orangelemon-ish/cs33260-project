#!/usr/bin/env bash
# Checks that the repo is in the intended final state. Run from the repo root:  bash scripts/check_repo.sh
# Prints PASS / FAIL / WARN per check; nothing is changed.
pass=0; fail=0; warn=0
ok()   { echo "PASS  $1"; pass=$((pass+1)); }
bad()  { echo "FAIL  $1"; fail=$((fail+1)); }
note() { echo "WARN  $1"; warn=$((warn+1)); }

git rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "FAIL  not inside a git repo (cd to the repo root first)"; exit 1; }
cd "$(git rev-parse --show-toplevel)"

# 1. git state
[ -z "$(git status --porcelain)" ] && ok "working tree is clean (everything committed)" || bad "uncommitted changes: run 'git status'"
if git rev-parse --abbrev-ref '@{u}' >/dev/null 2>&1; then
  git fetch -q 2>/dev/null
  [ "$(git rev-parse HEAD)" = "$(git rev-parse '@{u}')" ] && ok "local branch matches the remote (pushed)" || bad "local and remote differ: run 'git push' or 'git pull'"
else
  note "no upstream branch set, so I cannot check that it is pushed"
fi

# 2. layout
[ -z "$(ls *.py 2>/dev/null)" ] && ok "no loose .py files at the repo root" || bad "loose .py files at the root: move them into scripts/"
for f in README.md requirements.txt .gitignore scripts paper/main.tex paper/references.bib paper/Paper.pdf docs/decisions.md video results/README.md; do
  [ -e "$f" ] && ok "found $f" || bad "missing $f"
done
n=$(ls scripts/[0-9]*.py 2>/dev/null | wc -l); [ "$n" -eq 20 ] && ok "20 numbered scripts in scripts/" || bad "expected 20 numbered scripts, found $n"
n=$(ls paper/figures/* 2>/dev/null | wc -l); [ "$n" -eq 8 ] && ok "8 figure files in paper/figures/ (4 PDF + 4 PNG)" || bad "expected 8 figure files, found $n"
for f in monthly_fates_main.csv monthly_fates_s2.csv sensitivity_monthly.csv rq2_author_monthly.csv rq1_curves.csv fates_by_request_level.csv; do
  [ -e "results/$f" ] && ok "results/$f present" || bad "results/$f missing (copy it from data/derived/)"
done
ls video/*.pptx >/dev/null 2>&1 && ok "slides present in video/" || bad "no .pptx in video/"
ls video/video_script*.md >/dev/null 2>&1 && ok "video script present in video/ (local copy)" || note "no video script in video/ (fine if it is git-ignored and not on this machine)"

# 3. nothing that must not be public
bad_files=$(git ls-files | grep -E '^(data|tools|venv)/|\.parquet$|\.tsv$|\.zip$|\.duckdb')
[ -z "$bad_files" ] && ok "no data, tools, venv, parquet, tsv, zip or duckdb files are tracked" || { bad "forbidden files are tracked:"; echo "$bad_files" | head; }
for pat in '^data/' '^tools/' '^venv/'; do grep -q "$pat" .gitignore 2>/dev/null || note ".gitignore has no line matching $pat"; done
mb=$(git ls-files -z | xargs -0 du -ck 2>/dev/null | tail -1 | awk '{printf "%d", $1/1024}')
[ "${mb:-0}" -lt 50 ] && ok "tracked files total about ${mb} MB" || bad "tracked files total ${mb} MB, which is large"

# 4. paper and slides
if command -v pdfinfo >/dev/null 2>&1 && [ -e paper/Paper.pdf ]; then
  p=$(pdfinfo paper/Paper.pdf | awk '/Pages/{print $2}'); [ "$p" = "6" ] && ok "Paper.pdf has 6 pages" || bad "Paper.pdf has $p pages (expected 6): download the latest from Overleaf"
  c=$(pdftotext paper/Paper.pdf - 2>/dev/null | tr '\n' ' ' | grep -c "strong request signal"); [ "$c" -ge 1 ] && ok "Paper.pdf contains the latest abstract sentence" || bad "Paper.pdf looks like an older version"
else
  note "pdfinfo not available (install poppler-utils) or Paper.pdf missing: check the page count by eye (6)"
fi
s=$(ls video/*.pptx 2>/dev/null | head -1)
if [ -n "$s" ]; then
  k=$(unzip -l "$s" | grep -c 'ppt/slides/slide[0-9]*\.xml'); [ "$k" -eq 11 ] && ok "slides have 11 slides" || bad "slides have $k slides (expected 11)"
fi

# 5. README mentions every script
for f in scripts/[0-9]*.py; do b=$(basename "$f"); grep -q "$b" README.md 2>/dev/null || note "README does not mention $b"; done

echo; echo "Summary: $pass passed, $fail failed, $warn warnings"
[ "$fail" -eq 0 ] && echo "The repo looks right." || echo "Fix the FAIL lines above."