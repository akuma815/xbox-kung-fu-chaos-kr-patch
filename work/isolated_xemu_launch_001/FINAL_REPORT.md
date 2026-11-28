# Isolated xemu launch preparation 001

Status: FILE PREPARATION ONLY. No xemu launch, process lookup, Win32 process/TCP query, socket connection/bind, UI, audio, or input operation occurred. No installed/user HDD, EEPROM, save-state or H:\xemu-win-release\xemu.toml was read, hashed or copied.

## Concrete preparation

Instance directory: G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos\work\isolated_xemu_launch_001\instance

- xemu.exe: dedicated copy of installed 0.8.136, SHA256 7da537938ea2ac09f894186ba793c9ae51dff37c95903b0002273b8d363818b7.
- xemu.toml: new authored private configuration next to the copied executable.
- hdd.qcow2: standalone writable copy of final dashboard-free derivative, SHA256 032f72e600775f4e85f77624f72e268c6bd409766b373fe1811421ba15f0032d.
- eeprom.bin: dedicated writable synthetic R1 copy, SHA256 05afc9b0f2c1b3fa98eb0e9921bf8ca6fe7bce46be6733ef2ec352143fd94f62.
- selected017.iso: byte-verified separate read-only file, SHA256 36322b618b5092e8d2a2d6e91b53259589e75f9fe2134720218cca621f6342e4. Current selected source unchanged; ISO018 neither selected nor run.
- bios.bin and mcpx.bin: read-only local copies of recorded trusted installed inputs. Source provenance and hashes are in PREPARED_ASSETS.json and work/local_runtime_iso008_001/prepare.py. No firmware download or cloud transfer.
- xemu.log, stdout.log, stderr.log, screenshots/, games/, potential shaders/ and shader_cache_list remain private to this directory. App shader cache is disabled; ordinary OS/driver caches are not promised to be nonexistent.

All existing dedicated input files and their ancestors passed reparse checking. Input file link counts are one; device/file identities are distinct. HDD header has no backing reference and zero snapshots. The source derivative and synthetic reference stay outside the runtime configuration. Source pair static validation does not prove actual boot or drive-locking compatibility.

## Exact source boundary

SOURCE_PINS.json identifies newly retained upstream source at commit fc24584ce88f0915ad7f04775bb7712c2e3f49ee; these are text only and were not compiled or executed.

- ui/xemu-settings.cc lines 51-91: xemu.toml beside SDL executable base enables portable mode. This is why a copied executable and its adjacent config are both required. Merely passing -config_path or setting guessed environment variables would not establish base-path isolation. Lines 94-117 establish config/default EEPROM location; lines 209-214 write the chosen config.
- ui/xemu.c lines 1281-1300: app log fallback writes xemu.log relative to CWD. Controller sets CWD to the private instance and separately redirects stdout/stderr to new private files. Lines 1314 onward consume explicit -config_path before load.
- ui/xemu-snapshots.c lines 156-158: snapshot metadata opens the configured HDD; save-state functions use its block backend. No external snapshot file is supplied, shortcut names are empty, and no snapshot action is in controller scope.
- hw/xbox/nv2a/pgraph/gl/shaders.c lines 256-265, 365-369: app shader paths use private settings base; cache_shaders=false disables disk writeback at lines 281-285. Renderer is explicitly OPENGL, not an unverified headless/null renderer.
- hw/xbox/mcpx/apu/monitor.c lines 76-80: volume_limit is clamped/exponentiated then supplied to SDL_SetAudioStreamGain before sample queueing. volume_limit=0 means zero guest-stream gain, not absence of audio-device initialization or OS error sounds.
- Existing exact v0.8.136_config_spec.yml and v0.8.136_xemu-input.c in offscreen_capture_support_001 establish auto_bind=false, empty bindings, background_input_capture=false, allow_vibration=false, net.enable=false, fullscreen_on_startup=false, setup_nvidia_profile=false. No user input or navigation is requested.

