# Independent ISO006 verification

Status: prepared; final ISO verification not yet run. This directory contains new verifier code and reports only. No source image, baseline, producer artifact, candidate, emulator, GUI or runtime state is changed.

The verifier independently parses XDVDFS trees and allocation bounds using standalone prior independent parser logic. It independently parses the loading JAM/TXD native structure, pins the selected codec002 candidate, bounds its changes to the permitted native blocks, and exercises 13 negative controls in memory. It imports no producer code.

For a supplied final ISO it checks all 400 files and all directory metadata, exact candidate re-extraction, every byte of the complete ISO against ISO005 plus the native candidate, inverse final-to-005 full-byte equality and hash, the complete original and baseline hashes, the preserved previous original-to-005 62-byte prefix change and 4,321,280-byte extension, and immutable input size/timestamps during verification. It allows no extra writes, size changes or tail. It records the exact final SHA256 and 396 unchanged original files.

Run: python work/integrated_image_independent_verify_006/verify.py --final <completed ISO006 path>

Output verification.json is created exclusively and never overwritten. Reports distinguish static development evidence from runtime, presentation-quality, release and distribution claims. Runtime is NOT_RUN. Existing ISO005 development limitations remain applicable.
