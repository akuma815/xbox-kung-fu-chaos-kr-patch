# Remaining reward predicate trace

Source-only original-XBE analysis. No Korean drafting, game edits, UI, emulator, process, window, focus, input, save or settings actions. New files are isolated in this directory. No release/runtime claim.

## Reproduce

From project root:

- python -B work/remaining_reward_context_001/predicate_trace/generate.py --check
- python -B work/remaining_reward_context_001/predicate_trace/test_conditions.py --check

Both PASS. Default/check only read. --write is create-only. Original XBE SHA-256: ebdd732d77ee72058cbf69fbcc2b9426286e4a1f3a7c50a9fb19a1b5b8b95635.

predicate_evidence.json SHA-256: 1f9eb4ecb1343a1b9e0553e768742bad09658dc38e6e541ce4f4cbb4ff0f82b6.
condition_summary.json SHA-256: a5a4f9a3bc5da811e9d481bdef0922ac400ce5c7de0215e28aca19755d9911da.

The first is a full evidence artifact with 126 reward-table records, all 126 status registrations, exact code bytes/disassembly, real XBE section VA/raw mapping, 2,106 NC cases, 2,304 whole-series cases and 126 aggregate-boundary cases. The second has compact conditions for all 27 episodes, eight outfits, four rules, two options and category identities. Its 1,944 assertions independently test manually derived conditions against the bounded instruction interpreter. Calls to queue/grant/save are stubbed and all state is synthetic. This is not console execution. The whole XBE hash pins every analyzed byte; prior reports were used only for navigation and their relevant code was redecoded from source.

## Coordinates and shared conditions

Level and scene are zero-based. Scene 0 is MAIN, 1 CLOSING, 2 DELETED. Instruction-key table 0x35FD90 independently binds level 0 kungfu, 1 forest, 2 adventure, 3 titanic, 4 dinosaur, 5 scifi, 6 warehouse. Compact mapping retains numeric coordinates, avoiding display-name assumptions.

Caller 0x165BDE requires rating >=3 before 0x15FBE0. Current rating, actor, level and scene are passed separately. Individual grant helper 0x15F260 queues only when the individual lock byte is nonzero; the byte is cleared when the queued reward screen initializes at 0x145340. Thus grant_candidate means the actual call path, not completed presentation. Direct writes are distinguished explicitly.

## All 27 episode unlocks

Every ordinary NC route below requires current-scene rating 5 and accepts ANY actor. They do not require every level to have five stars. Each row gives episodes 1 / 2 / 3 as (level,scene):

- LAM: (0,0) / (3,2) / (0,2), rewards 57..59.
- NINJA: (1,1) / (5,1) / (0,1), rewards 60..62.
- CHOP: (5,0) / (3,0) / (4,2), rewards 63..65.
- LUCY: (2,0) / (3,1) / (5,2), rewards 69..71.
- CHIKI: (2,2) / (1,0) / (1,2), rewards 72..74.
- XUITAN: (4,0) / (2,1) / (4,1), rewards 78..80.
- SPANKY: all three at (6,2), rewards 66..68. Only 66 is queued. +0x6B/+0x6C clear directly at 0x160190/194.
- CAPTAIN: all three at (6,2), rewards 75..77. Only 75 is queued. +0x74/+0x75 clear directly at 0x1601B0/1B4.
- ANG_WU: all three on the miniseries-completion gate below, rewards 81..83. Only 81 is queued. +0x7A/+0x7B clear directly at 0x160413/416.

SPANKY/CAPTAIN/ANG_WU episode-1 reward records have kind 9 (whole-series heading); their companion records have kind 8. Do not misread the first record as granting only its first episode, or assume all three success messages are shown. Companion records 67/68/76/77/82/83 remain blocked for an assertion of individual normal-route success-message presentation. Their actual playable-state unlock is established by direct writes and the episode lock getter 0x15F600.

## Whole-series and category gates

NC episode routes clear global LOCK_GAME_VARIETY (+0x29) and the relevant actor LOCK_VARIETY_* category (+0x58..0x5F). For ordinary actors one unlocked episode opens the actor category; it does not mean every episode is unlocked. The full per-flag map and exact registration bytes are recorded.

0x160340 runs only when a newly completed miniseries episode makes all three actor completion bytes true (0x166422..0x16644E). It clears LOCK_GAME_BIO (+0x90), queues that actor BIO, and additionally outfits SPANKY 87 or CAPTAIN 90 for actors 3 or 6.

