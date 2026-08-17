#!/usr/bin/env bash
# page_gate.sh — BLOCKING gate that enforces venue page limit.
# Usage: page_gate.sh <pdf_path> <venue>
#   pdf_path: path to compiled paper PDF
#   venue: e.g. ICLR, NeurIPS, ICML, AAAI, CVPR, arXiv (no limit), or path to override JSON
# Exit codes:
#   0  — main body within limit (or limit is null/unbounded)
#   1  — main body OVER limit; printed actionable error; caller MUST stop and invoke /paper-appendix-lift
#   2  — usage / file missing / cannot determine main body
#
# Output (stdout, machine-readable):
#   PAGE_GATE: status=ok|over|unbounded total=N main_body=M limit=L over_by=O venue=V
#
# Output (stderr): human-readable error when status=over

set -eu

# Default to the JSON shipped next to this script (resolves symlinks so a
# project-local .claude/skills/paper-shared/ symlink to a bundled dir works).
SCRIPT_PATH="$(readlink -f "$0" 2>/dev/null || python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$0")"
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
VENUE_LIMITS="${VENUE_LIMITS:-$SCRIPT_DIR/venue_limits.json}"

usage() {
  cat >&2 <<EOF
page_gate.sh — BLOCKING gate enforcing venue main-body page limit.

Usage:
  page_gate.sh <pdf_path> <venue>

Examples:
  page_gate.sh paper/main.pdf ICLR
  page_gate.sh /tmp/paper_v3.pdf NeurIPS
  VENUE_LIMITS=/path/to/custom.json page_gate.sh paper.pdf ICLR

Exit codes:
  0 = within limit  |  1 = over limit (BLOCKING)  |  2 = error

The "main body" is defined as: pages 1 .. (the page on which the bibliography
section first renders) - 1. Anchors searched: 'References', 'Bibliography',
'参考文献'. Override with --main-body-pages N if non-standard.
EOF
  exit 2
}

[ $# -lt 2 ] && usage

PDF="$1"
VENUE_RAW="$2"
EXPLICIT_MAIN_BODY="${3:-}"

[ -f "$PDF" ]            || { echo "page_gate: pdf not found: $PDF" >&2; exit 2; }
[ -f "$VENUE_LIMITS" ]   || { echo "page_gate: venue_limits.json missing at $VENUE_LIMITS" >&2; exit 2; }

# Resolve venue alias → canonical
VENUE=$(python3 -c "
import json, sys
data = json.load(open('$VENUE_LIMITS'))
v = '$VENUE_RAW'
v = data.get('aliases', {}).get(v.lower(), v)
if v not in data['venues']:
    print(f'page_gate: unknown venue \"{v}\". Known: {sorted(data[\"venues\"].keys())}', file=sys.stderr)
    sys.exit(2)
print(v)
")

LIMIT=$(python3 -c "
import json
data = json.load(open('$VENUE_LIMITS'))
lim = data['venues']['$VENUE']['main_body_pages']
print('null' if lim is None else lim)
")

# Read total page count
which pdfinfo >/dev/null 2>&1 || { echo "page_gate: pdfinfo not in PATH (brew install poppler)" >&2; exit 2; }
TOTAL=$(pdfinfo "$PDF" | awk '/^Pages:/ {print $2}')
[ -n "$TOTAL" ] || { echo "page_gate: pdfinfo could not read $PDF" >&2; exit 2; }

# Determine main-body page count
if [ -n "$EXPLICIT_MAIN_BODY" ]; then
  MAIN_BODY="$EXPLICIT_MAIN_BODY"
else
  MAIN_BODY=$(python3 - "$PDF" "$TOTAL" <<'PY'
import re, subprocess, sys
pdf, total = sys.argv[1], int(sys.argv[2])
pat = re.compile(r"^\s*(References|Bibliography|REFERENCES|参考文献)\s*$", re.M)
for p in range(1, total + 1):
    txt = subprocess.check_output(
        ["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"]
    ).decode("utf-8", errors="ignore")
    m = pat.search(txt)
    if not m:
        continue
    # Examine what's above the References heading on this page.
    head = txt[:m.start()]
    # Strip whitespace + page-number-like artifacts (typeset page number at top).
    head_clean = re.sub(r"^\s*\d+\s*$", "", head.strip(), flags=re.M).strip()
    if not head_clean:
        # Clean page break: References heading is the first content on this page.
        # Main body ends on the previous page.
        print(p - 1)
    else:
        # Body content spills onto this page above References — count it.
        print(p)
    break
else:
    print(total)
PY
)
fi

# Emit machine-readable summary
if [ "$LIMIT" = "null" ]; then
  echo "PAGE_GATE: status=unbounded total=$TOTAL main_body=$MAIN_BODY limit=none venue=$VENUE"
  exit 0
fi

OVER=$(( MAIN_BODY - LIMIT ))
if [ "$OVER" -le 0 ]; then
  echo "PAGE_GATE: status=ok total=$TOTAL main_body=$MAIN_BODY limit=$LIMIT over_by=0 venue=$VENUE"
  exit 0
fi

# BLOCKING: main body over limit
echo "PAGE_GATE: status=over total=$TOTAL main_body=$MAIN_BODY limit=$LIMIT over_by=$OVER venue=$VENUE"
cat >&2 <<EOF

🚫 BUILD BLOCKED — main body exceeds page limit
   Venue:     $VENUE
   Main body: $MAIN_BODY pages (References starts at page $((MAIN_BODY + 1)))
   Limit:     $LIMIT pages
   Over by:   $OVER page(s)
   PDF:       $PDF

Compile / loop cannot proceed until main body ≤ $LIMIT pages.

REMEDY (BLOCKING — do this before any further round/review):
  → invoke /paper-appendix-lift with arguments: pdf=$PDF venue=$VENUE over_by=$OVER

Or override if you are sure (advanced): re-run page_gate.sh with explicit
\$3 = main_body_pages override after manually trimming.
EOF

exit 1
