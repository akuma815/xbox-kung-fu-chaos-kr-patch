from verify_candidate import *
rows={}
for name in N:
 s,e=ns[name];w,h=fmt(t,s,e);im=Image.frombytes('RGBA',(w,h),decode_bc3(t[s+92:e],w,h));box=im.getchannel('A').getbbox();env=[box[0]//4*4,box[1]//4*4,(box[2]+3)//4*4,(box[3]+3)//4*4];ed=[k for k in range(w*h//16) if env[0]<=k%(w//4)*4<env[2] and env[1]<=k//(w//4)*4<env[3]];ck(env==spec[name]['proposed_edit']['rectangle_half_open'] and ed==spec[name]['proposed_edit']['editable_native_block_indices'],'independent envelope');ck(struct.unpack_from('<I',t,s)[0]==5,'Xbox platform');protected=set(range(w*h//16))-set(ed)
 for k in protected:ck(t[s+92+k*16:s+108+k*16]==nt[s+92+k*16:s+108+k*16],'protected native block')
 rows[name]={'platform':5,'envelope':env,'editable_blocks':len(ed),'protected_blocks':len(protected),'noop_retained_blocks_exact':b''.join(t[s+92+k*16:s+108+k*16] for k in range(w*h//16))==t[s+92:e]}
(O/'bounds.json').write_text(json.dumps(rows,indent=2),'utf8');print('BOUNDS PASS')
