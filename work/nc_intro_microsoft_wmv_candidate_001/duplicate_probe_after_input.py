import ctypes as C, uuid, json, pathlib, struct
O=pathlib.Path(__file__).parent
C.windll.kernel32.SetPriorityClass(C.windll.kernel32.GetCurrentProcess(),0x4000)
H=C.c_long; U=C.c_ulong; P=C.c_void_p
class GUID(C.Structure):
 _fields_=[('b',C.c_ubyte*16)]
def guid(s):return GUID.from_buffer_copy(uuid.UUID(s).bytes_le)
def gs(g):return str(uuid.UUID(bytes_le=bytes(g)))
class MT(C.Structure):
 _fields_=[('major',GUID),('sub',GUID),('fixed',C.c_int),('temp',C.c_int),('sample',U),('fmt',GUID),('unk',P),('size',U),('data',P)]
def call(p,n,args,*values):
 fn=C.WINFUNCTYPE(H,P,*args)(C.cast(p,C.POINTER(C.POINTER(P))).contents[n]);return fn(p,*values)
def chk(label,hr):
 print(label,hex(hr&0xffffffff),flush=True)
 if hr<0:raise RuntimeError(label+' '+hex(hr&0xffffffff))
def query(p,s):
 q=P();h=call(p,0,[C.POINTER(GUID),C.POINTER(P)],C.byref(guid(s)),C.byref(q));return h,q
ole=C.OleDLL('ole32');ole.CoInitializeEx.argtypes=[P,U];ole.CoCreateInstance.argtypes=[C.POINTER(GUID),P,U,C.POINTER(GUID),C.POINTER(P)]
ole.CoTaskMemFree.argtypes=[P]
chk('CoInitializeEx',ole.CoInitializeEx(None,0))
p=P();chk('Create WMV8 DMO',ole.CoCreateInstance(C.byref(guid('7e320092-596a-41b2-bbeb-175d10504eb6')),None,1,C.byref(guid('d8ad0f58-5494-4102-97c5-ec798e59bcf4')),C.byref(p)))
R={'interfaces':{},'types_before':[],'types_after':[]}
refs=[p]
for name,g in [('IPropertyBag','55272a00-42cb-11ce-8135-00aa004bb851'),('IPropertyStore','886d8eeb-8cf2-4446-8d02-cdba1dbdcf99'),('IWMCodecPrivateData','73f0be8e-57f7-4f01-aa66-9f57340cfe0e')]:
 h,q=query(p,g);R['interfaces'][name]=hex(h&0xffffffff)
 if h>=0:refs.append(q)
 if name=='IWMCodecPrivateData':priv=q
def types(key):
 for i in range(8):
  m=MT();h=call(p,7,[U,U,C.POINTER(MT)],0,i,C.byref(m))
  if h<0:R[key+'_end']=hex(h&0xffffffff);break
  data=C.string_at(m.data,m.size) if m.size else b''
  R[key].append({'index':i,'subtype':gs(m.sub),'format':gs(m.fmt),'size':m.size,'hex':data.hex()})
  if m.data:ole.CoTaskMemFree(m.data)
  if m.unk:call(m.unk,2,[])
