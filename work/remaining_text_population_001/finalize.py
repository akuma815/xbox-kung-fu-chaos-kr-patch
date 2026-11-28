import pathlib,json,re,hashlib,collections,struct
P=pathlib.Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos');O=P/'work/remaining_text_population_001';iv=json.loads((O/'disc_scope.json').read_text());rows=json.loads((O/'content_inventory.json').read_text());lit=json.loads((O/'new_fes_literals.json').read_text());s=json.loads((P/'work/analysis/text_population_survey_001.json').read_text());xb=json.loads((O/'xbe_strings.json').read_text())
# Source readers are decoded UTF8, not proposed replacement assets. Check source roundtrip of all plain readers.
checks=[]
with (P/s['source']['path']).open('rb') as f:
 for r in rows+json.loads((O/'effect_inventory.json').read_text()):
  name=r['path'].replace('/','__');p=O/'readers'/name
  if not p.exists():continue
  f.seek(r['iso_offset']);b=f.read(r['bytes']);txt=p.read_bytes().decode('utf8');enc=r['encoding'];restored=(b'\xff\xfe'+txt.encode('utf-16-le')) if enc=='utf-16-le' else txt.encode('ascii');assert restored==b,r['path'];checks.append(dict(path=r['path'],source_sha256=hashlib.sha256(b).hexdigest(),reader_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),byte_roundtrip=True))
(O/'reader_roundtrip.json').write_text(json.dumps(checks,indent=2))
# Compact complete source units for translation preparation, with exact original coordinates.
units=[]
for path in ['front_end_en.group/aitestcharacters.fes','front_end_en.group/testresults.fes','front_end_en.group/aitestdetails.fes','front_end_ja.group/devjam.fes','front_end_ja.group/japanwarn.fes','cdxmedia/cdx.inx']:
 r=next(x for x in rows if x['path']==path);units.append(dict(**r,source=(O/'readers'/path.replace('/','__')).read_bytes().decode('utf8')))
(O/'new_prose_source_units.json').write_text(json.dumps(units,ensure_ascii=False,indent=2),encoding='utf8')
# Precise pointer hints are candidate references, not disassembly reachability proof.
b=(P/'extracted/disc/default.xbe').read_bytes();u=lambda o:struct.unpack_from('<I',b,o)[0];secs=[struct.unpack_from('<9I',b,u(0x120)-u(0x104)+i*56) for i in range(u(0x11c))]
def va(o):
 for z in secs:
  if z[3]<=o<z[3]+z[4]:return z[1]+o-z[3]
hints=[]
for term in ['loadfail\\load_error_%s.png','d:\\cdx.xbe','testresults.fes','aitestresults.fes','Editing Room','<Cannot edit this>','front_end_%s.group','devjam.fes','japanwarn.fes']:
 off=b.find(term.encode()+b'\0');v=va(off) if off>=0 else None;hits=[]
 if v:
  needle=struct.pack('<I',v);hits=[dict(file_offset=m.start(),va=va(m.start())) for m in re.finditer(re.escape(needle),b)]
 hints.append(dict(text=term,file_offset=off if off>=0 else None,va=v,raw_pointer_matches=hits))
(O/'consumer_hints.json').write_text(json.dumps(hints,indent=2))
vis=[]
from PIL import Image
for f in O.glob('loadfail*.png'):
 e=next(e for e in iv if e['path'].replace('/','__')==f.name);im=Image.open(f);vis.append(dict(**e,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),format=im.format,mode=im.mode,width=im.width,height=im.height))
