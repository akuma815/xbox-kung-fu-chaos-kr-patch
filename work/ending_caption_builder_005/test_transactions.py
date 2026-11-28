"""Host-only failure/lifetime contracts. No emulation, native calls or game writes."""
import sys
sys.dont_write_bytecode = True
import json, hashlib
from pathlib import Path
from builder import OwnedCaption, Reject, SIZE
from verify_fields import fixture, check_fields
W = Path(__file__).resolve().parent
results = []

def clean(c, a, t):
    assert c.state == 'EMPTY' and c.token is None and not c.owned
    assert not any(c.mem) and not c.queued
    assert (a.count, t.count) == (7, 11)

def reject(fn):
    try: fn()
    except Reject: return
    raise AssertionError('Expected fail-closed rejection')

b, a, t = fixture()
c = OwnedCaption().prepare(b, a, t, (1, 1, 5, 6))
assert len(check_fields(c, b, a, t)) == 280
stages, writes = list(c.trace), c.write_count
c.retire(); c.reclaim(); clean(c, a, t)

# Every explicit setup checkpoint and every data store can fail. Rollback must
# restore the same retained resource counts, clear publication and zero storage.
for stage in stages:
    b, a, t = fixture(); c = OwnedCaption()
    reject(lambda: c.prepare(b, a, t, (1, 1, 5, 6), fail=stage))
    clean(c, a, t)
for i in range(writes):
    b, a, t = fixture(); c = OwnedCaption()
    reject(lambda: c.prepare(b, a, t, (1, 1, 5, 6), fail_write_at=i))
    clean(c, a, t)
results.append(dict(question='Does failure at every setup checkpoint/store roll back exactly?', stages=len(stages), stores=writes, result='PASS'))

cases = [
 ('descriptor inside arena', lambda c,a,t: setattr(a,'descriptor_address',c.base+16)),
 ('ABC extent crosses arena', lambda c,a,t: setattr(a,'address',c.base-4)),
 ('texture overlaps ABC', lambda c,a,t: setattr(t,'address',a.address+4)),
 ('descriptor overlaps ABC', lambda c,a,t: setattr(a,'descriptor_address',a.address+4)),
 ('same identity', lambda c,a,t: setattr(t,'identity',a.identity)),
 ('secondary texture', lambda c,a,t: setattr(t,'secondary',0x23000000)),
 ('ABC overflow', lambda c,a,t: setattr(a,'count',65535)),
 ('texture overflow', lambda c,a,t: setattr(t,'count',65535)),
 ('zero ABC count', lambda c,a,t: setattr(a,'count',0)),
 ('unstable texture', lambda c,a,t: setattr(t,'stable',False)),
 ('ABC pointer overflow', lambda c,a,t: setattr(a,'address',0xfffffffc)),
]
for name, mutate in cases:
    b,a,t=fixture(); c=OwnedCaption(); mutate(c,a,t); counts=(a.count,t.count)
    reject(lambda: c.prepare(b,a,t,(1,1,5,6)))
    assert (a.count,t.count)==counts and not c.owned and not any(c.mem) and c.state=='EMPTY'
results.append(dict(question='Are unsupported aliases, secondary pages, unstable/overflow references rejected before acquisition?', cases=[x[0] for x in cases],result='PASS'))

# Simulate a resource refusing acquisition before side effects. A native callee
# that mutates and then reports failure needs a separate native contract.
for target in ['ABC','texture']:
    b,a,t=fixture(); c=OwnedCaption()
    def failed_acquire(): raise Reject('acquisition refused without mutation')
    (a if target=='ABC' else t).acquire=failed_acquire
    reject(lambda: c.prepare(b,a,t,(1,1,5,6))); clean(c,a,t)
results.append(dict(question='Does a failed second acquisition release only the successful first acquisition?',result='PASS',limit='Pre-mutation acquire failure only; native ABI unproved'))

b,a,t=fixture(); c=OwnedCaption()
for generation in range(1,101):
    token=(1,generation,5,6); c.prepare(b,a,t,token)
    assert not c.retire((1,generation-1,5,6)) and c.state=='LAYOUT_PENDING'
    if generation%5==0:
        assert not c.accept_layout_fixture(False); clean(c,a,t); continue
    assert c.accept_layout_fixture()
    assert c.submit(247)==[] and not c.queued
    assert c.submit(0,index=0)==[] and not c.queued
    reject(lambda: c.submit(-1))
    assert len(c.submit(246))==10 and c.queued
    assert c.submit(0)==[] # A single boolean cannot track two pending submissions.
    reject(lambda: c.prepare(b,a,t,(1,generation+1,5,6)))
    assert c.retire(token) and c.state=='RETIRED'
    reject(c.reclaim)
    assert (a.count,t.count)==(8,12) and any(c.mem)
    c.drain_done_fixture(); c.reclaim(); clean(c,a,t)
    assert not c.retire(token); c.reclaim(); clean(c,a,t)
results.append(dict(question='Can stale stop, failed layout, replacement, stop/completion/scene-exit retirement or repeated use leak/reclaim in-flight storage?', cycles=100,result='PASS',limit='Stop/completion/scene-exit share retire in this model. No native event adapter exists; drain notification is a fixture. Caller must supply unique generation tokens.'))

out=dict(scope='HOST ONLY; synthetic addresses and explicit fixture callbacks',results=results,field_checks=280,native_layout_verified=False,native_resource_API_verified=False,native_semantic_equivalence=False,builder_sha256=hashlib.sha256((W/'builder.py').read_bytes()).hexdigest())
encoded=json.dumps(out,indent=2)+'\n'
if '--check' in sys.argv: assert (W/'transaction_results.json').read_text()==encoded
else: (W/'transaction_results.json').write_text(encoded)
print(json.dumps(out,indent=2))
