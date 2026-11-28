# Existing selected character-name mapping

Eight name identities mapped without fresh translation. Video spellings remain separate from menu spellings. The selected Korean values below were read from the exact strings.inf embedded in the global_en.group pinned by actual017’s candidate write graph. These are development-selected strings, not a new movie-wording adoption or release approval.

- MASTER SHO-YU → 마스터 쇼-유 (global_en:PLAYER_LAM).
- CANDI ROLL → 캔디 롤 (global_en:PLAYER_SPANKY).
- XUI TAN SOUR → 쉬탄 사우어 (global_en:PLAYER_XUITAN).
- NINJA FU HIYA → 닌자 푸 히야 (global_en:PLAYER_NINJA).
- CHOP & STYX → 촙 & 스틱스 (global_en:PLAYER_CHOP).
- MONKEY THE MONKEY GOD → 손오공 (global_en:PLAYER_CHIKI).
- CAPTAIN WON TON → 캡틴 원톤 (global_en:PLAYER_CAPTAIN).
- LUCY CANNON → 루시 캐논 (global_en:PLAYER_LUCY).

## Material difference
Video MONKEY THE MONKEY GOD maps by character identity to menu PLAYER_CHIKI = Monkey, selected Korean 손오공. The video has an extra epithet, THE MONKEY GOD. This package does not invent its Korean wording, silently drop it or pretend the entire card is translated. STARRING likewise lies outside the selected Master Sho-Yu name string.
Other seven name spellings match original menu names after display case/line-break normalization. XUI remains Xui, not Xiu. SHO-YU keeps its separator; the selected Korean is 쇼-유. CHOP & STYX keeps the ampersand.

## Evidence and boundaries
lineage.json records the checked chain: selection017 → PACKAGE_FREEZE → candidate.expected_writes → actual group014 → byte-identical embedded INF. The group SHA-256 is f4e1aaf94438e554c1b01983e439a7c663aeaa110ff6acd516cad4da330bff15. The INF SHA-256 is 8851e33c201446715255c51f82a9328d8072df136c3e7902c4dd47b8ef6decbc. Its unique group offset is 3745792; per-line relative and absolute offsets, byte sizes and hashes are retained in mapping.json.
The prior manual-based draft and independent review agree exactly with all eight selected Korean names. Manual pages: Master 1/4, Ninja 1/5, Chop 1/9, Candi 1/10, Lucy 1/7, Monkey 1/6, Captain 1/11, Xui 1/8. These are inherited reviewed manual findings, not a fresh PDF/image review. The prior Korean manual supports names but does not establish byte-exact target revision or runtime layout.
Historical unselected spellings are not restored. No need to infer names from internal tokens LAM, SPANKY or CHIKI. The unchanged selected names do not resolve the video-only epithet. No full prose batch, asset edit, ISO or XBE read, title inspection, UI/emulator, audio, installation or upload occurred. Only this names evidence directory was written.

## Next step
Carry these exact eight name identities into a source-versus-selected-name review. Keep THE MONKEY GOD and STARRING explicitly unresolved for any future caption wording decision; investigate placement separately.
