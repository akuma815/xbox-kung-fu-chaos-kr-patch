from pathlib import Path
from PIL import Image
R=Path(r'G:\Downloads\Korean Traslate Project\Games\Kung Fu Chaos'); O=R/'work/sunscreen_label_proposal_001'
im=Image.open(R/'work/graphics_text_population_003/decoded/066_040_isl_suncream.png')
im.resize((512,1024),Image.Resampling.NEAREST).save(O/'source_diagnostic_8x.png')
