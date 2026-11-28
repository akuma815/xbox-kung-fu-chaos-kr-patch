# Isolated cheat test004: prepared, not launched

Only closed/frozen002 HDD, EEPROM and configuration were copied. Source002 HDD whole SHA256 matches3e7df4e53dcc0f6db5239269d2721e6562436b02d322b09a938b087601a14dea. ISO008 whole SHA256 matches91c008b970035fc2cedeb505d505b02d273c0603aac2d3b4a5c46d52c8c70b56. Seven protected baseline files match prior full hashes (six originals plus cache-excluded baseline). See prepared_inputs.json and protected_files_check.json.

004 has separate HDD, EEPROM, config, screenshots and temp paths. Native log paths will be assigned by its unexecuted launcher. Existing physical-controller port1 mapping and display settings were retained from002; auto-bind/background input were disabled and other ports explicitly blank. This static configuration does not establish current controller functionality.

No003 file was accessed during preparation. No further process polling, UI operation or launch occurred. Earlier process evidence found003 PID18424 still running. Its current game scene is not observed. No unlock code was entered and no unlock/save persistence claim is made.

One-step gate: parent must explicitly confirm003 is safely closed before any004 launch. Launcher also refuses if any xemu process remains. Do not close or kill user sessions automatically.

After launch, supported APIs still cannot hold L3 continuously. Human controller assistance will be needed for scoped unlock codes once the main menu and mapping are observed. Test one scoped code at a time, beginning with characters; never infer success before unlocked targets are directly observed.

## Authorized launch and controller handoff

Parent relayed the user's exact response "종료했어" and explicitly authorized continuation. The launcher checked no xemu processes existed, then launched only004 at2026-11-08T04:54:55.8096162Z, PID5964. Current returned window ID26086960. launch.json preserves arguments. No003 files were accessed.

Native F12 screenshot screenshots/xemu-2026-11-08-13-55-21.png shows an intro/movie card, not a main-menu state. Parent was promptly asked to coordinate controller Start to reach main menu. No cheat code has been entered and no unlock is claimed. Current supported Windows APIs do not support a persistent L3 hold or direct physical gamepad input. Once main menu is observed, first scoped code is continuous L3 plus B,A,LB,Down,Y,B,A,Left,Left,A,Down, then release L3. White=LB is default mapping from exact xemu source and copied config contains no White remap; actual physical mapping remains to be verified through input.

The004 emulator remains running for user-assisted input. Do not treat live004 HDD/EEPROM as frozen or read/copy them while it runs. Next step is a user main-menu report, followed by one native capture and coordination of the character code. No auto-close or reset is authorized by this handoff.

## Main menu directly observed

After parent relayed user "타이틀이야 진행해", read-only process inspection reconfirmed PID5964 with004/xemu.toml and current window26086960. Native screenshots/xemu-2026-11-08-13-56-49.png directly shows main menu, title 쿵푸 카오스,9% 해제, 닌자 챌린지 highlighted, Korean menu labels and description, visible padlock in championship/miniseries area, and no disconnected-controller overlay. Parent immediately received the single human-input request for continuous L3 character code. No Start/menu-entry input is required at this observed state. No cheat input or unlock success is claimed.004 remains running; awaiting user code-completion report before next capture.

## User-reported code application and limited direct result

Parent relayed exact user message "정상 반영됨". This is USER_REPORTED application success, not a captured character-unlock list. A minimal native F12 capture screenshots/xemu-2026-11-08-13-58-24.png shows main-menu progress12% 해제 versus9% in13-56-49. Championship is highlighted but still has a padlock and the Korean requirement: ‘최악의 근접 조우’에서 별3개를 획득하면 해제. The visible progress change is direct evidence; its complete causal scope is not instrumented. Character identities/selectability, all levels, miniseries, championship and save/restart persistence are not verified. Championship remains visibly locked.

No competing menu input, close, reset, replacement or live HDD/EEPROM read was performed. Parent received one next verification request: user enters 닌자 챌린지 character selection and highlights a previously locked character for a native capture.004 remains running awaiting that coordinated observation.
