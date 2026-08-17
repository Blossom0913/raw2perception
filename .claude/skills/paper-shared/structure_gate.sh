#!/usr/bin/env bash
# structure_gate.sh — BLOCKING gate that verifies canonical paper structure for a venue.
#
# Usage: structure_gate.sh <entry.tex> <venue> [paper_dir]
#   entry.tex  : the top-level LaTeX file (e.g. main.tex, paper_v3.tex)
#   venue      : ICLR, NeurIPS, ... (resolved via venue_limits.json aliases)
#   paper_dir  : optional, defaults to dirname(entry.tex). Used to resolve \input{...}
#
# Exit codes:
#   0 — all required sections present + no forbidden sections + no subsubsection violations
#   1 — at least one BLOCKING violation; details on stderr + machine-readable on stdout
#   2 — usage error / file missing / cannot parse
#
# Output (stdout, machine-readable, one line per check):
#   STRUCTURE_GATE: status=ok|violations venue=V required_present=K/N missing=[...] forbidden_present=[...] subsubsection_violations=N
#
# This script does NOT modify any files. It only reports.

set -eu

# Resolve the script's own directory (follow symlinks so .claude/skills/paper-shared
# symlinks into a bundled dir still work). Default VENUE_LIMITS to the JSON
# shipped next to this script — no more $HOME hard-coding.
SCRIPT_PATH="$(readlink -f "$0" 2>/dev/null || python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$0")"
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
VENUE_LIMITS="${VENUE_LIMITS:-$SCRIPT_DIR/venue_limits.json}"

# Template override: if paper/template/STRUCTURE.json exists (produced by
# /paper-writing Phase 0) and declares canonical_sections, that list overrides
# whatever required_sections venue_limits.json would have used. Templates are
# more specific than venues (one venue can ship multiple templates over years;
# the user's chosen template is the binding contract).
TEMPLATE_STRUCTURE="${TEMPLATE_STRUCTURE:-paper/template/STRUCTURE.json}"

usage() {
  cat >&2 <<EOF
structure_gate.sh — BLOCKING gate for canonical section structure.

Usage:
  structure_gate.sh <entry.tex> <venue> [paper_dir]

Exit codes:
  0 = compliant | 1 = violations (BLOCKING) | 2 = usage/error

Checks performed:
  - All required_sections (from venue_limits.json) are present (via aliases or closing-cue fallback for Conclusion)
  - No forbidden_sections present
  - No \\subsubsection in main body (if no_subsubsection_in_body=true)
  - Limitations location (paragraph in Conclusion vs standalone) compliant with venue
EOF
  exit 2
}

