from pathlib import Path
import hashlib, json
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
OUT=Path(__file__).parent
FONT=Path(r"G:\Downloads\Korean Traslate Project\Font\Hangeuljaemin4-Regular.ttf")
cmap=TTFont(FONT).getBestCmap()
rows=[]
for name,text,width in [("lights","라이트!",256),("action","액션!",256),("wrap","촬영 끝!",512)]:
    missing=[ch for ch in text if ord(ch) not in cmap]
    assert not missing,missing
    # Choose integer point size nearest to 48 px ink height. No distortion or image resampling.
    options=[]
    for px in range(35,81):
        font=ImageFont.truetype(str(FONT),px)
        box=font.getbbox(text)
        if box[2]-box[0]<=width-8 and box[3]-box[1]<=56:
            options.append((abs((box[3]-box[1])-48),px,box))
    _,px,box=min(options)
    font=ImageFont.truetype(str(FONT),px)
    im=Image.new("L",(width,64),0)
    x=(width-(box[2]-box[0]))//2-box[0]
    y=(64-(box[3]-box[1]))//2-box[1]
    ImageDraw.Draw(im).text((x,y),text,font=font,fill=255,stroke_width=0)
    bbox=im.getbbox(); assert bbox and bbox[0]>0 and bbox[1]>0 and bbox[2]<width and bbox[3]<64
    fname="jaemin4_"+name+".png"; im.save(OUT/fname)
    rows.append(dict(file=fname,text=text,canvas=list(im.size),font_size=px,ink_bbox=bbox,sha256=hashlib.sha256((OUT/fname).read_bytes()).hexdigest()))
(OUT/"samples.json").write_text(json.dumps(dict(font=str(FONT),font_sha256=hashlib.sha256(FONT.read_bytes()).hexdigest(),samples=rows),ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(rows,ensure_ascii=False,indent=2))
