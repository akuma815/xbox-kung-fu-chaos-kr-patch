# Addendum 002: archive-name bridge and resident lifetime

## Result
The previously missing full-path-to-bare-name bridge is now connected in static code. This is not just equal hashes: the archive-family iterator, type-8 filter, name normalization constructor, list insertion and playback list lookup agree. No reason remains to treat `_01`'s full directory hash as its playback identity.

`python -B work/closing_speech_path_001/verify_bridge_002.py --check` passes. `bridge_evidence_002.json` freezes 20 code ranges, three tables, original/ISO009 equality and both exact member-directory checks. Original REPORT.md/evidence_pinned.json/evidence.py/inspect.py hashes are captured and unchanged. No UI, audio/video playback, product writes, uploads or live storage access.

## Exact bridge
- The selected source archive still hashes to 99b4ce7b9ab9ffe9fc6e31ca6063e17424ca20ea7487c584b0eb362aa929cdb1. Each selected directory record is 28 bytes, type word +0x14 is 8, name pointer on disk is relative to that record, and sector field +8 multiplied by 2048 equals the previously pinned WAV member offset. The full-path 32-bit polynomial exactly matches directory word 0. Correction to the prior report's tentative 'plus high flags' wording: high bits need not be flags; the unmasked polynomial itself equals the entire directory key. They must not be interpreted as flags from this evidence.
- 0x194BE0 prepares four archive-family hashes using level name and current language, from table 0x34F93C. These include `%s_common.streams` and `%s_%s.streams`. 0x194C90 matches loaded archive identity against those four hashes and iterates 0x1C-byte member records.
- 0x1A54B0 invokes that iterator, accepts only type 8 at 0x1A54E4, allocates a 0x120-byte resident descriptor, and invokes 0x1A27C0 at 0x1A5523.
- 0x1A27C0 takes the last backslash (verified reverse scan at 0x208E70), begins after it, finds `.wav` (literal 0x2DBB70, substring implementation 0x208480), copies the base name, and terminates it. It stores at most 31 characters plus NUL at resident+0x110. Both selected names are 24 characters and therefore untruncated. It hashes that stored name at 0x1A2878 using 0x19E7B0 and writes the result to resident+0x118 at 0x1A287E.
- Result: `ang_outro_4star_advcs_01` -> 0x0B51C14B; `_02` -> 0x0B51C14C. 0x1A5551..0x1A5562 inserts each descriptor into manager list whose sentinel is +0x1744. This is exactly the list traversed by 0x1A7CA0 in the prior playback trace.
- 0x1A4C50 reads the current level-name pointer through global 0x38DA60, +0x18, +0. Its only name substitution here is for names containing `survival`; adventure_closing_scene is unchanged. It registers global and level-specific type-8 descriptors at 0x1A4CA4/0x1A4CAC. Level setup invokes this at 0x15E567 before director setup at 0x15E57D. Static dependence on current scene name is established; actual runtime execution remains unobserved.

## Residency, data read and release
0x1A27C0 calls 0x194BA0. That routine finds the member's owning archive, increments member +0x16 reference count, retains the entry pointer and sector, and copies the backing archive path. Resident+0x11C marks archive-backed ownership. Voice setup 0x1A2A30 retains this resident descriptor at voice+0xA4. Worker open/seek 0x1A2B40 uses resident+0x114 as backing path and computes seek offset from retained member sector*2048 plus the parsed audio-data offset. Thus it streams from the backing file; the full WAV need not be resident.

Normal manager teardown 0x1A42D0 first calls stop-all-streams 0x1A7A80, which invokes voice vtable+4 on active wrappers. It then destroys wrappers/voices before clearing resident descriptors at 0x1A4414 -> 0x1A96A0. Resident destructor 0x1A2730 decrements the retained archive member's +0x16 count and frees the stored short name. This establishes owner/lifetime ordering on that teardown path. It does not prove every caller's ordering or that every archive unloader honors the reference count; those broader assertions are not needed to claim the name bridge but remain lifetime regression gates.

Concrete stream vtable 0x2DB78C resolves the prior ambiguous calls:
- +0 -> 0x1A2960: request stop by clearing running/loop flags and setting stop flag; asynchronous, not an immediate resource free.
- +4 -> 0x1A2970: request stop and wait until +8 reports complete.
- +8 -> 0x1A2990: poll worker exit status against 0x103, close finished worker handle, mark it -1.
- +0xC -> 0x1A2B40: open/seek backing file.
- +0x10 -> 0x1A2C20: worker processing.
- +0x30 -> 0x1A3E10: return stored duration, NOT a playback cursor.
The worker 0x1A2530 opens, processes repeatedly with sleeps and exits; wrapper completion in prior 0x1A3B30 therefore follows worker completion. Audible onset/last-sample latency still requires observation.

## Least intrusive candidate for a later caption PoC
A narrow diagnostic/caption association point is successful return from 0xB4B60 in selected outro branch 0xB634B: generated base name still resides in the caller stack, EAX is the returned wrapper, and the original path has already requested playback. Associate an owned caption ID and a generation-tagged wrapper/voice identity only for the two proven hashes. Do not hook the broad archive loader, assume CStateAngWooSpeech, or display text before the null/success result is checked. This is a candidate event boundary, NOT a reviewed machine-code patch site; instruction relocation, ABI, return preservation and free space have not been approved or implemented.

Cleanup requirements: clear immediately on matching replacement/stop request (prior 0xB4DB0), clear on matching worker/wrapper completion, clear before manager teardown and scene transition, clear on failed start/lookup, and reject late completion from an old generation. Never keep pointers to stack filename, freed resident name, or wrapper. Pause/resume and rate changes need their own policy; nominal duration cannot supply a playhead. Rendering must stay on the established UI/render thread, not the audio worker. The HUD subtitle renderer still lacks a proven safe dialogue ownership/draw-order link.

Next cheapest useful step: source-only trace of the HUD subtitle object's ownership/update callers and active-wrapper removal, to select a nonconflicting caption owner and exact clear event. A later separately authorized runtime probe must measure start-request vs audible start, interruption and scene teardown. No broader corpus work or audio transcription is warranted by this result.
