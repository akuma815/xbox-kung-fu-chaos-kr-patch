"""Supplemental source225 and external-component/replay pins. No producer imports."""
import sys,json,hashlib,subprocess,io,struct
from pathlib import Path
sys.dont_write_bytecode=True
import verify005 as v
import PIL,PIL._imaging,PIL._imagingft,fontTools
from PIL import Image,ImageDraw,ImageFont,features
HERE=Path(__file__).resolve().parent; ROOT=v.ROOT
pins=v.readj(HERE/'accepted_pins.json')
for p,h in pins.items():v.pin(ROOT/p,h)
report={}; dependencies={str(Path(m.__file__).resolve()):v.hashfile(Path(m.__file__)) for m in (PIL,Image,ImageDraw,ImageFont,PIL._imaging,PIL._imagingft,fontTools)}
for f,p in v.PROFILE.items():
    cw,ch,sh,fs,metric,sourceh,H,oldcells,oldcount=p
    d=ROOT/('work/system_expanded_candidate_003' if f=='system' else f'work/{f}_expanded_candidate_005'); asset=d/'assets'
    source=(ROOT/f'extracted/jam/global_en/fe_font_{f}.abc').read_bytes(); current=(asset/f'fe_font_{f}.abc').read_bytes()
    og,ors,ocs=v.parse_abc(source); geo,rs,cs=v.parse_abc(current); mp=dict(zip(cs,rs[1:])); checks=[]
    v.require(len(ors)==225,'Original225')
    for i,r in enumerate(ors):
        n=rs[0] if i==0 else mp[v.record_cp(r)]; b=bytearray(r)
        for off in (4,12):struct.pack_into('<f',b,off,struct.unpack_from('<f',r,off)[0]*sourceh/H)
        v.require(bytes(b)==n,'Original ABC only exact V resize')
        oldbox,oldpos=v.sample_support(r,512,sourceh); newbox,newpos=v.sample_support(n,512,H)
        v.require(oldpos==newpos and oldbox==newbox,'All original actual sampler positions')
        checks.append(dict(codepoint=v.record_cp(r),original_hex=r.hex(),current_hex=n.hex(),positions=list(map(str,newpos))))
    glyphs=v.readj(asset/'glyph_map.json')[oldcells:]; font=ImageFont.truetype(str(v.FONT),fs); rasterbytes=[]
    for g in glyphs:
        canvas=Image.new('RGBA',(cw*5,ch*5),(255,255,255,0)); ImageDraw.Draw(canvas).text((2*cw+2,2*ch+5),g['character'],font=font,fill='white'); tile=canvas.crop((2*cw,2*ch,3*cw,3*ch)); rasterbytes.append(tile.tobytes())
        if f=='system':v.require(v.sha(tile.tobytes())==g['raster_rgba_sha256'],'System source raster hash')
    if f!='system':v.require(b''.join(rasterbytes)==(asset/'new_source_rasters.rgba').read_bytes(),'Every new raw source raster byte')
    cmd=[sys.executable,'-B',str(d/'build_candidate.py'),'--check-existing']; result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8')
    v.require(result.returncode==0,'Producer exact reproduction failed '+result.stderr)
    report[f]=dict(original_records_checked=225,source_abc_sha256=v.sha(source),original_records=checks,new_source_raster_bytes=sum(map(len,rasterbytes)),reproduction_command=cmd,reproduction_stdout=result.stdout.strip(),reproduction_returncode=result.returncode)
# Frozen credits replay uses fixed binding, not old dynamic discovery.
cmd=[sys.executable,'-B',str(ROOT/'work/credits_package_replay_001/replay.py'),'--verify']; r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8');v.require(r.returncode==0,'Credits fixed replay failed '+r.stderr)
for p,h in pins.items():v.pin(ROOT/p,h)
for p,h in dependencies.items():v.pin(Path(p),h)
out=dict(status='PASS_SUPPLEMENTAL_STATIC',reviewer_sha256=v.hashfile(Path(__file__)),main_acceptance_sha256=v.hashfile(HERE/'run001/acceptance.json'),families=report,dependencies=dict(python=sys.version,pillow=PIL.__version__,freetype=features.version('freetype2'),fonttools=fontTools.__version__,files=dependencies),credits_fixed_replay=dict(command=cmd,stdout=r.stdout.strip(),returncode=r.returncode),limits=['No runtime/layout approval.','Producer replay provides all-output reproducibility separately from independent binary reconstruction.','Old dynamic-discovery credits serializer not run; fixed-input replay used.'])
with (HERE/'source_and_replay_acceptance.json').open('x',encoding='utf-8') as file:json.dump(out,file,ensure_ascii=False,indent=2);file.write('\n')
print(v.hashfile(HERE/'source_and_replay_acceptance.json'))
