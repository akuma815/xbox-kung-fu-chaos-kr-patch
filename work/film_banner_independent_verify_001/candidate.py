import sys,json,copy
import numpy as np
from PIL import Image
from verify import *
def check(t,j,nt,nj,writes):
 a,z=member(j);ck(j[a:z]==t,'baseline member');ck(len(t)==len(nt) and len(j)==len(nj),'truncation/append');ns=natives(t);ck(natives(nt)==ns and member(nj)==(a,z),'container geometry');spec=js('work/film_banner_native_plan_001/source_and_noop.json');en={x['name']:set(x['proposed_edit']['editable_native_block_indices']) for x in spec['english']};expected=bytearray(t);used=set()
 for wr in writes:
  name=wr['writer'];ck(name in N,'unregistered writer');k=wr['block'];ck(type(k)==int and k in en[name],'protected block write');s,e=ns[name];off=s+92+k*16;ck(wr['txd_offset']==off and wr['jam_offset']==a+off and wr['size']==16,'write coordinate');ck(off not in used,'overlapping write');used.add(off);before=bytes.fromhex(wr['before_hex']);after=bytes.fromhex(wr['after_hex']);ck(len(before)==len(after)==16 and before==t[off:off+16] and before!=after,'source/length');ck(H(before)==wr['before_sha256'] and H(after)==wr['after_sha256'],'write pins');expected[off:off+16]=after
 ck(nt==expected,'unregistered or missing final difference');ck(nj==j[:a]+nt+j[z:],'non-target JAM difference');return ns

def main():
 dest=Path(sys.argv[1]);tag=sys.argv[2];base=js('work/film_banner_native_plan_001/source_and_noop.json')['current_baseline'];t=(R/base['txd']).read_bytes();j=(R/base['jam']).read_bytes();ck(H(t)==base['txd_sha256'] and H(j)==base['jam_sha256'],'baseline');nt=(dest/'global_en.txd').read_bytes();nj=(dest/'global_en.group').read_bytes();plan=json.loads((dest/'write_plan.json').read_text('utf8'));ws=plan['writes'];ns=check(t,j,nt,nj,ws);neg={}
 def reject(label,fn):
  try:fn()
  except (ValueError,KeyError,TypeError,struct.error) as ex:neg[label]=str(ex)
  else:raise ValueError('NEGATIVE ACCEPTED '+label)
 def flip(b,k):return b[:k]+bytes([b[k]^1])+b[k+1:]
 a,z=member(j);s,e=ns[N[0]]
 for label,k in [('TXD header',20),('native header',s+72),('protected block',s+92),('sibling',ns['fe_locked'][0]+92)]:reject(label,lambda k=k:check(t,j,flip(nt,k),nj,ws))
 reject('JAM header',lambda:check(t,j,nt,flip(nj,20),ws));reject('JAM padding',lambda:check(t,j,nt,flip(nj,len(nj)-1),ws));reject('truncation',lambda:check(t,j,nt[:-1],nj,ws));reject('tail',lambda:check(t,j,nt+b'x',nj,ws))
 if ws:
  reject('overlap',lambda:check(t,j,nt,nj,ws+[ws[0]]));reject('unregistered',lambda:check(t,j,nt,nj,ws[1:]));bad=copy.deepcopy(ws);bad[0]['before_hex']='ff'*16;reject('stale source',lambda:check(t,j,nt,nj,bad))
 metrics={};sheet=Image.new('RGB',(1536,5*192),(24,24,24))
 for row,name in enumerate(N):
  s,e=ns[name];w,h=fmt(nt,s,e);old=np.frombuffer(decode_bc3(t[s+92:e],w,h),np.uint8).reshape(h,w,4);native=Image.frombytes('RGBA',(w,h),decode_bc3(nt[s+92:e],w,h));arr=np.array(native);pl=next(x for x in js('work/film_banner_native_plan_001/source_and_noop.json')['english'] if x['name']==name);l,u,r,d=pl['proposed_edit']['rectangle_half_open'];out=np.ones((h,w),bool);out[u:d,l:r]=False;ck(np.array_equal(old[out],arr[out]),'protected RGBA including hidden RGB');ck(np.max(abs(arr.astype(int)-np.array(Image.frombytes('RGBA',(w,h),nt[s+92:e],'bcn',(3,'DXT5'))).astype(int)))<=1,'independent Pillow crosscheck')
  if not plan['selection']:continue
  selected=plan['selection']['assets'][name];path=R/selected['path'];ck(H(path.read_bytes())==selected['sha256'],'selected input pin');im=Image.open(path);ck(im.mode=='RGBA' and im.size==(w,h),'RGBA input');art=np.array(im);ck(not art[:,:,3][out].any(),'alpha spill before restoration');ck(plan['selection']['alpha_mode']=='straight','straight alpha contract');ck(np.array_equal(np.array(Image.open(dest/(name+'_native.png'))),arr),'native preview');clean=old.copy();clean[u:d,l:r]=0;ck(np.array_equal(np.array(Image.open(dest/(name+'_clean_reference.png'))),clean),'clean reference');prepared=old.copy();prepared[u:d,l:r]=art[u:d,l:r];visible=(prepared[:,:,3]>0)|(arr[:,:,3]>0);af=arr.astype(float);pf=prepared.astype(float);comps={}
  for col,bg in enumerate([0,24,255]):
   f=lambda x:(x[:,:,:3]*x[:,:,3,None]+bg*(255-x[:,:,3,None]))/255
   err=abs(f(af)-f(pf));comps[str(bg)]={'mean_all':float(err.mean()),'mean_visible':float(err[visible].mean()),'p95_visible':float(np.percentile(err[visible],95)),'max':float(err.max())}
   for k,px in enumerate([old,prepared,arr]):
    pic=Image.alpha_composite(Image.new('RGBA',(w,h),(bg,bg,bg,255)),Image.fromarray(px)).convert('RGB');sheet.paste(pic,(col*512,row*192+k*64))
  metrics[name]={'protected_pixels':int(out.sum()),'input_rgba_sha256':H(im.tobytes()),'native_rgba_sha256':H(arr.tobytes()),'alpha_max_error':int(abs(af[:,:,3]-pf[:,:,3]).max()),'composites':comps}
 if plan['selection']:
  with (O/(tag+'_composites.png')).open('xb') as f:sheet.save(f,format='PNG')
 result={'candidate':str(dest.relative_to(R)),'txd_sha256':H(nt),'group_sha256':H(nj),'changed_bytes':sum(x!=y for x,y in zip(t,nt)),'disjoint_writes':len(ws),'complete_diff_account':True,'negative_controls':neg,'metrics':metrics,'runtime':'NOT_RUN'}
 with (O/(tag+'.json')).open('x',encoding='utf8') as f:json.dump(result,f,ensure_ascii=False,indent=2)
 print(json.dumps(result,ensure_ascii=True))
if __name__=='__main__':main()
