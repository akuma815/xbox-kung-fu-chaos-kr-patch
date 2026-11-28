# Ending replay access review 001

## Result
The source supports replay of saved Battle Game Final Cuts with a Shao Ting Commentary audio control. It does not establish a viewer route to the specific Ninja Challenge Tomb Robber grade-4 outro. Do not recommend Final Cuts as a confirmed way to hear ang_outro_4star_advcs_01 or _02 with the original scene. No UI or playback was performed.

## Supported menu route, limited to saved Battle replays
Main Menu → Special Features → Final Cuts → select an existing saved Final Cut → Final Cut options → Start.
- extracted/jam/front_end_en/mainmenu.fes: Special Features points to specialfeatures.fes.
- specialfeatures.fes: Final Cuts points to specialfinalcutsmenu.fes.
- specialfinalcutsmenu.fes: FINALCUTLOAD, nextscreen finalcutoptions.fes.
- finalcutoptions.fes: nextscreen finalcutintro.fes; ReplayAngWuVolume is labeled by IDS_FINALCUT_VOLUME_DIRECTOR, whose exact source value is “Shao Ting Commentary”. This is a volume control, not proof of a specific recorded outro.
- extracted/jam/global_en/finalcutintro.fes: Start action and LOAD shellmode="SHELL_MODE_REPLAY" replay="true".

Source strings explicitly identify Battle Game as the recording source:
- IDS_FINALCUT_NONE: <0.9>\nYou do not have any Final Cuts\nsaved. Play a Battle Game, then\nselect Save Final Cut when done.
- IDS_FINALCUT_SUB_NONE: Make Fight Films In The Battle Game
- IDS_REPLAY_PAUSE_SUBTITLE_GO: Return To Basking In Glorious Playback Of Last Battle

Bounded search of all *.fes files immediately under extracted/jam/front_end_en and global_en found Save Final Cut routes in six Battle result files only: battlefinalresults, battlefinalresultsdel, battleresults, battleresultsdel, battleresultsdelsd, battleresultssd. All target finalcutsave.fes. Story result files storyresults, storyresultswin and storyresultsfinish provide retry, continue and quit/finish routes, with no save or watch option. Retry points to storyinitial.fes with STORY_TRY_AGAIN, so it is not a no-play replay route.

## Other feature distinction
Special Features also lists Island Scenes. Its route is payoffcharacter.fes with START_GAME_PAYOFF and LOCK_GAME_PAYOFF, then a character selector with per-character LOCK_PAYOFF entries and payoffload.fes. This is not evidence of a Tomb Robber stage-outro viewer. Trailer, Cast Bios, Credits and demo entries likewise provide no explicit target-grade replay route in the inspected menu.

## Exact target and limits
The existing ending_scene_context_review_001/REPORT.md maps Tomb Robber to adventure_closing_scene, slot 7, coordinates [2,1]. Grade 4 has two rotating scene-specific alternatives, preceded by a generic/specific selector; no current selector/counter/save state was read. Neither completion alone nor Final Cuts availability proves that the target is saved or that an outro survives replay. Source-menu evidence is static, not a runtime observation or an exhaustive disassembly of the replay subsystem. It provides a clear negative on recommending this menu as a verified solution, not proof that every hidden route is impossible.

No exact audiovisual target was obtained. A genuine previously recorded playthrough with matching stage, grade and audible line remains a valid no-additional-play route; public-video verification belongs to the separate search worker. Do not place extracted audio over unrelated footage.

## Boundaries and provenance
Read only the existing project source, menu files and context records. No UI, emulator, inputs, process control, current HDD/save reads, settings changes, game/media writes, network requests or downloads. Only this new evidence directory was created. No applicable AGENTS.md was present at the project root or checked ancestors G:\, G:\Downloads, G:\Downloads\Korean Traslate Project, and its Games directory. The Korean patch skill was read and applied. No manual is needed to supersede the direct revision-specific menu/string evidence; the existing manual audit was consulted only for provenance.