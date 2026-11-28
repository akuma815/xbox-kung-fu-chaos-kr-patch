# Continuation: concrete resources and current placement

This addendum supersedes the initial report's proposed-only envelope status: the parent adopted [12,4,116,28) and its 100 protected blocks for isolated development. Transparent RGBA within this envelope is the comparison reference, not a recovered hidden background. Human artwork approval, product selection and runtime proof remain absent. No artwork was generated.

## New concrete resource findings

A read-only scan of all 452 .fes members in the existing 176-JAM source survey found 15 literal SINGLE_CHAR resources: five each in front_end_en/de/fr. Each English screen contains 18 OPTION declarations:

- storycharacter.fes and trainingcharacter.fes: base-character locks include LOCK_CHARACTER_SPANKY, LOCK_CHARACTER_CAPTAIN, LOCK_CHARACTER_ANG_WU and LOCK_DEMO; alternative outfits use LOCK_OUTFIT_* or LOCK_INCOMPLETE.
- specialcastmenu.fes: base options use LOCK_BIO_*; alternative outfits combine LOCK_OUTFIT_* with altlock=LOCK_BIO_*, with LOCK_INCOMPLETE/LOCK_BIO_WU for the final special case.
- payoffcharacter.fes: corresponding LOCK_PAYOFF_* values, combined with outfit locks in the alternate row.
- varietycharacter.fes: corresponding LOCK_VARIETY_* values, combined with outfit locks in the alternate row.

The exact SCREEN/CURSOR/OPTION attributes, line numbers, source member hashes, ISO offsets and gamevalue/gamevalue2 bindings are retained in continuation_evidence.json. These are concrete FES declarations connected by the known cursorusage and lock/altlock parsers. They support a broad locked-state label rather than a specific fighter-unlock-only message. Do not relabel 잠김 as a character-only or outfit-only notice.

This is resource co-membership and parser-input evidence, not a complete selected-object join. Assignment of the current OPTION to cursor+8C, registration of every concrete lock record at 38D724, and progression producers remain unresolved. The next discriminating static trace is that selected-option pointer assignment plus one concrete lock registration/producer, rather than another generic predicate review.

No exact CURSOR_USAGE_MULTI_CHAR literal was present in the 452 surveyed FES members. This bounds that negative result only: programmatic cursor creation, non-FES definitions and other storage remain possible. MULTI_CHAR must not be silently merged with the five SINGLE_CHAR screens. Its construction owner and selected-object assignment are still needed.

## Packed white and blend defaults

New byte-bound disassembly covers descriptor initializer 38750..387BC and the quad color store. The descriptor initializes +44 to FFFFFFFF, +18 to 8006, +1C to 302 and +20 to 303. Cursor construction calls this initializer at 13C46E, writes descriptor flags 507, and later sets fe_locked as texture name before invoking 387C0. The descriptor's packed color is passed by the factory into the quad constructor and stored at quad+0C. This establishes initial packed white, including full alpha, on this bounded construction route. Existing MULTI_CHAR code temporarily scales alpha by 0.65 and restores it.

Factory mapping transfers descriptor +18/+1C/+20 to sprite +1C/+20/+24; draw entry forwards those values using numeric state methods 40350/40344/40348. These numeric defaults are source facts. They are not a proof of effective GPU blend state, sampling, backgrounds, every later tint writer or every calling screen. No unverified platform enum names are required for the claim.

For future art, use the existing reviewed 잠김 as simple matching white lettering on transparency, native 128×32 canvas, within the adopted envelope. Two Hangul syllables need not span the width occupied by six Latin letters; do not stretch them to the envelope boundaries. Actual-size readability and antialiasing after native encoding require visual review. Preserve runtime tint/alpha behavior; never bake the multiplayer multiplier into artwork.

## Current dictionary007/resource006/ISO006 comparison

Read-only verification confirms:

- dictionary007 global_en.txd is 3607720 bytes, SHA-256 14ed8c9c515d9e63c990d1ea88ec9266b444908838779143b3326aed46986602.
- resource006 global_en.group is 3934208 bytes, SHA-256 b943db648f3e8a22a138d6b8b2c427b1320eb0db63addd0a3f9516270cbda430. Its global_en.txd member at 4096 exactly equals dictionary007.
- fe_locked's entire 4188-byte native struct is exactly original. Contrary to a possible offset assumption, this texture did NOT move inside the expanded dictionary: struct remains at 884148 and payload at 884240. The expanded font data did not shift this preceding texture.
- The live ISO006 directory entry at 547196 points to the appended global_en.group at 3478323200, size 3934208. Reading that complete group from ISO006 yields exact resource006 bytes. The label payload therefore lies at ISO006 3479211536, not the original ISO address 230991376.

Future placement implication: update the selected expanded dictionary/resource pipeline using named texture and hash-bound parsed offsets, not an original-ISO absolute patch. Preserve the existing expanded fonts and text. Original TXD replacement would regress those changes; editing the old on-disc group extent would miss the live appended resource. A future product build must register final Expected Writes against its immutable input and resolve final XDVDFS placement, leaving existing ISO006 immutable. This verification did not freshly hash the whole ISO006 or assert all other texture identities.

## Dictionary load/lifetime boundary

The established name lookup still terminates at the resident dictionary list and base 393670. Prior font_asset_loading_001 has language suffix selection and group path formatting evidence but explicitly does not establish all global-language group loads or residency. A bounded new original-XBE literal probe located global at VA 2EBE70 and immediate-reference candidates at 148810/148843 and 1A4B89/1A4B9F/1A4BD8/1A4BE3/1A4C8D/1A4CA0. These remain investigation leads, not loader proof. Call targets 1944F0/194600 and the 1A53F0/1A54B0 paths need semantic resolution and connection to dictionary insertion/removal before extending the claim. No load/lifetime improvement is credited here.

## Reproduction

python work/locked_label_native_plan_001/verify_continuation.py

Default is read-only and compares the entire evidence result. It verifies current file/native identities, reads the live ISO006 directory and full appended resource, scans source FES members, and reproduces exact new byte regions. --write-report refuses an existing report. Only new analysis scripts, JSON and this addendum were written. Original ISO, resources005/006, dictionary007 and builds005/006 were read only.