The Shao whole-series gate at 0x1603C1..0x160420 checks BIO status bytes for actors 0..7. Each must already be zero OR belong to the current actor, whose just-queued BIO has not yet cleared its byte. It does NOT check actor 8 BIO. When satisfied it clears LOCK_VARIETY_WU (+0x60) and episode 2/3, then queues 81. All 2,304 combinations of actor and the eight prior BIO locks are checked. In ordinary progression this represents finishing the eight other actors' miniseries, not requiring Shao's own locked miniseries first.

Final NC (6,2), rating 5 also directly clears LOCK_GAME_PAYOFF (+0x91), queues Shao playable-character 98 and actor-specific PAYOFF 39..47. It grants SPANKY/CAPTAIN series regardless of which actor was used.

## Outfits, combat rules and options

Six outfits require MAIN scene rating >=3 AS that actor:

- LAM: level 2; NINJA: 1; CHOP: 3; LUCY: 5; CHIKI: 4; XUITAN: 0.
- SPANKY and CAPTAIN: complete their own three-episode miniseries through the new-completion branch. Not an NC five-star requirement.

Four rules require MAIN rating >=4, any actor: KILLS at level 0; MOJO at 1; WOODEN_MAN at 2; POINTS at 3.

Film filters require MAIN level 4 rating >=4; speed requires MAIN level 5 rating >=4, any actor. Neither is an all-levels-five-star gate.

## Level unlocks

- MAIN level 2 (reward 4): NC numeric level 11, rating >=3; MAIN level 4 (reward 6): numeric level 12, rating >=3. Dispatcher ignores scene in these branches. Numeric training-level title/context must be joined separately.
- MAIN scifi (reward 7): (4,2), rating >=3.
- DELETED levels 0..5 (rewards 9..14): same level CLOSING scene 1, rating >=3.
- CLOSING levels 0..5 (rewards 16..21): same level MAIN scene 0, rating >=3.
- DELETED warehouse (reward 15): (6,0), rating 5. Captain himself is already granted there at >=4, so these thresholds differ.
- SURVIVAL3 (reward 23): (3,2), rating >=3.
- NC training reward 92: numeric level 10, rating >=3. Rewards 95/94/93: (0,2)/(1,2)/(2,2), rating >=3.
- Championship category reward 0 and playable SPANKY 96: (5,2), rating >=3.

Warehouse MAIN (reward 8) has a separate aggregate gate at 0x16022E: progression+0x7C must be zero and every one of 21 dword ratings +0x28 through +0x78 must be >=4. The max-rating setter 0x161490 binds these to three training slots plus 18 scenes of levels 0..5; +0x7C is warehouse MAIN's prior rating. Tests independently lower each slot to 0..5 and verify the boundary; a nonzero warehouse rating vetoes this path. This is all-four-star eligibility, not all-five-star episode granting.

## Narrow blocked level conditions

Rewards 2,3,22,5 are respectively reached in 0x15F8F0 for training numeric mode 1,2,7,10, when DL is nonzero and training lock offsets +0x84,+0x87,+0x86,+0x85 are already zero. The caller 0x167470 accepts virtual success at rules-vtable+0xCC OR state+0x255, passes state+0x254 as DL, and mode state+8 as ECX. Existing training context names 1 WOODEN_COMBO1, 2 TAUNT, 7 FAST_COUNTER, 10 WOODEN_COMBO2, but that source parser has not been newly byte-verified in this package. More importantly, the meaning and all setters of +0x254 and the active virtual success predicate remain untraced here. Therefore the four affected user-facing prerequisite statements are blocked rather than translated as a guessed star condition. No action was denied or awaiting approval; this is incomplete static interpretation.

## Source-prose conflict handling and limitations

The parent owns the independent exact source-text join. This package provides key-bound actual predicates for comparison and does not invent source quotations. Any source implying every NC level must be five-star before an individual ordinary episode, six MAIN outfits, combat rules or options unlock conflicts with the proved local conditions above. The separate all-five-star congratulatory notification must not substitute for these grant conditions. Its complete notification trigger is outside this bounded artifact.

No all-writers/global exclusivity claim is made. Alternative cheat functions visibly clear groups of flags (0x160450 and following); they are not ordinary grant prerequisites. Queue allocation/consumption failures, replay behavior beyond the inspected new-completion guard, save success/restart persistence and runtime UI presentation remain unverified.
