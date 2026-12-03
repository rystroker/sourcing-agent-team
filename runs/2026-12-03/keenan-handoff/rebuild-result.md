# Blind rebuild result, 2026-12-03

Spec v0 (spec-v0.md) plus Keenan's files only, rebuilt by a separate session on Sonnet with no code
(branch rebuild-test-2026-12-03, commit c7caf84). Compared with today's board (expected-board.csv, board v55).

- Rows on both: 1,386. Every column matches on 1,385 (group, lead project, lots, stage, months, loan check).
- 1 mismatch: Scott Lee Homes' lead project (Big Pine 2 vs Kamdon Ranch Ph 2B): a tie; spec v0's tie-break is approximate.
- 9 builders missing from the rebuild: they have a qualifying project but are not on Keenan's Builders tab.
  Spec v0 said "one row per builder on Keenan's sheet", so the rebuild followed builders.csv.
  TruForge Homes, Level Up Contracting (Priority Projects); Sangster Investments (UNCLEAR LOAN);
  Brookwood, DIO Custom Homes, New Life Developers, Red Dirt Properties of NC (Probably too late);
  Deep Roots Group LLC, SSC LLC (Not a builder).
- Zero LOAN IN PLACE in both: confirms the 2026-12-03 key fix (Caruso).
- 24 judgment calls logged by the rebuild (rebuild-spec-questions.md); none changed an output except the two above.
