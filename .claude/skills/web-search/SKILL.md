---
name: web-search
description: Web search that auto-routes through the right provider for the current environment. Use when the user asks "search for X", "find info on X", "google X", "look up X online", or you need fresh web sources outside arXiv / your local knowledge base. Returns top results as JSON [{title, url, snippet, source}]. On Meituan Friday backend it uses Friday's universal-search aggregator (Bing/Baidu/etc.) — works from inside corp network. On other environments it cascades DuckDuckGo → Wikipedia → arXiv.
argument-hint: [query] [--max N]
allowed-tools: Bash(python3 *), Read
---

# Web Search (multi-source, auto-routed)

Search the open web for: $ARGUMENTS

## How to invoke (just one Bash call)

```bash
python3 .claude/skills/web-search/search.py "$ARGUMENTS"
```

That's it. The script auto-picks the right source based on env:

| Env signal | First source tried | When |
|---|---|---|
| `$BIGPIE_FRIDAY_SEARCH_APPID` is set | **Friday universal-search** (POSTs `http://agi.sankuai.com/tools/universal-search/api/v1`) | claude is on the Friday backend — desktop sets the env var automatically |
| Friday env not present | DuckDuckGo HTML | claude is on the official Anthropic backend, or run from CLI without Dr. Pie |

On success → JSON array `[{"title","url","snippet","source"}]` on stdout. Read the `source` field on each row to know which upstream answered (e.g. `friday-bing`, `friday-baidu-search-v2`, `duckduckgo`, `wikipedia`, `arxiv`). Cite that upstream when you present the results.

On failure → JSON `{"error": "...", "tried": [{"source","error"}, ...]}` and a non-zero exit code. Surface the error verbatim — don't retry with re-phrasings, the network is the bottleneck.

## Don't do these things

- **Don't write inline Python that re-implements DuckDuckGo/curl/requests.** The script already cascades through Friday → DuckDuckGo → Wikipedia → arXiv with per-source timeouts and adaptive fallback. Inlining your own version reinvents the failure-handling and reintroduces the DDG-only behavior the script was built to avoid.
- **Don't "Locate the script" first.** It's always at `.claude/skills/web-search/search.py` relative to the project. If THAT one is missing the skill isn't installed and you should tell the user, not silently fall back to a different path.
- **Don't pass `--source ddg` on the Friday backend.** That forces past the friday source that actually works in corp network.
- **Don't loop the same query when it fails.** `{"error":"all sources failed"}` means the network is the bottleneck — different phrasings won't help. Tell the user.

## CLI flags

- `--max N` — number of results (default 5).
- `--source auto|friday|ddg|wikipedia|arxiv` — force one source. `auto` (default) does the cascade described above.

## Tuning Friday source (optional, advanced)

Two env vars override Friday upstream without code changes:

- `BIGPIE_FRIDAY_SEARCH_SOURCES` — comma list, default `bing`. Valid per KM doc 2713327163: `bing`, `baidu-search-v2`, `tencent-search`, `quark-search`, `zhipu-search`, `bocha-search`, `google-search`, `baidu-search`.
- `BIGPIE_FRIDAY_SEARCH_FALLBACK` — single value, default `baidu-search-v2`. Friday auto-falls-back to this when all `sources[]` error.

Most users never need these; defaults work.

## When this skill is the wrong tool

- **Academic papers by topic/title** → use `--source arxiv` (returns title + abstract URL).
- **A specific paper's full PDF** → use the `arxiv` skill (better metadata + download).
- **Internal Meituan docs (KM/wiki)** → not this skill; universal-search doesn't index internal wikis. Tell the user to query KM directly.
- **The user wants you to read a specific URL they pasted** → use `Read` / `WebFetch` on that URL, not this skill.

## Output formatting

Format results as a markdown numbered list with hyperlinks + source tag:

```
1. [{title}]({url}) — {snippet} _(source: friday-bing)_
2. ...
```

Always include the source tag — it tells the user which upstream actually answered, which matters for citation and trust.
