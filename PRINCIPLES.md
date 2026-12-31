# Principles
Checked: 2026-12-31

## Product principles
- Five mixed van der Waerden numbers, each from both sides: a colouring anyone can check, and a proof that
  one cell more is impossible.
- None of the five was computed here first. The README names who was first, for each of them.
- `python verify_all.py` checks every claim against the files beside it. What a missing tool kept it from
  checking is counted in its last line.
- The five are all that is claimed. Later terms in the b-files belong to others and are recorded as theirs.
- A value is not claimed while one of its checks is unfinished; one term waited nearly two weeks for that.

## Design principles
- The checker of a colouring imports nothing but `sys` and knows only the definition:
  `vdw/verify_certificate.py`.
- No program here asks oeis.org, whose `robots.txt` closes searches, drafts and histories to programs: the
  watcher reads the OEIS's own daily export, `tools/oeis_campaign_watch.py`.
- The proofs are about the plain formula, without the shortcuts that make a search fast:
  `base_formula` in `vdw/cube_certify.py`.
- Every record names its formula by SHA-256, and a record about another formula counts for nothing:
  `vdw/cube_exhaustive.py`.
- Only a checker's own whole verdict line counts, and a failure is looked for first; its exit code is not
  used: `replay` in `vdw/drat_certify.py`.
- Where the tools must be there, a skip is a failure: `--require-drat` in `.github/workflows/ci.yml`, with
  the solver and both checkers built from pinned files by `tools/build_proof_tools.sh`.

## Threat model
Worth protecting: five numbers, and the statement that a machine checked their proofs. The danger is a
mistake that looks proven: a formula that is not the problem, a case left out, a proof cut short.
Left out on purpose: `maxvol/` is a closed thread that nothing depends on, and the bound in `ec/` (rank at
least 7) is far from any record; its last step is numerical, as `ec/README.md` says.

| What could go wrong | What stops it | Proof |
| :-- | :-- | :-- |
| The formula is not the problem; every proof is right and the number is wrong | Every clause of the five formulas, at 52 to 84 cells, is compared with the definition written out again | `tests/test_headline_formulas.py::test_every_clause_of_the_refuted_formula_follows_from_the_definition` |
| The records are about another formula | They carry the SHA-256 of the formula built today | `tests/test_headline_formulas.py::test_the_committed_records_name_that_formula` |
| One of the 23,851 cases is missing | The whole tree of cases is walked again; a gap is a counterexample | `tests/test_cube_exhaustive.py::test_a_truncated_record_cannot_cover_a_missing_branch` |
| A proof cut short, or a failed check, is read as a pass | Whole status lines only; half a proof must fail | `tests/test_proof_verdicts.py::test_only_an_explicit_checker_verdict_certifies`, `tests/test_proof_verdicts.py::test_truncating_a_proof_rejects_it_and_hashes_the_actual_bytes` |
| A colouring with a forbidden progression is accepted | Every start and every step is tried, also the last | `tests/test_certificate.py::test_ap_search_checks_later_starts_and_the_right_endpoint` |
| README or paper quote a number the data does not hold | Sequences, colourings and proof counts are compared with the files, and so is every `a(j) = value` of the five sequences in the README, the paper and the typeset paper. Not read: bounds and run parameters such as `n = 57, j = 12` | `verify_all.py::prose matches evidence`, `tests/test_prose_values.py::test_a_wrong_number_is_noticed_wherever_it_stands` |
| Somebody else's term is shown as ours | Every later row needs the OEIS line that credits it | `tests/test_bfile_provenance.py::test_a_term_credited_to_this_repositorys_author_is_reported` |
| One case is recorded as VERIFIED and never was: the proofs were too large to keep | A record needs the size and the hash of a proof of its own. Every run draws one case of each family by chance, every Sunday four, proves it again and compares the proof with the record byte for byte | `tests/test_cube_records.py::test_a_record_without_a_proof_behind_it_is_named`, `tests/test_cube_records.py::test_a_new_proof_has_to_be_the_recorded_one` |
| A record that was never drawn is invented. A Sunday draws 20 of the 23,851: one given record waits 16 to 27 years on average, all are drawn after about 265, and the 213 that took over five minutes never | Nothing yet for a single one. Many are found by chance: with 81 invented in one family, a year finds one of them with 95 per cent | OPEN: prove all of them again once, about 180 processor hours. That needs a machine of its own: the CI is there for tests and not for long computing |
| drat-trim itself is wrong and accepts a false proof | In the CI every proof it accepts, the composition of the cases included, has to pass cake_lpr too, a different program that is proved correct down to its machine code; the small C wrapper that reads the files for it is not proved. The recorded proofs were checked by drat-trim alone when they were made, so for them this holds case by case, as they are drawn | `tests/test_second_checker.py::test_a_false_proof_is_refused_by_the_second_checker_alone`, `tests/test_proof_verdicts.py::test_both_checkers_have_to_accept` |
