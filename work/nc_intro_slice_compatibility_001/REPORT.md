# Native slice/prediction compatibility investigation 001

## Result and priority
The installed official Microsoft WMV8 encoder really generates slice code4 on this computer. Static code identifies why: its encoder constructor obtains GetSystemInfo.dwNumberOfProcessors (currently16), selects at most4, and serializes this value into the actual WMV2 private data. This is also an encoding parameter, not merely a header label. No supported WMV8 slice1 property has been established. The earlier documented _NUMTHREADS=1 attempt returned E_FAIL and must not be repeated as if untested.

Slice4 remains a possible compatibility factor, not the confirmed cause. ISO015 already corrupts with slice1, so slice4 cannot be a necessary shared explanation for both015 and016. The parent's independent ASF padding-length investigation is the higher-value next test because it can preserve every016 compressed packet. Do not re-encode or create another ISO to test slice count before that comparison.

## Fresh media evidence
All three media files were read and freshly hashed; every demuxed video packet has a persisted SHA256, size, timestamp, keyframe flag and first12bytes in evidence.json.

- Original: work/nc_intro_subtitles_001/source_verified.wmv. SHA2564584c11f5a3fc02c98a8b9f69942a0d7fa0ca4a6499f77b1d578c80513bdfa91. Extradata eebfbc80; six flags1,0,1,1,1,1; slice1;689packets.
- ISO015: work/nc_intro_complete_wmv_diagnostic_002/nine_card_q2.wmv. SHA2560f33ed6c4d44a794e13cf6d83c3f217c6b950ee5fd85b3aec91dfbfaed400b39. Extradata e8c3b480; six flags1,0,1,1,0,1; slice1;693packets.
- ISO016: work/nc_intro_microsoft_tail_dummy_002/nc_intro_microsoft_wmv8_tail7.wmv. SHA25668dc6e83cf45b153542a999aaac4f7f2f5d10f81884364a4929adb5ef471d36d. Extradata eee8be00; six flags1,0,1,1,1,1; slice4;562packets.

All are640x368 (23macroblock rows). ISO016 packet179 at5973ms is6886bytes, nonkeyframe, SHA2566d90bf07012800fad803e63c72cde641d1b6b792685bc3d19554ec6ad87fb0c0. Next keyframe ispacket180 at6006ms. Source packet179 at5972ms is5107bytes, SHA256155541010c718753a535d7ac515da3a8272837747c70c571c3739bb5dac69ebc. These hashes identify compressed samples, not reconstructed pixels or a full entropy-syntax proof.

## Native decoder findings
Immutable source default.xbe SHA256ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635. Exact bytes, range hashes and disassembly are persisted in evidence.json.

-0x2902CF..0x290373 reads5fps bits,11bitrate bits,six feature bits,3slice bits. Slice code is stored at codec+0x148; top-left MV flag at+0x168. It does not reject code4 here.
-0x290F84..0x290F8B passes the slice code to0x290E6D.
-0x290E82..0x290EBA, for version5, computes integer macroblock_height/slice_code and stores the result at+0x14C. Source/015 gives23;016 gives5.
-The row loop0x2909DE..0x2909F7 divides row_index by+0x14C and converts the remainder to a nonboundary flag. At row20 (y320) the remainder is0 for016. Potential boundary rows are0,5,10,15,20, corresponding toy0,80,160,240,320. This does not mean four equal physical slices.
-A separate path0x2906F6..0x290723 bypasses its modulo calculation for version>=4 and uses row0/nonzero instead. Do not generalize a single branch into a claim that every predictor resets identically. Complete per-block native/software decoder equivalence was not established.

Parent matcher reports the screenshot isframe179 at5.973s, offline clean, with main corruption at y304..319, rightmost onset y288..303, and recovery y320+. Those coordinates were supplied by the independent matcher, not independently measured here. Recovery matches the native boundary calculation, but corruption starting inside a slice is compatible with bad incoming compressed bytes propagating until a boundary. It does not prove slice4 caused the fault. Screenshot is not a terminal dummy-packet failure.

## Actual Microsoft encoder implementation
C:\Windows\System32\wmvxencd.dll, file version10.0.19041.6093, SHA256d5cd242b9673bac1b636d966366e7b901d4a109fbb275c003809ae37cfaa03d8. Addresses below use preferred image base0x180000000; evidence.json also records RVAs.

- Constructor prologue0x18000F990 establishes the stack layout. GetSystemInfo is called through import slot0x180081FB8 at0x180010C17, with SYSTEM_INFO at rsp+0x60. The load[rbp-0x80] is offset32 in that structure, dwNumberOfProcessors. It is copied to codec+0x2DC at0x180010C2C.
-0x180010C54..0x180010C6A maps3 to2 and caps larger counts to4. Two diagnostic globals can force1, but no supported public property driving them was established, and their paths also change other codec modes. They are not a recommended control.
-0x180019F85..0x180019FE3 derives macroblock geometry and reduces4/2 only for extremely short image heights. Changing640x368 to exploit that would violate the intended asset geometry.
-0x18000EC23..0x18000ECE5 writes the expected5,11,1,1,1,1,1,1,3-bit extension sequence. Final3bits are explicitly taken from+0x2DC. This directly ties the observed slice4 header to the actual constructor parameter.
-0x180013A3E..0x180013A5D divides macroblock rows by+0x2DC for encoding state. Other encoding paths use the same parameter. Changing only the serialized bits would not change those states and is unsafe.

The read-only GetSystemInfo query in this investigation returned16. Existing official-property research is preserved at work/nc_intro_encoder_options_001/ADDENDUM_microsoft_probe.md and microsoft_wmv8_thread1_probe.json. It documents the failed_NUMTHREADS write and six successful real default-encoder packets. The supported WMV7/8 property list does not supply a demonstrated slice-count control. This investigation did not guess or write alternative properties.

A disposable host could theoretically present a one-processor GetSystemInfo result to the encoder and test genuine slice1 generation. That would be an unsupported instrumented-host workaround, not a supported encoder option and not proof of native compatibility. No interception, code patching, registry edit, CPU setting change or such probe was performed. A genuinely single-processor environment could also change this constructor input, but was not available or tested. Do not promise either solution as established.

## Lowest-cost next step and acceptance
First finish independent confirmation of the ASF padding parser/data-flow hypothesis, then make a separately authorized lossless container-only diagnostic preserving016 video/audio payloads, timing, dimensions and true extradata. This isolates a shared container factor and costs less information/quality than another encode. If it repairs the native screenshot, slice4 was not sufficient to cause that failure. If it does not, retain the fixed016 baseline and revisit instrumented slice1 feasibility as a separate, explicitly scoped six-frame synthetic probe before any game-content re-encode.

## Scope and limitations
Read-only code/media inspection and a read-only GetSystemInfo call only. No synthetic encode was needed or run; no full encode, ISO, game launch, UI, HDD/EEPROM, save, system setting, installation, registry write, network upload or original-file mutation. Only work/nc_intro_slice_compatibility_001 was created/written. No denied action or uncertain external side effect occurred. The diagnostic source and generated evidence are local and not distributable game assets. Status: runtime defect OPEN; supported slice1 option NOT_ESTABLISHED; cause-confirmed repair NOT_CLAIMED.
