# VIDEO subtitle path 001: native timed-overlay candidate

## Result
A native overlay is technically plausible without re-encoding nc_intro. The existing VIDEO object has a concrete movie draw/update call, a native 64-bit elapsed-time calculation used to schedule decoded pictures, completion state and teardown. Existing menu/HUD subtitle consumers both reach the shared INF text factory and FONT_SIMPLE, but neither is shown to synchronize with this movie. This is a source-only engineering finding, not working Korean subtitles or a patch-ready hook.

The least-complex candidate is a small nc_intro-only cue controller owned by the VIDEO instance, using the movie's own start baseline and the existing text renderer after the movie draw. Do not introduce a separate video decoder, guessed 6.486-second offset, or general speech subsystem for this first clip. Whether this is cheaper than re-encoding in total remains conditional on one authorized runtime alignment/layout test.

## Identity and reproduction
Original extracted default.xbe SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.
ISO009 default.xbe slice: offset 91541504, size 3653632; SHA-256 1cea620c68836001d3d193f41085fc6ba8186cd2cd7852a9ccf585b11442f4ce. Applying every 009 expected-write record inside this XBE extent to the original reproduces the entire slice exactly. This verifies the XBE comparison, not a fresh full-ISO hash or runtime verification.

All 26 captured code ranges are byte-identical in original and 009. evidence.json records each VA, source file offset, bytes, SHA-256 and complete instruction decoding, plus both widget vtables, exact FES/style hashes and source style blocks. No XBE extraction copy was written. Original source hash was checked again after collection.

From project root: python -B work/video_subtitle_path_001/collect.py --check
The script checks existing evidence byte-for-byte and does not rewrite it. trace.py supports bounded disassembly by hexadecimal start/end addresses. find.py, hud.py and lifecycle.py are exploratory read-only helpers; the collector, not arbitrary-start exploratory disassembly, is the authoritative instruction evidence. No new packages were installed; existing Capstone 5.0.7 was used.

## One connected VIDEO path
1. storydemo.fes declares filename video\nc_intro, 640x360 display, character volume, 0.3-second black entrance/exit fades, countdownscreen storycharacter.fes, plus an active OPTION with the same destination. Its screen buttons are A/B. This declares skip/return intent, not the fully traced controller-input behavior.
2. VIDEO dispatch at 0x14D42D compares the exact literal at VA 0x2EB5B8, allocates 0x114 bytes and calls constructor 0x139CB0. The first other occurrence of VIDEO at 0x2EB338 has no literal pointer reference and was not mistaken for this dispatch. The constructor installs vtable 0x2EEBA8; slots +4/+8/+0xC/+0x10/+0x28 are init 0x139DE0, draw 0x13A0D0, attributes 0x13A140, transition update 0x13A2B0 and completion predicate 0x139AA0.
3. Attributes delegate to countdown parsing 0x139BF0. countdownscreen is copied into widget +0x8C. filename is copied to +0xCC; charactervolume=true sets +0x110. Init allocates movie object 0x250 bytes, stores it at VIDEO +0xEC and invokes 0x1D0140. The character flag selects which existing volume setting the movie uses, not a subtitle mode.
4. 0x1D0140 constructs %s%s_%s.wmv using the requested stem and language globals, tries another language global then fallback literal at 0x2E482C. Do not equate those globals to a specific active language without observing selection. It creates the decoder through 0x285E81 and queries its interfaces. The 64-bit decoder metadata subtraction at 0x1D026D is stored at movie +0x60, but the captured playback comparator does not use it as the current time.
5. Init pauses the audio stream through 0x24F819(1), sets movie +0x70=1, clears start baseline +0x68/+0x6C and next-picture timestamp +0x80/+0x84, builds three texture buffers, and calls decoder step 0x1D0950.
6. VIDEO draw 0x13A0D0 calls movie draw/update 0x1D06E0 at 0x13A0F5. It marks VIDEO +0xF4=1 when that call returns false, then draws existing fade/effect objects and restores a rendering setting. A candidate overlay insertion point is after movie return and before the existing fade/effect passes, preserving cinematic fade order. This is not an ABI-safe hook design yet.

## Clock, pictures and finish
0x1D06E0 obtains a 64-bit value via 0x24F663, subtracts movie +0x68/+0x6C, and compares the elapsed value against movie +0x80/+0x84 at 0x1D07AF..0x1D07CB. Thus the comparator is tied to the movie's native baseline, not FES entrance delay or the general UI countdown.

Important correction to the tempting interpretation: although 0x24F663 is passed a pointer from the sound manager, tracing through 0x24E8C7 shows the call ends at kernel import [0x2D2D0C], on-disk ordinal 128 (0x80000080), and the audio-object argument is ignored. This is not evidence of an audio sample-position playhead. This pass records the exact import and call rather than relying on a guessed API label or clock unit.

At first picture upload, 0x1D08C0 sees +0x70, clears it, releases audio pause through 0x24F819(0), then samples that same time source into the start baseline at 0x1D0939. Subsequent due frames copy pixels, select the texture and draw. The prior texture is also drawn while no new frame is due. Decoder step 0x1D0950 calls decoder virtual +0x2C with audio/video output packet descriptors. When video output byte count is nonzero it stores the returned 64-bit timestamp into +0x80/+0x84 at 0x1D0A90..0x1D0A9E. That field describes the decoded next picture scheduling boundary, not a continuously progressing caption clock.

