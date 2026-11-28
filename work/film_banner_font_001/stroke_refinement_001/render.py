import argparse, hashlib, io, json, platform
from pathlib import Path
from collections import deque
import PIL, fontTools
from PIL import Image, ImageDraw, ImageFont, ImageChops, features
from fontTools.ttLib import TTFont

S=4
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png(im):
    b=io.BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()
def shift(im,x,y):
    o=Image.new('L',im.size);o.paste(im,(x,y));return o
def holes(mask):
    w,h=mask.size;px=mask.load();seen=set();found=[]
    for y in range(h):
        for x in range(w):
            if (x,y) in seen or px[x,y]>=128:continue
            q=deque([(x,y)]);seen.add((x,y));area=0;border=False
            while q:
                xx,yy=q.popleft();area+=1;border|=xx==0 or yy==0 or xx==w-1 or yy==h-1
                for nx,ny in [(xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)]:
                    if 0<=nx<w and 0<=ny<h and (nx,ny) not in seen and px[nx,ny]<128:
                        seen.add((nx,ny));q.append((nx,ny))
            if not border:found.append(area)
    return sorted(found)

def render(text,fp,size,rect,stroke):
    W,H=size;x0,y0,x1,y1=rect
    # A shared font size/position for both stroke choices; no aspect or advance transforms.
    for pt in range(100,9,-1):
        font=ImageFont.truetype(str(fp),pt*S,layout_engine=ImageFont.Layout.BASIC)
        bb=font.getbbox(text,stroke_width=2*S)
        if bb[2]-bb[0]<=(x1-x0-14)*S and bb[3]-bb[1]<=min(42,y1-y0-14)*S:break
    x=(x0+x1)*S//2-(bb[2]-bb[0])//2-bb[0]
    y=(y0+y1)*S//2-(bb[3]-bb[1])//2-bb[1]-S
    def raster(st):
        im=Image.new('L',(W*S,H*S));ImageDraw.Draw(im).text((x,y),text,font=font,fill=255,stroke_width=st*S,stroke_fill=255)
        return im.resize(size,Image.Resampling.LANCZOS)
    mask=raster(stroke);base=raster(0);b=mask.point(lambda p:255 if p>=128 else 0).getbbox()
    shadow=Image.new('RGBA',size,(52,19,7,0));shadow.putalpha(shift(mask,1,2).point(lambda v:v*145//255))
    fill=Image.new('RGBA',size);p=fill.load()
    stops=[(0,(255,254,225)),(.16,(255,239,181)),(.37,(255,158,59)),(.60,(245,116,24)),(.80,(255,191,22)),(1,(255,242,57))]
    for yy in range(H):
        t=max(0,min(1,(yy-b[1])/max(1,b[3]-b[1]-1)))
        for (a,c),(z,e) in zip(stops,stops[1:]):
            if a<=t<=z:
                u=(t-a)/(z-a);color=tuple(round(c[k]*(1-u)+e[k]*u) for k in range(3));break
        for xx in range(W):p[xx,yy]=(*color,mask.getpixel((xx,yy)))
    # Edge lighting derives only from the newly rasterized mask; no source pixels.
    top=ImageChops.subtract(mask,shift(mask,0,1)).point(lambda v:v*190//255)
    bottom=ImageChops.subtract(mask,shift(mask,0,-1)).point(lambda v:v*100//255)
    highlight=Image.new('RGBA',size,(255,253,223,0));highlight.putalpha(top)
    rim=Image.new('RGBA',size,(103,39,8,0));rim.putalpha(bottom)
    im=Image.alpha_composite(shadow,fill);im=Image.alpha_composite(im,rim);im=Image.alpha_composite(im,highlight)
    im.putdata([v if v[3] else (0,0,0,0) for v in im.getdata()])
    effect=im.getchannel('A').getbbox();assert x0<=effect[0] and y0<=effect[1] and effect[2]<=x1 and effect[3]<=y1
    return im,mask,{'font_size_px':pt,'font_position_supersampled':[x,y],'stroke_px':stroke,'fill_bbox':mask.getbbox(),'effect_bbox':effect,'envelope_margin':[effect[0]-x0,effect[1]-y0,x1-effect[2],y1-effect[3]],'base_counter_areas_at_alpha128':holes(base),'stroke_counter_areas_at_alpha128':holes(mask)}

def main():
    out=Path(__file__).resolve().parent
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,default=out.parents[2]);ap.add_argument('--fonts',type=Path,required=True);a=ap.parse_args()
    fp=a.fonts/'GamjaFlower-Regular.ttf';ft=TTFont(fp);cmap=ft.getBestCmap()
    wording=a.project/'workspace/text/reports/graphics_wording_worklist_007.json';plan=a.project/'work/film_banner_native_plan_001/source_and_noop.json'
    fixed={'hud_lights':'\uc870\uba85!','hud_camera':'\uce74\uba54\ub77c!','hud_action':'\uc561\uc158!','hud_cut':'\ucef7!','hud_that_a_wrap':'\ucd2c\uc601 \ub05d!'}
    entries=json.loads(wording.read_text(encoding='utf-8'))['entries'];plans=json.loads(plan.read_text(encoding='utf-8'))['english']
    chars=sorted(set(''.join(fixed.values())));assert all(ord(c) in cmap for c in chars)
    check=ImageFont.truetype(str(fp),64);assert all(check.getmask(c).getbbox() for c in chars if not c.isspace())
    metadata={str(i):list(dict.fromkeys(n.toUnicode() for n in ft['name'].names if n.platformID==3 and n.nameID==i)) for i in [0,1,5,13,14]};assert any('Open Font License' in s for s in metadata['13'])
    report={'status':'single refinement comparison, not human artwork approval','runtime':'NOT_RUN','native_encoding':'NOT_RUN','source_pixels_used':False,'distribution_eligible':False,'font':{'filename':fp.name,'sha256':sha(fp),'metadata':metadata,'cmap':{c:cmap[ord(c)] for c in chars}},'wording_sha256':sha(wording),'plan_sha256':sha(plan),'tools':{'python':platform.python_version(),'Pillow':PIL.__version__,'fontTools':fontTools.__version__,'freetype':features.version_module('freetype2')},'outputs':[]}
    sheet=Image.new('RGB',(1100,480),(30,34,40));d=ImageDraw.Draw(sheet)
    zoom=Image.new('RGB',(2200,960),(30,34,40));zd=ImageDraw.Draw(zoom)
    for col,stroke in enumerate([1,2]):
        folder=out/f'stroke_{stroke}px';folder.mkdir(exist_ok=True)
        d.text((col*550+15,12),f'Gamja Flower / {stroke}px stroke / native size',fill='white')
        zd.text((col*1100+20,12),f'Gamja Flower / {stroke}px stroke / 2x nearest diagnostic',fill='white')
        for i,(name,text) in enumerate(fixed.items()):
            e=next(e for e in entries if Path(e['source_png']).stem.endswith('_'+name));assert e['draft_text']==text
            p=next(p for p in plans if p['name']==name);size=(p['format']['width'],p['format']['height']);rect=p['proposed_edit']['rectangle_half_open']
            im,mask,metrics=render(text,fp,size,rect,stroke);again,_,_=render(text,fp,size,rect,stroke);assert png(im)==png(again)
            path=folder/(name+'.png');path.write_bytes(png(im));mask.save(folder/(name+'_mask.png'));Image.new('RGBA',size).save(folder/(name+'_text_free.png'))
            comp=Image.alpha_composite(Image.new('RGBA',size,(30,34,40,255)),im).convert('RGB');sheet.paste(comp,(col*550+(550-size[0])//2,40+i*88));d.text((col*550+12,107+i*88),name,fill=(160,170,185))
            zoom.paste(comp.resize((size[0]*2,size[1]*2),Image.Resampling.NEAREST),(col*1100+(1100-size[0]*2)//2,60+i*180));zd.text((col*1100+12,192+i*180),name,fill=(160,170,185))
            report['outputs'].append({'name':name,'text':text,'path':str(path.relative_to(out)),'size':size,'allowed_envelope':rect,'png_sha256':sha(path),'rgba_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'repeat_png_identical':True,**metrics})
    sheet.save(out/'comparison_native.png');zoom.save(out/'comparison_2x.png')
    report['renderer_sha256']=sha(Path(__file__));(out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS: two stroke weights, five banners each; exact repeat; all effects inside envelopes.')
if __name__=='__main__':main()
