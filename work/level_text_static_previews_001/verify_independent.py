"""Independent scalar BC3/math/blend calculations; renderer is system under test.

No renderer math helpers are used to derive expected values. This is a second
implementation, not an independent human review or runtime GPU verification.
"""
import pathlib,struct,hashlib,json,math,re,argparse
import numpy as np
from PIL import Image
import render_core as actual
H=pathlib.Path(__file__).resolve().parent;P=H.parents[1]
F=lambda v:struct.unpack('<f',struct.pack('<f',v))[0]
sha=lambda b:hashlib.sha256(b).hexdigest()

def decode(data,w,h):
    def rgb(v):
        r,g,b=v>>11,(v>>5)&63,v&31
        return [(r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2)]
    out=np.zeros((h,w,4),np.uint8)
    for by in range(h//4):
        for bx in range(w//4):
            z=data[(by*(w//4)+bx)*16:][:16];a0,a1=z[:2];aa=[a0,a1]
            aa+=([((7-i)*a0+i*a1)//7 for i in range(1,7)] if a0>a1 else [((5-i)*a0+i*a1)//5 for i in range(1,5)]+[0,255])
            ab=int.from_bytes(z[2:8],'little');c0,c1,cb=struct.unpack('<HHI',z[8:]);cc=[rgb(c0),rgb(c1)]
            cc+=[[(2*cc[0][k]+cc[1][k])//3 for k in range(3)],[(cc[0][k]+2*cc[1][k])//3 for k in range(3)]]
            for n in range(16):out[by*4+n//4,bx*4+n%4]=cc[(cb>>(2*n))&3]+[aa[(ab>>(3*n))&7]]
    return out

def verify():
    checks=[]
    def check(v,name):
        checks.append({'check':name,'pass':bool(v)})
        if not v:raise AssertionError(name)
    d=actual.load_inputs()
    abc=(P/'work/simple_expanded_candidate_003/assets/fe_font_simple.abc').read_bytes()
    g={r[7]:r for r in [struct.unpack_from('<4f3hH',abc,o) for o in range(52,len(abc),24)]}
    xbe=(P/'extracted/disc/default.xbe').read_bytes()
    icons={e['index']:struct.unpack_from('<4f3hH',xbe,e['file_offset']) for e in d['prior']['action_icon_evidence']['icon_records']}
    def expected(text,config,scale,spacing,center,rect):
        row_tokens=[re.findall(r'\\[hfar sjtgbx]|[^\\]',s.replace('\n','')) for s in text.split('\\n')]
        def rec(t):
            if len(t)==1:return g[ord(t)]
            r=icons[config[t]];return (*r[:4],*(v*23 for v in r[4:7]),r[7])
        scale=F(scale);spacing=F(spacing);widths=[F(sum(rec(t)[4]+rec(t)[6] for t in row)*scale) for row in row_tokens]
        h=23.
        for _ in row_tokens[1:]:h=F(h+23*spacing)
        h=F(h*scale);over=max(widths)>rect[2]-rect[0] or h>rect[3]-rect[1];y=F(center[1]-h/2);rr=[];qq=[]
        for row,w in zip(row_tokens,widths):
            pen=float(math.floor(rect[0] if over else center[0]-w/2));begin=pen
            for t in row:
                r=rec(t);pen=F(pen+r[4]*scale);x=pen;pen=F(pen+r[6]*scale);op=1.
                if over and x>rect[2]:op=0.
                if over and pen>rect[2]:op=F(op*F(.4))
                qq.append((t,x,y,F(r[5]*scale),F(23*scale),op))
            rr.append((w,begin,y,pen));y=F(y+23*scale*spacing)
        return h,over,rr,qq
    nmodels=0
    for e in d['instructions']+d['descriptions']:
        subtitle=e in d['descriptions'];scale,spacing=(.8,1.) if subtitle else (1.,1.2)
        cy=F(480*F(.82)) if subtitle else 220.8;center=(320.,cy);rect=(0.,F(cy-100),640.,F(cy+100)) if subtitle else (0.,-19.2,640.,460.8)
        # Enumerate source tables independently; group identical mappings.
        used=sorted(set(re.findall(r'\\[hfar sjtgbx]',e['draft_text'])));choices={}
        for table in d['prior']['action_icon_evidence']['tables']:
            raw=struct.unpack('<30I',bytes.fromhex(table['raw_hex']))
            for selector in range(3):
                mapping={t:raw[3*next(a['action_index'] for a in d['prior']['action_icon_evidence']['actions'] if a['token']==t)+selector] for t in used};choices[tuple(mapping.items())]=mapping
        for config in choices.values():
            nmodels+=1;exp=expected(e['draft_text'],config,scale,spacing,center,rect);got=actual.layout(e['draft_text'],d['glyphs'],d['icons'],config,scale,spacing,center,rect)
            check(exp[:2]==(got['height'],got['overflow']),e['id']+' height/overflow')
            check(exp[2]==[(r['width'],r['start_x'],r['y'],r['pen_end']) for r in got['rows']],e['id']+' row geometry')
            check(exp[3]==[(q['token'],q['x'],q['y'],q['width'],q['height'],q['opacity']) for q in got['items']],e['id']+' glyph geometry')
    bc3_results=[]
    for name,data,w,h in [('font',(P/'work/simple_expanded_candidate_003/assets/atlas.bc3').read_bytes(),512,2048),('icons',(P/'extracted/jam/global_en/global_en.txd').read_bytes()[177296:177296+16384],128,128)]:
        scalar=decode(data,w,h);ref=np.asarray(Image.frombytes('RGBA',(w,h),data,'bcn',3));diff=np.abs(scalar.astype(int)-ref.astype(int))
        check(not np.any(diff),name+' full scalar BC3')
        bc3_results.append({'name':name,'width':w,'height':h,'pixels':w*h,'payload_sha256':sha(data),'scalar_RGBA_sha256':sha(scalar.tobytes()),'different_channels':int(np.count_nonzero(diff))})
    def scalar_sample(tex,uv,x,y,w,h,px,py):
        hh,ww=tex.shape[:2];u=ww*(uv[0]+(uv[2]-uv[0])*(px+.5-x)/w)-.5;v=hh*(uv[1]+(uv[3]-uv[1])*(py+.5-y)/h)-.5
        ix,iy=math.floor(u),math.floor(v);fx,fy=u-ix,v-iy
        return [sum(float(tex[min(hh-1,max(0,iy+dy)),min(ww-1,max(0,ix+dx)),k])*(fx if dx else 1-fx)*(fy if dy else 1-fy) for dx in (0,1) for dy in (0,1)) for k in range(4)]
    tex=np.array([[[x*31,y*43,(x+y)*17,(x*53+y*29)%256] for x in range(7)] for y in range(5)],np.uint8)
    for uv in [(0,0,1,1),(.12,.17,.79,.88)]:
        box,s=actual.sample_quad(tex,uv,2.2,1.7,9,8);err=0.
        for y in range(box[1],box[3]):
            for x in range(box[0],box[2]):err=max(err,max(abs(a-b) for a,b in zip(s[y-box[1],x-box[0]],scalar_sample(tex,uv,2.2,1.7,9,8,x,y))))
        check(err<1e-10,'independent bilinear W*U/H*V '+str(uv))
    style={'index':23,'text_rgba':[90,60,20,255],'shadow_rgba':[0,0,0,210]}
    items=[dict(kind=k,uv=[0,0,1,1],x=x,y=2.2,width=8.,height=7.,opacity=o,row_1based=1) for k,x,o in [('font',2.3,1.),('icons',7.1,.4)]]
    im,_=actual.render_scene({'items':items,'authored_row_count':1},style,{'font':tex,'icons':tex});pix=np.asarray(im);err=0
    for py in range(1,13):
        for px in range(1,19):
            dst=[232.]*3
            for q in items:
                for shadow in (True,False):
                    x=q['x']+(1.5 if shadow else 0);y=q['y']+(1.5 if shadow else 0)
                    if not(x<=px+.5<x+q['width'] and y<=py+.5<y+q['height']):continue
                    color=([0,0,0,255] if shadow else [255]*4) if q['kind']=='icons' else style['shadow_rgba' if shadow else 'text_rgba']
                    s=scalar_sample(tex,q['uv'],x,y,q['width'],q['height'],px,py);mod=[round(s[k]*color[k]/255*(q['opacity'] if k==3 else 1)) for k in range(4)];alpha=mod[3]/255;dst=[mod[k]*alpha+dst[k]*(1-alpha) for k in range(3)]
            err=max(err,max(abs(round(dst[k])-int(pix[py,px,k])) for k in range(3)))
    check(err==0,'scalar per-glyph source-over and icon tint')
    artifact=H/'models.json';composition_count=0
    if artifact.exists():
        models=json.loads(artifact.read_bytes())
        for m in models:
            geom=m['geometry']
            if 'blocks' not in geom:continue
            composition_count+=1;bb={b['slot']:b for b in geom['blocks']};hh={s:b['geometry']['height'] for s,b in bb.items()};ww={s:b['geometry']['width'] for s,b in bb.items()};ss=[s for s in (0,2,3) if s in bb]
            total=F(sum(hh[s] for s in ss)+15*(len(ss)-1));check(geom['height']==total,m['model_id']+' composition height')
            cursor=0.
            for s in ss:
                y=F(cursor+hh[s]/2-total/2);x=F(-(ww[1]+15)/2) if s==0 and 1 in bb else 0.
                check(bb[s]['offset']==[x,y],m['model_id']+' slot'+str(s)+' offset');cursor=F(cursor+hh[s]+15)
            if 1 in bb:check(bb[1]['offset']==[F((ww[0]+15)/2),F(hh[0]-hh[1]/2-total/2)],m['model_id']+' number offset')
            if m['model_id'].startswith('mode3_closing'):check(set(bb)=={0,3} and m['mode']==3,m['model_id']+' no combat/counter')
            if m['kind']=='unvalidated_crossproducts':check('NOT MODE3 CLOSING' in m['condition'] and m['mode']==0,m['model_id']+' segregated synthetic claim')
        manifest=json.loads((H/'manifest.json').read_bytes())
        for path,digest in manifest['payload_hashes'].items():check(sha((H/path).read_bytes())==digest,'artifact '+path)
    return {'status':'PASS','independent_algorithm_checks':len(checks),'individual_geometry_variants':nmodels,'composition_geometry_variants':composition_count,'scalar_blend_max_pixel_difference':err,'full_BC3_checks':bc3_results,'checks':checks,'runtime_verified':False,'human_design_approval':False,'verification_code_sha256':sha(pathlib.Path(__file__).read_bytes()),'limits':['Independent scalar implementation within same task; not separate human review.','Exact CPU mathematical/pixel agreement only, no runtime/GPU/render lifecycle or safe-area proof.']}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check-existing',action='store_true');args=ap.parse_args();report=verify();b=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8');p=H/'independent_verification.json'
    if args.check_existing:assert p.read_bytes()==b,'Independent report reproduction mismatch'
    else:assert not p.exists(),'Refuse report overwrite';p.write_bytes(b)
    print(report['status'],report['independent_algorithm_checks'],'checks',report['individual_geometry_variants'],'individual variants',report['composition_geometry_variants'],'compositions')
