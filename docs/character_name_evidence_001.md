# Character name evidence 001

## Result and status

The target English source explicitly names the director/character **Shao Ting**, with the short player label **Ting**. `ANG_WU`, `WU`, and the `ang` biography filename are internal identifiers, not evidence for an on-screen name such as Ang Wu. Korean terminology remains unapproved.

`PLAYER_ANG_WU`, `IDS_PLAYER_ANG_WU_SHORT`, the bio header, the volume label and the playable-character unlock message agree. Source identity is resolved; Korean spelling approval and layout remain separate.

## Nine source names

| Internal token | Full source name | Short source label | Bio asset |
|---|---|---|---|
| LAM | Master Sho-Yu | Sho-Yu | specialcasttextlam.inf |
| NINJA | Ninja Fu Hiya | Ninja | specialcasttextnin.inf |
| CHOP | Chop & Styx | Chop | specialcasttextcho.inf |
| SPANKY | Candi Roll | Candi | specialcasttextspa.inf |
| LUCY | Lucy Cannon | Lucy | specialcasttextluc.inf |
| CHIKI | Monkey | Monkey | specialcasttextchi.inf |
| CAPTAIN | Captain Won Ton | Captain | specialcasttextcap.inf |
| XUITAN | Xui Tan Sour | Xui | specialcasttextxui.inf |
| ANG_WU | Shao Ting | Ting | specialcasttextang.inf |

All full names use `global_en:PLAYER_<token>` and short names use `global_en:IDS_PLAYER_<token>_SHORT`. Each matching bio header is at byte offset 0xD2 with `{t0}`. Names are exact source spellings, including Xui (not Xiu), Sho-Yu and Won Ton. The JSON records individual IDs, offsets and hashes. These are source display strings, not a claim of observed screen rendering.

## Director options and role

| Source key | Exact source value |
|---|---|
| IDS_ANG_WU_DIRECT_TITLE | Shao Ting Direction |
| IDS_ANG_WU_DIRECT_YES_SUB | You Want Shao Ting To Tell You What To Do? |
| IDS_ANG_WU_DIRECT_NO_SUB | You Want Shao Ting To Tell You What To Do? |
| IDS_SOUND_VOLUME_DIRECTOR | Shao Ting Volume |
| IDS_SOUND_SUBTITLE_DIRECTOR | Director Whisper Or Scream |
| IDS_FINALCUT_VOLUME_DIRECTOR | Shao Ting Commentary |
| IDS_FINALCUT_SUBTITLE_DIRECTOR | Director Whisper Or Scream |
| LOCK_CHARACTER_ANG_WU_S | Now You Can Play With Shao Ting Himself! Whee! |
| LOCK_BIO_WU | Finish Shao Ting's Miniseries To Unlock |
| LOCK_PAYOFF_WU | Finish Ninja Challenge As Shao Ting |
| IDS_INSTRUCT_NC_WAREHOUSE_DS | Shao Ting is displeased with your performance!\nHe wants to kill you and play your part himself!\nBeat him at his game and save the movie!\n\nScore 5 Stars to complete Ninja Challenge! |

The source distinguishes direction/instructions, volume and Final Cut commentary. Do not collapse these into a new generic function merely to avoid the name. `Director Whisper Or Scream` corroborates the director role. The unlock and warehouse instruction strings establish that the same named director can become a playable character and an opponent. No alias named Ang Wu is established.

## Bio relationships that affect naming

- `specialcasttextang.inf` rows 0x336 onward call his films Ting's movies. Rows 0x4C8–0x592 mention **Wu T'ing**, a seventh-century warrior-king inside one movie synopsis. That is not a declaration that Shao Ting is also called Wu T'ing or Ang Wu.
- `specialcasttextchi.inf` rows 0x63A–0x956 describe Monkey appearing on Ting's set and being written into his script. This supports a director/actor relationship, not an alternate name for Monkey. Do not replace the displayed name with a mythology-derived name without approval.
- `specialcasttextcho.inf` 0x10C gives two ages, 0x2B6 identifies son/dad possessions, and 0x30E onward describes Chop's acting career. Chop & Styx is a two-person name; the short display label is only Chop.
- `specialcasttextluc.inf` 0x670–0x6BA identifies Lieutenant Anita Stack as a role played by Lucy Cannon, not her replacement name.
- `specialcasttextspa.inf` 0x37E–0x400 identifies Tammy as Candi's film role.
- `specialcasttextxui.inf` 0x68A–0x6D6 identifies I-Fu Yu as a role played by Xui Tan. Xui and Xui Tan appear in her prose while Xui Tan Sour remains the full header/player name.
- `specialcasttextcap.inf` 0x2B6–0x452 explicitly describes Captain Won Ton starring as himself; Ton also appears in the synopsis.
- Master Sho-Yu and Ninja Fu Hiya biographies describe their acting histories. Do not promote names of their film roles, film titles, or internal tokens to character names.

## Bounded public-source check

Searched on 2026-11-07 using the exact queries recorded in the JSON. Xbox/Microsoft domain searches and Korean manual queries did not produce a verified applicable official Korean character name. **Unknown after bounded search does not mean no official Korean wording exists.** No Korean manual pages were obtained.

- [Game Chosun review, 2003-06-18](https://www.gamechosun.co.kr/webzine/article/view.php?from=articlelist&no=18046), lines 70–71: contemporary secondary press attests **샤오 팅**, as well as 루시 and 캔디 롤. It is not publisher approval. **샤오 팅** is a supported provisional candidate only.
- [YES24 Korean retail listing](https://www.yes24.com/product/goods/345656): search output describes partial manual localization. This warrants checking a legitimate Korean package insert if later available, but supplies no director-name decision.
- [English manual reproduction at ManualsLib](https://www.manualslib.com/manual/378781/Games-Microsoft-Xbox-Kung-Fu-Chaos.html): cover reads **A Shao Ting Film**, part X08-82223. Third-party hosting; English corroboration, not a Korean edition or target-revision match.
- Games Database PDF search hit could not be opened (404); not treated as verified manual evidence.

## Verification and next decision

Read all nine extracted English bios and selected global strings; verified their raw rows against extracted INF bytes and hashes as described in the JSON. No source, translation, ISO, game assets, UI, emulator or aggregate tests were changed. Only this report and its analysis JSON were written.

Naming context is sufficient to reject ANG_WU-based display naming. Keep the affected name-bearing units pending Korean terminology approval. Human approval should specify full **Shao Ting** and short **Ting** renderings and their applicability before merging those units. No wording has been approved here. Biography controls/logical boundaries, pronunciation and rendered layout were not verified.
