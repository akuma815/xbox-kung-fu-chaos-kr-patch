# Entry trap startup addendum

2026-11-10. Source-only follow-up; no execution or argv changes.
Pinned commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee.

## Finding

Explicit -S is supported by the pinned xemu startup and is preferable for the proposed entry probe. Without it, the approximately 1.3-second listener wait observed in trial003 permits natural guest execution before attach, so entry may already have passed. -S prevents normal automatic CPU start before the owned entry trap is installed. This is a source-supported preparation requirement, not a claim tested on the installed executable.

Exact anchors:

- system/vl.c:3104-3117 preserves supplied command-line arguments when assembling xemu's QEMU arguments.
- system/vl.c:3433-3435 handles QEMU_OPTION_S with autostart=0.
- system/vl.c:2878-2906 finishes machine creation, handles explicitly selected snapshot/migration paths, and calls qmp_cont only in the normal branch when autostart is true.
- system/vl.c:4120 initializes displays after this startup path; it does not call cont there.
- ui/xemu.c:1202-1205 calls qemu_init followed by qemu_main_loop. Its display_early_init:1089-1097 initializes the HUD; display_init:1107 onward installs display listeners. Neither path calls vm_start/qmp_cont.
- ui/xui/main.cc:131-160 initializes monitor, UI/render context/style/update check/menu state, without a resume call. HUD update:192 onward handles input and menus rather than automatically starting a paused VM.
- ui/xui/actions.cc:70-77 resumes in ActionTogglePause only when that explicit action is invoked. ui/xui/menubar.cc:54-56 calls it after the pause keyboard shortcut; :95 calls it after Pause/Resume menu selection. These are intervention paths to exclude, not automatic initialization.
- ui/xemu-monitor.c initializes a monitor channel without issuing a resume command. ui/xemu-input.c and ui/xui/input-manager.cc contain no vm_start/qmp_cont/autostart/resume call.

Seven additional official UI source files and hashes are recorded in startup_source_retrieval.json. Existing system/vl.c remains pinned by source_retrieval.json. This is a targeted normal-startup/UI path review, not a claim that every possible UI action, external monitor, snapshot/migration configuration or third-party input source can never resume the VM.

## Smallest prospective preparation change

For the reviewed future entry_identity_probe_001 invocation, propose explicit -S alongside explicit -accel tcg and the already reviewed listener/isolated configuration. Do not change an existing frozen or currently approved invocation silently. Preserve the same finite process-ready wait and one owned connection. Install the source-bound entry host trap while initial execution is stopped, then use the already reviewed exact c as the first intentional guest execution. Do not add a pre-attach sleep, UI navigation, monitor cont, snapshot restore, migration, or other automatic resume path.

-S does not promise a new unsolicited RSP stop packet, nor is it a boot success test. With the normal no-input/no-snapshot/no-migration path, the source establishes why the entry instruction cannot have run merely during listener startup; the first future runtime result still must establish actual entry T05/EIP and all 96 identity bytes. If the installed build behaves differently, startup/control outcome is unresolved and the owned cleanup policy applies. No settings, argv, new instance, process, socket, or live UI were touched by this addendum.
