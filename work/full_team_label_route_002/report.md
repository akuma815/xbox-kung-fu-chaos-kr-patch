# Full team label route 002: exact director groups resolve to audio

## Result

The six exact team prefixes from the prior result/state-transition trace resolve to 19 RIFF/WAVE audio members in the original English front_end_en.streams archive. This is new asset-ownership evidence, not another key-literal scan. Four IDS_PLAYER_TEAM_*_FULL entries remain unresolved; zero styles/fonts or routes are promoted.

The branch now has a concrete audio consumer and a finite metadata boundary. Repeating this branch's prefix/member scan would be equivalent evidence, so it stops here.

## Group ownership

The archive is read directly from original disc offset 189884416, size 7598080. It has JAM1 metadata with 163 file records and 37 variable-length group records. Only the six exact requested prefixes and their 19 members are inspected in depth. The full archive slice is hashed in evidence.json; the whole ISO was not rehashed in this pass.

0x194A20 computes the prefix hash as accumulator*129 + signed character; all these path bytes are ASCII. 0x194D20 searches loaded container group records by that hash, returning both the group record and owning container. The raw on-disc group entries reproduce those hashes and exactly enumerate the matching file records:

- status/red: 3 audio members (tm2_01..03).
- status/green: 2 audio members (tm1_01..02).
- status/blue: 3 audio members (tm4_01..03).
- status/yellow: 3 audio members (tm3_01..03).
- bat_result/team: 4 audio members (tm1..4).
- champ_result/team: 4 audio members (tm1..4).

All prefixes above start with front_end\\director\\. The differing color/tm numbering is preserved, not renamed. The group lookup and raw group table agree, but this is still conditional on the original English archive being loaded and not overridden.

## Selection and consumer

0xB4C70 calls 0x1A2250 with the exact group path. 0x1A2250 calls group lookup 0x194D20, advances the game's random state, takes modulo group member count, indexes the owning container's 0x1C-byte member table, and copies the chosen filename after the prefix while removing the .wav extension. For the bat_result/team and champ_result/team group this is random member selection, not an indexed full localized team-name lookup.

The basename goes into the argument record for 0x1A6B50. That routine calls 0x1A7CA0, which hashes the basename and searches the manager's loaded sound list at +0x1744 by record+0x118. If absent, it returns null rather than looking up an INF string. The successful path creates an object through 0x1A9420 and configures it via 0x1A2A30; the latter explicitly handles wave format 0x69, stores the supplied format/duration record and allocates streaming storage. Constructor vtable 0x2DB78C virtual +0x30 resolves to 0x1A3E10, a float load from object+0x90. This is the duration value consumed by the prior result-state transition, not an untraced text-producing callback.

0x1A6B50 wraps the stream object with 0x1A3A20, storing the stream at handle+0x14. That is why 0xB4C70 and the result state subsequently call handle+0x14's virtual +0x30. These exact object/slot bindings reject the apparent full-name callback at this boundary.

## Embedded metadata and remaining boundary

Every one of the 19 members has a fully bounded RIFF size and exactly three chunks: fmt, data, spch. Each fmt specifies format 0x69, mono, 22050 Hz. Each spch payload begins with a count followed by exactly count four-byte records. evidence.json retains every non-audio chunk byte, its extent, and hashes for each data payload and complete member. No WAV files were copied or played.

The spch records are binary metadata whose semantics are not established here. Do not call them subtitles, localized keys or phonemes based on the tag. Their parser/registration and any shared callbacks consuming them remain an explicit boundary. The captured standalone WAV reader 0x1A2310 validates RIFF/WAVE, seeks fmt and data and returns format/data coordinates, but it is not a proof that all loaders ignore spch. The loaded sound-list registration feeding 0x1A7CA0 is also not exhaustively traced.

There is consequently no new actual key producer for IDS_PLAYER_TEAM_*_FULL. The exact supposed callback +0x30 is now a proved duration getter. An audio or subtitle subsystem elsewhere could still expose text; this evidence neither proves that nor proves global nonuse.

## Stop and next distinguishing evidence

Stop this director-prefix branch. Any further static pass must identify the actual consumer of the spch records or the loaded-sound registration feeding manager+0x1744, then show a real localization call or rule one out within that specific consumer. Merely finding more WAVs, result team paths or numeric text would not strengthen the full-name question. Alternatively, an authorized later runtime observation can capture INF keys and raw text objects during team results, as specified in route001; no runtime work was performed here.

## Verify and preservation

Run python -B work/full_team_label_route_002/analyze.py from the project root. It recomputes the evidence, validates six hash/name ownership joins, exact group member sets, every selected RIFF chunk boundary/count, constructor/vtable evidence and eleven gap-free instruction ranges. A changed group prefix is rejected by the hash/name ownership condition. Reproduction passes.

full_team_label_route_001 files are read and hashed but unchanged. Only this new _002 directory was written. No Korean wording, selection, canonical audit/catalog, build, font, ISO, UI, emulator, live HDD, EEPROM, title movie or external upload changed.
