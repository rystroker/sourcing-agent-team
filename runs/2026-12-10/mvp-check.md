# MVP gate, 2026-12-10: NOT GREEN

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
| self-test | `scripts/hubspot_sync.py` | pass | hubspot_sync self-test: PASS |
| self-test | `scripts/leads.py` | pass | leads self-test: 9 passed |
| self-test | `scripts/loop.py` | pass | loop self-test: PASS |
| self-test | `scripts/open_items.py` | pass | open_items self-test: PASS |
| self-test | `scripts/pull_company_match.py` | pass | company-match self-test: PASS |
| self-test | `scripts/pull_rough_activity.py` | pass | rough-activity self-test: PASS |
| self-test | `scripts/pulls.py` | pass | self-test: PASS |
| self-test | `scripts/registry.py` | pass | registry self-test: 13 passed |
| self-test | `scripts/release_creates.py` | pass | release-creates self-test: PASS |
| self-test | `scripts/rough.py` | pass | rough CEO-step self-test: PASS |
| self-test | `scripts/rough_events.py` | pass | rough_events self-test: 7 passed |
| self-test | `scripts/rules_log.py` | pass | rules_log self-test: 5 passed |
| self-test | `scripts/rules_schema.py` | pass | rules_schema self-test: 12 passed |
| self-test | `scripts/tool_guard.py` | pass | tool_guard self-test: 33 of 33 passed |
| self-test | `scripts/ui_kit.py` | pass | ui_kit self-test: PASS |
| self-test | `scripts/unlock_queue.py` | pass | unlock_queue self-test: 1 passed (only loan-cleared or no-address leads without a contact) |
| self-test | `scripts/verify_queue.py` | pass | verify_queue self-test: 7 passed |
| self-test | `scripts/verify_rule.py` | pass | verify_rule self-test: 38 passed |
| check_run | `runs/2026-12-10` | FAIL | One build: published apps match a fresh build; Every logged touch reaches its Rough card |
| rep save | `engage_checks` | pass | 2 rep save(s): Riverway Homes, Designer Construction |
| rules logged | `rules/prioritization.json` | pass | rules log: the rules file matches its newest logged change |
| open items | `data/open-items.csv` | pass | open items: PLAN.md matches the register |
