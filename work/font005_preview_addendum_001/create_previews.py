from pathlib import Path
import hashlib,io,json,math,sys
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2];HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
    report={'purpose':'Supplementary static contact sheets only; correct catalog label and enlarge spacing. Frozen candidate code/assets untouched.','runtime_verified':False,'human_design_approval':False,'families':{}}
    for f in ['simple','ornate']:
        base=ROOT/f'work/{f}_expanded_candidate_005';assets=base/'assets';manifest=json.loads((assets/'manifest.json').read_bytes());binding=json.loads((base/'input_binding.json').read_bytes())
        pins={n:sha((assets/n).read_bytes()) for n in manifest['expected_outputs']}
        for n,h in manifest['payload_hashes'].items():assert pins[n]==h
        gm=json.loads((assets/'glyph_map.json').read_bytes());bycp={g['codepoint']:g for g in gm};new=[bycp[c] for c in binding['new_codepoints']]
        atlas=Image.open(assets/'atlas_decoded.png').convert('RGBA');cols=8;cw=160;ch=148;top=94
        chart=Image.new('RGB',(cols*cw,top+math.ceil(len(new)/cols)*ch),(244,244,244));draw=ImageDraw.Draw(chart)
        draw.text((20,15),f'{f.upper()}005 / {len(new)} NEW GLYPHS / DECODED BC3 / STATIC ONLY',fill=(110,20,20))
        draw.text((20,35),'Catalog015 / audit016. Supplementary credits80 counted separately from primary1017.',fill=(35,35,35))
        draw.text((20,55),'3x nearest-neighbor preview. No gameplay, layout, readability or visual-design approval.',fill=(35,35,35))
        bounds=[]
        for i,g in enumerate(new):
            col=i%cols;row=i//cols;x=col*cw+22;y=top+row*ch+5;ax,ay,w,h=g['allocation']
            mask=atlas.crop((ax,ay,ax+w,ay+h)).getchannel('A').resize((w*3,h*3),Image.Resampling.NEAREST)
            assert x+mask.width<(col+1)*cw and y+mask.height<top+(row+1)*ch-22
            chart.paste((20,20,20),(x,y),mask);label=f"U+{g['codepoint']:04X} / slot{g['slot']}";box=draw.textbbox((x,top+row*ch+122),label)
            assert box[2]<(col+1)*cw and box[3]<top+(row+1)*ch
            draw.text((x,top+row*ch+122),label,fill=(25,25,25));bounds.append({'codepoint':g['codepoint'],'label_bounds':list(box),'glyph_bounds':[x,y,x+mask.width,y+mask.height]})
        buf=io.BytesIO();chart.save(buf,format='PNG');name=f'{f}005_CATALOG015_SUPPLEMENTARY_STATIC.png';out=HERE/name
        with out.open('xb') as h:h.write(buf.getvalue())
        assert pins=={n:sha((assets/n).read_bytes()) for n in manifest['expected_outputs']}
        report['families'][f]={'original_preview':str((assets/'new_glyphs_STATIC_NOT_RUNTIME.png').relative_to(ROOT)),'original_preview_sha256':pins['new_glyphs_STATIC_NOT_RUNTIME.png'],'supplementary_preview':str(out.relative_to(ROOT)),'supplementary_preview_sha256':sha(out.read_bytes()),'dimensions':list(chart.size),'new_glyphs':len(new),'all_glyph_and_label_bounds_inside_cells':True,'font_assets_before_after_sha256':pins,'bounds':bounds}
    report['script_sha256']=sha(Path(__file__).read_bytes())
    with (HERE/'comparison.json').open('x',encoding='utf-8') as h:json.dump(report,h,ensure_ascii=False,indent=2);h.write('\n')
    print('PASS: new static previews created; all frozen assets unchanged; glyph/label bounds fit.')
if __name__=='__main__':main()
