# Disposable test storage: prerequisites only

No HDD or EEPROM was opened, created, copied, downloaded or inspected in this phase.

A future diagnostic needs a separately approved disposable Xbox-compatible HDD and test EEPROM, with verified boot/locking compatibility and a private configuration. Acceptable provenance candidates are:

- A freshly created, correctly formatted empty test HDD and independently generated test EEPROM using a verified supported procedure.
- A user-supplied expendable pair with documented clean provenance, no personal saves and permission for test writes.
- A genuinely blank image from a verified legitimate distribution, plus a separately established test EEPROM procedure. No source or download is selected here.

Before use, verify the actual files, paths, hashes, format, backing chain and absence of aliases/hard links to protected storage. A snapshot/overlay still reads its backing image and cannot make a forbidden original or active HDD permissible. Historical cache-cleaned clones are not automatically clean or disposable.

The original/active HDD, their backups, existing user EEPROM and save-state files are not sources for this preparation. No claim is made that an empty raw disk boots, that xemu automatically creates a suitable HDD/EEPROM pair, or that changing only the configuration filename isolates every writable path.

Creation, download, validation and actual runtime use are separate future work. This document requests none of those actions.
