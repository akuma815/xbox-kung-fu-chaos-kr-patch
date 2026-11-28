from pathlib import Path
base=Path(__file__).with_name('verify_lifeup.py').read_text('utf8');exec(compile(base[:base.index('freeze=J(')],'independent_shared_parsers','exec'))
P=R/'work/donkey_feedback_native_001';D=P/'candidate_001';need(H((P/'final_hashes.json').read_bytes())=='4f07efa54e4fb23ef6a6932a45d23389c278c7cf351ec86b6e0c73f4337e9b7c','DONKEY freeze');freeze=J(P/'final_hashes.json')
for n,h in freeze.items():need(H((P/n).read_bytes())==h,'frozen '+n)
sel=J(P/'selection.json');plan=J(D/'write_plan.json')
for n,h in {**sel['pins'],**plan['code_sha256']}.items():need(H((R/n).read_bytes())==h,'pin '+n)
font=Path(sel['font']['path']);need(H(font.read_bytes())==sel['font']['sha256'],'font pin');auth=J(R/'workspace/text/translation/donkey_development_selection_001.json');need(auth['draft_exact']==sel['assets']['hud_donkey']['literal']=='바보!','exact draft')
src=(R/'extracted/jam/global_en/global_en.txd').read_bytes();cur=(C/'global_en.txd').read_bytes();new=(D/'global_en.txd').read_bytes();st,ct,nt=map(txd,[src,cur,new]);sg=(R/'extracted/disc/global_en.group').read_bytes();cg=(C/'global_en.group').read_bytes();ng=(D/'global_en.group').read_bytes();sj,cj,nj=map(jam,[sg,cg,ng]);name='hud_donkey';nat=(P/'hud_donkey.native').read_bytes();old=st[name]['raw']
def validate(t,g):
 tt=txd(t);jj=jam(g);need(list(tt)==list(ct) and list(jj)==list(cj),'order');need([n for n in ct if ct[n]['chunk']!=tt[n]['chunk']]==[name],'only DONKEY');need([n for n in cj if cj[n]['raw']!=jj[n]['raw']]==['global_en.txd'],'only TXD member');need(jj['global_en.txd']['raw']==t,'membership');need(t[:28]==cur[:28] and g[:4096]==cg[:4096],'headers');need(tt[name]['raw'][:92]==old[:92],'native header');
 for n in ct:need((ct[n]['start'],ct[n]['end'])==(tt[n]['start'],tt[n]['end']),'native coordinates')
 for n in cj:need((cj[n]['offset'],cj[n]['size'])==(jj[n]['offset'],jj[n]['size']),'member coordinates')
 off=jj['global_en.txd']['offset']+tt[name]['ns']+92;need(g[:off]==cg[:off] and g[off+8192:]==cg[off+8192:],'only payload extent')
validate(new,ng);need(nat==nt[name]['raw'] and nat[:92]==ct[name]['raw'][:92],'native membership/current header');need((nt[name]['w'],nt[name]['h'])==(256,32),'dimensions');need(nat[92:]==(D/'hud_donkey.bc3').read_bytes(),'BC3 membership')
need(reconstruct_txd(cur,{})==cur,'TXD noop');need(reconstruct_txd(new,{name:ct[name]['chunk']})==cur,'TXD inverse');need(reconstruct_txd(src,{n:v['chunk'] for n,v in nt.items() if v['chunk']!=st[n]['chunk']})==new,'TXD source-first');need(reconstruct_jam(sg,ng)==ng,'JAM source-first');need(reconstruct_jam(sg,sg)==sg and reconstruct_jam(cg,cg)==cg,'JAM noop');need(reconstruct_jam(ng,cg)==cg and reconstruct_jam(ng,sg)==sg,'JAM inverses')
source=decode(old);decoded=decode(nat);decoded.save(O/'donkey_independent_decode.png');art=Image.open(P/'composite.png').convert('RGBA');need(decoded.tobytes()==Image.open(D/'hud_donkey_native.png').convert('RGBA').tobytes(),'independent decode');need(decoded.getchannel('A').tobytes()==art.getchannel('A').tobytes(),'exact alpha')
def protected(a,b):
 need(a.size==b.size==(256,32),'canvas')
 for y in range(32):
  for x in list(range(56))+list(range(200,256)):need(a.getpixel((x,y))==b.getpixel((x,y)),'protected RGBA')
protected(source,decoded);protected(source,art);blocks=[by*64+bx for by in range(8) for bx in range(64) if not 14<=bx<50]
for b in blocks:need(nat[92+16*b:108+16*b]==old[92+16*b:108+16*b],'protected BC3')
clean=source.copy();clean.paste((0,0,0,0),(56,0,200,32));need(clean.tobytes()==Image.open(P/'clean_reference.png').convert('RGBA').tobytes(),'clean reference')
# Reconstruct full exact glyph art independently from declared font, phrase and palette.
f=ImageFont.truetype(str(font),24,layout_engine=ImageFont.Layout.BASIC);literal=auth['draft_exact'];bb=f.getbbox(literal);m=Image.new('L',(bb[2]-bb[0]+16,bb[3]-bb[1]+16));ImageDraw.Draw(m).text((8-bb[0],8-bb[1]),literal,font=f,fill=255);m=m.crop(m.getbbox());fill=Image.new('L',(m.width+2,m.height+2));fill.paste(m,(1,1));glyph=Image.new('RGBA',fill.size);glyph.putalpha(fill.filter(ImageFilter.MaxFilter(3)));color=Image.new('RGBA',fill.size);dr=ImageDraw.Draw(color);pal=[(255,100,103),(245,53,51),(190,35,37)]
for y in range(color.height):
 t=2*y/(color.height-1);i=min(1,int(t));z=t-i;rgb=tuple(round(pal[i][c]*(1-z)+pal[i+1][c]*z) for c in range(3));dr.line((0,y,color.width,y),fill=(*rgb,255))
