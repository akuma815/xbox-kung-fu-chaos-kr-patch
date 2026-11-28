import hashlib,io,json,math,struct
from PIL import Image,ImageDraw
def need(c,m):
    if not c:raise ValueError(m)

def sha(b):return hashlib.sha256(b).hexdigest()

def js(o):return (json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()

def checked(p,h):
    b=p.read_bytes();need(sha(b)==h,'Input identity mismatch: '+str(p));return b

def cp(r):return int.from_bytes(r[22:24],'little')

def records(b):
    need(len(b)>=28,'Truncated ABC');n=int.from_bytes(b[24:28],'little')
    need(1<=n<=65536 and len(b)==28+24*n,'ABC extent')
    rs=[b[i:i+24] for i in range(28,len(b),24)];codes=[cp(r) for r in rs[1:]]
    need(codes==sorted(set(codes)),'ABC ordering/duplicates');return rs

def lookup(rs,c):
    lo,hi=1,len(rs)-1
    while lo<=hi:
        m=(lo+hi)//2;k=cp(rs[m])
        if k==c:return rs[m]
        if c<k:hi=m-1
        else:lo=m+1
    raise ValueError('Missing required glyph U+%04X; fallback forbidden'%c)

def support(r):
    u,v,U,V=struct.unpack_from('<4f',r)
    need(all(math.isfinite(x) and 0<=x<=1 for x in (u,v,U,V)) and u<U and v<V,'UV bounds')
    return max(0,math.floor(u*512-.5)),max(0,math.floor(v*2048-.5)),min(512,math.floor(U*512-.5)+2),min(2048,math.floor(V*2048-.5)+2)

def chunks(b,a,z):
    out=[]
    while a<z:
        need(a+12<=z,'Chunk header');k,n,v=struct.unpack_from('<3I',b,a);end=a+12+n
        need(end<=z,'Chunk overflow');out.append((k,a,end,v));a=end
    need(a==z,'Chunk extent');return out

def native(b,f):
    top=chunks(b,0,len(b));need(len(top)==1 and top[0][0]==21,'Native root')
    kids=chunks(b,12,len(b));need([k[0] for k in kids]==[1,3] and kids[-1][2]-kids[-1][1]==12,'Native children')
    need(struct.unpack_from('<I',b,24)[0]==5 and b[32:64].split(b'\0')[0]==('fe_font_'+f).encode(),'Native identity')
    need(struct.unpack_from('<IHHHHBBBBI',b,96)==(1280,1,0,512,2048,32,1,4,15,1048576),'Native header')
    need(len(b)==1048704 and kids[0][2]==len(b)-12,'Native extent');return b[116:-12]

def slot_xy(p,s):
    need(type(s) is int and 0<=s<p['capacity'],'Cell capacity overflow')
    return s%p['cols']*p['cw'],p['oldh']+s//p['cols']*p['ch']

def allocate(p,old):
    """Append only to whole cells disjoint from every inherited sample support.
    An empty alpha gutter may still carry sampled RGB. Reserving its whole cell
    avoids a compressor special case and preserves all four channels exactly.
    """
    boxes=[support(r) for r in old];available=[];reserved=[]
    for slot in range(p['capacity']):
        if slot in p['prior_slots']:continue
        x,y=slot_xy(p,slot);box=(x,y,x+p['cw'],y+p['ch'])
        hits=[dict(codepoint=cp(r),support=list(z)) for r,z in zip(old,boxes) if box[0]<z[2] and z[0]<box[2] and box[1]<z[3] and z[1]<box[3]]
        if hits:reserved.append(dict(slot=slot,allocation=list(box),inherited_supports=hits))
        else:available.append(slot)
    need(len(available)>=p['delta'],'Safe append capacity overflow')
    return available[:p['delta']],reserved,len(available)-p['delta']

def raster(font,c,cmap,p):
    need(c in cmap and cmap[c]!='.notdef','Missing CMAP U+%04X'%c)
    w,h=p['cw'],p['ch'];canvas=Image.new('RGBA',(3*w,3*h),(255,255,255,0))
    ImageDraw.Draw(canvas).text((w+2,h+5),chr(c),font=font,fill='white');box=canvas.getchannel('A').getbbox()
    need(box is not None,'Empty glyph');box=[box[0]-w,box[1]-h,box[2]-w,box[3]-h]
    need(0<box[0]<box[2]<w and 0<box[1]<box[3]<p['sh'],'Clipped raster')
    return canvas.crop((w,h,2*w,2*h)),box

def encode_bc3(im):
    b=io.BytesIO();im.save(b,format='DDS',pixel_format='DXT5');raw=b.getvalue()
    need(raw[:4]==b'DDS ' and raw[84:88]==b'DXT5' and len(raw)==128+im.width*im.height,'BC3 encoding');return raw[128:]

def writers(src,p,slot,tile,c):
    x,y=slot_xy(p,slot);w,h=p['cw'],p['ch'];need(len(tile)==w*h and x%4==y%4==0,'Cell alignment')
    span=w//4*16
    return [dict(offset=(y//4+k)*2048+x//4*16,length=span,slot=slot,codepoint=c,expected_sha256=sha(src[(y//4+k)*2048+x//4*16:(y//4+k)*2048+x//4*16+span]),data=tile[k*span:(k+1)*span]) for k in range(h//4)]

def apply_writes(src,ws,p,slots):
    need(len(slots)==p['delta'] and len(set(slots))==len(slots) and all(0<=s<p['capacity'] and s not in p['prior_slots'] and s not in p['protected_slots'] for s in slots),'Unsafe planned slot set')
    allowed={((slot_xy(p,s)[1]//4+k)*128+slot_xy(p,s)[0]//4)*16 for s in slots for k in range(p['ch']//4)}
    need(len(ws)==p['delta']*(p['ch']//4),'Missing/extra cell writers')
    end=0;out=bytearray(src)
    for w in sorted(ws,key=lambda w:w['offset']):
        o,n=w['offset'],w['length'];need(o in allowed and o>=end and n==p['cw']//4*16 and len(w['data'])==n,'Protected/overlap/invalid writer')
        need(sha(src[o:o+n])==w['expected_sha256'],'Writer source mismatch');out[o:o+n]=w['data'];end=o+n
    need(len({w['offset'] for w in ws})==len(allowed),'Incomplete writer ownership');return bytes(out)

def png(im):
    b=io.BytesIO();im.save(b,format='PNG');return b.getvalue()