PE_IMPORTS.json was produced by parsing bytes only. Its static imports are Windows system/API-set DLLs, not a separate SDL or compiler-runtime DLL bundle. The installed directory has no additional bundled DLL dependency. Dynamic graphics/audio drivers still require a future actual launch; this is not a graphics readiness PASS.

## Future controller and next bounded action

owner_controller.py import is inert. The default command only prints READINESS.json; any CLI argument is rejected. No live CLI or approval JSON is fabricated. validate_files_before_launch() is file-only and passed. It hashes the exact prepared inputs and rejects reparse/hardlink/backing/snapshot changes or evidence that this instance has already been used.

The future run_once callback is a trusted operator authority boundary, not a user-editable boolean approval. It must verify the actual current task scope and independently reviewed final preparation and return the real message reference/transcript digest and approval/storage/preparation record references. A callback returning invented references does not authorize anything. READINESS.json retains blockers until independent review and parent scope coordination are complete.

Then, and only then, the controller may launch exactly:
[dedicated xemu.exe, '-config_path', dedicated xemu.toml, '-gdb', 'tcp:127.0.0.1:43217']

It keeps the original subprocess.Popen, checks its retained handle identity, waits one fixed second without polling/searching ports, binds an internal 60-second ticket to current valid scope, and invokes one DiscoveryAttempt. The existing concrete adapter owns all listener/peer checks. Only qSupported and the two XML descriptions are allowed. No ?, D, guest reads/writes, breakpoint, monitor, detach, resume, navigation or retry is added. Actual bytes, ticket, identity, event/exception chains and cleanup state go to a unique local runtime record.

Connection can pause the VM. Transport closure does not restore it. Finally, the controller checks the original retained handle identity, terminates only its own disposable process if still alive, waits up to five seconds, then closes the original handle only after observed exit. If identity cannot be verified or termination/wait fails, it records cleanup as uncertain and does not fall back to PID lookup or broader termination. Forced termination can leave this disposable HDD dirty; it is never adopted as a baseline or reopened on retry. A failed spawn with no returned handle is explicitly recorded as uncertain when the creation was attempted.

Limits are cooperative (adapter normally 15 seconds, bounded I/O, one-second startup grace, five-second cleanup wait). Windows calls and host stalls have no hard preemption guarantee. This is one bounded discovery attempt, not an absolute wall-clock watchdog or full runtime verification.

## Parent coordination needed

A real SDL/OpenGL window is expected and could take focus or show a dialog. Hidden process flags are not used or claimed to make xemu headless. Xbox bindings and automatic controller binding are disabled, but focused GUI input is not globally suppressed. Source-grounded guest volume is zero; no complete audio, input, GPU contention or OS-dialog noninterference guarantee exists.

Next action after independent review and applicable user scope: one short local dedicated launch, one loopback discovery that may pause the VM, transport closure, and verified-handle termination of only that disposable instance. The actual installed/current user process and active save remain untouched. No new per-port/PID user consent requirement is introduced; approval follows material runtime scope and risk.

## Independent-review fixes, revision 002

Prior controller, readiness, report and freeze are preserved under history/pre_review_001. The preceding freeze digest is 0ba7907fbd546f2db1f772873c2d2f90efa195689e0f991b9a52665c234c312a.

Two narrow controller changes were made without changing configuration or runtime scope. Record persistence is now best-effort: failures are appended to the in-memory returned record and do not prevent verified original-handle termination/wait/closure. If all writes fail, evidence exists only in the returned record and must not be described as durably saved. Before loading either discovery module, the controller rejects any existing sys.modules entry for either name, even if it claims the pinned path. It then executes exact bytes hashed against the frozen manifest through explicit module objects, avoiding import-search/cache substitution. Use a fresh interpreter for a future authorized attempt; this is not permission to repeat an instance.

REVIEW_FIX_TESTS.json records focused offline regressions: the actual cleanup AST using fake process/handle/API objects still terminates, waits and closes with three synthetic disk write failures; both cached names are rejected for foreign objects and same-path claims. No production process/API/socket was invoked. Static checks confirm removal of import search and explicit just-hashed-byte loading. Original adapter protocol tests were not duplicated.
