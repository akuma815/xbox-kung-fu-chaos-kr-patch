"""Source-first streaming core. No project or output selection side effects."""
import hashlib
CHUNK=8<<20
def ck(ok,message):
    if not ok: raise ValueError(message)
def digest(data): return hashlib.sha256(data).hexdigest()
def validate(source, size, writes, appends, end, protected=()):
    ck(len(source)==size,'source size')
    cursor=0
    for w in writes:
        o=w['offset']; before=bytes.fromhex(w['before_hex']); after=bytes.fromhex(w['after_hex']); z=o+len(before)
        ck(cursor<=o and before and len(before)==len(after) and z<=size,'single writer/bounds')
        ck(source[o:z]==before,'immutable preimage')
        ck(all(not(o<b and z>a) for a,b in protected),'protected write')
        cursor=z
    cursor=size
    for a,raw in appends:
        ck(a['offset']==cursor and len(raw)==a['size'] and digest(raw)==a['sha256'],'append continuity/identity')
        cursor+=len(raw)
    ck(cursor==end,'exact EOF')
def stream(source, size, writes, appends, end, sink, protected=()):
    validate(source,size,writes,appends,end,protected)
    cursor=0; h=hashlib.sha256(); count=0
    def send(raw):
        nonlocal count
        ck(sink.write(raw)==len(raw),'short write'); h.update(raw);count+=len(raw)
    for w in writes:
        o=w['offset']
        for p in range(cursor,o,CHUNK): send(source[p:min(p+CHUNK,o)])
        raw=bytes.fromhex(w['after_hex']);send(raw);cursor=o+len(raw)
    for p in range(cursor,size,CHUNK):send(source[p:min(p+CHUNK,size)])
    for a,raw in appends:send(raw)
    ck(count==end,'stream EOF')
    return h.hexdigest()
class HashSink:
    def write(self,raw):return len(raw)
