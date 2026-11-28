import pathlib,json,hashlib
from PIL import Image,ImageChops
D=pathlib.Path(__file__).parent; P=D.parent/'intro_en_transcription_001'; root=D.parent.parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,o):(D/n).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf-8')
samples=json.loads((D/'samples.json').read_text()); old=json.loads((P/'source_stills.json').read_text()); by={r['frame']:r for r in samples}
checks=[]
for r in old:
 s=by[r['index']]; equal=ImageChops.difference(Image.open(P/r['file']).convert('RGB'),Image.open(D/s['file']).convert('RGB')).getbbox() is None
 assert equal;checks.append({'frame':r['index'],'old':r['file'],'new':s['file'],'pixel_equal':equal})
save('overlap_pixel_check.json',checks)
rows=[('production','Golden Marvellous Productions',[7],['Golden Marvellous Productions'],[62,259,370,290]),('film_credit','PRESENTS A SHAO TING FILM',[9,10,11],['PRESENTS','A','SHAO TING','FILM'],[278,95,594,290]),('master','STARRING MASTER SHO-YU',[20,21],['STARRING','MASTER','SHO-YU'],[363,115,558,262]),('candi','CANDI ROLL',[29,30,31],['CANDI ROLL'],[56,243,296,282]),('xui','XUI TAN SOUR',[29,30,31],['XUI TAN','SOUR'],[400,57,573,132]),('ninja','NINJA FU HIYA',[36,37],['NINJA','FU HIYA'],[84,144,257,214]),('chop','CHOP & STYX',[48,49],['CHOP','&','STYX'],[82,224,190,332]),('monkey','MONKEY THE MONKEY GOD',[48,49],['MONKEY','THE','MONKEY GOD'],[379,43,585,138]),('captain','CAPTAIN WON TON',[62,63],['CAPTAIN','WON TON'],[50,232,233,305]),('lucy','LUCY CANNON',[62,63],['LUCY','CANNON'],[414,57,574,134])]
inv=[]
for id,txt,ns,lines,box in rows:
 ev=[samples[n-1] for n in ns];inv.append({'id':id,'source_text':txt,'source_lines':lines,'evidence':ev,'approx_bbox_first_evidence_xyxy':box,'case_note':'Small-cap display normalized to uppercase, except mixed-case production credit. Raster is authoritative.','readability':'Confirmed spelling; SHO-YU has one dash-like separator, ASCII hyphen transcription does not identify source Unicode.','status':'Source wording resolved; localization treatment and approved target wording unresolved.','timing':'Discrete source PTS observations only, not onset/out bounds or contiguous readability proof.','overlap':'Text is on textured red artwork beside portraits/emblem, not a source letterbox. Transitions may move/occlude it.'})
save('inventory.json',inv)
save('coverage.json',{'source_decoded_frame_denominator':1544,'current_decode_traverses_source':True,'saved_and_visually_reviewed_indices':[r['frame'] for r in samples],'unique_reviewed':len(samples),'prior_eight_all_in_current':True,'unreviewed':1544-len(samples),'coverage_percent':len(samples)/1544*100,'selection':'Nearest actual native PTS to integer requests 0..65 seconds, deduplicated. 66 requests yield 65 images. Not exactly one frame every second; native held-card PTS gaps remain.','source_last_pts_seconds':65.198,'source_audio_length_context_seconds':68.2666667,'not_claimed':['Exhaustive text population','Frame-exact cue envelope','Runtime display end','No speech']})
identity=json.loads((P/'source_identity.json').read_text()); routes=[]
for r in identity['routes']:
 p=pathlib.Path(r['file']); h=sha(p);assert h==r['sha256'];routes.append({'file':str(p),'sha256':h,'text':p.read_text()})
save('consumer_verification.json',{'source_sha256':sha(P/'source_verified.wmv'),'source_extent':identity['extent'],'routes':routes,'claim':'Static extracted FES selection verified; not runtime execution. Only these two FES files were read; named return targets not opened.'})
pins=json.loads((D/'input_pins.json').read_text()); save('input_integrity_after.json',{p:{'before':h,'after':sha(pathlib.Path(p)),'unchanged':h==sha(pathlib.Path(p))} for p,h in pins.items()})
print('inventory',len(inv),'coverage',len(samples),'old/new pixel equality',len(checks))
