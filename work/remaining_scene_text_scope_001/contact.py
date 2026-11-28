from pathlib import Path
from PIL import Image,ImageDraw
W=Path(__file__).parent
sheet=Image.new('RGB',(1550,1100),(65,65,65));d=ImageDraw.Draw(sheet)
for j,key in enumerate(['089_042_sci_exit','090_001_scics_exit']):
 x=0
 for l in range(7):
  im=Image.open(W/f'source/{key}_mip{l}.png');scale=4 if l<2 else 8
  im=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
  sheet.paste(im,(x,j*550+20));d.text((x,j*550),f'{key} mip{l}',fill='white');x+=max(im.width+12,160)
sheet.save(W/'exit_mips_contact.png')

