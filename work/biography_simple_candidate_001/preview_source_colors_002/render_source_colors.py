"""Versioned preview-only source tint correction. No font or game writes.

Reads the exact biography candidate001 ABC/BC3 and plan005. Keeps its CPU alpha
sampling model, but applies each row's explicit foreground RGB/alpha and shadow
RGB/alpha. Produces new PNGs only, never overwrites prior previews or assets.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode = True
import PIL
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
CANDIDATE=HERE.parent
ROOT=CANDIDATE.parents[1]
PLAN=ROOT/'work/analysis/biography_font_layout_plan_005.json'
PLAN_SHA='e3173a1c40f829a5d2f25747eea48f1620b874dfb6a0b8067902cb606b998592'
ABC_SHA='19199725d124713b2f3db3c59b4ea169c1b6430fa473e35ebd7c7b72ccc4e994'
BC3_SHA='daa491ecbb739f246f49bd6b496186d40b3c11b7c87de9e3f02776592e1284d2'
MANIFEST_SHA='0add9d81e985f50d401f1b857054cf54b1e49b97034984f833b0791097861f8b'


def need(ok,message):
    if not ok:raise ValueError(message)


def sha(data):return hashlib.sha256(data).hexdigest()


def checked(path,digest):
    data=path.read_bytes()
    need(sha(data)==digest,'Input drift: '+str(path))
    return data


def js(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf8')


def snapshot_existing():
    return {p.relative_to(CANDIDATE).as_posix():sha(p.read_bytes())
            for p in sorted(CANDIDATE.rglob('*')) if p.is_file() and not p.is_relative_to(HERE)}


def png(image):
    b=io.BytesIO();image.save(b,format='PNG');return b.getvalue()


def tint_and_alpha(style,shadow=False):
    fields=('shadow_red','shadow_green','shadow_blue') if shadow else ('red','green','blue')
    rgb=tuple(style[k] for k in fields);alpha=style['shadow_alpha' if shadow else 'text_alpha']
    need(all(isinstance(x,int) and 0<=x<=255 for x in (*rgb,alpha)),'Invalid source RGB/alpha')
    return rgb,alpha


def build():
    before=snapshot_existing()
    source_manifest=json.loads(checked(CANDIDATE/'assets/manifest.json',MANIFEST_SHA))
    helperpath=CANDIDATE/'build_candidate.py'
    checked(helperpath,source_manifest['builder_sha256'])
    need(PIL.__version__==source_manifest['dependencies']['pillow'],'Pillow version differs from pinned preview environment')
    spec=importlib.util.spec_from_file_location('unchanged_biography_candidate_helper',helperpath)
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    abc=checked(CANDIDATE/'assets/fe_font_simple.abc',ABC_SHA)
    bc3=checked(CANDIDATE/'assets/atlas.bc3',BC3_SHA)
    plan=json.loads(checked(PLAN,PLAN_SHA));rs=helper.records(abc)
    atlas=Image.frombytes('RGBA',(512,1024),bc3,'bcn',3)
    need(len(rs)==753 and len(plan['biographies'])==9,'Wrong fixed asset/plan scope')
    assets={};profiles=[];total_rows=0;total_red=0;glyph_count=0
    for bio in plan['biographies']:
        h=math.ceil(bio['proposal_summary']['total_nominal_vertical_extent'])+110
        im=Image.new('RGB',(620,h),(244,241,231));draw=ImageDraw.Draw(im)
        draw.text((12,12),'STATIC / NOT RUNTIME / NOT PRESENTATION-APPROVED',fill=(150,30,25))
        draw.text((12,28),bio['name']+' / source T0-T1-T2 row colors / plan005 / preview002',fill=(20,20,20))
        draw.text((12,44),'CPU alpha-only bilinear; rounded positions; no GPU/shadow proof',fill=(60,60,60))
        left,top=80,82
        draw.line((left,top-8,left,h-12),fill=(180,180,180))
        draw.line((left+425,top-8,left+425,h-12),fill=(180,180,180))
        rows=[]
        for row in bio['proposed_rows']:
            style=row['style'];rgb,alpha=tint_and_alpha(style);shadow_rgb,shadow_alpha=tint_and_alpha(style,True)
            scale=style['scale'];pen=float(left)
            y=top+row['y_before']+(20*scale-23*scale)/2
            draw.text((8,round(top+row['y_before'])),str(row['display_slot']),fill=(120,120,120))
            if row['text']:total_rows+=1
            if row['text'] and rgb==(127,0,0):total_red+=1
            for char in row['text']:
                record=helper.strict_lookup(rs,ord(char));bearing,qwidth,advance=struct.unpack_from('<3h',record,16)
                pen=helper.f32(pen+bearing*scale)
                sampled=helper.decoded_sample_tile(atlas,record,scale)
                mask=sampled.point(lambda a:round(a*alpha/255))
                shadow=sampled.point(lambda a:round(a*shadow_alpha/255))
                im.paste(shadow_rgb,(round(pen+1.5),round(y+1.5)),shadow)
                im.paste(rgb,(round(pen),round(y)),mask)
                pen=helper.f32(pen+advance*scale);glyph_count+=1
            if row['text']:
                need(abs(pen-left-row['metrics']['final_pen_from_left'])<1e-5,'Pinned layout pen drift')
                rows.append({'proposal_row_id':row['proposal_row_id'],'text':row['text'],
                             'source_rgb':list(rgb),'applied_rgb':list(rgb),'source_alpha':alpha,'applied_alpha':alpha,
                             'shadow_rgb':list(shadow_rgb),'shadow_alpha':shadow_alpha,
                             'diagnostic_row_top':top+row['y_before'],'diagnostic_row_height':row['y_advance']})
        # Independently inspect final RGB pixels, not just reported tint fields.
        # Neutral background/black/gray have R-G <=3. Source red produces >20.
        for row in rows:
            y0=math.floor(row['diagnostic_row_top'])
            y1=math.ceil(row['diagnostic_row_top']+row['diagnostic_row_height'])
            crop=im.crop((left,y0,left+425,y1))
            red_pixels=sum(r-g>20 and r-b>20 for r,g,b in crop.getdata())
            if row['source_rgb']==[127,0,0]:need(red_pixels>0,'Red source row contains no red pixels')
            else:need(red_pixels==0,'Black source row contains unexpected red pixels')
            row['final_preview_red_pixels']=red_pixels
        name=f"biography_{bio['name']}_SOURCE_COLORS_STATIC_NOT_RUNTIME_002.png"
        assets[name]=png(im)
        need(Image.open(io.BytesIO(assets[name])).convert('RGB').tobytes()==im.tobytes(),'PNG round trip')
        declarations=[{'token':d['token'],'source_rgb':[d['state_after'][k] for k in ('red','green','blue')],
                       'source_text_alpha':d['state_after']['text_alpha']} for d in bio['source_declarations']]
        profiles.append({'profile':bio['name'],'png':name,'display_rows':len(bio['proposed_rows']),
                         'source_declarations':declarations,'nonempty_rows':rows})
    need(total_rows==211 and total_red==55,'Pinned source color population drift')
    need(snapshot_existing()==before,'Previously published candidate files changed')
    manifest={
        'schema_version':1,'preview_id':'biography_source_colors_002','status':'STATIC_PREVIEW_ONLY_NOT_PRESENTATION_APPROVED',
        'runtime_verified':False,'presentation_approved':False,'distribution_eligible':False,
        'font_assets_changed':False,'game_integrated':False,'prose_changed':False,
        'scope':'Versioned source foreground/shadow tint correction to nine plan005 diagnostic previews, from unchanged candidate001 ABC/BC3.',
        'plan_path':str(PLAN.relative_to(ROOT)),'plan_sha256':PLAN_SHA,
        'source_font_manifest_sha256':MANIFEST_SHA,'source_abc_sha256':ABC_SHA,'source_bc3_sha256':BC3_SHA,
        'renderer_sha256':sha(Path(__file__).read_bytes()),'unchanged_sampling_helper_sha256':source_manifest['builder_sha256'],
        'dependencies':{'python':sys.version.split()[0],'pillow':PIL.__version__},
        'applied_style_parameters':{'foreground':'Read RGB and text_alpha from each pinned row style, including T0/T1/T2 persistent source states.',
                                  'shadow':'Read RGB and shadow_alpha from each pinned row; all current rows are RGB(34,34,34), alpha170.',
                                  'shadow_offset_before_rounding':[1.5,1.5]},
        'population':{'profiles':9,'nonempty_rows':total_rows,'red_foreground_rows':total_red,
                      'black_foreground_rows':total_rows-total_red,'rendered_codepoints':glyph_count},
        'checks':{'required_glyphs_resolved_without_fallback':True,'source_rgb_alpha_applied':True,
                  'all_55_red_rows_have_red_pixels_in_final_png':True,'all_156_black_rows_have_no_red_pixels':True,
                  'same_plan_pen_metrics':True,'png_decode_roundtrip':True,'existing_candidate_files_unchanged':True},
        'profiles':profiles,'previously_published_files_preserved':before,
        'limits':[
            'Source foreground RGB/alpha and shadow parameters are applied, but these remain diagnostic CPU images, not runtime screenshots or presentation approval.',
            'Only decoded BC3 alpha is sampled. Texture RGB is discarded. No full GPU texture-color modulation or framebuffer blend equivalence is claimed.',
            'Sampling helper is unchanged: software bilinear at W*U-0.5/H*V-0.5 into rounded output dimensions; interpolation and output alpha use Python rounding.',
            'Screen coordinates and separate +1.5 shadow coordinates are rounded to integers. Effective PNG shadow displacement can be one or two pixels; exact GPU half-pixel positioning is unverified.',
            'Pillow compositing over neutral RGB(244,241,231); actual game background, gamma, GPU filter precision and blend rules are unverified.',
            'No viewport/clipping/scrolling/last-row access, loader/residency, UI, emulator or game integration was performed.',
            'Original monochrome previews and all original candidate assets/manifests remain unchanged; earlier clarification001 describes those historical files.'
        ],
        'payload_hashes':{k:sha(v) for k,v in assets.items()},'payload_sizes':{k:len(v) for k,v in assets.items()},
        'expected_outputs':sorted([*assets,'manifest.json'])
    }
    assets['manifest.json']=js(manifest)
    return assets,manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check-existing',action='store_true')
    args=p.parse_args();out=HERE/'previews'
    if not args.check_existing and out.exists():raise FileExistsError('Refuse existing preview output')
    assets,manifest=build()
    if args.check_existing:
        for name,data in assets.items():need((out/name).read_bytes()==data,'Reproducibility mismatch: '+name)
        print('PASS: all 10 preview outputs reproduce byte-for-byte; existing candidate preserved.')
    else:
        out.mkdir(exist_ok=False)
        for name,data in assets.items():
            with (out/name).open('xb') as f:f.write(data)
            need((out/name).read_bytes()==data,'Raw readback mismatch')
        print(json.dumps(manifest['population']))


if __name__=='__main__':main()
