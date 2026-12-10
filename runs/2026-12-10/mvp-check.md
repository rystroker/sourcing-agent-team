# MVP gate, 2026-12-10: GREEN

Ryan, 2026-12-10: tag `mvp-2026-12-10` only when this is green (`scripts/mvp_check.py`).

| Check | On | Result | Detail |
|---|---|---|---|
| self-test | `scripts/audit_trust.py` | pass | self-test: PASS |
| self-test | `scripts/branch_report.py` | pass | branch_report self-test: PASS |
| self-test | `scripts/check_alignment.py` | pass | self-test: PASS (a planted stale number was caught) |
| self-test | `scripts/check_run.py` | pass | self-test: PASS |
| self-test | `scripts/contacts_input.py` | pass | contacts_input self-test: 6 passed (never verified on one source) |
| self-test | `scripts/county_info.py` | pass | county_info self-test: PASS |
| self-test | `scripts/dedupe.py` | pass | dedupe self-test: PASS |
| self-test | `scripts/funnel.py` | pass | funnel self-test: 6 passed |
| self-test | `scripts/hubspot_sequences.py` | pass | hubspot_sequences self-test: ok (6 steps = the Loop's live rep steps: D1 call, D1 email, D5 call, D6 email, D8 call, D10 |
| self-test | `scripts/hubspot_sync.py` | pass | hubspot_sync self-test: PASS |
| self-test | `scripts/leads.py` | pass | leads self-test: 10 passed |
| self-test | `scripts/load_picks.py` | pass | load_picks suggest self-test: PASS (Ryan's picks, released picks and Pass untouched) |
| self-test | `scripts/loop.py` | pass | loop self-test: PASS |
| self-test | `scripts/open_items.py` | pass | open_items self-test: PASS |
| self-test | `scripts/pull_company_match.py` | pass | company-match self-test: PASS |
| self-test | `scripts/pull_rough_activity.py` | pass | rough-activity self-test: PASS |
| self-test | `scripts/pulls.py` | pass | self-test: PASS |
| self-test | `scripts/registry.py` | pass | registry self-test: 22 passed |
| self-test | `scripts/release_creates.py` | pass | release-creates self-test: PASS |
| self-test | `scripts/rep_inputs.py` | pass | rep_inputs self-test: ok (3 kinds, keys idempotent, round trip through a pulled file) |
| self-test | `scripts/rough.py` | pass | rough CEO-step self-test: PASS |
| self-test | `scripts/rough_events.py` | pass | rough_events self-test: 7 passed |
| self-test | `scripts/rules_log.py` | pass | rules_log self-test: 5 passed |
| self-test | `scripts/rules_schema.py` | pass | rules_schema self-test: 12 passed |
| self-test | `scripts/scoreboard_build.py` | pass | scoreboard_build self-test: PASS (deduped calls, connect rate, a short pull reads not on record) |
| self-test | `scripts/tool_guard.py` | pass | tool_guard self-test: 33 of 33 passed |
| self-test | `scripts/ui_kit.py` | pass | ui_kit self-test: PASS |
| self-test | `scripts/unlock_queue.py` | pass | unlock_queue self-test: 2 passed (only loan-cleared or no-address leads without a contact; no website sorts last in its  |
| self-test | `scripts/verify_queue.py` | pass | verify_queue self-test: 7 passed |
| self-test | `scripts/verify_rule.py` | pass | verify_rule self-test: 38 passed |
| check_run | `runs/2026-12-10` | pass | all checks pass |
| rep save | `engage_checks` | pass | 2 rep save(s): Riverway Homes, Designer Construction |
| rules logged | `rules/prioritization.json` | pass | rules log: the rules file matches its newest logged change |
| open items | `data/open-items.csv` | pass | open items: PLAN.md matches the register |
