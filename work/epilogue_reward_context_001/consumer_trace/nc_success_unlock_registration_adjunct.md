# UNLOCK registration adjunct and operative dispatch correction

Bind nc_success_unlock_registration_adjunct.json alongside the frozen nc_success_font_reference.json. The original supplement route.screen_dispatch value0x14F7BF..0x14F7C7 describes a generic shared virtual-subtitle route. It is NOT the proved operative UNLOCK branch and must not be used as that proof.

For the inspected unlockgeneric.fes, the operative path is:

1. SCREEN_TYPE_CHAIN exact parser0x14FB3D sets screen+4 to4 at0x14FB51. It does not take screen types6/7/8 special cases in subtitle update.
2. SCREEN constructor0x14B819..0x14B81F sets empty list sentinel screen+0x10 and its+0x14 link.
3. UNLOCK exact tag comparison0x14D835..0x14D845 calls0x150710 at0x14D84D. Factory calls constructor0x145110, which installs vtable0x2EC428 at0x145162.
4. Factory0x150739 reads screen+0x14;0x150754..0x150763 inserts the node with object payload+8.0x15076B sets screen+0x1BC to1.
5. The source FES has exactly one UNLOCK. Its OPTION uses separate lists at screen+0x24/+0x4C, and SUBTITLE stores screen+0x68. Thus the UNLOCK remains the first payload in the inspected+0x10 list.
6. SCREEN update0x14F769 tests+0x1BC;0x14F773 reads first node from+0x10;0x14F776 reads payload+8;0x14F77B calls its virtual+0x24 (0x145FC0);0x14F781 calls subtitle factory0x140B50. The exact four reward keys consequently reach style3/SIMPLE0.8 through this branch.

Conditions: exact source FES and parse order, initialized/cleared screen list, successful allocations, retained vtable and fields, and normal entered screen state. Other runtime mutations/overlays are not excluded. This is a source proof, not observed execution. The frozen original supplement is retained unchanged as historical evidence; the adjunct supersedes its operative screen_dispatch interpretation.

Reproduce: python -B work/epilogue_reward_context_001/consumer_trace/generate_nc_success_unlock_registration_adjunct.py --check

PASS:9 gap-free ranges, exact anchors, pinned original XBE and pointer insertion model. JSON SHA-256:00f6ec1f5e9ceeada8a3beeff4ce00391ec5ddbb80f6f21b150ed34d842bca39.
