"""One wording change using the hash-fixed, previously selected typography implementation."""
import argparse, hashlib, importlib.util, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
sys.dont_write_bytecode=True

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    out=Path(__file__).resolve().parent
    ap=argparse.ArgumentParser();ap.add_argument('--project',type=Path,default=out.parents[1]);ap.add_argument('--fonts',type=Path,required=True);a=ap.parse_args()
    old=a.project/'work/film_banner_font_001/stroke_refinement_001';renderer=old/'render.py'
    wording=a.project/'workspace/text/reports/graphics_wording_worklist_008.json'
    revision=a.project/'work/hud_lights_wording_revision_001/wording_revision.json'
    assert sha(renderer)=='f60a65c0d14af0b942dc93271080001c985b0604982e3fdda1dcfc901af1206e'
    assert sha(wording)=='934294a5cd1ba98411e31dfbb4b020a137513d282ead389e4c511da6e6d37790'
    assert sha(revision)=='4f3d36ccc10de0777148cc9d42b7947f261be505a997b8402255d3b56f5232da'
    old_state={str(p.relative_to(old)):sha(p) for p in old.rglob('*') if p.is_file()}
    oldreport=json.loads((old/'verification.json').read_text(encoding='utf-8'))
    fp=a.fonts/'GamjaFlower-Regular.ttf';assert sha(fp)==oldreport['font']['sha256']
    spec=importlib.util.spec_from_file_location('fixed_film_typography',renderer);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    text='\ub77c\uc774\ud2b8!'
    entries=json.loads(wording.read_text(encoding='utf-8'))['entries']
    e=next(e for e in entries if e['id']=='hud-banner-wording-001:hud_lights');assert e['draft_text']==text
    rev=json.loads(revision.read_text(encoding='utf-8'));assert rev['new_draft']==text
    cmap=TTFont(fp).getBestCmap();font=ImageFont.truetype(str(fp),64)
    assert all(ord(c) in cmap and font.getmask(c).getbbox() for c in text)
    size=(256,64);rect=(32,8,228,64)
    im,mask,metrics=module.render(text,fp,size,rect,1)
    im2,mask2,metrics2=module.render(text,fp,size,rect,1)
    assert module.png(im)==module.png(im2) and mask.tobytes()==mask2.tobytes() and metrics==metrics2
    alpha=im.getchannel('A');assert all(alpha.getpixel((x,y))==0 for y in range(64) for x in range(256) if not(32<=x<228 and 8<=y<64))
    assert all(v==(0,0,0,0) for v in im.getdata() if not v[3])
    lightpath=out/'hud_lights.png';lightpath.write_bytes(module.png(im));mask.save(out/'hud_lights_mask.png');Image.new('RGBA',size).save(out/'hud_lights_text_free.png')
    manifest={'schema':1,'purpose':'Exact user-directed lights wording revision; same previously selected Gamja Flower 1px style','approval_scope':'Exact lights wording only; not overall artwork or runtime approval','runtime':'NOT_RUN','native_encoding':'NOT_RUN','distribution_eligible':False,'source_images_edited':False,'style_renderer':{'path':str(renderer.relative_to(a.project)),'sha256':sha(renderer)},'font':oldreport['font'].copy(),'wording':{'path':str(wording.relative_to(a.project)),'sha256':sha(wording)},'revision':{'path':str(revision.relative_to(a.project)),'sha256':sha(revision)},'artifacts':[]}
    manifest['font']['cmap']={c:cmap[ord(c)] for c in text}
    manifest['tools']={'python':module.platform.python_version(),'Pillow':module.PIL.__version__,'fontTools':module.fontTools.__version__,'freetype':module.features.version_module('freetype2')}
    manifest['artifacts'].append({'name':'hud_lights','text':text,'path':str(lightpath.relative_to(a.project)),'png_sha256':sha(lightpath),'rgba_sha256':hashlib.sha256(im.tobytes()).hexdigest(),'size':size,'allowed_envelope':rect,'newly_rendered':True,'repeat_png_identical':True,'alpha_outside_envelope':0,**metrics})
    panels=[('hud_lights',text,im)]
    for name in ['hud_camera','hud_action','hud_cut','hud_that_a_wrap']:
        record=next(r for r in oldreport['outputs'] if r['name']==name and r['stroke_px']==1)
        path=old/record['path'];assert sha(path)==record['png_sha256']
        image=Image.open(path).convert('RGBA');assert hashlib.sha256(image.tobytes()).hexdigest()==record['rgba_sha256']
        manifest['artifacts'].append({'name':name,'text':record['text'],'path':str(path.relative_to(a.project)),'png_sha256':sha(path),'rgba_sha256':record['rgba_sha256'],'size':image.size,'newly_rendered':False,'existing_pixels_unchanged':True})
        if name in ['hud_camera','hud_action']:panels.append((name,record['text'],image))
    sheet=Image.new('RGB',(810,150),(30,34,40));draw=ImageDraw.Draw(sheet)
    draw.text((12,10),'Technical sequence / same Gamja Flower 1px / native texture scale / runtime not tested',fill='white')
    for i,(name,txt,image) in enumerate(panels):
        comp=Image.alpha_composite(Image.new('RGBA',image.size,(30,34,40,255)),image).convert('RGB')
        sheet.paste(comp,(7+270*i,43));draw.text((12+270*i,120),name,fill=(180,190,200))
    sheet.save(out/'sequence_native.png')
    sheet.resize((1620,300),Image.Resampling.NEAREST).save(out/'sequence_2x.png')
    assert old_state=={str(p.relative_to(old)):sha(p) for p in old.rglob('*') if p.is_file()}
    manifest['existing_directory_unchanged']=True
    manifest['new_renderer_sha256']=sha(Path(__file__))
    manifest['auxiliary_artifacts']=[{'path':str(p.relative_to(a.project)),'sha256':sha(p)} for p in [out/'hud_lights_mask.png',out/'hud_lights_text_free.png',out/'sequence_native.png',out/'sequence_2x.png']]
    (out/'artifact_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','metrics':metrics,'lights_sha256':sha(lightpath)},ensure_ascii=True))
if __name__=='__main__':main()
