# Independent final preparation003 budget binding

2026-11-10. PASS_ENTRY_PREPARATION_BINDING. File-only review; no actual runtime performed by reviewer.

Final preparation freeze8d58164d592b493c457b634ca11ee0061b427daa5c3a3c8747333d23bd6a1392 binds implementation003 freeze734d7fb8a639c8a5fb94294f501587fecdf5fe73af70dd4ff9aa15aefaa19bb4 and code reviewfd9c73ae50fb4e9b2d4cfac4541058780ac744d3deb9e6e26ef9693d62f66ed6. Exact copied runtime/input-pin files verified. The unchanged -accel tcg -S, entry protocol, ownership and original-handle cleanup stay in scope.

The new activation intent and runner require total launch budget90 seconds, probe maximum65 seconds and shared active cutoff launch+80; the reviewed code handles startup+15, close toward+82 and cleanup wait at most5 within the remaining total. This is a cooperative budget, not OS-call preemption. Existing user scope is narrowed, not expanded; this review adds no user approval requirement.

The same seven still-unused001 private inputs were file-validated again, including full hashes, file identities/attributes, config paths and fresh QCOW properties. No used prior HDD/EEPROM/config/save was read. Original001, preparation002 and current003 markers/runtime outputs were absent at review completion. Exclusive original001/current003 markers remain ahead of controller invocation, preventing reuse through an old preparation.

The added run_authorized_once.py is inert on import and absent/incorrect explicit flag/hash. It checks the trusted final review hash, preparation freeze, activation bytes, pinned CURRENT_AUTHORIZATION.json and exact budget/path/port/startup scope before entering activation. Its approved question/answer transcript digest is internally consistent with the parent-provided message ID. Current conversation authenticity and absence of later withdrawal remain the parent/assigned runtime worker's responsibility; a saved file alone is not independent proof of current user authority. The parent/worker reported that current verification was done. The reviewer did not invoke the runner with a valid --run-once plus review hash.

Six focused preparation groups passed. Independent runner import/default/missing-flag/invalid-hash paths were inert. File-only validate_preparation passed for the final review binding and rehashed the seven assets. No full protocol re-review or actual OS/process/socket operation was done. Earlier001/002 code and reviews remain preserved.

No remaining narrow code/preparation/budget binding blocker found. The assigned runtime worker alone handles any separately directed actual one-shot observation. This PASS neither executes that observation nor claims runtime success, EN asset reachability or a hard90-second OS guarantee.

Activation binding: REVIEW_BINDING.json
SHA256: a148c0e3a9031de4003b9aa9df07b656c10de2dfafb405f9525f33dbdf3b06d9

activate.py SHA256:597c414959c50513899ca85e53b7e00f5d257c015fde67d0f41b96368d8e34ad
