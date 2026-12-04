#!/bin/sh
# usage: prep_review.sh FAMILY [extra created files...]
cd "$(dirname "$0")/../.."
F=$1; shift
B=_tools/focus_rework/audits/${CWIC_BATCH:-2026-12-04-batch2}
python _tools/focus_rework/review_family.py "$F" "$@" > "$B/diffs/$F.review.txt" 2>&1
FILES=$(python -c "import json,sys;print('\n'.join('Cold War Iron Curtain/'+f for f in json.load(open('$B/ownership.json'))['$F']['files']))" | tr -d '\r')
EXTRA=$(for e in "$@"; do echo "Cold War Iron Curtain/$e"; done)
printf '%s\n%s\n' "$FILES" "$EXTRA" | grep . | tr '\n' '\0' | xargs -0 git add -N -- 2>/dev/null
printf '%s\n%s\n' "$FILES" "$EXTRA" | grep . | tr '\n' '\0' | xargs -0 git diff -- > "$B/diffs/$F.diff" 2>/dev/null
cat "$B/diffs/$F.review.txt"; git diff --stat -- $(printf '%s\n%s\n' "$FILES" "$EXTRA" | grep . | sed 's/ /?/g') 2>/dev/null | tail -1; wc -l < "$B/diffs/$F.diff"
