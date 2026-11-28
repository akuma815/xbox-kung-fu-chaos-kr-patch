"""Read schedule modeled independently from XBE 175775..17582F and 175BDC.
No record-sector use for byte selection. No producer imports. File-only.
"""
import hashlib,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def U(b,o):return int.from_bytes(b[o:o+4],'little')
def H(b):return hashlib.sha256(b).hexdigest()
def directory_view(b):
    rows={}
    base=0x214+U(b,0x224)
    for i in range(U(b,0x220)):
        rec=base+28*i; ns=rec+U(b,rec+4);name=b[ns:b.index(0,ns)].decode('ascii');start=U(b,rec+8)*2048;n=U(b,rec+12)
        rows[name]=H(b[start:start+n])
    return rows
def simulate(b,desired):
    assert b[:4]==b'JAM1' and U(b,0x21c)==0
    position=(U(b,4)+2047)//2048*2048
    count=U(b,0x220);base=0x214+U(b,0x224)
    assert 0<count<0x10000 and base+28*count<=position
    rows=[]
    for i in range(count):
        rec=base+i*28;ns=rec+U(b,rec+4);name=b[ns:b.index(0,ns)].decode('ascii');size=U(b,rec+12)
        assert 0<size<0x80000000
        transfer=(size+2047)//2048*2048
        # Only the accumulated read position selects data, never directory sector.
        data=b[position:position+size];actual=H(data)
        rows.append(dict(index=i,name=name,read_position=position,logical_size=size,transfer_size=transfer,actual_sha256=actual,expected_sha256=desired[name],bytes_match=len(data)==size and actual==desired[name],transfer_in_bounds=position+transfer<=len(b)))
        position+=transfer
    ok=all(r['bytes_match'] and r['transfer_in_bounds'] for r in rows) and position==len(b) and count==len(desired)
    return dict(pass_=ok,**{'pass':ok},members=count,matches=sum(r['bytes_match'] for r in rows),end_position=position,file_size=len(b),exact_end=position==len(b),rows=rows)
def regression(candidate):
    cases={}
    for label,path,expected in [('original','extracted/disc/global_en.group',True),('append_only_001','work/menu_resource_candidate_001/global_en.group',False),('append_only_002','work/menu_resource_candidate_002/global_en.group',False)]:
        data=(ROOT/path).read_bytes();result=simulate(data,directory_view(data));assert result['pass']==expected,label
        cases[label]=dict(sha256=H(data),expected_pass=expected,**result)
    result=simulate(candidate,directory_view(candidate));assert result['pass'];cases['sequential_003']=dict(sha256=H(candidate),expected_pass=True,**result)
    return cases
if __name__=='__main__':
    result=regression((ROOT/'work/menu_resource_candidate_003/global_en.group').read_bytes())
    print(json.dumps({k:{x:v[x] for x in ('pass','matches','end_position','file_size','sha256')} for k,v in result.items()},indent=2))
