"""Persisted-byte verifier; never imports or calls the emitter/core composer."""
import hashlib
CHUNK=8<<20
def ck(ok,message):
    if not ok:raise ValueError(message)
def verify_bytes(source,target,size,writes,appends,end,source_sha,target_sha,protected=()):
    ck(len(source)==size and len(target)==end,'persisted exact EOF')
    inverse=hashlib.sha256(); forward=hashlib.sha256();cursor=0
    def gap(a,z):
        for p in range(a,z,CHUNK):
            q=min(z,p+CHUNK);raw=target[p:q]
            ck(raw==source[p:q],'full complement');inverse.update(raw);forward.update(raw)
    for w in writes:
        o=w['offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);z=o+len(a)
        ck(cursor<=o and a and len(a)==len(b) and z<=size,'verifier ownership')
        ck(all(not(o<v and z>u) for u,v in protected),'verifier protected write')
        gap(cursor,o);ck(source[o:z]==a and target[o:z]==b,'persisted writer bytes')
        inverse.update(a);forward.update(b);cursor=z
    gap(cursor,size);cursor=size
    for a,raw in appends:
        z=cursor+a['size'];got=target[cursor:z]
        ck(a['offset']==cursor and got==raw and hashlib.sha256(got).hexdigest()==a['sha256'],'persisted append/padding')
        forward.update(got);cursor=z
    ck(cursor==end and inverse.hexdigest()==source_sha and forward.hexdigest()==target_sha,'full forward/inverse hash')
    return {'forward_sha256':forward.hexdigest(),'inverse_sha256':inverse.hexdigest(),'full_complement':True,'exact_EOF':True}