(O/'visual_inventory.json').write_text(json.dumps(vis,indent=2))
md='''# Remaining text population 001: source evidence, not whole-game closure

## Findings that affect localization

1. **Disc-error pixels**: loadfail/load_error_en.png is a separate 512×256 RGB PNG. Exact visible source: “There is a problem with the disc you are using.” / “It may be dirty or damaged.” German and French counterparts exist, also 512×256 RGB. This is not accounted for by strings.inf warning records. XBE file offset 0x2D5A50 / VA 0x2E46D0 stores loadfail\\load_error_%s.png; raw pointer uses at VA 0x177E31, 0x1A14DD, 0x1D0218. Static instructions at 0x1A14D7 push the language/global value, 0x1A14DC push this format, 0x1A14E2 call formatter 0x208428 and 0x1A14F5 call 0x177E60 with the resulting path. Actual error-screen rendering not executed.
2. **Filename language trap**: video/warning_en.wmv visually contains Japanese, not English. Exact visible text (line breaks): このゲームには / 暴力・ホラー、その他 / グロテスクな表現など / が含まれています。 Meaning: “This game contains violence, horror, and other grotesque depictions.” Do not infer content language from _en. front_end_ja.group contains exactly two FES: devjam.fes has SCREEN nextscreen=japanwarn.fes and VIDEO countdownscreen=japanwarn.fes; japanwarn.fes has SCREEN_TYPE_TRANSITION and VIDEO filename=video\\warning, 640×480, countdownscreen=attractmovie.fes. Thus the source-authored local chain is devjam → japanwarn → attractmovie. Selection/loading of front_end_ja and language fallback to the sole warning_en asset remain unresolved; there is no exact japanwarn.fes NUL string in the main XBE. No claim that English play shows it. ASF WMV2 video 640×480, 30.30 nominal fps; WMAv2 stereo 44.1kHz; container reports 6.54 seconds. Direct decode produces only 3 frames (~0.13 sec reported output), not 6.54 seconds of established display. First/third visually inspected, same message. A 1fps sampling attempt yielded zero frames; direct frame extraction succeeded. All logs and three original-derived frames retained.
3. **11 direct FES literals**: 8 labels P1 Character / P1 Difficulty through P4 Character / P4 Difficulty in aitestcharacters.fes; Play / AI Test / Main Menu in testresults.fes. They occupy text attributes and are not IDS keys. Eight TOGGLE labels bind PLAYER_n_CHARACTER/DIFFICULTY; screen nextscreen=testload.fes. Three OPTION labels lead to testload.fes, aitestdetails.fes (INITIALISE_LEVEL), and mainmenu.fes. aitestdetails leads to aitestcharacters; aitestfinalresults leads to testresults. XBE contains testresults and aitestresults names. This supports source-authored UI intent, not normal retail accessibility or literal-vs-lookup renderer behavior. Keep as candidates, not globally unused. Full screens and offsets in new_prose_source_units.json and new_fes_literals.json.
4. **CDX launcher text**: UTF-16LE BOM cdxmedia/cdx.inx has CallerTitle Kung Fu Chaos, DisplayName Mech Assault / NFL Fever 2003 / Blinx, and three descriptions: “Check out the MechAssault interactive demo.” / “Check out the NFL Fever 2003 interactive demo.” / “Check out the Blinx preview video.” Entire config retained. Demo actions target cdx/Mech_Assault/default.xbe and cdx/NFLFever2003/NFLFeverTrial.xbe; Video targets cdx/blinx/blinx.xmv. Main XBE stores d:\\cdx.xbe with pointer matches at VA 0x176B92 and 0x176BB6. Demo package scope requires human decision; not automatically excluded. CDX launcher executable strings and demo archives are not counted as translated/unused.

## Exact survey denominator reconciliation

| Population | Exact physical count | Evidence / disposition |
|---|---:|---|
| Prior root JAM group/level containers | 176 | 150 group + 26 level; 6,777 members |
| Prior FES / INF / TXT / ABC | 452 / 33 / 97 / 12 | Sum 594, not 595 |
| Extra heuristic WAV hit | 1 | global_common.group/hud_subtitleappear_01.wav; sound name, not text extraction |
| All prior candidates | 595 | Re-read and matched all prior SHA256s, including DE/FR and ABC/WAV, without adopting as prose |
| English/common plus Japanese FES read | 152 | 99 front_end_en + 51 global_en + 2 front_end_ja |
| English INF read | 11 | strings.inf + 9 biographies + credits; no extra INF in the 176-container metadata |
| JAM TXT read | 95 | Includes 52 level entity/collision members; 2 other-language TXT are retained in prior inventory, not forgotten |
| Root TXT read | 8 | attacks, levels, menus, objects, playersound, playlist, types, variety |
| Additional INI read | 3 | root log/random and global_common random |
| Other JAM BIN | 1 | dsstdfx.bin 24,936 bytes, binary/unresolved; not translated or declared nontext by resemblance |
| CDX INX | 1 | Full Unicode source reader |
| Additional stream archives | 70 | JAM1; 3,775 bounded metadata entries, all .wav names; payload audio not decoded |
| Effect script files | 31 | 1,235,115 bytes, complete ASCII reads, resource/particle/config structure |
| Main executable | 1 | 3,653,632 bytes matched existing original extraction |

The .streams metadata uses path-bearing WAV member names; the old strict root JAM parser rejected these names. The new metadata-only reader bounds every name, record and payload without extracting paths. All 70 archive member inventories are in stream_metadata.json. Audio speech/subtitles remain a separate unresolved localization population; .wav suffix does not prove no embedded text.

## Boundary, encoding, source integrity

content_inventory.json gives source ISO offset, size, SHA256, encoding for every new read unit. Source hash identity is inherited from the verified source survey (3056e92c978abe7a3473b1f4d2833f00437c689690c853487583d74f1c8680f2). This pass did not rehash the whole multi-gigabyte disc; every prior candidate payload was matched against that survey hash, and main XBE matched its existing original extraction. No source writes, build, GUI, game launch, personal saves or media were performed.

readers/ are complete decoded UTF8 source readers, not reinsertion assets. reader_roundtrip.json verifies reconstructing every decoded reader to exact original bytes (UTF16 BOM restored where applicable). FES attribute coordinates in quoted_attributes.json are original source coordinates; regex quoted values exclude newline-containing values, so this index alone is not a complete script parser. Entire source readers preserve missed syntax. Root and entity scripts predominantly use typed Objects/enum fields, quoted resource identifiers and comments. An independent quoted-text scan found only duplicated “Starting level” in random.ini, a configured log-pattern trigger, not established UI. No additional gameplay prose has been promoted from these scripts. Absence of quoted prose does not resolve unquoted, computed or alternate consumer text.

XBE scan is bounded to the whole main executable, ASCII and ASCII-range UTF16LE NUL terminated runs of 4+ characters. 10,685 pattern candidates; 286 contain a spaced-word heuristic. Most are library diagnostics, code coincidences, debug entity/action names. Interesting unresolved human-readable labels include Wooden Man, character/costume names, Editing Room, <Cannot edit this>, Titanic Deleted Scene, Higher Ground. xbe_strings.json preserves every candidate, including those not heuristic-selected. consumer_hints.json supplies exact offsets/VA/pointer candidates for priority labels. These are not added as translation units without consuming-code evidence. Non-ASCII UTF16, other encodings, compressed text, generated strings and interior suffix aliases are outside this detector.

## Remaining populations and next work

1. Connect direct FES text attribute consumer to literal/fallback semantics; trace actual entry to test/AI screens. Prepare translation candidates separately without silently activating debug screens.
2. Resolve load-error bitmap loading/rendering and language-selection branch; record image-text layout and preserve non-text pixels before any candidate editing.
3. Resolve front_end_ja selection and warning-video language fallback; choose whether this Japanese route is included before translating. Keep the exact original warning rather than inventing an English source.
4. Decide CDX launcher and bundled-demo scope explicitly. The 63 cdx files plus 5 cdxmedia files and root cdx.xbe remain listed; MechAssault text.mgf and NFL credits.txt are obvious unresolved separate text-bearing inputs if included. No full demo text denominator exists.
5. Trace the priority XBE labels to display/debug consumers, then expand extraction only where a real consumer supports it.
6. Graphics/audio/video: 88 TXD, 22 DDS, 1,210 DFF among root JAM members, 15 disc WMV, 3 loadfail PNG, stream/music speech and other images remain separate unresolved populations. Asset counts are not pixel-text counts. Existing title work and this warning/error inspection do not close all graphics text.

Primary 1,115 records (1,017 drafted + 98 retained), nine biographies and credits are separate established populations, not a denominator for everything above. Empty, unmatched or apparently debug records are never classified globally unused here. This inventory advances source discovery; it does not certify whole-game extraction or release completeness.
'''
(O/'REPORT.md').write_text(md,encoding='utf8');print('roundtrip readers',len(checks),'source units',len(units));print('root files',len(iv))
