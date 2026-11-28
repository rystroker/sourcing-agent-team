# Pull spec for the fresh-start test (2026-11-28). Haiku subagents run these and save TSV files here.
Tool: mcp__45c57313-754c-4932-8827-be49a084e80e__query_crm_data, params `sql` and `verbosityLevel` = "LOW". Read-only.
Rules for every pull:
- Run exactly the SQL given (fill in the date slice). EMAIL queries are answered from ENGAGEMENT; that is expected.
- The result ends with "Showing N of M total results." If N < M (500 cap), halve the date slice and run both halves; use no slice that shows N < M.
- Save each slice as its own file `<NAME>__<A>_<B>.tsv` in /home/user/sourcing-agent-team/research/supply/raw/ with line 1 `# query: <the SQL>`, line 2 `# footer: <the Showing line>`, then the header line and every data row copied VERBATIM, tab-separated. Write with a bash heredoc (cat > file <<'EOF'). Never retype from memory, never skip or round a row.
- After writing, run `grep -vc '^#' file` and check it equals N + 1 (header). Report any mismatch.
- Do not write to HubSpot. Do not run any other query.
