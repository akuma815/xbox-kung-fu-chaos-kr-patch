# Isolated EN trial 006 re-review (002)

**Verdict: PASS_WITH_NOTES**, bound to CODE_FREEZE `770d2bb36e5b9eaacfde63eceea76cd27b974d2da8f9292f8da33c4ca11fe7ce`. This supersedes the FAIL given for `142bfc10…31bb`.

This review was done offline only: no xemu, sockets or package runners. The tree is unchanged; it matches the snapshot `review006b_tree_before.sha` (346 files).

## Change scope
Compared with the reviewed `142bfc10` snapshot, exactly six files changed in the whole tree:
- `CODE_FREEZE.json`
- `CODE_TEST_RESULTS.txt`
- `INTEGRATION_DIFF.patch`
- `README.md` (the only change is "19 tests" → "22 tests")
- `probe.py`
- `test_frame_trace.py`

Checks on the changed files:
- **probe.py:** reversing only the D1 edit reproduces the old hash `20b6e89b…`, so D1 is the only change.
- **test_frame_trace.py:** removing the three new tests reproduces the old hash `f6bb1523…`.
- **CODE_FREEZE.json:** all 28 hashes match.
- **INTEGRATION_DIFF.patch:** applied to 005, it reproduces every changed file.
- **CODE_TEST_RESULTS.txt:** reports 134 tests run with the 2 expected errors.

## D1
D1 is fixed: `probe.py:422` now binds `dictionary_done=False` before the `try`. On the old code, the new test `test_early_failure_with_frame_trace_returns_full_record` fails with 3 errors, including the TXD `insert_uncertain` case. The other two new tests pass on the old code. That is expected: they target the N8 mutants, which they now kill.

## Tests
- **Candidate suite:** 134 run, 2 expected pre-preparation errors.
- **Review suite:** 12/12 pass.
- **Mutations:** 29 tried (the earlier 28 plus `d1_regression`). The candidate suite kills all 29 on real test failures; no kill depends on the load-sensitive integration test.

## Notes
Notes N1–N7 from `REVIEW.md` still apply. They cover the worst-case test, FRAME_RET stops without a call, the per-frame index-1 count, the legacy result keys, drains per frame and time to the first frame, and temporal-only observations. All of them fail closed.
