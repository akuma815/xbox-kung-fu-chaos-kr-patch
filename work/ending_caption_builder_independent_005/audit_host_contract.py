"""Independent HOST-only counterexamples. Writes only this audit directory."""
import sys
sys.dont_write_bytecode = True
import json, hashlib, struct
from pathlib import Path
W = Path(__file__).resolve().parent
T = W.parent / 'ending_caption_builder_005'
sys.path.insert(0, str(T))

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(): return {str(p.relative_to(T)): digest(p) for p in sorted(T.rglob('*')) if p.is_file()}
before = snapshot()
assert before['PACKAGE_FREEZE.json'] == '36aba73d3c7ad58d379a1a996311e621b3a7973bacce853e84ab317bce64cbcf'
assert before['REPORT.md'] == '866e5862052ea10be67a0a201f2f87a1def47b945daed46e6467d283d4cd51fa'
freeze = json.loads((T/'PACKAGE_FREEZE.json').read_bytes())
assert all(before[k] == v for k,v in freeze['files'].items())
from builder import OwnedCaption, Resource, Reject, ABC_SHA, TEX_SHA, SIZE
B = json.loads((T/'asset_bindings.json').read_bytes())
def resources():
    return Resource('a',0x20000000,7,'ABC',ABC_SHA,descriptor_address=0x21000000), Resource('t',0x22000000,11,'texture',TEX_SHA)
def empty(c):
    assert c.state == 'EMPTY' and c.token is None and not c.owned and not c.queued and not any(c.mem)
def dispose(c): c.retire(); c.reclaim()
def reject(fn):
    try: fn()
    except Reject as e: return str(e)
    raise AssertionError('Expected rejection')
results=[]

# Malformed numeric refcount traverses the entire successful public lifecycle.
a,t=resources(); a.count=65534.5
c=OwnedCaption().prepare(B,a,t,(1,1,1,1)); retained=a.count
assert retained == 65535.5 and c.state == 'LAYOUT_PENDING'
c.accept_layout_fixture(); assert len(c.submit(0)) == 10
c.retire(); c.drain_done_fixture(); c.reclaim(); empty(c)
assert a.count == 65534.5
results.append(dict(id='F1',finding='Fractional refcount accepted and retained above 16-bit maximum',before=65534.5,retained=retained,after=a.count))

# Public rectangle input fits before storage rounding but not after it.
a,t=resources(); c=OwnedCaption(); _,width,height=c.validate(B,a,t,(40.,390.,600.,450.))
rect=(40.,390.,40.+width+1e-8,450.)
c.prepare(B,a,t,(1,2,1,1),rect=rect)
o=c.s['text object']+0x3c
stored=struct.unpack_from('<4f',c.mem,o)
assert width < rect[2]-rect[0] and not width < stored[2]-stored[0]
results.append(dict(id='F2',finding='Rectangle fit checked before float32 conversion',width=width,input_rect=rect,stored_rect=stored,stored_width=stored[2]-stored[0]))
dispose(c)

# Independently computed half-open boundary: 2**32 is a legal exclusive end.
for role,size in [('arena',SIZE),('ABC',28+24*998),('descriptor',0x1c),('texture',0x20)]:
    a,t=resources(); c=OwnedCaption(); start=2**32-size
    assert start % (16 if role == 'arena' else 4) == 0
    if role == 'arena': reason=reject(lambda: OwnedCaption(base=start))
    else:
        if role == 'ABC': a.address=start
        elif role == 'descriptor': a.descriptor_address=start
        else: t.address=start
        reason=reject(lambda: c.prepare(B,a,t,(1,3,1,1)))
        empty(c); assert (a.count,t.count)==(7,11)
    results.append(dict(id='F3/'+role,finding='Last aligned non-wrapping 32-bit extent rejected',start=hex(start),size=size,exclusive_end=hex(start+size),reason=reason))