types('types_before')
# VIDEOINFOHEADER: RECTs(32), bitrate/error(8), AvgTimePerFrame(8), BITMAPINFOHEADER(40).
w,h=640,368;frame_ticks=333667
vi=bytes(32)+struct.pack('<IIqIiiHHIIiiII',0,0,frame_ticks,40,w,h,1,12,int.from_bytes(b'I420','little'),w*h*3//2,0,0,0,0)
assert len(vi)==88
b=C.create_string_buffer(vi)
m=MT(guid('73646976-0000-0010-8000-00aa00389b71'),guid('30323449-0000-0010-8000-00aa00389b71'),1,0,w*h*3//2,guid('05589f80-c356-11ce-bf01-00aa0055595a'),None,len(vi),C.cast(b,P))
chk('SetInputType I420',call(p,8,[U,C.POINTER(MT),U],0,C.byref(m),0))
qhr,bag=query(p,'55272a00-42cb-11ce-8135-00aa004bb851');chk('QI PropertyBag',qhr)
variant=C.create_string_buffer(24);struct.pack_into('<H',variant,0,11);struct.pack_into('<h',variant,8,-1)
hr=call(bag,4,[C.c_wchar_p,P],'_PRODUCEDUMMYFRAMES',variant);chk('_PRODUCEDUMMYFRAMES=true',hr);R['PRODUCEDUMMYFRAMES_true_hresult']=hex(hr&0xffffffff);call(bag,2,[])



types('types_after')
selected=next(t for t in R['types_after'] if t['subtype'].startswith('32564d57'))
v=bytearray.fromhex(selected['hex']);struct.pack_into('<I',v,32,1768448);struct.pack_into('<H',v,62,24);struct.pack_into('<I',v,68,706560)
ob=C.create_string_buffer(bytes(v));out=MT(guid('73646976-0000-0010-8000-00aa00389b71'),guid(selected['subtype']),0,1,0,guid(selected['format']),None,len(v),C.cast(ob,P))
chk('SetPartialOutputType WMV2',call(priv,3,[C.POINTER(MT)],C.byref(out)))
n=U();chk('GetPrivateData size',call(priv,4,[P,C.POINTER(U)],None,C.byref(n)))
xb=C.create_string_buffer(n.value);chk('GetPrivateData',call(priv,4,[P,C.POINTER(U)],xb,C.byref(n)))
extra=xb.raw[:n.value];R['private_data']=extra.hex();print('PRIVATE DATA',extra.hex(),flush=True)
full=C.create_string_buffer(bytes(v)+extra);out.data=C.cast(full,P);out.size=len(v)+len(extra)
chk('SetOutputType WMV2',call(p,9,[U,C.POINTER(MT),U],0,C.byref(out),0))
cur=MT();chk('GetOutputCurrentType',call(p,11,[U,C.POINTER(MT)],0,C.byref(cur)));R['current_output_type_hex']=C.string_at(cur.data,cur.size).hex();ole.CoTaskMemFree(cur.data)
R['output_type_set']=True
R['output_videoinfoheader_hex']=(bytes(v)+extra).hex()
R['output_bitmap']={'biSize':struct.unpack_from('<I',v,48)[0],'width':struct.unpack_from('<i',v,52)[0],'height':struct.unpack_from('<i',v,56)[0],'planes':struct.unpack_from('<H',v,60)[0],'bit_count':struct.unpack_from('<H',v,62)[0],'compression':bytes(v[64:68]).decode('ascii'),'biSizeImage':struct.unpack_from('<I',v,68)[0],'bitrate':struct.unpack_from('<I',v,32)[0],'frame_ticks':struct.unpack_from('<q',v,40)[0]}
# Six generated frames only. Minimal in-process IMediaBuffer implementation.
class Buffer:
 def __init__(self,capacity):
  self.mem=(C.c_ubyte*capacity)();self.length=0;self.refs=1
  def qi(this,g,outptr):
   if gs(g.contents) in ['00000000-0000-0000-c000-000000000046','59eff8b9-938c-4a26-82f2-95cb84cdc837']:outptr[0]=self.ptr;self.refs+=1;return 0
   outptr[0]=None;return -2147467262
  def add(this):self.refs+=1;return self.refs
  def release(this):self.refs-=1;return self.refs
  def setlen(this,n):
   if n>capacity:return -2147024809
   self.length=n;return 0
  def maxlen(this,out):out[0]=capacity;return 0
  def getbuf(this,data,size):
   if data:data[0]=C.cast(self.mem,P)
   if size:size[0]=self.length
   return 0
  self.callbacks=[C.WINFUNCTYPE(H,P,C.POINTER(GUID),C.POINTER(P))(qi),C.WINFUNCTYPE(U,P)(add),C.WINFUNCTYPE(U,P)(release),C.WINFUNCTYPE(H,P,U)(setlen),C.WINFUNCTYPE(H,P,C.POINTER(U))(maxlen),C.WINFUNCTYPE(H,P,C.POINTER(P),C.POINTER(U))(getbuf)]
  self.vtable=(P*6)(*[C.cast(f,P).value for f in self.callbacks]);self.obj=(P*1)(C.cast(self.vtable,P).value);self.ptr=C.cast(self.obj,P)
class OB(C.Structure):
 _fields_=[('buffer',P),('status',U),('time',C.c_longlong),('length',C.c_longlong)]
inc=U();ouc=U();chk('GetStreamCount',call(p,3,[C.POINTER(U),C.POINTER(U)],C.byref(inc),C.byref(ouc)));R['stream_counts']=[inc.value,ouc.value]
size=U();align=U();chk('GetOutputSizeInfo',call(p,13,[U,C.POINTER(U),C.POINTER(U)],0,C.byref(size),C.byref(align)));R['output_buffer_requirement']={'size':size.value,'alignment':align.value}
outbuf=Buffer(max(size.value,1024*1024));inbuf=Buffer(w*h*3//2);packets=[];R['packets']=[]
def drain():
 for k in range(16):
  outbuf.length=0;obs=(OB*ouc.value)();obs[0].buffer=outbuf.ptr;status=U()
  hr=call(p,22,[U,U,C.POINTER(OB),C.POINTER(U)],1,ouc.value,obs,C.byref(status))
  if hr<0:chk('ProcessOutput',hr)
  print('OUTPUT',hr,outbuf.length,obs[0].status,obs[0].time,flush=True)
  if outbuf.length:
   payload=bytes(outbuf.mem[:outbuf.length]);packets.append(payload);R['packets'].append({'size':len(payload),'status':obs[0].status,'time':obs[0].time,'duration':obs[0].length})
  if hr==1 or not(obs[0].status&0x1000000):break
chk('AllocateStreamingResources',call(p,18,[]))
raw=(O/'rendered_i420.yuv').open('rb')
for frame in range(12):
 data=bytes([16])*(w*h)+bytes([128])*(w*h//2)
 C.memmove(inbuf.mem,data,len(data));inbuf.length=len(data)
 timestamp=round(frame*1001*10000000/30000);duration=round((frame+1)*1001*10000000/30000)-timestamp
 chk('ProcessInput '+str(frame),call(p,21,[U,P,U,C.c_longlong,C.c_longlong],0,inbuf.ptr,6,timestamp,duration));drain()
raw.close()
chk('Discontinuity',call(p,17,[U],0));drain();R['approved_input_frames']=693
chk('FreeStreamingResources',call(p,19,[]))
# Validate the produced packets independently in existing local PyAV, no playback.
import sys
sys.path.insert(0,str(O.parent/'local_asr_tooling_001/venv/Lib/site-packages'))
import av
decoder=av.CodecContext.create('wmv2','r');decoder.extradata=extra;decoder.width=w;decoder.height=h
decoded=[]
with (O/'duplicate_probe_after_input_packets.bin').open('wb') as pf:
 for payload in packets:pf.write(struct.pack('<I',len(payload))+payload)
for payload in packets:decoded.extend(decoder.decode(av.Packet(payload)))
decoded.extend(decoder.decode(None));R['software_decoded_frames']=len(decoded)
R['decoded_geometry']=[[f.width,f.height,str(f.format.name)] for f in decoded]
(O/'duplicate_probe_after_input.json').write_text(json.dumps(R,indent=2))
assert len(decoded)==12
(O/'duplicate_probe_after_input.json').write_text(json.dumps(R,indent=2))
print('693 output frames decoded',flush=True)
for q in reversed(refs):call(q,2,[])
ole.CoUninitialize()
