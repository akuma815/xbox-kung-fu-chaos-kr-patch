import argparse, hashlib, io, json, platform
from pathlib import Path
import PIL, fontTools
from PIL import Image, ImageDraw, ImageFont, ImageChops, features
from fontTools.ttLib import TTFont

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def encoded(im):
    b=io.BytesIO(); im.save(b,format='PNG',compress_level=9); return b.getvalue()

def render(text, fontpath, size, rect):
    # New glyphs only. No source bitmap is opened by this renderer.
    S=4; x0,y0,x1,y1=rect; targeth=min(44,y1-y0-10)
    for pt in range(100,9,-1):
        f=ImageFont.truetype(str(fontpath),pt*S,layout_engine=ImageFont.Layout.BASIC)
        b=f.getbbox(text,stroke_width=0)
        if b[2]-b[0] <= (x1-x0-12)*S and b[3]-b[1] <= targeth*S: break
    W,H=size; mask=Image.new('L',(W*S,H*S)); d=ImageDraw.Draw(mask)
    iw,ih=b[2]-b[0],b[3]-b[1]
    x=(x0+x1)*S//2-iw//2-b[0]; y=(y0+y1)*S//2-ih//2-b[1]-S
    d.text((x,y),text,font=f,fill=255)
    alpha=mask.resize(size,Image.Resampling.LANCZOS)
    # Straight alpha RGBA: pigments are not multiplied by the coverage mask.
    rgba=Image.new('RGBA',size); bounds=alpha.getbbox()
    shadowmask=Image.new('L',size); shadowmask.paste(alpha,(1,2))
    shadow=Image.new('RGBA',size,(65,25,8,0));shadow.putalpha(shadowmask.point(lambda a:a*160//255))
    fill=Image.new('RGBA',size)
    p=fill.load()
    for yy in range(H):
        t=max(0,min(1,(yy-bounds[1])/max(1,bounds[3]-bounds[1]-1)))
        # White/cream crest -> orange -> warm yellow, from original style observation.
        stops=[(0,(255,246,205)),(.20,(255,181,103)),(.52,(255,139,50)),(1,(255,226,55))]
        for (a,c),(z,e) in zip(stops,stops[1:]):
            if a<=t<=z:
                u=(t-a)/(z-a); color=tuple(round(c[k]*(1-u)+e[k]*u) for k in range(3));break
        for xx in range(W):p[xx,yy]=(*color,alpha.getpixel((xx,yy)))
    rgba=Image.alpha_composite(shadow,fill)
    # Canonical transparent pixels for the glyph layer. Native protected RGB is separate.
    rgba.putdata([v if v[3] else (0,0,0,0) for v in rgba.getdata()])
    bb=rgba.getchannel('A').getbbox()
    assert x0<=bb[0] and y0<=bb[1] and bb[2]<=x1 and bb[3]<=y1,(text,bb,rect)
    return rgba,alpha,{'font_size_px':pt,'ink_bbox':bounds,'effect_bbox':bb,'canvas_margin':[bb[0],bb[1],W-bb[2],H-bb[3]],'envelope_margin':[bb[0]-x0,bb[1]-y0,x1-bb[2],y1-bb[3]]}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--fonts',type=Path,required=True);a=ap.parse_args()
    out=Path(__file__).resolve().parent
    wording=a.project/'workspace/text/reports/graphics_wording_worklist_007.json'
    plan=a.project/'work/film_banner_native_plan_001/source_and_noop.json'
    entries=json.loads(wording.read_text(encoding='utf-8'))['entries']; plans=json.loads(plan.read_text(encoding='utf-8'))['english']
    fixed={'hud_lights':'\uc870\uba85!','hud_camera':'\uce74\uba54\ub77c!','hud_action':'\uc561\uc158!','hud_cut':'\ucef7!','hud_that_a_wrap':'\ucd2c\uc601 \ub05d!'}
    report={'status':'font-derived layout comparison, not approved artwork or runtime verified','wording_sha256':sha(wording),'plan_sha256':sha(plan),'tools':{'python':platform.python_version(),'Pillow':PIL.__version__,'fontTools':fontTools.__version__,'freetype':features.version_module('freetype2')},'fonts':[],'outputs':[],'source_pixels_used':False,'distribution_eligible':False}
    sheets=[]
    for style,filename in [('handwritten','GamjaFlower-Regular.ttf'),('angular','Orbit-Regular.ttf')]:
        fp=a.fonts/filename;ft=TTFont(fp); cmap=ft.getBestCmap(); metadata={str(i):list(dict.fromkeys(n.toUnicode() for n in ft['name'].names if n.platformID==3 and n.nameID==i)) for i in [0,1,5,13,14]}
        assert any('Open Font License' in s for s in metadata['13'])
        chars=sorted(set(''.join(fixed.values())));assert all(ord(c) in cmap for c in chars)
        checkfont=ImageFont.truetype(str(fp),64,layout_engine=ImageFont.Layout.BASIC)
        assert all(checkfont.getmask(c).getbbox() for c in chars if not c.isspace()), 'Empty nonspace glyph'
        report['fonts'].append({'style':style,'filename':filename,'sha256':sha(fp),'metadata':metadata,'cmap':{c:cmap[ord(c)] for c in chars},'rights_basis':'Embedded SIL OFL 1.1 declaration; rasterized output only, font file not bundled.'})
        folder=out/style;folder.mkdir(exist_ok=True)
        sheet=Image.new('RGB',(550,450),(30,34,40));sd=ImageDraw.Draw(sheet);sd.text((12,8),style+' / '+filename,fill='white')
        for i,(name,text) in enumerate(fixed.items()):
            entry=next(e for e in entries if Path(e['source_png']).stem.endswith('_'+name));assert entry['draft_text']==text
            pl=next(p for p in plans if p['name']==name);size=(pl['format']['width'],pl['format']['height']);rect=pl['proposed_edit']['rectangle_half_open']
            im,mask,metrics=render(text,fp,size,rect); im2,_,_=render(text,fp,size,rect);assert encoded(im)==encoded(im2)
            path=folder/(name+'.png');path.write_bytes(encoded(im));mask.save(folder/(name+'_mask.png'))
            Image.new('RGBA',size).save(folder/(name+'_text_free.png'))
            bg=Image.new('RGBA',size,(30,34,40,255));bg=Image.alpha_composite(bg,im);sheet.paste(bg.convert('RGB'),((550-size[0])//2,35+i*82));sd.text((10,102+i*82),name,fill=(170,180,190))
            report['outputs'].append({'name':name,'text':text,'style':style,'path':str(path.relative_to(out)),'png_sha256':sha(path),'rgba_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'source_png_sha256':sha(a.project/entry['source_png']),'size':size,'allowed_envelope':rect,'repeat_png_identical':True,**metrics})
        sheet.save(out/(style+'_comparison.png'));sheets.append(sheet)
    combined=Image.new('RGB',(1100,450));combined.paste(sheets[0],(0,0));combined.paste(sheets[1],(550,0));combined.save(out/'comparison.png')
    report['renderer_sha256']=sha(Path(__file__))
    (out/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS: 10 new glyph layers, exact repeat render; no missing glyphs; bounded effects.')
if __name__=='__main__':main()
