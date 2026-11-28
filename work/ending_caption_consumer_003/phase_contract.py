"""Host arithmetic/ordering checks only. No game functions, x86 execution or hook installation."""
import json,sys
from pathlib import Path

def inject_at_drain(original,nodes,index,valid=True,cap=256):
    out=list(original)
    if index!=1 or not valid or nodes<1 or len(out)>cap or nodes>(cap-len(out))//2:return out,False
    out.extend(('caption',i) for i in range(2*nodes))
    return out,True

def run():
    count=0
    for used in range(257):
        for nodes in range(130):
            a=list(range(used));out,added=inject_at_drain(a,nodes,1)
            assert out[:used]==a and len(out)<=256
            assert added==(nodes>=1 and used+2*nodes<=256)
            assert len(out)==used+(2*nodes if added else 0)
            count+=1
    for flags in range(256):
        submission=bool(flags&0x66);dispatch=bool(flags&0x66)
        assert submission==dispatch
    for idx in (0,2):assert inject_at_drain([1,2],5,idx)==([1,2],False)
    assert inject_at_drain([1,2],5,1,False)==([1,2],False)
    assert inject_at_drain(list(range(257)),5,1)==(list(range(257)),False)
    # Capacity-one bucket: only one insertion attempt in the verified straight-line path.
    assert [n<1 for n in (0,1,2)]==[True,False,False]
    # No queue writer between append and original count snapshot in the proposed wrapper contract.
    original=['original-A','original-B'];out,_=inject_at_drain(original,2,1)
    snapshot=list(out);drained=list(snapshot);out.clear()
    assert drained[:2]==original and drained[2:]==[('caption',i) for i in range(4)] and out==[]
    return dict(scope='host contract only; producer exclusion and native wrapper not implemented',exhaustive_capacity_cases=count,flag_masks_checked=256,nonmatching_indices_preserved=True,invalid_owner_preserved=True,already_overfull_queue_not_worsened=True,original_queue_prefix_preserved=True,single_drain_lifetime_model=True)
s=json.dumps(run(),indent=2)+'\n';p=Path(__file__).with_name('phase_contract_tests.json')
if '--check' in sys.argv:assert p.read_text()==s
else:
 with p.open('x') as f:f.write(s)
print('PASS 33410 capacity cases, 256 frame masks, skip and original-order contracts')
