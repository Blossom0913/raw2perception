#!/usr/bin/env bash
# ensure_template_structure.sh — make paper/template/STRUCTURE.json exist.
#
# Called by paper-plan / paper-write / paper-compile /
# auto-paper-improvement-loop / paper-appendix-lift as a PRE-CHECK.
#
# Behavior:
#   - If STRUCTURE.json exists: exit 0 silently.
#   - If STRUCTURE.json missing but paper/main.tex exists: derive a stub
#     (documentclass + section list extracted from main.tex), exit 0 with a
#     WARN to stderr. Lets legacy projects continue using paper-* skills
#     without forcing them through /paper-writing Phase 0.
#   - If both missing: exit 1 with FATAL message recommending /paper-writing.
#
# Override: set BIGPIE_REQUIRE_TEMPLATE=1 to disable the derive-from-main.tex
# fallback (e.g. inside /paper-writing pipeline where Phase 0 is mandatory).

set -eu

STRUCTURE="paper/template/STRUCTURE.json"
MAIN_TEX="${MAIN_TEX:-paper/main.tex}"

if [ -f "$STRUCTURE" ]; then
  exit 0
fi

if [ "${BIGPIE_REQUIRE_TEMPLATE:-0}" = "1" ]; then
  echo "FATAL: $STRUCTURE missing. Run /paper-writing Phase 0 first." >&2
  exit 1
fi

if [ ! -f "$MAIN_TEX" ]; then
  echo "FATAL: $STRUCTURE missing AND $MAIN_TEX does not exist." >&2
  echo "       Run /paper-writing first to acquire a template." >&2
  exit 1
fi

# Legacy bootstrap: derive STRUCTURE.json from an existing main.tex.
mkdir -p paper/template

DC=$(grep -oE '\\documentclass(\[[^]]*\])?\{[^}]+\}' "$MAIN_TEX" | head -1 | sed 's/.*{\([^}]*\)}.*/\1/' || true)
DC="${DC:-article}"

# Extract \section{...} headings, preserving order. Build a JSON array.
SECTIONS_JSON=$(grep -oE '\\section\*?\{[^}]+\}' "$MAIN_TEX" \
  | sed 's/.*{\([^}]*\)}.*/\1/' \
  | awk 'BEGIN{first=1; printf "["} {gsub(/"/, "\\\""); if(!first)printf ","; printf "\"%s\"", $0; first=0} END{printf "]"}' \
  || echo "[]")
[ -z "$SECTIONS_JSON" ] && SECTIONS_JSON="[]"

cat > "$STRUCTURE" <<EOF
{
  "source": "derived_from_legacy_main_tex",
  "venue": "${VENUE:-unknown}",
  "documentclass": "$DC",
  "template_path": "paper/template/",
  "entry_tex": "$MAIN_TEX",
  "canonical_sections": $SECTIONS_JSON,
  "fetched_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "_warning": "Auto-derived from existing $MAIN_TEX because /paper-writing Phase 0 was never run. Re-run /paper-writing to acquire the venue-official template for stricter structure compliance."
}
EOF

echo "WARN: $STRUCTURE was missing; derived a stub from $MAIN_TEX" >&2
echo "      (documentclass=$DC, $(grep -c '\\section' "$MAIN_TEX" 2>/dev/null || echo 0) sections detected)." >&2
echo "      Re-run /paper-writing for a proper venue-locked template." >&2
exit 0
