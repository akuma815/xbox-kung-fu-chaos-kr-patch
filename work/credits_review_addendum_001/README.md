# Independent fixed-input replay addendum

The new replay tool passes independent static and execution checks. This addendum does not replace or modify the prior semantic review or frozen package.

- The pinned context's protected_inputs map, baseline map, and new fixed_inputs.json are exactly equal: 156 inputs.
- The new tool is bound to SHA-256 e288810bbd2daceb8863fe27f0e4577f30529ea716190ad2f79b38d7a180ebc8. Its single in-memory code substitution is reversible to the complete original serializer source. No semantic or serializer-output logic changes were found.
- A virtual unrelated catalog file reproduces the old discovery defect: original context output changes. With the same virtual addition, the new tool retains all six original output byte strings.
- The new tool still passes with Path.rglob forcibly disabled. All observed reads are limited to the 156 fixed inputs and frozen package files needed for verification.
- Each fixed input rejects changed and deleted contents (312 individual binding tests). Actual replay rejects six representative early/late changes and deletions covering authored credits, canonical strings, and font metrics.
- The official new --verify command passes. The original 13 package/review files, all fixed inputs, and all new-tool frozen artifacts remain unchanged.

Negative tests intercept reads in memory only. No source/catalog/font/game file was added, changed, or deleted. The sole write scope is this addendum directory.

Use python -B work/credits_package_replay_001/replay.py --verify for package001 replay. The original package001 serializer retains its known directory-discovery defect because its frozen files were deliberately preserved. The old review command invokes that old serializer and can therefore encounter the same historical replay limitation; this addendum verifies the replacement replay command without rewriting the old evidence.

Run this independent addendum again with python -B work/credits_review_addendum_001/verify.py. The script recreates only report.json in this addendum. No runtime, rendering, human approval, whole-credits completion, or release claim is made.