# Address-containment and exact adjacency, using one independent half-open oracle.
for role,size in [('ABC',28+24*998),('descriptor',0x1c),('texture',0x20)]:
    for side in ('left','right'):
        for overlap in (False,True):
            a,t=resources(); c=OwnedCaption()
            start=c.base-size if side=='left' else c.base+SIZE
            start += (4 if side=='left' else -4) if overlap else 0
            if role=='ABC': a.address=start
            elif role=='descriptor': a.descriptor_address=start
            else: t.address=start
            oracle=start < c.base+SIZE and c.base < start+size
            assert oracle==overlap
            if overlap:
                reject(lambda: c.prepare(B,a,t,(2,1,1,1))); empty(c)
            else:
                c.prepare(B,a,t,(2,1,1,1)); assert c.verify_graph(); dispose(c)
            assert (a.count,t.count)==(7,11)
results.append(dict(id='P1',result='PASS',contract='Half-open arena adjacency accepted, four-byte overlap rejected from either side for all three resource extents'))

# Shared actual Resource objects, near saturation. Second texture acquisition
# preflight fails while first owner stays live; no prior owner's count is lost.
a,t=resources(); t.count=65534
c1=OwnedCaption().prepare(B,a,t,(3,1,1,1)); image=bytes(c1.mem)
c2=OwnedCaption(0x11000000)
reject(lambda:c2.prepare(B,a,t,(3,2,1,1))); empty(c2)
assert (a.count,t.count)==(8,65535) and bytes(c1.mem)==image
dispose(c1); assert (a.count,t.count)==(7,65534)
results.append(dict(id='P2',result='PASS',contract='A rejected second owner preserves a live first owner and saturated shared resources'))

# Repeated legal drains/resubmission within a single lifetime, then reverse
# retirement order across two captions sharing the same resources.
a,t=resources(); c1=OwnedCaption().prepare(B,a,t,(4,1,1,1)); c2=OwnedCaption(0x11000000).prepare(B,a,t,(4,2,1,1))
assert (a.count,t.count)==(9,13)
for c in (c1,c2): c.accept_layout_fixture()
pointers=c1.submit(0); c2.submit(0)
c1.drain_done_fixture(); assert c1.submit(246)==pointers
c2.retire(); reject(c2.reclaim); c2.drain_done_fixture(); c2.reclaim()
assert (a.count,t.count)==(8,12)
assert not c1.retire((4,0,1,1)) and c1.queued
c1.retire(); reject(c1.reclaim); c1.drain_done_fixture(); c1.reclaim()
assert (a.count,t.count)==(7,11); empty(c1); empty(c2)
results.append(dict(id='P3',result='PASS',contract='Resubmission after truthful drain and reverse retirement of shared-resource owners retain balanced ownership'))

# Prior successful lifecycle followed by an acquisition refusal must not carry
# the prior token, metrics, byte image, or retained resources into retry.
a,t=resources(); c=OwnedCaption().prepare(B,a,t,(5,1,1,1)); dispose(c)
def refuse(): raise Reject('independent acquisition refusal')
t.acquire=refuse
reject(lambda:c.prepare(B,a,t,(5,2,1,1))); empty(c)
assert c.metrics is None and (a.count,t.count)==(7,11)
results.append(dict(id='P4',result='PASS',contract='Failure after a completed lifetime clears new transaction and balances earlier acquisition'))
after=snapshot(); assert before==after
plan=T.parent/'ending_caption_consumer_003'/'allocation_plan.json'
output=dict(scope='Independent HOST-only counterexamples; no native, UI, emulator, or game writes',results=results,target_hashes_before=before,target_hashes_after=after,unchanged=before==after,allocation_plan_sha256=digest(plan))
encoded=json.dumps(output,indent=2,sort_keys=True)+'\n'
if '--check' in sys.argv:
    assert (W/'audit_results.json').read_text(encoding='utf-8')==encoded
else:
    (W/'audit_results.json').write_text(encoded,encoding='utf-8')
print(json.dumps(dict(scope=output['scope'],results=results,unchanged=before==after),indent=2))