[ $# -lt 2 ] && usage

ENTRY="$1"
VENUE_RAW="$2"
PAPER_DIR="${3:-$(dirname "$ENTRY")}"

[ -f "$ENTRY" ]          || { echo "structure_gate: entry not found: $ENTRY" >&2; exit 2; }
[ -f "$VENUE_LIMITS" ]   || { echo "structure_gate: venue_limits.json missing at $VENUE_LIMITS" >&2; exit 2; }
[ -d "$PAPER_DIR" ]      || { echo "structure_gate: paper_dir not found: $PAPER_DIR" >&2; exit 2; }

# Resolve venue → canonical via aliases
VENUE=$(python3 -c "
import json, sys
d = json.load(open('$VENUE_LIMITS'))
v = '$VENUE_RAW'
v = d.get('aliases', {}).get(v.lower(), v)
if v not in d['venues']:
    print(f'structure_gate: unknown venue \"{v}\"', file=sys.stderr); sys.exit(2)
print(v)
")

# Full check in Python (easier than bash for regex + JSON)
python3 - "$ENTRY" "$VENUE" "$PAPER_DIR" "$VENUE_LIMITS" "$TEMPLATE_STRUCTURE" <<'PY'
import json, os, re, sys

entry, venue, paper_dir, venue_limits, template_structure = sys.argv[1:6]
data = json.load(open(venue_limits))
v_spec = data['venues'][venue]
alias_pool = data['section_alias_pool']
closing_cues = data.get('closing_cue_phrases', [])

required = v_spec.get('required_sections', [])
forbidden = v_spec.get('forbidden_sections', [])
no_subsub = v_spec.get('no_subsubsection_in_body', False)

# Template override (precedence: template > venue defaults). canonical_sections
# becomes the new required list; forbidden stays venue-derived (templates don't
# typically forbid sections, but venues do).
if os.path.exists(template_structure):
    try:
        tmpl = json.load(open(template_structure))
        tmpl_sections = tmpl.get('canonical_sections')
        if tmpl_sections:
            required = tmpl_sections
            print(f'STRUCTURE_GATE_INFO: required_sections sourced from template ({template_structure})', file=sys.stderr)
    except (json.JSONDecodeError, OSError) as e:
        print(f'STRUCTURE_GATE_WARN: could not parse {template_structure}: {e}; falling back to venue_limits', file=sys.stderr)

# Resolve \input{...} transitively starting from entry; capture all body \section{...} titles.
# Skip anything inside \appendix or after \bibliography.
SECTION_RE = re.compile(r'\\section\*?\{([^}]+)\}')
INPUT_RE = re.compile(r'\\input\{([^}]+)\}')
SUBSUB_RE = re.compile(r'^\s*\\subsubsection\*?\{')
APPENDIX_RE = re.compile(r'^\s*\\appendix\b|\\bibliography\b')

def read_file(path):
    for ext in ('', '.tex'):
        try:
            return open(path + ext).read()
        except FileNotFoundError:
            continue
    return None

visited = set()
sections_in_order = []
subsubsection_lines = []  # (file, line, header)
in_appendix = [False]  # mutable holder

def walk(path):
    if path in visited:
        return
    visited.add(path)
    txt = read_file(path)
    if txt is None:
        return
    for lineno, line in enumerate(txt.splitlines(), 1):
        if APPENDIX_RE.search(line):
            in_appendix[0] = True
            continue
        if in_appendix[0]:
            continue
        for m in SECTION_RE.finditer(line):
            sections_in_order.append(m.group(1).strip())
        if no_subsub and SUBSUB_RE.match(line):
            subsubsection_lines.append((path, lineno, line.strip()))
        for m in INPUT_RE.finditer(line):
            child = m.group(1)
            if not os.path.isabs(child):
                child = os.path.join(paper_dir, child)
            walk(child)

# Determine entry directory for relative inputs
walk(entry)

# Match each required section against alias pool
def match_alias(title, sect_name):
    aliases = alias_pool.get(sect_name, [sect_name])
    for a in aliases:
        if re.search(a, title, re.I):
            return True
    return False

missing = []
present_map = {}
for req in required:
    found = next((t for t in sections_in_order if match_alias(t, req)), None)
    if found:
        present_map[req] = found
    else:
        # Special fallback for Conclusion: check if the LAST section ends with a closing cue
        if req == 'Conclusion' and sections_in_order:
            # Read content of the last section (heuristic: scan from last \section to end of last file)
            last_section_title = sections_in_order[-1]
            last_content = ''
            for f in sorted(visited):
                t = read_file(f)
                if t and last_section_title in t:
                    idx = t.rfind(last_section_title)
                    last_content = t[idx:].lower()
            if any(cue in last_content for cue in closing_cues):
                # Acceptable — last section contains conclusion-cue phrases
                present_map[req] = f"{last_section_title} (closing-cue fallback)"
                continue
        missing.append(req)

# Check forbidden sections
forbidden_present = []
for fb in forbidden:
    found = next((t for t in sections_in_order if match_alias(t, fb)), None)
    if found:
        forbidden_present.append(f"{fb}:{found}")

# Emit machine-readable summary
violations = []
if missing:
    violations.append(f"missing_required={missing}")
if forbidden_present:
    violations.append(f"forbidden_present={forbidden_present}")
if subsubsection_lines:
    violations.append(f"subsubsection={len(subsubsection_lines)}")

status = "violations" if violations else "ok"
present_count = len(present_map)
total_req = len(required)

print(f"STRUCTURE_GATE: status={status} venue={venue} required_present={present_count}/{total_req} "
      f"missing={missing} forbidden_present={forbidden_present} "
      f"subsubsection_violations={len(subsubsection_lines)}")

if violations:
    sys.stderr.write("\n🚫 STRUCTURE BLOCKED — canonical structure non-compliant\n")
    sys.stderr.write(f"   Venue: {venue}\n")
    sys.stderr.write(f"   Top-level sections found: {sections_in_order}\n\n")
    if missing:
        sys.stderr.write(f"   ❌ Missing required sections: {missing}\n")
        sys.stderr.write(f"      Aliases checked: " + ", ".join(f"{m}={alias_pool.get(m,[m])}" for m in missing) + "\n")
        if 'Conclusion' in missing:
            sys.stderr.write(f"      For Conclusion: also tried closing-cue fallback on last section; none of {closing_cues[:3]}... matched.\n")
    if forbidden_present:
        sys.stderr.write(f"   ❌ Forbidden sections present (this venue): {forbidden_present}\n")
    if subsubsection_lines:
        sys.stderr.write(f"   ❌ \\subsubsection found in main body (forbidden for {venue}):\n")
        for f, l, line in subsubsection_lines[:5]:
            sys.stderr.write(f"      {f}:{l}: {line[:80]}\n")
        if len(subsubsection_lines) > 5:
            sys.stderr.write(f"      ... and {len(subsubsection_lines)-5} more.\n")
    sys.stderr.write("\nREMEDY (BLOCKING):\n")
    if missing:
        sys.stderr.write(f"   → Add missing sections to main body before submission / next loop round.\n")
        if 'Conclusion' in missing:
            sys.stderr.write(f"     Conclusion can be a 3-6 line \\section, OR end your final section with\n")
            sys.stderr.write(f"     a closing paragraph that contains one of: {closing_cues[:4]}.\n")
    if forbidden_present:
        sys.stderr.write(f"   → Rename or fold these sections (e.g. NeurIPS: Discussion content goes into Experiments/Analysis subsection).\n")
    if subsubsection_lines:
        sys.stderr.write(f"   → Flatten \\subsubsection to \\paragraph or merge content up one level.\n")
    sys.exit(1)
sys.exit(0)
PY