color.putalpha(fill);glyph.alpha_composite(color);generated=Image.new('RGBA',(256,32));generated.paste(glyph,((256-glyph.width)//2,(32-glyph.height)//2));need(generated.tobytes()==Image.open(P/'hud_donkey_art.png').convert('RGBA').tobytes(),'exact phrase full artwork');need(generated.getchannel('A').getbbox()==(100,4,156,28),'bbox')
# Apply source-bound exact write recipe with independent bounds/overlap/pin enforcement.
def apply(writes):
 t=bytearray(cur);g=bytearray(cg);used=set();base=ct[name]['ns']+92
 for w in writes:
  i=w['txd_offset'];j=w['jam_offset'];a=bytes.fromhex(w['before_hex']);b=bytes.fromhex(w['after_hex']);need(w['writer']==name and w['size']==len(a)==len(b)==16,'writer/size');need(i==base+16*w['block'] and w['block']//64<8 and 14<=w['block']%64<50 and j==i+4096,'write range');need(not used.intersection(range(i,i+16)),'overlap');need(bytes(t[i:i+16])==a and bytes(g[j:j+16])==a and H(a)==w['before_sha256'] and H(b)==w['after_sha256'],'write preimage');t[i:i+16]=b;g[j:j+16]=b;used.update(range(i,i+16))
 need(bytes(t)==new and bytes(g)==ng,'exact final recipe diff');return bytes(t),bytes(g)
need(plan['baseline_txd_sha256']==H(cur) and plan['baseline_jam_sha256']==H(cg) and plan['spec_sha256']==H((P/'adopted_spec.json').read_bytes()),'recipe pins');apply(plan['writes'])
for path,offset,expected in [(R/'original/Kung Fu Chaos (USA, Asia) (En,Fr,De).iso',230103040,sg),(R/'build/poc_integrated_1010_011/KungFuChaos_Integrated1010_HUD62_FallbackPNG_Dev_011.iso',3478323200,cg)]:
 with path.open('rb') as f:f.seek(offset);need(f.read(len(expected))==expected,'ISO slice')
neg=[]
def reject(name,fn):
 try:fn()
 except (ValueError,struct.error,UnicodeError,IndexError):neg.append(name);return
 raise AssertionError('accepted '+name)
def mutate(b,o,v):r=bytearray(b);r[o:o+len(v)]=v;return bytes(r)
reject('TXD truncated',lambda:txd(new[:-1]));reject('TXD count',lambda:txd(mutate(new,24,b'\xff\xff')));reject('native length',lambda:txd(mutate(new,nt[name]['ns']+88,b'\xff'*4)));reject('zero width',lambda:txd(mutate(new,nt[name]['ns']+80,b'\0\0')));reject('JAM pointer',lambda:jam(mutate(ng,560,b'\xff'*4)));reject('JAM overlap',lambda:jam(mutate(ng,592,ng[564:568])));reject('JAM truncated',lambda:jam(ng[:-1]));reject('duplicate writes',lambda:apply(plan['writes']+[plan['writes'][0]]));reject('omitted write',lambda:apply(plan['writes'][1:]));bad=[dict(x) for x in plan['writes']];bad[0]['before_hex']='ff'*16;reject('stale preimage',lambda:apply(bad));bad=[dict(x) for x in plan['writes']];bad[0]['block']=0;reject('protected write',lambda:apply(bad));badimg=art.copy();r,g,b,a=badimg.getpixel((0,0));need(a==0,'hidden alpha');badimg.putpixel((0,0),((r+1)%256,g,b,a));reject('hidden protected RGB',lambda:protected(source,badimg));reject('wrong canvas',lambda:protected(source,art.crop((0,0,128,32))))
for n,v in nt.items():
 if n==name:continue
 changed=mutate(new,v['ns']+92,bytes([new[v['ns']+92]^1]));group=ng[:4096]+changed+ng[4096+len(changed):];reject('sibling '+n,lambda t=changed,g=group:validate(t,g))
report={'status':'PASS_STATIC_DEVELOPMENT_ONLY','runtime':'NOT_RUN','human_art_approval':False,'distribution_ready':False,'phrase':literal,'semantic_status':'Provisional development adaptation. Animal metaphor loss and possible recurring visual/audio joke remain unresolved; not semantic final approval.','dimensions':[256,32],'freeze_sha256':H((P/'final_hashes.json').read_bytes()),'native_sha256':H(nat),'txd_sha256':H(new),'jam_sha256':H(ng),'frozen_files_verified':len(freeze),'other_native_chunks_unchanged':72,'sibling_members_unchanged':57,'header_UV_descriptor_code_nonchanges':True,'protected_blocks':len(blocks),'protected_RGBA_pixels':3584,'alpha_exact':True,'full_authored_art_independently_reproduced':True,'BC3_RGBA_sha256':H(decoded.tobytes()),'source_first_noop_inverse':'PASS','exact_block_write_recipe':'PASS','archive_payload_extent':[4096+nt[name]['ns']+92,8192],'negative_controls':neg,'whole_ISO_hash_recomputed':False,'source_current_ISO_archive_slices_checked':True}
(O/'donkey_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');print(json.dumps(report,ensure_ascii=True,indent=2))
