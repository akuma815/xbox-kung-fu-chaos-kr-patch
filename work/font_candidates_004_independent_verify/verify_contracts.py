"""Reviewer-controlled boundary, mutation and build-reproduction exercise.
Imports candidate functions only in this explicitly separate contract suite.
Artifact proof in verify.py never imports candidate implementation.
"""
import copy, importlib.util, json, random, struct, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
import verify as v
from PIL import Image,ImageFont
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
checks=[]
def good(condition,label):
    if not condition: raise AssertionError(label)
    checks.append(dict(label=label,outcome='PASS'))
def reject(fn,label):
    try: fn()
    except (ValueError,AssertionError,FileExistsError,struct.error) as e:
        checks.append(dict(label=label,outcome='REJECTED_AS_EXPECTED',reason=str(e))); return
    raise AssertionError('Accepted invalid fixture: '+label)
def altered(blob,offset,data):
    b=bytearray(blob); b[offset:offset+len(data)]=data; return bytes(b)
def main():
    out=HERE/'contracts001'; out.mkdir(exist_ok=False)
    # Literal known-answer BC3 vectors exercise both alpha branches and RGB
    # endpoint orders. RGB always has four colors in a BC3 block.
    ai=sum((i%8)<<(3*i) for i in range(16)); ci=sum((i%4)<<(2*i) for i in range(16))
    b=bytes([240,30])+ai.to_bytes(6,'little')+struct.pack('<HHI',0xf800,0x001f,ci)
    rgba=v.decode_block(b)
    good(list(rgba[3::4])==[240,30,210,180,150,120,90,60]*2,'BC3 literal eight-alpha vector')
    good([tuple(rgba[i:i+3]) for i in range(0,16,4)]==[(255,0,0),(0,0,255),(170,0,85),(85,0,170)],'BC3 RGB primary vector')
    b=bytes([10,210])+ai.to_bytes(6,'little')+struct.pack('<HHI',0x001f,0xf800,ci)
    rgba=v.decode_block(b)
    good(list(rgba[3::4])==[10,210,50,90,130,170,0,255]*2,'BC3 literal six-alpha vector')
    good([tuple(rgba[i:i+3]) for i in range(0,16,4)]==[(0,0,255),(255,0,0),(85,0,170),(170,0,85)],'BC3 reversed endpoints still four-color')
    reject(lambda:v.decode_block(b[:-1]),'BC3 truncated block')
    reject(lambda:v.decode_bc3(b,4,8),'BC3 payload/dimension mismatch')
    reject(lambda:v.decode_bc3(b,3,4),'BC3 unaligned dimension')
    rng=random.Random(668)
    for i in range(256):
        b=rng.randbytes(16); good(v.decode_block(b)==Image.frombytes('RGBA',(4,4),b,'bcn',3).tobytes(),f'BC3 independent/Pillow stress block{i:03}')
    good(v.render_units('<0.8>A\\nB\\h')[0]=={65,66},'Independent tokenizer valid commands')
    for text in ('A\\q','<0.1>A','A<0.8>','A\nB','A\\','A{B}'):
        reject(lambda text=text:v.render_units(text),'Independent tokenizer invalid '+repr(text))
    results={}
    for family,p in v.PROFILES.items():
        candidate=ROOT/f'work/{family}_expanded_candidate_004'; assets=candidate/'assets'; base=ROOT/f'work/{family}_expanded_candidate_003/assets'
        frozen_before={str(q):v.hashfile(q) for q in candidate.rglob('*') if q.is_file()}
        abc=(assets/f'fe_font_{family}.abc').read_bytes(); native=(assets/f'fe_font_{family}.native_texture.bin').read_bytes(); txd=(assets/f'fe_font_{family}.txd').read_bytes()
        v.parse_abc(abc); v.parse_native(native,'fe_font_'+family); v.parse_txd(txd)
        reject(lambda:v.parse_abc(abc[:-1]),family+' truncated ABC')
        reject(lambda:v.parse_abc(altered(abc,52,abc[76:100])),family+' duplicated ABC record')
        reject(lambda:v.parse_abc(altered(abc,52,struct.pack('<f',float('nan')))),family+' NaN ABC UV')
        reject(lambda:v.parse_abc(altered(abc,24,struct.pack('<I',0xffffffff))),family+' overlarge record count')
        reject(lambda:v.parse_native(altered(native,112,struct.pack('<I',1048575)),'fe_font_'+family),family+' native payload mismatch')
        reject(lambda:v.parse_native(altered(native,108,bytes([16])),'fe_font_'+family),family+' wrong depth')
        reject(lambda:v.parse_txd(altered(txd,4,struct.pack('<I',len(txd)))),family+' TXD size exceeds parent')
        reject(lambda:v.parse_txd(altered(txd,24,struct.pack('<H',2))),family+' TXD count mismatch')
        cw,ch,sh,fs,metric,oldh,priorcells,*_=p; capacity=(512//cw)*((2048-oldh)//ch)
        cells=[v.cell_box(i,cw,ch,oldh) for i in range(capacity)]
        good(len(set(cells))==capacity and all(0<=a<c<=512 and oldh<=b<d<=2048 for a,b,c,d in cells),family+' all physical cells in bounds unique')
        for invalid in (-1,capacity,capacity+1,0.5): reject(lambda invalid=invalid:v.cell_box(invalid,cw,ch,oldh),family+' invalid slot '+str(invalid))
        sys.path.insert(0,str(candidate))
        spec=importlib.util.spec_from_file_location('candidate_'+family,candidate/'build_candidate.py'); builder=importlib.util.module_from_spec(spec); spec.loader.exec_module(builder)
        binding=v.readj(candidate/'input_binding.json'); profile=builder.PROFILES[family]
        rows=builder.records(abc); oldrows=builder.records((base/f'fe_font_{family}.abc').read_bytes())
        source=(base/'atlas.bc3').read_bytes(); target=(assets/'atlas.bc3').read_bytes()
        ws=[dict(w,data=target[w['offset']:w['offset']+w['length']]) for w in v.readj(assets/'bc3_expected_writes.json')]
        slots=binding['new_slots']; good(builder.apply_writes(source,ws,profile,slots)==target,family+' actual writer plan accepted')
        reject(lambda:builder.apply_writes(source,ws[:-1],profile,slots),family+' missing writer')
        reject(lambda:builder.apply_writes(source,ws+[ws[0]],profile,slots),family+' extra writer')
        for label,patch in [('overlap',dict(offset=ws[1]['offset'])),('protected',dict(offset=0)),('source corruption',dict(expected_sha256='0'*64)),('bad length',dict(length=ws[0]['length']+1)),('bad payload',dict(data=b''))]:
            bad=copy.deepcopy(ws); bad[0].update(patch)
            reject(lambda bad=bad:builder.apply_writes(source,bad,profile,slots),family+' '+label+' writer')
        reject(lambda:builder.apply_writes(source,ws,profile,slots[:-1]+slots[:1]),family+' duplicate planned slot')
        # Force capacity overflow using a minimal copy of the declared profile.
        impossible=dict(profile,delta=profile['capacity'])
        reject(lambda:builder.allocate(impossible,oldrows),family+' safe capacity exhausted')
        font=ImageFont.truetype(str(v.FONT),fs)
        reject(lambda:builder.raster(font,0xac00,{},profile),family+' unmapped source glyph')
        reject(lambda:builder.raster(font,32,{32:'space'},profile),family+' empty raster')
        reject(lambda:builder.raster(ImageFont.truetype(str(v.FONT),80),0xac00,{0xac00:'hangul'},profile),family+' clipped raster')
        reject(lambda:builder.lookup(rows,0),family+' absent demand rejects fallback')
        reject(lambda:builder.checked(ROOT/v.AUDIT,'0'*64),family+' changed pinned input')
        # Valid create/write/readback fixture stays in reviewer-owned directory.
        real_here=builder.HERE; builder.HERE=out
        fixture=out/(family+'_create_only_fixture'); builder.write_outputs(fixture,{'sentinel.bin':b'unchanged'})
        good((fixture/'sentinel.bin').read_bytes()==b'unchanged',family+' valid create/readback')
        reject(lambda:builder.write_outputs(fixture,{'sentinel.bin':b'overwrite'}),family+' existing output refusal')
        good((fixture/'sentinel.bin').read_bytes()==b'unchanged',family+' existing output not overwritten')
        reject(lambda:builder.write_outputs(HERE/'outside_contract',{'x':b'x'}),family+' path outside isolated root')
        reject(lambda:builder.write_outputs(out/(family+'_unsafe'),{'../escape':b'x'}),family+' relative traversal blocked')
        builder.HERE=real_here
        proc=subprocess.run([sys.executable,'-B',str(candidate/'build_candidate.py'),'--check-existing'],capture_output=True,text=True)
        (out/(family+'_reproduction.log')).write_text(proc.stdout+proc.stderr,encoding='utf-8')
        good(proc.returncode==0 and '12 candidate outputs reproduce byte-for-byte' in proc.stdout,family+' frozen builder all12 output byte reproduction')
        proc2=subprocess.run([sys.executable,'-B',str(candidate/'test_contracts.py')],capture_output=True,text=True)
        (out/(family+'_builder_tests.log')).write_text(proc2.stdout+proc2.stderr,encoding='utf-8')
        good(proc2.returncode==0 and 'Ran 22 tests' in proc2.stderr and '\nOK' in proc2.stderr,family+' builder22 contract tests rerun')
        frozen_after={str(q):v.hashfile(q) for q in candidate.rglob('*') if q.is_file()}
        good(frozen_before==frozen_after,family+' candidate tree unchanged after tests')
        results[family]=dict(reproduction_exit=proc.returncode,builder_tests_exit=proc2.returncode,builder_tests=22,manifest_sha256=v.hashfile(assets/'manifest.json'),code_freeze_sha256=v.hashfile(candidate/'code_freeze.json'))
    (out/'report.json').write_text(json.dumps(dict(status='PASS',script_sha256=v.hashfile(Path(__file__)),checks=checks,families=results),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status='PASS',checks=len(checks),families=results)))
if __name__=='__main__': main()