The decoder step returns 1 on several terminal paths, including return-code 1 and other nonzero/non-0x8000000A outcomes. The movie draw returns false on that result; VIDEO marks +0xF4. Do not label every terminal path clean EOF. Completion predicate 0x139AA0 checks +0xF4==1. Generic screen transition 0x14C940 invokes widget vtable +0x28 and, on the branch with no alternate +0xAC string, copies +0x8C into the screen destination, then initiates transition. The complete call-site/actual input-to-skip dispatch and relative destruction timing remain untraced.

VIDEO destructor 0x139D50 destroys effect objects, calls movie teardown 0x1D0590, unlinks/frees the movie and destroys any base text object. Movie teardown releases textures, decoder, audio stream and buffer. A future caption object must be cleared/freed on this ownership boundary and on exit/skip, not merely at a last cue timestamp. Ensure it does not outlive the movie on return/re-entry.

## Existing subtitle paths are different
Menu SUBTITLE dispatch at 0x14E0CF allocates its own 0x84-byte widget, stored at screen +0x68. In screen selection update 0x14F6F0..0x14F834, option/selection getter virtual +0x24 supplies a resource key to setter 0x140B50. Setter calls INF factory 0x137FD0 with style 3, lays out via 0x1375E0, and draw 0x140A00 calls 0x136F60. Source STYLE_SUBTITLE uses FONT_SIMPLE at scale 0.8. This is selection help, not established speech timing. Null key does not clear the old object in this setter, so reusing it blindly for caption gaps is unsafe.

HUD subtitle request 0x16FFE0 validates a resource key via 0x136A20, queues it at HUD object +0x14 and changes state if another line is active. Update 0x170040 accumulates general game-time delta [time manager+0x38], handles active/fading states, creates a text object with style 4 at 0x1700F3, lays it out, and later destroys the object on fade completion. Source STYLE_HUD_SUBTITLE is FONT_SIMPLE at scale 0.9. It also triggers an appearance-sound request. This path does not consume the VIDEO object's clock or decoder in the captured routine. A speech-event link, the writer that initiates its end/fade state, and CStateAngWooSpeech integration are not established by this bounded trace.

Style names are explicitly mapped to numeric 3/4 at 0x1383B6/0x1383D3; style loading stores them in manager slots +0x78/+0x7C. Shared INF factory 0x137FD0 first resolves a key with 0x136A20 and constructs a text object from the selected style. Both candidates therefore offer existing text infrastructure. 009 preserves these call paths. That does not prove every new Korean syllable is mapped to FONT_SIMPLE or resident during movie playback, nor that all text rendering is safe over movie textures. Reuse the project's reviewed encoding/font pipeline; never insert raw UTF-8 or assume existing atlas coverage.

## Proposed minimum next experiment, not implemented
Use one reviewed short cue and an nc_intro-only controller. Resolve/create a FONT_SIMPLE text object through the normal INF path, lay it out to the measured safe area, select it by elapsed native movie time, and draw after the movie plane. Preserve all movie/audio bytes. Build a deliberate no-cue state rather than calling the menu setter with null. Clear on exit, skip, error, destruction and re-entry. Do not piggyback on the game's global HUD subtitle queue, which adds timing/lifetime/sound dependencies absent from the VIDEO owner.

Before any code patch, settle hook ABI, replay of displaced instructions, owned storage, live registers/FPU state, renderer state preservation and font/text lifetime. The described seam is a candidate address range, not spare space or permission to write it.

An authorized isolated runtime observation must distinguish:
- Clock units and actual relationship to decoded audio/media PTS at first sound, a middle cue and the final spoken words. The offline PCM/media map is piecewise; blindly subtracting ASF preroll or aligning to first visible picture is not valid.
- Whether the game continues drawing/updating through the black late-dialogue tail. Offline evidence is 546 emitted pictures ending black at 18.184 s, skip packets through 22.954 s, valid audio ending about 23.080 s and nominal ASF 26.199 s. None alone defines the actual movie transition time.
- Decoder stalls, time discontinuities, early skip, natural end and immediate re-entry, including cleanup before the next screen and no stale cue.
- Text visibility/draw order, font residency, full Korean glyph coverage and 640x368 source -> 640x360 display safe area with fades. Test one/two lines and exact final cue wording before scaling.

No need for more equivalent static scans before that discriminating observation. A failure of font residency or clock alignment would change the design; lack of present proof is not impossibility.

## Boundaries and remaining blockers
All work is confined to this new directory. No game code patch, product build, source/media edit, title/output edit, emulator, UI, playback, live HDD, EEPROM, upload or installation occurred. Paused title outputs were not opened or modified. Read-only source/009 XBE bytes and existing text reports were used. No user approval of transcript, Korean wording or visuals is implied.

This deliverable is complete as a static feasibility trace. Working subtitles remain blocked by reviewed transcript/cue content and separately authorized runtime/implementation work, not by a demonstrated technical impossibility. No denied action or uncertain external side effect occurred. An initial UTF-8 report-read issue in the collector was corrected before creating evidence; all final byte-range assertions pass.
