# Fixed-input replay for credits package 001

This directory adds a read-only replay tool without modifying any existing package, source, catalog, font or game asset.

Command from the project root:
python -B work/credits_package_replay_001/replay.py --verify

The original work/credits_package_001/serialize.py --verify dynamically enumerates workspace/text and can fail after an unrelated catalog is added. Its frozen code remains unchanged. Use this new command to reproduce the original outputs against their fixed baseline.

The original context.json SHA256 and serializer SHA256 are pinned in replay.py. fixed_inputs.json is the exact protected_inputs mapping from that pinned context. Every listed path and hash is checked before and after replay. Unlisted files are not discovered or consumed. Existing listed files that change or disappear cause rejection.

The tool compiles the original frozen serializer in memory, replacing exactly one asserted directory-discovery block with bounded iteration over the pinned input mapping. Reversing this sole substitution must recover the entire original source string. All parsing, authored prose, names, controls, whitespace, metrics, flags, candidate reconstruction, tests and output serialization remain the original code. The original module file identity is retained for original code-freeze reproduction. No modified serializer or candidate credits file is written.

All original deterministic outputs, including draft.json, context.json and README.md, must reproduce byte-for-byte. Original18 mutation contracts run again. In-memory source preservation verifies293 unchanged rows among373 physical rows and366 emitted slots. The original glyph/layout limitations remain unchanged.

Synthetic virtual-file tests add an unrelated catalog, mutate an existing fixed input and remove an existing fixed input. Only the first case succeeds, and the reader never requests the extra path. No real user file is added, changed or removed by these tests.

Without --verify, creates fixed_inputs.json, report.json and this README only when all are absent. --verify compares these files byte-for-byte with freshly derived results and writes nothing.
