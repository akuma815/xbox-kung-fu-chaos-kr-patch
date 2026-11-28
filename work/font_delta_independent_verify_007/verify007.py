import sys
sys.dont_write_bytecode=True
import importlib.util,struct,json,hashlib,io,bisect,copy
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PROD=ROOT/'work/font_delta_candidates_007'; A=PROD/'assets'
def sha(b):return hashlib.sha256(b).hexdigest()
def req(b,m):
 if not b:raise ValueError(m)
def j(p):return json.loads(p.read_bytes())
def emit(n,v):(HERE/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=ROOT/'work/font_candidates_005_independent_verify/verify005.py'; req(sha(p.read_bytes())=='bffe7e2b84e725ae2038ad8f8f141aafcef33b8e7dac9410bab862db9889b5a0','Independent decoder source pin')
s=importlib.util.spec_from_file_location('independent005',p); v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
B=j(PROD/'input_binding.json'); PLAN=j(PROD/'write_plan.json')
PROFILE={'ornate':(28,36,33,24,31,512,609,[46108,50688],[385,386])}
FONT=Path(B['font']); req(sha(FONT.read_bytes())=='2c709890595668f7bdb6df408420fda957dde0288e95b31a1cc17a2ab98b4b4f','Font pin')
with TTFont(str(FONT)) as tt: CMAP=tt.getBestCmap()
def validate_plan(old,new,plan):
 req(plan['source_size']==len(old) and plan['source_sha256']==sha(old),'Plan source identity')
 req(plan['final_size']==len(new) and plan['final_sha256']==sha(new),'Plan final identity')
 rebuilt=bytearray(old);end=0; covered=set()
 for r in plan['writes']:
  a=r['offset']; b=bytes.fromhex(r['source_hex']);c=bytes.fromhex(r['final_hex'])
  req(a>=end and a<=len(rebuilt),'Plan overlap');req(old[a:a+len(b)]==b,'Plan source bytes')
  rebuilt[a:a+len(b)]=c;end=a+len(c);covered.update(range(a,a+max(len(b),len(c))))
 req(bytes(rebuilt)==new,'Plan full reproduction')
 diff={i for i in range(max(len(old),len(new))) if i>=len(old) or i>=len(new) or old[i]!=new[i]}
 req(covered==diff,'Plan exact changed bytes')
 return len(diff)
def family(f,override=None):
 cw,ch,sh,fs,metric,oldh,count,adds,slots=PROFILE[f]; name='fe_font_'+f; an=name+'.abc';nn=name+'.native_texture.bin'
 olddir=ROOT/f'work/font_delta_candidates_006/assets/{f}';old={p.name:p.read_bytes() for p in olddir.iterdir() if p.is_file()};new={p.name:p.read_bytes() for p in (A/f).iterdir() if p.is_file()}
 if override:new.update(override)
 geo,rs,codes=v.parse_abc(new[an]);og,ors,ocs=v.parse_abc(old[an]);req(geo==og==(metric,512,2048) and len(ors)==count and len(rs)==count+len(adds),'Counts geometry')
 req(set(codes)==set(ocs)|set(adds) and not set(adds)&set(ocs),'Exact repertoire');rm=dict(zip(codes,rs[1:]));req(rs[0]==ors[0] and all(rm[v.record_cp(r)]==r for r in ors[1:]),'Inherited ABC')
 for c in range(65536):
  lo,hi=1,len(rs)-1;got=None
  while lo<=hi:
   mid=(lo+hi)//2; x=v.record_cp(rs[mid])
   if c==x:got=rs[mid];break
   if c<x:hi=mid-1
   else:lo=mid+1
  req(got==rm.get(c),'Uint16 lookup')
 w,h,pix=v.parse_native(new[nn],name);ow,oh,opix=v.parse_native(old[nn],name)
 req((w,h,ow,oh)==(512,2048,512,2048) and pix==new['atlas.bc3'] and opix==old['atlas.bc3'],'Native payload');req(new[nn][:116]==old[nn][:116] and new[nn][-12:]==old[nn][-12:],'Native headers')
 before=v.decode_bc3(opix,w,h);after=v.decode_bc3(pix,w,h);req(after.tobytes()==Image.frombytes('RGBA',(w,h),pix,'bcn',3).tobytes(),'Decoder agreement')
 preserved=[]
 for r in ors:
  box,pos=v.sample_support(r,w,h); req(before.crop(box).tobytes()==after.crop(box).tobytes(),'Inherited full RGBA drift')
  preserved.append({'cp':v.record_cp(r),'support':box,'actual_WU_HV':list(map(str,pos)),'rgba_sha256':sha(after.crop(box).tobytes())})
 om=json.loads(old['glyph_map.json']);nm=json.loads(new['glyph_map.json']);req(nm[:len(om)]==om and len(nm)==len(om)+len(adds),'Inherited map')
 supports=[v.sample_support(r,w,h)[0] for r in ors];used={r['slot'] for r in om}
 def box(s):return v.cell_box(s,cw,ch,oldh)
 safe=[s for s in range((512//cw)*((2048-oldh)//ch)) if s not in used and not any(v.intersects(box(s),t) for t in supports)]
 req(safe[:len(adds)]==slots,'Safe slots derived');rebuilt=bytearray(opix);expected_rows=[];tiles=[];newrecords=[];glyphs=[]
 font=ImageFont.truetype(str(FONT),fs)
 for cp,slot,g in zip(adds,slots,nm[len(om):]):
  x,y,X,Y=box(slot);req(g['slot']==slot and g['codepoint']==cp and g['character']==chr(cp),'New map identity')
  req(g['allocation']==[x,y,cw,ch] and g['sample']==[x,y,cw,sh],'New map geometry');req(CMAP.get(cp) not in (None,'.notdef') and g['cmap_glyph']==CMAP[cp],'CMAP')
  canvas=Image.new('RGBA',(cw*5,ch*5),(255,255,255,0));ImageDraw.Draw(canvas).text((2*cw+2,2*ch+5),chr(cp),font=font,fill='white');ink=canvas.getchannel('A').getbbox();req(ink is not None,'Empty source')
  ink=[ink[0]-2*cw,ink[1]-2*ch,ink[2]-2*cw,ink[3]-2*ch];req(0<ink[0]<ink[2]<cw and 0<ink[1]<ink[3]<sh and g['ink_bbox']==ink,'Source ink bbox')
  tile=canvas.crop((2*cw,2*ch,3*cw,3*ch));decoded=after.crop((x,y,X,Y));aa=tile.getchannel('A').tobytes();ab=decoded.getchannel('A').tobytes()
  req(all(bool(a)==bool(b) for a,b in zip(aa,ab)),'New glyph wrong ink');err=max(abs(a-b) for a,b in zip(aa,ab));req(err<=64,'New glyph alpha error')
  r=struct.pack('<4f3hH',x/511,y/2047,(X-1)/511,(y+sh-1)/2047,0,cw-2,cw-2,cp);req(rm[cp]==r,'New record UV metrics');newrecords.append(r)
  supp,pos=v.sample_support(r,w,h)
  for yy in range(supp[1],supp[3]):
   for xx in range(supp[0],supp[2]):
    if not(x<=xx<X and y<=yy<Y):req(after.getpixel((xx,yy))[3]==0,'Foreign support ink')
  stream=io.BytesIO();tile.save(stream,format='DDS',pixel_format='DXT5');encoded=stream.getvalue();req(encoded[84:88]==b'DXT5' and len(encoded)==128+cw*ch,'Encoder');encoded=encoded[128:];span=cw*4
  for row in range(ch//4):
   off=((y//4+row)*128+x//4)*16;data=encoded[row*span:(row+1)*span];rebuilt[off:off+span]=data
   expected_rows.append(dict(offset=off,length=span,slot=slot,codepoint=cp,expected_sha256=sha(opix[off:off+span]),final_hex=data.hex()))
  tiles.append((f,cp,tile,decoded));glyphs.append(dict(codepoint=cp,slot=slot,source_sha256=sha(tile.tobytes()),decoded_sha256=sha(decoded.tobytes()),ink_bbox=ink,max_alpha_error=err,support=supp))
 req(bytes(rebuilt)==pix,'Full independent BC3 reproduction');req(expected_rows==PLAN[f]['bc3_rows'],'Declared block writers')
 req(new['new_source_rasters.rgba']==b''.join(t[2].tobytes() for t in tiles),'Source raster bytes')
 hdr=bytearray(old[an][:28]);struct.pack_into('<HI',hdr,22,max(codes),len(rs));req(bytes(hdr)+ors[0]+b''.join(sorted(ors[1:]+newrecords,key=v.record_cp))==new[an],'Full ABC reproduction')
 req(old[nn][:116]+bytes(rebuilt)+old[nn][-12:]==new[nn],'Full native reproduction')
 diffs={n:validate_plan(old[n],new[n],PLAN[f]['exact_asset_plans'][n]) for n in (an,'atlas.bc3',nn)}
 # Original 225 ABC metrics and UV preservation, accounting only for documented height scaling.
 src=(ROOT/f'extracted/jam/global_en/{an}').read_bytes(); _,original,_=v.parse_abc(src);req(len(original)==225,'Original denominator')
 for i,r in enumerate(original):
  current=rs[0] if i==0 else rm[v.record_cp(r)];u,vv,U,V=struct.unpack_from('<4f',r)
  expected=struct.pack('<4f',u,vv*oldh/2048,U,V*oldh/2048)+r[16:]
  req(current==expected,'Original225 record metrics/UV')
 req(pix[:512*512]==opix[:512*512],'Original compressed source exact via accepted006')
 for i,r in enumerate(original):req(v.sample_support(r,512,oldh)==v.sample_support(rs[0] if i==0 else rm[v.record_cp(r)]),'Original225 actual support')
 guards=[s for s in range(756) if s not in used and any(v.intersects(box(s),t) for t in supports)]
 req(guards==[287] and len(safe)-2==369,'Guard and remaining safe capacity')
 if override is None:emit(f+'_preserved.json',preserved);emit(f+'_glyphs.json',glyphs)
 return dict(inherited_records=count,total_records=len(rs),uint16_lookups=65536,original_records=225,old_sample_RGBA_exact=count,new_codepoints=adds,new_slots=slots,changed_bytes=diffs,max_alpha_error=max(g['max_alpha_error'] for g in glyphs)),tiles

def main():
 req(sha((ROOT/'work/font_candidates_005_independent_verify/acceptance.json').read_bytes())=='cb4f8664398e402d58cb6dfec5a1ea17adb6d2553099ef4ce732471111ea8bb8','Baseline acceptance')
 protected={ROOT/p for p in B['pins'] if Path(p).suffix.lower() not in ('.txd','.jam','.iso','.xbe')};protected.add(FONT);protected.update(p for p in PROD.rglob('*') if p.is_file());protected.update(p for p in (ROOT/'work/font_candidates_005_independent_verify').rglob('*') if p.is_file())
 for f in PROFILE:protected.update(p for p in (ROOT/f'work/{f}_expanded_candidate_005').rglob('*') if p.is_file())
 for p,h in B['pins'].items():
  if Path(p).suffix.lower() not in ('.txd','.jam','.iso','.xbe'):req(sha((ROOT/p).read_bytes())==h,'Input pin '+p)
 for p,h in j(PROD/'code_freeze.json')['files'].items():req(sha((PROD/p).read_bytes())==h,'Code freeze')
 before={str(p):sha(p.read_bytes()) for p in sorted(protected)};emit('protected_before.json',before)
 results={};tiles=[]
 for f in PROFILE:
  results[f],ts=family(f);tiles+=ts;print('PASS '+f+' glyphs and inherited full RGBA',flush=True)
 # Compare every pixel of six actual source/decoded preview tiles, not labels or claims.
 sheet=Image.open(A/'two_new_glyphs_STATIC_ONLY.png').convert('RGB');req(sheet.size==(960,300),'Sheet geometry')
 for i,(f,c,source,decoded) in enumerate(tiles):
  x=12+i*158
  for y,t in [(78,source),(190,decoded)]:
   mask=t.getchannel('A').resize((t.width*3,t.height*3),Image.Resampling.NEAREST);expected=Image.new('RGB',mask.size,'#eeeeee');expected.paste((15,15,15),(0,0),mask)
   req(sheet.crop((x,y,x+mask.width,y+mask.height)).tobytes()==expected.tobytes(),'Actual sheet pixels')
 tests=[]
 def reject(f,label,ov,reason):
  try:family(f,ov)
  except ValueError as e:req(reason in str(e),'Unexpected rejection '+str(e));tests.append(dict(family=f,test=label,rejected=str(e)))
  else:raise ValueError('Mutation accepted '+label)
 for f in PROFILE:
  an='fe_font_'+f+'.abc';nn='fe_font_'+f+'.native_texture.bin';ab=(A/f/an).read_bytes();nat=(A/f/nn).read_bytes();pix=(A/f/'atlas.bc3').read_bytes()
  b=bytearray(ab);b[44]^=1;reject(f,'Inherited metric',{an:bytes(b)},'Inherited ABC')
  reject(f,'Truncated ABC',{an:ab[:-1]},'ABC extent')
  b=bytearray(nat);b[109]=2;reject(f,'Extra mip count',{nn:bytes(b)},'BC3 native profile')
  # Alter RGB of a block actually sampled by an inherited glyph, including alpha-zero pixels.
  rs=v.parse_abc(ab)[1];box,_=v.sample_support(rs[1]);off=((box[1]//4)*128+box[0]//4)*16;b=bytearray(pix);b[off+8]^=31
  reject(f,'Inherited sampled RGBA',{ 'atlas.bc3':bytes(b),nn:nat[:116]+bytes(b)+nat[-12:]},'Inherited full RGBA drift')
  cw,ch,sh,fs,metric,oh,count,adds,slots=PROFILE[f];x,y,_,_=v.cell_box(slots[0],cw,ch,oh);im=v.decode_bc3(pix,512,2048); xx,yy=next((xx,yy) for yy in range(y,y+ch) for xx in range(x,x+cw) if im.getpixel((xx,yy))[3]);off=((yy//4)*128+xx//4)*16;b=bytearray(pix);b[off:off+8]=b'\x00'*8
  reject(f,'New glyph alpha loss',{'atlas.bc3':bytes(b),nn:nat[:116]+bytes(b)+nat[-12:]},'New glyph wrong ink')
 emit('mutation_tests.json',tests)
 after={str(p):sha(p.read_bytes()) for p in sorted(protected)};req(before==after,'Protected mutation');emit('protected_after.json',after)
 pins={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in sorted(PROD.rglob('*')) if p.is_file()};emit('accepted_pins.json',pins)
 emit('asset_acceptance.json',dict(status='PASS_STATIC_ASSET_VERIFICATION',families=results,actual_sheet_tiles_checked=4,mutations=tests,protected_files=len(protected),independent_helper_sha256=sha(Path(v.__file__).read_bytes()),verifier_sha256=sha(Path(__file__).read_bytes()),limits=['No runtime, UI, screen fit, residency, product selection, human approval or release claim.','Pillow/FreeType rasterizer and BC3 encoder shared external dependencies; independent decoder and independent placement/rebuild logic.','Original225 metrics and actual sampling supports verified; original compressed prefix preserved transitively via accepted006; inherited609 actual W*U/H*V half-texel full RGBA exact.']))
 print('PASS all independent asset checks',flush=True)
if __name__=='__main__':main()

