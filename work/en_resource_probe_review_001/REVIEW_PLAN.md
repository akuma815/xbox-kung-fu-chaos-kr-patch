# Independent EN observer review plan

Status: source requirements reviewed; producer implementation not yet frozen or certified. File-only. No emulator/process control, network, UI, input/audio, HDD/EEPROM/save/config access, activation binding, or product build.

## Minimum review matrix

- Source-bound exact PCs and pre-instruction phases: reader 0x1F5592 before ADD ESP,12; dictionary 0x1947E9 before descriptor dictionary assignment.
- Sparse live slots: P+0x2C=0x1947E9 and P+0x68=0x17520A first; P+4=P+0x20; stream P and size P+8; only successful reader reads P+0x20. Dictionary C=P+0x30, C+0x38 same outer return. Checked arithmetic; 24+4 bytes.
- Exact negotiated 344-byte/50-register layout, not selected-register concatenation. Reject missing/duplicate/overlapping/incorrect metadata and malformed g data. vCPU token remains distinct from guest thread.
- Newly created wrapper fields source-initialized; successful reader output EAX1. Null output, wrong dictionary0/refcount1, wrong name or NUL reject. Font name setter extent needs source evidence.
- Genuine EN group, descriptor hash/type/sector/length, and font name. Every pointer field read needs a concrete source chain or narrow same-stop map proof; no arbitrary scan or global capacity inference.
- Dictionary return EAX must match source-correlated reader dictionary; zero/mismatch retires candidate. Descriptor+0x10 is not read as completed before store.
- Ordinary multiple-reader loop supports font first, middle and last, plus nonfont-only completion, duplicate/contradictory font and failed later reader. No inference that first/last texture must be font.
- Read budgets include rejected candidates; bounded candidate/event/byte/time limits enforced before reads or commands. Per-stop and cumulative count; exact boundary and boundary+1 tests.
- Install/remove/step/rearm ledger: successful nonfinal stop removes exact breakpoint, steps exact instruction once, accepts expected natural step event, rearms and resumes without lost observer coverage. Reject wrong step PC, removed/unknown coverage, external stop and removal uncertainty.
- Control timeout/uncertainty never automatically retransmitted; no '?' or 'D'; clean only owned instance via reviewed owner contract; retain uncertain ledger state honestly.
- If monitor route exists, only exact source-bound read-only commands, bounded O output and terminal OK, no error-as-success, same CPU context, checked page ranges, no cross-resume map cache.
- No live readiness or product-pass claim from synthetic tests. Remaining prerequisites include fresh separately authorized isolated run, full identity/metadata checks and reviewed activation/cleanup wiring. No extra register-only run required.

## Source basis

work/guest_read_domain_source_001/REPORT.md supplies practical ordinary-program live-stack and immediate-wrapper argument under unchanged hash-bound game. It is not adversarial memory safety or long-term lifetime evidence.
work/en_resource_trace_manifest_001/source_evidence.json binds instruction listings. Dictionary loop at 0x1F55C8 naturally returns to 0x1F5541; final successful return uses EAX=ESI at 0x1F5647. Wrapper written at 0x20748B and reader EAX1 tail at 0x207490.

Memory safety, field semantics, EN identity, lifetime, residency and rendering remain separate claims. Review tests are synthetic only.
