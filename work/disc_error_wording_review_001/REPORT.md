# Independent disc-error wording review 001

## Finding
No semantic defect identified in the single fixed Korean proposal. This is independent agent review, not human wording approval, layout approval, or release eligibility. Keep the authored file unchanged and all build/distribution selections false.

The actual English PNG was viewed, showing exactly:
There is a problem with the disc you are using.
It may be dirty or damaged.

The Korean proposal preserves the observed problem with the disc currently in use, the possibility rather than certainty of an explanation, and the disjunction dirt OR damage. It adds no cleaning, ejecting, restarting, or other remediation instruction. Its neutral formal system-message tone is appropriate. No alternative Korean prose is authored by this review. Recommendation: retain the current wording as a proposal for human selection; do not promote it solely on agreement between agents. Its two sentence lines are proposed layout, not proven consumer line capacity.

## Exact source verification
Authored JSON SHA-256: a5882ff196f19a09170beeb889f881bbcd44ee353c8d339d547b394bc302ca09.
Inventory row loadfail/load_error_en.png is identical to the proposal's source_asset object. Read original ISO offset 1569959936, size 6121; those bytes equal the saved PNG exactly. Pillow confirms PNG, RGB, 512 x 256. PNG SHA-256: b70b291fbdb51448501c9e3b440bb24e867df96b932b286089f6aec9c3cd2f45. Decoded RGB SHA-256: acc2b495fe7d4598fce760258254cd61f35ba2c3d6367c45557ffdafd0ef8ba9.

The full ISO was NOT rehashed. Its expected recorded SHA-256 is 3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2; this review establishes only the bounded source payload comparison, not whole-disc integrity. The entire 3653632-byte extracted main XBE was hashed and matches ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

## Raw format and consumer evidence
Read the NUL-terminated bytes at XBE offset 2972240 (VA 0x2e46d0):
6c6f61646661696c5c6c6f61645f6572726f725f25732e706e6700
SHA-256: 18de9930161905ad3e9abdfeed943f83aec6babe95a89bb35d8e0b26102f738c.
There is ONE literal 0x5c byte. The handoff's two-backslash statement confused escaped presentation with raw bytes; the parent acknowledged the correction. The authored raw_hex was already correct and was not edited or normalized.

Wrapper: VA 0x177e20..0x177e5e, file offset 1474080, 62 bytes, SHA-256 1017d92ec2da15b38ec89ba1c070b44cfa950fcde2dbc8ecb5ff3a9e3edf27d6.
Consumer: VA 0x177e60..0x17800f, file offset 1474144, 431 bytes, SHA-256 a30d793f1063b91caf85b69a5ef96705baee7114afa856869ffc24169f8f6e59.
Both complete byte regions and every listed instruction match independent Capstone decoding from the verified XBE, with full byte coverage and exact end boundaries.

The wrapper loads [0x382240], pushes the format address into a call at 0x177e36, then passes its buffer to 0x177e60 with the original argument and constant 0x47c35000. This supports a language-substituted path construction and downstream consumer relationship, but not the actual pointer value or selected language at runtime.

The consumer reads byte [0x3821b4], compares it to zero, and branches at 0x177e70 to 0x178005 when nonzero. That target is the epilogue, bypassing the downstream body. This establishes a conditional early bypass only, not why the flag is set, all callers, all failure routes, or which conditions show the screen. The later calls and surface-related operations are consistent with image/surface handling; callees' complete semantics and successful load/render are not established by this narrow review. Source dimensions are not Korean-fit proof.

## Reproduction and negative controls
Run python work/disc_error_wording_review_001/check.py from any working directory. Requires Python, Pillow, and Capstone. It is read-only and uses fixed paths, authored-file SHA, hashed fixed expectations, inventory/source payload equality, PNG metadata/RGB digest, XBE hash, raw format bytes, and independent disassembly. check_result.json records the successful run.

Ten in-memory mutation controls passed, including asset offset/ID, source negation, draft substitution, removal of possibility, OR-to-AND substitution, approval/eligibility flags, duplicated raw backslash, and changed consumer guard. Structured-field checks are exercised without the candidate whole-file hash gate. They detect departure from the exact reviewed semantic fields, not whether an arbitrary new translation is good or bad. The checker cannot approve free prose, human judgments, runtime selection, or fit.

## Remaining limitations
Human wording selection, explicit layout, Korean image rendering/fit, replacement format compatibility, actual failure-screen runtime appearance, language selection, and unobserved consumer routes remain unverified. English target only; French/German variants and broader graphics scope are untouched. No image edit, game modification, build, emulator, foreground UI, input, or media playback was performed. Only this new review directory was created.
