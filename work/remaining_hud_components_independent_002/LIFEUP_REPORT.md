# Independent shared LIFE UP verification

PASS_STATIC_DEVELOPMENT_ONLY. Exact phrase: 생명 증가. Native 128×32; no punctuation added.

Independent code freshly parses the source, current011 and frozen candidate TXD/JAM. It imports or executes no producer verification/build logic. Frozen package and all 17 input pins match. All 72 other native chunks and 57 sibling archive members match current011 exactly, including their offsets and lengths. The LIFE UP original 92-byte native header is unchanged; the archive's only permitted changed extent is [510864, 514960), its 4096-byte BC3 payload. This component makes no code, UV or descriptor writes.

Independent source-first TXD/JAM assembly equals the candidate. Byte-preserving no-op and exact inverses to current/source archives pass. All source-first recipe entries, bounds, original identities, contiguous output coverage and zero padding are independently checked. Source/current archive slices read directly from their pinned ISO coordinates match the extracted archive inputs. Whole-disc SHA values were not recomputed; this is not an independent whole-disc verification.

An independently written BC3 decoder matches all candidate RGBA bytes. All 24 protected compressed blocks and 384 protected RGBA pixels, including alpha-zero RGB, remain source-exact. Candidate alpha equals authored alpha everywhere. An independent render of exact phrase 생명 증가 using pinned Galmuri11-Bold at 24px exactly reproduces the authored glyph-fill mask. Actual independent decode and comparison artwork were visually inspected: four complete readable syllables, intended space, white/purple gradient and outline, no obvious clipping. The comparison is development art review only, not user approval or in-game visibility evidence.

Fourteen meaningful malformed/modified controls were rejected: truncated/type/version/count TXD, native length/zero-width errors, JAM signature/truncation/name-pointer/overlap/oversize errors, pin drift, protected hidden-RGB mutation and authored-alpha mutation. These controls evidence the verifier's guards, never runtime correctness.

Runtime NOT_RUN. Human art approval false. Distribution not ready. No source/prior/producer file altered, ISO built or changed, executable changed, emulator/UI/input/HDD/EEPROM/upload/title operation performed. The unselected 128×64/code approach was not consumed. DONKEY has not been read and remains a separate pending check.

Artifacts: verify_lifeup.py, lifeup_verification.json, lifeup_independent_decode.png. Run python -B work/remaining_hud_components_independent_002/verify_lifeup.py from the project root. Output-only writes stay in this new directory.
