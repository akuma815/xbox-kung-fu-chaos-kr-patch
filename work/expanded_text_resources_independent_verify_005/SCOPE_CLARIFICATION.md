# Verification scope clarification

The 120 source-byte-identical primary rows are retained English/source rows in this frozen development candidate only. They are 98 rows outside catalog015 plus 22 unresolved-route rows under audit016. They are not human-approved exclusions from release scope, and no release scope exclusion has been approved by this verification.

Later research connecting four team-name routes does not change the audited selection here. The candidate remains exactly the 995 catalog015/audit016 selections. New routes017, save aliases14, sound/title8, title graphics, and new keys were not incorporated. Findings from later research need a separately declared input revision and verification before incorporation.

This is static FILE-ONLY verification. Human acceptance, product acceptance, release/distribution eligibility, runtime, 2048-high GPU compatibility, memory/residency, and full-scene behavior remain unverified/false. Both credits spacing variants remain unadopted.

Independent acceptance: acceptance.json.
Explicit inverse and write declarations: inverse_and_write_plan.json.
Reproduce with python -B verify.py --verify and python -B verify_inverse_and_writes.py --verify. Neither command imports or executes the producer verifier.